#!/usr/bin/env python3
"""EP04 — objetos 2D e inserts próprios (desenho do canal, sem marca): marmita, papel, conta, microfone, giz, cadeira,
tijolo, capacete, copo, faixa presidencial, suor, vapor, lâmpada da ideia, letras, aviões, passagens rasgando, impressora,
papel higiênico, descarga, programa "Bolsa Economia" (fictício), moedas, calendário, conta do palácio, sacolas de compras."""
import math, sys
from pathlib import Path
import numpy as np, skia

AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[2]
sys.path.insert(0, str(RAIZ / "producoes" / "ep02_presente_videogame" / "codigo"))
sys.path.insert(0, str(RAIZ / "producoes" / "ep03_brasil_cinco_paises" / "codigo"))
import graficos_ep02 as GF                                                   # noqa: E402
import mapa_ep03 as MP                                                       # noqa: E402

OW, OH = GF.OW, GF.OH; pt, borda, ESC, BR, AM = GF.pt, GF.borda, GF.ESCURO, GF.BRANCO, GF.AMARELO


def _rr(cv, x, y, w, h, r, cor, contorno=True, lw=None):
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r); cv.drawRRect(rr, pt(cor))
    if contorno:
        cv.drawRRect(rr, borda(ESC, lw or max(2, min(w, h) * 0.06)))


# ---------------------------------------------------------------- objetos de mão (u = px por H do personagem)
def marmita(cv, x, y, u, ang=0):
    cv.save(); cv.translate(x, y); cv.rotate(ang); s = u
    _rr(cv, -0.32 * s, -0.12 * s, 0.64 * s, 0.24 * s, 0.05 * s, 0xFFC9CED6); _rr(cv, -0.34 * s, -0.17 * s, 0.68 * s, 0.07 * s, 0.03 * s, 0xFFE1E5EA)
    cv.drawLine(-0.1 * s, -0.17 * s, 0.1 * s, -0.17 * s, borda(ESC, 0.03 * s)); cv.restore()


def papel(cv, x, y, u, ang=0, txt=None):
    cv.save(); cv.translate(x, y); cv.rotate(ang); s = u
    _rr(cv, -0.22 * s, -0.3 * s, 0.44 * s, 0.6 * s, 0.02 * s, 0xFFF6F3EC)
    for k in range(6):
        cv.drawLine(-0.15 * s, -0.2 * s + k * 0.08 * s, 0.15 * s, -0.2 * s + k * 0.08 * s, borda(0xFF9AA3B5, 0.015 * s))
    if txt:
        f = skia.Font(GF.ROBOTO, 0.12 * s); w = f.measureText(txt); cv.drawString(txt, -w / 2, -0.06 * s, f, pt(0xFFC0392B))
    cv.restore()


def microfone(cv, x, y, u, ang=-35):
    cv.save(); cv.translate(x, y); cv.rotate(ang); s = u
    _rr(cv, -0.04 * s, -0.05 * s, 0.08 * s, 0.38 * s, 0.03 * s, 0xFF1E1E22)
    _rr(cv, -0.07 * s, -0.12 * s, 0.14 * s, 0.1 * s, 0.03 * s, 0xFF2F6BD8)
    cv.drawCircle(0, -0.2 * s, 0.09 * s, pt(0xFF8A8F99)); cv.drawCircle(0, -0.2 * s, 0.09 * s, borda(ESC, 0.02 * s))
    for k in range(3):
        cv.drawLine(-0.07 * s, -0.24 * s + k * 0.04 * s, 0.07 * s, -0.24 * s + k * 0.04 * s, borda(0xFF5A5F69, 0.01 * s))
    cv.restore()


def giz(cv, x, y, u, ang=-20):
    cv.save(); cv.translate(x, y); cv.rotate(ang); s = u
    _rr(cv, -0.03 * s, -0.22 * s, 0.06 * s, 0.44 * s, 0.02 * s, 0xFFF8F8F4); cv.restore()


