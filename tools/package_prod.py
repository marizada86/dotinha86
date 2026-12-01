"""Pacote de produção do Dota86 (dota86-dev; passagem do site B-D0 §2 e §8).

    python -I tools/package_prod.py [--out PASTA] [--no-build]

1. Exige o commit congelado: nada modificado nem preparado nos arquivos rastreados (não rastreados ficam de fora do
   `git archive` de qualquer jeito).
2. `git archive HEAD` (respeita o export-ignore do .gitattributes) → Dota86-<commit12>.tar.
3. Confere o conteúdo proibido (.env*, art/, web/public/art/official/, node_modules, dist, .atena/).
4. Extrai o tar numa pasta temporária e constrói as duas imagens a partir dela, como o instalador do site faz
   (a menos que --no-build); lê do build da web os hashes dos arquivos servidos.
5. Acrescenta MANIFEST.txt na raiz do tar e grava o sha256 em Dota86-<commit12>.tar.sha256.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import re
import subprocess
import sys
import tarfile
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN = [
    (re.compile(r"(^|/)\.env[^/]*$"), ".env*"),
    (re.compile(r"^art/"), "art/"),
    (re.compile(r"^web/public/art/official/"), "web/public/art/official/"),
    (re.compile(r"(^|/)node_modules/"), "node_modules"),
    (re.compile(r"^web/dist/"), "web/dist"),
    (re.compile(r"^\.atena/"), ".atena/"),
]
REQUIRED = ["Dockerfile.api", "Dockerfile.web", "DEPLOY.md", "docker-compose.prod.yml", "deploy/nginx.conf",
            "api/manage.py", "api/requirements.txt", "data/seed/pve_bots.json", "web/package-lock.json"]


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()


def sh(*args: str, cwd: Path | None = None) -> str:
    r = subprocess.run(list(args), cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(f"FALHA: {' '.join(args)}\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
    return r.stdout.strip()


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / ".atena" / "generated" / "pacotes"))
    ap.add_argument("--no-build", action="store_true", help="não constrói as imagens (MANIFEST sem hashes da web)")
    a = ap.parse_args()

    dirty = git("status", "--porcelain", "--untracked-files=no")
    if dirty:
        sys.exit(f"FALHA: há mudanças não commitadas nos arquivos rastreados:\n{dirty}")
    commit = git("rev-parse", "HEAD")
    short = commit[:12]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    tar_path = out / f"Dota86-{short}.tar"

    raw = subprocess.run(["git", "archive", "--format=tar", "HEAD"], cwd=ROOT, check=True, capture_output=True).stdout
    names = tarfile.open(fileobj=io.BytesIO(raw)).getnames()
    bad = sorted({label for n in names for rx, label in FORBIDDEN if rx.search(n)})
    if bad:
        sys.exit(f"FALHA: o pacote teria conteúdo proibido: {bad}")
    missing = [f for f in REQUIRED if f not in names]
    if missing:
        sys.exit(f"FALHA: faltam no pacote: {missing}")

    migrations = sorted(Path(n).name for n in names
                        if re.match(r"^api/game/migrations/\d{4}_.*\.py$", n))
    pins = [ln.split("#")[0].strip() for ln in tarfile.open(fileobj=io.BytesIO(raw)).extractfile("api/requirements.txt")
            .read().decode().splitlines() if ln.split("#")[0].strip()]
    bases = sorted({m.group(1) for n in ("Dockerfile.api", "Dockerfile.web")
                    for m in re.finditer(r"^FROM\s+(\S+)", tarfile.open(fileobj=io.BytesIO(raw)).extractfile(n)
                                         .read().decode(), re.M)})

    web_hashes: list[str] = []
    if not a.no_build:
        with tempfile.TemporaryDirectory(prefix="dota86-pkg-") as tmp:
            tarfile.open(fileobj=io.BytesIO(raw)).extractall(tmp, filter="data")
            print("construindo as imagens a partir do pacote…", flush=True)
            sh("docker", "build", "-q", "-t", f"dota86-api:{short}", "-f", "Dockerfile.api", ".", cwd=Path(tmp))
            sh("docker", "build", "-q", "-t", f"dota86-web:{short}", "-f", "Dockerfile.web", ".", cwd=Path(tmp))
        uid = sh("docker", "run", "--rm", "--network", "none", "--entrypoint", "sh", f"dota86-api:{short}", "-c", "id -u")
        if uid == "0":
            sys.exit("FALHA: a imagem da api roda como root")
        listing = sh("docker", "run", "--rm", "--network", "none", "--entrypoint", "sh", f"dota86-web:{short}", "-c",
                     "cd /usr/share/nginx/html && find . -type f | sort | xargs sha256sum")
        web_hashes = [ln.strip() for ln in listing.splitlines() if ln.strip()]
        if any("/art/official/" in ln for ln in web_hashes):
            sys.exit("FALHA: arte oficial no build da web")
        if not any(ln.endswith("./index.html") for ln in web_hashes):
            sys.exit("FALHA: build da web sem index.html")

    manifest = "\n".join([
        f"commit={commit}",
        f"pacote=Dota86-{short}.tar",
        f"criado_em={datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}",
        "contrato=passagem do site B-D0 §8 (Dockerfile.api, Dockerfile.web, MANIFEST.txt na raiz)",
        "migracoes=python manage.py migrate --noinput",
        f"ultima_migracao={migrations[-1] if migrations else '-'}",
        *[f"migracao={m}" for m in migrations],
        *[f"python={p}" for p in pins],
        *[f"imagem_base={b}" for b in bases],
        "arte=DOTA86_ART=procedural (sem arte oficial nem fotos no pacote)",
        *([f"web_sha256={h}" for h in web_hashes] or ["web_sha256=(não calculado: --no-build)"]),
    ]) + "\n"

    buf = io.BytesIO(raw)
    with tarfile.open(fileobj=buf, mode="a") as t:
        data = manifest.encode("utf-8")
        info = tarfile.TarInfo("MANIFEST.txt")
        info.size, info.mode, info.mtime = len(data), 0o644, int(datetime.now(timezone.utc).timestamp())
        t.addfile(info, io.BytesIO(data))
    tar_path.write_bytes(buf.getvalue())
    digest = hashlib.sha256(tar_path.read_bytes()).hexdigest()
    (out / f"{tar_path.name}.sha256").write_text(f"{digest}  {tar_path.name}\n", encoding="utf-8")
    (out / f"MANIFEST-{short}.txt").write_text(manifest, encoding="utf-8")
    print(manifest)
    print(f"pacote: {tar_path}")
    print(f"sha256: {digest}")


if __name__ == "__main__":
    main()
