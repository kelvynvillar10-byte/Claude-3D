#!/usr/bin/env python3
"""Folhas do elenco v2 (PROPOSTA): comparação atual × v2 na mesma escala em metros, vistas e poses de teste."""
import sys
from pathlib import Path
import skia
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[1]
sys.path.insert(0, str(AQUI)); sys.path.insert(0, str(RAIZ / "personagens/criancas"))
import elenco as EL, rig_crianca as RC   # noqa: E402
HV = RC.RA._carregar_modulo("heitor_v2_folha", RC.RIG / "heitor_v2.py")
OUT = AQUI / "folhas"; OUT.mkdir(exist_ok=True)
FUNDO = 0xFFEDEBE6; TXT = 0xFF1F2A44
F = skia.Font(HV.NUNITO, 46); FS = skia.Font(HV.NUNITO, 26)


def txt(c, s, x, y, f=FS, cor=TXT, centro=True):
    w = f.measureText(s) if centro else 0
    c.drawString(s, x - w / 2, y, f, skia.Paint(AntiAlias=True, Color=cor))


def comparacao():
    W, Hh = 4400, 2100; s = skia.Surface(W, Hh); c = s.getCanvas(); c.clear(FUNDO)
    txt(c, "Elenco v2.1 (PROPOSTA): mais altos (5,4–6,6 cabeças), mais fortes, rosto e acabamento no estilo das referências — atual × v2.1, mesma escala", 60, 70, F, centro=False)
    chao = 1930; m = 1500 / 1.95
    pares = [("Heitor", RC.heitor_forte(), 1.40, EL.carregar("heitor"), "alegria"),
             ("Jubileu", RC.carregar("jubileu"), 1.32, EL.carregar("jubileu"), "alegria"),
             ("Davi", RC.carregar("davi"), 1.46, EL.carregar("davi"), "alegria")]
    x = 260
    for nm, A, alt_a, B, r in pares:
        A.H.desenhar(c, x, chao, alt_a * m, vista="frente", rosto=r)
        txt(c, f"{nm} atual", x, chao + 60); txt(c, f"{alt_a:.2f} m · {A.altura_H:.1f} cabeças".replace(".", ","), x, chao + 100)
        x += 470
        B.H.desenhar(c, x, chao, B.altura_m * m, vista="frente", rosto=r)
        txt(c, f"{nm} v2", x, chao + 60); txt(c, f"{B.altura_m:.2f} m · {B.altura_H:.1f} cabeças".replace(".", ","), x, chao + 100)
        x += 520
    V0, V = RC.carregar("vilao"), EL.carregar("vilao")
    V0.H.desenhar(c, x, chao, 1.95 * m, vista="frente", rosto="sorriso_mau"); txt(c, "Vilão atual", x, chao + 60); txt(c, "1,95 m · 5,0 cabeças", x, chao + 100)
    x += 560
    V.H.desenhar(c, x, chao, 1.95 * m, vista="frente", rosto="sorriso_mau"); txt(c, "Vilão v2", x, chao + 60); txt(c, "1,95 m · 6,6 cabeças", x, chao + 100)
    s.makeImageSnapshot().save(str(OUT / "folha_comparacao.png"), skia.kPNG)


def vistas(nome, rosto="neutro"):
    P = EL.carregar(nome); H = P.H
    W, Hh = 3800, 1900; s = skia.Surface(W, Hh); c = s.getCanvas(); c.clear(FUNDO)
    txt(c, f"{P.nome.upper()} v2.1 — vistas (PROPOSTA)", 60, 70, F, centro=False)
    chao = 1760; alt = 1550
    vs = [("frente", 1), ("tres_quartos", 1), ("perfil", 1), ("costas", 1), ("tres_quartos", -1), ("perfil", -1)]
    for i, (v, d) in enumerate(vs):
        x = 300 + i * 600; H.desenhar(c, x, chao, alt, vista=v, direcao=d, rosto=rosto)
        txt(c, f"{v}{' (esq.)' if d < 0 else ''}", x, chao + 70)
    s.makeImageSnapshot().save(str(OUT / f"folha_vistas_{nome}.png"), skia.kPNG)


