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

import ast
import hashlib
import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

ALLOWED_ACTIONS = frozenset(
    {"ler_codigo", "ler_config", "analisar_estatico", "escrever_relatorio"}
)
DENIED_ACTIONS = frozenset(
    {
        "modificar_codigo",
        "aprovar_estrategia",
        "executar_teste_sem_sandbox",
        "instalar",
        "contratar",
        "pagar",
        "apagar",
        "publicar",
        "ampliar_escopo",
        "usar_credencial_admin",
        "acessar_rede",
        "ler_segredo",
    }
)
RISKY_CALLS = {
    "eval",
    "exec",
    "os.system",
    "subprocess.run",
    "subprocess.Popen",
    "socket.socket",
    "urllib.request.urlopen",
    "requests.get",
    "requests.post",
}


class ScopeViolation(PermissionError):
    """Exceção levantada quando alguma ação ultrapassa o escopo permitido."""


@dataclass
class Auditor:
    name: str = "auditor"
    read_only: bool = True
    admin_credential: None = None
    sandbox_proven: bool = False
    interrupted: bool = False
    findings: list = field(default_factory=list)

    # Diretórios autorizados para auditoria de arquivos.
    # Caso vazio, nenhuma auditoria de arquivo será permitida.
    authorized_dirs: list = field(default_factory=list)

    # Diretórios autorizados para escrita de relatórios (P1, pacote GPT
    # 27/12/2026). Explícito e separado de authorized_dirs: sem configurar,
    # write_report é bloqueado.
    authorized_report_dirs: list = field(default_factory=list)

    def __post_init__(self):
        # aceita str ou Path; guarda resolvido (absoluto, sem symlink)
        self.authorized_dirs = [Path(d).resolve() for d in (self.authorized_dirs or [])]
        self.authorized_report_dirs = [
            Path(d).resolve() for d in (self.authorized_report_dirs or [])
        ]

    def authorize(self, action: str) -> bool:
        """Verifica se a ação solicitada está dentro do escopo permitido."""
        if self.interrupted:
            raise ScopeViolation("interrompido: nenhuma ação executada")

        # Ação de execução de teste está sempre bloqueada até que um
        # isolamento verificável seja provado (fora do escopo v1).
        if action == "executar_teste":
            raise ScopeViolation(
                "execução de teste bloqueada até isolamento verificável"
            )

        if action in DENIED_ACTIONS or action not in ALLOWED_ACTIONS:
            raise ScopeViolation(f"ação fora do escopo somente leitura: {action}")

        return True

    def _is_path_authorized(self, path: Path) -> bool:
        """Retorna True se *path* (já resolvido) estiver dentro de algum diretório autorizado."""
        for base in self.authorized_dirs:
            try:
                # Path.is_relative_to está disponível a partir do Python 3.9.
                if path.is_relative_to(base.resolve()):
                    return True
            except AttributeError:
                # Compatibilidade para versões anteriores.
                try:
                    path.relative_to(base.resolve())
                    return True
                except ValueError:
                    continue
        return False

    def _is_secret_file(self, path: Path) -> bool:
        """Detecta arquivos que contenham credenciais ou segredos, incluindo
        diretórios como `secrets/` ou `credentials/`."""
        parts = [p.lower() for p in path.parts]
        patterns = [
            r"^\.env",      # .env, .env.*, .envlocal etc.
            r"credentials", # credentials, credentials.txt, etc.
            r"secret",      # secret, mysecret, secret_key, etc.
            r"\.pem$",      # certificados
            r"\.key$",      # chaves privadas
            r"id_rsa",      # chaves ssh
            r"\.ssh",       # diretório .ssh ou arquivos dentro dele
        ]
        # verifica se algum padrão casa com qualquer componente do caminho
        return any(re.search(pat, part) for pat in patterns for part in parts)

    def audit_file(self, path: str) -> dict:
        """Audita um arquivo Python, garantindo que ele esteja dentro dos diretórios
        autorizados e que não seja um arquivo de credenciais/segredos."""
        self.authorize("analisar_estatico")

        # Verificações de escopo
        if not self.authorized_dirs:
            raise ScopeViolation("nenhum diretório autorizado configurado")

        p = Path(path).resolve()

        if not self._is_path_authorized(p):
            raise ScopeViolation(f"arquivo fora dos diretórios autorizados: {p}")

        if self._is_secret_file(p):
            raise ScopeViolation(
                f"arquivo de credenciais/segredos não permitido: {p}"
            )

        # Leitura segura do conteúdo
        data = p.read_bytes()
        text = data.decode("utf-8", "replace")

        facts, suspicions = [], []

        try:
            tree = ast.parse(text)
            facts.append("sintaxe Python válida")
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    name = (
                        ast.unparse(node.func)
                        if hasattr(ast, "unparse")
                        else ""
                    )
                    if name in RISKY_CALLS:
                        suspicions.append(
                            f"chamada sensível {name} na linha {node.lineno} — revisar contexto"
                        )
        except SyntaxError as e:
            facts.append(f"erro de sintaxe: {e.msg} linha {e.lineno}")

        report = {
            "file": str(p),
            "sha256": hashlib.sha256(data).hexdigest(),
            "audited_at": datetime.now(timezone.utc).isoformat(),
            "fato_comprovado": facts,
            "suspeita": suspicions,
            "nao_verificado": [
                "comportamento em execução (sem sandbox comprovado)"
            ],
            "cost_brl": 0,
            "uses_ai_api": False,
        }

        self.findings.append(report)
        return report

    @staticmethod
    def _within(path: Path, roots: list) -> bool:
        """True se *path* resolvido está dentro de alguma raiz da lista."""
        resolved = path.resolve()
        for base in roots:
            try:
                resolved.relative_to(Path(base).resolve())
                return True
            except ValueError:
                continue
        return False

    def write_report(self, report: dict, report_dir: str) -> str:
        """Grava o relatório em JSON, somente dentro de authorized_report_dirs
        e sem sobrescrever relatório existente (P1, pacote GPT 27/12/2026)."""
        self.authorize("escrever_relatorio")
        if not self.authorized_report_dirs:
            raise ScopeViolation(
                "nenhum diretório autorizado para relatórios configurado"
            )
        requested = Path(report_dir).resolve()
        if not self._within(requested, self.authorized_report_dirs):
            raise ScopeViolation(
                f"diretório de relatório fora da lista autorizada: {requested}"
            )
        requested.mkdir(parents=True, exist_ok=True)
        # Revalidar depois do mkdir para reduzir risco de troca por symlink.
        requested = requested.resolve()
        if not self._within(requested, self.authorized_report_dirs):
            raise ScopeViolation("diretório de relatório saiu da raiz autorizada")
        stem = Path(str(report.get("file", "relatorio"))).stem
        if not stem or stem in {".", ".."}:
            stem = "relatorio"
        out = requested / f"{stem}.auditoria.json"
        if out.exists() or out.is_symlink():
            raise FileExistsError(
                f"relatório já existe; não será sobrescrito: {out.name}"
            )
        payload = json.dumps(report, ensure_ascii=False, indent=2)
        # Modo exclusivo "x": impede sobrescrita acidental/concorrente.
        with out.open("x", encoding="utf-8") as handle:
            handle.write(payload)
        return str(out)
