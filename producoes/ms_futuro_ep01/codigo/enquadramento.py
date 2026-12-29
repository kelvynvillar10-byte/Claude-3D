#!/usr/bin/env python3
"""MS01 EP1 — verificação de enquadramento ANTES do render: para cada plano (início, meio e fim), onde cada ator fica na tela.
Aponta: ator fora do quadro, cabeça cortada no alto, rosto fora da faixa horizontal útil. Só planos cujas placas definitivas existem.
Uso: enquadramento.py [ID,ID...]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cenas_ms01 as C                                                 # noqa: E402

OW, OH = C.OW, C.OH


def medir(pid):
    p = next(p for p in C.PLANOS if p[0] == pid); linhas = []; avisos = set()
    for f in (0.05, 0.5, 0.95):
        t = p[1] + f * (p[2] - p[1]); st = C.estado(t)
        if st.get("insert") or not st.get("atores"):
            return None
        Pc = C.placa(st["placa"]); X = C.Ctx(Pc, st["cam"], st); r = []
        for i, a in enumerate(st["atores"]):
            if a.get("desfoque"):
                continue
            _, x, y, tam = X.ator_px(i); hx, hy, u = X.cabeca(i)
            topo = hy - 0.6 * u
            r.append(f"{a['P'].nome[:8]}: x {x:5.0f} pé {y:5.0f} cab {hy:5.0f} alt {tam:5.0f}")
            if i == 0 or a["P"] in (C.MT, C.HO, C.MU, C.CR):
                if not (-0.1 * OW < hx < 1.1 * OW) or hy > OH or hy < -0.3 * u:
                    avisos.add(f"{a['P'].nome} FORA")
                elif topo < 20 and hy > 0:
                    avisos.add(f"{a['P'].nome} cabeça cortada")
                elif not (70 < hx < OW - 70):
                    avisos.add(f"{a['P'].nome} rosto na borda")
        linhas.append(f"  {f:.2f} z {st['cam']['zoom']:.2f} | " + " · ".join(r))
    return linhas, sorted(avisos)


if __name__ == "__main__":
    ids = sys.argv[1].split(",") if len(sys.argv) > 1 else [p[0] for p in C.PLANOS]
    for pid in ids:
        try:
            m = medir(pid)
        except FileNotFoundError:
            print(f"{pid}: placa ainda não renderizada"); continue
        if m is None:
            print(f"{pid}: insert"); continue
        print(f"{pid}: {'OK' if not m[1] else 'AVISO ' + '; '.join(m[1])}")
        print("\n".join(m[0]))
