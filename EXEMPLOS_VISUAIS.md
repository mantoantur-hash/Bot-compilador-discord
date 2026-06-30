# Como Fica No Discord - Exemplos Visuais

## Exemplo 1: Detectar e executar automaticamente

```
[Você escreve no Discord:]
────────────────────────────────────
Pessoal, quanto é 2 + 2?

```python
print(2 + 2)
```
────────────────────────────────────

[O bot responde 2 segundos depois:]
────────────────────────────────────
📤 Resultado (python) — tempo: 0.042s | memória: 11 KB
```
4
```
────────────────────────────────────

✅ Funcionou direto, sem precisar de comando nenhum
```

---

## Exemplo 2: Código com erro (explicado)

```
[Você escreve:]
────────────────────────────────────
```python
lista = [1, 2, 3]
print(lista[10])
```
────────────────────────────────────

[O bot responde:]
────────────────────────────────────
📤 Resultado (python) — tempo: 0.037s | memória: 10 KB

🔴 **Erro em tempo de execução:**
```
IndexError: list index out of range
```

💡 **Explicação do erro:** O código tentou acessar uma posição da lista que não existe.

🔧 **Como corrigir:** Confirme o tamanho da lista com len(lista) antes de acessar o índice, ou use um laço 'for item in lista'.
────────────────────────────────────

✅ Não só mostra o erro, mas explica e diz como consertar
```

---

## Exemplo 3: Comando /run

```
[Você digita:]
────────────────────────────────────
/run
linguagem: javascript
codigo: console.log("Olá mundo!")
────────────────────────────────────

[Aparece uma mensagem temporária:]
────────────────────────────────────
⏳ Executando código em **javascript**...
────────────────────────────────────

[Alguns segundos depois, atualiza pra:]
────────────────────────────────────
📤 Resultado (javascript) — tempo: 0.103s | memória: 28 KB
```
Olá mundo!
```
────────────────────────────────────

✅ A primeira mensagem ("Executando...") é editada com o resultado
```

---

## Exemplo 4: Debug passo a passo

```
[Você digita:]
────────────────────────────────────
/debug
codigo:
x = 5
y = x * 2
print(y)
────────────────────────────────────

[Bot responde:]
────────────────────────────────────
🔍 **Debug passo a passo** (até 60 passos)
```
L1: -
L2: x=5
L3: x=5, y=10
L4: x=5, y=10
```
────────────────────────────────────

Mostra cada linha executada e o valor das variáveis naquele momento
```

---

## Exemplo 5: Análise de complexidade

```
[Você digita:]
────────────────────────────────────
/complexity
linguagem: python
codigo:
for i in range(10):
    for j in range(10):
        print(i, j)
────────────────────────────────────

[Bot responde:]
────────────────────────────────────
📊 **Estimativa de complexidade (heurística, não é análise formal)**
⏱️ Tempo estimado: **O(n²) (dois níveis de laço aninhados)**
💾 Espaço estimado: **O(1) a O(n) (sem padrão claro de crescimento detectado)**
📝 Observações:
- Esta é uma estimativa por padrões (laços/recursão), não uma prova formal de complexidade.
────────────────────────────────────

✅ Detecta laços aninhados e calcula Big O
```

---

## Exemplo 6: Sugestões de otimização

```
[Você digita:]
────────────────────────────────────
/optimize
linguagem: python
codigo:
resultado = ""
for i in range(1000):
    resultado += str(i)
print(resultado)
────────────────────────────────────

[Bot responde:]
────────────────────────────────────
🛠️ **Sugestões de otimização (pattern-based heuristics)**
- Concatenação de string com '+=' dentro de um laço encontrada. Para muitas iterações, 
  é mais rápido juntar tudo em uma lista e usar ''.join(lista) ao final.
────────────────────────────────────

✅ Detecta a ineficiência e sugere trocar
```

---

## Exemplo 7: Trocar idioma

```
[Você digita:]
────────────────────────────────────
/lang en
────────────────────────────────────

[Bot responde:]
────────────────────────────────────
✅ Language set to **English**.
────────────────────────────────────

[Agora qualquer erro/resultado vem em English]

[Você digita:]
────────────────────────────────────
```python
print(undefined_variable)
```
────────────────────────────────────

[Bot responde em English:]
────────────────────────────────────
📤 Result (python) — time: 0.031s | memory: 9 KB

🔴 **Runtime error:**
```
NameError: name 'undefined_variable' is not defined
```

💡 **Error explanation:** The variable or function 'undefined_variable' was used without being declared.

🔧 **How to fix:** Declare the variable with 'let'/'const' before using it, or check the spelling.
────────────────────────────────────
```

