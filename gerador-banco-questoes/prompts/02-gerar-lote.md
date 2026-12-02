# Prompt · gerar uma parte de um lote

Preencha `<sigla>`, `<LOTE>` e `<parte>`. Uma parte tem até `banco.parte_max` questões.

---

Gere a parte `<parte>` do lote `<LOTE>` do projeto `<sigla>`.

Antes de escrever, leia: `CLAUDE.md`, `projeto.json`, as folhas e metas do lote em `spec/lotes.json`,
`fontes/guia_estilo.md`, `rev/perfil_banca.md` e os textos de `fontes/norma/` que tratam das folhas do
lote. Se já existem partes anteriores, rode `python3 motor/valida.py projetos/<sigla> <LOTE>` para ver o
que falta por folha, dificuldade e formato.

Escreva `q/rasc/<LOTE>_<parte>.json` no formato de `docs/04-geracao.md`:

- Distribua as questões pelas folhas conforme as metas que faltam; siga o mix de dificuldade e de formatos
  do projeto; nos formatos fixos (itens, duas, assercao, ce), alterne a combinação correta.
- Questões inéditas, no estilo da banca (fechos, tamanho, tipo de distrator), sem copiar provas anteriores.
- Uma correta defensável; distratores plausíveis a partir de erros reais; alternativas paralelas e de
  tamanho parecido (a correta não pode ser a mais longa com frequência).
- Comentário de 120 a 300 caracteres que explica o conteúdo; em norma, cite artigo/item conferido no
  texto; em cálculo, mostre a conta e a origem dos distratores. Faça todas as contas de verdade.
- Se faltar texto de norma para alguma folha, não escreva de memória: pule a folha e me avise.

Depois rode:

```bash
python3 motor/converte.py projetos/<sigla> <LOTE> <parte>
python3 motor/valida.py projetos/<sigla> <LOTE>
```

Corrija no rascunho e reconverta (`--sobrescrever`) até não haver erros; essa parte ainda não foi revisada,
então reconverter é seguro. Me diga em poucas linhas: questões geradas, folhas cobertas, indicadores e
qualquer tópico que precisou de fonte.
