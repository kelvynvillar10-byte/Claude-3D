#!/usr/bin/env python3
"""EP10 "a cidade dividida por um muro": grafismo 2D próprio.
- Objetos na mão: as duas cenouras (com a ponta afiada).
- Sinais: placa de proibido, crachá de autorização, gotas de suor, relógio girando, ícones riscados (cidade rica, mansão,
  carro de luxo), brilhos e raios dourados, a silhueta no sofá e a interrogação grande.
- Inserts de tela cheia: a cidade imaginada (balão de sonho), as cenouras sendo afiadas, o segredo ("?") e a cartela final.
Nada de marca de terceiros. Marca do canal só em "MODO CURIOSO" (ID-004).
"""
import math, sys
from pathlib import Path
import numpy as np, skia

RAIZ = Path(__file__).resolve().parents[3]
for sub in ("ep02_presente_videogame", "ep08_clone", "ep09_dias_de_vida"):
    sys.path.insert(0, str(RAIZ / "producoes" / sub / "codigo"))
import graficos_ep02 as GF                                       # noqa: E402
import graficos_ep08 as G8                                       # noqa: E402
import graficos_ep09 as G9                                       # noqa: E402
from graficos_ep02 import pt, borda, pop, ease, centro, texto_contorno, ROBOTO, NUNITO, AMARELO, BRANCO, ESCURO, OW, OH   # noqa: E402,F401
from graficos_ep08 import _blur, _rr, silhueta_pessoa, igual, VERDE, VERMELHO   # noqa: E402,F401

OURO = 0xFFE8B84A; OURO_ESC = 0xFF9A6A1E; OURO_CLARO = 0xFFFFE3A0
LARANJA = 0xFFF08A24; LARANJA_ESC = 0xFFB85A10; FOLHA = 0xFF4CAF50; FOLHA_ESC = 0xFF2E7D32


def _cl(x):
    return min(1.0, max(0.0, x))


# ====================================================================== objetos
def cenoura(cv, x, y, u, ang=0.0, ponta=1.0, comp=0.8):
    """Cenoura com a ponta para cima (ang em graus, 0 = ponta para cima); x, y = onde a mão segura (terço de baixo).
    ponta: 0 = rombuda, 1 = afiada (lascas claras na ponta)."""
    cv.save(); cv.translate(x, y); cv.rotate(ang)
    L = comp * u; w = 0.075 * u
    base = 0.32 * L                     # quanto fica abaixo da mão (as folhas)
    p = skia.Path(); tip = -L + base
    tipw = w * (0.35 * (1 - ponta))
    p.moveTo(-w, base); p.quadTo(-w * 1.05, base * 0.2, -tipw - w * 0.15, tip * 0.75); p.lineTo(-tipw, tip); p.lineTo(tipw, tip)
    p.lineTo(tipw + w * 0.15, tip * 0.75); p.quadTo(w * 1.05, base * 0.2, w, base); p.close()
    cv.drawPath(p, pt(LARANJA)); cv.drawPath(p, borda(LARANJA_ESC, 0.012 * u))
    for i in range(4):                   # anéis da casca
        yy = base - (i + 1) * (base - tip * 0.7) / 5
        cv.drawLine(-w * 0.8, yy, -w * 0.2, yy + 0.01 * u, borda(LARANJA_ESC, 0.008 * u, 0.7))
    if ponta > 0.3:                      # a ponta afiada: madeira clara (como lápis apontado)
        q = skia.Path(); q.moveTo(-w * 0.45, tip * 0.78); q.lineTo(0, tip); q.lineTo(w * 0.45, tip * 0.78); q.close()
        cv.drawPath(q, pt(0xFFFFC98A, ponta))
    for i, (dx, a) in enumerate(((-0.4, -25), (0.0, 0), (0.4, 25))):   # folhas
        cv.save(); cv.translate(dx * w, base); cv.rotate(180 + a)
        f = skia.Path(); f.moveTo(0, 0); f.quadTo(-0.03 * u, -0.08 * u, 0, -0.14 * u); f.quadTo(0.03 * u, -0.08 * u, 0, 0)
        cv.drawPath(f, pt(FOLHA if i != 1 else FOLHA_ESC)); cv.restore()
    cv.restore()


