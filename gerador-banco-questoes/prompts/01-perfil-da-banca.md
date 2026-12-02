# Prompt · perfil da banca e guia de estilo

---

No projeto `<sigla>`, rode `python3 motor/perfil_banca.py projetos/<sigla>` e leia `rev/perfil_banca.md`.
Depois:

1. Leia pelo menos 30 questões das provas em `fontes/provas/` (ou todas, se forem menos), de provas e
   temas diferentes.
2. Confira a classificação automática de formato e de tópico em uma amostra de 15 questões. Corrija os
   tópicos errados em `spec/provas_subs.json` e rode o perfil de novo.
3. Escreva `fontes/guia_estilo.md` com, no máximo, uma página:
   - como a banca abre e fecha enunciados (com 5 a 10 exemplos de fechos, sem copiar questões inteiras);
   - tamanho típico de enunciado e de alternativa;
   - formatos usados e em que temas cada um aparece;
   - como são os distratores (erros de conta, troca de conceito, prazos e percentuais da norma, exceções);
   - temas e folhas mais cobrados e o que neles a banca costuma perguntar;
   - pegadinhas recorrentes.
4. Proponha os ajustes em `projeto.json` (`prova.alternativas`, `banco.formatos`, `banco.dificuldade`,
   pesos dos temas) e espere minha aprovação antes de gravar.
