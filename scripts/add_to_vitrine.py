#!/usr/bin/env python3
"""
Passo 2: Adiciona o produto escolhido à vitrine do usuário via API ShopAnalytics.
Lê a chave de config/shopanalytics_key.txt e o username de config/vitrine_username.txt
(ou aceita [USERNAME] como 2º argumento).
Uso:
    python scripts/add_to_vitrine.py <PRODUCT_ID> [USERNAME]
"""
import os
import sys
import json
import requests
from datetime import datetime

BASE_DIR = os.environ.get(
    "TITOK_BASE_DIR",
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
)
SHOPANALYTICS_KEY_FILE = os.path.join(BASE_DIR, "config", "shopanalytics_key.txt")
VITRINE_USERNAME_FILE = os.path.join(BASE_DIR, "config", "vitrine_username.txt")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
HEADERS = {"User-Agent": "Mozilla/5.0"}

def main():
    if len(sys.argv) < 2:
        raise SystemExit("Uso: python add_to_vitrine.py <PRODUCT_ID> [USERNAME]")

    product_id = sys.argv[1].strip()
    if len(sys.argv) > 2:
        username = sys.argv[2].strip()
    elif os.path.exists(VITRINE_USERNAME_FILE):
        with open(VITRINE_USERNAME_FILE, "r", encoding="utf-8") as f:
            username = f.read().strip()
    else:
        raise SystemExit(
            "Username da vitrine não encontrado. Informe via argumento ou salve em config/vitrine_username.txt."
        )

    with open(SHOPANALYTICS_KEY_FILE, "r", encoding="utf-8") as f:
        api_key = f.read().strip()

    url = "https://ia.shopanalytics.shop/api/top-sellers"
    params = {
        "vitrine_action": "add",
        "product_id": product_id,
        "username": username,
        "api_key": api_key,
    }

    resp = requests.get(url, params=params, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    try:
        payload = resp.json()
    except ValueError:
        payload = {"status_code": resp.status_code, "raw_text": resp.text}

    result = {
        "product_id": product_id,
        "username": username,
        "status_code": resp.status_code,
        "added_at": datetime.now().isoformat(),
        "response": payload,
    }

    out_dir = os.path.join(OUTPUT_DIR, product_id)
    if os.path.isdir(out_dir):
        with open(os.path.join(out_dir, "vitrine_result.json"), "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)

    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
