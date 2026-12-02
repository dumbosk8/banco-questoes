# -*- coding: utf-8 -*-
"""Etapa 6 · aplica as correções de uma revisão às questões do banco.

O arquivo de correções (rev/RB_<LOTE>.json) é uma lista de objetos:
    {"id": "L01-004", "motivo": "por que mudou", <campos a trocar>}
    {"id": "L01-010", "motivo": "duplicada de L01-003", "remover": true}
Campos que podem ser trocados: enun, alts, ok, com, tab, dif, formato, sub.
Guarda cópia dos arquivos originais em rev/backup/ (só na primeira vez), registra cada mudança em
rev/log.jsonl e valida os lotes no fim.

Uso: python3 motor/aplica_rev.py projetos/<x> rev/RB_L01.json L01 [L02 ...]
"""
import datetime
import json
import shutil
import subprocess
import sys
from pathlib import Path
from comum import projeto, arquivos_do_lote, le_json, grava_json

CAMPOS = {'enun', 'alts', 'ok', 'com', 'tab', 'dif', 'formato', 'sub'}
cfg = projeto(sys.argv[1])
P = cfg['_pasta']
arq_corr = Path(sys.argv[2])
if not arq_corr.is_absolute() and not arq_corr.exists():
    arq_corr = P / arq_corr
corr = le_json(arq_corr)
lts = sys.argv[3:]
arqs = {f: le_json(f) for l in lts for f in arquivos_do_lote(cfg, l)}
onde = {q['id']: (f, i) for f, qs in arqs.items() for i, q in enumerate(qs)}
feitos, erros, remov = [], [], set()
for c in corr:
    i = c.get('id')
    if i not in onde:
        erros.append('%s: id não encontrado nos lotes %s' % (i, lts))
        continue
    f, k = onde[i]
    if c.get('remover'):
        remov.add(i)
        feitos.append((i, 'removida', c.get('motivo', '')))
        continue
    troca = {x: c[x] for x in c if x in CAMPOS}
    extra = set(c) - CAMPOS - {'id', 'motivo', 'remover'}
    if extra:
        erros.append('%s: campos desconhecidos %s' % (i, sorted(extra)))
    if not troca:
        erros.append('%s: nenhuma alteração' % i)
        continue
    arqs[f][k].update(troca)
    feitos.append((i, ','.join(sorted(troca)), c.get('motivo', '')))
bk = P / 'rev' / 'backup'
bk.mkdir(parents=True, exist_ok=True)
for f, qs in arqs.items():
    dst = bk / f.name
    if not dst.exists():
        shutil.copy2(f, dst)
    grava_json(f, [q for q in qs if q['id'] not in remov])
with open(P / 'rev' / 'log.jsonl', 'a', encoding='utf-8') as h:
    for i, o, m in feitos:
        h.write(json.dumps({'quando': datetime.datetime.now().isoformat(timespec='seconds'), 'id': i, 'mudou': o, 'motivo': m},
                           ensure_ascii=False) + '\n')
print('aplicadas: %d (removidas: %d)' % (len(feitos), len(remov)))
for e in erros:
    print('ERRO:', e)
aqui = Path(__file__).resolve().parent
for l in lts:
    r = subprocess.run([sys.executable, str(aqui / 'valida.py'), str(P), l], capture_output=True, text=True)
    print('== valida %s: %s' % (l, r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-300:]))
    if r.returncode:
        print(r.stdout[-1500:])
