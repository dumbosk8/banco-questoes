# -*- coding: utf-8 -*-
"""Etapa 5 · validação automática de um lote (ou do banco inteiro).

Erros (fazem o script sair com código 1):
  campos obrigatórios, id no padrão <LOTE>-000 e sem repetição, sub como folha do lote, dificuldade e
  formato válidos, enunciado curto, número de alternativas, alternativas repetidas ou começando com
  letra, "todas/nenhuma das anteriores", ok fora da faixa, comentário fora do tamanho, comentário
  começando com "alternativa/correta/letra", tabela malformada, formato itens sem I – / II –,
  formato duas sem as duas afirmações, certo/errado sem ["Certo", "Errado"].
Indicadores (não bloqueiam, mas devem ser acompanhados):
  metas por folha, gabarito por posição, mix de dificuldade e de formatos contra o projeto.json,
  % de questões em que a correta é a alternativa mais longa, tamanho médio dos comentários.

Uso: python3 motor/valida.py projetos/<x> L01        (um lote, arquivos q/L01_*.json)
     python3 motor/valida.py projetos/<x> TODOS      (banco inteiro)
"""
import collections
import re
import sys
from comum import projeto, lotes, arquivos_do_lote, todos_arquivos, le_json, DIFS, FORMATOS_CONHECIDOS

PROIBIDO = re.compile(r'todas as (anteriores|alternativas)|nenhuma das (anteriores|alternativas)', re.I)


