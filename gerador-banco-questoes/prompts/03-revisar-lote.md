# Prompt · revisar um lote questão a questão

---

Revise o lote `<LOTE>` do projeto `<sigla>` questão a questão, sem subagentes, como foi feito nos bancos
CGE e CGA.

1. `python3 motor/mostra.py projetos/<sigla> <LOTE> > projetos/<sigla>/rev/<LOTE>.txt` e leia em blocos de
   ~500 linhas.
2. Em cada questão confira, nesta ordem:
   - **gabarito**: a marcada com `*` é a única correta? Algum distrator também pode ser defendido?
   - **cálculo**: refaça a conta (rode em Python quando houver dúvida) e confira os distratores numéricos;
   - **norma**: confira prazos, percentuais, quóruns, vedações e exceções no texto de `fontes/norma/`;
   - **enunciado**: claro, sem pista gramatical, concordando com as alternativas;
   - **comentário**: explica o conteúdo e cita a fonte certa;
   - **forma**: correta muito mais longa que as demais, alternativas não paralelas, duplicata de outra questão.
3. Para cada problema, uma entrada em `rev/RB_<LOTE>.json` com `id`, `motivo` e os campos corrigidos
   (ou `"remover": true`). Não mexa em questões sem problema.
4. `python3 motor/aplica_rev.py projetos/<sigla> rev/RB_<LOTE>.json <LOTE>` e
   `python3 motor/duplicatas.py projetos/<sigla>`.
5. Acrescente uma linha em `rev/PROGRESSO.md` e me dê o resumo: quantas questões, quantos ajustes, quais
   ids e por quê (agrupado), e se algum gabarito estava errado.
