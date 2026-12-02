# -*- coding: utf-8 -*-
"""Etapa 4 · rascunho compacto → arquivo de questões do banco.

O rascunho q/rasc/<LOTE>_<parte>.json é uma lista de linhas
    [sub, dif, formato, enunciado, [alternativas], ok, comentário, tab?]
escritas na ordem natural (a correta pode vir sempre na mesma posição). Este script:
  - numera as questões (<LOTE>-001, -002, ...), continuando a numeração das partes anteriores;
  - nos formatos que giram (direta, incorreta, caso, calculo) move a correta para a posição
    menos usada até ali, equilibrando o gabarito; itens, duas, asserção e certo/errado ficam como vieram.

ATENÇÃO: depois que um arquivo de q/ recebeu correções diretas (aplica_rev.py), não reconverta
a mesma parte a partir do rascunho: as correções se perdem. O script recusa sem --sobrescrever.

Uso: python3 motor/converte.py projetos/<x> L01 1 [--inicio 1] [--sobrescrever]
"""
import argparse
import json
import re
from comum import projeto, le_json, grava_json, falha, arquivos_do_lote, FORMATOS_GIRAM


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pasta')
    ap.add_argument('lote')
    ap.add_argument('parte', type=int)
    ap.add_argument('--inicio', type=int, help='número da primeira questão (padrão: continua o lote)')
    ap.add_argument('--sobrescrever', action='store_true')
    a = ap.parse_args()
    cfg = projeto(a.pasta)
    P = cfg['_pasta']
    n_alts = cfg['prova']['alternativas']
    src = le_json(P / 'q' / 'rasc' / ('%s_%d.json' % (a.lote, a.parte)))
    destino = P / 'q' / ('%s_%d.json' % (a.lote, a.parte))
    log = P / 'rev' / 'log.jsonl'
    if destino.exists() and not a.sobrescrever:
        falha('%s já existe. Se ele já foi corrigido pela revisão, reconverter apaga as correções; use --sobrescrever só se tiver certeza.' % destino.name)
    if destino.exists() and log.is_file() and any(('"%s-' % a.lote) in l for l in log.read_text(encoding='utf-8').splitlines()):
        print('aviso: há correções registradas para o lote %s em rev/log.jsonl; confira se alguma era desta parte.' % a.lote)

    ini = a.inicio
    if ini is None:
        ini = 1
        for f in arquivos_do_lote(cfg, a.lote):
            if f == destino:
                continue
            for q in json.loads(f.read_text(encoding='utf-8')):
                m = re.fullmatch(r'[A-Z]\d{2}-(\d{3})', q.get('id', ''))
                if m:
                    ini = max(ini, int(m.group(1)) + 1)

    giram = [i for i, r in enumerate(src) if r[2] in FORMATOS_GIRAM and n_alts > 2]
    fixos = [r[5] for i, r in enumerate(src) if i not in set(giram)]
    cont = [fixos.count(i) for i in range(n_alts)]
    out = []
    for k, r in enumerate(src):
        if not (isinstance(r, list) and len(r) in (7, 8)):
            falha('linha %d do rascunho não tem 7 ou 8 campos' % (k + 1))
        sub, dif, fmt, enun, alts, ok, com = r[:7]
        tab = r[7] if len(r) > 7 else None
        if not (isinstance(alts, list) and len(alts) == n_alts and isinstance(ok, int) and 0 <= ok < n_alts):
            falha('linha %d: precisa de %d alternativas e ok entre 0 e %d' % (k + 1, n_alts, n_alts - 1))
        if k in giram:
            alvo = min(range(n_alts), key=lambda i: (cont[i], (i - k) % n_alts))
            cont[alvo] += 1
            cor = alts[ok]
            resto = [x for i, x in enumerate(alts) if i != ok]
            alts, ok = resto[:alvo] + [cor] + resto[alvo:], alvo
        out.append({'id': '%s-%03d' % (a.lote, ini + k), 'sub': sub, 'dif': dif, 'formato': fmt, 'enun': enun,
                    'alts': alts, 'ok': ok, 'com': com, 'tab': tab})
    grava_json(destino, out)
    print('%d questões -> %s (%s a %s) · gabarito por posição: %s' % (
        len(out), destino.name, out[0]['id'], out[-1]['id'],
        ' '.join('%s=%d' % ('ABCDE'[i], sum(1 for q in out if q['ok'] == i)) for i in range(n_alts))))


if __name__ == '__main__':
    main()
