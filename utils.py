# -*- coding: utf-8 -*-
"""
utils.py
Funções pequenas e reaproveitáveis. Mantidas separadas pra não duplicar
lógica (que é uma fonte clássica de bug quando se corrige em um lugar e
esquece o outro).
"""

import re

import config

CODE_BLOCK_RE = re.compile(r"```(\w+)?\n([\s\S]*?)```")


def extract_code_block(message_content: str):
    """
    Retorna (linguagem_ou_None, codigo) do primeiro bloco ```lang ... ``` encontrado.
    Retorna (None, None) se não houver bloco.
    """
    match = CODE_BLOCK_RE.search(message_content)
    if not match:
        return None, None
    lang = (match.group(1) or "").lower().strip()
    code = match.group(2)
    return lang or None, code


def truncate(text: str, max_len: int = None) -> str:
    """Corta texto pro limite seguro do Discord, sempre avisando que foi cortado."""
    max_len = max_len or config.MAX_OUTPUT_LENGTH
    if text is None:
        return ""
    if len(text) <= max_len:
        return text
    return text[:max_len] + "\n... (truncado)"


def chunk_text(text: str, max_len: int = 1900):
    """Divide texto longo em pedaços que cabem em mensagens separadas do Discord."""
    if not text:
        return [""]
    chunks = []
    while len(text) > max_len:
        split_at = text.rfind("\n", 0, max_len)
        if split_at == -1:
            split_at = max_len
        chunks.append(text[:split_at])
        text = text[split_at:]
    chunks.append(text)
    return chunks
