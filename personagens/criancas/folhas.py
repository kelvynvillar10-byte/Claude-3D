#!/usr/bin/env python3
"""Folhas de modelo do elenco do EP05 (PROPOSTA): Heitor forte (comparado ao v2.2), Jubileu, Davi e o vilão."""
import copy, sys
from pathlib import Path
import skia
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[1]
sys.path.insert(0, str(AQUI)); sys.path.insert(0, str(RAIZ / "personagens/heitor/rig_v2/codigo"))
import rig_crianca as RC, heitor_v2 as HV   # noqa: E402
OUT = AQUI / "folhas"; OUT.mkdir(exist_ok=True)
FUNDO = 0xFFEDEBE6; TXT = 0xFF1F2A44
F = skia.Font(HV.NUNITO, 46); FS = skia.Font(HV.NUNITO, 26)


def txt(c, s, x, y, f=FS, cor=TXT, centro=True):
    w = f.measureText(s) if centro else 0
    c.drawString(s, x - w / 2, y, f, skia.Paint(AntiAlias=True, Color=cor))


def elenco():
    W, Hh = 4000, 2000; s = skia.Surface(W, Hh); c = s.getCanvas(); c.clear(FUNDO)
    txt(c, "EP05 — elenco (PROPOSTA): membros mais fortes, a pedido do diretor", 60, 70, F, centro=False)
    chao = 1820; m = 1300 / 1.95   # px por metro (o vilão tem 1,95 m)
    HE = RC.heitor_forte(); JU = RC.carregar("jubileu"); DA = RC.carregar("davi"); VI = RC.carregar("vilao")
    lin = [("Heitor v2.2 (atual)", HV, 4.0, 1.40, "frente", "neutro"), ("Heitor forte (EP05)", HE.H, 4.0, 1.40, "frente", "alegria"),
           ("Jubileu", JU.H, 4.0, 1.32, "frente", "alegria"), ("Davi", DA.H, 4.0, 1.46, "frente", "alegria"), ("Vilão", VI.H, 5.0, 1.95, "frente", "sorriso_mau")]
    for i, (nm, H, hH, alt, v, r) in enumerate(lin):
        x = 330 + i * 720
        H.desenhar(c, x, chao, alt * m, vista=v, rosto=r)
        txt(c, nm, x, chao + 60); txt(c, f"{alt:.2f} m".replace(".", ","), x, chao + 100)
    s.makeImageSnapshot().save(str(OUT / "folha_elenco_ep05.png"), skia.kPNG)


def vistas(nome):
    P = RC.carregar(nome); H = P.H
    W, Hh = 3800, 1700; s = skia.Surface(W, Hh); c = s.getCanvas(); c.clear(FUNDO)
    txt(c, f"{P.nome.upper()} — vistas (PROPOSTA EP05)", 60, 70, F, centro=False)
    chao = 1560; alt = 1300
    vs = [("frente", 1), ("tres_quartos", 1), ("perfil", 1), ("costas", 1), ("tres_quartos", -1), ("perfil", -1)]
    for i, (v, d) in enumerate(vs):
        x = 300 + i * 600; H.desenhar(c, x, chao, alt, vista=v, direcao=d, rosto="neutro")
        txt(c, f"{v}{' (esq.)' if d < 0 else ''}", x, chao + 70)
    s.makeImageSnapshot().save(str(OUT / f"folha_vistas_{nome}.png"), skia.kPNG)


def expressoes(nome, lista):
    P = RC.carregar(nome); H = P.H
    W, Hh = 3800, 1300; s = skia.Surface(W, Hh); c = s.getCanvas(); c.clear(FUNDO)
    txt(c, f"{P.nome.upper()} — expressões", 60, 70, F, centro=False)
    tam = 300; hH = P.altura_H
    for i, n in enumerate(lista):
        x = 250 + (i % 7) * 520; y = 360 + (i // 7) * 560
        c.save(); c.clipRect(skia.Rect.MakeXYWH(x - tam * 0.85, y - tam * 0.95, tam * 1.7, tam * 1.75))
        H.desenhar(c, x, y + tam * (hH - 0.5), tam * hH, vista="frente", rosto=n); c.restore()
        txt(c, n, x, y + tam * 0.95)
    s.makeImageSnapshot().save(str(OUT / f"folha_expressoes_{nome}.png"), skia.kPNG)


if __name__ == "__main__":
    elenco()
    for n in ("heitor_forte", "jubileu", "davi", "vilao"):
        vistas(n)
    base = ["neutro", "alegria", "surpresa", "medo", "bravo", "pensativo", "preocupacao"]
    for n in ("jubileu", "davi"):
        expressoes(n, base)
    expressoes("vilao", ["neutro", "sorriso_mau", "ameaca", "bravo", "convencido", "surpresa", "pensativo"])
    print("ok")
