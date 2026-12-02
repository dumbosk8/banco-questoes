# Etapa 4 · Geração das questões

O Claude escreve rascunhos compactos em `q/rasc/<LOTE>_<parte>.json` (até `banco.parte_max` por parte),
seguindo `prompts/02-gerar-lote.md`, e o `converte.py` gera o arquivo final.

## Formato do rascunho

Uma lista de linhas `[sub, dif, formato, enunciado, alternativas, ok, comentário, tab?]`:

```json
["1.1.1", "fácil", "calculo", "Um capital de R$ 2.000,00 ... Os juros obtidos são de:",
 ["R$ 240,00", "R$ 252,32", "R$ 2.240,00", "R$ 120,00"], 0,
 "J = C × i × n = 2.000 × 0,02 × 6 = R$ 240. R$ 252,32 seria o juro composto; R$ 2.240 é o montante."]
```

- `sub`: folha de `spec/lotes.json`. `dif`: `fácil`, `média` ou `difícil`.
- `ok`: índice da correta (0 = A). Nos formatos que giram, escreva a correta em qualquer posição: o
  `converte.py` a move para equilibrar o gabarito.
- `tab` (opcional): tabela `{"cab": [...], "lin": [[...], ...]}` mostrada acima das alternativas, ou texto
  com a memória de cálculo.

## Formatos

| formato | quando usar | estrutura | gira? |
|---|---|---|---|
| `direta` | conceito, definição, característica | pergunta ou frase a completar | sim |
| `incorreta` | listas de características, exceções | "é INCORRETO afirmar que" / "EXCETO"; uma alternativa falsa | sim |
| `caso` | aplicação a uma situação | situação concreta + pergunta | sim |
| `calculo` | fórmulas | dados + pergunta; distratores = erros típicos de conta | sim |
| `itens` | várias afirmações | `\nI – ...\nII – ...\nIII – ...\nEstá correto o que se afirma em:` + combinações | não |
| `duas` | estilo ANBIMA | `\nO analista A afirma...\nO analista B argumenta...` + Somente A / Somente B / Ambos / Nenhum | não |
| `assercao` | estilo Cesgranrio/Enade | asserção I PORQUE asserção II + as 5 alternativas clássicas | não |
| `ce` | Cebraspe | um item; alternativas `["Certo", "Errado"]` | não |

Nos formatos fixos, distribua o gabarito à mão entre as combinações ao longo do lote.

## Converter

```bash
python3 motor/converte.py projetos/<sigla> L01 1        # numera L01-001...; parte 2 continua a numeração
```
