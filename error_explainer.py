# -*- coding: utf-8 -*-
"""
error_explainer.py
Detecta padrões de erro comuns (por regex) na saída stderr/compile_output
do Judge0 e devolve uma explicação + sugestão de correção no idioma do
usuário. Se nada bater, devolve um fallback honesto (nunca inventa causa).
"""

import re

import texts

# Cada entrada: (regex, chave_explicacao_pt, chave_explicacao_en, chave_fix_pt, chave_fix_en)
# Padrões agrupados por "família" de erro pra cobrir várias linguagens com poucas regras.
_PATTERNS = [
    # --- Python ---
    (r"IndentationError", 
     "Erro de indentação: um bloco de código não está alinhado corretamente.",
     "Indentation error: a code block isn't aligned correctly.",
     "Verifique se todas as linhas do mesmo bloco usam o mesmo número de espaços (não misture tabs com espaços).",
     "Check that every line in the same block uses the same number of spaces (don't mix tabs and spaces)."),
    (r"NameError: name '(\w+)' is not defined",
     "A variável ou função '{0}' foi usada antes de ser criada, ou está com o nome escrito errado.",
     "The variable or function '{0}' was used before being created, or its name is misspelled.",
     "Confirme se '{0}' foi definida antes desta linha e se o nome está exatamente igual (Python diferencia maiúsculas/minúsculas).",
     "Make sure '{0}' was defined before this line and that the name matches exactly (Python is case-sensitive)."),
    (r"TypeError",
     "Uma operação foi feita entre tipos incompatíveis (ex: somar texto com número).",
     "An operation was performed between incompatible types (e.g. adding text to a number).",
     "Confira os tipos das variáveis envolvidas com print(type(x)) antes da operação que falhou.",
     "Check the types of the variables involved with print(type(x)) before the failing operation."),
    (r"IndexError: list index out of range",
     "O código tentou acessar uma posição da lista que não existe.",
     "The code tried to access a list position that doesn't exist.",
     "Confirme o tamanho da lista com len(lista) antes de acessar o índice, ou use um laço 'for item in lista'.",
     "Check the list size with len(list) before indexing, or use a 'for item in list' loop instead."),
    (r"KeyError: '?(\w+)'?",
     "A chave '{0}' não existe no dicionário.",
     "The key '{0}' does not exist in the dictionary.",
     "Use dicionario.get('{0}') (que retorna None em vez de erro) ou verifique com 'if \"{0}\" in dicionario'.",
     "Use dict.get('{0}') (which returns None instead of erroring) or check with 'if \"{0}\" in dict' first."),
    (r"ZeroDivisionError",
     "O código tentou dividir um número por zero.",
     "The code tried to divide a number by zero.",
     "Adicione uma verificação 'if divisor != 0:' antes da divisão.",
     "Add a check 'if divisor != 0:' before the division."),
    (r"ModuleNotFoundError: No module named '(\w+)'",
     "O módulo '{0}' não está instalado ou disponível no ambiente de execução.",
     "Module '{0}' is not installed or available in the execution environment.",
     "No ambiente do Judge0 só bibliotecas padrão estão disponíveis; remova a dependência ou use uma alternativa da stdlib.",
     "In the Judge0 environment only standard libraries are available; remove the dependency or use a stdlib alternative."),

    # --- C / C++ ---
    (r"expected ';' before",
     "Falta um ponto e vírgula (;) no final de uma instrução.",
     "Missing a semicolon (;) at the end of a statement.",
     "Adicione ';' no final da linha anterior à indicada pelo erro.",
     "Add ';' at the end of the line right before the one shown in the error."),
    (r"segmentation fault",
     "O programa acessou uma área de memória inválida (ex: ponteiro nulo ou fora dos limites de um array).",
     "The program accessed invalid memory (e.g. a null pointer or out-of-bounds array access).",
     "Verifique se todos os ponteiros foram inicializados e se os índices de array estão dentro do tamanho alocado.",
     "Check that all pointers are initialized and array indices stay within the allocated size."),
    (r"undefined reference to",
     "O linker não encontrou a implementação de uma função declarada.",
     "The linker couldn't find the implementation of a declared function.",
     "Confirme se a função foi definida (não só declarada) e se o arquivo com sua implementação foi incluído.",
     "Make sure the function is defined (not just declared) and that the file with its implementation is included."),

    # --- Java ---
    (r"NullPointerException",
     "O código tentou usar um objeto que era null (não foi inicializado).",
     "The code tried to use an object that was null (not initialized).",
     "Inicialize o objeto antes de usá-lo ou adicione uma verificação 'if (obj != null)'.",
     "Initialize the object before using it, or add a check 'if (obj != null)'."),
    (r"cannot find symbol",
     "O compilador não encontrou uma variável, método ou classe referenciada.",
     "The compiler couldn't find a referenced variable, method, or class.",
     "Verifique se o nome está escrito corretamente e se foi declarado/importado antes do uso.",
     "Check that the name is spelled correctly and was declared/imported before use."),

    # --- JavaScript / Node ---
    (r"is not defined",
     "Uma variável ou função foi usada sem ter sido declarada.",
     "A variable or function was used without being declared.",
     "Declare a variável com 'let'/'const' antes de usá-la, ou confira se o nome está correto.",
     "Declare the variable with 'let'/'const' before using it, or check the spelling."),
    (r"is not a function",
     "O código tentou chamar algo que não é uma função (ex: undefined ou um objeto).",
     "The code tried to call something that isn't a function (e.g. undefined or an object).",
     "Confirme o que está sendo chamado com console.log(typeof valor) antes da chamada.",
     "Check what's being called with console.log(typeof value) before calling it."),

    # --- Genérico (qualquer linguagem) ---
    (r"syntax error",
     "Há um erro de sintaxe — algo na estrutura do código não segue as regras da linguagem.",
     "There's a syntax error — something in the code structure doesn't follow the language's rules.",
     "Releia a linha indicada no erro com atenção a parênteses, chaves e pontuação.",
     "Re-read the indicated line carefully, paying attention to parentheses, braces, and punctuation."),
]


def explain_error(stderr: str, compile_output: str, lang: str) -> str:
    """
    Recebe stderr e/ou compile_output do Judge0 e devolve texto explicativo.
    lang: 'pt' ou 'en'.
    """
    combined = f"{compile_output or ''}\n{stderr or ''}".strip()
    if not combined:
        return ""

    idx_explain = 1 if lang == "en" else 0
    idx_fix = 3 if lang == "en" else 2
    # ajuste de índices: tupla é (regex, exp_pt, exp_en, fix_pt, fix_en)

    for pattern, exp_pt, exp_en, fix_pt, fix_en in _PATTERNS:
        match = re.search(pattern, combined, re.IGNORECASE)
        if match:
            groups = match.groups()
            explanation = (exp_en if lang == "en" else exp_pt)
            fix = (fix_en if lang == "en" else fix_pt)
            try:
                explanation = explanation.format(*groups)
                fix = fix.format(*groups)
            except (IndexError, KeyError):
                pass  # se não houver grupos suficientes, mantém o texto sem formatar
            header_e = texts.t(lang, "explain_header")
            header_f = texts.t(lang, "explain_fix")
            return f"{header_e} {explanation}\n{header_f} {fix}"

    return texts.t(lang, "explain_generic")
