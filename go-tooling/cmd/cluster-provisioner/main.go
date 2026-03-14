package main

import (
	"context"
	"flag"
	"fmt"
	"log"
	"os"

	"github.com/ramagopalb/dexory-platform/pkg/cloud"
	"github.com/ramagopalb/dexory-platform/pkg/terraform"
)

// ClusterProvisioner provides self-service Kubernetes cluster creation
// across multiple cloud providers (AWS, Azure, GCP) using Terraform modules.
type ClusterProvisioner struct {
	cloudProvider string
	clusterName   string
	nodeCount     int
	environment   string
	region        string
}

func main() {
	// Parse command-line flags
	cloudProvider := flag.String("cloud", "aws", "Cloud provider (aws, azure, gcp)")
	clusterName := flag.String("name", "", "Cluster name (required)")
	nodeCount := flag.Int("nodes", 3, "Number of worker nodes")
	environment := flag.String("env", "dev", "Environment (dev, staging, prod)")
	region := flag.String("region", "", "Cloud region (auto-detected if empty)")

	flag.Parse()

	if *clusterName == "" {
		log.Fatal("Error: --name is required")
	}

	// Initialize provisioner
	provisioner := &ClusterProvisioner{
		cloudProvider: *cloudProvider,
		clusterName:   *clusterName,
		nodeCount:     *nodeCount,
		environment:   *environment,
		region:        *region,
	}

	// Validate cloud provider
	if !isValidCloudProvider(provisioner.cloudProvider) {
		log.Fatalf("Invalid cloud provider: %s (supported: aws, azure, gcp)", provisioner.cloudProvider)
	}

	// Auto-detect region if not provided
	if provisioner.region == "" {
		provisioner.region = getDefaultRegion(provisioner.cloudProvider)
	}

	// Create cluster
	ctx := context.Background()
	if err := provisioner.CreateCluster(ctx); err != nil {
		log.Fatalf("Failed to create cluster: %v", err)
	}

	fmt.Printf("\n✓ Cluster '%s' created successfully on %s in %s\n",
		provisioner.clusterName,
		provisioner.cloudProvider,
		provisioner.region)
	fmt.Printf("  Environment: %s\n", provisioner.environment)
	fmt.Printf("  Node count: %d\n", provisioner.nodeCount)
	fmt.Printf("\nNext steps:\n")
	fmt.Printf("  1. Configure kubectl: %s\n", getKubectlCommand(provisioner))
	fmt.Printf("  2. Verify cluster: kubectl get nodes\n")
	fmt.Printf("  3. Deploy workloads: kubectl apply -f your-manifests.yaml\n")
}

// CreateCluster provisions a new Kubernetes cluster using Terraform
func (p *ClusterProvisioner) CreateCluster(ctx context.Context) error {
	fmt.Printf("Creating Kubernetes cluster on %s...\n", p.cloudProvider)
	fmt.Printf("  Name: %s\n", p.clusterName)
	fmt.Printf("  Environment: %s\n", p.environment)
	fmt.Printf("  Region: %s\n", p.region)
	fmt.Printf("  Nodes: %d\n", p.nodeCount)

	// Initialize Terraform backend
	tf := terraform.NewClient(terraform.Config{
		WorkingDir: fmt.Sprintf("terraform/environments/%s", p.environment),
		Backend:    "terraform-cloud",
		Workspace:  fmt.Sprintf("%s-%s", p.cloudProvider, p.clusterName),
	})

	// Prepare Terraform variables
	vars := map[string]interface{}{
		"cluster_name":    p.clusterName,
		"cloud_provider":  p.cloudProvider,
		"region":          p.region,
		"node_count":      p.nodeCount,
		"environment":     p.environment,
		"enable_monitoring": true,
		"enable_autoscaling": true,
	}

	// Initialize Terraform
	fmt.Println("\n[1/4] Initializing Terraform...")
	if err := tf.Init(ctx); err != nil {
		return fmt.Errorf("terraform init failed: %w", err)
	}

	// Plan infrastructure changes
	fmt.Println("\n[2/4] Planning infrastructure changes...")
	plan, err := tf.Plan(ctx, vars)
	if err != nil {
		return fmt.Errorf("terraform plan failed: %w", err)
	}
	fmt.Printf("  Resources to create: %d\n", plan.ResourcesAdded)
	fmt.Printf("  Resources to change: %d\n", plan.ResourcesChanged)

	// Apply infrastructure
	fmt.Println("\n[3/4] Applying infrastructure (this may take 10-15 minutes)...")
	if err := tf.Apply(ctx, vars); err != nil {
		return fmt.Errorf("terraform apply failed: %w", err)
	}

	// Verify cluster health
	fmt.Println("\n[4/4] Verifying cluster health...")
	if err := p.verifyCluster(ctx); err != nil {
		return fmt.Errorf("cluster health check failed: %w", err)
	}

	return nil
}

// verifyCluster performs post-creation health checks
func (p *ClusterProvisioner) verifyCluster(ctx context.Context) error {
	provider, err := cloud.NewProvider(p.cloudProvider, cloud.Config{
		Region: p.region,
	})
	if err != nil {
		return err
	}

	cluster, err := provider.GetCluster(ctx, p.clusterName)
	if err != nil {
		return err
	}

	if cluster.Status != "ACTIVE" && cluster.Status != "Running" {
		return fmt.Errorf("cluster is not active (status: %s)", cluster.Status)
	}

	nodeCount, err := provider.GetNodeCount(ctx, p.clusterName)
	if err != nil {
		return err
	}

	if nodeCount < p.nodeCount {
		return fmt.Errorf("insufficient nodes: expected %d, got %d", p.nodeCount, nodeCount)
	}

	fmt.Printf("  ✓ Cluster status: %s\n", cluster.Status)
	fmt.Printf("  ✓ Nodes ready: %d/%d\n", nodeCount, p.nodeCount)

	return nil
}

// Helper functions

func isValidCloudProvider(provider string) bool {
	return provider == "aws" || provider == "azure" || provider == "gcp"
}

func getDefaultRegion(provider string) string {
	regions := map[string]string{
		"aws":   "us-east-1",
		"azure": "eastus",
		"gcp":   "us-central1",
	}
	return regions[provider]
}

func getKubectlCommand(p *ClusterProvisioner) string {
	commands := map[string]string{
		"aws":   fmt.Sprintf("aws eks update-kubeconfig --name %s --region %s", p.clusterName, p.region),
		"azure": fmt.Sprintf("az aks get-credentials --name %s --resource-group dexory-%s", p.clusterName, p.environment),
		"gcp":   fmt.Sprintf("gcloud container clusters get-credentials %s --region %s", p.clusterName, p.region),
	}
	return commands[p.cloudProvider]
}
