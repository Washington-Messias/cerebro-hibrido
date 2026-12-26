#!/usr/bin/env python3
"""Preflight do Beta 0.1: suíte de testes e smoke test em banco temporário.

Não toca o banco de trabalho, não usa rede e não chama API.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = (
    "core/governance/governance.py",
    "core/orchestrator/cli.py",
    "infrastructure/database/database.py",
    "infrastructure/audit/audit.py",
    "beta/PLANO-BETA-0.1.md",
    "tests",
)


def run(command: list[str], env: dict[str, str]) -> tuple[bool, str]:
    proc = subprocess.run(
        command, cwd=ROOT, env=env, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    )
    return proc.returncode == 0, proc.stdout.strip()


def main() -> int:
    print("Cérebro Híbrido — Beta 0.1 preflight")
    missing = [item for item in REQUIRED if not (ROOT / item).exists()]
    if missing:
        print("FALHA: estrutura ausente: " + ", ".join(missing))
        return 2

    env = os.environ.copy()
    env["CEREBRO_BACKEND"] = "sqlite"
    env.pop("CEREBRO_TEST_DATABASE_URL", None)
    env["PYTHONDONTWRITEBYTECODE"] = "1"

    ok, output = run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], env
    )
    print("\n[1/4] Suíte de testes")
    print(output or "(sem saída)")
    if not ok:
        print("FALHA: suíte de testes.")
        return 2

    with tempfile.TemporaryDirectory(prefix="cerebro-beta-") as tmp:
        env["CEREBRO_DB"] = str(Path(tmp) / "beta_preflight.sqlite3")
        checks = [
            ("[2/4] Inicialização isolada",
             [sys.executable, "-m", "core.orchestrator", "init"]),
            ("[3/4] Estado isolado",
             [sys.executable, "-m", "core.orchestrator", "status"]),
            ("[4/4] Auditoria isolada",
             [sys.executable, "-m", "core.orchestrator", "audit", "verify"]),
        ]
        for label, command in checks:
            ok, output = run(command, env)
            print(f"\n{label}")
            print(output or "(sem saída)")
            if not ok:
                print("FALHA: " + label)
                return 2

    print("\nAPROVADO: preflight concluído.")
    print("Banco de trabalho não foi alterado; smoke tests usaram diretório temporário.")
    print("Este resultado não substitui auditoria de segurança nem autenticação.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
