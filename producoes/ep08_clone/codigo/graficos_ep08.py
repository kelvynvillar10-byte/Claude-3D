#!/usr/bin/env python3
"""EP08 "O clone do José": grafismo 2D próprio.
- Objetos na mão ou no cenário: caixa do clone, uniforme dobrado, sacola de compras, flores, vassoura, notebook,
  bilhete, malas, placa GERENTE.
- Sinais sobre os personagens: lâmpada da ideia, corações, zzz, vapor de raiva, nuvem de chuva, ícones, ondas de voz, "=".
- Inserts de tela cheia: site, pagamento, louça, bilhete, cartela final.
- Tela do videogame.
Nada de marca de terceiros. A empresa de clones não tem nome nem logo, só a frase do anúncio. Marca do canal só em "MODO CURIOSO" (ID-004).
"""
import math, sys
from pathlib import Path
import numpy as np, skia

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / "producoes" / "ep02_presente_videogame" / "codigo"))
import graficos_ep02 as GF                                       # noqa: E402
from graficos_ep02 import pt, borda, pop, ease, centro, texto_contorno, ROBOTO, NUNITO, AMARELO, BRANCO, ESCURO, OW, OH   # noqa: E402,F401

CIANO = 0xFF5FD8FF; VERMELHO = 0xFFE53B3B; VERDE = 0xFF3BC46A; ROSA = 0xFFFF5C8A; PAPEL = 0xFFFBF6EA; TINTA = 0xFF1F3A8A


def _blur(s):
    return skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(0.5, s))


def _rr(x, y, w, h, r):
    return skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)


def quad(cv, cantos, cor, a=1.0, contorno=None, w=3):
    p = skia.Path(); p.moveTo(*cantos[0])
    for c in cantos[1:]:
        p.lineTo(*c)
    p.close(); cv.drawPath(p, pt(cor, a))
    if contorno:
        cv.drawPath(p, borda(contorno, w, a))
    return p


# ====================================================================== objetos
def caixa_clone(cv, cantos_frente, fundo, abre, t, luz=1.0):
    """Caixa de papelão em pé (como uma cabine de entrega). cantos_frente: 4 pontos (se, sd, id, ie) da face da frente;
    fundo: deslocamento (dx, dy) da face de trás (perspectiva). abre 0→1: a tampa da frente cai para a frente."""
    se, sd, idd, ie = cantos_frente; dx, dy = fundo
    lado = [sd, (sd[0] + dx, sd[1] + dy), (idd[0] + dx, idd[1] + dy), idd]
    topo = [se, (se[0] + dx, se[1] + dy), (sd[0] + dx, sd[1] + dy), sd]
    quad(cv, lado, 0xFFA8783F, contorno=0xFF5A3C1A); quad(cv, topo, 0xFFD9A866, contorno=0xFF5A3C1A)
    # interior escuro com luz azul saindo
    quad(cv, cantos_frente, 0xFF1B2236)
    if luz > 0 and abre > 0:
        cx = (se[0] + idd[0]) / 2; cy = (se[1] + idd[1]) / 2; h = idd[1] - se[1]
        fr = skia.Path(); fr.moveTo(*se); fr.lineTo(*sd); fr.lineTo(*idd); fr.lineTo(*ie); fr.close()
        cv.save(); cv.clipPath(fr, doAntiAlias=True)          # o brilho fica DENTRO da caixa (sobre o fundo opaco: sem borda semitransparente)
        cv.drawCircle(cx, cy, h * 0.6, pt(CIANO, 0.45 * luz * abre, MaskFilter=_blur(h * 0.25))); cv.restore()
    if abre < 1.0:
        k = ease(abre); hh = (ie[1] - se[1]) * math.cos(k * math.pi / 2)
        tampa = [(se[0], ie[1] - hh), (sd[0], idd[1] - hh), idd, ie]
        quad(cv, tampa, 0xFFC4914E if k < 0.5 else 0xFFB68343, contorno=0xFF5A3C1A)
        if hh > 30:     # fita e etiqueta "FRÁGIL" (genérico)
            mx = (se[0] + sd[0]) / 2; ty = ie[1] - hh
            cv.drawRect(skia.Rect.MakeLTRB(mx - 18, ty, mx + 18, ie[1]), pt(0xFFE8D2A2, 0.9))
            f = skia.Font(ROBOTO, max(10.0, hh * 0.08)); w = f.measureText("FRÁGIL")
            y = ty + hh * 0.35
            cv.drawRect(skia.Rect.MakeXYWH(mx - w / 2 - 10, y - hh * 0.07, w + 20, hh * 0.1), pt(0xFFF6EEDC))
            cv.drawString("FRÁGIL", mx - w / 2, y, f, pt(VERMELHO))
    else:
        tampa = [ie, idd, (idd[0] + (idd[0] - sd[0]) * 0.05, idd[1] + 14), (ie[0] - 6, ie[1] + 14)]
        quad(cv, tampa, 0xFFB68343, contorno=0xFF5A3C1A)


def uniforme_dobrado(cv, x, y, u, cor=0xFF2F6DB0):
    w, h = 0.62 * u, 0.2 * u
    cv.drawRRect(_rr(x - w / 2, y - h, w, h, 0.04 * u), pt(cor)); cv.drawRRect(_rr(x - w / 2, y - h, w, h, 0.04 * u), borda(0xFF1B406C, 0.02 * u))
    cv.drawLine(x - w / 2 + 0.05 * u, y - h * 0.45, x + w / 2 - 0.05 * u, y - h * 0.45, borda(0xFF1B406C, 0.015 * u))
    f = skia.Font(NUNITO, 0.07 * u); s = "Modo Curioso"; ww = f.measureText(s)
    cv.drawString("Modo", x - ww / 2, y - h * 0.62, f, pt(BRANCO)); cv.drawString("Curioso", x - ww / 2 + f.measureText("Modo "), y - h * 0.62, f, pt(AMARELO))