def suor(cv, x, y, u, t, k=1.0):
    """Gotas de suor saltando da testa (x, y = centro da cabeça; u = px por cabeça)."""
    if k <= 0:
        return
    for i, (dx, fase) in enumerate(((-0.55, 0.0), (0.6, 0.45), (0.45, 0.8))):
        f = (t * 1.6 + fase) % 1.0
        xx = x + dx * u * (1 + 0.4 * f); yy = y - 0.35 * u + 0.5 * u * f * f; r = 0.07 * u * (1 - 0.3 * f)
        p = skia.Path(); p.moveTo(xx, yy - 1.8 * r); p.quadTo(xx + r * 1.2, yy, xx, yy + r); p.quadTo(xx - r * 1.2, yy, xx, yy - 1.8 * r)
        cv.drawPath(p, pt(0xFFAEE4FF, k * (1 - f))); cv.drawPath(p, borda(0xFF3A8DC0, 0.012 * u, k * (1 - f)))


def proibido(cv, x, y, r, k, t=0.0):
    """Placa redonda de proibido sobre uma pessoa atravessando (pop com batida)."""
    if k <= 0:
        return
    s = pop(k) * (1 + 0.03 * math.sin(t * 10)); r *= s
    cv.drawCircle(x, y, r * 1.08, pt(0xFF000000, 0.35, MaskFilter=_blur(r * 0.08)))
    cv.drawCircle(x, y, r, pt(BRANCO))
    silhueta_pessoa(cv, x, y + r * 0.72, r * 1.35, ESCURO)
    cv.drawCircle(x, y, r * 0.88, borda(0xFFE53B3B, r * 0.2))
    a = math.radians(45); cv.drawLine(x - math.cos(a) * r * 0.82, y - math.sin(a) * r * 0.82, x + math.cos(a) * r * 0.82, y + math.sin(a) * r * 0.82, borda(0xFFE53B3B, r * 0.2))


def cracha(cv, x, y, u, k, t=0.0):
    """Crachá verde com o visto ("AUTORIZADO") balançando no cordão."""
    if k <= 0:
        return
    s = pop(k); w, h = 2.3 * u * s, 1.3 * u * s
    cv.save(); cv.translate(x, y); cv.rotate(4 * math.sin(t * 3.0))
    cv.drawRRect(_rr(-w / 2, -h / 2, w, h, 0.15 * u * s), pt(BRANCO)); cv.drawRRect(_rr(-w / 2, -h / 2, w, h, 0.15 * u * s), borda(ESCURO, 0.06 * u * s))
    cv.drawRRect(_rr(-w / 2, -h / 2, w, 0.38 * h, 0.15 * u * s), pt(VERDE))
    p = skia.Path(); c = -0.62 * w / 2
    p.moveTo(c - 0.22 * u * s, 0.1 * h); p.lineTo(c - 0.05 * u * s, 0.28 * h); p.lineTo(c + 0.3 * u * s, -0.05 * h)
    cv.drawPath(p, borda(VERDE, 0.11 * u * s))
    f = skia.Font(ROBOTO, 0.27 * u * s); tw = f.measureText("AUTORIZADO"); f = skia.Font(ROBOTO, 0.27 * u * s * min(1.0, 0.5 * w / max(1.0, tw)))
    tw = f.measureText("AUTORIZADO")
    cv.drawString("AUTORIZADO", -0.06 * w + (0.52 * w - tw) / 2, 0.2 * h, f, pt(ESCURO))
    cv.restore()


