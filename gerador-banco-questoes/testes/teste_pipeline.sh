#!/usr/bin/env bash
# Roda o pipeline inteiro numa cópia do projeto de demonstração. Uso: bash testes/teste_pipeline.sh
set -euo pipefail
cd "$(dirname "$0")/.."
T=$(mktemp -d)
cp -r projetos/demo "$T/demo"
rm -f "$T"/demo/q/L0*.json "$T"/demo/app/index.html
P="$T/demo"
python3 motor/arvore.py "$P"
python3 motor/perfil_banca.py "$P"
python3 motor/lotes.py "$P" --perfil
python3 motor/converte.py "$P" L01 1
python3 motor/converte.py "$P" L02 1
python3 motor/valida.py "$P" TODOS
python3 motor/mostra.py "$P" L01 > "$P/rev/L01.txt"
echo '[{"id": "L01-001", "motivo": "teste de revisão", "dif": "média"}]' > "$P/rev/RB_L01.json"
python3 motor/aplica_rev.py "$P" rev/RB_L01.json L01
python3 motor/duplicatas.py "$P"
python3 motor/status.py "$P"
python3 app/build_app.py "$P" --estrito
if python3 -c 'import playwright' 2>/dev/null; then python3 testes/teste_app.py "$P"; else echo '(playwright ausente: teste do app no navegador pulado)'; fi
rm -rf "$T"
echo 'pipeline OK'
