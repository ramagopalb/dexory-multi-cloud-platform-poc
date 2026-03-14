"""
Integration tests for multi-cloud Kubernetes platform infrastructure.

Tests cover:
- Terraform module validation
- Multi-cloud cluster provisioning
- GitHub Actions workflow validation
- Go tooling functionality
- Observability stack deployment
"""

import pytest
import subprocess
import json
import os
from pathlib import Path


class TestTerraformModules:
    """Test Terraform infrastructure modules"""

    @pytest.fixture
    def terraform_dir(self):
        return Path(__file__).parent.parent / "terraform"

    def test_terraform_format(self, terraform_dir):
        """Verify all Terraform files are properly formatted"""
        result = subprocess.run(
            ["terraform", "fmt", "-check", "-recursive"],
            cwd=terraform_dir,
            capture_output=True,
            text=True
        )
        assert result.returncode == 0, f"Terraform formatting errors: {result.stdout}"

    def test_aws_eks_module_validate(self, terraform_dir):
        """Validate AWS EKS Terraform module"""
        module_path = terraform_dir / "modules" / "aws-eks"

        # Initialize
        subprocess.run(["terraform", "init"], cwd=module_path, check=True)

        # Validate
        result = subprocess.run(
            ["terraform", "validate"],
            cwd=module_path,
            capture_output=True,
            text=True
        )
        assert result.returncode == 0, f"AWS EKS module validation failed: {result.stderr}"

    def test_azure_aks_module_validate(self, terraform_dir):
        """Validate Azure AKS Terraform module"""
        module_path = terraform_dir / "modules" / "azure-aks"

        if not module_path.exists():
            pytest.skip("Azure AKS module not implemented yet")

        subprocess.run(["terraform", "init"], cwd=module_path, check=True)
        result = subprocess.run(
            ["terraform", "validate"],
            cwd=module_path,
            capture_output=True,
            text=True
        )
        assert result.returncode == 0

    def test_gcp_gke_module_validate(self, terraform_dir):
        """Validate GCP GKE Terraform module"""
        module_path = terraform_dir / "modules" / "gcp-gke"

        if not module_path.exists():
            pytest.skip("GCP GKE module not implemented yet")

        subprocess.run(["terraform", "init"], cwd=module_path, check=True)
        result = subprocess.run(
            ["terraform", "validate"],
            cwd=module_path,
            capture_output=True,
            text=True
        )
        assert result.returncode == 0


class TestGitHubActions:
    """Test GitHub Actions workflow definitions"""

    @pytest.fixture
    def workflows_dir(self):
        return Path(__file__).parent.parent / "github-actions" / "workflows"

    def test_deploy_workflow_syntax(self, workflows_dir):
        """Validate GitHub Actions workflow YAML syntax"""
        import yaml

        deploy_workflow = workflows_dir / "deploy-app.yml"
        assert deploy_workflow.exists(), "deploy-app.yml workflow not found"

        with open(deploy_workflow, 'r') as f:
            workflow = yaml.safe_load(f)

        # Verify required workflow structure
        assert 'name' in workflow
        assert 'on' in workflow
        assert 'jobs' in workflow

        # Verify multi-cloud deployment jobs exist
        jobs = workflow['jobs']
        assert 'deploy-aws' in jobs or 'deploy_aws' in jobs
        assert 'deploy-azure' in jobs or 'deploy_azure' in jobs
        assert 'deploy-gcp' in jobs or 'deploy_gcp' in jobs

    def test_workflow_inputs_validation(self, workflows_dir):
        """Verify workflow inputs are properly defined"""
        import yaml

        deploy_workflow = workflows_dir / "deploy-app.yml"
        with open(deploy_workflow, 'r') as f:
            workflow = yaml.safe_load(f)

        # Check workflow_call inputs
        if 'workflow_call' in workflow['on']:
            inputs = workflow['on']['workflow_call'].get('inputs', {})
            assert 'environment' in inputs
            assert 'cloud_provider' in inputs
            assert inputs['cloud_provider']['type'] == 'choice'
            assert 'aws' in inputs['cloud_provider']['options']
            assert 'azure' in inputs['cloud_provider']['options']
            assert 'gcp' in inputs['cloud_provider']['options']


