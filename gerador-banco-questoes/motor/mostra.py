# -*- coding: utf-8 -*-
"""Etapa 6 · imprime lotes em texto compacto para a revisão questão a questão.

A correta aparece marcada com *. Grave a saída em rev/<LOTE>.txt e leia em blocos.
Uso: python3 motor/mostra.py projetos/<x> L01 [L02 ...] > projetos/<x>/rev/L01.txt
"""
import sys
from comum import projeto, arquivos_do_lote, questoes

cfg = projeto(sys.argv[1])
for lote in sys.argv[2:]:
    for q in questoes(arquivos_do_lote(cfg, lote)):
        print('### %s | %s | %s | %s' % (q['id'], q['sub'], q['dif'], q['formato']))
        print(q['enun'])
        t = q.get('tab')
        if isinstance(t, dict):
            print('TABELA: ' + ' | '.join(t['cab']))
            for l in t['lin']:
                print('        ' + ' | '.join(str(x) for x in l))
        for i, a in enumerate(q['alts']):
            print('%s%s) %s' % ('*' if i == q['ok'] else ' ', 'ABCDE'[i], a))
        print('COM: ' + q['com'])
        if isinstance(t, str):
            print('CALC: ' + t.replace('\n', ' / '))
        print()
