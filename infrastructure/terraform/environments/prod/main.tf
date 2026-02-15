# Production Environment - Azure AKS
# Provisions infrastructure for production environment

terraform {
  required_version = ">= 1.0"

  backend "azurerm" {
    # Configure backend for state storage
    # resource_group_name  = "tfstate-rg"
    # storage_account_name = "tfstateXXXXX"
    # container_name       = "tfstate"
    # key                  = "prod.terraform.tfstate"
  }

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0"
    }
  }
}

provider "azurerm" {
  features {}
}

# Use AKS cluster module
module "aks_cluster" {
  source = "../../modules/aks-cluster"

  resource_group_name = "travel-sentinel-prod-rg"
  location            = "eastus"
  cluster_name        = "travel-sentinel-prod-aks"
  node_count          = 3  # 3 nodes for HA
  vm_size             = "Standard_D2s_v3"  # Production-grade VMs
  environment         = "prod"
}

# Azure OpenAI for production LLM
resource "azurerm_cognitive_account" "openai" {
  name                = "travel-sentinel-openai-prod"
  location            = "eastus"
  resource_group_name = "travel-sentinel-prod-rg"
  kind                = "OpenAI"
  sku_name            = "S0"

  tags = {
    Environment = "prod"
    Project     = "travel-readiness-sentinel"
  }
}

# Azure Container Registry (ACR) for Docker images
resource "azurerm_container_registry" "acr" {
  name                = "travelsentinelprodacr"
  resource_group_name = "travel-sentinel-prod-rg"
  location            = "eastus"
  sku                 = "Standard"
  admin_enabled       = true

  tags = {
    Environment = "prod"
    Project     = "travel-readiness-sentinel"
  }
}

# Outputs
output "kube_config_command" {
  value = "az aks get-credentials --resource-group travel-sentinel-prod-rg --name ${module.aks_cluster.cluster_name}"
}

output "cluster_endpoint" {
  value = module.aks_cluster.cluster_endpoint
}

output "openai_endpoint" {
  value = azurerm_cognitive_account.openai.endpoint
}

output "acr_login_server" {
  value = azurerm_container_registry.acr.login_server
}