def sacola(cv, x, y, u):
    """Sacola de papel com compras, pendurada na mão (x, y = alça)."""
    w, h = 0.55 * u, 0.62 * u; top = y + 0.12 * u
    for i, (dx, cor) in enumerate(((-0.12, 0xFF3BB04A), (0.06, 0xFFF2C14E), (0.16, 0xFFE0563B))):
        cv.drawCircle(x + dx * u, top + 0.02 * u, 0.1 * u, pt(cor))
    cv.drawLine(x - 0.12 * u, top - 0.06 * u, x - 0.2 * u, top - 0.3 * u, borda(0xFF2E8A3A, 0.04 * u))
    cv.drawRRect(_rr(x - w / 2, top, w, h, 0.05 * u), pt(0xFFC9A06A)); cv.drawRRect(_rr(x - w / 2, top, w, h, 0.05 * u), borda(0xFF7A5A32, 0.02 * u))
    p = skia.Path(); p.moveTo(x - 0.12 * u, top + 0.02 * u); p.quadTo(x, y - 0.06 * u, x + 0.12 * u, top + 0.02 * u)
    cv.drawPath(p, borda(0xFF7A5A32, 0.03 * u))


def flores(cv, x, y, u, t=0.0):
    """Buquê seguro pela mão (x, y): cabos para baixo, flores em cima."""
    for i in range(6):
        a = -0.6 + i * 0.24
        cv.drawLine(x, y + 0.1 * u, x + math.sin(a) * 0.32 * u, y - 0.34 * u, borda(0xFF2E8A3A, 0.025 * u))
    for i in range(7):
        a = -0.75 + i * 0.25; r = 0.36 * u + 0.04 * u * (i % 2)
        fx, fy = x + math.sin(a) * r * 0.9, y - math.cos(a) * r - 0.02 * u * math.sin(t * 3 + i)
        cor = [ROSA, 0xFFFFD34D, 0xFFFF7A59, 0xFFB57BFF][i % 4]
        for j in range(5):
            b = j * 2 * math.pi / 5 + t * 0.3
            cv.drawCircle(fx + math.cos(b) * 0.05 * u, fy + math.sin(b) * 0.05 * u, 0.045 * u, pt(cor))
        cv.drawCircle(fx, fy, 0.03 * u, pt(0xFFFFF1A8))
    p = skia.Path(); p.moveTo(x - 0.16 * u, y - 0.12 * u); p.lineTo(x + 0.16 * u, y - 0.12 * u); p.lineTo(x + 0.05 * u, y + 0.2 * u); p.lineTo(x - 0.05 * u, y + 0.2 * u); p.close()
    cv.drawPath(p, pt(0xFFF6EEDC)); cv.drawPath(p, borda(0xFFC9B48A, 0.015 * u))


def vassoura(cv, mao_cima, mao_baixo, u, t=0.0):
    """Cabo passando pelas duas mãos até o chão, com a escova embaixo."""
    (x0, y0), (x1, y1) = mao_cima, mao_baixo
    dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) or 1.0; ux, uy = dx / L, dy / L
    xa, ya = x0 - ux * 0.25 * u, y0 - uy * 0.25 * u; xb, yb = x1 + ux * 0.9 * u, y1 + uy * 0.9 * u
    cv.drawLine(xa, ya, xb, yb, borda(0xFF8A5A2B, 0.06 * u))
    p = skia.Path(); px, py = -uy, ux
    p.moveTo(xb + px * 0.12 * u, yb + py * 0.12 * u); p.lineTo(xb - px * 0.12 * u, yb - py * 0.12 * u)
    p.lineTo(xb - px * 0.22 * u + ux * 0.25 * u, yb - py * 0.22 * u + uy * 0.25 * u); p.lineTo(xb + px * 0.22 * u + ux * 0.25 * u, yb + py * 0.22 * u + uy * 0.25 * u); p.close()
    cv.drawPath(p, pt(0xFFE0B54A)); cv.drawPath(p, borda(0xFF8A6A1E, 0.015 * u))


def notebook(cv, x, y, u, luz=0.0):
    """Notebook aberto no colo (x, y = centro da base)."""
    w = 0.95 * u
    base = [(x - w / 2, y), (x + w / 2, y), (x + w / 2 - 0.05 * u, y + 0.08 * u), (x - w / 2 + 0.05 * u, y + 0.08 * u)]
    quad(cv, base, 0xFF9AA3B2, contorno=0xFF4A5060, w=0.012 * u)
    tela = [(x - w / 2 + 0.03 * u, y - 0.6 * u), (x + w / 2 - 0.03 * u, y - 0.6 * u), (x + w / 2, y), (x - w / 2, y)]
    quad(cv, tela, 0xFF3A4150, contorno=0xFF22262E, w=0.012 * u)
    cv.drawCircle(x, y - 0.3 * u, 0.12 * u, pt(0xFFB9C2D0, 0.6))
    if luz > 0:
        cv.drawCircle(x, y - 0.3 * u, 0.7 * u, pt(0xFF9FD8FF, 0.22 * luz, MaskFilter=_blur(0.3 * u)))