def main():
    cfg = projeto(sys.argv[1])
    lote = sys.argv[2] if len(sys.argv) > 2 else 'TODOS'
    LJ = lotes(cfg)
    n_alts = cfg['prova']['alternativas']
    bmin, bmax = cfg['banco']['comentario']
    if lote == 'TODOS':
        folhas = {k: v for j in LJ.values() for k, v in j['folhas'].items()}
        arqs = todos_arquivos(cfg)
    else:
        if lote not in LJ:
            sys.exit('lote %s não está em spec/lotes.json' % lote)
        folhas = LJ[lote]['folhas']
        arqs = arquivos_do_lote(cfg, lote)
    erros, Q, ids = [], [], set()

    def erro(q, msg):
        erros.append('%s: %s' % (q.get('id', '?') if isinstance(q, dict) else '?', msg))

    for a in arqs:
        try:
            dados = le_json(a)
        except Exception as e:
            erros.append('%s: JSON inválido (%s)' % (a.name, e))
            continue
        if not isinstance(dados, list):
            erros.append('%s: o arquivo deve conter uma lista' % a.name)
            continue
        for q in dados:
            if not isinstance(q, dict):
                erros.append('%s: item que não é objeto' % a.name)
                continue
            Q.append(q)
            faltam = {'id', 'sub', 'dif', 'formato', 'enun', 'alts', 'ok', 'com'} - set(q)
            if faltam:
                erro(q, 'faltam campos %s' % sorted(faltam))
            i = str(q.get('id', ''))
            if not re.fullmatch(r'[A-Z]\d{2}-\d{3}', i):
                erro(q, 'id fora do padrão L00-000')
            elif lote != 'TODOS' and not i.startswith(lote + '-'):
                erro(q, 'id não começa com %s-' % lote)
            if i in ids:
                erro(q, 'id repetido')
            ids.add(i)
            if q.get('sub') not in folhas:
                erro(q, 'sub %r não é folha do lote' % q.get('sub'))
            if q.get('dif') not in DIFS:
                erro(q, 'dif inválida %r' % q.get('dif'))
            fmt = q.get('formato')
            if fmt not in FORMATOS_CONHECIDOS:
                erro(q, 'formato inválido %r' % fmt)
            e = q.get('enun') or ''
            if len(e) < 40 and fmt != 'ce':
                erro(q, 'enunciado curto demais')
            al = q.get('alts')
            if not (isinstance(al, list) and len(al) == n_alts and all(isinstance(x, str) and x.strip() for x in al)):
                erro(q, 'alts deve ter %d textos não vazios' % n_alts)
            else:
                if len({x.strip().lower().rstrip('.') for x in al}) < n_alts:
                    erro(q, 'alternativas repetidas')
                if any(re.match(r'^\s*\(?[a-eA-E]\)\s', x) for x in al):
                    erro(q, 'alternativa começa com letra')
                if any(PROIBIDO.search(x) for x in al):
                    erro(q, 'alternativa do tipo "todas/nenhuma das anteriores"')
                if fmt == 'ce' and al != ['Certo', 'Errado']:
                    erro(q, 'certo/errado precisa de alts ["Certo", "Errado"]')
            ok = q.get('ok')
            if not (isinstance(ok, int) and not isinstance(ok, bool) and 0 <= ok < n_alts):
                erro(q, 'ok deve ser inteiro de 0 a %d' % (n_alts - 1))
            c = q.get('com') or ''
            if not (bmin <= len(c) <= bmax):
                erro(q, 'comentário com %d caracteres (faixa %d a %d)' % (len(c), bmin, bmax))
            if re.match(r'^\s*(alternativa|correta|letra|gabarito)\b', c, re.I):
                erro(q, 'comentário começa com "alternativa/correta/letra/gabarito": explique o conteúdo')
            t = q.get('tab')
            if t is not None:
                if isinstance(t, dict):
                    cab, lin = t.get('cab'), t.get('lin')
                    if not (isinstance(cab, list) and isinstance(lin, list) and lin and all(isinstance(r, list) and len(r) == len(cab) for r in lin)):
                        erro(q, 'tab: tabela malformada (cab e lin com o mesmo número de colunas)')
                elif not isinstance(t, str):
                    erro(q, 'tab deve ser null, tabela ou texto')
            if fmt == 'itens' and not (re.search(r'(^|\n)I\s*–', e) and re.search(r'\nII\s*–', e)):
                erro(q, 'formato itens sem "\\nI –" e "\\nII –" no enunciado')
            if fmt == 'duas' and len(re.findall(r'\n.+(afirma|argumenta|sustenta|defende)', e)) < 2:
                erro(q, 'formato duas precisa de duas afirmações em linhas próprias (A afirma..., B argumenta...)')
            if fmt == 'assercao' and 'PORQUE' not in e:
                erro(q, 'formato assercao precisa de "PORQUE" entre as duas asserções')

    n = len(Q)
    print('questões:', n)
    if n:
        por = collections.Counter(q.get('sub') for q in Q)
        if lote != 'TODOS':
            print('por folha (feitas/meta):', '  '.join('%s:%d/%d' % (k, por.get(k, 0), v['meta']) for k, v in folhas.items()))
        oks = collections.Counter(q.get('ok') for q in Q if isinstance(q.get('ok'), int))
        print('gabarito por posição:', ' '.join('%s=%d%%' % ('ABCDE'[k], round(100 * oks.get(k, 0) / n)) for k in range(n_alts)))
        dif = collections.Counter(q.get('dif') for q in Q)
        alvo_d = cfg['banco']['dificuldade']
        print('dificuldade (feito/alvo %):', '  '.join('%s %d/%d' % (d, round(100 * dif.get(d, 0) / n), alvo_d.get(d, 0)) for d in DIFS))
        fm = collections.Counter(q.get('formato') for q in Q)
        alvo_f = cfg['banco']['formatos']
        print('formatos (feito/alvo %):', '  '.join('%s %d/%d' % (f, round(100 * fm.get(f, 0) / n), alvo_f.get(f, 0))
                                                    for f in sorted(set(fm) | set(alvo_f), key=lambda x: -alvo_f.get(x, 0))))
        semfixo = [q for q in Q if q.get('formato') not in ('itens', 'duas', 'assercao', 'ce')]
        lg = sum(1 for q in semfixo if isinstance(q.get('alts'), list) and len(q['alts']) == n_alts and isinstance(q.get('ok'), int)
                 and 0 <= q['ok'] < n_alts and len(q['alts'][q['ok']]) == max(len(x) for x in q['alts'])
                 and sum(1 for x in q['alts'] if len(x) == len(q['alts'][q['ok']])) == 1)
        meta_l = cfg['banco']['max_correta_mais_longa']
        pl = round(100 * lg / (len(semfixo) or 1))
        print('correta é a mais longa (sem empate): %d%% (meta <= %d%%)%s' % (pl, meta_l, '  <- alongar distratores' if pl > meta_l else ''))
        print('comentário médio: %d caracteres' % (sum(len(q.get('com') or '') for q in Q) // n))
    if erros:
        print('\nERROS (%d):' % len(erros))
        for e in erros[:80]:
            print(' -', e)
        sys.exit(1)
    print('sem erros')


if __name__ == '__main__':
    main()
