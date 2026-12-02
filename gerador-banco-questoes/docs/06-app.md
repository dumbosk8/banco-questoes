# Etapa 7 · O app de estudo

```bash
python3 app/build_app.py projetos/<sigla>
python3 testes/teste_app.py projetos/<sigla> --fotos /tmp/fotos   # opcional, com Playwright
```

Gera `projetos/<sigla>/app/index.html`, um arquivo único que abre no navegador. Ele tem:

- **Resolver**: cadernos por tema, subtema ou folha, filtros de dificuldade e situação, ordem aleatória,
  riscar alternativas, comentário após responder, histórico por questão, atalhos de teclado.
- **Simulados**: sorteio nos pesos do projeto (`prova.questoes`, `temas.*.peso`), cronômetro, corte,
  resultado por tema; e as **provas anteriores** na ordem original, se houver.
- **Plano**: meta diária, ritmo, revisões espaçadas, tópicos concluídos, níveis e medalhas.
- **Desempenho**: acerto por tema, subtema e assunto, tópicos fracos.
- **Fórmulas** (de `app.formulas`) e uma **planilha** simples para contas.

O sorteio só libera quando cada tema tem questões suficientes para a faixa máxima; o build avisa.

## Progresso e sincronização

O progresso fica no `localStorage` do navegador, na chave `app.chave`. Publicado como Artifact no Claude
com as capabilities `db` e `user`, o app grava também em `data/users/<usuário>/<chave>` e sincroniza entre
aparelhos. Mudar `app.chave` começa um progresso novo.
