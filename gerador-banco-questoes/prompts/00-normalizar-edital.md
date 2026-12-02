# Prompt · normalizar o edital

Cole o conteúdo programático do edital abaixo do prompt (ou aponte o arquivo).

---

Transforme o conteúdo programático abaixo em `fontes/programa.txt` do projeto `<sigla>`, seguindo
`docs/01-edital.md`:

1. Uma linha por tópico, com código numérico hierárquico (`1`, `1.1`, `1.1.1`...). Nível 1 = disciplina/tema.
2. Preserve a ordem e o texto do edital. Não invente, não junte e não omita tópicos; só quebre listas
   corridas ("1 A. 2 B. 3 C.") em linhas.
3. Se o edital já é numerado, mantenha a numeração dele. Se não é, numere em sequência dentro de cada tema.
4. Tópicos longos demais para uma folha podem ganhar um nível abaixo (1.2.1, 1.2.2) com os subitens que
   o próprio edital lista.
5. No fim, liste em mensagem para mim: os temas com número de folhas, o `nivel_folha` sugerido e qualquer
   trecho ambíguo do edital (tópico que pode ser lido de duas formas, legislação sem número, etc.).

Depois rode `python3 motor/arvore.py projetos/<sigla>` e mostre o resumo.

<cole aqui o conteúdo programático>