def bilhete(cv, cantos, k_texto=0.0):
    quad(cv, cantos, PAPEL, contorno=0xFFC9B48A, w=2)
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = cantos
    for i in range(4):
        f = 0.25 + i * 0.17; a = (x0 + (x3 - x0) * f, y0 + (y3 - y0) * f); b = (x1 + (x2 - x1) * f, y1 + (y2 - y1) * f)
        m = 0.15 + 0.6 * ((i * 37) % 10) / 10
        cv.drawLine(a[0] + (b[0] - a[0]) * 0.12, a[1] + (b[1] - a[1]) * 0.12, a[0] + (b[0] - a[0]) * (0.2 + m), a[1] + (b[1] - a[1]) * (0.2 + m), borda(TINTA, 2.2, 0.8))


def mala(cv, x, y, w, h, cor, tombada=0.0):
    """Mala de rodinhas em pé (x = centro, y = chão)."""
    cv.save(); cv.translate(x, y); cv.rotate(tombada)
    cv.drawRRect(_rr(-w / 2, -h, w, h, w * 0.12), pt(cor)); cv.drawRRect(_rr(-w / 2, -h, w, h, w * 0.12), borda(0xFF1A1A22, max(2.0, w * 0.03)))
    for i in (1, 2):
        cv.drawLine(-w / 2 + w * 0.33 * i, -h + h * 0.06, -w / 2 + w * 0.33 * i, -h * 0.06, borda(0xFF000000, max(1.5, w * 0.02), 0.25))
    cv.drawRRect(_rr(-w * 0.22, -h - h * 0.12, w * 0.44, h * 0.14, w * 0.05), borda(0xFF2A2A30, max(2.0, w * 0.05)))
    for sx in (-1, 1):
        cv.drawCircle(sx * w * 0.32, 0, w * 0.07, pt(0xFF1A1A22))
    cv.restore()


def placa_mesa(cv, x, y, w, txt="GERENTE"):
    h = w * 0.28
    p = skia.Path(); p.moveTo(x - w / 2, y); p.lineTo(x + w / 2, y); p.lineTo(x + w / 2 - w * 0.04, y - h); p.lineTo(x - w / 2 + w * 0.04, y - h); p.close()
    cv.drawPath(p, pt(0xFF2A2418)); cv.drawPath(p, borda(0xFFD9B35A, max(2.0, w * 0.02)))
    f = skia.Font(ROBOTO, h * 0.62); tw = f.measureText(txt)
    if tw > w * 0.86:
        f = skia.Font(ROBOTO, h * 0.62 * w * 0.86 / tw); tw = f.measureText(txt)
    cv.drawString(txt, x - tw / 2, y - h * 0.28, f, pt(0xFFF2D27A))


def papeis(cv, x, y, u, n, t=0.0, cor=PAPEL):
    """Pilha de papéis (n folhas) com leve bagunça."""
    for i in range(n):
        dx = 0.03 * u * math.sin(i * 2.3 + t * 0.0); yy = y - i * 0.022 * u
        cv.drawRect(skia.Rect.MakeXYWH(x - 0.28 * u + dx, yy - 0.02 * u, 0.56 * u, 0.02 * u), pt(cor))
        cv.drawRect(skia.Rect.MakeXYWH(x - 0.28 * u + dx, yy - 0.02 * u, 0.56 * u, 0.02 * u), borda(0xFFB8AE98, 1.2))


def folha_voando(cv, a, b, f, u, giro=0.0):
    """Folha voando de a até b (f 0→1), em arco."""
    x = a[0] + (b[0] - a[0]) * f; y = a[1] + (b[1] - a[1]) * f - 0.6 * u * math.sin(math.pi * f)
    cv.save(); cv.translate(x, y); cv.rotate(giro + 360 * f)
    cv.drawRect(skia.Rect.MakeXYWH(-0.14 * u, -0.1 * u, 0.28 * u, 0.2 * u), pt(PAPEL)); cv.drawRect(skia.Rect.MakeXYWH(-0.14 * u, -0.1 * u, 0.28 * u, 0.2 * u), borda(0xFFB8AE98, 1.5))
    cv.restore()


# ====================================================================== sinais sobre os personagens
def lampada(cv, x, y, r, k, t):
    if k <= 0:
        return
    s = pop(k); r *= s
    GF.raios(cv, x, y, t, cor=0xFFFFE680, n=12, r0=r * 1.1, r1=r * 2.4, a=0.5 * min(1, k * 2))
    cv.drawCircle(x, y, r * 1.6, pt(0xFFFFF0A0, 0.35, MaskFilter=_blur(r * 0.6)))
    cv.drawCircle(x, y, r, pt(0xFFFFE45C)); cv.drawCircle(x, y, r, borda(ESCURO, r * 0.1))
    cv.drawRect(skia.Rect.MakeXYWH(x - r * 0.45, y + r * 0.85, r * 0.9, r * 0.5), pt(0xFF9AA3B2)); cv.drawRect(skia.Rect.MakeXYWH(x - r * 0.45, y + r * 0.85, r * 0.9, r * 0.5), borda(ESCURO, r * 0.08))
    p = skia.Path(); p.moveTo(x - r * 0.3, y + r * 0.2); p.lineTo(x - r * 0.12, y - r * 0.2); p.lineTo(x, y + r * 0.1); p.lineTo(x + r * 0.12, y - r * 0.2); p.lineTo(x + r * 0.3, y + r * 0.2)
    cv.drawPath(p, borda(0xFFE08A1E, r * 0.08)); cv.drawCircle(x - r * 0.35, y - r * 0.35, r * 0.18, pt(BRANCO, 0.8))


