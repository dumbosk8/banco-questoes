# Etapa 3 · Lotes e metas

```bash
python3 motor/lotes.py projetos/<sigla> --perfil     # com provas anteriores
python3 motor/lotes.py projetos/<sigla>              # sem provas: folhas em partes iguais
```

- Cada tema vira um lote (`L01`, `L02`, ...), produzido e revisado separadamente.
- O total do banco se divide entre os temas pelo ponto médio das faixas de peso.
- Dentro do tema, com `--perfil`, folhas mais cobradas nas provas recebem mais questões (peso 1 + 3 × incidência
  relativa); sem perfil, todas recebem o mesmo. Toda folha tem ao menos `banco.min_por_folha`.
- `spec/lotes.json` é o contrato da geração: o `valida.py` mostra feitas/meta por folha.

Ordem sugerida: comece pelo tema de maior peso ou pelo que tem mais norma a conferir, que é onde a
revisão pega mais erros.

```bash
python3 motor/status.py projetos/<sigla>    # painel: feitas, meta, correções, revisado
```