def relogio_rapido(cv, x, y, r, t, k=1.0):
    """Relógio de ponteiros girando depressa (o tempo passando)."""
    if k <= 0:
        return
    s = pop(k); r *= s
    cv.drawCircle(x, y, r * 1.06, pt(0xFF000000, 0.3, MaskFilter=_blur(r * 0.1)))
    cv.drawCircle(x, y, r, pt(BRANCO)); cv.drawCircle(x, y, r, borda(ESCURO, r * 0.1))
    for i in range(12):
        a = i * math.pi / 6; cv.drawLine(x + math.cos(a) * r * 0.78, y + math.sin(a) * r * 0.78, x + math.cos(a) * r * 0.88, y + math.sin(a) * r * 0.88, borda(ESCURO, r * 0.05))
    am = t * 9.0; ah = t * 0.75
    cv.drawLine(x, y, x + math.sin(ah) * r * 0.45, y - math.cos(ah) * r * 0.45, borda(ESCURO, r * 0.1))
    cv.drawLine(x, y, x + math.sin(am) * r * 0.72, y - math.cos(am) * r * 0.72, borda(0xFFE53B3B, r * 0.06))
    cv.drawCircle(x, y, r * 0.07, pt(ESCURO))


def icone_cidade(cv, x, y, s, cor=OURO):
    for dx, h, w in ((-0.55, 0.9, 0.3), (-0.2, 1.4, 0.34), (0.2, 1.1, 0.32), (0.55, 0.75, 0.28)):
        cv.drawRect(skia.Rect.MakeXYWH(x + (dx - w / 2) * s, y - h * s, w * s, h * s), pt(cor))
        for j in range(int(h * 5)):
            cv.drawRect(skia.Rect.MakeXYWH(x + (dx - w / 4) * s, y - h * s + (0.1 + j * 0.18) * s, w * s / 2, 0.07 * s), pt(0xFFFFF6D8, 0.8))


def icone_mansao(cv, x, y, s, cor=OURO):
    cv.drawRect(skia.Rect.MakeXYWH(x - 0.75 * s, y - 0.75 * s, 1.5 * s, 0.75 * s), pt(BRANCO))
    p = skia.Path(); p.moveTo(x - 0.85 * s, y - 0.75 * s); p.lineTo(x, y - 1.2 * s); p.lineTo(x + 0.85 * s, y - 0.75 * s); p.close(); cv.drawPath(p, pt(cor))
    for i in range(5):
        cv.drawRect(skia.Rect.MakeXYWH(x + (-0.6 + i * 0.28) * s, y - 0.7 * s, 0.09 * s, 0.7 * s), pt(0xFFE6DCCB))
    cv.drawRect(skia.Rect.MakeXYWH(x - 0.12 * s, y - 0.42 * s, 0.24 * s, 0.42 * s), pt(cor))


def icone_carro(cv, x, y, s, cor=0xFFE53B3B):
    p = skia.Path(); p.moveTo(x - 0.95 * s, y - 0.18 * s); p.lineTo(x - 0.9 * s, y - 0.42 * s); p.lineTo(x - 0.35 * s, y - 0.5 * s)
    p.lineTo(x - 0.1 * s, y - 0.78 * s); p.lineTo(x + 0.4 * s, y - 0.78 * s); p.lineTo(x + 0.7 * s, y - 0.5 * s); p.lineTo(x + 0.95 * s, y - 0.4 * s); p.lineTo(x + 0.95 * s, y - 0.18 * s); p.close()
    cv.drawPath(p, pt(cor)); cv.drawPath(p, borda(ESCURO, 0.05 * s))
    q = skia.Path(); q.moveTo(x - 0.02 * s, y - 0.72 * s); q.lineTo(x + 0.36 * s, y - 0.72 * s); q.lineTo(x + 0.58 * s, y - 0.5 * s); q.lineTo(x - 0.2 * s, y - 0.5 * s); q.close()
    cv.drawPath(q, pt(0xFFBFE6FF))
    for dx in (-0.55, 0.55):
        cv.drawCircle(x + dx * s, y - 0.18 * s, 0.2 * s, pt(ESCURO)); cv.drawCircle(x + dx * s, y - 0.18 * s, 0.09 * s, pt(0xFFC9CED6))


