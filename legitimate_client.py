import httpx
from saas_backend import TOKEN_VAULT

token = TOKEN_VAULT["client_actimel"]
headers = {
    "Authorization": f"Bearer {token}",
    "X-Simulated-IP": "10.0.0.50"
}

print("[INFO] Synchronizing opportunity data with CRM server...")
response = httpx.get("http://127.0.0.1:5001/services/data/v64.0/query?q=Opportunity", headers=headers)
print(f"[INFO] CRM server response:", response.json())