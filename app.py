import os
from typing import List, Dict, Any
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from dotenv import load_dotenv

from azure.identity import DefaultAzureCredential
from azure.mgmt.resource import SubscriptionClient, ResourceManagementClient
import httpx

load_dotenv()

# --- (optional) Azure OpenAI summarization toggle ---
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")  # e.g. https://<name>.openai.azure.com
AZURE_OPENAI_DEPLOY   = os.getenv("AZURE_OPENAI_DEPLOY")    # e.g. gpt-4o
AZURE_OPENAI_APIKEY   = os.getenv("AZURE_OPENAI_APIKEY")    # PoC only; prod prefers OAuth/MI

def use_aoai() -> bool:
    return bool(AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_DEPLOY and AZURE_OPENAI_APIKEY)

app = FastAPI(title="AZ Servant — Walking Skeleton (subs & rgs)")

def cred():
    """
    Local PoC: use az login token cache via AzureCliCredential inside DefaultAzureCredential.
    Managed Identity is excluded on local to avoid accidental use.
    """
    return DefaultAzureCredential(exclude_managed_identity_credential=True)

# ---------- Pydantic models ----------
class SubscriptionOut(BaseModel):
    id: str
    name: str

class ResourceGroupOut(BaseModel):
    id: str
    name: str
    location: str
    tags: Dict[str, Any] | None = None

class ScopesOut(BaseModel):
    subscriptions: List[SubscriptionOut]
    resourceGroups: List[ResourceGroupOut]

# ---------- (optional) summarization ----------
async def summarize_with_aoai(payload: dict) -> str | None:
    if not use_aoai():
        return None
    url = f"{AZURE_OPENAI_ENDPOINT}/openai/deployments/{AZURE_OPENAI_DEPLOY}/chat/completions?api-version=2024-08-01-preview"
    body = {
        "messages": [
            {"role": "system", "content": "Summarize subscriptions and resource groups for a DevOps engineer. Be concise."},
            {"role": "user", "content": f"{payload}"}
        ],
        "temperature": 0.2,
        "max_tokens": 200
    }
    headers = {"Content-Type": "application/json", "api-key": AZURE_OPENAI_APIKEY}
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.post(url, json=body, headers=headers)
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]

# ---------- endpoints ----------
@app.get("/me/subscriptions", response_model=List[SubscriptionOut])
def list_subscriptions():
    subs = SubscriptionClient(cred()).subscriptions.list()
    out: List[SubscriptionOut] = []
    for s in subs:
        out.append(SubscriptionOut(id=f"/subscriptions/{s.subscription_id}", name=s.display_name or s.subscription_id))
    if not out:
        raise HTTPException(403, "구독이 없습니다. az login 계정/테넌트를 확인하세요.")
    return out

@app.get("/me/resource-groups", response_model=List[ResourceGroupOut])
def list_resource_groups(subscription_id: str = Query(..., description="GUID 또는 /subscriptions/<id> 형식")):
    sub_id = subscription_id.strip()
    if not sub_id.startswith("/subscriptions/"):
        sub_id = f"/subscriptions/{sub_id}"
    sub_guid = sub_id.split("/")[2]
    rgc = ResourceManagementClient(cred(), sub_guid)
    rgs = rgc.resource_groups.list()
    return [
        ResourceGroupOut(
            id=f"/subscriptions/{sub_guid}/resourceGroups/{rg.name}",
            name=rg.name,
            location=rg.location,
            tags=getattr(rg, "tags", None) or None
        )
        for rg in rgs
    ]

@app.get("/me/scopes", response_model=ScopesOut)
async def list_scopes():
    subscriptions = list_subscriptions()
    all_rgs: List[ResourceGroupOut] = []
    for sub in subscriptions:
        sub_guid = sub.id.split("/")[2]
        all_rgs.extend(list_resource_groups(sub_guid))
    payload = {"subscriptions": [s.model_dump() for s in subscriptions],
               "resourceGroups": [rg.model_dump() for rg in all_rgs]}
    _summary = await summarize_with_aoai(payload)  # front-end may use this separately
    return ScopesOut(subscriptions=subscriptions, resourceGroups=all_rgs)

@app.get("/healthz")
def healthz():
    return {"ok": True}
