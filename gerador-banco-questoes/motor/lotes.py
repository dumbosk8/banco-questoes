# -*- coding: utf-8 -*-
"""Etapa 3 · árvore → lotes de produção com metas por folha (spec/lotes.json).

Cada tema vira um lote (L01, L02, ...). O total do banco (banco.total no projeto.json) é dividido
pelos temas conforme o ponto médio das faixas de peso; dentro do tema, entre as folhas:
  - em partes iguais (padrão), ou
  - com --perfil, proporcional à incidência observada nas provas anteriores (spec/perfil_banca.json),
    com suavização para nenhuma folha ficar sem questão.
Cada folha recebe pelo menos banco.min_por_folha questões.

Uso: python3 motor/lotes.py projetos/<x> [--perfil] [--total N]
"""
import argparse
from comum import projeto, arvore, le_json, grava_json, falha


def reparte(total, pesos, minimo):
    """Divide 'total' em inteiros proporcionais a 'pesos' (maiores restos), com piso 'minimo'."""
    n = len(pesos)
    if total < minimo * n:
        minimo = total // n
    livre = total - minimo * n
    s = sum(pesos) or 1
    bruto = [livre * p / s for p in pesos]
    inteiro = [int(b) for b in bruto]
    sobra = livre - sum(inteiro)
    for i in sorted(range(n), key=lambda i: bruto[i] - inteiro[i], reverse=True)[:sobra]:
        inteiro[i] += 1
    return [minimo + x for x in inteiro]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pasta')
    ap.add_argument('--perfil', action='store_true', help='usar a incidência das provas anteriores dentro de cada tema')
    ap.add_argument('--total', type=int, help='sobrepõe banco.total')
    a = ap.parse_args()
    cfg = projeto(a.pasta)
    arv, ordem, folhas, nomes = arvore(cfg)
    total = a.total or int(cfg['banco']['total'])
    minimo = int(cfg['banco'].get('min_por_folha') or 0)
    inc = {}
    if a.perfil:
        perf = le_json(cfg['_pasta'] / 'spec' / 'perfil_banca.json')
        inc = perf.get('incidencia_folhas') or {}
        if not inc:
            falha('spec/perfil_banca.json sem incidencia_folhas; rode motor/perfil_banca.py antes')

    medios = [(t['peso_min'] + t['peso_max']) / 2 for t in arv]
    por_tema = reparte(total, medios, 0)
    saida = {}
    for k, (t, n_t) in enumerate(zip(arv, por_tema), 1):
        fs = [f for f in folhas if f.split('.')[0] == t['code']]
        pesos = [1 + 3 * inc.get(f, 0) for f in fs] if inc else [1] * len(fs)
        metas = reparte(n_t, pesos, minimo)
        lote = 'L%02d' % k
        saida[lote] = {'tema': t['code'], 'nome': t['nome'],
                       'folhas': {f: {'nome': nomes[f], 'meta': m} for f, m in zip(fs, metas)},
                       'total': sum(metas)}
    grava_json(cfg['_pasta'] / 'spec' / 'lotes.json', saida)
    print('banco de %d questões em %d lotes -> spec/lotes.json%s' % (sum(v['total'] for v in saida.values()), len(saida),
          ' (pesos das folhas pela incidência nas provas anteriores)' if inc else ''))
    for k, v in saida.items():
        ms = [x['meta'] for x in v['folhas'].values()]
        print('  %s  tema %-3s %-45s %4d questões · %d folhas (%d a %d por folha)' % (
            k, v['tema'], v['nome'][:45], v['total'], len(ms), min(ms), max(ms)))


if __name__ == '__main__':
    main()
