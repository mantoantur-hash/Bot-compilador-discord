# -*- coding: utf-8 -*-
"""
complexity_analyzer.py
Estimativa HEURÍSTICA de complexidade — análise estática simples baseada em
padrões de laços e recursão. Não é (e não finge ser) um analisador formal:
isso é avisado explicitamente na resposta pro usuário, pra não criar a
expectativa de uma certeza que essa abordagem não pode entregar.
"""

import ast
import re


def _analyze_python_ast(source: str):
    """Usa a AST real do Python pra contar profundidade de laços e recursão."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return None  # cai pro fallback por regex

    max_loop_depth = [0]
    has_recursion = [False]
    function_names = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            function_names.add(node.name)

    def loop_depth(node, depth=0):
        max_loop_depth[0] = max(max_loop_depth[0], depth)
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.For, ast.While)):
                loop_depth(child, depth + 1)
            else:
                loop_depth(child, depth)

    loop_depth(tree)

    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            for inner in ast.walk(node):
                if isinstance(inner, ast.Call) and isinstance(inner.func, ast.Name):
                    if inner.func.id == node.name:
                        has_recursion[0] = True

    return {"loop_depth": max_loop_depth[0], "recursion": has_recursion[0]}


def _analyze_generic_regex(source: str):
    """Fallback por regex pra linguagens sem parser disponível aqui."""
    loop_keywords = re.findall(r"\b(for|while)\b", source)
    # Conta indentação crescente como proxy de aninhamento (aproximado, impreciso por design)
    lines = source.splitlines()
    depth = 0
    max_depth = 0
    indent_stack = [0]
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        indent = len(line) - len(line.lstrip())
        while indent_stack and indent < indent_stack[-1]:
            indent_stack.pop()
            depth = max(0, depth - 1)
        if re.match(r"(for|while)\b", stripped):
            depth += 1
            indent_stack.append(indent + 1)
            max_depth = max(max_depth, depth)
    has_loops = len(loop_keywords) > 0
    return {"loop_depth": max_depth if has_loops else 0, "recursion": None}


def estimate_complexity(source: str, language: str) -> dict:
    """
    Retorna {"time": str, "space": str, "notes": [str, ...]}.
    A estimativa é deliberadamente conservadora: prefere dizer "aproximado"
    a fingir precisão que a análise estática simples não tem.
    """
    notes = []

    if language in ("python", "py", "python3"):
        result = _analyze_python_ast(source)
        if result is None:
            notes.append("Código com erro de sintaxe; estimativa pode ser imprecisa.")
            result = _analyze_generic_regex(source)
    else:
        result = _analyze_generic_regex(source)
        notes.append("Linguagem sem parser dedicado: estimativa baseada em padrões de texto, menos precisa.")

    depth = result["loop_depth"]
    recursion = result["recursion"]

    if recursion:
        time_estimate = "O(2^n) ou pior (recursão detectada — depende de memoização/poda)"
        notes.append("Recursão detectada. Se não houver memoização, o custo pode crescer exponencialmente.")
    elif depth == 0:
        time_estimate = "O(1) a O(n) (sem laços aninhados detectados)"
    elif depth == 1:
        time_estimate = "O(n) (um nível de laço)"
    elif depth == 2:
        time_estimate = "O(n²) (dois níveis de laço aninhados)"
    elif depth == 3:
        time_estimate = "O(n³) (três níveis de laço aninhados)"
    else:
        time_estimate = f"O(n^{depth}) ou pior ({depth} níveis de laço aninhados)"

    # Espaço: heurística simples baseada em estruturas de dados visivelmente criadas em laço
    creates_structures_in_loop = bool(re.search(r"(for|while)[^\n]*\n(?:[^\n]*\n){0,3}[^\n]*(append|push|\.add\(|\[\s*\]|\{\s*\})", source))
    space_estimate = "O(n) (estruturas crescendo dentro de laço detectadas)" if creates_structures_in_loop else "O(1) a O(n) (sem padrão claro de crescimento detectado)"

    notes.append("Esta é uma estimativa por padrões (laços/recursão), não uma prova formal de complexidade.")

    return {"time": time_estimate, "space": space_estimate, "notes": notes}
