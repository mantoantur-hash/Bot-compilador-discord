# -*- coding: utf-8 -*-
"""
texts.py
TODOS os textos do bot ficam aqui, em dois idiomas. Isso é o que evita o bug
clássico de "começa em português e termina em inglês": cada string é buscada
por chave + idioma, nunca escrita solta no meio do código.
"""

TEXTS = {
    "pt": {
        "lang_set": "✅ Idioma definido para **Português**.",
        "lang_invalid": "⚠️ Idioma inválido. Use `pt` ou `en`.",
        "no_code_block": (
            "⚠️ Não encontrei um bloco de código. Use:\n"
            "\\`\\`\\`python\nseu_codigo_aqui\n\\`\\`\\`"
        ),
        "lang_not_supported": (
            "⚠️ Linguagem `{lang}` não suportada. Linguagens disponíveis:\n`{list}`"
        ),
        "code_too_long": "⚠️ Código muito grande ({n} caracteres). Limite: {max} caracteres.",
        "running": "⏳ Executando código em **{lang}**...",
        "result_header": "📤 Resultado ({lang}) — tempo: {time}s | memória: {mem} KB",
        "no_output": "(sem saída)",
        "compile_error_header": "🔴 **Erro de compilação:**",
        "runtime_error_header": "🔴 **Erro em tempo de execução:**",
        "judge0_rate_limited": "⚠️ Limite de requisições da API atingido. Espere um pouco e tente de novo.",
        "judge0_network_error": "⚠️ Falha de rede ao falar com o serviço de execução. Tente novamente em alguns segundos.",
        "judge0_timeout": "⚠️ O serviço de execução demorou demais pra responder. Tente novamente.",
        "judge0_generic_error": "⚠️ Não consegui executar o código agora ({code}). Tente novamente em breve.",
        "unexpected_error": (
            "❌ Ocorreu um erro inesperado e foi registrado no log. "
            "Isso não derruba o bot — pode tentar de novo."
        ),
        "cooldown": "⏳ Você está enviando comandos rápido demais. Espere {seconds:.0f}s.",
        "debug_only_python": "⚠️ O modo debug passo a passo funciona apenas para Python no momento.",
        "debug_header": "🔍 **Debug passo a passo** (até {max_steps} passos)",
        "debug_truncated": "\n... (saída truncada, limite de passos atingido)",
        "complexity_header": "📊 **Estimativa de complexidade (heurística, não é análise formal)**",
        "complexity_time": "⏱️ Tempo estimado: **{time}**",
        "complexity_space": "💾 Espaço estimado: **{space}**",
        "complexity_notes": "📝 Observações:",
        "optimize_header": "🛠️ **Sugestões de otimização (heurísticas baseadas em padrões)**",
        "optimize_none": "✅ Não encontrei padrões problemáticos óbvios no código.",
        "help_title": "📖 Comandos disponíveis",
        "explain_header": "💡 **Explicação do erro:**",
        "explain_fix": "🔧 **Como corrigir:**",
        "explain_generic": (
            "Não reconheci esse erro especificamente, mas aqui está a saída crua. "
            "Revise a linha indicada na mensagem de erro."
        ),
    },
    "en": {
        "lang_set": "✅ Language set to **English**.",
        "lang_invalid": "⚠️ Invalid language. Use `pt` or `en`.",
        "no_code_block": (
            "⚠️ I couldn't find a code block. Use:\n"
            "\\`\\`\\`python\nyour_code_here\n\\`\\`\\`"
        ),
        "lang_not_supported": (
            "⚠️ Language `{lang}` not supported. Available languages:\n`{list}`"
        ),
        "code_too_long": "⚠️ Code too long ({n} characters). Limit: {max} characters.",
        "running": "⏳ Running code in **{lang}**...",
        "result_header": "📤 Result ({lang}) — time: {time}s | memory: {mem} KB",
        "no_output": "(no output)",
        "compile_error_header": "🔴 **Compile error:**",
        "runtime_error_header": "🔴 **Runtime error:**",
        "judge0_rate_limited": "⚠️ API rate limit reached. Wait a bit and try again.",
        "judge0_network_error": "⚠️ Network failure talking to the execution service. Try again in a few seconds.",
        "judge0_timeout": "⚠️ The execution service took too long to respond. Try again.",
        "judge0_generic_error": "⚠️ Couldn't run the code right now ({code}). Try again shortly.",
        "unexpected_error": (
            "❌ An unexpected error occurred and was logged. "
            "This doesn't crash the bot — feel free to try again."
        ),
        "cooldown": "⏳ You're sending commands too fast. Wait {seconds:.0f}s.",
        "debug_only_python": "⚠️ Step-by-step debug mode currently works only for Python.",
        "debug_header": "🔍 **Step-by-step debug** (up to {max_steps} steps)",
        "debug_truncated": "\n... (output truncated, step limit reached)",
        "complexity_header": "📊 **Complexity estimate (heuristic, not formal analysis)**",
        "complexity_time": "⏱️ Estimated time: **{time}**",
        "complexity_space": "💾 Estimated space: **{space}**",
        "complexity_notes": "📝 Notes:",
        "optimize_header": "🛠️ **Optimization suggestions (pattern-based heuristics)**",
        "optimize_none": "✅ No obvious problematic patterns found in the code.",
        "help_title": "📖 Available commands",
        "explain_header": "💡 **Error explanation:**",
        "explain_fix": "🔧 **How to fix:**",
        "explain_generic": (
            "I didn't recognize this error specifically, but here's the raw output. "
            "Check the line indicated in the error message."
        ),
    },
}


def t(lang: str, key: str, **kwargs) -> str:
    """Busca um texto pela chave no idioma dado, com fallback seguro para pt."""
    lang = lang if lang in TEXTS else "pt"
    template = TEXTS[lang].get(key, TEXTS["pt"].get(key, key))
    try:
        return template.format(**kwargs)
    except (KeyError, IndexError):
        return template
