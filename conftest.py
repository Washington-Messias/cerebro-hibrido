"""Garante a raiz do repositório em sys.path para imports `intelligence.*`
e `core.*` nos testes, independente do diretório de invocação do pytest."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
