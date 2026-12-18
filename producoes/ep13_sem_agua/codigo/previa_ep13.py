#!/usr/bin/env python3
"""EP13 — folha de conferência dos cenários novos (prévias das placas com a luz do episódio).
Uso: .venv/bin/python producoes/ep13_sem_agua/codigo/previa_ep13.py [--cheia] [--so=A,B]"""
import sys
from pathlib import Path
import numpy as np, cv2

AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[2]
for sub in ("producoes/ms_futuro_ep03/codigo", "producoes/ms_futuro_ep01/codigo", "."):
    sys.path.insert(0, str(RAIZ / sub))
sys.path.insert(0, str(AQUI))
import placas_ep13 as P13                                                    # noqa: E402
import motor_ms03 as M3                                                      # noqa: E402
from cenografia.nucleo.compositor import Placa                               # noqa: E402
from cenografia.nucleo import receita as R, cache as C                       # noqa: E402

HORA = {"ban": "manha", "mer": "manha", "rua": "manha", "pipa": "meio_dia", "serv": "manha", "campo": "meio_dia", "sala": "manha"}
ART = {"mer": 1.0, "ban": 0.6, "sala": 0.4, "serv": 0.3}


def quadro(nome, S, cheia=False):
    base = P13.CAMS[nome][0]
    pasta = P13.pasta_fixa(nome) if cheia else C.pasta(R.chave(S[nome]["receita"]))
    if not (pasta / "manifest.json").exists():     # prévia feita com outra versão do kit: a mais recente com o mesmo nome
        import glob, json, os
        cands = []
        for m in glob.glob(str(RAIZ / ".cache/cenografia/*/manifest.json")):
            try:
                j = json.loads(Path(m).read_text())
            except Exception:
                continue
            if j.get("receita", {}).get("nome") == S[nome]["receita"]["nome"] and (j["receita"]["saida"]["largura"] >= 1080) == cheia:
                cands.append((os.path.getmtime(m), Path(m).parent))
        if cands:
            pasta = max(cands)[1]
    Pc = Placa(pasta)
    pesos, grade = M3.luz({"hora": HORA[base]}, Pc, 0.0)
    if base in ART:
        pesos["artificial"] = ART[base]
    W, H = Pc.W, Pc.H
    return Pc.compor(pesos=pesos, grade=grade, saida=(W - W % 2, H - H % 2))


def main():
    cheia = "--cheia" in sys.argv
    so = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--so=")), None)
    S = P13.specs(previa=not cheia); cel = []
    for nome in P13.CAMS:
        if so and nome not in so:
            continue
        try:
            im = quadro(nome, S, cheia)
        except Exception as e:      # placa ainda não renderizada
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