def icone_riscado(cv, x, y, s, tipo, k, kx):
    """Ícone num disco branco; kx = o X vermelho riscando por cima."""
    if k <= 0:
        return
    e = pop(k); r = 1.25 * s * e
    cv.drawCircle(x, y, r * 1.05, pt(0xFF000000, 0.35, MaskFilter=_blur(r * 0.1)))
    cv.drawCircle(x, y, r, pt(0xFF203050)); cv.drawCircle(x, y, r, borda(BRANCO, 0.08 * s * e))
    {"cidade": icone_cidade, "mansao": icone_mansao, "carro": icone_carro}[tipo](cv, x, y + 0.55 * s * e, 0.75 * s * e)
    if kx > 0:
        a = _cl(kx * 2); b = _cl(kx * 2 - 1); d = 0.75 * r
        cv.drawLine(x - d, y - d, x - d + 2 * d * a, y - d + 2 * d * a, borda(0xFFE53B3B, 0.22 * s))
        if b > 0:
            cv.drawLine(x + d, y - d, x + d - 2 * d * b, y - d + 2 * d * b, borda(0xFFE53B3B, 0.22 * s))


def brilhos_ouro(cv, cx, cy, raio, t, k=1.0, n=12, semente=7):
    if k <= 0:
        return
    rng = np.random.default_rng(semente)
    for i in range(n):
        a = rng.uniform(0, 2 * math.pi); d = rng.uniform(0.2, 1.0) * raio; fase = rng.uniform(0, 1)
        f = 0.5 + 0.5 * math.sin(t * 5 + fase * 6.28); tam = (8 + 22 * f) * k * rng.uniform(0.6, 1.3)
        x, y = cx + math.cos(a) * d, cy + math.sin(a) * d * 0.7
        p = skia.Path(); p.moveTo(x, y - tam); p.quadTo(x, y, x + tam, y); p.quadTo(x, y, x, y + tam); p.quadTo(x, y, x - tam, y); p.quadTo(x, y, x, y - tam)
        cv.drawPath(p, pt(0xFFFFF4C8, 0.9 * k * f)); cv.drawCircle(x, y, tam * 0.9, pt(0xFFFFE08A, 0.25 * k * f, MaskFilter=_blur(tam * 0.6)))


def raios_ouro(cv, cx, cy, t, k=1.0):
    """Raios de luz dourada saindo de trás das nuvens (soma suave)."""
    if k <= 0:
        return
    for i in range(11):
        a = -math.pi / 2 + (i - 5) * 0.16 + 0.03 * math.sin(t * 0.8 + i)
        w = 0.05 + 0.03 * ((i * 37) % 5) / 5; L = 1700
        p = skia.Path(); p.moveTo(cx, cy)
        p.lineTo(cx + math.cos(a - w) * L, cy + math.sin(a - w) * L); p.lineTo(cx + math.cos(a + w) * L, cy + math.sin(a + w) * L); p.close()
        cv.drawPath(p, pt(0xFFFFE6A0, 0.11 * k * (0.7 + 0.3 * math.sin(t * 1.3 + i)), MaskFilter=_blur(18), BlendMode=skia.BlendMode.kScreen))
    cv.drawCircle(cx, cy, 160 * k, pt(0xFFFFF1C2, 0.3 * k, MaskFilter=_blur(90), BlendMode=skia.BlendMode.kScreen))


def silhueta_sofa(cv, x, y, u, k=1.0, giro=0.0, aro=0.0):
    """A pessoa no sofá vista por trás: nuca e ombros pretos acima do encosto (identidade em aberto).
    x, y = base do pescoço (px); u = px por metro. giro: a cabeça começa a virar (orelha e perfil sugeridos, sem rosto)."""
    if k <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * k))
    cor = 0xFF0B0B10
    om = skia.Path(); om.moveTo(x - 0.27 * u, y + 0.35 * u); om.quadTo(x - 0.26 * u, y + 0.02 * u, x - 0.08 * u, y - 0.01 * u)
    om.lineTo(x + 0.08 * u, y - 0.01 * u); om.quadTo(x + 0.26 * u, y + 0.02 * u, x + 0.27 * u, y + 0.35 * u); om.close()
    cv.drawPath(om, pt(cor))
    cv.drawRect(skia.Rect.MakeXYWH(x - 0.06 * u, y - 0.08 * u, 0.12 * u, 0.1 * u), pt(cor))
    hx = x + 0.02 * u * giro
    cv.drawOval(skia.Rect.MakeXYWH(hx - 0.1 * u, y - 0.3 * u, 0.2 * u, 0.25 * u), pt(cor))
    if giro > 0:
        cv.drawOval(skia.Rect.MakeXYWH(hx + 0.07 * u, y - 0.19 * u, 0.04 * u, 0.06 * u), pt(cor))
    if aro > 0:     # contorno de luz (a lareira atrás): só a borda, nada de rosto
        for pth in (om,):
            cv.drawPath(pth, borda(0xFFFFB060, 0.012 * u, 0.6 * aro))
        cv.drawOval(skia.Rect.MakeXYWH(hx - 0.1 * u, y - 0.3 * u, 0.2 * u, 0.25 * u), borda(0xFFFFB060, 0.012 * u, 0.6 * aro))
    cv.restore()


