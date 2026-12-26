"""Bot Auditor técnico v1 do Cérebro Híbrido — somente leitura, estático.

Consenso Bob×GPT em 26/12/2026, aprovado por Washington para aplicar.
Determinístico, sem Groq/Gemini na v1 (análise técnica: não precisa agora).
Lê código/config autorizado e escreve só relatório no próprio diretório.
Não modifica código, não aprova estratégia, não executa testes sem sandbox
comprovado (sem rede/segredos, projeto somente leitura, timeout/limites).
Relatório separa fato comprovado, suspeita e não verificado. Custo R$ 0.
Bob designa, revisa e aprova; o bot não se aprova.
"""
from __future__ import annotations
import ast, hashlib
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

ALLOWED_ACTIONS = frozenset({"ler_codigo", "ler_config", "analisar_estatico", "escrever_relatorio"})
DENIED_ACTIONS = frozenset({"modificar_codigo", "aprovar_estrategia", "executar_teste_sem_sandbox", "instalar", "contratar", "pagar", "apagar", "publicar", "ampliar_escopo", "usar_credencial_admin", "acessar_rede", "ler_segredo"})
RISKY_CALLS = {"eval", "exec", "os.system", "subprocess.run", "subprocess.Popen", "socket.socket", "urllib.request.urlopen", "requests.get", "requests.post"}

class ScopeViolation(PermissionError):
    pass

@dataclass
class Auditor:
    name: str = "auditor"
    read_only: bool = True
    admin_credential: None = None
    sandbox_proven: bool = False
    interrupted: bool = False
    findings: list = field(default_factory=list)

    def authorize(self, action: str) -> bool:
        if self.interrupted:
            raise ScopeViolation("interrompido: nenhuma ação executada")
        if action == "executar_teste":
            if not self.sandbox_proven:
                raise ScopeViolation("executar teste exige sandbox comprovado; sem sandbox, só análise estática")
            return True
        if action in DENIED_ACTIONS or action not in ALLOWED_ACTIONS:
            raise ScopeViolation(f"ação fora do escopo somente leitura: {action}")
        return True

    def audit_file(self, path: str) -> dict:
        self.authorize("analisar_estatico")
        p = Path(path); data = p.read_bytes(); text = data.decode("utf-8", "replace")
        facts, suspicions = [], []
        try:
            tree = ast.parse(text)
            facts.append("sintaxe Python válida")
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    name = ast.unparse(node.func) if hasattr(ast, "unparse") else ""
                    if name in RISKY_CALLS:
                        suspicions.append(f"chamada sensível {name} na linha {node.lineno} — revisar contexto")
        except SyntaxError as e:
            facts.append(f"erro de sintaxe: {e.msg} linha {e.lineno}")
        report = {"file": str(p), "sha256": hashlib.sha256(data).hexdigest(),
                  "audited_at": datetime.now(timezone.utc).isoformat(),
                  "fato_comprovado": facts, "suspeita": suspicions,
                  "nao_verificado": ["comportamento em execução (sem sandbox comprovado)"],
                  "cost_brl": 0, "uses_ai_api": False}
        self.findings.append(report); return report

    def write_report(self, report: dict, report_dir: str) -> str:
        self.authorize("escrever_relatorio")
        d = Path(report_dir); d.mkdir(parents=True, exist_ok=True)
        out = d / (Path(report["file"]).stem + ".auditoria.json")
        import json; out.write_text(json.dumps(report, ensure_ascii=False, indent=2))
        return str(out)
