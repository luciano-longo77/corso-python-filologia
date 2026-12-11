"""Configurazione comune dei test del corso.

La fixture `es` carica il file degli esercizi che sta nella stessa cartella del
test. Con la variabile d'ambiente CORSO_SOLUZIONI=1 carica invece soluzioni.py:
serve a verificare che il corso stesso sia coerente.
"""
import importlib.util
import os

import pytest


@pytest.fixture
def es(request):
    cartella = request.path.parent
    nome = "soluzioni" if os.environ.get("CORSO_SOLUZIONI") else "esercizi"
    percorso = cartella / f"{nome}.py"
    spec = importlib.util.spec_from_file_location(f"{cartella.name}_{nome}", percorso)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo
