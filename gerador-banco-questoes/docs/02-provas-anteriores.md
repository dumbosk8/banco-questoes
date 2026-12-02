# Etapa 2 · Provas anteriores → perfil da banca

## Formato das provas

Uma prova por arquivo `.txt` (UTF-8) em `fontes/provas/`. Converta PDFs com `pdftotext -layout` e limpe
cabeçalhos, rodapés e numeração de página.

```
Questão 12
Texto do enunciado, em uma ou mais linhas.
I – item, se houver
II – item
A) alternativa
B) alternativa
...
Gabarito: C            ← opcional, dentro da questão
```

Também valem `12.` ou `12)` no início da questão e `(A)`, `a)`, `A.` nas alternativas. O gabarito pode
ficar num arquivo `<mesmo nome>.gab.txt` com pares `1 C`, `2-A`, `3: ANULADA`. Em provas Certo/Errado,
cada item é uma "questão" sem alternativas, com gabarito `C` ou `E`.

## Rodar

```bash
python3 motor/perfil_banca.py projetos/<sigla>
```

Saídas:

- `rev/perfil_banca.md`: número de alternativas, posição do gabarito, formatos, tamanhos, quanto a
  correta é a mais longa, fechos de enunciado frequentes, incidência por tema e folhas mais cobradas.
- `spec/perfil_banca.json`: os mesmos números, para `lotes.py --perfil` e para os prompts.
- `spec/provas_app.json`: as questões com gabarito, para a seção "Provas anteriores" do app.

## Conferência manual (obrigatória)

A classificação de formato e de tópico é automática, por regras e vocabulário. Confira uma amostra:

- Tópico errado: corrija em `spec/provas_subs.json` (`{"P1-03": "1.2.1"}`; P<prova>-<questão>) e rode de novo.
- Formato errado: ajuste os percentuais de `banco.formatos` à mão; eles são o alvo da geração.

Depois, escreva `fontes/guia_estilo.md` com `prompts/01-perfil-da-banca.md`: como a banca formula
enunciados, que tipo de distrator usa, que temas cobra com cálculo, que pegadinhas repete.

## Direitos

Provas são de terceiros: deixe o repositório privado. O banco deve ser inédito; `duplicatas.py` avisa
quando uma questão gerada fica parecida demais com uma questão anterior.
