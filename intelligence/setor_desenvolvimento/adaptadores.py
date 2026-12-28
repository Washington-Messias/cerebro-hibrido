"""Adaptadores reais Groq/Gemini do Setor de Desenvolvimento.

Chaves nunca em codigo/repo/log: chamadas passam pelos conectores
registrados (custom.groq / custom.gemini-cerebro-hibrido) via surrogate;
o provedor troca pela credencial real so em host registrado.
Gemini: chave propria do Cerebro Hibrido (27/12/2026).
Groq: chave existente, cota compartilhada, por decisao de Washington
em 27/12/2026. Cota esgotada (429) vira CotaEsgotada -> AGUARDANDO_COTA,
sem migrar para pago. Custo R$0.
"""
from __future__ import annotations
import json, sys, time, urllib.error, urllib.request

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
try:
    from dynamic_credentials import add_surrogate_to_request, read_json_response
except Exception:  # ambiente sem conector: chamadas reais indisponiveis
    add_surrogate_to_request = None
    read_json_response = None

MODELO_GROQ = "openai/gpt-oss-120b"
MODELO_GEMINI = "gemini-flash-lite-latest"  # flash-latest instavel em 27/12/2026 (503/timeout)

class CotaEsgotada(RuntimeError):
    pass

class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect recusado em chamada autenticada")

def _post(url, body, connector, host, headers=None):
    if add_surrogate_to_request is None:
        raise RuntimeError("conector de credenciais indisponivel neste ambiente")
    for tentativa in range(3):
        req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json", **(headers or {})})
        add_surrogate_to_request(req, connector, allowed_hosts=[host])
        try:
            with urllib.request.build_opener(_NoRedirect()).open(req, timeout=60) as r:
                return read_json_response(r)
        except urllib.error.HTTPError as e:
            if e.code in (500, 502, 503) and tentativa < 2:
                time.sleep(5 * (tentativa + 1)); continue
            raise _erro(e, connector) from e
        except (ConnectionError, TimeoutError, urllib.error.URLError):
            if tentativa < 2:
                time.sleep(5 * (tentativa + 1)); continue
            raise
def _erro(e, connector):
    if e.code == 429:
        return CotaEsgotada(f"cota gratuita esgotada em {connector} (429)")
    return RuntimeError(f"{connector} respondeu HTTP {e.code}")

def groq_chat(prompt: str, modelo: str = MODELO_GROQ) -> str:
    d = _post("https://api.groq.com/openai/v1/chat/completions",
              {"model": modelo, "messages": [{"role": "user", "content": prompt}],
               "temperature": 0.2},
              "custom.groq", "api.groq.com",
              headers={"User-Agent": "cerebro-hibrido-setor/1.0"})
    return d["choices"][0]["message"]["content"]

def gemini_generate(prompt: str, modelo: str = MODELO_GEMINI) -> str:
    d = _post(f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
              {"contents": [{"parts": [{"text": prompt}]}]},
              "custom.gemini-cerebro-hibrido", "generativelanguage.googleapis.com")
    return d["candidates"][0]["content"]["parts"][0]["text"]

PROVEDORES = {"groq": groq_chat, "gemini": gemini_generate}

def extrair_codigo(texto: str) -> str:
    if "```" in texto:
        partes = texto.split("```")
        for p in partes[1::2]:
            linhas = p.strip().splitlines()
            if linhas and linhas[0].strip() in ("python", "py"):
                linhas = linhas[1:]
            codigo = "\n".join(linhas).strip()
            if codigo:
                return codigo + "\n"
    return texto.strip() + "\n"

# --------------------------------------------------------------------------- #
# Integração com o orquestrador (pacote GPT 27/12/2026 — bloqueante do setor)
# --------------------------------------------------------------------------- #
from dataclasses import dataclass

MODELOS = {"groq": MODELO_GROQ, "gemini": MODELO_GEMINI}


@dataclass
class Provedor:
    """Provedor de IA injetável: identidade (nome+modelo) e função de geração.

    O orquestrador recebe Provedor (ou qualquer objeto com nome/modelo/gerar),
    o que permite teste integrado com adaptadores simulados, sem credencial.
    """

    nome: str
    modelo: str
    funcao: object  # Callable[[str], str]

    def gerar(self, prompt: str) -> str:
        return self.funcao(prompt)


def provedores_reais() -> dict:
    """Mapa nome -> Provedor com as chamadas reais Groq/Gemini."""
    return {
        nome: Provedor(nome=nome, modelo=MODELOS[nome], funcao=fn)
        for nome, fn in PROVEDORES.items()
    }


def interpretar_revisao(texto: str) -> list:
    """Texto do revisor -> lista de defeitos. 'SEM_DEFEITOS' = lista vazia."""
    t = (texto or "").strip()
    if not t or "SEM_DEFEITOS" in t.upper():
        return []
    return [ln.strip("- ").strip() for ln in t.splitlines() if ln.strip()]


def montar_callbacks(criador: Provedor, revisor: Provedor) -> dict:
    """Monta gerador/revisor/executor a partir de dois provedores distintos.

    Levanta ValueError se criador e revisor forem o mesmo provedor/modelo:
    quem cria não revisa o próprio trabalho (prova de identidade).
    """
    if criador.nome == revisor.nome or criador.modelo == revisor.modelo:
        raise ValueError(
            "criador e revisor precisam ser provedor/modelo diferentes: "
            f"{criador.nome}/{criador.modelo} vs {revisor.nome}/{revisor.modelo}"
        )

    def gerador(bloco):
        prompt = (
            f"Crie o artefato do bloco '{bloco.titulo}'. "
            f"Critério de aceite: {bloco.criterio_aceite}. "
            "Responda somente com o código, em bloco ```python."
        )
        return extrair_codigo(criador.gerar(prompt))

    def revisor_fn(bloco, artefato):
        prompt = (
            f"Revise o artefato do bloco '{bloco.titulo}' contra o critério: "
            f"{bloco.criterio_aceite}. Aponte defeitos e problemas de segurança, "
            "um por linha. Se não houver defeitos, responda exatamente SEM_DEFEITOS.\n"
            f"Artefato:\n{artefato}"
        )
        return interpretar_revisao(revisor.gerar(prompt))

    def executor_fn(bloco, artefato, defeitos=None):
        prompt = (
            f"Corrija o artefato do bloco '{bloco.titulo}'. "
            f"Critério de aceite: {bloco.criterio_aceite}. "
            f"Defeitos apontados na revisão: {defeitos or []}. "
            "Responda somente com o código corrigido, em bloco ```python.\n"
            f"Artefato atual:\n{artefato}"
        )
        return extrair_codigo(criador.gerar(prompt))

    return {
        "gerador": gerador,
        "revisor": revisor_fn,
        "executor": executor_fn,
        "identidade": {
            "criador": f"{criador.nome}/{criador.modelo}",
            "revisor": f"{revisor.nome}/{revisor.modelo}",
        },
    }
