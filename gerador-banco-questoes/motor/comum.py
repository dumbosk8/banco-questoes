# -*- coding: utf-8 -*-
"""Funções comuns do motor: leitura do projeto, caminhos, árvore e normalização de texto.

Todo script do motor recebe a pasta do projeto como primeiro argumento, por exemplo:
    python3 motor/valida.py projetos/demo L01
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

DIFS = ('fácil', 'média', 'difícil')
FORMATOS_CONHECIDOS = ('direta', 'incorreta', 'itens', 'caso', 'calculo', 'duas', 'assercao', 'ce')
# formatos em que a alternativa correta é escrita sempre na posição informada no rascunho e depois
# girada pelo converte.py, para equilibrar o gabarito; nos demais a ordem das alternativas é fixa
# (combinações de itens, "Somente A / Somente B / Ambos / Nenhum", Certo/Errado)
FORMATOS_GIRAM = ('direta', 'incorreta', 'caso', 'calculo')

PADRAO_PROJETO = {
    'sigla': 'PROVA',
    'nome': 'Banco de questões',
    'organizador': '',
    'banca': '',
    'prova': {'questoes': 60, 'corte': 42, 'alternativas': 4, 'minutos': [180]},
    'edital': {'arquivo': 'fontes/programa.txt', 'nivel_folha': 3},
    'temas': {},
    'banco': {
        'total': 600,
        'min_por_folha': 3,
        'dificuldade': {'fácil': 15, 'média': 65, 'difícil': 20},
        'formatos': {'direta': 30, 'itens': 25, 'caso': 15, 'calculo': 10, 'duas': 8, 'incorreta': 7, 'assercao': 5},
        'max_correta_mais_longa': 35,
        'comentario': [80, 420],
        'parte_max': 50,
    },
    'provas_anteriores': {'pasta': 'fontes/provas', 'no_app': True, 'nomes': []},
    'app': {'chave': None, 'formulas': [], 'frases': [], 'niveis': [], 'texto_formulas': '', 'texto_provas': ''},
}


def falha(msg):
    sys.exit('ERRO: ' + msg)


def _mescla(base, extra):
    out = dict(base)
    for k, v in (extra or {}).items():
        out[k] = _mescla(base[k], v) if isinstance(v, dict) and isinstance(base.get(k), dict) else v
    return out


def projeto(pasta):
    """Lê projetos/<x>/projeto.json e completa com os padrões."""
    p = Path(pasta)
    if not p.is_dir():
        falha('pasta do projeto não encontrada: %s' % p)
    arq = p / 'projeto.json'
    if not arq.is_file():
        falha('falta %s (copie projetos/_modelo/projeto.json)' % arq)
    cfg = _mescla(PADRAO_PROJETO, json.loads(arq.read_text(encoding='utf-8')))
    cfg['_pasta'] = p
    n = cfg['prova']['alternativas']
    if n not in (2, 4, 5):
        falha('prova.alternativas deve ser 2 (Certo/Errado), 4 ou 5')
    if isinstance(cfg['prova']['minutos'], int):
        cfg['prova']['minutos'] = [cfg['prova']['minutos']]
    for f in cfg['banco']['formatos']:
        if f not in FORMATOS_CONHECIDOS:
            falha('formato desconhecido em banco.formatos: %r (use %s)' % (f, ', '.join(FORMATOS_CONHECIDOS)))
    return cfg


def le_json(caminho, padrao=None):
    c = Path(caminho)
    if not c.is_file():
        if padrao is not None:
            return padrao
        falha('arquivo não encontrado: %s' % c)
    return json.loads(c.read_text(encoding='utf-8'))


def grava_json(caminho, obj, indent=1):
    c = Path(caminho)
    c.parent.mkdir(parents=True, exist_ok=True)
    c.write_text(json.dumps(obj, ensure_ascii=False, indent=indent) + '\n', encoding='utf-8')


def arvore(cfg):
    """Devolve (arvore, ordem {code: posição}, folhas [code], nomes {code: nome})."""
    d = le_json(cfg['_pasta'] / 'spec' / 'arvore.json')
    arv = d['arvore']
    ordem, folhas, nomes = {}, [], {}

    def walk(ns):
        for n in ns:
            ordem[n['code']] = len(ordem)
            nomes[n['code']] = n['nome']
            if n.get('kids'):
                walk(n['kids'])
            else:
                folhas.append(n['code'])
    walk(arv)
    return arv, ordem, folhas, nomes


def lotes(cfg):
    return le_json(cfg['_pasta'] / 'spec' / 'lotes.json')


def arquivos_do_lote(cfg, lote):
    return sorted((cfg['_pasta'] / 'q').glob(lote + '_*.json'), key=lambda f: int(f.stem.split('_')[1]))


def todos_arquivos(cfg):
    return sorted((cfg['_pasta'] / 'q').glob('[A-Z][0-9][0-9]_*.json'),
                  key=lambda f: (f.stem.split('_')[0], int(f.stem.split('_')[1])))


def questoes(arquivos):
    out = []
    for f in arquivos:
        for q in json.loads(Path(f).read_text(encoding='utf-8')):
            out.append(q)
    return out


def tema_de(code):
    return code.split('.')[0]


# ───── texto ─────
STOP = set('''a o as os um uma uns umas de da do das dos em na no nas nos por para pelo pela pelos pelas com sem
sob sobre entre ate até e ou que se ao aos à às é ser são foi como mais menos muito muita seu sua seus suas
este esta estes estas esse essa esses essas isso isto aquele aquela não nao já também tambem quando onde
qual quais cujo cuja the of and to in'''.split())


def sem_acento(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')


def tokens(s, minimo=4, raiz=6):
    """Palavras normalizadas (minúsculas, sem acento, sem stopwords, cortadas na 'raiz')."""
    s = sem_acento(s.lower())
    return [w[:raiz] for w in re.findall(r'[a-z0-9]+', s) if len(w) >= minimo and w not in STOP]


def shingles(s, n=5):
    w = re.findall(r'[a-z0-9]+', sem_acento(s.lower()))
    return {' '.join(w[i:i + n]) for i in range(max(1, len(w) - n + 1))}


def jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)