def coracoes(cv, x, y, u, t, k=1.0, n=5, semente=3):
    if k <= 0:
        return
    rng = np.random.default_rng(semente)
    for i in range(n):
        f = (t * 0.6 + i / n) % 1.0; a = k * math.sin(math.pi * f)
        xx = x + rng.uniform(-0.6, 0.6) * u + 0.1 * u * math.sin(t * 3 + i); yy = y - f * 1.2 * u; r = (0.12 + 0.06 * rng.random()) * u
        coracao(cv, xx, yy, r, ROSA, a)


def coracao(cv, x, y, r, cor=ROSA, a=1.0, partido=0.0):
    p = skia.Path(); p.moveTo(x, y + r * 0.9)
    p.cubicTo(x - r * 1.4, y - r * 0.1, x - r * 0.7, y - r * 1.1, x, y - r * 0.4)
    p.cubicTo(x + r * 0.7, y - r * 1.1, x + r * 1.4, y - r * 0.1, x, y + r * 0.9); p.close()
    if partido > 0:
        for sx in (-1, 1):
            cv.save(); cv.translate(sx * r * 0.35 * partido, r * 0.2 * partido); cv.rotate(sx * 12 * partido)
            c = skia.Path(); c.addRect(skia.Rect.MakeLTRB(x - 3 * r if sx < 0 else x, y - 2 * r, x if sx < 0 else x + 3 * r, y + 2 * r))
            cv.save(); cv.clipPath(c, doAntiAlias=True); cv.drawPath(p, pt(cor, a)); cv.drawPath(p, borda(ESCURO, r * 0.12, a)); cv.restore(); cv.restore()
        return
    cv.drawPath(p, pt(cor, a)); cv.drawPath(p, borda(ESCURO, r * 0.12, a)); cv.drawCircle(x - r * 0.45, y - r * 0.35, r * 0.18, pt(BRANCO, 0.7 * a))


def zzz(cv, x, y, u, t, k=1.0):
    for i in range(3):
        f = (t * 0.5 + i / 3) % 1.0; a = k * math.sin(math.pi * f)
        f_ = skia.Font(ROBOTO, (0.25 + 0.25 * f) * u)
        texto_contorno(cv, "Z", x + f * 0.6 * u, y - f * 1.0 * u, f_, BRANCO, w=0.04 * u) if a > 0.05 else None


def vapor_raiva(cv, x, y, u, t, k=1.0):
    if k <= 0:
        return
    for sx in (-1, 1):
        for i in range(4):
            f = (t * 1.4 + i / 4) % 1.0; a = k * (1 - f)
            cv.drawCircle(x + sx * (0.45 + 0.35 * f) * u, y - (0.1 + 0.5 * f) * u, (0.08 + 0.12 * f) * u, pt(0xFFFFFFFF, 0.75 * a, MaskFilter=_blur(0.03 * u)))
    # veia de raiva (símbolo de mangá genérico)
    cx, cy, r = x + 0.32 * u, y - 0.35 * u, 0.1 * u
    for a in range(4):
        ang = a * math.pi / 2 + math.pi / 4; p = skia.Path()
        p.moveTo(cx + math.cos(ang - 0.4) * r * 0.4, cy + math.sin(ang - 0.4) * r * 0.4); p.quadTo(cx + math.cos(ang) * r * 1.4, cy + math.sin(ang) * r * 1.4, cx + math.cos(ang + 0.4) * r * 0.4, cy + math.sin(ang + 0.4) * r * 0.4)
        cv.drawPath(p, borda(VERMELHO, 0.035 * u, k))


def nuvem_chuva(cv, x, y, u, t, k=1.0):
    if k <= 0:
        return
    s = pop(k)
    for dx, dy, r in ((-0.35, 0.0, 0.28), (0.0, -0.12, 0.36), (0.35, 0.0, 0.28), (0.15, 0.08, 0.26), (-0.15, 0.08, 0.26)):
        cv.drawCircle(x + dx * u * s, y + dy * u * s, r * u * s, pt(0xFF6A7080))
    cv.drawCircle(x, y - 0.05 * u, 0.5 * u * s, pt(0xFF3A3F4A, 0.25, MaskFilter=_blur(0.15 * u)))
    for i in range(9):
        f = (t * 2.2 + i * 0.37) % 1.0; xx = x + (-0.5 + i / 8) * 0.9 * u; yy = y + 0.25 * u + f * 1.3 * u
        cv.drawLine(xx, yy, xx - 0.03 * u, yy + 0.14 * u, borda(0xFF8FB8E8, 0.025 * u, k * (1 - f * 0.6)))


