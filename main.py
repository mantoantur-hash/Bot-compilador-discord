# -*- coding: utf-8 -*-
"""
main.py
Bot Discord de execução de código. Ponto de entrada.

Princípios anti-bug aplicados aqui:
1. TODO comando tem try/except próprio — uma falha em /run nunca derruba /debug.
2. on_command_error e on_error capturam qualquer coisa que escape, loga e
   responde ao usuário em vez de morrer silenciosamente.
3. Cooldown por usuário evita estourar o rate limit do Judge0 (causa nº1 de
   "o bot parou de responder" em bots desse tipo).
4. discord.py já reconecta automaticamente em quedas de conexão; aqui só
   garantimos que client.run não morre por exceção não tratada no loop.
"""

import asyncio
import time

import discord
from discord.ext import commands

import config
import texts
import user_prefs
import utils
import judge0_client
import error_explainer
import complexity_analyzer
import optimizer
import debug_step

logger = config.setup_logging()

intents = discord.Intents.default()
intents.message_content = True  # necessário pra ler o conteúdo de blocos de código

bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)

# Cooldown simples por usuário (user_id -> timestamp da última execução pesada)
_last_run = {}


def _check_cooldown(user_id: int) -> float:
    """Retorna 0 se pode rodar, ou os segundos restantes de espera."""
    now = time.monotonic()
    last = _last_run.get(user_id, 0)
    elapsed = now - last
    if elapsed < config.COMMAND_COOLDOWN_SECONDS:
        return config.COMMAND_COOLDOWN_SECONDS - elapsed
    _last_run[user_id] = now
    return 0


# --------------------------------------------------------------------------
# Eventos de ciclo de vida
# --------------------------------------------------------------------------

@bot.event
async def on_ready():
    logger.info(f"Bot conectado como {bot.user} (id={bot.user.id})")
    try:
        await bot.tree.sync()
    except discord.HTTPException as exc:
        logger.warning(f"Falha ao sincronizar slash commands: {exc}")


@bot.event
async def on_error(event_method, *args, **kwargs):
    # Captura erros em handlers de evento que não passam por comandos.
    logger.exception(f"Erro não tratado no evento '{event_method}'")


@bot.event
async def on_command_error(ctx, error):
    logger.exception(f"Erro em comando '{ctx.command}': {error}")
    lang = user_prefs.get_lang(ctx.author.id)
    try:
        await ctx.send(texts.t(lang, "unexpected_error"))
    except discord.HTTPException:
        pass


# --------------------------------------------------------------------------
# Helper interno: roda o código no Judge0 e formata a resposta
# --------------------------------------------------------------------------

async def _execute_and_reply(channel, author_id, lang_alias, code):
    lang_pref = user_prefs.get_lang(author_id)

    if lang_alias not in config.LANGUAGE_MAP:
        await channel.send(
            texts.t(
                lang_pref, "lang_not_supported",
                lang=lang_alias, list=", ".join(config.SUPPORTED_LANGUAGES_DISPLAY),
            )
        )
        return

    if len(code) > config.MAX_CODE_LENGTH:
        await channel.send(
            texts.t(lang_pref, "code_too_long", n=len(code), max=config.MAX_CODE_LENGTH)
        )
        return

    language_id = config.LANGUAGE_MAP[lang_alias]
    status_msg = await channel.send(texts.t(lang_pref, "running", lang=lang_alias))

    try:
        result = await judge0_client.run_code(code, language_id)
    except judge0_client.Judge0Error as exc:
        error_key = {
            "rate_limited": "judge0_rate_limited",
            "network_error": "judge0_network_error",
            "timeout_submit": "judge0_timeout",
            "timeout_poll": "judge0_timeout",
            "execution_timeout": "judge0_timeout",
        }.get(str(exc), "judge0_generic_error")
        text = texts.t(lang_pref, error_key, code=str(exc))
        await status_msg.edit(content=text)
        return
    except Exception:
        logger.exception("Erro inesperado em _execute_and_reply")
        await status_msg.edit(content=texts.t(lang_pref, "unexpected_error"))
        return

    stdout = result.get("stdout") or ""
    stderr = result.get("stderr") or ""
    compile_output = result.get("compile_output") or ""
    exec_time = result.get("time") or "?"
    exec_mem = result.get("memory") or "?"
    status_desc = result.get("status", {}).get("description", "")

    header = texts.t(lang_pref, "result_header", lang=lang_alias, time=exec_time, mem=exec_mem)
    body_parts = [header]

    if compile_output.strip():
        body_parts.append(texts.t(lang_pref, "compile_error_header"))
        body_parts.append(f"```\n{utils.truncate(compile_output, 700)}\n```")
        body_parts.append(error_explainer.explain_error("", compile_output, lang_pref))
    elif stderr.strip():
        body_parts.append(texts.t(lang_pref, "runtime_error_header"))
        body_parts.append(f"```\n{utils.truncate(stderr, 700)}\n```")
        body_parts.append(error_explainer.explain_error(stderr, "", lang_pref))
    else:
        out_display = stdout.strip() or texts.t(lang_pref, "no_output")
        body_parts.append(f"```\n{utils.truncate(out_display)}\n```")

    if status_desc and status_desc not in ("Accepted",):
        body_parts.insert(1, f"_{status_desc}_")

    full_text = "\n".join(p for p in body_parts if p)
    chunks = utils.chunk_text(full_text)

    try:
        await status_msg.edit(content=chunks[0])
        for extra in chunks[1:]:
            await channel.send(extra)
    except discord.HTTPException as exc:
        logger.warning(f"Falha ao editar/enviar mensagem de resultado: {exc}")


