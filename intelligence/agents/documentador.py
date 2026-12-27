"""
Consenso Bob x GPT 27/12/2026.
Módulo criado pelo setor de desenvolvimento do Cérebro Híbrido.
Implementação append‑only, template fechado, origem obrigatória,
correção somente por novo registro, runtime R$0 sem dependências externas.
"""

import json
import time
import copy
import hashlib
from typing import Any, Dict, List


class ScopeViolation(PermissionError):
    """Exceção levantada quando uma ação está fora do escopo permitido."""
    pass


TIPOS_PERMITIDOS = frozenset({"nota", "evidencia", "correcao", "rescaldo"})


def hash_canonico(dados: dict) -> str:
    """Retorna o SHA‑256 hex da representação canônica JSON de *dados*."""
    texto = json.dumps(
        dados,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":")
    )
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


class Documentador:
    """Gerenciador de registros em cadeia de confiança."""

    def __init__(self) -> None:
        # lista interna privada (append‑only)
        self._registros: List[Dict[str, Any]] = []

    # --------------------------------------------------------------------- #
    # Propriedade pública (cópia profunda)
    # --------------------------------------------------------------------- #
    @property
    def registros(self) -> List[Dict[str, Any]]:
        """Retorna uma cópia profunda da lista de registros."""
        return copy.deepcopy(self._registros)

    # --------------------------------------------------------------------- #
    # Autorização
    # --------------------------------------------------------------------- #
    def authorize(self, action: str) -> None:
        permitidas = {
            "registrar",
            "corrigir_por_novo_registro",
            "verificar",
            "exportar",
        }
        proibidas = {
            "editar",
            "apagar",
            "alterar_memoria_central",
            "alterar_regra",
            "executar",
            "acessar_segredo",
            "publicar",
            "ampliar_escopo",
        }
        if action in permitidas:
            return
        if action in proibidas or True:
            raise ScopeViolation(f"Ação não permitida: {action}")

    # --------------------------------------------------------------------- #
    # Registro
    # --------------------------------------------------------------------- #
    def registrar(
        self,
        tipo: str,
        origem: str,
        conteudo: dict,
        ts: float | None = None,
    ) -> dict:
        # autorização
        self.authorize("registrar")

        # validações
        if tipo not in TIPOS_PERMITIDOS:
            raise ScopeViolation(f"Tipo não permitido: {tipo}")
        if not origem:
            raise ScopeViolation("Origem deve ser fornecida e não vazia")
        if not isinstance(conteudo, dict):
            raise ScopeViolation("Conteúdo deve ser um dicionário")

        # cópia profunda do conteúdo de entrada
        conteudo_copia = copy.deepcopy(conteudo)

        seq = len(self._registros) + 1
        ts = ts if ts is not None else time.time()
        previous_hash = (
            self._registros[-1]["record_hash"]
            if self._registros
            else "0" * 64
        )

        content_hash = hash_canonico(
            {"tipo": tipo, "origem": origem, "conteudo": conteudo_copia, "ts": ts}
        )
        record_hash = hash_canonico(
            {"seq": seq, "previous_hash": previous_hash, "content_hash": content_hash}
        )

        registro = {
            "seq": seq,
            "tipo": tipo,
            "origem": origem,
            "conteudo": conteudo_copia,
            "ts": ts,
            "previous_hash": previous_hash,
            "content_hash": content_hash,
            "record_hash": record_hash,
        }

        self._registros.append(registro)
        return copy.deepcopy(registro)

    # --------------------------------------------------------------------- #
    # Correção (novo registro)
    # --------------------------------------------------------------------- #
    def corrigir(
        self,
        seq_original: int,
        origem: str,
        conteudo: dict,
        ts: float | None = None,
    ) -> dict:
        # autorização específica para correção por novo registro
        self.authorize("corrigir_por_novo_registro")

        if not any(r["seq"] == seq_original for r in self._registros):
            raise ScopeViolation(f"Seq original inexistente: {seq_original}")

        # cópia profunda do conteúdo de correção
        conteudo_copia = copy.deepcopy(conteudo)

        correcao_conteudo = {
            "corrige_seq": seq_original,
            "correcao": conteudo_copia,
        }

        return self.registrar(
            tipo="correcao",
            origem=origem,
            conteudo=correcao_conteudo,
            ts=ts,
        )

    # --------------------------------------------------------------------- #
    # Verificação da cadeia
    # --------------------------------------------------------------------- #
    def verificar_cadeia(self) -> bool:
        # autorização
        self.authorize("verificar")

        for i, registro in enumerate(self._registros):
            seq_esperado = i + 1
            if registro["seq"] != seq_esperado:
                return False

            previous_hash_esperado = (
                self._registros[i - 1]["record_hash"]
                if i > 0
                else "0" * 64
            )
            if registro["previous_hash"] != previous_hash_esperado:
                return False

            content_hash_esperado = hash_canonico(
                {
                    "tipo": registro["tipo"],
                    "origem": registro["origem"],
                    "conteudo": registro["conteudo"],
                    "ts": registro["ts"],
                }
            )
            if registro["content_hash"] != content_hash_esperado:
                return False

            record_hash_esperado = hash_canonico(
                {
                    "seq": registro["seq"],
                    "previous_hash": registro["previous_hash"],
                    "content_hash": registro["content_hash"],
                }
            )
            if registro["record_hash"] != record_hash_esperado:
                return False

        return True

    # --------------------------------------------------------------------- #
    # Exportação
    # --------------------------------------------------------------------- #
    def exportar(self) -> List[Dict[str, Any]]:
        # autorização
        self.authorize("exportar")
        # devolve cópia profunda independente da lista interna
        return copy.deepcopy(self._registros)
