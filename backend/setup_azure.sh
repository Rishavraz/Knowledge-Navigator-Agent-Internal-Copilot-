#!/bin/bash
# infra/setup_azure.sh
# ─────────────────────────────────────────────────────────────────────────────
# Run this ONCE to provision all Azure resources needed for the project.
# Prerequisites: Azure CLI installed + logged in (az login)
# ─────────────────────────────────────────────────────────────────────────────

set -e

RESOURCE_GROUP="rg-knowledge-navigator"
LOCATION="eastus"
SEARCH_SERVICE="kn-search-$(date +%s)"
OPENAI_SERVICE="kn-openai-$(date +%s)"
STORAGE_ACCOUNT="knstorage$(date +%s | tail -c 8)"

echo "🚀 Provisioning Azure resources for HCLTech Knowledge Navigator..."

# ── Resource Group ────────────────────────────────────────────────────────
echo "📦 Creating resource group: $RESOURCE_GROUP"
az group create --name $RESOURCE_GROUP --location $LOCATION

# ── Azure AI Search (Standard tier for semantic search) ──────────────────
echo "🔍 Creating Azure AI Search service: $SEARCH_SERVICE"
az search service create \
  --name $SEARCH_SERVICE \
  --resource-group $RESOURCE_GROUP \
  --sku standard \
  --location $LOCATION \
  --partition-count 1 \
  --replica-count 1

# Get search endpoint and key
SEARCH_ENDPOINT="https://${SEARCH_SERVICE}.search.windows.net"
SEARCH_KEY=$(az search admin-key show --service-name $SEARCH_SERVICE --resource-group $RESOURCE_GROUP --query primaryKey -o tsv)

echo "  ✅ Search endpoint: $SEARCH_ENDPOINT"

# ── Azure OpenAI ──────────────────────────────────────────────────────────
echo "🤖 Creating Azure OpenAI service: $OPENAI_SERVICE"
az cognitiveservices account create \
  --name $OPENAI_SERVICE \
  --resource-group $RESOURCE_GROUP \
  --kind OpenAI \
  --sku S0 \
  --location $LOCATION \
  --yes

# Deploy GPT-4o
echo "  Deploying GPT-4o model..."
az cognitiveservices account deployment create \
  --name $OPENAI_SERVICE \
  --resource-group $RESOURCE_GROUP \
  --deployment-name gpt-4o \
  --model-name gpt-4o \
  --model-version "2024-05-13" \
  --model-format OpenAI \
  --sku-capacity 10 \
  --sku-name Standard

# Deploy text-embedding-3-large
echo "  Deploying text-embedding-3-large..."
az cognitiveservices account deployment create \
  --name $OPENAI_SERVICE \
  --resource-group $RESOURCE_GROUP \
  --deployment-name text-embedding-3-large \
  --model-name text-embedding-3-large \
  --model-version "1" \
  --model-format OpenAI \
  --sku-capacity 10 \
  --sku-name Standard

OPENAI_ENDPOINT=$(az cognitiveservices account show --name $OPENAI_SERVICE --resource-group $RESOURCE_GROUP --query "properties.endpoint" -o tsv)
OPENAI_KEY=$(az cognitiveservices account keys list --name $OPENAI_SERVICE --resource-group $RESOURCE_GROUP --query "key1" -o tsv)

echo "  ✅ OpenAI endpoint: $OPENAI_ENDPOINT"

# ── Write .env ────────────────────────────────────────────────────────────
echo "📝 Writing .env file..."
cat > backend/.env << EOF
AZURE_OPENAI_ENDPOINT=${OPENAI_ENDPOINT}
AZURE_OPENAI_API_KEY=${OPENAI_KEY}
AZURE_OPENAI_API_VERSION=2024-02-15-preview
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4o
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=text-embedding-3-large

AZURE_SEARCH_ENDPOINT=${SEARCH_ENDPOINT}
AZURE_SEARCH_API_KEY=${SEARCH_KEY}
AZURE_SEARCH_INDEX_NAME=knowledge-navigator-index
EOF

echo ""
echo "═══════════════════════════════════════════════════════"
echo "✅ ALL AZURE RESOURCES CREATED SUCCESSFULLY!"
echo "═══════════════════════════════════════════════════════"
echo "  Resource Group  : $RESOURCE_GROUP"
echo "  Azure AI Search : $SEARCH_ENDPOINT"
echo "  Azure OpenAI    : $OPENAI_ENDPOINT"
echo "  .env file       : backend/.env  (auto-filled)"
echo ""
echo "Next: python seed_data.py   (index sample docs)"
echo "Then: uvicorn backend.main:app --reload --port 8000"
echo "═══════════════════════════════════════════════════════"
