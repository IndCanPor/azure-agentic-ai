import os
from typing import Optional

# Support either OpenAI or Azure OpenAI via the official 'openai' client.
# Users must set environment variables accordingly.

def generate_sdk_code(prompt: str) -> str:
    # Try Azure OpenAI first
    azure_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    azure_key = os.getenv("AZURE_OPENAI_API_KEY")
    azure_deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o-mini")
    if azure_endpoint and azure_key:
        from openai import AzureOpenAI
        client = AzureOpenAI(
            api_key=azure_key,
            azure_endpoint=azure_endpoint,
            api_version="2024-06-01"
        )
        resp = client.chat.completions.create(
            model=azure_deployment,
            messages=[
                {"role":"system","content":"You are a code generator that outputs ONLY Python code."},
                {"role":"user","content":prompt}
            ],
            temperature=0
        )
        return resp.choices[0].message.content

    # Fall back to OpenAI
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        # As a developer UX: return a minimal placeholder code if no key found
        return f"""
import json
print(json.dumps({{"error":"No LLM key configured. Set OPENAI_API_KEY or AZURE_OPENAI_* env vars."}}))
"""
    from openai import OpenAI
    client = OpenAI(api_key=key)
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role":"system","content":"You are a code generator that outputs ONLY Python code."},
            {"role":"user","content":prompt}
        ],
        temperature=0
    )
    return resp.choices[0].message.content
