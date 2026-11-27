#!/usr/bin/env python3
"""
Passo 1 (Em Escala): Busca o próximo Top Seller inédito no ShopAnalytics.
- Detecta automaticamente a raiz do repositório (ou usa TITOK_BASE_DIR)
- Faz GET direto no JSON bruto (sem WebFetch)
- Exclui peças longas/alongadas/volumosas que prejudicam a fidelidade da imagem combinada
- Verifica histórico permanente (used_products.json, last_product.json, output/, assets/products/)
- Registra o produto escolhido imediatamente para nunca repetir
- Cria pastas isoladas em assets/products/{PRODUCT_ID}/ e output/{PRODUCT_ID}/
- Baixa original.webp e salva meta.json + produto_info.json
"""
import os
import json
import unicodedata
import requests
from datetime import datetime

BASE_DIR = os.environ.get(
    "TITOK_BASE_DIR",
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
)
SHOPANALYTICS_KEY_FILE = os.path.join(BASE_DIR, "config", "shopanalytics_key.txt")
STATE_DIR = os.path.join(BASE_DIR, "data", "state")
USED_PRODUCTS_FILE = os.path.join(STATE_DIR, "used_products.json")
LAST_PRODUCT_FILE = os.path.join(STATE_DIR, "last_product.json")
ASSETS_PRODUCTS_DIR = os.path.join(BASE_DIR, "assets", "products")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

HEADERS = {"User-Agent": "Mozilla/5.0"}

BLOCKED_LONG_KEYWORDS = [
    "sobretudo",
    "trench",
    "vestido",
    "macacao",
    "macaquinho",
    "poncho",
    "kimono",
    "quimono",
    "capa",
    "parka",
    "camisao",
    "tunica",
    "alongad",
    "comprido",
    "comprida",
    "midi",
    "maxi",
    "casaco",
    "cardigan",
    "cardiga",
    "casaqueto",
    "bobojaco",
    "puffer",
    "teddy",
    "morcego",
    "blusa longa",
    "camisa longa",
    "jaqueta longa",
    "blazer longo",
    "colete longo",
    "bata longa",
    "saia longa",
]

def normalize_text(text):
    nfkd = unicodedata.normalize("NFKD", text or "")
    return "".join(c for c in nfkd if not unicodedata.combining(c)).lower()

def is_blocked_long_garment(title):
    norm = normalize_text(title)
    for kw in BLOCKED_LONG_KEYWORDS:
        if kw in norm:
            return True, kw
    return False, None

def load_used_products():
    data = {"used_ids": [], "used_urls": [], "history": []}
    if os.path.exists(USED_PRODUCTS_FILE):
        with open(USED_PRODUCTS_FILE, "r", encoding="utf-8") as f:
            loaded = json.load(f)
            data["used_ids"] = list(loaded.get("used_ids", []))
            data["used_urls"] = list(loaded.get("used_urls", []))
            data["history"] = list(loaded.get("history", []))

    used_ids = set(data["used_ids"])
    used_urls = set(data["used_urls"])

    if os.path.exists(LAST_PRODUCT_FILE):
        with open(LAST_PRODUCT_FILE, "r", encoding="utf-8") as f:
            last_id = json.load(f).get("last_product_id")
            if last_id:
                used_ids.add(last_id)

    for folder in (OUTPUT_DIR, ASSETS_PRODUCTS_DIR):
        if os.path.exists(folder):
            for entry in os.listdir(folder):
                if os.path.isdir(os.path.join(folder, entry)):
                    used_ids.add(entry)

    data["used_ids"] = sorted(used_ids)
    data["used_urls"] = sorted(used_urls)
    return data

