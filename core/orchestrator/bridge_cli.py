"""CLI sob demanda para consultar e registrar atividade na API da ponte.

Uso: python -m core.orchestrator.bridge_cli --help
"""
from __future__ import annotations
import argparse
import json
import sys
from core.orchestrator.bridge_client import BridgeClient, BridgeConfig, BridgeError


def parser():
    p = argparse.ArgumentParser(prog="cerebro-bridge", description="Conector sob demanda para a API do Cérebro Híbrido")
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("health")
    sub.add_parser("orders")
    sub.add_parser("alerts")
    show = sub.add_parser("show")
    show.add_argument("order_id")
    debate = sub.add_parser("debate")
    debate.add_argument("order_id")
    debate.add_argument("--text", required=True)
    debate.add_argument("--kind", default="parecer")
    stance = sub.add_parser("stance")
    stance.add_argument("order_id")
    stance.add_argument("--position", required=True, choices=["consenso", "sem_consenso", "condicoes"])
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        client = BridgeClient(BridgeConfig.from_env())
        if args.command == "health": result = client.health()
        elif args.command == "orders": result = client.list_orders()
        elif args.command == "alerts": result = client.list_alerts()
        elif args.command == "show": result = client.get_order(args.order_id)
        elif args.command == "debate": result = client.post_debate(args.order_id, args.text, args.kind)
        elif args.command == "stance": result = client.post_stance(args.order_id, args.position)
        else: raise BridgeError("Comando desconhecido.")
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except BridgeError as exc:
        print(f"PONTE BLOQUEADA/ERRO: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
