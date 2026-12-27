"""Gerado pelo setor de desenvolvimento (criador Groq, revisor Gemini) em 27/12/2026."""
"""Módulo para gerar slugs a partir de texto."""

import re
import unicodedata


def slug(texto: str) -> str:
    """Converte texto em slug: minúsculas, sem acentos e hifens únicos."""
    # Normaliza e remove acentos
    texto = unicodedata.normalize("NFKD", texto)
    texto = texto.encode("ascii", "ignore").decode()
    # Minúsculas
    texto = texto.lower()
    # Substitui sequências não alfanuméricas por hífen
    texto = re.sub(r"[^a-z0-9]+", "-", texto)
    # Remove hífens das pontas
    return texto.strip("-")