def cadeira_2d(cv, x, y, u, ang=0):
    cv.save(); cv.translate(x, y); cv.rotate(ang); s = u; mad, fer = 0xFFC9A06B, 0xFF2F5D8A
    _rr(cv, -0.35 * s, -0.05 * s, 0.7 * s, 0.1 * s, 0.02 * s, mad); _rr(cv, -0.35 * s, -0.75 * s, 0.7 * s, 0.35 * s, 0.03 * s, mad)
    for xx in (-0.3, 0.3):
        cv.drawLine(xx * s, -0.4 * s, xx * s, 0.75 * s, borda(fer, 0.05 * s))
    cv.restore()


def tijolo(cv, x, y, u, ang=0):
    cv.save(); cv.translate(x, y); cv.rotate(ang); _rr(cv, -0.25 * u, -0.12 * u, 0.5 * u, 0.24 * u, 0.02 * u, 0xFFB5532F); cv.restore()


def capacete(cv, x, y, u):
    p = skia.Path(); p.addArc(skia.Rect.MakeXYWH(x - 0.5 * u, y - 0.42 * u, 1.0 * u, 0.84 * u), 180, 180); p.close()
    cv.drawPath(p, pt(0xFFFFC21F)); cv.drawPath(p, borda(ESC, 0.04 * u)); cv.drawLine(x - 0.6 * u, y, x + 0.6 * u, y, borda(0xFFE0A800, 0.08 * u))


def copo(cv, x, y, u):
    p = skia.Path(); p.moveTo(x - 0.12 * u, y - 0.25 * u); p.lineTo(x + 0.12 * u, y - 0.25 * u); p.lineTo(x + 0.09 * u, y + 0.2 * u); p.lineTo(x - 0.09 * u, y + 0.2 * u); p.close()
    cv.drawPath(p, pt(0xFFDDEFFA, 0.85)); cv.drawRect(skia.Rect.MakeLTRB(x - 0.11 * u, y - 0.05 * u, x + 0.11 * u, y + 0.2 * u), pt(0xFF7FC4EC, 0.8))
    cv.drawPath(p, borda(ESC, 0.025 * u))


def faixa_presidencial(cv, ombro, quadril, u, k=1.0):
    """Faixa verde e amarela em diagonal (do ombro ao quadril oposto), desenho próprio."""
    if k <= 0:
        return
    (x0, y0), (x1, y1) = ombro, quadril; x1 = x0 + (x1 - x0) * k; y1 = y0 + (y1 - y0) * k
    for cor, w in ((0xFF1F8A3A, 0.22), (0xFFFFC21F, 0.12), (0xFF1F8A3A, 0.04)):
        cv.drawLine(x0, y0, x1, y1, borda(cor, w * u))


def suor(cv, x, y, u, t, n=4):
    for i in range(n):
        f = (t * 1.4 + i / n) % 1.0; xx = x + (i - n / 2) * 0.22 * u; yy = y + f * 0.6 * u
        p = skia.Path(); p.moveTo(xx, yy - 0.08 * u); p.quadTo(xx + 0.06 * u, yy + 0.02 * u, xx, yy + 0.05 * u); p.quadTo(xx - 0.06 * u, yy + 0.02 * u, xx, yy - 0.08 * u)
        cv.drawPath(p, pt(0xFF8FD3FF, 1 - f)); cv.drawPath(p, borda(0xFF2F6B9A, 0.015 * u, 1 - f))


def vapor_orelhas(cv, x, y, u, t):
    for s in (-1, 1):
        for i in range(3):
            f = (t * 2 + i / 3) % 1.0
            cv.drawCircle(x + s * (0.55 + 0.3 * f) * u, y - (0.1 + 0.6 * f) * u, (0.08 + 0.12 * f) * u, pt(0xFFFFFFFF, 0.7 * (1 - f)))


def lampada(cv, x, y, u, k=1.0, t=0.0):
    if k <= 0:
        return
    s = u * GF.pop(k)
    GF.raios(cv, x, y, t, cor=0xFFFFE08A, n=10, r0=0.35 * s, r1=0.9 * s, a=0.4)
    cv.drawCircle(x, y, 0.3 * s, pt(0xFFFFE066)); cv.drawCircle(x, y, 0.3 * s, borda(ESC, 0.04 * s))
    _rr(cv, x - 0.13 * s, y + 0.25 * s, 0.26 * s, 0.18 * s, 0.03 * s, 0xFF9AA3B5)


