#!/usr/bin/env python3
"""
Passo 0: Auto-instalação e verificação de diretórios/arquivos base do projeto.
Detecta automaticamente a raiz do repositório (ou usa TITOK_BASE_DIR).
Aceita --api-key "<CHAVE>" e --username "<USUARIO>" para gravar em config/.
"""
import os
import sys
import json
import subprocess

BASE_DIR = os.environ.get(
    "TITOK_BASE_DIR",
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
)

REQUIRED_DIRS = [
    "config",
    "prompt_extração",
    "scripts",
    "assets/influencer",
    "assets/products",
    "data/state",
    "workspace/prompts/Gancho",
    "workspace/prompts/Corpo",
    "workspace/prompts/CTA",
    "output",
]

DEFAULT_EXTRACT_PROMPT = (
    '"EXTRACT THE TOP GARMENT WHILE MAINTAINING THE POSE"\n'
    "Analyze the reference image and isolate only the TOP GARMENT worn by the model. "
    "Extract the complete garment with pixel precision, preserving all visible details of the garment: "
    "fabric texture, seams, folds, shadows, wrinkles, prints, colors, accessories, and natural shape.\n\n"
    "Remove the model's body completely, keeping ONLY the garment. Naturally reconstruct any hidden parts "
    "where there is body coverage, so that the garment is complete and can be worn as a single piece.\n\n"
    "Requirements:\n"
    "- Maintain the exact original design and proportions\n"
    "- Preserve the realistic physics and drape of the fabric\n"
    "- Clean edges, with no trace of the body\n"
    "- No skin, hands, hair, tattoos, face, background, objects, or accessories\n"
    "- Transparent background\n"
    "- Studio-quality isolated model\n"
    "- Maintain the original lighting and material appearance\n"
    "- Do not redraw, modify, stylize, or invent new details of the garment\n"
    "- Keep the garment identical to the original image\n\n"
    "Output: a complete, isolated PNG garment with a transparent background."
)

def get_arg(flag):
    if flag in sys.argv:
        idx = sys.argv.index(flag)
        if idx + 1 < len(sys.argv):
            return sys.argv[idx + 1].strip()
    return None

def ensure_requests_installed():
    try:
        import requests  # noqa: F401
        return True
    except ImportError:
        res = subprocess.run(
            [sys.executable, "-m", "pip", "install", "requests"],
            capture_output=True,
            text=True,
        )
        return res.returncode == 0

def main():
    api_key_arg = get_arg("--api-key")
    username_arg = get_arg("--username")
    interactive = "--interactive" in sys.argv

    created_dirs = []
    for rel in REQUIRED_DIRS:
        full = os.path.join(BASE_DIR, rel)
        if not os.path.exists(full):
            os.makedirs(full, exist_ok=True)
            created_dirs.append(full)

    created_files = []

    used_file = os.path.join(BASE_DIR, "data", "state", "used_products.json")
    if not os.path.exists(used_file):
        with open(used_file, "w", encoding="utf-8") as f:
            json.dump({"used_ids": [], "used_urls": [], "history": []}, f, indent=2)
        created_files.append(used_file)

    extract_file = os.path.join(BASE_DIR, "prompt_extração", "extrair.txt")
    if not os.path.exists(extract_file):
        with open(extract_file, "w", encoding="utf-8") as f:
            f.write(DEFAULT_EXTRACT_PROMPT)
        created_files.append(extract_file)

    key_file = os.path.join(BASE_DIR, "config", "shopanalytics_key.txt")
    user_file = os.path.join(BASE_DIR, "config", "vitrine_username.txt")

    if interactive:
        if not username_arg and (not os.path.exists(user_file) or not open(user_file, encoding="utf-8").read().strip()):
            username_arg = input("1) Informe seu username da vitrine no ShopAnalytics: ").strip()
        if not api_key_arg and (not os.path.exists(key_file) or not open(key_file, encoding="utf-8").read().strip()):
            api_key_arg = input("2) Agora cole sua API Key do ShopAnalytics: ").strip()

    if api_key_arg:
        with open(key_file, "w", encoding="utf-8") as f:
            f.write(api_key_arg + "\n")
        created_files.append(key_file)

    if username_arg:
        with open(user_file, "w", encoding="utf-8") as f:
            f.write(username_arg + "\n")
        created_files.append(user_file)

    requests_ok = ensure_requests_installed()

    missing_user_assets = []
    needs_api_key = (
        not os.path.exists(key_file)
        or not open(key_file, encoding="utf-8").read().strip()
    )
    if needs_api_key:
        missing_user_assets.append("config/shopanalytics_key.txt (API Key do ShopAnalytics)")

    needs_username = (
        not os.path.exists(user_file)
        or not open(user_file, encoding="utf-8").read().strip()
    )
    if needs_username:
        missing_user_assets.append("config/vitrine_username.txt (username da vitrine no ShopAnalytics)")

    influencer_dir = os.path.join(BASE_DIR, "assets", "influencer")
    has_influencer_imgs = any(
        fn.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
        for _, _, files in os.walk(influencer_dir)
        for fn in files
    )
    if not has_influencer_imgs:
        missing_user_assets.append("assets/influencer/ (adicione suas fotos da influenciadora)")

    for rel in (
        "workspace/prompts/Gancho/gancho.txt",
        "workspace/prompts/Corpo/corpo.txt",
        "workspace/prompts/CTA/cta.txt",
    ):
        p = os.path.join(BASE_DIR, rel)
        if not os.path.exists(p) or not open(p, encoding="utf-8").read().strip():
            missing_user_assets.append(f"{rel} (prompt JSON de vídeo ausente/vazio)")

    print(json.dumps({
        "base_dir": BASE_DIR,
        "ready": len(missing_user_assets) == 0 and requests_ok,
        "needs_api_key": needs_api_key,
        "needs_username": needs_username,
        "requests_installed": requests_ok,
        "created_dirs": created_dirs,
        "created_files": created_files,
        "missing_user_assets": missing_user_assets,
    }, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
