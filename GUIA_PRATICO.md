# Guia Prático: Como Usar o Bot

## 🚀 Setup inicial (5 minutos)

### Passo 1: Instale dependências
```bash
cd discord_code_bot
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Passo 2: Configure o .env
```bash
cp .env.example .env
```

Edite o arquivo `.env` e preencha:
- `DISCORD_TOKEN` = token do seu bot (criado em https://discord.com/developers)
- `JUDGE0_KEY` = sua chave RapidAPI (https://rapidapi.com/judge0-official/api/judge0-ce)

### Passo 3: Rode o bot
```bash
python run.py
```

Vai aparecer:
```
2024-01-15 10:30:45,123 | INFO | codebot | Bot conectado como MeuBot#1234 (id=1234567890)
```

Pronto! O bot está online no seu Discord.

---

## 💡 Como funciona: 3 formas de usar

### Forma 1: Colar bloco de código direto no chat (SEM comando)

**Você faz:**
```
Olá bot, quanto dá 2 + 2?

```python
print(2 + 2)
```
```

**O bot faz automaticamente:**
```
📤 Resultado (python) — tempo: 0.045s | memória: 12 KB
```
4
```
```

✅ **Não precisa de comando nenhum** — o bot detecta o bloco e executa.

---

### Forma 2: Usar o comando `/run`

Digita no Discord:
```
/run
linguagem: python
codigo: print("Olá mundo")
```

**Resultado:**
```
📤 Resultado (python) — tempo: 0.042s | memória: 11 KB
Olá mundo
```

---

### Forma 3: Usar slash commands especializados

Esses são mais potentes que `/run` porque fazem análise extra.

---

## 📚 Exemplos por comando

### 1️⃣ `/run` — Executa qualquer código

**Caso de uso:** Testar rapidinho um trecho.

Digita:
```
/run
linguagem: javascript
codigo: 
const nums = [1,2,3,4,5];
const sum = nums.reduce((a,b) => a+b, 0);
console.log(sum);
```

Resultado:
```
📤 Resultado (javascript) — tempo: 0.103s | memória: 28 KB
15
```

**Funciona com entrada (stdin)?** Sim! Se o código ler de entrada:
```python
nome = input("Qual seu nome? ")
print(f"Olá {nome}")
```

O bot executa com `stdin=""` (entrada vazia), então o código é interativo. Pra passar uma entrada, o bot lê do campo de comando (futuro melhoramento).

---

### 2️⃣ `/debug` — Passo a passo mostrando variáveis

**Quando usar:** Entender por que um código Python não faz o que você espera.

Digita:
```
/debug
codigo:
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

result = fibonacci(5)
print(result)
```

Resultado:
```
🔍 **Debug passo a passo** (até 60 passos)
L1: -
L2: -
L3: -
L1: result=<function fibonacci at 0x...>
L2: result=<function fibonacci at 0x...>
...
```

**O que mostra:**
- Linha do código (`L1`, `L2`, etc.)
- Todas as variáveis locais e seu valor naquele passo
- Se bater o limite de 60 passos, avisa

**Limitação honesta:** Só funciona em Python. C++, Java, etc. compilam no servidor do Judge0 que não expõe o estado interno durante execução.

---

### 3️⃣ `/complexity` — Estima tempo/espaço (Big O)

**Quando usar:** Saber se seu código escala bem ou fica lento com muitos dados.

Digita:
```
/complexity
linguagem: python
codigo:
def busca_item(lista, alvo):
    for item in lista:
        if item == alvo:
            return True
    return False

# uso
resultado = busca_item([1,2,3,4,5,6,7,8,9,10], 5)
```

Resultado:
```
📊 **Estimativa de complexidade (heurística, não é análise formal)**
⏱️ Tempo estimado: **O(n) (um nível de laço)**
💾 Espaço estimado: **O(1) a O(n) (sem padrão claro de crescimento detectado)**
📝 Observações:
- Esta é uma estimativa por padrões (laços/recursão), não uma prova formal de complexidade.
```

**Exemplo com laço aninhado:**
```
/complexity
linguagem: python
codigo:
def bubble_sort(lista):
    n = len(lista)
    for i in range(n):
        for j in range(n-1):
            if lista[j] > lista[j+1]:
                lista[j], lista[j+1] = lista[j+1], lista[j]
    return lista
