# -*- coding: utf-8 -*-
"""Painel do projeto: quanto de cada lote já foi produzido, validado e revisado.

Uso: python3 motor/status.py projetos/<x>
"""
import json
import sys
from comum import projeto, lotes, arquivos_do_lote, questoes

cfg = projeto(sys.argv[1])
P = cfg['_pasta']
LJ = lotes(cfg)
prog = (P / 'rev' / 'PROGRESSO.md').read_text(encoding='utf-8') if (P / 'rev' / 'PROGRESSO.md').is_file() else ''
corr = {}
if (P / 'rev' / 'log.jsonl').is_file():
    for l in (P / 'rev' / 'log.jsonl').read_text(encoding='utf-8').splitlines():
        i = json.loads(l)['id']
        corr[i[:3]] = corr.get(i[:3], 0) + 1
print('%s · %s' % (cfg['sigla'], cfg['nome']))
print('%-5s %-40s %8s %8s %6s %9s %s' % ('lote', 'tema', 'feitas', 'meta', '%', 'correções', 'revisado'))
tf = tm = 0
for k, v in LJ.items():
    qs = questoes(arquivos_do_lote(cfg, k))
    tf += len(qs)
    tm += v['total']
    faltam = [f for f, x in v['folhas'].items() if sum(1 for q in qs if q['sub'] == f) < x['meta']]
    print('%-5s %-40s %8d %8d %5d%% %9d %s%s' % (k, v['nome'][:40], len(qs), v['total'], round(100 * len(qs) / (v['total'] or 1)),
          corr.get(k, 0), 'sim' if ('- %s ' % k) in prog else '-', ('  · folhas abaixo da meta: %d' % len(faltam)) if faltam and qs else ''))
print('%-46s %8d %8d %5d%%' % ('TOTAL', tf, tm, round(100 * tf / (tm or 1))))