def letras(cv, x, y, u, t, k=1.0):
    rng = np.random.default_rng(4); f = skia.Font(GF.ROBOTO, 0.3 * u)
    for i in range(14):
        a = rng.uniform(0, 2 * math.pi); d = (1.6 - ((t * 0.8 + i / 14) % 1.0) * 1.5) * u
        ch = "ABCDEFGHIJKLMN"[i]; cv.drawString(ch, x + math.cos(a) * d, y + math.sin(a) * d * 0.6, f, pt(0xFF1F2A44, 0.8 * k))


def aviao(cv, x, y, s, ang=0):
    cv.save(); cv.translate(x, y); cv.rotate(ang)
    corpo = skia.Path(); corpo.moveTo(-s, 0); corpo.quadTo(-s, -0.12 * s, -0.8 * s, -0.12 * s); corpo.lineTo(0.9 * s, -0.08 * s); corpo.quadTo(1.1 * s, 0, 0.9 * s, 0.08 * s)
    corpo.lineTo(-0.8 * s, 0.12 * s); corpo.quadTo(-s, 0.12 * s, -s, 0); corpo.close()
    asa = skia.Path(); asa.moveTo(-0.1 * s, 0); asa.lineTo(0.25 * s, -0.7 * s); asa.lineTo(0.4 * s, -0.7 * s); asa.lineTo(0.3 * s, 0); asa.close()
    asa2 = skia.Path(asa); asa2.transform(skia.Matrix.Scale(1, -1))
    for pth in (asa, asa2, corpo):
        cv.drawPath(pth, pt(0xFFF4F6F8)); cv.drawPath(pth, borda(ESC, 0.04 * s))
    cv.restore()


def moeda(cv, x, y, r, txt="R$", cor=0xFFFFC21F):
    cv.drawCircle(x, y, r, pt(cor)); cv.drawCircle(x, y, r, borda(0xFF8A5A10, r * 0.08)); cv.drawCircle(x, y, r * 0.78, borda(0xFFE0A800, r * 0.05))
    f = skia.Font(GF.ROBOTO, r * 0.7); w = f.measureText(txt); cv.drawString(txt, x - w / 2, y + r * 0.25, f, pt(0xFF8A5A10))


# ---------------------------------------------------------------- inserts (quadro inteiro)
def _fundo(t, a=0xFF0E1838, b=0xFF22124A):
    s = skia.Surface(OW, OH); cv = s.getCanvas(); GF.fundo_insert(cv, t, a, b); return s, cv


def insert_papel_higienico(t, k):
    s, cv = _fundo(t, 0xFF1A2A3A, 0xFF35506B)
    cx, cy = OW / 2, OH * 0.42; R = 230
    tira = skia.Path(); tira.addRect(skia.Rect.MakeXYWH(cx - 190, cy, 380, 420 * GF.ease(k * 1.3)))
    cv.drawPath(tira, pt(0xFFF8F8F4)); cv.drawPath(tira, borda(0xFFBFC6CF, 4))
    for i in range(1, 4):
        yy = cy + i * 140 * GF.ease(k * 1.3)
        for xx in range(int(cx - 180), int(cx + 180), 24):
            cv.drawCircle(xx, yy, 3, pt(0xFFBFC6CF))
    cv.drawOval(skia.Rect.MakeXYWH(cx - 190, cy - R, 380, 2 * R), pt(0xFFF8F8F4)); cv.drawOval(skia.Rect.MakeXYWH(cx - 190, cy - R, 380, 2 * R), borda(0xFFBFC6CF, 6))
    cv.drawOval(skia.Rect.MakeXYWH(cx - 60, cy - 75, 120, 150), pt(0xFFB58A5A))
    if k > 0.55:   # a tesoura corta UMA folha só
        GF.rotulo(cv, "1 folha", "POR VEZ", cx + 180, cy + 150, 1, k=(k - 0.55) * 3)
    return GF.snap(s)


