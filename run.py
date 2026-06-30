# -*- coding: utf-8 -*-
"""
run.py
Ponto de entrada real. Carrega o .env ANTES de importar main/config, pra
garantir que as variáveis de ambiente já existem quando os outros módulos
forem carregados (essa ordem errada é uma causa comum de "token não
encontrado" mesmo com o .env preenchido).
"""

from dotenv import load_dotenv

load_dotenv()

import main  # noqa: E402  (import depois do load_dotenv é intencional)

if __name__ == "__main__":
    main.main()
