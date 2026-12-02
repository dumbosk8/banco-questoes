# Prompt · ajustar indicadores de um lote

Use quando o `valida.py` mostrar correta longa demais, gabarito ou formatos fora do alvo.

---

No lote `<LOTE>` do projeto `<sigla>`, rode `python3 motor/valida.py projetos/<sigla> <LOTE>` e corrija os
indicadores fora da meta **sem mudar o conteúdo das questões**:

- **Correta mais longa acima da meta**: liste as questões em que a correta é a única mais longa; alongue
  um ou dois distratores com detalhes plausíveis (condição, prazo, justificativa errada), até ficarem do
  mesmo tamanho ou maiores. Não encurte a correta se isso tirar precisão.
- **Formatos fora do alvo**: converta algumas questões `direta` em `itens`, `duas` ou `incorreta` (ou o
  contrário), mantendo folha, dificuldade e conteúdo.
- **Gabarito desequilibrado nos formatos fixos**: troque a ordem das combinações ou reescreva itens para
  mudar a combinação correta.

Grave tudo em `rev/RB_<LOTE>_ind.json`, aplique com `aplica_rev.py` e mostre os indicadores antes e depois.
