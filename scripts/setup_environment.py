#!/usr/bin/env python3
"""
Passo 0: Auto-instalação e verificação plug-and-play do projeto Titok.
Funciona mesmo quando o usuário instalou apenas o pacote da skill (sem clonar repositório):
- Usa BASE_DIR = TITOK_BASE_DIR ou ~/Titok (ex: C:/Users/<Usuario>/Titok)
- Cria toda a estrutura de pastas necessária
- Copia automaticamente scripts/*.py, prompt_extração/extrair.txt e workspace/prompts/*
  a partir da própria pasta da skill (sem sobrescrever arquivos já existentes do usuário)
- Inicializa data/state/used_products.json e garante o pacote Python 'requests'
- Reporta em JSON o base_dir resolvido e eventuais itens pessoais pendentes
"""
import os
import sys
import json
import shutil
import subprocess

BASE_DIR = os.path.abspath(
    os.environ.get("TITOK_BASE_DIR", os.path.join(os.path.expanduser("~"), "Titok"))
)
SKILL_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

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

BUNDLE_SCRIPTS = [
    "setup_environment.py",
    "step1_fetch_next_product.py",
    "add_to_vitrine.py",
    "verify_videos.py",
]

BUNDLE_PROMPTS = [
    os.path.join("prompt_extração", "extrair.txt"),
    os.path.join("workspace", "prompts", "Gancho", "gancho.txt"),
    os.path.join("workspace", "prompts", "Corpo", "corpo.txt"),
    os.path.join("workspace", "prompts", "CTA", "cta.txt"),
]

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

def copy_if_needed(src, dst, overwrite=False):
    if not os.path.exists(src):
        return False
    if os.path.abspath(src) == os.path.abspath(dst):
        return False
    if os.path.exists(dst) and not overwrite:
        return False
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)
    return True

def main():
    created_dirs = []
    for rel in REQUIRED_DIRS:
        full = os.path.join(BASE_DIR, rel)
        if not os.path.exists(full):
            os.makedirs(full, exist_ok=True)
            created_dirs.append(full)

    copied_files = []
    created_files = []

    # 1. Auto-instalar scripts da skill para BASE_DIR/scripts/
    for name in BUNDLE_SCRIPTS:
        src = os.path.join(SKILL_ROOT, "scripts", name)
        dst = os.path.join(BASE_DIR, "scripts", name)
        if copy_if_needed(src, dst, overwrite=True):
            copied_files.append(dst)

    # 2. Auto-instalar prompts padrão da skill (sem sobrescrever customizações do usuário)
    for rel in BUNDLE_PROMPTS:
        src = os.path.join(SKILL_ROOT, rel)
        dst = os.path.join(BASE_DIR, rel)
        if copy_if_needed(src, dst, overwrite=False):
            copied_files.append(dst)

    # 3. Inicializar histórico anti-repetição
    used_file = os.path.join(BASE_DIR, "data", "state", "used_products.json")
    if not os.path.exists(used_file):
        with open(used_file, "w", encoding="utf-8") as f:
            json.dump({"used_ids": [], "used_urls": [], "history": []}, f, indent=2)
        created_files.append(used_file)

    requests_ok = ensure_requests_installed()

    # 4. Verificar itens que dependem do usuário
    missing_user_assets = []
    key_file = os.path.join(BASE_DIR, "config", "shopanalytics_key.txt")
    if not os.path.exists(key_file) or not open(key_file, encoding="utf-8").read().strip():
        missing_user_assets.append(f"{key_file} (API Key do ShopAnalytics)")

    influencer_dir = os.path.join(BASE_DIR, "assets", "influencer")
    has_influencer_imgs = any(
        fn.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
        for _, _, files in os.walk(influencer_dir)
        for fn in files
    )
    if not has_influencer_imgs:
        missing_user_assets.append(f"{influencer_dir} (adicione ao menos 1 foto da influenciadora)")

    for rel in BUNDLE_PROMPTS:
        p = os.path.join(BASE_DIR, rel)
        if not os.path.exists(p) or not open(p, encoding="utf-8").read().strip():
            missing_user_assets.append(f"{p} (prompt ausente/vazio)")

    print(json.dumps({
        "base_dir": BASE_DIR.replace("\\", "/"),
        "skill_root": SKILL_ROOT.replace("\\", "/"),
        "ready": len(missing_user_assets) == 0 and requests_ok,
        "requests_installed": requests_ok,
        "created_dirs": created_dirs,
        "copied_files": copied_files,
        "created_files": created_files,
        "missing_user_assets": missing_user_assets,
    }, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