# --------------------------------------------------------------------------
# Listener: detecta blocos de código soltos no chat (sem precisar de comando)
# --------------------------------------------------------------------------

@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return

    try:
        await bot.process_commands(message)

        if message.content.startswith(("!", "/")):
            return  # já tratado como comando, evita executar duas vezes

        lang_alias, code = utils.extract_code_block(message.content)
        if code is None:
            return

        lang_pref = user_prefs.get_lang(message.author.id)
        if lang_alias is None:
            await message.channel.send(
                texts.t(lang_pref, "lang_not_supported", lang="?", list=", ".join(config.SUPPORTED_LANGUAGES_DISPLAY))
            )
            return

        wait = _check_cooldown(message.author.id)
        if wait > 0:
            await message.channel.send(texts.t(lang_pref, "cooldown", seconds=wait))
            return

        await _execute_and_reply(message.channel, message.author.id, lang_alias, code)

    except Exception:
        # Rede de segurança final: NADA aqui pode derrubar o listener.
        logger.exception("Erro não tratado em on_message")
        try:
            lang_pref = user_prefs.get_lang(message.author.id)
            await message.channel.send(texts.t(lang_pref, "unexpected_error"))
        except Exception:
            pass


# --------------------------------------------------------------------------
# Comandos slash
# --------------------------------------------------------------------------

@bot.tree.command(name="lang", description="Define seu idioma de resposta (pt/en) / Set your reply language")
async def cmd_lang(interaction: discord.Interaction, idioma: str):
    idioma = idioma.lower().strip()
    if idioma not in ("pt", "en"):
        await interaction.response.send_message(texts.t("pt", "lang_invalid"), ephemeral=True)
        return
    user_prefs.set_lang(interaction.user.id, idioma)
    await interaction.response.send_message(texts.t(idioma, "lang_set"), ephemeral=True)


@bot.tree.command(name="run", description="Executa um trecho de código / Run a code snippet")
async def cmd_run(interaction: discord.Interaction, linguagem: str, codigo: str):
    lang_pref = user_prefs.get_lang(interaction.user.id)
    wait = _check_cooldown(interaction.user.id)
    if wait > 0:
        await interaction.response.send_message(texts.t(lang_pref, "cooldown", seconds=wait), ephemeral=True)
        return
    await interaction.response.defer()
    try:
        await _execute_and_reply(interaction.channel, interaction.user.id, linguagem.lower().strip(), codigo)
    except Exception:
        logger.exception("Erro em /run")
        await interaction.followup.send(texts.t(lang_pref, "unexpected_error"))


