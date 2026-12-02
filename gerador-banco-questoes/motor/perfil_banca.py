# -*- coding: utf-8 -*-
"""Etapa 2 · provas anteriores → perfil da banca.

Lê as provas em texto da pasta provas_anteriores.pasta (padrão: fontes/provas/*.txt) e mede o estilo
da banca: número de alternativas, posição do gabarito, formatos de questão, tamanho de enunciados e
alternativas, quanto a correta tende a ser a mais longa, expressões típicas e a incidência de cada
tema e folha da árvore (por semelhança de vocabulário).

Grava:
  spec/perfil_banca.json   números usados por lotes.py --perfil e pelos prompts de geração
  rev/perfil_banca.md      relatório para ler antes de gerar o primeiro lote
  spec/provas_app.json     as provas com gabarito, para a seção "Provas anteriores" do app
                           (desligue com provas_anteriores.no_app = false)
Lê, se existir, spec/provas_subs.json: correções da classificação automática por tópico,
no formato {"P1-03": "1.2.1"} (P<prova>-<número da questão>).

Formato das provas (veja docs/02-provas-anteriores.md):
  - uma prova por arquivo .txt, em UTF-8;
  - cada questão começa numa linha "Questão 12" ou "12." ou "12)";
  - alternativas em linhas "A) ...", "(A) ...", "a) ..." ou "A. ...";
  - gabarito numa linha "Gabarito: C" dentro da questão, ou num arquivo <mesmo nome>.gab.txt
    com pares "1 C", "2-A", "3: ANULADA" (Certo/Errado: C ou E, sem alternativas no texto).

Uso: python3 motor/perfil_banca.py projetos/<x>
"""
import collections
import math
import re
import statistics
import sys
from comum import projeto, arvore, grava_json, le_json, tokens, falha

INICIO = re.compile(r'^\s*(?:QUEST[ÃA]O|Quest[ãa]o)\s*(\d{1,3})\b\s*[\.\):–-]?\s*(.*)$|^\s*(\d{1,3})\s*[\.\)]\s+(\S.*)$')
ALT = re.compile(r'^\s*\(?([A-Ea-e])\s*[\)\.]\s*(\S.*)$')
GAB_LINHA = re.compile(r'^\s*(?:Gabarito|Resposta)\s*[:\-–]\s*([A-Ea-e]|Certo|Errado|ANULADA)\b', re.I)
GAB_PAR = re.compile(r'(\d{1,3})\s*[\-–:\.\)]?\s*(ANULADA|X|[A-E])\b', re.I)


def le_gabarito(arq):
    if not arq.is_file():
        return {}
    return {int(n): v.upper() for n, v in GAB_PAR.findall(arq.read_text(encoding='utf-8'))}


def le_prova(arq):
    qs, atual = [], None
    for linha in arq.read_text(encoding='utf-8').splitlines():
        m = INICIO.match(linha)
        if m and (atual is None or atual['alts'] or len(atual['enun']) > 20):
            atual = {'n': int(m.group(1) or m.group(3)), 'enun': (m.group(2) or m.group(4) or '').strip(), 'alts': [], 'gab': None}
            qs.append(atual)
            continue
        if atual is None:
            continue
        g = GAB_LINHA.match(linha)
        if g:
            v = g.group(1).upper()
            atual['gab'] = {'CERTO': 'C', 'ERRADO': 'E'}.get(v, v)
            continue
        a = ALT.match(linha)
        if a and (atual['alts'] or len(atual['enun']) > 10) and 'ABCDE'.index(a.group(1).upper()) == len(atual['alts']):
            atual['alts'].append(a.group(2).strip())
        elif linha.strip():
            if atual['alts']:
                atual['alts'][-1] += ' ' + linha.strip()
            else:
                atual['enun'] += ('\n' if atual['enun'] else '') + linha.strip()
    gab = le_gabarito(arq.with_name(arq.stem + '.gab.txt'))
    for q in qs:
        if q['gab'] is None and q['n'] in gab:
            q['gab'] = gab[q['n']]
    return qs


def formato(q):
    e, alts = q['enun'], q['alts']
    if not alts:
        return 'ce'
    if re.search(r'\bPORQUE\b', e) or re.search(r'asser[çc][ãa]o', e, re.I):
        return 'assercao'
    if len(re.findall(r'(?:^|\n)\s*(?:I{1,3}|IV|V|VI)\s*[–\-\.\)]', e)) >= 2:
        return 'itens'
    if re.search(r'EXCETO|INCORRET|\bNÃO\b|n[ãa]o\s+(?:é|est[áa]|corresponde|se aplica)|errad[ao]|falsa', e):
        return 'incorreta'
    numericas = sum(1 for a in alts if re.fullmatch(r'[\sR$US€%\d.,\-–+×/a-z]{1,30}', a) and re.search(r'\d', a))
    if numericas >= len(alts) - 1:
        return 'calculo'
    if len(e) >= 320 or re.match(r'^(Um|Uma|O|A)\s+\w+[^.]{0,80}\b(investidor|empresa|cliente|servidor|munic[ií]pio|paciente|gestor|cidad[ãa]o)', e):
        return 'caso'
    return 'direta'


