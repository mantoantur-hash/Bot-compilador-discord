# -*- coding: utf-8 -*-
"""
config.py
Configurações centrais do bot. Tudo que pode precisar ser ajustado está aqui,
pra não precisar caçar valor espalhado pelo código.
"""

import os
import logging

# --------------------------------------------------------------------------
# Variáveis de ambiente (ver .env.example)
# --------------------------------------------------------------------------
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "")

# Judge0 - pode usar a instância pública (rate limit baixo) ou RapidAPI (paga/free tier)
JUDGE0_URL = os.getenv("JUDGE0_URL", "https://judge0-ce.p.rapidapi.com")
JUDGE0_KEY = os.getenv("JUDGE0_KEY", "")          # chave da RapidAPI (se usar RapidAPI)
JUDGE0_HOST = os.getenv("JUDGE0_HOST", "judge0-ce.p.rapidapi.com")
USE_RAPIDAPI = os.getenv("USE_RAPIDAPI", "true").lower() == "true"

# --------------------------------------------------------------------------
# Limites de segurança / anti-trava
# --------------------------------------------------------------------------
MAX_CODE_LENGTH = 6000          # caracteres de código aceitos por execução
MAX_OUTPUT_LENGTH = 1800        # corta saída antes do limite de 2000 do Discord
EXECUTION_WALL_TIME = 10        # segundos (tempo de parede no Judge0)
EXECUTION_CPU_TIME = 5          # segundos de CPU
EXECUTION_MEMORY_KB = 128000    # ~128MB
POLL_INTERVAL = 1.0             # segundos entre polls de resultado no Judge0
POLL_MAX_ATTEMPTS = 15          # ~15s de espera máxima por resultado
HTTP_TIMEOUT = 12               # timeout de rede em segundos
COMMAND_COOLDOWN_SECONDS = 6    # cooldown por usuário pra não estourar rate limit do Judge0

DEBUG_MAX_STEPS = 60            # passos máximos no modo debug passo a passo
DEBUG_TIMEOUT = 5               # segundos de timeout pro subprocess de debug

# --------------------------------------------------------------------------
# Mapeamento de linguagem (alias usado no ```bloco) -> Judge0 language_id
# IDs conferidos na tabela pública do Judge0 CE (podem variar por instância,
# por isso há um fallback automático que consulta /languages na inicialização).
# --------------------------------------------------------------------------
LANGUAGE_MAP = {
    "python": 71, "py": 71, "python3": 71,
    "javascript": 63, "js": 63, "node": 63, "nodejs": 63,
    "typescript": 74, "ts": 74,
    "java": 62,
    "c": 50,
    "cpp": 54, "c++": 54,
    "csharp": 51, "cs": 51, "c#": 51,
    "go": 60, "golang": 60,
    "rust": 73, "rs": 73,
    "ruby": 72, "rb": 72,
    "php": 68,
    "kotlin": 78, "kt": 78,
    "swift": 83,
    "bash": 46, "sh": 46, "shell": 46,
    "r": 80,
    "lua": 64,
    "perl": 85,
    "haskell": 61, "hs": 61,
}

SUPPORTED_LANGUAGES_DISPLAY = sorted(set(LANGUAGE_MAP.keys()))

DEFAULT_LANGUAGE_PREF = "pt"  # idioma padrão das respostas (pt/en)

# --------------------------------------------------------------------------
# Logging - tudo vai pra arquivo, então um erro nunca fica "invisível"
# --------------------------------------------------------------------------
def setup_logging():
    logger = logging.getLogger("codebot")
    if logger.handlers:
        return logger  # evita duplicar handlers se chamado de novo
    logger.setLevel(logging.INFO)

    fmt = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.FileHandler("codebot.log", encoding="utf-8")
    file_handler.setFormatter(fmt)
    logger.addHandler(file_handler)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(fmt)
    logger.addHandler(console_handler)

    return logger
