# Microsoft Copilot Studio Integration Guide

## Overview
Deploy HCLTech Knowledge Navigator as a Microsoft 365 Copilot extension.

## Prerequisites
- Microsoft 365 E3/E5 license with Copilot
- Azure subscription
- Copilot Studio access
- API deployed to Azure App Service

## Deployment Steps

### 1. Deploy Backend API to Azure

```bash
# Login to Azure
az login

# Create resource group
az group create --name hcltech-copilot-rg --location eastus

# Deploy API to App Service
az webapp up --name hcltech-knowledge-api --resource-group hcltech-copilot-rg --runtime "PYTHON:3.11"

# Configure environment variables
az webapp config appsettings set --name hcltech-knowledge-api --resource-group hcltech-copilot-rg --settings \
  AZURE_OPENAI_API_KEY="your-key" \
  AZURE_OPENAI_ENDPOINT="your-endpoint" \
  AZURE_SEARCH_ENDPOINT="your-search-endpoint" \
  AZURE_SEARCH_API_KEY="your-search-key"
```

### 2. Register App in Azure AD

```bash
# Create app registration
az ad app create --display-name "HCLTech Knowledge Navigator" \
  --sign-in-audience AzureADMyOrg

# Add API permissions
# - Microsoft Graph: Sites.Read.All
# - Microsoft Graph: Files.Read.All
# - Microsoft Graph: Mail.Send
```

### 3. Configure Copilot Studio

1. **Go to Copilot Studio**: https://copilotstudio.microsoft.com
2. **Create New Copilot**:
   - Name: HCLTech Knowledge Navigator
   - Description: Enterprise knowledge assistant
3. **Import Manifest**:
   - Upload `copilot-manifest.json`
4. **Configure Actions**:
   - Add API endpoint: `https://hcltech-knowledge-api.azurewebsites.net`
   - Configure authentication (Azure AD)
5. **Test in Copilot Studio**
6. **Publish to Organization**

### 4. Enable in Microsoft Teams

```bash
# Package as Teams app
# Create manifest.json for Teams
{
  "manifestVersion": "1.16",
  "id": "hcltech-knowledge-navigator",
  "version": "1.0.0",
  "name": {
    "short": "Knowledge Navigator",
    "full": "HCLTech Knowledge Navigator"
  },
  "description": {
    "short": "Enterprise knowledge assistant",
    "full": "RAG-powered knowledge search across SharePoint, Teams, and documents"
  },
  "developer": {
    "name": "HCLTech",
    "websiteUrl": "https://hcltech.com",
    "privacyUrl": "https://hcltech.com/privacy",
    "termsOfUseUrl": "https://hcltech.com/terms"
  },
  "icons": {
    "color": "icon-color.png",
    "outline": "icon-outline.png"
  },
  "accentColor": "#0078D4",
  "bots": [
    {
      "botId": "your-bot-id",
      "scopes": ["personal", "team", "groupchat"]
    }
  ],
  "permissions": ["identity", "messageTeamMembers"],
  "validDomains": ["hcltech-knowledge-api.azurewebsites.net"]
}
```

### 5. Configure Graph Connectors (Optional)

For enhanced search across all Microsoft 365 content:

```bash
# Create Graph Connector
az rest --method POST --uri "https://graph.microsoft.com/v1.0/external/connections" \
  --body '{
    "id": "hcltech-knowledge",
    "name": "HCLTech Knowledge Base",
    "description": "Enterprise knowledge from all sources"
  }'
```

## Testing

### Test in Copilot Studio
1. Open Copilot Studio test panel
2. Try queries:
   - "What is the remote work policy?"
   - "Generate onboarding checklist for Software Engineer"
   - "Summarize this meeting transcript"

### Test in Teams
1. Install app in Teams
2. Start chat with Knowledge Navigator bot
3. Test all conversation starters

### Test in Microsoft 365 Copilot
1. Open any Microsoft 365 app (Word, Teams, Outlook)
2. Invoke Copilot
3. Use "@Knowledge Navigator" to invoke your copilot

## Monitoring

```bash
# View API logs
az webapp log tail --name hcltech-knowledge-api --resource-group hcltech-copilot-rg

# View metrics
az monitor metrics list --resource hcltech-knowledge-api --metric-names Requests
```

## Security

1. **Enable Authentication**:
   ```bash
   az webapp auth update --name hcltech-knowledge-api \
     --resource-group hcltech-copilot-rg \
     --enabled true \
     --action LoginWithAzureActiveDirectory
   ```

2. **Configure CORS**:
   ```bash
   az webapp cors add --name hcltech-knowledge-api \
     --resource-group hcltech-copilot-rg \
     --allowed-origins "https://teams.microsoft.com"
   ```

3. **Enable HTTPS Only**:
   ```bash
   az webapp update --name hcltech-knowledge-api \
     --resource-group hcltech-copilot-rg \
     --https-only true
   ```

## Troubleshooting

### Issue: Copilot not responding
- Check API health: `https://hcltech-knowledge-api.azurewebsites.net/api/health`
- Verify Azure AD authentication
- Check Copilot Studio logs

### Issue: No search results
- Verify Azure AI Search index has documents
- Check API logs for errors
- Test search endpoint directly

### Issue: Actions not working
- Verify action endpoints in manifest
- Check API permissions
- Test actions endpoint: `POST /api/actions/execute`

## Cost Optimization

- Use Azure App Service Basic tier for development
- Scale to Standard/Premium for production
- Enable autoscaling based on requests
- Monitor Azure OpenAI token usage

## Next Steps

1. ✅ Deploy API to Azure
2. ✅ Configure Copilot Studio
3. ✅ Test in Teams
4. ✅ Publish to organization
5. ✅ Monitor usage and feedback
6. ✅ Iterate based on user needs

---

**Support**: copilot-support@hcltech.com
**Documentation**: https://docs.hcltech.com/knowledge-navigator