def icone(cv, x, y, r, tipo, k):
    """Ícone redondo que salta (pasta = trabalha, vassoura = ajuda em casa, coração = atenção, crachá, casa, família)."""
    if k <= 0:
        return
    s = pop(k); r *= s
    cv.drawCircle(x, y + r * 0.08, r, pt(0xFF000000, 0.35, MaskFilter=_blur(r * 0.12)))
    cv.drawCircle(x, y, r, pt(BRANCO)); cv.drawCircle(x, y, r, borda(ESCURO, r * 0.09))
    if tipo == "pasta":
        cv.drawRRect(_rr(x - r * 0.55, y - r * 0.3, r * 1.1, r * 0.75, r * 0.1), pt(0xFF8A5A2B))
        cv.drawRRect(_rr(x - r * 0.2, y - r * 0.48, r * 0.4, r * 0.22, r * 0.06), borda(0xFF5A3A1A, r * 0.08))
        cv.drawLine(x - r * 0.55, y, x + r * 0.55, y, borda(0xFF5A3A1A, r * 0.06))
    elif tipo == "vassoura":
        vassoura(cv, (x + r * 0.35, y - r * 0.6), (x + r * 0.05, y - r * 0.1), r * 0.55)
    elif tipo == "coracao":
        coracao(cv, x, y + r * 0.05, r * 0.45)
    elif tipo == "cracha":
        cv.drawRRect(_rr(x - r * 0.4, y - r * 0.5, r * 0.8, r * 1.0, r * 0.1), pt(0xFF2F6DB0))
        cv.drawCircle(x, y - r * 0.15, r * 0.18, pt(0xFFF0B07A)); cv.drawRect(skia.Rect.MakeXYWH(x - r * 0.25, y + r * 0.15, r * 0.5, r * 0.08), pt(BRANCO))
    elif tipo == "casa":
        p = skia.Path(); p.moveTo(x - r * 0.6, y - r * 0.05); p.lineTo(x, y - r * 0.6); p.lineTo(x + r * 0.6, y - r * 0.05); p.close()
        cv.drawPath(p, pt(0xFFC2643A)); cv.drawRect(skia.Rect.MakeXYWH(x - r * 0.42, y - r * 0.05, r * 0.84, r * 0.55), pt(0xFF5F8A4C))
    elif tipo == "ok":
        p = skia.Path(); p.moveTo(x - r * 0.45, y); p.lineTo(x - r * 0.1, y + r * 0.35); p.lineTo(x + r * 0.5, y - r * 0.35)
        cv.drawPath(p, borda(VERDE, r * 0.2))
    elif tipo == "x":
        cv.drawLine(x - r * 0.4, y - r * 0.4, x + r * 0.4, y + r * 0.4, borda(VERMELHO, r * 0.2)); cv.drawLine(x + r * 0.4, y - r * 0.4, x - r * 0.4, y + r * 0.4, borda(VERMELHO, r * 0.2))


def risco(cv, x, y, r, k):
    """X vermelho por cima de um ícone (perdeu)."""
    if k <= 0:
        return
    L = r * 0.9 * min(1, k * 2)
    cv.drawLine(x - L, y - L, x + L, y + L, borda(VERMELHO, r * 0.22))
    if k > 0.5:
        L2 = r * 0.9 * min(1, (k - 0.5) * 2); cv.drawLine(x + r * 0.9, y - r * 0.9, x + r * 0.9 - 2 * L2, y - r * 0.9 + 2 * L2, borda(VERMELHO, r * 0.22))


def igual(cv, x, y, tam, k):
    if k <= 0:
        return
    s = pop(k)
    for dy in (-0.22, 0.22):
        r = skia.Rect.MakeXYWH(x - tam * 0.5 * s, y + dy * tam * s - tam * 0.09 * s, tam * s, tam * 0.18 * s)
        cv.drawRRect(skia.RRect.MakeRectXY(r, tam * 0.06, tam * 0.06), pt(AMARELO)); cv.drawRRect(skia.RRect.MakeRectXY(r, tam * 0.06, tam * 0.06), borda(ESCURO, tam * 0.04))


def ondas_voz(cv, x, y, u, t, k=1.0, lado=1):
    if k <= 0:
        return
    for i in range(3):
        f = (t * 1.6 + i / 3) % 1.0; r = (0.25 + 0.7 * f) * u
        p = skia.Path(); p.addArc(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), -40 if lado > 0 else 140, 80)
        cv.drawPath(p, borda(CIANO, 0.06 * u, k * (1 - f)))


def lista(cv, x, y, linhas, k, titulo="ROTINA", larg=520):
    """Cartão com uma lista que vai sendo marcada (k 0→1 revela as linhas)."""
    if k <= 0:
        return
    s = pop(min(1, k * 3)); n = len(linhas); h = (130 + 92 * n) * s; w = larg * s
    cv.drawRRect(_rr(x - w / 2 + 8, y + 12, w, h, 26 * s), pt(0xFF000000, 0.3, MaskFilter=_blur(14)))
    cv.drawRRect(_rr(x - w / 2, y, w, h, 26 * s), pt(PAPEL)); cv.drawRRect(_rr(x - w / 2, y, w, h, 26 * s), borda(ESCURO, 6 * s))
    f = skia.Font(ROBOTO, 64 * s); tw = f.measureText(titulo); cv.drawString(titulo, x - tw / 2, y + 82 * s, f, pt(TINTA))
    f2 = skia.Font(NUNITO, 50 * s)
    for i, ln in enumerate(linhas):
        ki = min(1.0, max(0.0, k * (n + 1) - (i + 0.6)))
        if ki <= 0:
            continue
        yy = y + (150 + 92 * i) * s
        cv.drawString(ln, x - w / 2 + 90 * s, yy + 18 * s, f2, pt(ESCURO, ki))
        icone(cv, x - w / 2 + 50 * s, yy, 26 * s, "ok", ki)


def grafico_subindo(cv, cantos, k, t):
    """Quadro na parede com o gráfico subindo (cantos: se, sd, id, ie projetados)."""
    quad(cv, cantos, 0xFFF6F3EC, contorno=0xFF3A3A40, w=4)
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = cantos

    def em(u, v):
        a = (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u); b = (x3 + (x2 - x3) * u, y3 + (y2 - y3) * u)
        return a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v
    pts = [(0.1, 0.85), (0.3, 0.7), (0.45, 0.75), (0.62, 0.48), (0.78, 0.4), (0.9, 0.15)]
    n = min(len(pts), max(2, int(len(pts) * min(1.0, k) + 1)))
    p = skia.Path(); p.moveTo(*em(*pts[0]))
    for q in pts[1:n]:
        p.lineTo(*em(*q))
    cv.drawPath(p, borda(VERDE, 8)); bx, by = em(*pts[n - 1])
    if k >= 1.0:
        cv.drawCircle(bx, by, 12, pt(VERDE))
        a = skia.Path(); a.moveTo(bx - 18, by + 6); a.lineTo(bx + 6, by - 18); a.lineTo(bx + 10, by + 10); a.close(); cv.drawPath(a, pt(VERDE))
    for i in range(1, 4):
        cv.drawLine(*em(0.08, 0.25 * i), *em(0.95, 0.25 * i), borda(0xFFBDB8AE, 1.5))


