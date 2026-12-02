# Critérios de qualidade

Os mesmos critérios usados nos bancos CFG, CGE e CGA. Os marcados com ⚙ são verificados pelo `valida.py`
ou pelo `duplicatas.py`; os demais, na revisão.

## Cobertura

- ⚙ Toda folha da árvore com pelo menos `banco.min_por_folha` questões; metas por folha cumpridas.
- ⚙ Mix de dificuldade e de formatos perto do alvo do projeto (tolerância de uns 5 pontos).
- Cada folha cobrada em ângulos diferentes: conceito, aplicação, exceção, cálculo (quando couber).

## Enunciado

- ⚙ Pelo menos 40 caracteres; uma única pergunta clara; sem ambiguidade de tempo, sujeito ou unidade.
- No estilo da banca: fechos, tamanho e tom do `fontes/guia_estilo.md`.
- Sem pistas: nada no enunciado que entregue a resposta por eliminação gramatical (concordância de
  gênero/número entre enunciado e alternativas).
- ⚙ `itens` com `I –`, `II –` em linhas próprias; `duas` com as duas afirmações em linhas próprias.

## Alternativas

- ⚙ Número certo de alternativas, sem repetição, sem letra no texto, sem "todas/nenhuma das anteriores".
- Uma única correta, defensável pela norma ou pela teoria de referência.
- Distratores plausíveis, construídos a partir de erros reais: fórmula trocada, conceito vizinho, prazo ou
  percentual da regra errado, exceção esquecida, sinal invertido.
- ⚙ A correta não pode ser a mais longa com frequência (meta `banco.max_correta_mais_longa`, em geral 35%).
- Alternativas paralelas: mesma estrutura gramatical e tamanho parecido.
- ⚙ Gabarito equilibrado entre as posições.

## Comentário

- ⚙ Entre 80 e 420 caracteres (alvo 120 a 300); não começa com "alternativa", "correta", "letra", "gabarito".
- Explica o **conteúdo**: por que a correta está certa e onde erram os distratores mais tentadores.
- Normativo: cita a fonte (artigo, inciso, item) conferida no texto de `fontes/norma/`.
- Cálculo: mostra a conta completa e a origem dos distratores numéricos.

## Correção

- Todo cálculo refeito na revisão (rode a conta, não confie na memória).
- Todo fato normativo conferido no texto vigente da norma; sem texto, a questão fica marcada para o
  usuário decidir.
- ⚙ Sem duplicatas internas (semelhança ≥ 0,5) que não sejam variações intencionais de cálculo.
- ⚙ Sem questões parecidas demais com as provas anteriores (semelhança ≥ 0,35).
