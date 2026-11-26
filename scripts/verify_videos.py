#!/usr/bin/env python3
"""
Passo 6: Auditoria final dos vídeos gerados para um PRODUCT_ID.
Verifica se gancho.mp4, corpo.mp4 e cta.mp4 existem, têm tamanho mínimo válido (> 100 KB)
e, se ffprobe estiver disponível, valida duração > 0s.
Uso:
    python scripts/verify_videos.py <PRODUCT_ID>
"""
import os
import sys
import json
import shutil
import subprocess

BASE_DIR = os.environ.get(
    "TITOK_BASE_DIR",
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
)
MIN_BYTES = 100_000
EXPECTED = {
    "gancho": "workspace/prompts/Gancho/gancho.txt",
    "corpo": "workspace/prompts/Corpo/corpo.txt",
    "cta": "workspace/prompts/CTA/cta.txt",
}

def probe_duration(video_path):
    if not shutil.which("ffprobe"):
        return None
    res = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "stream=duration",
            "-of", "csv=p=0",
            video_path,
        ],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        return -1.0
    try:
        return float(res.stdout.strip().splitlines()[0])
    except Exception:
        return -1.0

def main():
    if len(sys.argv) < 2:
        raise SystemExit("Uso: python verify_videos.py <PRODUCT_ID>")

    pid = sys.argv[1].strip()
    videos_dir = os.path.join(BASE_DIR, "output", pid, "videos_brutos")

    present = []
    missing = []
    invalid = []

    for name, prompt_rel in EXPECTED.items():
        vpath = os.path.join(videos_dir, f"{name}.mp4")
        if not os.path.exists(vpath):
            missing.append({
                "name": name,
                "video_path": vpath,
                "prompt_path": os.path.join(BASE_DIR, prompt_rel),
                "reason": "arquivo não encontrado",
            })
            continue

        size = os.path.getsize(vpath)
        duration = probe_duration(vpath)
        if size < MIN_BYTES or (duration is not None and duration <= 0):
            invalid.append({
                "name": name,
                "video_path": vpath,
                "prompt_path": os.path.join(BASE_DIR, prompt_rel),
                "size_bytes": size,
                "duration_sec": duration,
                "reason": "arquivo muito pequeno ou vídeo inválido/corrompido",
            })
        else:
            present.append({
                "name": name,
                "video_path": vpath,
                "size_bytes": size,
                "duration_sec": duration,
            })

    to_regenerate = missing + invalid
    report = {
        "product_id": pid,
        "videos_dir": videos_dir,
        "all_ok": len(to_regenerate) == 0,
        "present_count": len(present),
        "expected_count": len(EXPECTED),
        "present": present,
        "missing": missing,
        "invalid": invalid,
        "to_regenerate": [item["name"] for item in to_regenerate],
    }

    out_dir = os.path.join(BASE_DIR, "output", pid)
    if os.path.isdir(out_dir):
        with open(os.path.join(out_dir, "videos_audit.json"), "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

    print(json.dumps(report, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