def interrogacao_grande(cv, x, y, tam, t, k=1.0, cor=AMARELO):
    if k <= 0:
        return
    s = pop(k) * (1 + 0.05 * math.sin(t * 6))
    f = skia.Font(ROBOTO, tam * s); w = f.measureText("?")
    cv.drawCircle(x, y - tam * 0.35 * s, tam * 0.55 * s, pt(cor, 0.25, MaskFilter=_blur(tam * 0.25)))
    texto_contorno(cv, "?", x - w / 2, y, f, cor, w=tam * 0.06)


# ====================================================================== inserts
def _ceu_sonho(cv, t):
    sh = skia.GradientShader.MakeLinear([(0, 0), (0, OH)], [0xFFFFD27A, 0xFFF29E6B, 0xFFB86AB0])
    cv.drawRect(skia.Rect.MakeWH(OW, OH), skia.Paint(Shader=sh))
    rng = np.random.default_rng(3)
    for i in range(26):
        x = rng.uniform(0, OW); y = rng.uniform(0, OH); r = rng.uniform(20, 90)
        cv.drawCircle(x + 20 * math.sin(t * 0.5 + i), y, r, pt(0xFFFFF4D8, 0.12, MaskFilter=_blur(r * 0.5)))


def _uniao(pth):
    """Contorno único de uma soma de formas (sem os círculos internos aparecendo)."""
    try:
        return skia.Op(pth, skia.Path(), skia.PathOp.kUnion_PathOp) or pth
    except Exception:
        return pth


