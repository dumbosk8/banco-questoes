# Perfil da banca

Gerado por `motor/perfil_banca.py` a partir de 1 prova(s) e 6 questões.

## Provas lidas

| arquivo | questões | com gabarito |
|---|---|---|
| prova_2025.txt | 6 | 6 |

## Forma

- Alternativas por questão: {4: 6} (mais comum: **4**)
- Posição do gabarito: A 50.0% · B 33.3% · C 16.7% · D 0.0%
- Correta é a alternativa mais longa em **0.0%** das questões (fora itens, asserção e certo/errado)
- Enunciado: média 104 caracteres, mediana 84 · alternativa: média 17

## Formatos (estimativa automática; confira por amostragem)

| formato | % |
|---|---|
| calculo | 66.7 |
| incorreta | 16.7 |
| itens | 16.7 |

## Fechos de enunciado mais frequentes

- (nenhum repetido)

## Incidência por tema (classificação por vocabulário; 0 questões sem tema identificado)

| tema | % das questões | faixa no projeto |
|---|---|---|
| 1 Matemática financeira | 50.0% | 40% a 60% |
| 2 Estatística descritiva | 50.0% | 40% a 60% |

## Folhas mais cobradas

- 1.1.1 Juros simples: capital, taxa, prazo e montante; desconto racional simples (1)
- 1.2.2 Taxa nominal e taxa efetiva (1)
- 1.2.1 Taxas proporcionais e taxas equivalentes (1)
- 2.1.1 Média, mediana e moda; assimetria (1)
- 2.2.1 Variância e desvio-padrão (populacional e amostral) (1)
- 2.2.2 Coeficiente de variação e amplitude (1)

## Como usar

1. Ajuste `banco.formatos` e `prova.alternativas` no projeto.json para refletir a banca.
2. Se a incidência por tema destoar muito das faixas, revise `temas.<código>.peso`.
3. Rode `python3 motor/lotes.py <projeto> --perfil` para puxar as metas para as folhas mais cobradas.
4. Cole os fechos frequentes e os números acima no prompt de geração (prompts/02-gerar-lote.md).
