#!/usr/bin/env python3
"""
Passo 2: Adiciona o produto escolhido à vitrine do usuário via API ShopAnalytics.
Uso:
    python "<BASE_DIR>/scripts/add_to_vitrine.py" <PRODUCT_ID> [USERNAME]
Se USERNAME não for passado, lê obrigatoriamente de <BASE_DIR>/config/vitrine_username.txt.
"""
import os
import sys
import json
import requests
from datetime import datetime

BASE_DIR = os.path.abspath(
    os.environ.get(
        "TITOK_BASE_DIR",
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    )
)
SHOPANALYTICS_KEY_FILE = os.path.join(BASE_DIR, "config", "shopanalytics_key.txt")
VITRINE_USER_FILE = os.path.join(BASE_DIR, "config", "vitrine_username.txt")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
HEADERS = {"User-Agent": "Mozilla/5.0"}

def resolve_username():
    if len(sys.argv) > 2 and sys.argv[2].strip():
        return sys.argv[2].strip()
    if os.path.exists(VITRINE_USER_FILE):
        u = open(VITRINE_USER_FILE, "r", encoding="utf-8").read().strip()
        if u:
            return u
    raise SystemExit(
        f"Username da vitrine não configurado. Salve em {VITRINE_USER_FILE} ou passe como 2º argumento."
    )

def main():
    if len(sys.argv) < 2:
        raise SystemExit("Uso: python add_to_vitrine.py <PRODUCT_ID> [USERNAME]")

    product_id = sys.argv[1].strip()
    username = resolve_username()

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
