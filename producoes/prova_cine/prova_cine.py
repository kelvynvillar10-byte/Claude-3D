#!/usr/bin/env python3
"""PROVA VISUAL "3D cartoon cinematográfico" (06/12/2026, pedido do diretor) — PROPOSTA, nada entra na produção sem aprovação.

Personagem oficial: o Dudu (elenco_ep10, aprovado como proposta do EP10/EP12, desenhado pelo rig v2.1 intacto).
Cenário existente: a calçada do bairro (placa MUR_calcada do EP12, Blender).
Mesmo plano, mesma pose, mesma câmera em três acabamentos:
  A = LUZ=ref  (padrão aprovado em 03/12/2026)
  B = LUZ=v22  (proposta em uso no EP12)
  C = LUZ=cine (proposta nova: principal + preenchimento + contraluz com glow + rebatida do chão + luz volumétrica)
Verificações: silhueta do personagem idêntica nos três (IoU do alfa), cor média do personagem, nitidez, contraste figura/fundo.
Uso: prova_cine.py [--video]
"""
import os, sys, json, subprocess
from pathlib import Path
os.environ.setdefault("LUZ", "cine")
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[1]
sys.path.insert(0, str(RAIZ / "producoes/ep12_muro_parte2/codigo"))
import numpy as np, cv2, skia                      # noqa: E402
import cenas_ep12 as C                             # noqa: E402

SAIDA = AQUI / "saida"; SAIDA.mkdir(exist_ok=True)
_compor = C.AT.compor
C.AT.compor = lambda *a, **k: _compor(*a, **dict(k, efeitos=k.get("efeitos") or C.V22.EfVazio()))   # só para ler o alfa do personagem em A
DUR = 4.0


def plano(tl):
    Pc = C.placa("MUR_calcada")
    trj = C.tr(C.DU, Pc, (-5.1, 13.4, 0.15), "tres_quartos", 1, "falando")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: C.gesto_fala(C.DU, v, t, tl_, 0.8), ease=0.3)
    trj.rosto(0.0, "falando", (0.0, 0.0)).rosto(2.2, "determinado", (0.2, 0.0))
    est = dict(placa="MUR_calcada", cam=C.cam(Pc, (-5.1, 13.4, 1.25), tl, DUR, 1.55, 1.85, curva=C.suave), atores=[C.ator(trj, tl)],
               hora="tarde", id="PROVA", t=tl, tl=tl, entrada="corte", dur=DUR)
    C._pos_estado(est, tl, DUR)
    return est


def quadro(modo, tl, n=0):
    C.LUZ_MODO = modo; C.FLUIDO = True     # mesma pose nos três (a comparação é só de luz)
    est = plano(tl)
    img, _ = C.render_cena(est, n, tl, tl)
    if modo in ("v22", "cine"):
        img = C.V22.acabamento(img, n, vinheta=1.05)
    Pc = C.placa("MUR_calcada")
    x0 = (Pc.W - C.OW) // 2; y0 = (Pc.H - C.OH) // 2
    al = Pc.ultimo_alfa_personagem
    al = al[y0:y0 + C.OH, x0:x0 + C.OW].copy() if al is not None and al.shape[0] >= C.OH else None
    s = skia.Surface(C.OW, C.OH); cv = s.getCanvas(); cv.drawImage(C.GF.skimg(img), 0, 0); C.GF.marca_dagua(cv)
    return C.GF.snap(s), al


def medir(img, al):
    f = img.astype(np.float32) / 255.0; m = al > 0.5 if al is not None else None
    lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB).astype(np.float32)
    r = {"luma_quadro": round(float(f.mean()), 3), "nitidez": round(float(cv2.Laplacian(cv2.cvtColor(img, cv2.COLOR_RGB2GRAY), cv2.CV_32F).var()), 1)}
    if m is not None and m.any():
        anel = cv2.dilate(m.astype(np.uint8), np.ones((61, 61), np.uint8)).astype(bool) & ~m
        r["luma_personagem"] = round(float(lab[..., 0][m].mean() / 255), 3)
        r["luma_fundo_em_volta"] = round(float(lab[..., 0][anel].mean() / 255), 3)
        r["separacao_figura_fundo"] = round(r["luma_personagem"] - r["luma_fundo_em_volta"], 3)
        r["cor_media_personagem_lab"] = [round(float(lab[..., k][m].mean()), 1) for k in range(3)]
    return r


def principal():
    modos = [("A_padrao_aprovado", "ref"), ("B_v22_proposta", "v22"), ("C_cine_proposta", "cine")]
    res = {}; ims = []; alfas = []
    for nome, modo in modos:
        img, al = quadro(modo, 2.6)
        cv2.imwrite(str(SAIDA / f"{nome}.png"), cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
        res[nome] = medir(img, al); ims.append(img); alfas.append(al)
    ious = []
    for al in alfas[1:]:
        a, b = alfas[0] > 0.5, al > 0.5
        ious.append(round(float((a & b).sum() / max(1, (a | b).sum())), 4))
    res["silhueta_IoU_vs_padrao"] = {"B": ious[0], "C": ious[1]}
    # folha lado a lado com rótulos
    lado = []
    for (nome, _), im in zip(modos, ims):
        t = cv2.resize(im, (540, 960)).copy()
        cv2.rectangle(t, (0, 0), (540, 44), (0, 0, 0), -1)
        cv2.putText(t, nome.replace("_", " "), (12, 31), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2, cv2.LINE_AA)
        lado.append(t)
    cv2.imwrite(str(SAIDA / "comparacao_A_B_C.jpg"), cv2.cvtColor(np.hstack(lado), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
    # recorte do rosto/contorno (zoom 2x) para julgar o contorno luminoso
    zs = []
    for im, al in zip(ims, alfas):
        ys, xs = np.nonzero(al > 0.5); cy, cx = int(ys.min() + 0.18 * (ys.max() - ys.min())), int(xs.mean())
        y0, x0 = max(0, cy - 300), max(0, cx - 300)
        zs.append(cv2.resize(im[y0:y0 + 600, x0:x0 + 600], (600, 600)))
    cv2.imwrite(str(SAIDA / "contorno_zoom_A_B_C.jpg"), cv2.cvtColor(np.hstack(zs), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
    (SAIDA / "medidas.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(json.dumps(res, indent=1, ensure_ascii=False))


def video():
    """4 s com a câmera aproximando: A e C lado a lado (540×960 cada)."""
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x960", "-r", "30", "-i", "pipe:0",
                           "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(SAIDA / "prova_A_x_C.mp4")], stdin=subprocess.PIPE)
    for n in range(int(DUR * 30)):
        tl = n / 30
        a, _ = quadro("ref", tl, n); c, _ = quadro("cine", tl, n)
        ff.stdin.write(np.ascontiguousarray(np.hstack([cv2.resize(a, (540, 960)), cv2.resize(c, (540, 960))])).tobytes())
    ff.stdin.close(); ff.wait(); print("video ok")


if __name__ == "__main__":
    principal()
    if "--video" in sys.argv:
        video()