```

Resultado:
```
⏱️ Tempo estimado: **O(n²) (dois níveis de laço aninhados)**
💾 Espaço estimado: **O(1) a O(n) (sem padrão claro de crescimento detectado)**
```

**Exemplo com recursão:**
```
/complexity
linguagem: python
codigo:
def fib(n):
    if n <= 1:
        return n
    return fib(n-1) + fib(n-2)  # recursão detectada!
```

Resultado:
```
⏱️ Tempo estimado: **O(2^n) ou pior (recursão detectada — depende de memoização/poda)**
📝 Observações:
- Recursão detectada. Se não houver memoização, o custo pode crescer exponencialmente.
```

---

### 4️⃣ `/optimize` — Sugestões de otimização

**Quando usar:** O bot detecta padrões ineficientes comuns e sugere trocar.

Digita:
```
/optimize
linguagem: python
codigo:
resultado = ""
for i in range(1000):
    resultado += str(i)
```

Resultado:
```
🛠️ **Sugestões de otimização (pattern-based heuristics)**
- Concatenação de string com '+=' dentro de um laço encontrada. Para muitas iterações, é mais rápido juntar tudo em uma lista e usar ''.join(lista) ao final.
```

**Versão melhorada (que você copia/cola pra testar):**
```python
resultado = []
for i in range(1000):
    resultado.append(str(i))
resultado = "".join(resultado)
```

---

### 5️⃣ Quando tem **erro** — Explicação automática

O bot não só mostra o erro, mas explica e sugere correção.

**Exemplo:**
```
/run
linguagem: python
codigo:
lista = [1, 2, 3]
print(lista[5])  # índice fora do intervalo
```

Resultado:
```
🔴 **Erro em tempo de execução:**
```
IndexError: list index out of range
```
💡 **Explicação do erro:** O código tentou acessar uma posição da lista que não existe.
🔧 **Como corrigir:** Confirme o tamanho da lista com len(lista) antes de acessar o índice, ou use um laço 'for item in lista'.
```

**Outro exemplo — NameError:**
```
/run
linguagem: python
codigo:
print(x)  # x nunca foi definido
```

Resultado:
```
🔴 **Erro em tempo de execução:**
```
NameError: name 'x' is not defined
```
💡 **Explicação do erro:** A variável ou função 'x' foi usada antes de ser criada, ou está com o nome escrito errado.
🔧 **Como corrigir:** Confirme se 'x' foi definida antes desta linha e se o nome está exatamente igual (Python diferencia maiúsculas/minúsculas).
```

---

### 6️⃣ `/lang` — Trocar idioma da resposta

**Padrão:** Português

Digita:
```
/lang pt
```
✅ Idioma definido para **Português**.

Agora qualquer erro, aviso ou resultado vem em português.

Pra trocar pra inglês:
```
/lang en
```

✅ Language set to **English**.

**Cada usuário tem seu idioma guardado** — você escolhe uma vez e fica salvo pra sempre (no arquivo `user_prefs.json`).

---

## 🌍 Linguagens suportadas (18 no total)

Digita `/run linguagem: ???` com um desses:

| Linguagem | Aliases aceitos | ID do Judge0 |
|---|---|---|
| Python | `python`, `py`, `python3` | 71 |
| JavaScript/Node | `javascript`, `js`, `node`, `nodejs` | 63 |
| TypeScript | `typescript`, `ts` | 74 |
| Java | `java` | 62 |
| C | `c` | 50 |
| C++ | `cpp`, `c++` | 54 |
| C# | `csharp`, `cs`, `c#` | 51 |
| Go | `go`, `golang` | 60 |
| Rust | `rust`, `rs` | 73 |
| Ruby | `ruby`, `rb` | 72 |
| PHP | `php` | 68 |
| Kotlin | `kotlin`, `kt` | 78 |
| Swift | `swift` | 83 |
| Bash | `bash`, `sh`, `shell` | 46 |
| R | `r` | 80 |
| Lua | `lua` | 64 |
| Perl | `perl` | 85 |
| Haskell | `haskell`, `hs` | 61 |