def insert_sonho(t, km, kma, kc, kin=1.0):
    """'todos acreditavam que existia uma cidade cheia de milionários, mansões e carros de luxo': a cidade IMAGINADA
    dentro de um balão de sonho (bordas de nuvem): prédios dourados; depois moedas e sacos de dinheiro, a mansão, o carro."""
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.clear(0xFF2A1A3A)
    e = pop(kin)
    clip = skia.Path(); rng = np.random.default_rng(11)
    cx, cy, rx, ry = OW / 2, OH * 0.47, OW * 0.47 * e, OH * 0.37 * e
    clip.addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry))
    for i in range(18):                                     # borda de nuvem
        a = i * 2 * math.pi / 18; r = rng.uniform(0.12, 0.18) * OW * e
        clip.addCircle(cx + math.cos(a) * rx * 0.93, cy + math.sin(a) * ry * 0.93, r)
    clip = _uniao(clip)
    for (bx, by, br) in ((0.22, 0.88, 0.05), (0.15, 0.94, 0.03)):
        cv.drawCircle(OW * bx, OH * by, OW * br * e, pt(BRANCO, 0.9))
    cv.save(); cv.clipPath(clip, doAntiAlias=True)
    _ceu_sonho(cv, t)
    # o horizonte da cidade rica
    for i in range(9):
        x = OW * (0.04 + i * 0.115); h = OH * (0.18 + 0.12 * ((i * 53) % 7) / 7)
        cv.drawRect(skia.Rect.MakeXYWH(x, OH * 0.66 - h, OW * 0.1, h), pt(0xFFF6E2B0 if i % 2 else 0xFFE8C77E))
        for j in range(int(h / 60)):
            cv.drawRect(skia.Rect.MakeXYWH(x + OW * 0.02, OH * 0.66 - h + 25 + j * 60, OW * 0.06, 22), pt(0xFFFFF8E0, 0.85))
    cv.drawRect(skia.Rect.MakeXYWH(0, OH * 0.66, OW, OH * 0.4), pt(0xFFE0C08A))
    if kma > 0:                                             # a mansão subindo do chão
        ee = ease(_cl(kma)); y0 = OH * 0.66 + (1 - ee) * 300
        cv.save(); cv.translate(OW * 0.5, y0); icone_mansao(cv, 0, 0, 340 * pop(_cl(kma))); cv.restore()
        brilhos_ouro(cv, OW * 0.5, y0 - 220, 260, t, _cl(kma))
    if kc > 0:                                              # o carro esportivo entrando pela direita
        x = OW * (1.3 - 0.62 * ease(_cl(kc * 1.4)))
        icone_carro(cv, x, OH * 0.8, 210, 0xFFE53B3B)
        GF.linhas_velocidade(cv, t, OW, OH, forca=0.4 * (1 - _cl(kc * 1.4)), cx=x, cy=OH * 0.75)
    if km > 0:                                              # milionários: chuva de moedas e notas
        rng2 = np.random.default_rng(5)
        for i in range(30):
            x = rng2.uniform(0.05, 0.95) * OW; v = rng2.uniform(500, 900); y = -60 + ((t * v + rng2.uniform(0, OH)) % (OH * 0.8))
            if i % 3 == 0:
                cv.save(); cv.translate(x, y); cv.rotate(30 * math.sin(t * 3 + i))
                cv.drawRect(skia.Rect.MakeXYWH(-38, -18, 76, 36), pt(0xFF6CC27A, km)); cv.drawRect(skia.Rect.MakeXYWH(-38, -18, 76, 36), borda(0xFF2E7D32, 3, km))
                cv.drawCircle(0, 0, 10, borda(0xFF2E7D32, 3, km)); cv.restore()
            else:
                rr = 22 * (0.6 + 0.4 * abs(math.sin(t * 4 + i)))
                cv.drawOval(skia.Rect.MakeXYWH(x - rr, y - 22, 2 * rr, 44), pt(OURO, km)); cv.drawOval(skia.Rect.MakeXYWH(x - rr, y - 22, 2 * rr, 44), borda(OURO_ESC, 3, km))
    cv.restore()
    cv.drawPath(clip, borda(BRANCO, 14))
    return GF.snap(s)


def insert_afiar(t, k):
    """'afiou as pontas': close das duas cenouras; a faca raspa e as lascas voam; a ponta brilha no fim."""
    s = skia.Surface(OW, OH); cv = s.getCanvas(); GF.fundo_insert(cv, t, 0xFF3A2414, 0xFF1A1008)
    cv.drawRect(skia.Rect.MakeXYWH(0, OH * 0.62, OW, OH), pt(0xFF7A5232))         # tábua
    for i in range(6):
        cv.drawLine(0, OH * (0.66 + i * 0.05), OW, OH * (0.66 + i * 0.05) + 8, borda(0xFF5E3E24, 4, 0.6))
    u = 1500
    for j, (x0, k0) in enumerate(((OW * 0.37, 0.0), (OW * 0.66, 0.5))):
        kk = _cl((k - k0) * 2.2)
        cenoura(cv, x0, OH * 0.66, u, ang=-8 + 16 * j, ponta=kk, comp=0.55)
        if 0 < kk < 1:                                     # a faca raspando a ponta
            a = math.sin(t * 22) * 0.5 + 0.5; tx, ty = x0 + 20 + 10 * j, OH * 0.66 - 0.5 * u * 0.55 + 40
            cv.save(); cv.translate(tx + 60 * a, ty - 30 * a); cv.rotate(-35)
            cv.drawRRect(_rr(-15, -14, 330, 28, 10), pt(0xFFD5DAE0)); cv.drawRRect(_rr(-15, -14, 330, 28, 10), borda(0xFF7C8590, 3))
            cv.drawRRect(_rr(300, -22, 180, 44, 14), pt(0xFF2B2B2E)); cv.restore()
            rng = np.random.default_rng(int(t * 30))
            for i in range(6):                             # lascas
                f = rng.uniform(0, 1); ang = rng.uniform(-2.6, -0.5); d = 40 + 260 * f
                cv.drawOval(skia.Rect.MakeXYWH(tx + math.cos(ang) * d, ty + math.sin(ang) * d + 300 * f * f, 26, 12), pt(LARANJA, 1 - f))
        if kk >= 1:
            brilhos_ouro(cv, x0 + (-1 if j == 0 else 1) * 40, OH * 0.66 - 0.55 * u * 0.68 + 30, 50, t, 1.0, n=3, semente=j + 2)
    return GF.snap(s)


