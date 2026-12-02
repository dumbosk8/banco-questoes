# -*- coding: utf-8 -*-
"""Etapa 1 · edital → árvore de tópicos.

Lê o conteúdo programático normalizado (padrão: fontes/programa.txt) e grava spec/arvore.json.

Formato esperado do programa (veja docs/01-edital.md):
    1 MATEMÁTICA FINANCEIRA            ← tema (nível 1)
    1.1 Juros                          ← subtema
    1.1.1 Juros simples                ← folha (com nivel_folha = 3)
    1.1.1.1 Montante                   ← abaixo da folha: vira parte do nome da folha
    # linhas começando com # são comentários; linhas sem código continuam o nome anterior

Uso: python3 motor/arvore.py projetos/<x>
"""
import re
import sys
from comum import projeto, grava_json, falha

CODIGO = re.compile(r'^(\d+(?:\.\d+)*)[\.\)]?\s*[-–:]?\s+(\S.*)$')


def le_programa(caminho):
    itens = []
    for bruta in caminho.read_text(encoding='utf-8').splitlines():
        l = bruta.strip()
        if not l or l.startswith('#'):
            continue
        m = CODIGO.match(l)
        if m:
            itens.append([m.group(1), m.group(2).strip().rstrip('.;')])
        elif itens:
            itens[-1][1] += ' ' + l.rstrip('.;')
        else:
            falha('a primeira linha útil do programa precisa ter código (ex.: "1 NOME DO TEMA"): %r' % l)
    vistos = set()
    for c, _ in itens:
        if c in vistos:
            falha('código repetido no programa: %s' % c)
        vistos.add(c)
        if '.' in c and c.rsplit('.', 1)[0] not in vistos:
            falha('o código %s aparece antes do pai %s' % (c, c.rsplit('.', 1)[0]))
    return itens


def main():
    cfg = projeto(sys.argv[1])
    arq = cfg['_pasta'] / cfg['edital']['arquivo']
    if not arq.is_file():
        falha('programa não encontrado: %s' % arq)
    itens = le_programa(arq)
    nivel = int(cfg['edital'].get('nivel_folha') or 3)
    nomes = {c: n for c, n in itens}
    filhos = {}
    for c, _ in itens:
        if '.' in c:
            filhos.setdefault(c.rsplit('.', 1)[0], []).append(c)
    temas = [c for c, _ in itens if '.' not in c]
    if not temas:
        falha('nenhum tema (código de um nível, como "1") no programa')

    def no(c):
        n = {'code': c, 'nome': nomes[c]}
        prof = c.count('.') + 1
        ks = filhos.get(c, [])
        if ks and prof < nivel:
            n['kids'] = [no(k) for k in ks]
        elif ks:                                   # abaixo da folha: entra no nome
            fundo = []

            def junta(x):
                for k in filhos.get(x, []):
                    fundo.append(nomes[k])
                    junta(k)
            junta(c)
            txt = ', '.join(fundo)
            n['nome'] = nomes[c] + (': ' + txt if len(txt) <= 220 else ': ' + txt[:217].rsplit(',', 1)[0] + '…')
        return n

    conf = cfg.get('temas') or {}
    n_t = len(temas)
    arv = []
    for t in temas:
        nt = no(t)
        if 'kids' not in nt:                       # tema sem subtópicos: ele mesmo vira a única folha
            nt['kids'] = [{'code': t + '.1', 'nome': nt['nome']}]
        c = conf.get(t, {})
        if c.get('nome'):
            nt['nome'] = c['nome']
        peso = c.get('peso')
        if not peso:
            m = 100 / n_t
            peso = [max(1, round(m - 2)), round(m + 2)]
        nt['curto'] = c.get('curto') or ('Tema ' + t)
        nt['peso'] = '%d%% a %d%%' % tuple(peso)
        nt['peso_min'], nt['peso_max'] = peso
        arv.append(nt)

    folhas = []

    def walk(ns):
        for n in ns:
            if n.get('kids'):
                walk(n['kids'])
            else:
                folhas.append(n['code'])
    walk(arv)
    soma_min = sum(t['peso_min'] for t in arv)
    soma_max = sum(t['peso_max'] for t in arv)
    grava_json(cfg['_pasta'] / 'spec' / 'arvore.json', {'arvore': arv, 'folhas': folhas})
    print('%d temas, %d folhas -> %s' % (len(arv), len(folhas), cfg['_pasta'] / 'spec' / 'arvore.json'))
    for t in arv:
        print('  %s  %-55s %-11s %d folhas' % (t['code'], t['nome'][:55], t['peso'], sum(1 for f in folhas if f.split('.')[0] == t['code'])))
    if not (soma_min <= 100 <= soma_max):
        print('  aviso: as faixas de peso somam %d%% a %d%%; precisam conter 100%%' % (soma_min, soma_max))


if __name__ == '__main__':
    main()