def save_used_product(used_data, product):
    pid = product["id"]
    purl = product.get("url")
    if pid not in used_data["used_ids"]:
        used_data["used_ids"].append(pid)
    if purl and purl not in used_data["used_urls"]:
        used_data["used_urls"].append(purl)

    used_data["history"].append({
        "id": pid,
        "title": product.get("title"),
        "url": purl,
        "price": product.get("price"),
        "growthPercent": product.get("growthPercent"),
        "used_at": datetime.now().isoformat(),
    })

    os.makedirs(STATE_DIR, exist_ok=True)
    with open(USED_PRODUCTS_FILE, "w", encoding="utf-8") as f:
        json.dump(used_data, f, indent=2, ensure_ascii=False)
    with open(LAST_PRODUCT_FILE, "w", encoding="utf-8") as f:
        json.dump({
            "last_product_id": pid,
            "updated_at": datetime.now().isoformat(),
            "total_used": len(used_data["used_ids"]),
        }, f, indent=2, ensure_ascii=False)

def main():
    with open(SHOPANALYTICS_KEY_FILE, "r", encoding="utf-8") as f:
        api_key = f.read().strip()

    api_url = (
        "https://ia.shopanalytics.shop/api/top-sellers"
        "?timeframe=30d"
        "&parent_category=Roupas+femininas+e+roupas+%C3%ADntimas+femininas"
        "&category=Pe%C3%A7as+femininas+para+parte+superior"
        "&price_range=50-100"
        "&sales_range=1000%2B"
        "&limit=50"
        f"&api_key={api_key}"
    )

    resp = requests.get(api_url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    payload = resp.json()
    if not payload.get("success"):
        raise RuntimeError(f"ShopAnalytics retornou erro: {payload}")

    used_data = load_used_products()
    used_ids = set(used_data["used_ids"])
    used_urls = set(used_data["used_urls"])

    growing = [p for p in payload["products"] if p.get("growthPercent", 0) > 0]
    growing.sort(key=lambda x: x["growthPercent"], reverse=True)

    available = []
    skipped_long = 0
    for p in growing:
        if p.get("id") in used_ids or (p.get("url") and p.get("url") in used_urls):
            continue
        blocked, _ = is_blocked_long_garment(p.get("title", ""))
        if blocked:
            skipped_long += 1
            continue
        available.append(p)

    if not available:
        raise RuntimeError(
            f"Nenhum produto inédito elegível encontrado (de {len(growing)} em crescimento; "
            f"{skipped_long} ignorados por serem peças longas/volumosas). "
            "Aumente o limit ou ajuste os filtros."
        )

    product = available[0]
    pid = product["id"]
    save_used_product(used_data, product)

    cat_dir = os.path.join(ASSETS_PRODUCTS_DIR, pid)
    out_dir = os.path.join(OUTPUT_DIR, pid)
    for d in (
        cat_dir,
        os.path.join(out_dir, "imagens"),
        os.path.join(out_dir, "prompts_usados"),
        os.path.join(out_dir, "videos_brutos"),
    ):
        os.makedirs(d, exist_ok=True)

    original_img = os.path.join(cat_dir, "original.webp")
    img_resp = requests.get(product["img"], headers=HEADERS, timeout=60)
    img_resp.raise_for_status()
    with open(original_img, "wb") as f:
        f.write(img_resp.content)

    now = datetime.now().isoformat()
    meta_file = os.path.join(cat_dir, "meta.json")
    with open(meta_file, "w", encoding="utf-8") as f:
        json.dump({"product": product, "fetched_at": now}, f, indent=2, ensure_ascii=False)

    info_file = os.path.join(out_dir, "produto_info.json")
    with open(info_file, "w", encoding="utf-8") as f:
        json.dump(
            {"product_id": pid, "processed_at": now, "shopanalytics_data": product},
            f,
            indent=2,
            ensure_ascii=False,
        )

    print(json.dumps({
        "product_id": pid,
        "title": product.get("title"),
        "price": product.get("price"),
        "growthPercent": product.get("growthPercent"),
        "img_url": product.get("img"),
        "original_image_path": original_img,
        "catalog_dir": cat_dir,
        "output_dir": out_dir,
        "skipped_long_garments": skipped_long,
        "total_used": len(used_data["used_ids"]),
        "remaining_unused": len(available) - 1,
    }, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
