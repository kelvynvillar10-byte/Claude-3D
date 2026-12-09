#!/usr/bin/env python3
"""Decupagem reversa de um vídeo de referência (análise profunda plano a plano).

Para cada plano do shots.json (saída do vref.py): 3 quadros-chave (15 %, 50 %, 85 % do plano) e medidas extras do quadro do meio:
- foco: nitidez do centro ÷ nitidez das bordas (alto = fundo desfocado, profundidade de campo);
- figura: fração da área com tom de pele (aproxima o tamanho do rosto/mãos na tela → escala do plano);
- y do tom de pele (onde o rosto está na altura da tela).
Saída em OUTDIR: folhas `planos_NN.jpg` (10 planos por folha, cada linha = 1 plano: rótulo + 3 quadros) e `planos_extra.json`.
Uso: decupagem_reversa.py VIDEO SHOTS_JSON OUTDIR
"""
import sys, json, subprocess
from pathlib import Path
import numpy as np, cv2


def quadro(video, t, w=216, h=384):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", "-vf", f"scale={w}:{h}",
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    if len(raw) < w * h * 3:
        return np.zeros((h, w, 3), np.uint8)
    return np.frombuffer(raw[:w * h * 3], np.uint8).reshape(h, w, 3).copy()


def medidas(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    lap = np.abs(cv2.Laplacian(g, cv2.CV_32F))
    H, W = g.shape
    c = lap[int(H * .3):int(H * .7), int(W * .25):int(W * .75)].mean()
    b = np.concatenate([lap[:int(H * .15)].ravel(), lap[int(H * .85):].ravel(), lap[:, :int(W * .1)].ravel(), lap[:, int(W * .9):].ravel()]).mean()
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    pele = (h >= 3) & (h <= 18) & (s >= 50) & (s <= 170) & (v >= 120)
    ys = np.nonzero(pele)[0]
    return dict(foco=round(float(c / max(1e-3, b)), 2), pele=round(float(pele.mean()), 3),
                pele_y=round(float(np.median(ys) / H), 2) if len(ys) > 50 else None)


def main():
    video, sj, out = sys.argv[1], sys.argv[2], Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
    shots = json.load(open(sj))["shots"]
    extra = []; linhas = []; folha = 1
    for i, s in enumerate(shots):
        t0, t1 = s["t0"], s["t1"]; d = t1 - t0
        qs = [quadro(video, t0 + d * f) for f in (0.15, 0.5, 0.85)]
        m = medidas(cv2.resize(qs[1], (216, 384))); m.update(n=i + 1, t0=t0, t1=t1, cam=s["cam"], zoom=s["zoom"]); extra.append(m)
        lab = np.full((384, 150, 3), 20, np.uint8)
        for j, txt in enumerate([f"{i + 1:02d}", f"{t0:.1f}-{t1:.1f}s", f"{d:.2f}s", s["cam"][:18], f"z {s['zoom']:+.0f}%",
                                 f"foco {m['foco']}", f"pele {m['pele']}"]):
            cv2.putText(lab, txt, (6, 30 + j * 32), cv2.FONT_HERSHEY_SIMPLEX, 0.5 if j else 0.9, (255, 255, 255), 1, cv2.LINE_AA)
        linhas.append(np.hstack([lab] + qs))
        if len(linhas) == 10 or i == len(shots) - 1:
            pares = [np.hstack(linhas[k:k + 2]) if k + 1 < len(linhas) else np.hstack([linhas[k], np.zeros_like(linhas[k])])
                     for k in range(0, len(linhas), 2)]
            cv2.imwrite(str(out / f"planos_{folha:02d}.jpg"), np.vstack(pares), [cv2.IMWRITE_JPEG_QUALITY, 85])
            folha += 1; linhas = []
    (out / "planos_extra.json").write_text(json.dumps(extra, indent=0))
    print("ok", len(shots), "planos,", folha - 1, "folhas")


if __name__ == "__main__":
    main()