---

## ⏱️ Limites (pra não quebrar)

| Coisa | Limite | Razão |
|---|---|---|
| Tamanho do código | 6.000 caracteres | Evita enviar 1MB pro Judge0 |
| Saída do programa | 1.800 caracteres | Limite do Discord é 2.000 por mensagem |
| Tempo de execução | 10 segundos (parede) | Código em loop infinito não trava o bot |
| CPU do Judge0 | 5 segundos | Conta só o tempo de CPU, não I/O |
| Memória | 128 MB | Proteção contra memory leak |
| Comandos por usuário | 1 a cada 6 segundos | Não estourar rate limit do Judge0 |
| Passos de debug | 60 linhas máximo | Output não fica gigante |

Se você enviar código maior que isso, o bot avisa com uma mensagem clara.

---

## 🐛 O que fazer se der erro

### Erro 1: "Limite de requisições da API atingido"
```
⚠️ Limite de requisições da API atingido. Espere um pouco e tente de novo.
```

**Causa:** Você ou alguém do servidor usou o bot muitas vezes em pouco tempo.

**Solução:** Espere 30-60 segundos e tente de novo. Se for frequente, considere:
- Fazer uma conta própria no Judge0 RapidAPI (free tier tem limite generoso)
- Self-host o Judge0 em Docker (vira ilimitado)

### Erro 2: "O serviço de execução demorou demais"
```
⚠️ O serviço de execução demorou demais pra responder.
```

**Causa:** Judge0 está sobrecarregado ou sua conexão é lenta.

**Solução:** Tente de novo em alguns segundos.

### Erro 3: "Falha de rede"
```
⚠️ Falha de rede ao falar com o serviço de execução.
```

**Causa:** Problema na sua conexão ou no servidor do Judge0.

**Solução:** Tente de novo. Se persiste, seu firewall pode estar bloqueando.

### Erro 4: Código fica "travado" (demora mais de 10s)

O Judge0 mata o processo automaticamente após 10 segundos. Você recebe:

```
⚠️ O serviço de execução demorou demais pra responder.
```

Exemplo de código que trava:
```python
while True:
    pass  # loop infinito
```

---

## 📊 Exemplo completo: Otimizar uma função

**Você tem uma função lenta e quer entender por quê:**

### Passo 1: Rode pra ver se funciona
```
/run
linguagem: python
codigo:
def encontrar_duplicatas(lista):
    duplicatas = []
    for i in range(len(lista)):
        for j in range(len(lista)):
            if i != j and lista[i] == lista[j]:
                if lista[i] not in duplicatas:
                    duplicatas.append(lista[i])
    return duplicatas

print(encontrar_duplicatas([1,2,2,3,3,3,4]))
```

Resultado:
```
📤 Resultado (python) — tempo: 0.051s | memória: 12 KB
[2, 3]
```

### Passo 2: Vê a complexidade
```
/complexity
linguagem: python
codigo:
def encontrar_duplicatas(lista):
    duplicatas = []
    for i in range(len(lista)):
        for j in range(len(lista)):
            if i != j and lista[i] == lista[j]:
                if lista[i] not in duplicatas:
                    duplicatas.append(lista[i])
    return duplicatas
```

Resultado:
```
⏱️ Tempo estimado: **O(n²) (dois níveis de laço aninhados)**
```

### Passo 3: Pede sugestões
```
/optimize
linguagem: python
codigo:
def encontrar_duplicatas(lista):
    duplicatas = []
    for i in range(len(lista)):
        for j in range(len(lista)):
            if i != j and lista[i] == lista[j]:
                if lista[i] not in duplicatas:
                    duplicatas.append(lista[i])
    return duplicatas
```