def insert_segredo(t, k, img=None):
    """'Mas essa parte eu quero deixar contigo!': a imagem da sala escurece, a silhueta fica e a interrogação enorme entra."""
    s = skia.Surface(OW, OH); cv = s.getCanvas()
    if img is not None:
        cv.drawImage(GF.skimg(img), 0, 0)
        cv.drawRect(skia.Rect.MakeWH(OW, OH), pt(0xFF05050A, 0.55 + 0.25 * _cl(k * 3)))
    else:
        GF.fundo_insert(cv, t, 0xFF0A0A14, 0xFF1A1030)
    interrogacao_grande(cv, OW / 2, OH * 0.56, 760, t, _cl(k * 3))
    return GF.snap(s)


def cartela_final(t, k):
    s = skia.Surface(OW, OH); cv = s.getCanvas(); GF.fundo_insert(cv, t, 0xFF1A1030, 0xFF3A2A10)
    e = pop(min(1, k * 2.0))
    for i, (ln, cor) in enumerate((("COMENTA AÍ:", AMARELO), ("QUEM ESTAVA", BRANCO), ("NA MANSÃO?", BRANCO))):
        centro(cv, ln, OW / 2, OH * 0.25 + i * 150, 118 * e, cor)
    jx, jy, jw, jh = OW / 2 - 230 * e, OH * 0.47, 460 * e, 420 * e          # a janela da mansão, com a silhueta no sofá
    cv.drawRect(skia.Rect.MakeXYWH(jx, jy, jw, jh), pt(0xFFFFD9A0))
    cv.drawRect(skia.Rect.MakeXYWH(jx, jy + jh * 0.62, jw, jh * 0.38), pt(0xFF7A2E22))
    silhueta_sofa(cv, OW / 2, jy + jh * 0.5, 520 * e, 1.0)
    cv.drawRect(skia.Rect.MakeXYWH(jx, jy, jw, jh), borda(OURO, 22 * e)); cv.drawLine(OW / 2, jy, OW / 2, jy + jh, borda(OURO, 12 * e))
    interrogacao_grande(cv, OW / 2, jy + jh * 0.55, 300 * e, t, e)
    if k > 0.25:
        e2 = pop((k - 0.25) * 2.5); centro(cv, "SEGUE AÍ!", OW / 2, OH * 0.82, 140 * e2, BRANCO)
        f = skia.Font(ROBOTO, 64 * e2); w1, w2, esp = f.measureText("MODO"), f.measureText("CURIOSO"), f.measureText(" ")
        x = OW / 2 - (w1 + esp + w2) / 2; y = OH * 0.88
        texto_contorno(cv, "MODO", x, y, f, BRANCO, w=8); texto_contorno(cv, "CURIOSO", x + w1 + esp, y, f, AMARELO, w=8)
    return GF.snap(s)


