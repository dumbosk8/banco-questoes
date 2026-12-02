# Gerador de banco de questões

Transforma o **edital** de uma prova (concurso ou certificação) e as **provas anteriores** da banca em um
**banco de questões inéditas no estilo da banca**, com comentário em cada questão, validação automática,
revisão questão a questão e um **app de estudo** em um único arquivo HTML.

É o mesmo método usado nos bancos CFG, CGE e CGA, separado do conteúdo e organizado para servir a
qualquer prova. A redação das questões e a revisão são feitas com o Claude, seguindo os prompts de
`prompts/` e as regras de `CLAUDE.md`. Os scripts de `motor/` cuidam de tudo que é mecânico e
verificável.

## O fluxo

| # | Etapa | Entrada | Comando | Saída |
|---|---|---|---|---|
| 0 | Criar o projeto | — | `cp -r projetos/_modelo projetos/<sigla>` | `projeto.json` |
| 1 | Edital → árvore | `fontes/programa.txt` | `python3 motor/arvore.py projetos/<sigla>` | `spec/arvore.json` |
| 2 | Perfil da banca | `fontes/provas/*.txt` | `python3 motor/perfil_banca.py projetos/<sigla>` | `spec/perfil_banca.json`, `rev/perfil_banca.md` |
| 3 | Lotes e metas | árvore (+ perfil) | `python3 motor/lotes.py projetos/<sigla> --perfil` | `spec/lotes.json` |
| 4 | Gerar questões | prompt `02-gerar-lote` | `python3 motor/converte.py projetos/<sigla> L01 1` | `q/L01_1.json` |
| 5 | Validar | `q/` | `python3 motor/valida.py projetos/<sigla> L01` | relatório no terminal |
| 6 | Revisar | `rev/L01.txt` | `python3 motor/aplica_rev.py projetos/<sigla> rev/RB_L01.json L01` | `q/` corrigido, `rev/log.jsonl` |
| 7 | Montar o app | tudo acima | `python3 app/build_app.py projetos/<sigla>` | `app/index.html` |

O guia de cada etapa está em [`docs/`](docs/). O que separa um banco bom de um banco ruim está em
[`docs/criterios-de-qualidade.md`](docs/criterios-de-qualidade.md).

## Começo rápido (projeto de demonstração)

```bash
P=projetos/demo
python3 motor/arvore.py $P
python3 motor/perfil_banca.py $P
python3 motor/lotes.py $P
python3 motor/converte.py $P L01 1 --sobrescrever
python3 motor/converte.py $P L02 1 --sobrescrever
python3 motor/valida.py $P TODOS
python3 motor/duplicatas.py $P
python3 motor/status.py $P
python3 app/build_app.py $P
# abra projetos/demo/app/index.html no navegador
```

Ou rode tudo de uma vez: `bash testes/teste_pipeline.sh`.

## Estrutura

```
CLAUDE.md                 regras para o Claude operar o repositório (leia antes de gerar ou revisar)
motor/                    scripts das etapas 1 a 6 (Python 3.9+, só biblioteca padrão)
app/template.html         app de estudo genérico (resolver, cadernos, plano, revisões, desempenho,
                          simulados, provas anteriores, fórmulas, planilha, níveis e medalhas)
app/build_app.py          etapa 7: injeta árvore, banco e provas no template
prompts/                  prompts para o Claude: normalizar edital, perfil, gerar, revisar, ajustar
docs/                     passo a passo de cada etapa, configuração e critérios de qualidade
projetos/_modelo/         esqueleto para um projeto novo
projetos/demo/            exemplo completo e pequeno (fictício), usado nos testes
testes/                   teste do pipeline e teste do app no navegador
```

Cada projeto fica em `projetos/<sigla>/`:

```
projeto.json              nome, prova (questões, corte, alternativas, duração), pesos, metas, textos do app
fontes/programa.txt       conteúdo programático normalizado (etapa 1)
fontes/provas/            provas anteriores em .txt e gabaritos .gab.txt (etapa 2)
fontes/norma/             textos de referência (leis, resoluções, manuais) para conferir conteúdo
fontes/guia_estilo.md     guia de estilo da banca, escrito a partir do perfil (etapa 2)
spec/                     arvore.json, perfil_banca.json, lotes.json, provas_app.json
q/rasc/                   rascunhos compactos escritos pelo Claude
q/                        o banco: L01_1.json, L01_2.json, ...
rev/                      dumps para revisão, correções RB_*.json, log, backup, PROGRESSO.md
app/index.html            o app pronto
```

## Requisitos

- Python 3.9 ou mais novo. Os scripts não usam pacotes externos.
- Para o teste do app no navegador (opcional): `pip install playwright && python3 -m playwright install chromium`.

## O app

`app/index.html` abre direto no navegador, sem servidor e sem internet (só as fontes tipográficas vêm do
Google Fonts). O progresso fica no próprio navegador. Publicado como Artifact no Claude com a capability
`db`, o progresso sincroniza entre computador e celular. Detalhes em [`docs/06-app.md`](docs/06-app.md).

## Cuidados

- O banco imita o **estilo** da banca; não copia questões. `motor/duplicatas.py` compara o banco com as
  provas anteriores e aponta o que ficou parecido demais.
- Provas anteriores e apostilas são de terceiros. Mantenha o repositório privado e não redistribua.
- Depois que um arquivo de `q/` recebeu correções da revisão, não reconverta a mesma parte a partir do
  rascunho: o `converte.py` recusa sem `--sobrescrever`.