def confete(cv, t, k, semente=4):
    if k <= 0:
        return
    rng = np.random.default_rng(semente)
    for i in range(90):
        x = rng.uniform(0, OW) + 40 * math.sin(t * 2 + i); y = (rng.uniform(-OH, 0) + t * rng.uniform(500, 900)) % (OH * 1.1) - 60
        cor = [AMARELO, ROSA, CIANO, VERDE, 0xFFB57BFF][i % 5]
        cv.save(); cv.translate(x, y); cv.rotate(t * 300 * rng.uniform(-1, 1) + i * 30)
        cv.drawRect(skia.Rect.MakeXYWH(-9, -5, 18, 10), pt(cor, k)); cv.restore()


def estrelas(cv, x, y, u, t, k=1.0):
    for i in range(5):
        a = t * 1.5 + i * 2 * math.pi / 5; r = 0.8 * u
        if k > 0:
            GF.centro(cv, "★", x + math.cos(a) * r, y + math.sin(a) * r * 0.35, 0.35 * u * pop(k), AMARELO)


def balao_pensamento(cv, x, y, w, h, k, desenho=None):
    """Balão de pensamento (nuvem) acima da cabeça, com um desenho dentro."""
    if k <= 0:
        return
    s = pop(k)
    for i, (dx, dy, r) in enumerate(((0.0, 0.0, 0.05), (0.05, -0.08, 0.08))):
        cv.drawCircle(x + dx * w, y + dy * h, r * w * s, pt(BRANCO)); cv.drawCircle(x + dx * w, y + dy * h, r * w * s, borda(ESCURO, 4))
    cx, cy = x + 0.25 * w, y - 0.55 * h
    rr = _rr(cx - w / 2 * s, cy - h / 2 * s, w * s, h * s, h * 0.45 * s)
    cv.drawRRect(rr, pt(BRANCO)); cv.drawRRect(rr, borda(ESCURO, 5))
    if desenho:
        cv.save(); cv.clipRRect(rr, doAntiAlias=True); desenho(cv, cx, cy, w * s, h * s); cv.restore()


# ====================================================================== tela do videogame (2D próprio, sem marca)
def tv_jogo(t, W=960, H=540):
    s = skia.Surface(W, H); cv = s.getCanvas()
    g = skia.GradientShader.MakeLinear([(0, 0), (0, H * 0.5)], [0xFF3A2A6A, 0xFFFF8A5A]); cv.drawRect(skia.Rect.MakeWH(W, H * 0.5), skia.Paint(Shader=g))
    cv.drawRect(skia.Rect.MakeXYWH(0, H * 0.5, W, H * 0.5), pt(0xFF2E7A3A))
    p = skia.Path(); p.moveTo(W * 0.44, H * 0.5); p.lineTo(W * 0.56, H * 0.5); p.lineTo(W * 0.95, H); p.lineTo(W * 0.05, H); p.close(); cv.drawPath(p, pt(0xFF3A3A44))
    for i in range(6):
        f = ((t * 1.8 + i / 6) % 1.0) ** 2; y = H * 0.5 + f * H * 0.5; w = 6 + 30 * f
        cv.drawRect(skia.Rect.MakeXYWH(W / 2 - w / 2, y, w, 10 + 40 * f), pt(0xFFF2F2F2))
    for i in range(5):     # prédios no horizonte
        cv.drawRect(skia.Rect.MakeXYWH(i * W / 5 + 20, H * 0.5 - 40 - 25 * (i % 3), W / 6, 40 + 25 * (i % 3)), pt(0xFF241A40))
    GF.carro_jogador(cv, W / 2 + 60 * math.sin(t * 1.3), H * 0.86, 260, t)
    f = skia.Font(ROBOTO, 40); cv.drawString(f"{int(150 + 30 * math.sin(t))} km/h", 30, 60, f, pt(AMARELO))
    return GF.snap(s)


# ====================================================================== inserts de tela cheia
def _janela_navegador(cv, x, y, w, h):
    cv.drawRRect(_rr(x + 10, y + 16, w, h, 30), pt(0xFF000000, 0.35, MaskFilter=_blur(18)))
    cv.drawRRect(_rr(x, y, w, h, 30), pt(0xFFF4F6FA)); cv.drawRRect(_rr(x, y, w, 90, 30), pt(0xFFDCE1EA))
    cv.drawRect(skia.Rect.MakeXYWH(x, y + 60, w, 30), pt(0xFFDCE1EA))
    for i, cor in enumerate((0xFFFF5F57, 0xFFFFBD2E, 0xFF28C840)):
        cv.drawCircle(x + 42 + i * 40, y + 45, 13, pt(cor))
    cv.drawRRect(_rr(x + 170, y + 22, w - 210, 46, 23), pt(BRANCO))


def silhueta_pessoa(cv, x, y, h, cor):
    cv.drawCircle(x, y - h * 0.86, h * 0.13, pt(cor))
    p = skia.Path(); p.moveTo(x - h * 0.2, y - h * 0.68); p.quadTo(x, y - h * 0.74, x + h * 0.2, y - h * 0.68)
    p.lineTo(x + h * 0.16, y - h * 0.32); p.lineTo(x + h * 0.12, y); p.lineTo(x - h * 0.12, y); p.lineTo(x - h * 0.16, y - h * 0.32); p.close()
    cv.drawPath(p, pt(cor))