if __name__ == "__main__":
    import cv2
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/g10"); out.mkdir(parents=True, exist_ok=True)
    ims = [insert_sonho(1.0, 0.0, 0.0, 0.0, 1.0), insert_sonho(3.0, 1.0, 1.0, 0.7), insert_afiar(0.6, 0.4), insert_afiar(1.4, 1.0),
           insert_segredo(1.0, 1.0), cartela_final(1.0, 1.0)]
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.clear(0xFF6A8AA8)
    proibido(cv, 300, 300, 200, 1.0); cracha(cv, 750, 300, 120, 1.0); relogio_rapido(cv, 300, 800, 150, 2.0)
    icone_riscado(cv, 750, 800, 120, "cidade", 1.0, 1.0); icone_riscado(cv, 300, 1200, 120, "mansao", 1.0, 0.5); icone_riscado(cv, 750, 1200, 120, "carro", 1.0, 0.0)
    cenoura(cv, 200, 1700, 600, 0, 1.0); cenoura(cv, 400, 1700, 600, 20, 0.0); suor(cv, 700, 1600, 200, 0.3)
    silhueta_sofa(cv, 900, 1650, 600, 1.0, giro=1.0, aro=1.0); interrogacao_grande(cv, 600, 1850, 200, 0.0)
    ims.append(GF.snap(s))
    for i, im in enumerate(ims):
        cv2.imwrite(str(out / f"g{i}.png"), cv2.cvtColor(im, cv2.COLOR_RGB2BGR))


# ---------------------------------------------------------------- escalada (EP10 v2): furos e lascas da cenoura cravada
def furo(cv, x, y, r, achata=1.0, semente=0, k=1.0):
    """O buraco que a ponta da cenoura abre no concreto: miolo escuro, borda lascada clara e rachaduras curtas.
    r = raio (px); achata < 1 = parede vista de lado (o furo fica estreito na horizontal)."""
    if k <= 0 or r < 0.8:
        return
    rng = np.random.default_rng(semente)
    cv.save(); cv.translate(x, y); cv.scale(achata, 1.0)
    for i in range(4):                                     # rachaduras
        a = rng.uniform(0, 2 * math.pi); L = r * rng.uniform(1.6, 2.8)
        p = skia.Path(); p.moveTo(math.cos(a) * r * 0.6, math.sin(a) * r * 0.6)
        mx = math.cos(a + rng.uniform(-0.4, 0.4)) * L * 0.55; my = math.sin(a + rng.uniform(-0.4, 0.4)) * L * 0.55
        p.lineTo(mx, my); p.lineTo(math.cos(a) * L, math.sin(a) * L)
        cv.drawPath(p, borda(0xFF5E5850, max(1.0, 0.16 * r), 0.75 * k))
    cv.drawCircle(0, 0, r * 1.35, pt(0xFFD9D2C4, 0.55 * k))  # concreto esfarelado em volta
    cv.drawOval(skia.Rect.MakeXYWH(-r, -r * 0.8, 2 * r, 1.6 * r), pt(0xFF2B2622, 0.95 * k))
    cv.drawOval(skia.Rect.MakeXYWH(-r * 0.55, -r * 0.45, 1.1 * r, 0.9 * r), pt(0xFF120F0D, k))
    cv.restore()


def lascas(cv, x, y, s, idade, semente=0, dirx=0.0):
    """Lascas de concreto e poeira saindo do furo na hora da cravada (idade em s; some em 0,5 s).
    s = escala (px por metro aproximado do lugar); dirx = para onde as lascas tendem (−1 esquerda, +1 direita)."""
    if idade < 0 or idade > 0.5:
        return
    rng = np.random.default_rng(semente); k = 1 - idade / 0.5
    cv.drawCircle(x, y, s * (0.05 + 0.25 * idade), pt(0xFFE6DFD2, 0.45 * k, MaskFilter=_blur(max(1.0, s * 0.04))))
    for i in range(9):
        vx = (rng.uniform(-1, 1) + 0.6 * dirx) * s * 0.9; vy = -rng.uniform(0.3, 1.1) * s * 0.9
        px = x + vx * idade; py = y + vy * idade + 0.5 * 4.0 * s * idade * idade
        w = s * rng.uniform(0.012, 0.03)
        cv.save(); cv.translate(px, py); cv.rotate(rng.uniform(0, 360) + 400 * idade)
        q = skia.Path(); q.moveTo(-w, -w * 0.6); q.lineTo(w * 0.8, -w); q.lineTo(w, w * 0.7); q.lineTo(-w * 0.5, w); q.close()
        cv.drawPath(q, pt(0xFFB9B1A3 if i % 2 else 0xFF8E867A, k)); cv.restore()
