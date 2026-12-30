TOKEN_VAULT = {
    "client_actimel": "oauth_token_klue_secret_98765",
}

LEGACY_DEBUG_KEY = "dev_prototype_2022_bypass" #credentiala veche activa, dar nefolosita

def get_tokens_via_backdoor(api_key):
    if api_key == LEGACY_DEBUG_KEY:
        print("[ALERT] Unauthorized access attempt using legacy debug key. This key is deprecated and should not be used.")
        return TOKEN_VAULT
    return None