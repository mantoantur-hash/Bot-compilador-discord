# Bot Discord de Execução de Código

Bot que executa código em 18 linguagens, explica erros, estima complexidade
(Big O) e sugere otimizações — direto no chat do Discord, em português ou
inglês por usuário.

## O que ele faz

- Detecta blocos \`\`\`linguagem ... \`\`\` colados no chat e executa automaticamente
- `/run linguagem codigo` — executa explicitamente
- `/debug codigo` — debug passo a passo, mostrando variáveis (Python apenas)
- `/complexity linguagem codigo` — estimativa heurística de Big O
- `/optimize linguagem codigo` — sugestões de otimização por padrões
- `/lang pt|en` — troca o idioma das respostas (salvo por usuário, persistente)
- `/ajuda` — lista de comandos

Linguagens suportadas: python, javascript, typescript, java, c, cpp, csharp,
go, rust, ruby, php, kotlin, swift, bash, r, lua, perl, haskell (18 no total).

## Por que não trava / não fica "bugando"

- Toda chamada de rede (Judge0) tem timeout — nunca fica esperando pra sempre.
- Todo comando e todo evento tem try/except próprio, com log em arquivo
  (`codebot.log`) e resposta amigável ao usuário em caso de erro — um erro
  num comando nunca derruba o bot inteiro nem trava outros usuários.
- Cooldown de 6s por usuário evita estourar o limite de requisições do
  Judge0 (causa nº1 de bots desse tipo "pararem de responder").
- Preferência de idioma é lida do arquivo de uma vez por mensagem e usada
  de forma consistente do início ao fim da resposta — não troca de idioma
  no meio do texto.
- `discord.py` já reconecta automaticamente em quedas de conexão; o
  `codebot.service` (systemd) reinicia o processo inteiro se ele cair por
  qualquer outro motivo — então o bot nunca fica "morto" por muito tempo.

## Instalação

### 1. Crie o bot no Discord

1. Acesse https://discord.com/developers/applications → "New Application"
2. Vá em "Bot" → "Reset Token" → copie o token
3. Em "Privileged Gateway Intents", ative **Message Content Intent**
4. Em "OAuth2 → URL Generator", marque `bot` e `applications.commands`,
   permissões: Send Messages, Read Message History, Use Slash Commands
5. Use a URL gerada pra convidar o bot pro seu servidor

### 2. Crie a conta no Judge0 (sandbox de execução)

1. Crie conta gratuita: https://rapidapi.com/judge0-official/api/judge0-ce
2. Copie sua chave da RapidAPI (aba "X-RapidAPI-Key")

### 3. Configure o projeto

```bash
cd discord_code_bot
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Edite o `.env` e preencha `DISCORD_TOKEN` e `JUDGE0_KEY`.

### 4. Rode localmente (teste)

```bash
python run.py
```

### 5. Deixe rodando 24/7 sem parar (Linux com systemd)

```bash
sudo cp codebot.service /etc/systemd/system/codebot.service
sudo nano /etc/systemd/system/codebot.service   # ajuste os caminhos /caminho/para/
sudo systemctl daemon-reload
sudo systemctl enable codebot
sudo systemctl start codebot
sudo systemctl status codebot     # confirma que está rodando
```

Se o processo cair por qualquer motivo, o systemd reinicia automaticamente
em 5 segundos (`Restart=always`). Pra ver os logs:

```bash
journalctl -u codebot -f
# ou
tail -f codebot.log
```

## Como editar facilmente

Cada responsabilidade está em um arquivo separado — você nunca precisa
caçar código espalhado:

| Arquivo | O que editar ali |
|---|---|
| `config.py` | Linguagens suportadas, limites, timeouts |
| `texts.py` | TODO texto que o bot envia (pt/en) |
| `error_explainer.py` | Adicionar novos padrões de erro reconhecidos |
| `complexity_analyzer.py` | Lógica da estimativa de Big O |
| `optimizer.py` | Novas regras de sugestão de otimização |
| `main.py` | Comandos do Discord e fluxo principal |

### Exemplo: adicionar uma nova linguagem

Em `config.py`, no `LANGUAGE_MAP`, adicione uma linha:

```python
"scala": 81,  # veja o ID correto em https://ce.judge0.com/languages (GET /languages)
```

### Exemplo: adicionar um novo padrão de erro reconhecido

Em `error_explainer.py`, dentro de `_PATTERNS`, adicione uma tupla:

```python
(r"meu_padrao_de_erro_regex",
 "Explicação em português.",
 "Explanation in English.",
 "Como corrigir em português.",
 "How to fix in English."),
```

### Exemplo: mudar um texto de resposta

Em `texts.py`, ache a chave (ex: `"running"`) nos dois dicionários (`"pt"`
e `"en"`) e edite o texto. Não precisa tocar em mais nada — o resto do
código busca pela chave, não pelo texto literal.

## Limitações honestas (pra não criar expectativa errada)

- `/complexity` e `/optimize` são **heurísticas por padrão de código**, não
  análise formal de compiladores. Funcionam bem pra casos comuns (laços
  aninhados, recursão simples), mas podem errar em código muito incomum.
- `/debug` passo a passo só funciona para **Python** — as outras linguagens
  são compiladas/interpretadas no servidor do Judge0, que não expõe estado
  de variáveis durante a execução.
- O Judge0 gratuito da RapidAPI tem limite de requisições por mês; em uso
  intenso, considere o plano pago ou self-host via Docker (veja a seção
  "Opção B" no `.env.example`).
- Isolamento de execução depende do Judge0 (camada de sandbox madura e
  usada em produção por juízes de programação reais), não de um sandbox
  customizado neste projeto — por isso a recomendação de usá-lo em vez de
  tentar isolar 18 linguagens "na mão".
