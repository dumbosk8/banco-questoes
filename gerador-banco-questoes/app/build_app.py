#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Etapa 7 · monta o app de estudo de um projeto (um único arquivo HTML, sem servidor).

Lê:
  app/template.html                 o app genérico (estudo por tópico, cadernos, plano, revisões,
                                    desempenho, simulados, fórmulas, planilha, níveis e medalhas)
  projetos/<x>/projeto.json         nome, prova (questões, corte, alternativas, minutos), pesos, textos
  projetos/<x>/spec/arvore.json     árvore de tópicos
  projetos/<x>/q/L??_*.json         o banco (só lotes de spec/lotes.json)
  projetos/<x>/spec/provas_app.json provas anteriores com gabarito (opcional)
Grava: projetos/<x>/app/index.html

Abra o arquivo direto no navegador. O progresso fica no navegador (localStorage); publicado como
Artifact no Claude com a capability "db", sincroniza entre aparelhos.

Uso: python3 app/build_app.py projetos/<x> [--estrito]
"""
import argparse
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / 'motor'))
from comum import projeto, arvore, lotes, todos_arquivos, le_json, DIFS  # noqa: E402

FRASES_PADRAO = [
    'Um pouco todo dia rende muito.',
    'Diversifique as matérias, concentre a atenção.',
    'Cada tópico concluído é um passo a menos até a aprovação.',
    'Consistência vence intensidade.',
    'Revisar é o que transforma leitura em memória.',
    'Errar aqui é barato; errar na prova é caro.',
    'Hoje é dia de fechar mais um tópico.',
    'Quem revisa chega tranquilo no dia da prova.',
]
NIVEIS_PADRAO = [
    ['🎒', 'Iniciante', 0], ['🌱', 'Aprendiz', 100], ['📘', 'Estudante', 400], ['📗', 'Dedicado', 1000],
    ['📚', 'Persistente', 2000], ['🧠', 'Especialista', 3500], ['🎯', 'Preciso', 5500],
    ['🏅', 'Mestre', 8000], ['👑', 'Referência', 11000], ['🏆', 'Aprovado', 14500],
]
problemas = []


def aviso(msg):
    problemas.append(msg)
    print('  aviso: ' + msg, file=sys.stderr)


def js(s):
    return json.dumps(s, ensure_ascii=False).replace('</', '<\\/').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')


def bloco(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')


def valida(q, ordem, n_alts):
    e = []
    for c in ('id', 'sub', 'enun', 'com'):
        if not isinstance(q.get(c), str) or not q[c].strip():
            e.append('campo %s vazio' % c)
    if q.get('sub') not in ordem:
        e.append('sub %r fora da árvore' % q.get('sub'))
    if q.get('dif') not in DIFS:
        e.append('dif %r' % q.get('dif'))
    a = q.get('alts')
    if not (isinstance(a, list) and len(a) == n_alts and all(isinstance(x, str) and x.strip() for x in a)):
        e.append('alts precisa de %d textos' % n_alts)
    if not (isinstance(q.get('ok'), int) and 0 <= q['ok'] < n_alts):
        e.append('ok fora da faixa')
    return e


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pasta')
    ap.add_argument('--template', type=Path, default=RAIZ / 'app' / 'template.html')
    ap.add_argument('--saida', type=Path)
    ap.add_argument('--estrito', action='store_true')
    a = ap.parse_args()
    cfg = projeto(a.pasta)
    P = cfg['_pasta']
    n_alts = cfg['prova']['alternativas']
    arv, ordem, folhas, nomes = arvore(cfg)
    LJ = lotes(cfg)

    banco, vistos = [], set()
    for f in todos_arquivos(cfg):
        if f.stem.split('_')[0] not in LJ:
            continue
        for q in le_json(f):
            err = valida(q, ordem, n_alts)
            if q.get('id') in vistos:
                err.append('id repetido')
            if err:
                aviso('%s %s: %s (ignorada)' % (f.name, q.get('id', '?'), '; '.join(err)))
                continue
            vistos.add(q['id'])
            banco.append({'id': q['id'], 'sub': q['sub'], 'dif': q['dif'], 'enun': q['enun'], 'alts': q['alts'],
                          'ok': q['ok'], 'com': q['com'], 'tab': q.get('tab')})
    banco.sort(key=lambda q: (ordem[q['sub']], q['id']))

    provas = []
    if cfg['provas_anteriores'].get('no_app', True):
        for q in le_json(P / 'spec' / 'provas_app.json', []):
            err = valida(q, ordem, len(q.get('alts') or []) or n_alts)
            if q.get('id') in vistos or err:
                aviso('prova anterior %s: %s (ignorada)' % (q.get('id', '?'), '; '.join(err) or 'id repetido'))
                continue
            vistos.add(q['id'])
            provas.append(q)
        provas.sort(key=lambda q: (q['of'], q['n']))
    nomes_provas = cfg['provas_anteriores'].get('nomes') or []
    if not nomes_provas and provas:
        por = {}
        for q in provas:
            por.setdefault(q['of'], q.get('ref') or '')
        nomes_provas = [por.get(i, '') or ('Prova anterior %d' % i) for i in range(1, max(por) + 1)]

    pr = cfg['prova']
    sim_n, corte = int(pr['questoes']), int(pr['corte'])
    pesos = [[t['code'], t['peso_min'], t['peso_max']] for t in arv]
    mn = [max(1, round(x[1] * sim_n / 100)) for x in pesos]
    mx = [round(x[2] * sim_n / 100) for x in pesos]
    if not (sum(mn) <= sim_n <= sum(mx)):
        aviso('as faixas de peso não fecham %d questões no sorteio (mín %d, máx %d): ajuste temas.<código>.peso' % (sim_n, sum(mn), sum(mx)))
    por_tema = {}
    for q in banco:
        por_tema[q['sub'].split('.')[0]] = por_tema.get(q['sub'].split('.')[0], 0) + 1
    durs = [['%dh%02d' % divmod(int(m), 60), int(m) * 60000] for m in pr['minutos']]
    tree = [{k: v for k, v in t.items() if k in ('code', 'nome', 'curto', 'kids')} for t in arv]
    app = cfg['app']
    sigla = cfg['sigla']
    eyebrow = sigla + (' · ' + cfg['organizador'] if cfg.get('organizador') else '')
    texto_provas = app.get('texto_provas') or (
        'Provas anteriores na ordem original. Ao revisar, cada questão mostra o gabarito oficial. '
        'Ficam fora do banco de estudo: não entram em cadernos, plano nem revisões.')
    texto_formulas = app.get('texto_formulas') or ('Fórmulas e definições usadas nas questões do banco ' + sigla + '.')

    subs = {
        '__TITULO__': 'Banco de Questões ' + sigla,
        '__EYEBROW__': eyebrow,
        '__EYEBROW_JS__': js(eyebrow),
        '__DADOS__': bloco(banco),
        '__OFICIAIS__': bloco(provas),
        '__NOMES_PROVAS__': js(nomes_provas),
        '__TREE__': js(tree),
        '__FORMULAS__': js(app.get('formulas') or []),
        '__CHAVE__': js(app.get('chave') or (re.sub(r'[^a-z0-9]+', '-', sigla.lower()).strip('-') + '-v1')),
        '__FRASES__': js(app.get('frases') or FRASES_PADRAO),
        '__NIVEIS__': js(app.get('niveis') or NIVEIS_PADRAO),
        '__TEXTO_FORMULAS__': js(texto_formulas),
        '__TEXTO_PROVAS__': js(texto_provas),
        '__N_ALTS__': str(n_alts),
        '__SIM_N__': str(sim_n),
        '__SIM_CORTE__': str(corte),
        '__SIM_DURS__': js(durs),
        '__SIM_PESOS__': js(pesos),
    }
    html = a.template.read_text(encoding='utf-8')
    for k, v in subs.items():
        if k not in html:
            sys.exit('ERRO: marcador %s ausente no template' % k)
        html = html.replace(k, v)
    sobra = re.findall(r'__[A-Z_]{4,}__', re.sub(r'(<script id="[a-z]+" type="application/json">).*?(</script>)', '', html, flags=re.S))
    if sobra:
        sys.exit('ERRO: marcadores sem valor: %s' % sorted(set(sobra)))
    saida = a.saida or (P / 'app' / 'index.html')
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(html, encoding='utf-8')

    sem_q = [f for f in folhas if f not in {q['sub'] for q in banco}]
    print('Banco de Questões %s -> %s (%.2f MB)' % (sigla, saida, saida.stat().st_size / 1e6))
    print('  banco: %d questões · provas anteriores: %d questões em %d prova(s)' % (len(banco), len(provas), len(nomes_provas) if provas else 0))
    print('  por tema: ' + ', '.join('%s %d' % (t, por_tema.get(t, 0)) for t, _, _ in pesos))
    print('  sorteio de %d questões (corte %d): faixas ' % (sim_n, corte) + ', '.join('%s %d-%d' % (p[0], x, y) for p, x, y in zip(pesos, mn, mx)))
    curtos = [p[0] for p, y in zip(pesos, mx) if por_tema.get(p[0], 0) < y]
    if curtos:
        print('  o sorteio fica bloqueado até os temas %s terem questões suficientes' % ', '.join(curtos))
    print('  folhas sem questão: %d de %d' % (len(sem_q), len(folhas)))
    if problemas and a.estrito:
        sys.exit(1)


if __name__ == '__main__':
    main()