def poses(nome):
    """Poses comuns das referências: braços para cima (espreguiçar), mão na cabeça, braço flexionado (força), apontar."""
    P = EL.carregar(nome); H, G = P.H, P.G
    W, Hh = 3000, 1900; s = skia.Surface(W, Hh); c = s.getCanvas(); c.clear(FUNDO)
    txt(c, f"{P.nome.upper()} v2.1 — poses de teste", 60, 70, F, centro=False)
    chao = 1780; alt = 1400; hH = P.altura_H
    lista = []
    sx = lambda v, l: -G.lado_tela(v, l)          # x de tela (H) para o lado de fora desse braço
    p = H.pose_base("frente")
    for l in "de":
        G.ik_braco(p, "frente", l, (sx("frente", l) * 0.55, -(hH + 0.7)), cotovelo=None)
    lista.append(("espreguiçar", "frente", p, "sonolento"))
    p = H.pose_base("frente"); M = H.esqueleto(p, "frente"); o = M["braco_d"].mapXY(0, 0)
    G.ik_braco(p, "frente", "d", (o.x() + sx("frente", "d") * H.OSS["braco"] * 0.95, o.y() - H.OSS["antebraco"] * 0.8), cotovelo=None)
    p["dedos_d"] = G.mao("punho")
    lista.append(("força (bíceps)", "frente", p, "bravo"))
    p = H.pose_base("tres_quartos"); G.mira_braco(p, "tres_quartos", "e", (-3.0, -(hH - 1.3)), dobra=3.0); lista.append(("apontar", "tres_quartos", p, "surpresa"))
    p = H.pose_base("frente")
    G.ik_braco(p, "frente", "d", (sx("frente", "d") * 0.25, -(hH - 0.2)), cotovelo=None)
    lista.append(("mão na cabeça", "frente", p, "preocupacao"))
    for i, (nm, v, p, r) in enumerate(lista):
        x = 380 + i * 720
        for l in "de":
            assert not G.cotovelo_invertido(p, v, l)[0], (nm, l)
        H.desenhar(c, x, chao, alt, vista=v, pose=p, rosto=r); txt(c, nm, x, chao + 70)
    s.makeImageSnapshot().save(str(OUT / f"folha_poses_{nome}.png"), skia.kPNG)


def expressoes(nome, lista=None):
    """Closes do rosto (busto) com as expressões, como os closes de reação das referências."""
    P = EL.carregar(nome); H = P.H
    lista = lista or ["neutro", "alegria", "surpresa", "medo", "bravo", "preocupacao", "triste", "pensativo", "sonolento", "convencido"]
    lista = [r for r in lista if r in H.EXPRESSOES]
    cols = 5; lin = (len(lista) + cols - 1) // cols
    W, Hh = 3000, 140 + lin * 820; s = skia.Surface(W, Hh); c = s.getCanvas(); c.clear(0xFFB8C6D4)
    txt(c, f"{P.nome.upper()} v2.1 — expressões (PROPOSTA, estilo das referências)", 60, 80, F, centro=False)
    alt = 2300                                              # escala de close: só cabeça e ombros aparecem
    for i, r in enumerate(lista):
        cx = 300 + (i % cols) * 600; top = 140 + (i // cols) * 820
        c.save(); c.clipRect(skia.Rect.MakeXYWH(cx - 290, top, 580, 760))
        u = alt / P.altura_H
        H.desenhar(c, cx, top + 50 + alt, alt, vista="tres_quartos" if i % 2 else "frente", rosto=r)
        c.restore(); txt(c, r, cx, top + 800)
    s.makeImageSnapshot().save(str(OUT / f"folha_expressoes_{nome}.png"), skia.kPNG)


if __name__ == "__main__":
    comparacao()
    for n in ("heitor", "jubileu", "davi"):
        expressoes(n)
    for n in ("heitor", "jubileu", "davi"):
        vistas(n)
    vistas("vilao", "sorriso_mau")
    poses("heitor")
    print("ok")
