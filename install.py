#!/usr/bin/env python3
"""Instala o actualiza las skills del repo en la ruta usada por Gemini CLI.

Rutas confirmadas en docs/gemini-integracion.md:
  workspace -> <raiz del repo>/.gemini/skills/
  user      -> ~/.gemini/skills/

Uso:
    python install.py --dry-run
    python install.py --scope workspace       # por defecto
    python install.py --scope user
    python install.py --package paquete-gemini   # para Gems / instalación manual
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

from scripts.load_data import REPO_ROOT, load_config

SKILLS_SOURCE = REPO_ROOT / "skills"
INSTRUCTIONS = """# Instalación manual de skills (Gem)

Este paquete contiene una carpeta por skill con su `SKILL.md`.
La documentación oficial de Gems no describe una carga automática de carpetas
de skills, así que este flujo es manual:

1. Abre `gemini.google.com` → Settings → Gems → New Gem (o edita uno existente).
2. Pega el contenido de `SKILL.md` de la skill que quieras usar en el campo
   “Instructions”. Si la skill tiene más archivos, añade los relevantes.
3. En “Knowledge”, sube los archivos de la carpeta de la skill.
4. Guarda el Gem y pruébalo con una pregunta de ejemplo.
5. Cuando el repo cambie, repite estos pasos. `git pull` + `python install.py`
   instala automáticamente solo en Gemini CLI, no en Gems.

Los datos (CSV/Excel) NO están aquí: se configuran en `config.yaml` local.
"""


def _safe_stdout() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def skill_dirs(include_template: bool) -> list[Path]:
    if not SKILLS_SOURCE.is_dir():
        raise SystemExit(f"No existe la carpeta de skills: {SKILLS_SOURCE}")
    return sorted(
        path
        for path in SKILLS_SOURCE.iterdir()
        if path.is_dir()
        and (path / "SKILL.md").is_file()
        and (include_template or not path.name.startswith("_"))
    )


def resolve_target(args, config: dict) -> Path:
    configured = str((config.get("gemini") or {}).get("skills_path") or "").strip()
    if args.target:
        raw = Path(args.target).expanduser()
        return raw if raw.is_absolute() else (REPO_ROOT / raw).resolve()
    if configured:
        raw = Path(configured).expanduser()
        return raw if raw.is_absolute() else (REPO_ROOT / raw).resolve()
    if args.scope == "user":
        return Path.home() / ".gemini" / "skills"
    return REPO_ROOT / ".gemini" / "skills"


def same_content(source: Path, destination: Path) -> bool:
    """Compara ficheros de una skill instalada por copia."""
    source_files = sorted(p.relative_to(source) for p in source.rglob("*") if p.is_file())
    destination_files = sorted(p.relative_to(destination) for p in destination.rglob("*") if p.is_file())
    if source_files != destination_files:
        return False
    for relative in source_files:
        if (source / relative).read_bytes() != (destination / relative).read_bytes():
            return False
    return True


def link_skill(source: Path, destination: Path, force: bool) -> str:
    """Enlaza una skill; si el SO no permite symlinks, copia con aviso."""
    try:
        os.symlink(source, destination, target_is_directory=True)
        return "enlazada (symlink)"
    except (OSError, NotImplementedError) as exc:
        print(f"    Aviso: symlink no disponible ({exc}); se usa copia.")
        shutil.copytree(source, destination)
        return "copiada (fallback)"


def install(args, config: dict) -> int:
    target = resolve_target(args, config)
    sources = skill_dirs(args.include_template)
    if not sources:
        print("No hay skills para instalar.")
        return 1

    mode = "simulación (dry-run)" if args.dry_run else "real"
    print(f"Destino ({args.scope}): {target}")
    print(f"Modo: {mode} | estrategia: {'copia' if args.copy else 'enlace con fallback a copia'}\n")

    if not args.dry_run:
        try:
            target.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            print(f"ERROR: no se puede crear {target}: {exc}")
            return 1

    changed = 0
    for source in sources:
        destination = target / source.name
        action = ""
        if destination.is_symlink():
            current = destination.resolve()
            if current == source:
                action = "ya instalada (enlace correcto)"
            elif args.force:
                action = f"reemplazar enlace -> {current}"
            else:
                action = f"OMITIDA: enlace a {current} (usa --force)"
        elif destination.is_dir():
            if same_content(source, destination):
                action = "ya actualizada (contenido idéntico)"
            else:
                action = f"actualizar copia en {destination}"
        elif destination.exists():
            if args.force:
                action = "reemplazar fichero por carpeta de skill"
            else:
                action = "OMITIDA: existe un fichero con ese nombre (usa --force)"
        else:
            action = "crear"

        print(f"  {source.name}: {action}")

        if args.dry_run or action.startswith("OMITIDA") or action.startswith("ya "):
            continue

        try:
            if destination.exists() or destination.is_symlink():
                if destination.is_dir() and not destination.is_symlink():
                    # Conservar ficheros del usuario: solo se sobrescriben los de la skill.
                    shutil.copytree(source, destination, dirs_exist_ok=True)
                    print("    copiada/actualizada")
                else:
                    destination.unlink()
                    if args.copy:
                        shutil.copytree(source, destination)
                        print("    copiada")
                    else:
                        print(f"    {link_skill(source, destination, args.force)}")
            elif args.copy:
                shutil.copytree(source, destination)
                print("    copiada")
            else:
                print(f"    {link_skill(source, destination, args.force)}")
            changed += 1
        except OSError as exc:
            print(f"    ERROR: {exc}")
            return 1

    print(f"\nResumen: {len(sources)} skills revisadas, {changed} cambios.")
    if args.dry_run:
        print("No se ha modificado nada (--dry-run).")
    return 0


def make_package(args, config: dict) -> int:
    """Genera paquete manual para Gems o para compartir por Drive."""
    package = Path(args.package).expanduser()
    package = package if package.is_absolute() else (REPO_ROOT / package).resolve()
    target = package / "skills"
    sources = skill_dirs(args.include_template)

    print(f"Creando paquete manual en: {package}")
    if not args.dry_run:
        if package.exists():
            if not args.force:
                print("ERROR: el destino ya existe (usa --force para sobrescribir).")
                return 1
            shutil.rmtree(package)
        target.mkdir(parents=True)
        for source in sources:
            shutil.copytree(source, target / source.name)
            print(f"  + {source.name}")
        (package / "INSTRUCCIONES.md").write_text(INSTRUCTIONS, encoding="utf-8")
        print("  + INSTRUCCIONES.md")
    else:
        for source in sources:
            print(f"  + {source.name}/ (simulado)")
        print("  + INSTRUCCIONES.md (simulado)")
        print("No se ha modificado nada (--dry-run).")
    return 0


def main() -> int:
    _safe_stdout()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--scope", choices=("workspace", "user"), default="workspace")
    parser.add_argument("--target", help="Sobrescribe la ruta de destino")
    parser.add_argument("--config", help="Ruta a config.yaml")
    parser.add_argument("--dry-run", action="store_true", help="Solo describe acciones")
    parser.add_argument("--copy", action="store_true", help="Copiar siempre en vez de enlazar")
    parser.add_argument("--force", action="store_true", help="Reemplazar enlaces/ficheros ajenos")
    parser.add_argument("--include-template", action="store_true", help="Incluir skills/_template")
    parser.add_argument("--package", help="Generar paquete manual para Gems en esta carpeta")
    args = parser.parse_args()

    config, _, _ = load_config(args.config)
    if args.package:
        return make_package(args, config)
    return install(args, config)


if __name__ == "__main__":
    raise SystemExit(main())