@bot.tree.command(name="debug", description="Debug passo a passo (apenas Python) / Step-by-step debug (Python only)")
async def cmd_debug(interaction: discord.Interaction, codigo: str):
    lang_pref = user_prefs.get_lang(interaction.user.id)
    wait = _check_cooldown(interaction.user.id)
    if wait > 0:
        await interaction.response.send_message(texts.t(lang_pref, "cooldown", seconds=wait), ephemeral=True)
        return

    await interaction.response.defer()
    try:
        if len(codigo) > config.MAX_CODE_LENGTH:
            await interaction.followup.send(
                texts.t(lang_pref, "code_too_long", n=len(codigo), max=config.MAX_CODE_LENGTH)
            )
            return

        result = await asyncio.to_thread(debug_step.run_python_debug, codigo)

        if result["timeout"]:
            await interaction.followup.send(texts.t(lang_pref, "judge0_timeout"))
            return
        if result["error"] and not result["steps"]:
            await interaction.followup.send(f"⚠️ {result['error']}")
            return

        lines = [texts.t(lang_pref, "debug_header", max_steps=config.DEBUG_MAX_STEPS)]
        for step in result["steps"]:
            if "error" in step:
                lines.append(f"❌ {step['error']}")
                continue
            vars_str = ", ".join(f"{k}={v}" for k, v in step["vars"].items()) or "-"
            lines.append(f"L{step['line']}: {vars_str}")

        if len(result["steps"]) >= config.DEBUG_MAX_STEPS:
            lines.append(texts.t(lang_pref, "debug_truncated"))

        full_text = "\n".join(lines)
        for chunk in utils.chunk_text(f"```\n{full_text}\n```"):
            await interaction.followup.send(chunk)

    except Exception:
        logger.exception("Erro em /debug")
        await interaction.followup.send(texts.t(lang_pref, "unexpected_error"))


@bot.tree.command(name="complexity", description="Estima complexidade de tempo/espaço / Estimate time/space complexity")
async def cmd_complexity(interaction: discord.Interaction, linguagem: str, codigo: str):
    lang_pref = user_prefs.get_lang(interaction.user.id)
    await interaction.response.defer()
    try:
        result = complexity_analyzer.estimate_complexity(codigo, linguagem.lower().strip())
        lines = [
            texts.t(lang_pref, "complexity_header"),
            texts.t(lang_pref, "complexity_time", time=result["time"]),
            texts.t(lang_pref, "complexity_space", space=result["space"]),
            texts.t(lang_pref, "complexity_notes"),
        ]
        lines += [f"- {n}" for n in result["notes"]]
        await interaction.followup.send("\n".join(lines))
    except Exception:
        logger.exception("Erro em /complexity")
        await interaction.followup.send(texts.t(lang_pref, "unexpected_error"))


@bot.tree.command(name="optimize", description="Sugestões de otimização / Optimization suggestions")
async def cmd_optimize(interaction: discord.Interaction, linguagem: str, codigo: str):
    lang_pref = user_prefs.get_lang(interaction.user.id)
    await interaction.response.defer()
    try:
        suggestions = optimizer.get_suggestions(codigo, linguagem.lower().strip())
        lines = [texts.t(lang_pref, "optimize_header")]
        if suggestions:
            lines += [f"- {s}" for s in suggestions]
        else:
            lines.append(texts.t(lang_pref, "optimize_none"))
        await interaction.followup.send("\n".join(lines))
    except Exception:
        logger.exception("Erro em /optimize")
        await interaction.followup.send(texts.t(lang_pref, "unexpected_error"))


@bot.tree.command(name="ajuda", description="Lista de comandos / Command list")
async def cmd_help(interaction: discord.Interaction):
    lang_pref = user_prefs.get_lang(interaction.user.id)
    title = texts.t(lang_pref, "help_title")
    body = (
        f"**{title}**\n"
        "`/run linguagem codigo` — executa código\n"
        "`/debug codigo` — debug passo a passo (Python)\n"
        "`/complexity linguagem codigo` — estima Big O\n"
        "`/optimize linguagem codigo` — sugestões de otimização\n"
        "`/lang pt|en` — define idioma\n"
        "Ou cole um bloco \\`\\`\\`linguagem ... \\`\\`\\` direto no chat.\n"
        f"Linguagens: `{', '.join(config.SUPPORTED_LANGUAGES_DISPLAY)}`"
    )
    await interaction.response.send_message(body, ephemeral=True)


# --------------------------------------------------------------------------
# Execução
# --------------------------------------------------------------------------

def main():
    if not config.DISCORD_TOKEN:
        logger.error("DISCORD_TOKEN não definido. Configure o arquivo .env (veja .env.example).")
        return
    try:
        bot.run(config.DISCORD_TOKEN)
    except discord.LoginFailure:
        logger.error("Token do Discord inválido. Verifique DISCORD_TOKEN no .env.")
    except Exception:
        logger.exception("Falha fatal ao iniciar o bot.")


if __name__ == "__main__":
    main()
