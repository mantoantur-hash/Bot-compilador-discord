# -*- coding: utf-8 -*-
"""
judge0_client.py
Cliente assíncrono para o Judge0. Toda chamada de rede tem timeout e
try/except — é o ponto onde um bot "trava" com mais frequência (a rede
externa demora ou cai, e sem timeout o bot fica pendurado pra sempre).
"""

import asyncio
import httpx

import config

logger = config.setup_logging()


class Judge0Error(Exception):
    """Erro genérico de comunicação com o Judge0."""


def _headers():
    headers = {"Content-Type": "application/json"}
    if config.USE_RAPIDAPI:
        headers["X-RapidAPI-Key"] = config.JUDGE0_KEY
        headers["X-RapidAPI-Host"] = config.JUDGE0_HOST
    return headers


async def submit_code(source_code: str, language_id: int, stdin: str = "") -> str:
    """
    Envia o código pro Judge0 e devolve o token da submissão.
    Lança Judge0Error com mensagem clara em caso de falha.
    """
    url = f"{config.JUDGE0_URL}/submissions?base64_encoded=false&wait=false"
    payload = {
        "source_code": source_code,
        "language_id": language_id,
        "stdin": stdin,
        "cpu_time_limit": config.EXECUTION_CPU_TIME,
        "wall_time_limit": config.EXECUTION_WALL_TIME,
        "memory_limit": config.EXECUTION_MEMORY_KB,
    }

    try:
        async with httpx.AsyncClient(timeout=config.HTTP_TIMEOUT) as client:
            resp = await client.post(url, json=payload, headers=_headers())
    except httpx.TimeoutException:
        raise Judge0Error("timeout_submit")
    except httpx.RequestError as exc:
        logger.warning(f"Erro de rede ao submeter código: {exc}")
        raise Judge0Error("network_error")

    if resp.status_code == 429:
        raise Judge0Error("rate_limited")
    if resp.status_code >= 400:
        logger.warning(f"Judge0 respondeu {resp.status_code}: {resp.text[:300]}")
        raise Judge0Error("bad_request")

    try:
        data = resp.json()
        token = data["token"]
    except (ValueError, KeyError):
        raise Judge0Error("invalid_response")

    return token


async def get_result(token: str) -> dict:
    """
    Faz polling do resultado até terminar ou bater o limite de tentativas.
    Nunca espera pra sempre — isso é o que evita o bot "ficar pendurado".
    """
    url = (
        f"{config.JUDGE0_URL}/submissions/{token}"
        "?base64_encoded=false&fields=stdout,stderr,status,time,memory,compile_output,message"
    )

    for attempt in range(config.POLL_MAX_ATTEMPTS):
        try:
            async with httpx.AsyncClient(timeout=config.HTTP_TIMEOUT) as client:
                resp = await client.get(url, headers=_headers())
        except httpx.TimeoutException:
            raise Judge0Error("timeout_poll")
        except httpx.RequestError as exc:
            logger.warning(f"Erro de rede ao consultar resultado: {exc}")
            raise Judge0Error("network_error")

        if resp.status_code == 429:
            raise Judge0Error("rate_limited")
        if resp.status_code >= 400:
            raise Judge0Error("bad_request")

        try:
            data = resp.json()
        except ValueError:
            raise Judge0Error("invalid_response")

        status_id = data.get("status", {}).get("id", 0)
        # 1 = In Queue, 2 = Processing. Qualquer outro valor = terminou.
        if status_id not in (1, 2):
            return data

        await asyncio.sleep(config.POLL_INTERVAL)

    raise Judge0Error("execution_timeout")


async def run_code(source_code: str, language_id: int, stdin: str = "") -> dict:
    """Função de conveniência: submete e já espera o resultado final."""
    token = await submit_code(source_code, language_id, stdin)
    return await get_result(token)
