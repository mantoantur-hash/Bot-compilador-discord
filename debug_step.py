# -*- coding: utf-8 -*-
"""
debug_step.py
Executa código Python linha a linha usando sys.settrace, mostrando o valor
das variáveis locais em cada passo. Roda em um SUBPROCESSO separado (não no
processo do bot) com timeout e sem acesso à rede do bot, pra um código
malicioso ou em loop infinito não afetar o bot principal.

Aviso de segurança honesto: isso reduz riscos (timeout, processo isolado,
builtins restritos) mas não é uma sandbox de nível kernel. Para uso público
em produção, execute o bot inteiro dentro de um container Docker sem
privilégios e sem acesso à rede externa do host, como camada extra.
"""

import json
import subprocess
import sys
import tempfile
import os

import config

logger = config.setup_logging()

_TRACER_TEMPLATE = r"""
import sys
import json

MAX_STEPS = {max_steps}
_steps = []
_count = {{"n": 0}}

SAFE_BUILTINS = {{
    "print": print, "range": range, "len": len, "int": int, "float": float,
    "str": str, "list": list, "dict": dict, "set": set, "tuple": tuple,
    "bool": bool, "enumerate": enumerate, "zip": zip, "sum": sum,
    "min": min, "max": max, "abs": abs, "sorted": sorted, "reversed": reversed,
    "round": round, "map": map, "filter": filter, "any": any, "all": all,
}}

def _safe_repr(value):
    try:
        r = repr(value)
        return r if len(r) <= 80 else r[:80] + "..."
    except Exception:
        return "<unrepresentable>"

def _tracer(frame, event, arg):
    if frame.f_code.co_filename != "<user_code>":
        return _tracer
    if event == "line":
        if _count["n"] >= MAX_STEPS:
            raise SystemExit("__STEP_LIMIT_REACHED__")
        _count["n"] += 1
        local_vars = {{k: _safe_repr(v) for k, v in frame.f_locals.items() if not k.startswith("__")}}
        _steps.append({{"line": frame.f_lineno, "vars": local_vars}})
    return _tracer

_user_code = {user_code!r}

sys.settrace(_tracer)
try:
    exec(compile(_user_code, "<user_code>", "exec"), {{"__builtins__": SAFE_BUILTINS}})
except SystemExit as e:
    if str(e) != "__STEP_LIMIT_REACHED__":
        _steps.append({{"error": str(e)}})
except Exception as e:
    _steps.append({{"error": f"{{type(e).__name__}}: {{e}}"}})
finally:
    sys.settrace(None)

print("__STEPS_JSON_START__")
print(json.dumps(_steps))
print("__STEPS_JSON_END__")
"""


def run_python_debug(source_code: str) -> dict:
    """
    Roda o tracer em um subprocesso. Retorna:
      {"steps": [...], "error": str|None, "timeout": bool}
    """
    tracer_code = _TRACER_TEMPLATE.format(
        max_steps=config.DEBUG_MAX_STEPS, user_code=source_code
    )

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".py", delete=False, encoding="utf-8"
    ) as f:
        f.write(tracer_code)
        tmp_path = f.name

    try:
        proc = subprocess.run(
            [sys.executable, tmp_path],
            capture_output=True,
            text=True,
            timeout=config.DEBUG_TIMEOUT,
        )
    except subprocess.TimeoutExpired:
        return {"steps": [], "error": "timeout", "timeout": True}
    except OSError as exc:
        logger.error(f"Falha ao iniciar subprocesso de debug: {exc}")
        return {"steps": [], "error": "subprocess_failed", "timeout": False}
    finally:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass

    stdout = proc.stdout or ""
    if "__STEPS_JSON_START__" not in stdout or "__STEPS_JSON_END__" not in stdout:
        return {
            "steps": [],
            "error": proc.stderr.strip()[:500] or "no_output",
            "timeout": False,
        }

    json_part = stdout.split("__STEPS_JSON_START__")[1].split("__STEPS_JSON_END__")[0]
    try:
        steps = json.loads(json_part.strip())
    except json.JSONDecodeError:
        return {"steps": [], "error": "invalid_step_output", "timeout": False}

    return {"steps": steps, "error": None, "timeout": False}
