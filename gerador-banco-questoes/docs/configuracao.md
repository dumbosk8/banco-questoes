# Configuração do projeto (`projeto.json`)

Copie `projetos/_modelo/projeto.json`. Campos não informados usam os padrões de `motor/comum.py`.

| campo | o que é | exemplo |
|---|---|---|
| `sigla` | nome curto, aparece no app e gera a chave de armazenamento | `"BACEN"` |
| `nome` | nome completo da prova | `"Analista do Banco Central — Área 2"` |
| `organizador` | quem organiza a prova (aparece no topo do app) | `"Cebraspe"` |
| `banca` | banca examinadora (usada nos prompts) | `"Cebraspe"` |
| `prova.questoes` | questões por prova (tamanho do simulado sorteado) | `60` |
| `prova.corte` | acertos mínimos para aprovação | `42` |
| `prova.alternativas` | `2` (Certo/Errado), `4` ou `5` | `5` |
| `prova.minutos` | durações oferecidas no simulado | `[180, 240]` |
| `edital.arquivo` | programa normalizado | `"fontes/programa.txt"` |
| `edital.nivel_folha` | profundidade das folhas (tópicos onde as questões são presas) | `3` |
| `temas.<código>.nome` | nome do tema (sobrepõe o do programa) | `"Economia"` |
| `temas.<código>.peso` | faixa do tema na prova, em % | `[18, 22]` |
| `temas.<código>.curto` | rótulo curto no app | `"Tema 1"` |
| `banco.total` | tamanho total do banco | `900` |
| `banco.min_por_folha` | mínimo de questões por folha | `3` |
| `banco.dificuldade` | alvo em % de fácil, média, difícil | `{"fácil": 15, "média": 65, "difícil": 20}` |
| `banco.formatos` | alvo em % de cada formato (veja docs/04-geracao.md) | `{"direta": 30, "itens": 25, ...}` |
| `banco.max_correta_mais_longa` | meta máxima, em %, de questões em que a correta é a mais longa | `35` |
| `banco.comentario` | faixa de caracteres aceita no comentário | `[80, 420]` |
| `banco.parte_max` | questões por arquivo de rascunho | `50` |
| `provas_anteriores.pasta` | onde estão as provas em texto | `"fontes/provas"` |
| `provas_anteriores.no_app` | se as provas entram no app como "Provas anteriores" | `true` |
| `provas_anteriores.nomes` | nome de cada prova no app, na ordem dos arquivos | `["2021", "2024"]` |
| `app.chave` | chave de armazenamento (padrão: sigla + `-v1`); mude para zerar o progresso | `"bacen-v1"` |
| `app.formulas` | `[[grupo, [[nome, fórmula], ...]], ...]`; vazio esconde o botão Fórmulas | |
| `app.frases` | frases de incentivo do app | |
| `app.niveis` | `[[emoji, nome, xp mínimo], ...]` (10 níveis) | |
| `app.texto_formulas`, `app.texto_provas` | textos explicativos das seções | |

## Como escolher os números

- **Pesos**: use as faixas do edital quando existirem. Sem faixa, use a incidência do perfil da banca
  (`rev/perfil_banca.md`) com ±2 pontos. As faixas precisam conter 100% (o `arvore.py` avisa).
- **Total do banco**: 10 a 15 provas completas costuma bastar; nas certificações ANBIMA usamos 600 a 935.
- **Formatos**: comece pelos percentuais do perfil da banca. Bancas como FCC e Vunesp usam mais
  `direta` e `incorreta`; ANBIMA usa `itens` e `duas`; Cebraspe é `ce` (Certo/Errado, com `alternativas: 2`).
