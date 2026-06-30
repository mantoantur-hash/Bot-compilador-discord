# -*- coding: utf-8 -*-
"""
optimizer.py
Sugestões de otimização por DETECÇÃO DE PADRÕES (regex/AST simples), não por
um otimizador real de compilador. Cada sugestão é honesta sobre ser uma
heurística — evita o bug de "alucinar" um problema que não existe.
"""

import ast
import re


def _suggestions_python(source: str) -> list:
    suggestions = []
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return suggestions

    # Concatenação de string dentro de laço (lento em Python; join é melhor)
    for node in ast.walk(tree):
        if isinstance(node, (ast.For, ast.While)):
            for inner in ast.walk(node):
                if isinstance(inner, ast.AugAssign) and isinstance(inner.op, ast.Add):
                    suggestions.append(
                        "Concatenação de string com '+=' dentro de um laço encontrada. "
                        "Para muitas iterações, é mais rápido juntar tudo em uma lista e usar ''.join(lista) ao final."
                    )
                    break

    # Laços aninhados fazendo busca linear (sugestão de usar set/dict)
    nested_loops = 0
    for node in ast.walk(tree):
        if isinstance(node, (ast.For, ast.While)):
            for inner in ast.walk(node):
                if inner is not node and isinstance(inner, (ast.For, ast.While)):
                    nested_loops += 1
                    break
    if nested_loops > 0:
        suggestions.append(
            "Laços aninhados detectados. Se um deles está procurando um item dentro do outro "
            "(ex: 'if x in lista'), trocar a lista por um set ou dict pode reduzir de O(n²) para O(n)."
        )

    # range(len(...)) em vez de enumerate
    if re.search(r"range\(\s*len\(", source):
        suggestions.append(
            "Uso de 'range(len(lista))' encontrado. Geralmente 'for i, item in enumerate(lista)' "
            "é mais legível e igualmente eficiente."
        )

    # Chamada de função pura repetida com mesmos argumentos dentro de laço (sugestão de memoização)
    function_defs = {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            calls_self = any(
                isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id == node.name
                for c in ast.walk(node)
            )
            if calls_self:
                suggestions.append(
                    f"A função '{node.name}' parece recursiva. Se ela recalcula os mesmos valores várias vezes, "
                    "considere usar @functools.lru_cache ou memoização manual com um dicionário."
                )

    if "import *" in source:
        suggestions.append(
            "Uso de 'import *' encontrado. Isso pode causar conflitos de nomes e dificulta saber de onde "
            "cada função vem; prefira importar nomes específicos."
        )

    return suggestions


def _suggestions_generic(source: str, language: str) -> list:
    suggestions = []

    # Laços aninhados (proxy textual simples)
    if len(re.findall(r"\bfor\b|\bwhile\b", source)) >= 2 and re.search(
        r"(for|while)[^\n]*\{[^{}]*(for|while)", source, re.DOTALL
    ):
        suggestions.append(
            "Laços aninhados detectados. Verifique se uma busca interna pode ser substituída por uma "
            "estrutura de acesso rápido (hash map / dicionário / set)."
        )

    if language in ("javascript", "js", "typescript", "ts") and "==" in source and "===" not in source:
        suggestions.append(
            "Uso de '==' em vez de '===' encontrado. Em JavaScript/TypeScript, '===' evita conversões de "
            "tipo implícitas que costumam causar bugs sutis."
        )

    if language in ("java", "cpp", "c++", "c") and re.search(r"\bString\s*\+\s*=|strcat\(", source):
        suggestions.append(
            "Concatenação repetida de strings detectada. Em laços longos, considere StringBuilder (Java) "
            "ou evitar realocações repetidas (C/C++)."
        )

    return suggestions


def get_suggestions(source: str, language: str) -> list:
    """Retorna lista de strings com sugestões. Lista vazia = nada óbvio encontrado."""
    if language in ("python", "py", "python3"):
        return _suggestions_python(source)
    return _suggestions_generic(source, language)
