#!/usr/bin/env python3
"""Cria apenas o rascunho (draft) da proposta do piloto ADR-001.

Não cria parecer, não envia, não aprova e não inicia execução. Exige
--confirm-create e grava no banco apontado por CEREBRO_DB (ou no padrão).
Rode somente com ordem expressa de Washington.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.governance.governance import create_proposal
from infrastructure.database.database import db_path, initialize, database_info


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Cria a proposta draft do piloto ADR-001; não aprova nem executa."
    )
    parser.add_argument("--founder", required=True,
                        help="Identificação declarada do fundador.")
    parser.add_argument("--confirm-create", action="store_true",
                        help="Confirma a gravação no banco configurado.")
    args = parser.parse_args()
    if os.getenv("CEREBRO_BACKEND", "sqlite").lower() != "sqlite":
        parser.error("O piloto ADR-001 deve usar somente o SQLite local.")
    if not args.confirm_create:
        parser.error("Para gravar o rascunho, informe também --confirm-create.")

    initialize()
    proposal_id = create_proposal(
        title="Piloto Beta 0.1 — Revisão e decisão do ADR-001",
        objective=(
            "Validar um ciclo manual, documentado e auditável de colaboração "
            "entre Washington, GPT e Muse usando o ADR-001 como primeiro caso."
        ),
        benefit=(
            "Comprovar pareceres separados, decisão vinculada à versão/hash, "
            "evidências e medição do processo antes de adicionar autonomia."
        ),
        risk=(
            "A CLI não autentica criptograficamente o ator; não há conversa "
            "automática entre agentes; nada fora do escopo pode ser executado."
        ),
        cost_estimate="R$ 0,00 de despesa adicional; sem APIs ou serviços pagos.",
        created_by=args.founder,
        scope=(
            "Somente revisar o ADR-001, registrar pareceres separados de GPT e "
            "Muse, apresentar divergências a Washington e registrar a decisão "
            "dele. Nenhuma integração, contratação, despesa, execução autônoma "
            "ou publicação de alteração sem autorização específica."
        ),
        success_criteria=(
            "Pareceres GPT e Muse registrados separadamente na mesma versão; "
            "decisão expressa de Washington vinculada à versão/hash; evidências "
            "verificáveis; testes documentados; custo adicional R$ 0,00; nenhum "
            "dado sensível exposto; no máximo duas rodadas de ajuste."
        ),
        project_id="cerebro-hibrido",
    )
    print(f"Proposta draft criada: {proposal_id}")
    print(f"Banco utilizado: {database_info()}")
    print("Nenhum parecer foi criado; nenhuma submissão, aprovação ou execução ocorreu.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
