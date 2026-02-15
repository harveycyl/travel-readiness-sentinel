# Development Environment - Azure AKS
# Provisions infrastructure for dev environment

terraform {
  required_version = ">= 1.0"

  backend "azurerm" {
    # Configure backend for state storage
    # resource_group_name  = "tfstate-rg"
    # storage_account_name = "tfstateXXXXX"
    # container_name       = "tfstate"
    # key                  = "dev.terraform.tfstate"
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

  resource_group_name = "travel-sentinel-dev-rg"
  location            = "eastus"
  cluster_name        = "travel-sentinel-dev-aks"
  node_count          = 1  # Single node for dev
  vm_size             = "Standard_B2s"  # Smaller VM for cost savings
  environment         = "dev"
}

# Azure OpenAI (optional - for LLM backend)
# Uncomment if using Azure OpenAI instead of Ollama
# resource "azurerm_cognitive_account" "openai" {
#   name                = "travel-sentinel-openai-dev"
#   location            = "eastus"
#   resource_group_name = module.aks_cluster.resource_group_name
#   kind                = "OpenAI"
#   sku_name            = "S0"
# }

# Outputs
output "kube_config_command" {
  value = "az aks get-credentials --resource-group ${module.aks_cluster.resource_group_name} --name ${module.aks_cluster.cluster_name}"
}

output "cluster_endpoint" {
  value = module.aks_cluster.cluster_endpoint
}
