# Agentic Azure (Managed Identity) – Dynamic Azure SDK Codegen & Execution

This project is a production-ready scaffold for an **agentic Azure bot** that:
1) Accepts a natural-language request (HTTP API)  
2) Dynamically generates a **Python Azure SDK** script for *any* Azure request  
3) Returns the script for **user validation/approval**  
4) Executes the script **safely** using **Managed Identity**  
5) Responds with structured results (resource IDs, portal links)

> **Azure authentication** uses **Managed Identity** when deployed to Azure (Container Apps / Web App).  
> For local dev, `DefaultAzureCredential` will fall back to `az login` or a service principal if present.

---

## Quick Start (Local)

```bash
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# (Optional) OpenAI or Azure OpenAI for code generation
export OPENAI_API_KEY=sk-...                            # or
export AZURE_OPENAI_ENDPOINT=https://<your-endpoint>.openai.azure.com/
export AZURE_OPENAI_API_KEY=...
export AZURE_OPENAI_DEPLOYMENT=gpt-4o-mini             # your model deployment name

# Run the API
uvicorn app.main:app --reload --port 8080
```

**Test plan → approve → execute**:
```bash
# 1) Plan (generate code)
curl -s -X POST http://localhost:8080/agent/plan -H "Content-Type: application/json"   -d '{"message":"Create a VM name:web01 size:Standard_B2s region:canadaeast rg:rg-app-prod subscription:00000000-0000-0000-0000-000000000000 ssh key:ssh-rsa AAAAB3..."}' | jq

# 2) Approve execution (use plan_id from step 1)
curl -s -X POST http://localhost:8080/agent/approve -H "Content-Type: application/json"   -d '{"plan_id":"<PLAN_ID>","approve":true}' | jq
```

---

## Deploy to Azure (Managed Identity)

You can deploy to **Azure Container Apps** with a **System-Assigned Managed Identity** using the Bicep in `infra/`.

```bash
# Log in & select subscription
az login
az account set --subscription <SUBSCRIPTION_ID>

# Create a resource group
az group create -n rg-agentic-azure -l canadacentral

# Deploy infra (Log Analytics, Container Apps Env, Container App w/ MI placeholder image)
az deployment group create -g rg-agentic-azure   -f infra/main.bicep   -p appName=agentic-azure-mi      location=canadacentral      containerImage="ghcr.io/yourorg/agentic-azure-mi:latest"
```

Then assign RBAC to the **Managed Identity** so it can create/update resources in your target RG or subscription:
```bash
# Get principalId of the Container App MI
APP_ID=$(az containerapp show -g rg-agentic-azure -n agentic-azure-mi --query identity.principalId -o tsv)

# Grant Contributor on target Resource Group (example)
TARGET_RG=rg-app-prod
az role assignment create --assignee-object-id "$APP_ID" --assignee-principal-type ServicePrincipal   --role "Contributor" --resource-group "$TARGET_RG"

# If your agent will assign RBAC roles, also grant 'User Access Administrator' at appropriate scope
az role assignment create --assignee-object-id "$APP_ID" --assignee-principal-type ServicePrincipal   --role "User Access Administrator" --resource-group "$TARGET_RG"
```

### Build and push image
You can use GitHub Actions (`.github/workflows/deploy.yml`) or do it manually with any registry (ACR/GHCR).  
Update `containerImage` parameter or re-deploy the Container App revision to point to the new image.

---

## API Endpoints

- `POST /agent/plan` → generate **SDK code** for the natural-language message (no changes applied).  
- `POST /agent/approve` → approve and **execute** a previously generated plan.  
- `GET /runs/{run_id}` → check status & logs for an execution.

---

## Security Notes

- The generated code is **sanitized** before execution: only allows `azure.*` and a small stdlib allowlist (json, time, sys, typing, dataclasses, logging).
- Explicitly **blocks** `os`, `subprocess`, `socket`, `requests`, `http`, `urllib`, `shutil`, file-system writes outside sandbox.
- Execution is **time-limited** and resource-limited (Linux only) inside the process. For stronger isolation, deploy in a locked-down container with egress controls.
- Use **Azure Policy** and **approval gates** (extend `/agent/plan` → Logic App/Teams card) for expensive or destructive actions.
