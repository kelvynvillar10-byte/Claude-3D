#!/usr/bin/env python3
"""EP14 — folha de conferência das placas (prévias ou resolução cheia) com a luz do episódio.
Uso: .venv/bin/python producoes/ep14_terra_parada/codigo/previa_ep14.py [--cheia] [--so=A,B]"""
import sys
from pathlib import Path
import numpy as np, cv2

AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[2]
for sub in ("producoes/ms_futuro_ep03/codigo", "producoes/ms_futuro_ep01/codigo", "."):
    sys.path.insert(0, str(RAIZ / sub))
sys.path.insert(0, str(AQUI))
import placas_ep14 as P14                                                    # noqa: E402
import motor_ms03 as M3                                                      # noqa: E402
from cenografia.nucleo.compositor import Placa                               # noqa: E402
from cenografia.nucleo import receita as R, cache as C                       # noqa: E402


def quadro(nome, S, cheia=False):
    pasta = P14.pasta_fixa(nome) if cheia else C.pasta(R.chave(S[nome]["receita"]))
    Pc = Placa(pasta)
    hora = P14.CAMS[nome][0] if nome in P14.CAMS else "manha"
    pesos, grade = M3.luz({"hora": hora}, Pc, 0.0)
    W, H = Pc.W, Pc.H
    im = Pc.compor(pesos=pesos, grade=grade, saida=(W - W % 2, H - H % 2))
    if nome.startswith("SP_"):
        im = cv2.resize(im, (270, 270), interpolation=cv2.INTER_AREA); im = np.vstack([np.zeros((105, 270, 3), np.uint8), im, np.zeros((105, 270, 3), np.uint8)])
    return im


def main():
    cheia = "--cheia" in sys.argv
    so = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--so=")), None)
    S = P14.specs(previa=not cheia); cel = []
    for nome in S:
        if so and nome not in so:
            continue
        try:
            im = quadro(nome, S, cheia)
        except Exception as e:
            print(nome, "sem placa:", e); continue
        im = cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA)
        cv2.rectangle(im, (0, 448), (270, 480), (12, 12, 16), -1)
        cv2.putText(im, nome, (6, 470), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (235, 235, 235), 1, cv2.LINE_AA)
        cel.append(im)
    while len(cel) % 6:
        cel.append(np.zeros_like(cel[0]))
    folha = np.vstack([np.hstack(cel[i:i + 6]) for i in range(0, len(cel), 6)])
    out = AQUI.parent / "planejamento" / ("cenarios_cheia.jpg" if cheia else "cenarios_previa.jpg")
    cv2.imwrite(str(out), cv2.cvtColor(folha, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(out)


if __name__ == "__main__":
    main()
