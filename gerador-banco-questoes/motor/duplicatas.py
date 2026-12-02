# -*- coding: utf-8 -*-
"""Procura questões muito parecidas: dentro do banco e contra as provas anteriores.

Dentro do banco, pares com semelhança >= --limite (padrão 0,5) costumam ser repetição do mesmo
conteúdo; variações de cálculo com números diferentes podem ser aceitas de propósito.
Contra as provas anteriores, semelhança >= --limite-provas (padrão 0,35) indica questão quase copiada
da banca: o banco deve imitar o estilo, não reproduzir as questões.

Uso: python3 motor/duplicatas.py projetos/<x> [--limite 0.5] [--limite-provas 0.35]
"""
import argparse
from comum import projeto, todos_arquivos, questoes, shingles, jaccard, le_json

ap = argparse.ArgumentParser()
ap.add_argument('pasta')
ap.add_argument('--limite', type=float, default=0.5)
ap.add_argument('--limite-provas', type=float, default=0.35)
a = ap.parse_args()
cfg = projeto(a.pasta)
Q = questoes(todos_arquivos(cfg))
sh = [(q['id'], shingles(q['enun'] + ' ' + ' '.join(q['alts']))) for q in Q]
pares = []
for i in range(len(sh)):
    for j in range(i + 1, len(sh)):
        s = jaccard(sh[i][1], sh[j][1])
        if s >= a.limite:
            pares.append((s, sh[i][0], sh[j][0]))
print('banco: %d questões · %d par(es) com semelhança >= %.2f' % (len(Q), len(pares), a.limite))
for s, x, y in sorted(pares, reverse=True)[:60]:
    print('  %.2f  %s ~ %s' % (s, x, y))
prov = le_json(cfg['_pasta'] / 'spec' / 'provas_app.json', [])
if prov:
    sp = [(p['id'], shingles(p['enun'] + ' ' + ' '.join(p['alts']))) for p in prov]
    perto = []
    for i, s1 in sh:
        for k, s2 in sp:
            s = jaccard(s1, s2)
            if s >= a.limite_provas:
                perto.append((s, i, k))
    print('contra %d questões de provas anteriores · %d com semelhança >= %.2f' % (len(prov), len(perto), a.limite_provas))
    for s, x, y in sorted(perto, reverse=True)[:60]:
        print('  %.2f  %s ~ %s' % (s, x, y))
else:
    print('(sem spec/provas_app.json: comparação com provas anteriores não feita)')
