#!/usr/bin/env python3
"""MS EP4 — folha de conferência do cenário novo (máquina subterrânea e alçapão na calçada).
Monta as prévias das placas MAQ_* e CEN_tampa com a luz do episódio em três estados da máquina:
ligada (núcleo ciano), sobrecarga (vermelho) e desligada (só as luzes de trabalho).
Uso: .venv/bin/python producoes/ms_futuro_ep04/codigo/previa_maquina.py   (precisa das prévias: placas_ms04.py --previa)"""
import sys
from pathlib import Path
import numpy as np, cv2

AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[2]
for sub in ("producoes/ms_futuro_ep03/codigo", "producoes/ms_futuro_ep01/codigo", "."):
    sys.path.insert(0, str(RAIZ / sub))
sys.path.insert(0, str(AQUI))
import placas_ms04 as P4                                                     # noqa: E402
import motor_ms03 as M3                                                      # noqa: E402
from cenografia.nucleo.compositor import Placa                               # noqa: E402

ESTADOS = {"ligada": ("noite", 0.4, (1.0, 1.0, 1.0), 0.9),
           "sobrecarga": ("noite", 0.8, (1.0, 0.25, 0.18), 0.6),
           "desligada": ("noite", 0.0, (1.0, 1.0, 1.0), 1.0)}
PLANOS = [("MAQ_geral", "ligada"), ("MAQ_baixo", "ligada"), ("MAQ_nucleo", "ligada"), ("MAQ_ots", "sobrecarga"),
          ("MAQ_console", "ligada"), ("MAQ_lado", "sobrecarga"), ("MAQ_escada", "ligada"), ("MAQ_geral", "desligada"),
          ("CEN_tampa", None)]


def quadro(nome, estado, S):
    Pc = Placa(P4.pasta(nome, S))
    if estado is None:
        pesos, grade = M3.luz({"hora": "manha"}, Pc, 0.0)
    else:
        hora, w, cor, art = ESTADOS[estado]
        pesos, grade = M3.luz({"hora": hora}, Pc, 0.0)
        pesos["efeito"] = (w * 1.4, cor); pesos["artificial"] = art; pesos["ceu"] = 0.05; pesos["sol"] = 0.0
    W, H = Pc.W, Pc.H
    return Pc.compor(pesos=pesos, grade=grade, saida=(W - W % 2, H - H % 2))


def main():
    S = P4.specs(previa=True); cel = []
    for nome, est in PLANOS:
        im = quadro(nome, est, S)
        im = cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA)
        rot = f"{nome}" + (f" ({est})" if est else " (manha)")
        cv2.rectangle(im, (0, 448), (270, 480), (12, 12, 16), -1)
        cv2.putText(im, rot, (6, 470), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (235, 235, 235), 1, cv2.LINE_AA)
        cel.append(im)
    while len(cel) % 5:
        cel.append(np.zeros_like(cel[0]))
    linhas = [np.hstack(cel[i:i + 5]) for i in range(0, len(cel), 5)]
    folha = np.vstack(linhas)
    out = RAIZ / "producoes/ms_futuro_ep04/planejamento/cenario_maquina_previa.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), cv2.cvtColor(folha, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
    print(out)


if __name__ == "__main__":
    main()
