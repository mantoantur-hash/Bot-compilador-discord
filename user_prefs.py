# -*- coding: utf-8 -*-
"""
user_prefs.py
Guarda a preferência de idioma de cada usuário em um JSON simples.
Escrita atômica (escreve em arquivo temporário e renomeia) pra nunca
corromper o arquivo se o processo for encerrado no meio de uma gravação.
"""

import json
import os
import threading

import config

logger = config.setup_logging()

_PREFS_FILE = "user_prefs.json"
_lock = threading.Lock()
_cache = None


def _load():
    global _cache
    if _cache is not None:
        return _cache
    if not os.path.exists(_PREFS_FILE):
        _cache = {}
        return _cache
    try:
        with open(_PREFS_FILE, "r", encoding="utf-8") as f:
            _cache = json.load(f)
    except (json.JSONDecodeError, OSError) as exc:
        logger.warning(f"user_prefs.json corrompido ou ilegível, recriando: {exc}")
        _cache = {}
    return _cache


def _save():
    tmp_file = _PREFS_FILE + ".tmp"
    try:
        with open(tmp_file, "w", encoding="utf-8") as f:
            json.dump(_cache, f, ensure_ascii=False, indent=2)
        os.replace(tmp_file, _PREFS_FILE)  # operação atômica no mesmo filesystem
    except OSError as exc:
        logger.error(f"Falha ao salvar user_prefs.json: {exc}")


def get_lang(user_id: int) -> str:
    with _lock:
        data = _load()
        return data.get(str(user_id), config.DEFAULT_LANGUAGE_PREF)


def set_lang(user_id: int, lang: str):
    with _lock:
        data = _load()
        data[str(user_id)] = lang
        _save()