def insert_site(t, k):
    """'uma empresa na internet que prometia criar cópias humanas perfeitas': o anúncio (sem nome de empresa)."""
    s = skia.Surface(OW, OH); cv = s.getCanvas(); GF.fundo_insert(cv, t, 0xFF0E1A30, 0xFF16345A)
    x, y, w, h = 70, 170, OW - 140, 1170; _janela_navegador(cv, x, y, w, h)
    e = pop(min(1, k * 3))
    centro(cv, "CÓPIAS HUMANAS", OW / 2, y + 220, 104 * e, CIANO); centro(cv, "PERFEITAS!", OW / 2, y + 340, 120 * e, AMARELO)
    kk = min(1.0, max(0.0, (k - 0.15) * 2.5))
    for sx in (-1, 1):
        silhueta_pessoa(cv, OW / 2 + sx * 190, y + 790, 380 * pop(kk) if kk > 0 else 0.1, 0xFF2F6DB0)
    if kk > 0:
        igual(cv, OW / 2, y + 610, 110, kk)
    itens = ["MESMA APARÊNCIA", "MESMA VOZ", "ENTREGA EM 3 DIAS"]
    f = skia.Font(NUNITO, 52)
    for i, it in enumerate(itens):
        ki = min(1.0, max(0.0, (k - 0.35 - i * 0.12) * 4))
        if ki > 0:
            icone(cv, x + 130, y + 860 + i * 74, 28, "ok", ki); cv.drawString(it, x + 180, y + 878 + i * 74, f, pt(ESCURO, ki))
    if k > 0.8:          # carimbo "PERFEITAS" pulsando
        b = 1 + 0.04 * math.sin(t * 10)
        cv.drawRRect(_rr(OW / 2 - 230 * b, y + h - 115, 460 * b, 90, 45), pt(VERDE)); centro(cv, "QUERO O MEU", OW / 2, y + h - 50, 58, BRANCO)
    return GF.snap(s)


def insert_pagar(t, k):
    """'Pagou uma fortuna': o valor sobe, o dedo aperta PAGAR e as notas voam."""
    s = skia.Surface(OW, OH); cv = s.getCanvas(); GF.fundo_insert(cv, t, 0xFF0E1A30, 0xFF2A1A40)
    x, y, w, h = 90, 420, OW - 180, 980; ap = k > 0.55
    if k > 0.55:
        rng = np.random.default_rng(2)
        for i in range(26):
            f = min(1.0, (k - 0.55) * 2.2 + rng.uniform(0, 0.3)); xx = OW / 2 + rng.choice([-1, 1]) * rng.uniform(380, 560) + rng.uniform(-60, 60) * f; yy = -100 + (OH + 200) * ((f + rng.uniform(0, 1)) % 1.0)
            cv.save(); cv.translate(xx, yy); cv.rotate(rng.uniform(-60, 60) + t * 120 * rng.uniform(-1, 1))
            cv.drawRRect(_rr(-70, -34, 140, 68, 8), pt(0xFF7AC27A)); cv.drawRRect(_rr(-70, -34, 140, 68, 8), borda(0xFF2E6A2E, 4)); cv.drawCircle(0, 0, 18, borda(0xFF2E6A2E, 4))
            cv.restore()
    _janela_navegador(cv, x, y, w, h)
    centro(cv, "TOTAL", OW / 2, y + 230, 80, ESCURO)
    v = int(500000 * ease(min(1, k * 1.6)))
    txt = "R$ " + f"{v:,}".replace(",", ".") + ",00"
    centro(cv, txt, OW / 2, y + 420, 120, VERMELHO)
    ap = k > 0.55
    bb = 0.94 if ap and k < 0.65 else 1.0
    cv.drawRRect(_rr(OW / 2 - 260 * bb, y + 600, 520 * bb, 140 * bb, 70), pt(VERDE if not ap else 0xFF2A9A52))
    centro(cv, "PAGAR", OW / 2, y + 700, 90 * bb, BRANCO)
    # dedo
    dx = OW / 2 + 140; dy = y + 760 + (0 if ap else 120 * (1 - min(1, k * 1.8)))
    cv.drawRRect(_rr(dx - 40, dy - 10, 80, 260, 40), pt(0xFFF0B07A)); cv.drawRRect(_rr(dx - 40, dy - 10, 80, 260, 40), borda(0xFFC98A58, 5))
    return GF.snap(s)


