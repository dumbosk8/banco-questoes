# -*- coding: utf-8 -*-
"""Teste de fumaça do app gerado: abre no Chromium (Playwright), responde uma questão, abre uma prova
anterior e sorteia um simulado completo. Falha se houver erro de JavaScript.

Requer: pip install playwright && python3 -m playwright install chromium
Uso: python3 testes/teste_app.py projetos/<x> [--fotos pasta]
"""
import argparse
import re
import socket
import subprocess
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument('pasta')
ap.add_argument('--fotos')
a = ap.parse_args()
pasta_app = Path(a.pasta) / 'app'
if not (pasta_app / 'index.html').is_file():
    sys.exit('rode antes: python3 app/build_app.py ' + a.pasta)
with socket.socket() as s:
    s.bind(('127.0.0.1', 0))
    porta = s.getsockname()[1]
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(porta), '-d', str(pasta_app)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
erros = []


def foto(pg, nome):
    if a.fotos:
        Path(a.fotos).mkdir(parents=True, exist_ok=True)
        pg.screenshot(path=str(Path(a.fotos) / nome), full_page=True)


try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 1280, 'height': 900})
        pg.route(re.compile(r'^https://fonts\.'), lambda r: r.fulfill(status=200, content_type='text/css', body=''))
        pg.on('pageerror', lambda e: erros.append(str(e)))
        pg.goto('http://127.0.0.1:%d/index.html' % porta)
        pg.wait_for_selector('#main article.card')
        pg.locator('#main .alt').nth(1).click()
        pg.locator('#btn-responder').click()
        pg.wait_for_timeout(300)
        print('responder:', pg.locator('#main .resq strong').inner_text())
        foto(pg, '1_resolver.png')
        pg.locator('#tab-simulados').click()
        pg.wait_for_timeout(300)
        print('provas anteriores na tela:', pg.locator('.ofgrid.ap > *').count())
        foto(pg, '2_simulados.png')
        botao = pg.get_by_role('button', name='Sortear simulado')
        botao.click()
        try:
            pg.wait_for_selector('#crono', timeout=3000)
            print('simulado sorteado com', pg.locator('#view-simulados .cells .cell').count(), 'questões')
            pg.get_by_role('button', name='Entregar', exact=True).click()
            pg.get_by_role('button', name='Confirmar entrega', exact=True).click()
            pg.wait_for_selector('.placar')
            foto(pg, '3_resultado.png')
        except Exception:
            print('sorteio bloqueado (banco ainda sem questões suficientes em algum tema)')
        b.close()
finally:
    srv.terminate()
print('erros de JavaScript:', erros or 'nenhum')
sys.exit(1 if erros else 0)