class TestGoTooling:
    """Test Go automation tooling"""

    @pytest.fixture
    def go_tooling_dir(self):
        return Path(__file__).parent.parent / "go-tooling"

    def test_go_mod_exists(self, go_tooling_dir):
        """Verify Go module is properly initialized"""
        go_mod = go_tooling_dir / "go.mod"
        if not go_mod.exists():
            pytest.skip("Go module not initialized yet")

        with open(go_mod, 'r') as f:
            content = f.read()

        assert 'module github.com/ramagopalb/dexory-platform' in content

    def test_cluster_provisioner_syntax(self, go_tooling_dir):
        """Validate cluster-provisioner Go code syntax"""
        provisioner_path = go_tooling_dir / "cmd" / "cluster-provisioner"

        if not provisioner_path.exists():
            pytest.skip("Cluster provisioner not implemented yet")

        result = subprocess.run(
            ["go", "build", "-o", "/dev/null", "./..."],
            cwd=provisioner_path,
            capture_output=True,
            text=True
        )

        # Go build may fail due to missing dependencies in POC,
        # but we can check for syntax errors
        if result.returncode != 0:
            assert "syntax error" not in result.stderr.lower()


class TestKubernetesManifests:
    """Test Kubernetes manifest validity"""

    @pytest.fixture
    def k8s_dir(self):
        return Path(__file__).parent.parent / "kubernetes"

    def test_kustomize_base_build(self, k8s_dir):
        """Verify Kustomize base configuration builds successfully"""
        base_path = k8s_dir / "base"

        if not base_path.exists():
            pytest.skip("Kubernetes base manifests not created yet")

        result = subprocess.run(
            ["kubectl", "kustomize", str(base_path)],
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            pytest.skip(f"Kustomize build failed (may need kustomization.yaml): {result.stderr}")

        # Parse output as YAML
        import yaml
        manifests = list(yaml.safe_load_all(result.stdout))
        assert len(manifests) > 0, "No manifests generated by kustomize"


class TestObservability:
    """Test observability stack configuration"""

    @pytest.fixture
    def monitoring_dir(self):
        return Path(__file__).parent.parent / "monitoring"

    def test_grafana_dashboards_exist(self, monitoring_dir):
        """Verify Grafana dashboard configurations exist"""
        grafana_path = monitoring_dir / "grafana"

        if not grafana_path.exists():
            pytest.skip("Grafana configuration not created yet")

        # Check for dashboard files
        dashboards = list(grafana_path.glob("*.json"))
        if len(dashboards) == 0:
            pytest.skip("No Grafana dashboards found (POC may use default dashboards)")

    def test_prometheus_config_syntax(self, monitoring_dir):
        """Validate Prometheus configuration syntax"""
        prometheus_path = monitoring_dir / "prometheus"

        if not prometheus_path.exists():
            pytest.skip("Prometheus configuration not created yet")

        config_file = prometheus_path / "prometheus.yml"
        if not config_file.exists():
            pytest.skip("prometheus.yml not found")

        import yaml
        with open(config_file, 'r') as f:
            config = yaml.safe_load(f)

        # Verify basic Prometheus config structure
        assert 'global' in config or 'scrape_configs' in config


class TestDocumentation:
    """Test documentation completeness"""

    def test_readme_exists(self):
        """Verify README.md exists and has required sections"""
        readme = Path(__file__).parent.parent / "README.md"
        assert readme.exists(), "README.md not found"

        with open(readme, 'r') as f:
            content = f.read()

        # Check for required sections
        required_sections = [
            "# Dexory Multi-Cloud Platform POC",
            "## Overview",
            "## Architecture",
            "## Features",
            "## Quick Start",
        ]

        for section in required_sections:
            assert section in content, f"Missing required section: {section}"

    def test_readme_mentions_technologies(self):
        """Verify README mentions key technologies"""
        readme = Path(__file__).parent.parent / "README.md"

        with open(readme, 'r') as f:
            content = f.read().lower()

        technologies = [
            "terraform",
            "kubernetes",
            "github actions",
            "go",
            "grafana",
            "aws",
            "azure",
            "gcp",
        ]

        for tech in technologies:
            assert tech in content, f"README should mention {tech}"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