def insert_louca(t, k):
    """'Ele lavava a louça': a pia de cima, as mãos (manga azul do uniforme) esfregando o prato; espuma e brilho."""
    s = skia.Surface(OW, OH); cv = s.getCanvas()
    cv.drawRect(skia.Rect.MakeWH(OW, OH), pt(0xFFDCE6EC))
    for i in range(12):
        cv.drawLine(0, i * 170, OW, i * 170, borda(0xFFC4D2DA, 3))
        cv.drawLine((i % 2) * 85 + i * 0, 0, (i % 2) * 85, 0, borda(0xFFC4D2DA, 3))
    cv.drawRRect(_rr(90, 520, OW - 180, 980, 60), pt(0xFFA8B4BE)); cv.drawRRect(_rr(130, 560, OW - 260, 900, 50), pt(0xFF7E8C98))
    cv.drawCircle(OW / 2, 1040, 360, pt(0xFFF8F8F4)); cv.drawCircle(OW / 2, 1040, 360, borda(0xFFCFCFC8, 8)); cv.drawCircle(OW / 2, 1040, 240, borda(0xFFE2E2DA, 5))
    limpo = min(1.0, k * 1.3)
    if limpo < 1:
        rng = np.random.default_rng(9)
        for i in range(14):
            a = rng.uniform(0, 2 * math.pi); d = rng.uniform(40, 300)
            cv.drawCircle(OW / 2 + math.cos(a) * d, 1040 + math.sin(a) * d, rng.uniform(14, 30), pt(0xFF9A7A4A, 0.7 * (1 - limpo)))
    for i in range(30):    # espuma
        a = i * 0.7 + t; d = 120 + 140 * ((i * 53) % 10) / 10
        cv.drawCircle(OW / 2 + math.cos(a) * d, 1040 + math.sin(a) * d * 0.8, 22 + 10 * math.sin(t * 3 + i), pt(BRANCO, 0.85))
        cv.drawCircle(OW / 2 + math.cos(a) * d, 1040 + math.sin(a) * d * 0.8, 22 + 10 * math.sin(t * 3 + i), borda(0xFFC9DCEA, 2))
    ex = OW / 2 + 150 * math.sin(t * 9); ey = 1000 + 60 * math.cos(t * 9)
    cv.drawRRect(_rr(ex - 120, ey - 60, 240, 120, 30), pt(0xFFFFD34D)); cv.drawRRect(_rr(ex - 120, ey - 20, 240, 80, 24), pt(0xFF3BB04A))
    for sx, mx, my in ((1, ex + 40, ey + 40), (-1, OW / 2 - 330, 1100)):
        cv.drawLine(mx, my, mx + sx * 420, my + 620, borda(0xFF2F6DB0, 150)); cv.drawCircle(mx, my, 95, pt(0xFFF0B07A))
    if limpo >= 1:
        GF.brilhos(cv, OW / 2, 1040, 330, t, n=10, forca=1.0)
    return GF.snap(s)


BILHETE = ["José, obrigado por tudo.", "A partir de hoje,", "vou ficar com", "seu emprego,", "sua casa", "e sua esposa."]


def insert_bilhete(t, ks):
    """O bilhete, escrito à mão (fonte arredondada), cada linha aparecendo quando é lida (ks = k de cada linha)."""
    s = skia.Surface(OW, OH); cv = s.getCanvas()
    cv.drawRect(skia.Rect.MakeWH(OW, OH), pt(0xFF7D5233))
    for i in range(9):
        cv.drawLine(0, 120 + i * 230, OW, 80 + i * 230, borda(0xFF6F4A2E, 6))
    cv.save(); cv.translate(OW / 2, OH * 0.48); cv.rotate(-3 + 0.5 * math.sin(t * 0.8))
    w, h = 880, 1180
    cv.drawRect(skia.Rect.MakeXYWH(-w / 2 + 14, -h / 2 + 20, w, h), pt(0xFF000000, 0.35, MaskFilter=_blur(20)))
    cv.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt(PAPEL))
    for i in range(12):
        cv.drawLine(-w / 2 + 40, -h / 2 + 170 + i * 85, w / 2 - 40, -h / 2 + 170 + i * 85, borda(0xFFBFD3E6, 3))
    cv.drawLine(-w / 2 + 110, -h / 2, -w / 2 + 110, h / 2, borda(0xFFF0A0A0, 3))
    f = skia.Font(NUNITO, 60)
    for i, (ln, k) in enumerate(zip(BILHETE, ks)):
        if k <= 0:
            continue
        n = max(1, int(len(ln) * min(1.0, k)))
        cor = VERMELHO if ln.startswith(("seu emprego", "sua casa", "e sua esposa")) and k >= 1 else TINTA
        cv.drawString(ln[:n], -w / 2 + 140, -h / 2 + 150 + (i + 0.6) * 150, f, pt(cor))
    if ks and ks[-1] >= 1:
        f2 = skia.Font(NUNITO, 60); cv.drawString("— o clone :)", w / 2 - 380, h / 2 - 90, f2, pt(TINTA))
    cv.restore()
    return GF.snap(s)


def cartela_final(t, k):
    s = skia.Surface(OW, OH); cv = s.getCanvas(); GF.fundo_insert(cv, t)
    e = pop(min(1, k * 2.0))
    for i, (ln, cor) in enumerate((("COMENTA AÍ:", AMARELO), ("VOCÊ CRIARIA", BRANCO), ("UM CLONE?", BRANCO))):
        centro(cv, ln, OW / 2, OH * 0.27 + i * 150, 118 * e, cor)
    for sx in (-1, 1):
        silhueta_pessoa(cv, OW / 2 + sx * 170, OH * 0.70, 520 * e, 0xFF5F8A4C if sx < 0 else 0xFF2F6DB0)
    igual(cv, OW / 2, OH * 0.56, 110, min(1.0, k * 2))
    if k > 0.25:
        e2 = pop((k - 0.25) * 2.5); centro(cv, "SEGUE AÍ!", OW / 2, OH * 0.80, 140 * e2, BRANCO)
        f = skia.Font(ROBOTO, 64 * e2); w1, w2, esp = f.measureText("MODO"), f.measureText("CURIOSO"), f.measureText(" ")
        x = OW / 2 - (w1 + esp + w2) / 2; y = OH * 0.86
        texto_contorno(cv, "MODO", x, y, f, BRANCO, w=8); texto_contorno(cv, "CURIOSO", x + w1 + esp, y, f, AMARELO, w=8)
    return GF.snap(s)


def cartela_dias(t, k, numero="3", linha="DIAS DEPOIS"):
    s = skia.Surface(OW, OH); cv = s.getCanvas(); GF.fundo_insert(cv, t, 0xFF102030, 0xFF2A3A5A)
    GF.cartela_tempo(cv, numero, linha, k, y=0.45)
    return GF.snap(s)
