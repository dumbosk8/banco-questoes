# Etapa 1 · Edital → árvore de tópicos

O edital vira `fontes/programa.txt`, uma lista numerada em que **cada linha tem um código**.

```
1 MATEMÁTICA FINANCEIRA
1.1 Juros
1.1.1 Juros simples: capital, taxa, prazo e montante
1.1.2 Juros compostos
2 ESTATÍSTICA DESCRITIVA
...
```

- Nível 1 = tema (disciplina ou grande área); os temas definem os lotes e os pesos do simulado.
- `edital.nivel_folha` define onde ficam as **folhas**, os tópicos aos quais cada questão é presa.
  Abaixo da folha, os itens entram no nome dela. Use 3 para programas detalhados (ANBIMA) e 2 para
  editais de concurso com uma lista corrida por disciplina.
- Linhas sem código continuam o nome da linha anterior; linhas com `#` são comentários.

## Normalizando editais em prosa

Editais de concurso costumam vir assim: `ECONOMIA: 1 Microeconomia. 1.1 Demanda e oferta. 2 ...`.
Use `prompts/00-normalizar-edital.md`: o Claude transforma o texto em lista numerada sem inventar,
juntar ou omitir tópicos e aponta o que estiver ambíguo. Confira o resultado contra o edital.

## Pesos

Se o edital traz o número de questões por disciplina, converta em faixa percentual em `temas.<código>.peso`
(ex.: 10 de 60 questões ≈ 17% → `[15, 19]`). Sem essa informação, use a incidência do perfil da banca.

## Rodar

```bash
python3 motor/arvore.py projetos/<sigla>
```

Saída: `spec/arvore.json` e um resumo por tema (peso e número de folhas).