def insert_passagens(t, k):
    s, cv = _fundo(t, 0xFF102A3A, 0xFF2A5070)
    for i in range(3):
        cx = OW / 2 + (i - 1) * 60; cy = OH * 0.42 + (i - 1) * 50; sep = 160 * GF.ease(max(0, k * 1.6 - 0.3 - i * 0.12))
        for lado in (-1, 1):
            cv.save(); cv.translate(cx + lado * sep, cy + abs(sep) * 0.3); cv.rotate(lado * 12 * sep / 160 + (i - 1) * 6)
            p = skia.Path(); p.moveTo(0, -150); p.lineTo(lado * 280, -150); p.lineTo(lado * 280, 150); p.lineTo(0, 150)
            for j in range(10):   # borda rasgada
                p.lineTo(lado * (12 if j % 2 else 0), 150 - j * 30)
            p.close(); cv.drawPath(p, pt(0xFFF6F3EC)); cv.drawPath(p, borda(ESC, 5))
            if lado > 0:
                aviao(cv, 140, -40, 70, 0)
            cv.restore()
    GF.centro(cv, "CANCELADAS!", OW / 2, OH * 0.64, 130 * GF.pop(min(1, k * 2)), 0xFFE53B2B)
    return GF.snap(s)


def insert_impressora(t, k):
    s, cv = _fundo(t, 0xFF1A1E2A, 0xFF33405A)
    cx, cy = OW / 2, OH * 0.45
    folha = 220 * min(1, k * 3) * (1 if k < 0.45 else 1 - (k - 0.45))
    _rr(cv, cx - 170, cy - 260 - folha * 0.1, 340, 160, 10, 0xFFF6F3EC)
    _rr(cv, cx - 280, cy - 140, 560, 260, 40, 0xFF4A4F5A); _rr(cv, cx - 230, cy + 60, 460, 60, 14, 0xFF2A2E38)
    cv.drawCircle(cx + 200, cy - 60, 18, pt(0xFF5CFFB0 if k < 0.45 else 0xFFE53B2B))
    if k > 0.45:
        e = GF.pop((k - 0.45) * 3); cv.drawLine(cx - 330 * e, cy - 330 * e, cx + 330 * e, cy + 330 * e, borda(0xFFE53B2B, 48))
        cv.drawLine(cx + 330 * e, cy - 330 * e, cx - 330 * e, cy + 330 * e, borda(0xFFE53B2B, 48))
        GF.centro(cv, "PROIBIDO IMPRIMIR", OW / 2, OH * 0.66, 96 * e, BR)
    return GF.snap(s)


def insert_ar(t, k):
    """Ar-condicionado desligado: o vento frio para, a aleta fecha, o LED fica vermelho e o calor sobe."""
    s, cv = _fundo(t, 0xFF1A2A3A, 0xFF35506A)
    cx, cy = OW / 2, OH * 0.27; corte = 0.4; off = k > corte
    cv.save(); cv.translate(cx, cy); cv.rotate(1.5 * math.sin(t * 3) * (1 if not off else 0.2))
    _rr(cv, -380, -120, 760, 240, 40, 0xFFF4F6F8); _rr(cv, -380, -120, 760, 240, 40, 0xFFF4F6F8)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-380, -120, 760, 240), 40, 40), borda(ESC, 10))
    ab = 1.0 if not off else max(0.0, 1 - (k - corte) / 0.15)                  # aleta fechando
    cv.drawLine(-320, 70 + 30 * ab, 320, 70 + 30 * ab, borda(0xFF8A96A3, 14))
    cv.drawCircle(300, -60, 16, pt(0xFF5CFFB0 if not off else 0xFFE53B2B))
    cv.restore()
    for i in range(9):                                                          # vento frio
        for j in range(4):
            f = ((t * 1.4 + j / 4 + i * 0.07) % 1.0)
            a = (1 - f) * (1.0 if not off else max(0.0, 1 - (k - corte) / 0.12))
            if a <= 0.01:
                continue
            x = cx - 300 + i * 75 + 30 * math.sin(f * 6 + i); y = cy + 150 + f * 520
            cv.drawLine(x, y, x - 20, y + 70, borda(0xFF9FD3FF, 10, 0.8 * a))
    if off:                                                                     # o calor sobe (ondas)
        e = min(1, (k - corte) / 0.3)
        for i in range(5):
            x0 = OW * (0.2 + 0.15 * i); pth = skia.Path(); pth.moveTo(x0, OH * 0.95)
            for yy in range(0, 520, 20):
                pth.lineTo(x0 + 22 * math.sin(yy / 40 + t * 6 + i), OH * 0.95 - yy * e)
            cv.drawPath(pth, borda(0xFFFF9A4A, 8, 0.55 * e))
        GF.rotulo(cv, "DESLIGADO", "ECONOMIA!", OW * 0.3, OH * 0.56, -1, k=(k - corte) / 0.12)
    return GF.snap(s)


