#!/usr/bin/env python3
"""Mede, em janelas de tempo de um vídeo, quanto o PERSONAGEM se mexe depois de descontar a câmera (fluxo óptico).
Uso: movimento_personagem.py [--pele [--ref]] VIDEO t0-t1 [t0-t1 ...]  → por janela e no total:
  parado %      quadros em que nada (nem mão nem braço) se mexe: p95 do movimento local < 0,25 px (quadro de 270×480);
  maior parada  maior sequência de quadros parados (s);
  p95 médio     movimento local das partes que mais se mexem (px/quadro);
  --pele        mede só os BRAÇOS E MÃOS: pixels de pele abaixo de 42 % da altura (mediana do movimento local neles);
                parado = < 0,12 px/quadro;
  --ref         (com --pele) só a pele com a cor da pele do rosto do quadro (tira fundo laranja/bege parado da conta);
  continuidade  autocorrelação do movimento local com 3 quadros de atraso (alto = movimento longo e contínuo;
                baixo = "pose e para", estalos).
"""
import sys, cv2, numpy as np

def janela(cap, fps, t0, t1):
    cap.set(cv2.CAP_PROP_POS_MSEC, t0 * 1000); prev = None; serie = []
    for _ in range(int((t1 - t0) * fps)):
        ok, fr = cap.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(fr, (270, 480), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        g[300:420, :] = g[300:420, :]  # legendas ficam; a mediana robusta abaixo as tolera
        if prev is not None:
            fl = cv2.calcOpticalFlowFarneback(prev, g, None, .5, 3, 13, 3, 5, 1.1, 0)
            ys, xs = np.mgrid[0:480:4, 0:270:4]; f = fl[::4, ::4]
            src = np.stack([xs.ravel(), ys.ravel()], 1).astype(np.float32); dst = src + f.reshape(-1, 2)
            M, _ = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=0.6)
            if M is None: M = np.array([[1, 0, 0], [0, 1, 0]], np.float32)
            pred = src @ M[:, :2].T + M[:, 2]
            r = np.linalg.norm(dst - pred, axis=1)
            if PELE:
                hsv = cv2.cvtColor(cv2.resize(fr, (270, 480), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2HSV)[::4, ::4].reshape(-1, 3)
                yy = ys.ravel()
                pele = (hsv[:, 0] >= 4) & (hsv[:, 0] <= 22) & (hsv[:, 1] > 45) & (hsv[:, 1] < 170) & (hsv[:, 2] > 120)
                m = pele & (yy > 480 * 0.42)
                rosto = pele & (yy <= 480 * 0.42)
                if REF and rosto.sum() >= 30:
                    # só a pele do PRÓPRIO personagem: cor perto da mediana da pele do rosto (exclui fundo laranja/bege,
                    # chão e caixas, que ficam parados e puxavam a mediana para zero)
                    hr = np.median(hsv[rosto].astype(np.int16), 0); d = hsv.astype(np.int16) - hr
                    m = m & (np.abs(d[:, 0]) <= 3) & (np.abs(d[:, 1]) <= 28) & (np.abs(d[:, 2]) <= 45)
                serie.append(float(np.median(r[m])) if m.sum() >= 12 else np.nan)
            else:
                serie.append(float(np.percentile(r, 95)))
        prev = g
    return np.array(serie)

def stats(s, fps, thr=None):
    thr = thr or (0.12 if PELE else 0.25)
    s = s[~np.isnan(s)] if len(s) else s
    if len(s) == 0: return 0.0, 0.0, 0.0, 0.0
    par = s < thr; runs = []; k = 0
    while k < len(par):
        if par[k]:
            j = k
            while j < len(par) and par[j]: j += 1
            runs.append((j - k) / fps); k = j
        else: k += 1
    a = s - s.mean(); ac = float((a[:-3] * a[3:]).sum() / max(1e-9, (a * a).sum())) if len(s) > 6 else 0.0
    return 100 * par.mean(), max(runs) if runs else 0.0, float(s.mean()), ac

PELE = "--pele" in sys.argv
if PELE: sys.argv.remove("--pele")
REF = "--ref" in sys.argv
if REF: sys.argv.remove("--ref")
if __name__ == "__main__":
    v = sys.argv[1]; cap = cv2.VideoCapture(v); fps = cap.get(cv2.CAP_PROP_FPS); tudo = []
    for w in sys.argv[2:]:
        t0, t1 = map(float, w.split("-")); s = janela(cap, fps, t0, t1); tudo.append(s)
        p, m, mm, ac = stats(s, fps); print(f"  {w:>12}: parado {p:4.0f} % | maior parada {m:4.2f} s | p95 {mm:4.2f} px | continuidade {ac:+.2f}")
    s = np.concatenate(tudo); p, m, mm, ac = stats(s, fps)
    print(f"TOTAL {v.split('/')[-1]}: parado {p:.0f} % | maior parada {m:.2f} s | p95 {mm:.2f} px | continuidade {ac:+.2f}")
