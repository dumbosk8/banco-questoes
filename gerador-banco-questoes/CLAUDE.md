# Regras para o Claude neste repositório

Este repositório gera bancos de questões a partir de edital e provas anteriores. Os scripts de `motor/`
fazem o trabalho mecânico; a redação e a revisão das questões são suas. Siga estas regras sempre.

## Como trabalhar

- Responda e escreva sempre em português do Brasil.
- Trabalhe **em fases**, um lote (ou uma parte de lote) por vez, e pare ao fim de cada fase para o usuário
  aprovar. Diga o que foi feito e o que vem a seguir em poucas linhas.
- Economize: **não dispare ondas de subagentes** para gerar ou revisar. Gere e revise você mesmo, em
  sequência. Subagente só se o usuário pedir.
- Antes de começar um projeto, leia `projeto.json`, `spec/arvore.json`, `rev/perfil_banca.md` e
  `fontes/guia_estilo.md` (se existir).
- Registre o andamento em `rev/PROGRESSO.md` (uma linha por lote: gerado, validado, revisado, ajustes).
- Não publique nada (GitHub, Artifact, e-mail) sem pedido explícito do usuário.

## Ordem das etapas

1. **Edital** → `fontes/programa.txt` normalizado (prompt `prompts/00-normalizar-edital.md`) →
   `python3 motor/arvore.py <projeto>`. Confira com o usuário os pesos dos temas antes de seguir.
2. **Provas anteriores** → `python3 motor/perfil_banca.py <projeto>` → leia `rev/perfil_banca.md`,
   confira por amostragem a classificação de formatos e tópicos, corrija tópicos em
   `spec/provas_subs.json` e escreva `fontes/guia_estilo.md` (prompt `prompts/01-perfil-da-banca.md`).
3. **Lotes** → `python3 motor/lotes.py <projeto> --perfil` (sem `--perfil` se não houver provas).
4. **Geração** por lote, em partes de até `banco.parte_max` questões (prompt `prompts/02-gerar-lote.md`):
   escreva `q/rasc/<LOTE>_<parte>.json` e rode `python3 motor/converte.py <projeto> <LOTE> <parte>`.
5. **Validação**: `python3 motor/valida.py <projeto> <LOTE>`. Corrija todos os erros. Acompanhe os
   indicadores: gabarito equilibrado, mix de dificuldade e formatos perto do alvo, correta mais longa
   abaixo da meta.
6. **Revisão** questão a questão (prompt `prompts/03-revisar-lote.md`):
   `python3 motor/mostra.py <projeto> <LOTE> > <projeto>/rev/<LOTE>.txt`, leia em blocos, escreva
   `rev/RB_<LOTE>.json` e aplique com `python3 motor/aplica_rev.py <projeto> rev/RB_<LOTE>.json <LOTE>`.
7. **Duplicatas**: `python3 motor/duplicatas.py <projeto>` ao fim de cada lote.
8. **App**: `python3 app/build_app.py <projeto>` e, se o Playwright existir,
   `python3 testes/teste_app.py <projeto>`.

## Regras de conteúdo (resumo de docs/criterios-de-qualidade.md)

- Uma única alternativa correta e defensável; as demais claramente erradas para quem domina o conteúdo,
  mas plausíveis para quem não domina (erros típicos: fórmula trocada, conceito vizinho, exceção esquecida).
- Nada de "todas/nenhuma das anteriores". Alternativas sem letra no texto.
- A correta não pode ser sistematicamente a mais longa ou a mais detalhada: alongue distratores.
- Comentário de 120 a 300 caracteres que **explica o conteúdo**: por que a correta está certa e onde está
  o erro dos distratores mais tentadores. Em tópicos normativos, cite artigo, inciso ou item da norma.
  Em cálculo, mostre a conta e de onde vêm os distratores numéricos.
- Confira todo cálculo (rode a conta). Confira todo fato normativo no texto em `fontes/norma/`. Se não
  houver texto da norma para um tópico, avise o usuário em vez de escrever de memória.
- Questões **inéditas**: imite o estilo da banca (fechos de enunciado, tamanho, formatos), nunca o texto
  de uma questão anterior.
- Siga as metas de `spec/lotes.json` por folha e o mix de `banco.dificuldade` e `banco.formatos`.

## Cuidados com os arquivos

- Nunca reconverta do rascunho uma parte que já recebeu correções da revisão (as correções se perdem).
- Corrija questões em `q/` só por meio de `rev/RB_*.json` + `aplica_rev.py`, para ficar registrado.
- Não edite `app/template.html` para um projeto específico: textos e números vêm do `projeto.json`.