def insert_bolsa_economia(t, k):
    s, cv = _fundo(t, 0xFF0F3A2A, 0xFF1F7A4A)
    e = GF.pop(min(1, k * 2)); cx, cy = OW / 2, OH * 0.4
    GF.raios(cv, cx, cy, t, cor=0xFFFFE08A, n=16, a=0.18)
    cofre = skia.Path(); cofre.addOval(skia.Rect.MakeXYWH(cx - 260 * e, cy - 180 * e, 520 * e, 360 * e))
    cv.drawPath(cofre, pt(0xFFF29AB8)); cv.drawPath(cofre, borda(ESC, 10 * e))
    cv.drawCircle(cx + 200 * e, cy - 20 * e, 70 * e, pt(0xFFF29AB8)); cv.drawCircle(cx + 200 * e, cy - 20 * e, 70 * e, borda(ESC, 8 * e))
    for xx in (cx - 150 * e, cx + 100 * e):
        cv.drawRect(skia.Rect.MakeXYWH(xx, cy + 150 * e, 50 * e, 90 * e), pt(0xFFE07FA0))
    cv.drawRect(skia.Rect.MakeXYWH(cx - 60 * e, cy - 185 * e, 120 * e, 18 * e), pt(ESC))
    moeda(cv, cx, cy - 260 * e - 60 * (1 - GF.ease(k * 2)), 70 * e)
    GF.centro(cv, "BOLSA", OW / 2, OH * 0.585, 130 * e, BR); GF.centro(cv, "ECONOMIA", OW / 2, OH * 0.585 + 125 * e, 130 * e, AM)
    return GF.snap(s)


def insert_moedas(t, k):
    """R$ 1,00 não gasto → o governo devolve R$ 0,50."""
    s, cv = _fundo(t, 0xFF1A2440, 0xFF2F4A80)
    moeda(cv, OW * 0.3, OH * 0.42, 150, "R$ 1"); GF.centro(cv, "NÃO GASTOU", OW * 0.3, OH * 0.42 + 260, 64, BR)
    if k > 0.35:
        e = GF.pop((k - 0.35) * 2.5)
        cv.drawLine(OW * 0.45, OH * 0.42, OW * 0.55, OH * 0.42, borda(BR, 18)); p = skia.Path(); p.moveTo(OW * 0.57, OH * 0.42); p.lineTo(OW * 0.53, OH * 0.40); p.lineTo(OW * 0.53, OH * 0.44); p.close(); cv.drawPath(p, pt(BR))
        moeda(cv, OW * 0.72, OH * 0.42, 110 * e, "50¢", 0xFFD9DCE3); GF.centro(cv, "DE VOLTA", OW * 0.72, OH * 0.42 + 230, 64 * e, AM)
        GF.rotulo(cv, "R$ 0,50", "POR REAL NÃO GASTO", OW * 0.72, OH * 0.34, -1, k=(k - 0.45) * 3)
    return GF.snap(s)