def assinatura_folhas(arv, nomes, folhas):
    pais = {}

    def walk(ns, cad):
        for n in ns:
            c2 = cad + [n['nome']]
            if n.get('kids'):
                walk(n['kids'], c2)
            else:
                pais[n['code']] = c2
    walk(arv, [])
    sig = {f: collections.Counter(tokens(' '.join(pais[f][-2:])) + tokens(nomes[f])) for f in folhas}
    df = collections.Counter(t for c in sig.values() for t in set(c))
    idf = {t: math.log((1 + len(folhas)) / (1 + d)) + 1 for t, d in df.items()}
    return sig, idf


def classifica(texto, sig, idf):
    tk = set(tokens(texto))
    melhor, ms = None, 0.0
    for f, c in sig.items():
        s = sum(idf[t] for t in c if t in tk)
        if s > ms:
            melhor, ms = f, s
    return melhor if ms >= 2.0 else None


def pct(c, n):
    return round(100 * c / n, 1) if n else 0.0


def main():
    cfg = projeto(sys.argv[1])
    pasta = cfg['_pasta'] / cfg['provas_anteriores']['pasta']
    arqs = sorted(f for f in pasta.glob('*.txt') if not f.name.endswith('.gab.txt')) if pasta.is_dir() else []
    if not arqs:
        falha('nenhuma prova em %s (arquivos .txt)' % pasta)
    arv, ordem, folhas, nomes = arvore(cfg)
    sig, idf = assinatura_folhas(arv, nomes, folhas)
    correcoes = le_json(cfg['_pasta'] / 'spec' / 'provas_subs.json', {})   # {"P1-03": "1.2.1", ...}
    provas, todas = [], []
    for k, a in enumerate(arqs, 1):
        qs = le_prova(a)
        for q in qs:
            q['prova'], q['of'] = a.stem, k
            q['formato'] = formato(q)
            if not q['alts'] and q['gab'] in ('C', 'E'):          # Certo/Errado
                q['alts'], q['gab'] = ['Certo', 'Errado'], 'A' if q['gab'] == 'C' else 'B'
            q['sub'] = classifica(q['enun'] + ' ' + ' '.join(q['alts']), sig, idf)
            q['id'] = 'P%d-%02d' % (k, q['n'])
            if q['id'] in correcoes:                          # classificação conferida à mão
                q['sub'] = correcoes[q['id']] if correcoes[q['id']] in sig else q['sub']
        provas.append({'arquivo': a.name, 'questoes': len(qs), 'com_gabarito': sum(1 for q in qs if q['gab'] not in (None, 'ANULADA', 'X'))})
        todas.extend(qs)
    n = len(todas)
    if not n:
        falha('nenhuma questão reconhecida; confira o formato em docs/02-provas-anteriores.md')

    n_alts = collections.Counter(len(q['alts']) for q in todas)
    alt_moda = n_alts.most_common(1)[0][0]
    com_gab = [q for q in todas if q['gab'] and q['gab'] not in ('ANULADA', 'X') and q['alts'] and 'ABCDE'.index(q['gab']) < len(q['alts'])]
    pos = collections.Counter(q['gab'] for q in com_gab)
    fmts = collections.Counter(q['formato'] for q in todas)
    base_longa = [q for q in com_gab if q['formato'] not in ('itens', 'assercao', 'ce')]
    longa = sum(1 for q in base_longa if len(q['alts']['ABCDE'.index(q['gab'])]) == max(len(x) for x in q['alts'])
                and sum(1 for x in q['alts'] if len(x) == max(len(y) for y in q['alts'])) == 1)
    te = [len(q['enun']) for q in todas]
    ta = [len(x) for q in todas for x in q['alts']]
    fechos = collections.Counter()
    for q in todas:
        ult = re.split(r'(?<=[.:?])\s+', q['enun'].strip().replace('\n', ' '))[-1]
        ult = ' '.join(ult.split()[-7:])
        if 8 <= len(ult) <= 90:
            fechos[ult] += 1
    inc_f = collections.Counter(q['sub'] for q in todas if q['sub'])
    inc_t = collections.Counter(q['sub'].split('.')[0] for q in todas if q['sub'])
    sem_tema = sum(1 for q in todas if not q['sub'])
    mx = max(inc_f.values()) if inc_f else 1

    perfil = {
        'provas': provas,
        'questoes': n,
        'alternativas_por_questao': dict(n_alts),
        'alternativas_moda': alt_moda,
        'gabarito_posicoes_pct': {k: pct(pos.get(k, 0), len(com_gab)) for k in 'ABCDE'[:max(alt_moda, 2)]},
        'formatos_pct': {k: pct(v, n) for k, v in fmts.most_common()},
        'correta_mais_longa_pct': pct(longa, len(base_longa)),
        'enunciado_caracteres': {'media': round(statistics.mean(te)), 'mediana': round(statistics.median(te)), 'max': max(te)},
        'alternativa_caracteres': {'media': round(statistics.mean(ta)) if ta else 0, 'mediana': round(statistics.median(ta)) if ta else 0},
        'fechos_frequentes': [[f, c] for f, c in fechos.most_common(12) if c > 1],
        'incidencia_temas_pct': {t['code']: pct(inc_t.get(t['code'], 0), n - sem_tema) for t in arv},
        'incidencia_folhas': {f: round(c / mx, 3) for f, c in inc_f.items()},
        'sem_tema_identificado': sem_tema,
    }
    grava_json(cfg['_pasta'] / 'spec' / 'perfil_banca.json', perfil)

    # relatório legível
    L = ['# Perfil da banca', '', 'Gerado por `motor/perfil_banca.py` a partir de %d prova(s) e %d questões.' % (len(provas), n), '',
         '## Provas lidas', '', '| arquivo | questões | com gabarito |', '|---|---|---|']
    L += ['| %s | %d | %d |' % (p['arquivo'], p['questoes'], p['com_gabarito']) for p in provas]
    L += ['', '## Forma', '',
          '- Alternativas por questão: %s (mais comum: **%d**)' % (dict(n_alts), alt_moda),
          '- Posição do gabarito: ' + ' · '.join('%s %s%%' % kv for kv in perfil['gabarito_posicoes_pct'].items()),
          '- Correta é a alternativa mais longa em **%s%%** das questões (fora itens, asserção e certo/errado)' % perfil['correta_mais_longa_pct'],
          '- Enunciado: média %d caracteres, mediana %d · alternativa: média %d' % (
              perfil['enunciado_caracteres']['media'], perfil['enunciado_caracteres']['mediana'], perfil['alternativa_caracteres']['media']),
          '', '## Formatos (estimativa automática; confira por amostragem)', '', '| formato | % |', '|---|---|']
    L += ['| %s | %s |' % kv for kv in perfil['formatos_pct'].items()]
    L += ['', '## Fechos de enunciado mais frequentes', '']
    L += ['- "%s" (%d×)' % (f, c) for f, c in perfil['fechos_frequentes']] or ['- (nenhum repetido)']
    L += ['', '## Incidência por tema (classificação por vocabulário; %d questões sem tema identificado)' % sem_tema, '',
          '| tema | % das questões | faixa no projeto |', '|---|---|---|']
    L += ['| %s %s | %s%% | %s |' % (t['code'], t['nome'], perfil['incidencia_temas_pct'][t['code']], t['peso']) for t in arv]
    L += ['', '## Folhas mais cobradas', '']
    L += ['- %s %s (%d)' % (f, nomes[f], c) for f, c in inc_f.most_common(15)]
    L += ['', '## Como usar', '',
          '1. Ajuste `banco.formatos` e `prova.alternativas` no projeto.json para refletir a banca.',
          '2. Se a incidência por tema destoar muito das faixas, revise `temas.<código>.peso`.',
          '3. Rode `python3 motor/lotes.py <projeto> --perfil` para puxar as metas para as folhas mais cobradas.',
          '4. Cole os fechos frequentes e os números acima no prompt de geração (prompts/02-gerar-lote.md).']
    (cfg['_pasta'] / 'rev').mkdir(exist_ok=True)
    (cfg['_pasta'] / 'rev' / 'perfil_banca.md').write_text('\n'.join(L) + '\n', encoding='utf-8')

    # provas para o app
    if cfg['provas_anteriores'].get('no_app', True):
        app = []
        for q in com_gab:
            if not q['sub']:
                continue
            app.append({'id': q['id'], 'of': q['of'], 'n': q['n'], 'ref': q['prova'], 'sub': q['sub'],
                        'dif': 'média', 'enun': q['enun'], 'alts': q['alts'], 'ok': 'ABCDE'.index(q['gab']),
                        'com': 'Gabarito oficial: %s. Tópico: %s%s.' % (q['gab'], q['sub'], '' if q['id'] in correcoes else ' (estimado automaticamente)')})
        grava_json(cfg['_pasta'] / 'spec' / 'provas_app.json', app)
        print('provas para o app: %d questões com gabarito e tema -> spec/provas_app.json' % len(app))
    print('perfil: %d questões de %d prova(s) -> spec/perfil_banca.json e rev/perfil_banca.md' % (n, len(provas)))
    print('  alternativas: %d · formatos: %s' % (alt_moda, ', '.join('%s %s%%' % kv for kv in perfil['formatos_pct'].items())))
    print('  correta mais longa: %s%% · sem tema identificado: %d' % (perfil['correta_mais_longa_pct'], sem_tema))


if __name__ == '__main__':
    main()
