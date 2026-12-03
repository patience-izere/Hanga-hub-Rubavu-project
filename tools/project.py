"""Cross-platform project commands used locally and by maintainers."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BACKEND = ROOT / "mechlab"
FRONTEND = ROOT / "frontend"


def run(*command: str, cwd: Path = ROOT, env: dict[str, str] | None = None) -> None:
    print(f"> {' '.join(command)}", flush=True)
    subprocess.run(command, cwd=cwd, env=env, check=True)


def django_env() -> dict[str, str]:
    env = os.environ.copy()
    env.setdefault("DJANGO_DEBUG", "true")
    env.setdefault("DJANGO_USE_SQLITE", "true")
    env.setdefault("DJANGO_SECRET_KEY", "local-command-only-secret")
    env.setdefault("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,testserver")
    env.setdefault("DJANGO_REQUEST_LOG_LEVEL", "WARNING")
    return env


def backend(*arguments: str) -> None:
    run(sys.executable, "manage.py", *arguments, cwd=BACKEND, env=django_env())


def npm(*arguments: str) -> None:
    executable = "npm.cmd" if os.name == "nt" else "npm"
    run(executable, *arguments, cwd=FRONTEND)


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(
            "Usage: python tools/project.py <dev|migrate|seed|validate-assets|lint|format|test|build|check|api-generate|hooks>"
        )

    task = sys.argv[1]
    if task == "hooks":
        # Once per clone: remove injected code as soon as it is pulled, and refuse to commit it.
        run("git", "config", "core.hooksPath", ".githooks")
        print("Git hooks enabled: injected code is cleaned on pull and blocked on commit and push.")
    elif task == "dev":
        run("docker", "compose", "up", "--build")
    elif task == "migrate":
        backend("migrate")
    elif task == "seed":
        backend("migrate")
        backend("seed_demo")
    elif task == "validate-assets":
        backend("validate_asset_packages")
        backend("validate_event_contracts")
    elif task == "lint":
        run(sys.executable, "tools/check_repository_integrity.py")
        run(sys.executable, "-m", "ruff", "check", "mechlab", "tools")
        run(sys.executable, "-m", "ruff", "format", "--check", "mechlab", "tools")
        npm("run", "lint")
        npm("run", "format:check")
    elif task == "format":
        run(sys.executable, "-m", "ruff", "check", "--fix", "mechlab", "tools")
        run(sys.executable, "-m", "ruff", "format", "mechlab", "tools")
        npm("run", "format")
    elif task == "test":
        backend("test")
        npm("run", "test")
    elif task == "build":
        backend("check")
        npm("run", "build")
        npm("run", "budget:check")
    elif task == "api-generate":
        schema_path = ROOT / "openapi" / "schema.yml"
        schema_path.parent.mkdir(exist_ok=True)
        schema_output = Path("..") / "openapi" / "schema.yml"
        # Integer limits in the schema come from the database backend (SQLite reports 64-bit
        # ranges, PostgreSQL 16/32-bit), and CI compares against a PostgreSQL build. Generating
        # the schema reads only the backend's settings, so no database has to be running.
        env = django_env()
        env["DJANGO_USE_SQLITE"] = "false"
        env.setdefault("DATABASE_URL", "postgresql://opedu:schema-only@127.0.0.1:5432/opedu")
        run(
            sys.executable,
            "manage.py",
            "spectacular",
            "--file",
            str(schema_output),
            "--validate",
            "--fail-on-warn",
            cwd=BACKEND,
            env=env,
        )
        npm("run", "api:types")
    elif task == "check":
        run(sys.executable, "tools/check_repository_integrity.py")
        backend("makemigrations", "--check", "--dry-run")
        backend("validate_asset_packages")
        main_task("api-generate")
        main_task("lint")
        main_task("test")
        main_task("build")
        run("docker", "compose", "config", "--quiet")
    else:
        raise SystemExit(f"Unknown task: {task}")


def main_task(task: str) -> None:
    original = sys.argv
    try:
        sys.argv = [original[0], task]
        main()
    finally:
        sys.argv = original


if __name__ == "__main__":
    main()