def insert_descarga(t, k):
    s, cv = _fundo(t, 0xFF1A2A3A, 0xFF3A5A7A)
    cx, cy = OW / 2, OH * 0.45
    _rr(cv, cx - 260, cy - 420, 520, 300, 30, 0xFFF4F6F8); _rr(cv, cx - 300, cy - 120, 600, 120, 40, 0xFFF4F6F8)
    p = skia.Path(); p.moveTo(cx - 240, cy); p.quadTo(cx - 200, cy + 380, cx, cy + 400); p.quadTo(cx + 200, cy + 380, cx + 240, cy); p.close()
    cv.drawPath(p, pt(0xFFF4F6F8)); cv.drawPath(p, borda(ESC, 8))
    cv.drawCircle(cx, cy - 300, 60, pt(0xFFC9CED6)); cv.drawCircle(cx, cy - 300, 60, borda(ESC, 6))
    if k > 0.3:   # cadeado no botão da descarga
        e = GF.pop((k - 0.3) * 3); _rr(cv, cx - 70 * e, cy - 300, 140 * e, 120 * e, 16 * e, 0xFFFFC21F)
        a = skia.Path(); a.addArc(skia.Rect.MakeXYWH(cx - 50 * e, cy - 380 * e + (1 - e) * 80, 100 * e, 140 * e), 180, 180); cv.drawPath(a, borda(0xFF5A5F69, 18 * e))
    GF.centro(cv, "META: MEIA DESCARGA", OW / 2, OH * 0.87, 80 * GF.pop(min(1, k * 2)), AM)
    return GF.snap(s)


def insert_mapa_economia(t, k, pop_k=0.0):
    """O Brasil inteiro (malha oficial do IBGE) cheio de cofrinhos; opcional: rótulo da população (Censo 2022)."""
    s = skia.Surface(OW, OH); cv = s.getCanvas(); MP.mar(cv, OW, OH, t)
    est = dict(unido=1.0, zoom=27 * (1 + 0.06 * k), inclinacao=0.3, regioes={n: dict(brilho=0.15 * math.sin(t * 4 + i)) for i, n in enumerate(MP.REG)})
    tela = MP.desenhar(cv, OW, OH, est, t)
    rng = np.random.default_rng(2)
    for i in range(18):
        n = list(MP.REG)[i % 5]; x, y = tela(n); x += rng.uniform(-160, 160); y += rng.uniform(-120, 120)
        if k * 18 > i:
            moeda(cv, x, y - 30 * abs(math.sin(t * 5 + i)), 34)
    if pop_k > 0:
        GF.rotulo(cv, "203 milhões", "DE BRASILEIROS (CENSO 2022)", OW * 0.52, OH * 0.45, 1, k=pop_k)
    return GF.snap(s)


def insert_calendario(t, k):
    s, cv = _fundo(t)
    dia = 1 + int(min(1, k * 1.3) * 6)
    for j in range(3):
        y = OH * 0.4 + j * 6; _rr(cv, OW / 2 - 260, y - 300, 520, 560, 30, 0xFFF6F3EC)
    _rr(cv, OW / 2 - 260, OH * 0.4 - 300, 520, 140, 30, 0xFFE53B2B, contorno=False)
    GF.centro(cv, "DEZEMBRO", OW / 2, OH * 0.4 - 200, 70, BR)
    f = skia.Font(GF.ROBOTO, 300); txt = str(dia); w = f.measureText(txt); cv.drawString(txt, OW / 2 - w / 2, OH * 0.4 + 170, f, pt(0xFF1F2A44))
    folha = (k * 1.3 * 6) % 1.0
    if k < 0.75:   # folha voando
        cv.save(); cv.translate(OW / 2 + folha * 500, OH * 0.4 - folha * 300); cv.rotate(folha * 60)
        _rr(cv, -200, -200, 400, 400, 20, 0xFFF6F3EC); cv.restore()
    GF.centro(cv, "ALGUNS DIAS DEPOIS", OW / 2, OH * 0.87, 96 * GF.pop(min(1, k * 2.5)), AM)
    return GF.snap(s)