---

## Exemplo 8: Código grande com múltiplas mensagens

Se a saída for MUITO grande (> 1900 caracteres), o bot envia em várias mensagens:

```
[Você digita:]
────────────────────────────────────
```python
for i in range(100):
    print(f"Linha {i}: " + "x" * 50)
```
────────────────────────────────────

[Bot envia PRIMEIRA mensagem:]
────────────────────────────────────
📤 Resultado (python) — tempo: 0.054s | memória: 15 KB
```
Linha 0: xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
Linha 1: xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
Linha 2: xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
...
```
────────────────────────────────────

[Seguida de SEGUNDA mensagem:]
────────────────────────────────────
```
...
Linha 47: xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
Linha 48: xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```
... (truncado)
```
────────────────────────────────────

✅ Paginação automática, nunca fica gigante numa única mensagem
```

---

## Exemplo 9: Cooldown (proteção contra spam)

```
[Você digita 3 comandos muito rápido seguidos:]
────────────────────────────────────
/run linguagem: python codigo: print(1)
/run linguagem: python codigo: print(2)
/run linguagem: python codigo: print(3)
────────────────────────────────────

[Primeiro executa, segundo tá OK, terceiro:]
────────────────────────────────────
⏳ Você está enviando comandos rápido demais. Espere 4.2s.
────────────────────────────────────

✅ Evita sobrecarregar a API do Judge0
```

---

## Exemplo 10: Quando a API tá sobrecarregada

```
[Você digita:]
────────────────────────────────────
```python
print("oi")
```
────────────────────────────────────

[Às vezes vem:]
────────────────────────────────────
⚠️ Limite de requisições da API atingido. Espere um pouco e tente de novo.
────────────────────────────────────

Depois de 30s você tenta de novo e funciona
```

---

## Exemplo 11: Caso de uso real - Grupo de estudos

```
[João]:
Pessoal, fiz o exercício de bubble sort, alguém testa?

```python
def bubble_sort(lista):
    n = len(lista)
    for i in range(n):
        for j in range(0, n-i-1):
            if lista[j] > lista[j+1]:
                lista[j], lista[j+1] = lista[j+1], lista[j]
    return lista

print(bubble_sort([64, 34, 25, 12, 22, 11, 90]))
```

[Bot executa automaticamente]:
📤 Resultado (python) — tempo: 0.045s | memória: 12 KB
```
[11, 12, 22, 25, 34, 64, 90]
```

[Maria]:
Legal! Funciona! Passa pro sort crescente?

[João]:
Já é crescente, vê lá — tá [11, 12, 22, ...]. Se quiser decrescente eu inverto o if.

✅ Discussão em tempo real, código testado na hora
```

---

## Exemplo 12: Caso de uso real - Entrevista técnica

```
[Entrevistador]:
Escreve uma função que soma um array

[Candidato]:
```javascript
function sum(arr) {
    let total = 0;
    for (let i = 0; i < arr.length; i++) {
        total += arr[i];
    }
    return total;
}
console.log(sum([1, 2, 3, 4, 5]));
```

[Bot executa]:
📤 Resultado (javascript) — tempo: 0.088s | memória: 24 KB
```
15
```

[Entrevistador]:
Ok, funciona. Agora me mostra a complexidade dessa função.

[Candidato]:
/complexity
linguagem: javascript
codigo:
function sum(arr) {
    let total = 0;
    for (let i = 0; i < arr.length; i++) {
        total += arr[i];
    }
    return total;
}

[Bot]:
⏱️ Tempo estimado: **O(n) (um nível de laço)**

[Entrevistador]:
Perfeito. Passou na etapa técnica.

✅ Entrevista 100% em tempo real, sem sair do Discord
```

---

## Resumo: O bot aparece assim no Discord

```
Você → digita ou cola código
       ↓
Bot → detecta automaticamente (se for bloco ```langage```)
      OU você usa /run /debug /complexity /optimize
       ↓
Bot → mostra mensagem "⏳ Executando..."
       ↓
Judge0 (sandbox seguro) → executa o código
       ↓
Bot → mostra resultado com header "📤 Resultado"
      ou erro com explicação "💡 Explicação"
      ou análise de complexidade "📊 Estimativa"
      ou sugestões "🛠️ Sugestões"
```

**Tudo é instantâneo** (< 2s) pra casos normais, **nunca trava o bot** (timeout automático), 
**nunca expõe erro** (tudo é logged em arquivo), **sempre em português ou inglês** 
(conforme você escolheu com /lang).

**Pronto! Agora sabe exatamente como funciona.**
