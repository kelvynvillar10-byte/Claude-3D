#!/usr/bin/env python3
"""EP12 — pré-QA de atuação ANTES do render (lição do EP08): tremor, braços cruzando, olho branco só no susto, mão no apoio,
cotovelos e tela dividida/inserts sem erro em TODOS os quadros. Não precisa do vídeo.
Uso: pre_qa_ep12.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import qa_ep12 as Q                      # noqa: E402

CE = Q.CE
N = int(round(CE.DUR * CE.FPS))
inv = n = 0; erros = []
for k in range(N):
    try:
        st = CE.estado(k)
    except Exception as e:                # noqa: BLE001
        erros.append(f"{k} {CE.plano_em(k / CE.FPS)[0]}: {type(e).__name__}: {e}")
        continue
    for a in st.get("atores", []):
        for l in "de":
            n += 1; inv += bool(a["P"].G.cotovelo_invertido(a["pose"], a["vista"], l)[0])
Q.ok("estado_sem_erro", not erros, f"{N} quadros" + (f"; erros: {erros[:5]} (+{len(erros) - 5})" if erros else ""))
Q.ok("cotovelos", inv == 0, f"{n} braços, {inv} invertido(s)")
Q.atuacao(N)
Q.mao_no_apoio(N)
print(f"\npré-QA: {sum(r['ok'] for r in Q.R)}/{len(Q.R)}")