def insert_conta(t, k):
    """A conta do palácio (valor fictício, piada): os dígitos vão crescendo."""
    s, cv = _fundo(t, 0xFF2A1A1A, 0xFF5A2A2A)
    _rr(cv, OW / 2 - 340, OH * 0.18, 680, 1050, 20, 0xFFF6F3EC)
    GF.centro(cv, "CONTA DE LUZ", OW / 2, OH * 0.27, 80, 0xFF1F2A44)
    for j in range(6):
        cv.drawLine(OW / 2 - 260, OH * 0.32 + j * 60, OW / 2 + 260, OH * 0.32 + j * 60, borda(0xFF9AA3B5, 5))
    GF.centro(cv, "TOTAL A PAGAR:", OW / 2, OH * 0.56, 64, 0xFF1F2A44)
    n = int(9 * min(1, k * 1.5)) + 1; val = "R$ " + "9" * n + ",99"
    f = skia.Font(GF.ROBOTO, min(150, 900 / max(4, len(val)) * 1.6)); w = f.measureText(val)
    cv.drawString(val, OW / 2 - w / 2, OH * 0.62, f, pt(0xFFE53B2B))
    if k > 0.6:
        GF.centro(cv, "!!!", OW / 2, OH * 0.72, 200 * GF.pop((k - 0.6) * 3), 0xFFE53B2B)
    return GF.snap(s)


def insert_shopping(t, k):
    s, cv = _fundo(t, 0xFF3A1240, 0xFF7A2A6A)
    rng = np.random.default_rng(8); cores = [0xFFFFC21F, 0xFF3D80D8, 0xFFE2384D, 0xFF5CFFB0, 0xFFB57BFF]
    for i in range(16):   # sacolas voando
        x = rng.uniform(80, OW - 80); y = (rng.uniform(-OH, 0) + t * 700 * rng.uniform(0.6, 1.2)) % (OH + 300) - 150; sz = rng.uniform(90, 160)
        cv.save(); cv.translate(x, y); cv.rotate(12 * math.sin(t * 3 + i))
        _rr(cv, -sz / 2, -sz / 2, sz, sz * 1.1, sz * 0.08, cores[i % 5])
        a = skia.Path(); a.addArc(skia.Rect.MakeXYWH(-sz * 0.25, -sz * 0.85, sz * 0.5, sz * 0.7), 180, 180); cv.drawPath(a, borda(ESC, sz * 0.06))
        cv.restore()
    for i in range(10):
        moeda(cv, rng.uniform(80, OW - 80), (rng.uniform(0, OH) + t * 500) % OH, 40)
    GF.centro(cv, "GASTA MAIS QUE", OW / 2, OH * 0.4, 120 * GF.pop(min(1, k * 2)), BR)
    GF.centro(cv, "NO SHOPPING!", OW / 2, OH * 0.4 + 150, 140 * GF.pop(min(1, k * 2)), AM)
    return GF.snap(s)


def cartela_final(t, k):
    s, cv = _fundo(t)
    e = GF.pop(min(1, k * 2.0))
    for i, (ln, cor) in enumerate([("COMENTA AÍ:", AM), ("QUAL MEDIDA DO", BR), ("JULIUS VOCÊ", BR), ("APROVARIA?", BR)]):
        GF.centro(cv, ln, OW / 2, OH * 0.27 + i * 140, 112 * e, cor)
    moeda(cv, OW / 2, OH * 0.66, 110 * e)
    if k > 0.25:
        e2 = GF.pop((k - 0.25) * 2.5); GF.centro(cv, "SEGUE AÍ!", OW / 2, OH * 0.82, 140 * e2, BR)
        f = skia.Font(GF.ROBOTO, 64 * e2); w1, w2, esp = f.measureText("MODO"), f.measureText("CURIOSO"), f.measureText(" ")
        x = OW / 2 - (w1 + esp + w2) / 2; y = OH * 0.88
        GF.texto_contorno(cv, "MODO", x, y, f, BR, w=8); GF.texto_contorno(cv, "CURIOSO", x + w1 + esp, y, f, AM, w=8)
    return GF.snap(s)
