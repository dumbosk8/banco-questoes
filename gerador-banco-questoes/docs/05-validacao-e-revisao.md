# Etapas 5 e 6 · Validação e revisão

## Validação automática

```bash
python3 motor/valida.py projetos/<sigla> L01     # ou TODOS
```

Bloqueia (erro): campos, ids, folhas, dificuldade, formato, número de alternativas, alternativas repetidas
ou com letra, "todas/nenhuma das anteriores", comentário fora da faixa ou começando por "alternativa",
tabela malformada, estrutura de `itens`, `duas`, `assercao` e `ce`.

Indicadores (acompanhar): feitas/meta por folha, gabarito por posição, dificuldade e formatos contra o
alvo, % em que a correta é a única mais longa (meta em `banco.max_correta_mais_longa`), comentário médio.
Se a correta estiver longa demais, use `prompts/04-ajustar-indicadores.md` para alongar distratores.

## Revisão questão a questão

```bash
python3 motor/mostra.py projetos/<sigla> L01 > projetos/<sigla>/rev/L01.txt
```

Leia o arquivo em blocos (a correta vem marcada com `*`) seguindo `prompts/03-revisar-lote.md`.
Para cada problema, uma entrada em `rev/RB_L01.json`:

```json
[{"id": "L01-004", "motivo": "comentário citava artigo errado", "com": "..."},
 {"id": "L01-010", "motivo": "duplicada de L01-003", "remover": true}]
```

```bash
python3 motor/aplica_rev.py projetos/<sigla> rev/RB_L01.json L01
python3 motor/duplicatas.py projetos/<sigla>
```

O `aplica_rev.py` guarda o original em `rev/backup/`, registra cada mudança em `rev/log.jsonl` e valida.
Anote o resultado em `rev/PROGRESSO.md`: `- L01 (120 questões): 4 ajustes (L01-004, ...); cálculos conferidos`.
