import os, json, textwrap
from app.llm_codegen import generate_sdk_code

SYSTEM_POLICY = """
You generate Python code that uses Azure SDK to CREATE or UPDATE Azure resources.
Rules:
- USE azure.identity.DefaultAzureCredential for auth (Managed Identity in Azure)
- USE azure.mgmt.* management SDKs for control-plane operations
- Implement IDEMPOTENCY: read/get first; create/update only if needed
- PRINT a final JSON via print(json.dumps({...})) with resource ids and key outputs
- NO external network calls other than Azure SDK; NO os.system; NO subprocess
- Keep the script as a single file, runnable: `python main.py`
- Fail with clear exceptions when required parameters are missing
- Prefer resource-group scope unless user specifies otherwise
- For RBAC, use azure.mgmt.authorization
- For Storage data-plane operations, you may use azure-storage-blob (if strictly necessary)
"""

class AzureServicesAgent:
    def __init__(self):
        pass

    def generate_code(self, user_message: str):
        prompt = f"""
{SYSTEM_POLICY}

User request:
{user_message}

Return ONLY valid Python code. The script should:
- Import json at top and print a final JSON with results or errors.
- Use DefaultAzureCredential().
- If subscription id is missing, try to read from environment AZURE_SUBSCRIPTION_ID.
- Do not write files; operate via SDK only.
"""
        code = generate_sdk_code(prompt)
        # A lightweight "summary" for the UI
        summary = {"note": "Generated Azure SDK script", "approx_length": len(code)}
        return code, summary
