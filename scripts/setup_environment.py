#!/usr/bin/env python3
"""
Passo 0: Auto-instalação e verificação plug-and-play do projeto Titok (em Português).
- Usa BASE_DIR = TITOK_BASE_DIR ou ~/Titok
- Cria toda a estrutura de pastas necessária
- Copia scripts/*.py e prompts padrão a partir da pasta da skill (sem sobrescrever customizações)
- Inicializa data/state/used_products.json e garante o pacote Python 'requests'
- Verifica pendências na ordem:
    1) config/vitrine_username.txt (username da vitrine)
    2) config/shopanalytics_key.txt (API Key do ShopAnalytics)
    3) assets/influencer/ (fotos da influenciadora)
"""
import os
import sys
import json
import shutil
import subprocess

SKILL_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

def resolve_base_dir():
    if os.environ.get("TITOK_BASE_DIR"):
        return os.path.abspath(os.environ["TITOK_BASE_DIR"])
    cwd = os.path.abspath(os.getcwd())
    home = os.path.abspath(os.path.expanduser("~"))
    cwd_norm = cwd.replace("\\", "/").lower().rstrip("/")
    home_norm = home.replace("\\", "/").lower().rstrip("/")
    valid_cwd = bool(
        cwd_norm and cwd_norm != home_norm and not cwd_norm.endswith(":/windows/system32") and len(cwd_norm) > 3
    )

    # Caso 1: usuario rodou `git clone <url>` dentro da pasta aberta, criando a subpasta `skill-mirror-selfie-veta/`
    if valid_cwd and os.path.abspath(os.path.dirname(SKILL_ROOT)) == cwd:
        return cwd

    # Caso 2: rodando de dentro de uma pasta global de skill (.claude/skills, .agents/skills, etc.)
    norm = SKILL_ROOT.replace("\\", "/").lower()
    if any(marker in norm for marker in ("/.claude/skills/", "/.agents/skills/", "/.agent/skills/", "/skills/workflow-titok-video")):
        if valid_cwd:
            return cwd
        return os.path.abspath(os.path.join(home, "Titok"))

    return SKILL_ROOT

BASE_DIR = resolve_base_dir()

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

    for name in BUNDLE_SCRIPTS:
        src = os.path.join(SKILL_ROOT, "scripts", name)
        dst = os.path.join(BASE_DIR, "scripts", name)
        if copy_if_needed(src, dst, overwrite=True):
            copied_files.append(dst)

    for rel in BUNDLE_PROMPTS:
        src = os.path.join(SKILL_ROOT, rel)
        dst = os.path.join(BASE_DIR, rel)
        if copy_if_needed(src, dst, overwrite=False):
            copied_files.append(dst)

    # Se BASE_DIR != SKILL_ROOT (ex.: clonado em subpasta ou rodando de skill global),
    # copiar também SKILL.md para .claude/skills/ e skills/ na raiz de BASE_DIR para aparecer em /skills!
    if os.path.abspath(BASE_DIR) != os.path.abspath(SKILL_ROOT):
        skill_md_candidates = [
            os.path.join(SKILL_ROOT, ".claude", "skills", "workflow-titok-video", "SKILL.md"),
            os.path.join(SKILL_ROOT, "skills", "workflow-titok-video", "SKILL.md"),
            os.path.join(SKILL_ROOT, "SKILL.md"),
        ]
        skill_md_src = next((p for p in skill_md_candidates if os.path.exists(p)), None)
        if skill_md_src:
            for dst_skill in (
                os.path.join(BASE_DIR, ".claude", "skills", "workflow-titok-video", "SKILL.md"),
                os.path.join(BASE_DIR, "skills", "workflow-titok-video", "SKILL.md"),
            ):
                if copy_if_needed(skill_md_src, dst_skill, overwrite=True):
                    copied_files.append(dst_skill)

    used_file = os.path.join(BASE_DIR, "data", "state", "used_products.json")
    if not os.path.exists(used_file):
        with open(used_file, "w", encoding="utf-8") as f:
            json.dump({"used_ids": [], "used_urls": [], "history": []}, f, indent=2)
        created_files.append(used_file)

    requests_ok = ensure_requests_installed()

    # Verificar pendências na ordem obrigatória:
    # 1º username da vitrine -> 2º API Key -> 3º fotos da influenciadora
    pendencias = []

    username_file = os.path.join(BASE_DIR, "config", "vitrine_username.txt")
    if not os.path.exists(username_file) or not open(username_file, encoding="utf-8").read().strip():
        pendencias.append({
            "ordem": 1,
            "campo": "vitrine_username",
            "arquivo": username_file.replace("\\", "/"),
            "descricao": "Username da vitrine no ShopAnalytics",
        })

    key_file = os.path.join(BASE_DIR, "config", "shopanalytics_key.txt")
    if not os.path.exists(key_file) or not open(key_file, encoding="utf-8").read().strip():
        pendencias.append({
            "ordem": 2,
            "campo": "shopanalytics_key",
            "arquivo": key_file.replace("\\", "/"),
            "descricao": "API Key do ShopAnalytics",
        })

    influencer_dir = os.path.join(BASE_DIR, "assets", "influencer")
    has_influencer_imgs = any(
        fn.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
        for _, _, files in os.walk(influencer_dir)
        for fn in files
    )
    if not has_influencer_imgs:
        pendencias.append({
            "ordem": 3,
            "campo": "influencer_photos",
            "arquivo": influencer_dir.replace("\\", "/"),
            "descricao": "Ao menos 1 foto da influenciadora na pasta assets/influencer/",
        })

    for rel in BUNDLE_PROMPTS:
        p = os.path.join(BASE_DIR, rel)
        if not os.path.exists(p) or not open(p, encoding="utf-8").read().strip():
            pendencias.append({
                "ordem": 4,
                "campo": "prompt_padrao",
                "arquivo": p.replace("\\", "/"),
                "descricao": f"Prompt ausente/vazio: {rel}",
            })

    primeira_instalacao = len(created_dirs) > 0 or len(created_files) > 0
    pronto = len(pendencias) == 0 and requests_ok

    print(json.dumps({
        "idioma": "pt-BR",
        "base_dir": BASE_DIR.replace("\\", "/"),
        "skill_root": SKILL_ROOT.replace("\\", "/"),
        "pronto": pronto,
        "primeira_instalacao": primeira_instalacao,
        "requests_instalado": requests_ok,
        "pastas_criadas": created_dirs,
        "arquivos_copiados": copied_files,
        "arquivos_criados": created_files,
        "pendencias": pendencias,
    }, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
