"""Executor isolado do Setor de Desenvolvimento — demonstração comprovável.

Executa os testes de um artefato em subprocesso Python separado com:
- modo isolado do interpretador (`-I -E -s`): ignora PYTHONPATH, variáveis
  PYTHON* e site do usuário;
- ambiente mínimo construído do zero (não herda segredos do processo pai);
- diretório temporário próprio como cwd (artefato e testes só existem lá);
- limites de recurso via rlimit (CPU, memória, tamanho de arquivo, nº de
  arquivos abertos) e timeout de parede;
- rede: quando `unshare -rn` (user+net namespace) está disponível e passa
  na sonda, o subprocesso roda sem nenhuma interface de rede além de
  loopback interno do namespace (na prática, sem rota). Quando a sonda
  falha, o resultado registra rede_isolada=False — nunca declaramos
  isolamento que não foi provado.

Limite honesto: isto é isolamento em nível de processo/namespace neste
host, não é container com imagem própria nem sandbox de kernel dedicado.
"""
from __future__ import annotations

import os
import resource
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

_REDE_OK = None  # cache da sonda de unshare


def _sonda_rede() -> bool:
    global _REDE_OK
    if _REDE_OK is None:
        try:
            r = subprocess.run(
                ["unshare", "-rn", "true"], capture_output=True, timeout=10
            )
            _REDE_OK = r.returncode == 0
        except Exception:
            _REDE_OK = False
    return _REDE_OK


def _limites(timeout_s: int):
    def aplicar():
        resource.setrlimit(resource.RLIMIT_CPU, (timeout_s + 1, timeout_s + 2))
        resource.setrlimit(resource.RLIMIT_AS, (512 * 1024 * 1024,) * 2)
        resource.setrlimit(resource.RLIMIT_FSIZE, (1024 * 1024,) * 2)
        resource.setrlimit(resource.RLIMIT_NOFILE, (64, 64))

    return aplicar


def executar_testes_isolado(
    artefato_codigo: str, testes_codigo: str, timeout_s: int = 15
) -> dict:
    """Roda `testes_codigo` (script Python com asserts, importa `artefato`)
    em subprocesso isolado. Retorna dict de evidência; aprovado=True só se
    o processo sair com código 0 dentro do timeout."""
    rede = _sonda_rede() and shutil.which("unshare") is not None
    with tempfile.TemporaryDirectory(prefix="cerebro-exec-") as td:
        base = Path(td)
        (base / "artefato.py").write_text(artefato_codigo, encoding="utf-8")
        (base / "test_artefato.py").write_text(testes_codigo, encoding="utf-8")
        # -I remove o diretório do script de sys.path; o runner injeta
        # explicitamente apenas o cwd (diretório temporário do artefato).
        runner = (
            "import os, runpy, sys; "
            "sys.path.insert(0, os.getcwd()); "
            "runpy.run_path('test_artefato.py', run_name='__main__')"
        )
        cmd = [sys.executable, "-I", "-E", "-s", "-c", runner]
        if rede:
            cmd = ["unshare", "-rn"] + cmd
        env = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "HOME": td}
        try:
            r = subprocess.run(
                cmd,
                cwd=td,
                env=env,
                capture_output=True,
                text=True,
                timeout=timeout_s,
                preexec_fn=_limites(timeout_s),
            )
            return {
                "aprovado": r.returncode == 0,
                "returncode": r.returncode,
                "stdout": (r.stdout or "")[-2000:],
                "stderr": (r.stderr or "")[-2000:],
                "timeout": False,
                "rede_isolada": rede,
                "ambiente_limpo": True,
                "cwd_temporario": True,
                "limites": "cpu/memoria/arquivo via rlimit",
            }
        except subprocess.TimeoutExpired:
            return {
                "aprovado": False,
                "returncode": None,
                "stdout": "",
                "stderr": "timeout",
                "timeout": True,
                "rede_isolada": rede,
                "ambiente_limpo": True,
                "cwd_temporario": True,
                "limites": "cpu/memoria/arquivo via rlimit",
            }