Resultado:
```
🛠️ **Sugestões de otimização**
- Laços aninhados detectados. Se um deles está procurando um item dentro do outro 
  (ex: 'if x in lista'), trocar a lista por um set ou dict pode reduzir de O(n²) para O(n).
```

### Passo 4: Você otimiza (baseado na sugestão)
```
/run
linguagem: python
codigo:
def encontrar_duplicatas_rapido(lista):
    return list(set([x for x in lista if lista.count(x) > 1]))

print(encontrar_duplicatas_rapido([1,2,2,3,3,3,4]))
```

Resultado:
```
📤 Resultado (python) — tempo: 0.043s | memória: 11 KB
[2, 3]
```

### Passo 5: Verifica a nova complexidade
```
/complexity
linguagem: python
codigo:
def encontrar_duplicatas_rapido(lista):
    return list(set([x for x in lista if lista.count(x) > 1]))
```

Resultado:
```
⏱️ Tempo estimado: **O(n) (um nível de laço)**
```

✅ Passou de O(n²) pra O(n) — agora escala bem melhor!

---

## 🎯 Casos de uso reais

### 1. Dev compartilhando solução em grupo de estudos
```
Pessoal, segue minha solução pro problema do Fibonacci:

```python
def fib(n):
    if n <= 1:
        return n
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
```

Teste aí!
```

O bot executa automaticamente, todos veem o resultado → código FUNCIONA.

### 2. Entrevistar pessoa de dev remotamente

Entrevistador:
> Ok, escreve uma função que encontra o máximo de um array.

Candidato cola:
```javascript
function max(arr) {
    let resultado = arr[0];
    for (let i = 1; i < arr.length; i++) {
        if (arr[i] > resultado) resultado = arr[i];
    }
    return resultado;
}
console.log(max([3, 7, 2, 9, 1]));
```

Bot executa → resultado é **9** → código funciona → entrevistador vê que sabe programar.

### 3. Aprender nova linguagem

Você quer aprender Go e quer testar rápido:
```go
package main
import "fmt"

func main() {
    numeros := []int{1, 2, 3, 4, 5}
    soma := 0
    for _, n := range numeros {
        soma += n
    }
    fmt.Println("Soma:", soma)
}
```

Não precisa instalar Go, só colar no Discord → bot executa → aprende.

### 4. Debugar um problema de lógica

Seu código deveria fazer X mas faz Y:
```
/debug
codigo:
def calcula_preco(preco, desconto):
    novo_preco = preco - (preco * desconto)
    return novo_preco

p = calcula_preco(100, 0.1)  # deveria ser 90
print(p)
```

Bot mostra cada linha e o valor das variáveis → você vê exatamente aonde torceu.

---

## 🔧 Operação 24/7 (Linux com systemd)

Depois de testar localmente e confirmar que funciona:

```bash
sudo cp codebot.service /etc/systemd/system/
sudo nano /etc/systemd/system/codebot.service  # edita os caminhos
sudo systemctl enable codebot
sudo systemctl start codebot
sudo systemctl status codebot  # confirma
```

Agora se o bot cair:
- systemd reinicia em 5 segundos automaticamente
- O arquivo `codebot.log` mostra todo erro que aconteceu
- Discord reconecta o bot sozinho
- Nunca fica "morto"

Pra ver logs em tempo real:
```bash
sudo journalctl -u codebot -f
```

---

## 🛑 Stop & troubleshooting

**Parar o bot:**
```bash
sudo systemctl stop codebot
```

**Ver status:**
```bash
sudo systemctl status codebot
```

**Ver logs completos:**
```bash
cat codebot.log | tail -100  # últimas 100 linhas
```

**Restartar de novo:**
```bash
sudo systemctl restart codebot
```

---

Pronto! Agora você sabe como funciona. Qualquer dúvida, vê o arquivo `README.md` na pasta do bot.
