#!/usr/bin/env python3
"""EP05 — efeitos 2D dos poderes e inserts (desenho próprio do canal, sem marca de terceiros).

Cores dos poderes = as famílias aprovadas na E8: eletricidade ciano com núcleo quase branco (#6ff4ff / #f5feff), terra em
tons de rocha e poeira, voo com anéis de vento claros; a energia do vilão é roxa (#a86bff, a mesma luz da armadura).
Tudo é desenhado em coordenadas de tela (px) e é determinístico por (t, semente)."""
import math, sys
from pathlib import Path
import numpy as np, skia

AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[2]
sys.path.insert(0, str(RAIZ / "producoes" / "ep02_presente_videogame" / "codigo"))
import graficos_ep02 as GF                                                   # noqa: E402

OW, OH = GF.OW, GF.OH; pt, borda, ESC, BR, AM = GF.pt, GF.borda, GF.ESCURO, GF.BRANCO, GF.AMARELO
HALO, NUCLEO, HALO2 = 0xFF6FF4FF, 0xFFF5FEFF, 0xFFB8F9FF
ROXO, ROXO_C, ROXO_E = 0xFFA86BFF, 0xFFE2CCFF, 0xFF4A2A8A
ROCHA, ROCHA_S, ROCHA_C, TERRA = 0xFF8C7B68, 0xFF5E5146, 0xFFB3A38E, 0xFF6B4A33


def blur(r):
    return skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(0.5, r))


def brilho(cv, x, y, r, cor, a=1.0):
    cv.drawCircle(x, y, r, pt(cor, 0.35 * a, MaskFilter=blur(r * 0.6)))
    cv.drawCircle(x, y, r * 0.45, pt(cor, 0.6 * a, MaskFilter=blur(r * 0.3)))


# ======================================================================= eletricidade
def _fractal(a, b, rng, desvio, nivel):
    pts = [np.asarray(a, float), np.asarray(b, float)]
    for _ in range(nivel):
        novo = [pts[0]]
        for p, q in zip(pts[:-1], pts[1:]):
            m = (p + q) / 2; d = q - p; n = np.array([-d[1], d[0]]); L = np.linalg.norm(d) + 1e-6
            m = m + n / L * rng.normal(0, desvio * L)
            novo += [m, q]
        pts = novo
    return pts


def raio(cv, a, b, t, semente=1, larg=10.0, forca=1.0, ramos=3, cor=HALO, nucleo=NUCLEO):
    """Raio fractal de a até b (px). Redesenhado a cada 2 quadros (15 Hz), com ramos e halo."""
    if forca <= 0:
        return
    rng = np.random.default_rng(int(semente * 1000 + int(t * 15)))
    trilhas = [_fractal(a, b, rng, 0.22, 6)]
    for _ in range(ramos):
        tr = trilhas[0]; i = rng.integers(len(tr) // 5, max(len(tr) // 5 + 1, len(tr) * 4 // 5)); p = tr[i]
        d = np.asarray(b, float) - np.asarray(a, float); L = np.linalg.norm(d)
        ang = math.atan2(d[1], d[0]) + rng.choice([-1, 1]) * rng.uniform(0.4, 1.1)
        q = p + np.array([math.cos(ang), math.sin(ang)]) * L * rng.uniform(0.12, 0.3)
        trilhas.append(_fractal(p, q, rng, 0.25, 4))
    for k, tr in enumerate(trilhas):
        pth = skia.Path(); pth.moveTo(*tr[0])
        for p in tr[1:]:
            pth.lineTo(*p)
        w = larg * (1.0 if k == 0 else 0.45)
        cv.drawPath(pth, borda(cor, w * 3.2, 0.35 * forca)); cv.drawPath(pth, borda(cor, w * 1.6, 0.6 * forca))
        cv.drawPath(pth, borda(nucleo, w * 0.6, forca))
    p = trilhas[0][-1]; brilho(cv, p[0], p[1], larg * 5, cor, forca)


def arcos(cv, x, y, raio_px, t, semente=1, n=4, forca=1.0, cor=HALO):
    """Arcos curtos dançando em volta de um ponto (mão carregada) + faíscas."""
    if forca <= 0:
        return
    rng = np.random.default_rng(int(semente * 997 + int(t * 15)))
    brilho(cv, x, y, raio_px * 1.1, cor, 0.8 * forca)
    for _ in range(n):
        a0 = rng.uniform(0, 2 * math.pi); a1 = a0 + rng.uniform(0.8, 2.2)
        r0, r1 = raio_px * rng.uniform(0.2, 0.6), raio_px * rng.uniform(0.6, 1.2)
        raio(cv, (x + math.cos(a0) * r0, y + math.sin(a0) * r0), (x + math.cos(a1) * r1, y + math.sin(a1) * r1), t, semente + rng.integers(99),
             larg=max(2.0, raio_px * 0.05), forca=forca, ramos=0, cor=cor)
    faiscas(cv, x, y, t, semente, n=int(8 * forca), alcance=raio_px * 1.4, cor=HALO2)


def faiscas(cv, x, y, t, semente=1, n=10, alcance=80.0, cor=HALO2, gravidade=1.0):
    rng = np.random.default_rng(semente)
    for i in range(n):
        f = (t * rng.uniform(1.2, 2.4) + rng.uniform(0, 1)) % 1.0
        ang = rng.uniform(0, 2 * math.pi); v = alcance * rng.uniform(0.5, 1.0)
        px = x + math.cos(ang) * v * f; py = y + math.sin(ang) * v * f + gravidade * 0.6 * alcance * f * f
        cv.drawCircle(px, py, max(1.5, 4 * (1 - f)), pt(cor, 1 - f))


# ======================================================================= terra
def pedra(cv, x, y, w, h, semente=1, ang=0.0, a=1.0):
    """Bloco de rocha facetado (x, y = centro da base; w, h em px): 3 tons + contorno do canal."""
    rng = np.random.default_rng(semente); n = 7
    pts = []
    for i in range(n):
        t = math.pi + math.pi * i / (n - 1)
        r = rng.uniform(0.8, 1.05)
        pts.append((math.cos(t) * w / 2 * r, -abs(math.sin(t)) * h * r - (0.0 if i in (0, n - 1) else rng.uniform(0, 0.08) * h)))
    pts = [(w / 2, 0.0)] + pts[::-1] + [(-w / 2, 0.0)]
    cv.save(); cv.translate(x, y); cv.rotate(ang)
    pth = skia.Path(); pth.moveTo(*pts[0])
    for p in pts[1:]:
        pth.lineTo(*p)
    pth.close()
    cv.drawPath(pth, pt(ROCHA, a))
    cv.save(); cv.clipPath(pth, doAntiAlias=True)
    f = skia.Path(); f.moveTo(w * 0.05, 0); f.lineTo(w * 0.15, -h * 1.1); f.lineTo(w * 0.7, -h * 1.1); f.lineTo(w * 0.7, 0); f.close()
    cv.drawPath(f, pt(ROCHA_S, a))
    l = skia.Path(); l.moveTo(-w * 0.6, -h * 0.55); l.lineTo(-w * 0.1, -h * 1.1); l.lineTo(-w * 0.6, -h * 1.1); l.close()
    cv.drawPath(l, pt(ROCHA_C, a))
    for k in range(3):
        y0 = -h * rng.uniform(0.2, 0.8); cv.drawLine(-w * 0.3, y0, -w * 0.05, y0 - h * 0.08, borda(ROCHA_S, max(1.5, w * 0.015), a))
    cv.drawRect(skia.Rect.MakeLTRB(-w, -h * 0.12, w, 0), pt(TERRA, 0.55 * a))
    cv.restore()
    cv.drawPath(pth, borda(0xFF2A1D17, max(2.0, w * 0.018), a))
    cv.restore()


def rachaduras(cv, cx, cy, rx, ry, k, semente=1, cor=0xFF22160F):
    """Rachaduras no chão em perspectiva (elipse rx × ry), crescendo com k (0–1)."""
    if k <= 0:
        return
    rng = np.random.default_rng(semente)
    for i in range(9):
        ang = rng.uniform(0, 2 * math.pi); L = rng.uniform(0.6, 1.0) * k
        pts = [(cx, cy)]
        for j in range(1, 7):
            a = ang + rng.normal(0, 0.25); r = L * j / 6
            pts.append((cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r))
        pth = skia.Path(); pth.moveTo(*pts[0])
        for p in pts[1:]:
            pth.lineTo(*p)
        cv.drawPath(pth, borda(cor, max(2.0, rx * 0.025 * (1 - 0.5 * k)), 0.9))
        cv.drawPath(pth, borda(0xFFFFB066, max(1.0, rx * 0.006), 0.25 * k))


def cratera(cv, cx, cy, rx, ry, k, a=1.0):
    """Cratera/buraco no chão: borda de terra levantada, fundo escuro em degradê."""
    if k <= 0:
        return
    rx *= k; ry *= k
    cv.drawOval(skia.Rect.MakeLTRB(cx - rx * 1.25, cy - ry * 1.3, cx + rx * 1.25, cy + ry * 1.3), pt(TERRA, 0.9 * a))
    cv.drawOval(skia.Rect.MakeLTRB(cx - rx * 1.25, cy - ry * 1.3, cx + rx * 1.25, cy + ry * 1.3), borda(0xFF2A1D17, max(2, rx * 0.02), a))
    g = skia.GradientShader.MakeRadial((cx, cy + ry * 0.3), max(rx, 1), [0xFF07050A, 0xFF1F140D, 0xFF4A3322], [0.0, 0.6, 1.0])
    cv.drawOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry), skia.Paint(AntiAlias=True, Shader=g, Alphaf=a))
    rng = np.random.default_rng(4)
    for i in range(14):   # torrões na borda
        t = rng.uniform(0, 2 * math.pi); r = rng.uniform(1.05, 1.3)
        pedra(cv, cx + math.cos(t) * rx * r, cy + math.sin(t) * ry * r + 4, rx * rng.uniform(0.06, 0.12), rx * rng.uniform(0.04, 0.08), semente=i + 30, a=a)


def poeira(cv, x, y, raio_px, t, k=1.0, semente=2, cor=0xFFC9B08A):
    if k <= 0:
        return
    rng = np.random.default_rng(semente)
    for i in range(16):
        f = (t * 0.6 + rng.uniform(0, 1)) % 1.0
        ang = rng.uniform(math.pi * 1.05, math.pi * 1.95)
        px = x + math.cos(ang) * raio_px * (0.3 + f); py = y + math.sin(ang) * raio_px * 0.45 * (0.3 + f)
        r = raio_px * (0.18 + 0.35 * f)
        cv.drawCircle(px, py, r, pt(cor, 0.35 * (1 - f) * k, MaskFilter=blur(r * 0.5)))


def detritos(cv, x, y, t, t0, semente=3, n=10, escala=30.0, alcance=260.0):
    """Pedrinhas voando de um ponto a partir de t0 (balística)."""
    if t < t0:
        return
    rng = np.random.default_rng(semente); dt = t - t0
    for i in range(n):
        vx = rng.uniform(-1, 1) * alcance; vy = -rng.uniform(0.6, 1.4) * alcance * 2
        px = x + vx * dt; py = y + vy * dt + 0.5 * 2600 * dt * dt
        if py > y + 40:
            continue
        pedra(cv, px, py, escala * rng.uniform(0.5, 1.0), escala * rng.uniform(0.4, 0.8), semente=semente * 10 + i, ang=rng.uniform(0, 6) + dt * 5)


# ======================================================================= voo
def anel_vento(cv, x, y, rx, k, a=1.0, cor=0xFFF4F7FF):
    """Anel de vento/poeira que se abre no chão na decolagem (k 0 → 1)."""
    if not 0 < k < 1:
        return
    r = rx * (0.3 + 1.2 * k)
    cv.drawOval(skia.Rect.MakeLTRB(x - r, y - r * 0.18, x + r, y + r * 0.18), borda(cor, 10 * (1 - k) + 2, 0.7 * (1 - k) * a))
    cv.drawOval(skia.Rect.MakeLTRB(x - r * 0.7, y - r * 0.13, x + r * 0.7, y + r * 0.13), borda(cor, 5 * (1 - k) + 1, 0.5 * (1 - k) * a))


def linhas_vento(cv, x, y, h, t, forca=1.0, direcao=(0, 1), semente=5, n=10):
    """Riscos de velocidade passando pelo personagem (voo): direção = para onde o ar vai."""
    if forca <= 0:
        return
    rng = np.random.default_rng(semente); dx, dy = direcao
    for i in range(n):
        f = (t * rng.uniform(1.5, 3.0) + rng.uniform(0, 1)) % 1.0
        ox = rng.uniform(-0.6, 0.6) * h; oy = rng.uniform(-0.6, 0.6) * h
        L = h * rng.uniform(0.25, 0.6)
        px = x + ox + dx * (f - 0.5) * h * 2.2; py = y + oy + dy * (f - 0.5) * h * 2.2
        cv.drawLine(px, py, px + dx * L, py + dy * L, borda(0xFFFFFFFF, max(2, h * 0.012), 0.55 * forca * math.sin(math.pi * f)))


def aura(cv, x, y, rx, ry, cor, a=1.0, t=0.0):
    pul = 1.0 + 0.06 * math.sin(t * 9)
    cv.drawOval(skia.Rect.MakeLTRB(x - rx * pul, y - ry * pul, x + rx * pul, y + ry * pul), pt(cor, 0.22 * a, MaskFilter=blur(rx * 0.35)))


# ======================================================================= vilão: energia roxa
def espiral_roxa(cv, x, y, rx, ry, t, k=1.0, semente=7, voltas=3):
    """Faixas de energia roxa girando em volta de um alvo (envolver)."""
    if k <= 0:
        return
    for j in range(voltas):
        fase = t * 5 + j * 2 * math.pi / voltas
        pth = skia.Path(); first = True
        for i in range(40):
            u = i / 39; ang = fase + u * 4 * math.pi; r = 1.0 - 0.15 * math.sin(u * math.pi)
            px = x + math.cos(ang) * rx * r; py = y + (u - 0.5) * ry * 2 * k + math.sin(ang) * rx * 0.25
            if first:
                pth.moveTo(px, py); first = False
            else:
                pth.lineTo(px, py)
        cv.drawPath(pth, borda(ROXO, 26, 0.25 * k)); cv.drawPath(pth, borda(ROXO, 10, 0.6 * k)); cv.drawPath(pth, borda(ROXO_C, 3.5, 0.9 * k))
    aura(cv, x, y, rx * 1.2, ry * 1.1, ROXO, k, t)
    faiscas(cv, x, y, t, semente, n=int(14 * k), alcance=rx * 1.4, cor=ROXO_C, gravidade=-0.4)


def orbe_roxo(cv, x, y, r, t, k=1.0):
    if k <= 0:
        return
    pul = 1 + 0.1 * math.sin(t * 14)
    brilho(cv, x, y, r * 2.2 * pul * k, ROXO, k)
    cv.drawCircle(x, y, r * 0.55 * k, pt(ROXO_C, 0.9 * k)); cv.drawCircle(x, y, r * 0.28 * k, pt(0xFFFFFFFF, k))
    for i in range(3):
        ang = t * 6 + i * 2.1
        raio(cv, (x, y), (x + math.cos(ang) * r * 1.8, y + math.sin(ang) * r * 1.8), t, 40 + i, larg=3, forca=0.8 * k, ramos=0, cor=ROXO, nucleo=ROXO_C)


def brilho_roxo_janela(cv, x, y, t, k=1.0):
    """Foreshadowing: um ponto de luz roxa que pisca do lado de fora (aparece de manhã nos três quartos)."""
    if k <= 0:
        return
    a = k * (0.55 + 0.45 * math.sin(t * 7))
    brilho(cv, x, y, 34, ROXO, a); cv.drawCircle(x, y, 5, pt(0xFFFFFFFF, a))


# ======================================================================= explosão
def explosao(cv, x, y, s, k, t):
    """Explosão ao longe: clarão, bola de fogo que sobe e vira coluna de fumaça (k = tempo desde o início, s)."""
    if k < 0:
        return
    rng = np.random.default_rng(11)
    if k < 0.25:   # clarão
        cv.drawCircle(x, y, s * (0.6 + 3 * k), pt(0xFFFFF3C4, 0.8 * (1 - k / 0.25), MaskFilter=blur(s * 0.8)))
    sobe = min(1.0, k / 2.5)
    for i in range(26):   # fumaça
        f = rng.uniform(0, 1); px = x + rng.normal(0, 0.35) * s * (0.4 + sobe); py = y - f * s * 3.2 * sobe - 0.2 * s
        r = s * (0.25 + 0.35 * f) * (0.5 + sobe)
        cor = 0xFF3A3440 if f > 0.35 else 0xFF5A4A48
        cv.drawCircle(px + 8 * math.sin(t * 0.7 + i), py, r, pt(cor, 0.75 * min(1, k * 3), MaskFilter=blur(r * 0.25)))
    fogo = max(0.0, 1 - k / 3.5)
    for i in range(14):   # bola de fogo
        ang = rng.uniform(0, 2 * math.pi); d = rng.uniform(0, 0.55) * s * min(1, k * 4)
        r = s * rng.uniform(0.18, 0.34) * min(1, k * 4)
        px = x + math.cos(ang) * d; py = y - s * 0.2 - abs(math.sin(ang)) * d - sobe * s * 0.6
        cv.drawCircle(px, py, r, pt([0xFFFF8A2B, 0xFFFFC23D, 0xFFE0482A][i % 3], 0.9 * fogo, MaskFilter=blur(r * 0.3)))
    brilho(cv, x, y - s * 0.3, s * 1.4, 0xFFFF9A3D, 0.7 * fogo)


def onda_choque(cv, x, y, s, k):
    if 0 < k < 1:
        r = s * (0.5 + 4 * k)
        cv.drawOval(skia.Rect.MakeLTRB(x - r, y - r * 0.35, x + r, y + r * 0.35), borda(0xFFFFE6C0, 8 * (1 - k) + 1, 0.6 * (1 - k)))


# ======================================================================= objetos de mão (u = px por H do personagem)
def celular(cv, x, y, u, ang=0.0, tela=0xFF2B5BD7, vibra=0.0, t=0.0, apagado=False):
    cv.save(); cv.translate(x + (math.sin(t * 90) * 0.02 * u * vibra), y); cv.rotate(ang); s = u
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-0.13 * s, -0.24 * s, 0.26 * s, 0.48 * s), 0.04 * s, 0.04 * s), pt(0xFF1C1E24))
    cor = 0xFF0C0D10 if apagado else tela
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-0.11 * s, -0.21 * s, 0.22 * s, 0.42 * s), 0.025 * s, 0.025 * s), pt(cor))
    if not apagado:
        brilho(cv, 0, 0, 0.25 * s, tela, 0.5)
    if vibra > 0:
        for sgn in (-1, 1):
            cv.drawArc(skia.Rect.MakeXYWH(sgn * 0.2 * s - 0.06 * s, -0.08 * s, 0.12 * s, 0.16 * s), -60 if sgn > 0 else 120, 120, False, borda(0xFFFFFFFF, 0.02 * s, vibra))
    cv.restore()


# ======================================================================= inserts de tela cheia
def _fundo(t, a=0xFF0E1838, b=0xFF22124A):
    s = skia.Surface(OW, OH); cv = s.getCanvas(); GF.fundo_insert(cv, t, a, b); return s, cv


def insert_mensagem(t, k, linhas, tl):
    """Close no celular: mensagem de número desconhecido chegando, digitada letra a letra (texto do roteiro)."""
    s, cv = _fundo(t, 0xFF0B0716, 0xFF2A1250)
    z = 1.0 + 0.08 * GF.ease(k)
    cv.save(); cv.translate(OW / 2, OH * 0.5); cv.scale(z, z); cv.rotate(-3 + 2 * math.sin(t * 1.3))
    W, H = 640, 1180
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2 - 22, -H / 2 - 22, W + 44, H + 44), 80, 80), pt(0xFF15161C))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2, -H / 2, W, H), 62, 62), pt(0xFF120C22))
    g = skia.GradientShader.MakeLinear([(0, -H / 2), (0, H / 2)], [0xFF1E1240, 0xFF0B0716])
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2, -H / 2, W, H), 62, 62), skia.Paint(AntiAlias=True, Shader=g))
    f = skia.Font(GF.ROBOTO, 38); f2 = skia.Font(GF.ROBOTO, 30)
    cv.drawString("NÚMERO DESCONHECIDO", -W / 2 + 60, -H / 2 + 120, f, pt(0xFFCDB8FF))
    cv.drawCircle(W / 2 - 80, -H / 2 + 108, 26, pt(ROXO, 0.9))
    cv.drawLine(-W / 2 + 40, -H / 2 + 160, W / 2 - 40, -H / 2 + 160, borda(0xFF3A2A60, 3))
    total = sum(len(l) for l in linhas); n = int(total * min(1.0, max(0.0, k)))
    y = -H / 2 + 300
    bolha_h = 120 + 92 * len(linhas)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2 + 40, y - 70, W - 80, bolha_h), 36, 36), pt(0xFF2E1B5C))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2 + 40, y - 70, W - 80, bolha_h), 36, 36), borda(ROXO, 3, 0.8))
    fm = skia.Font(GF.ROBOTO, 64)
    for ln in linhas:
        vis = ln[:max(0, n)]; n -= len(ln)
        cv.drawString(vis, -W / 2 + 80, y + 40, fm, pt(0xFFFFFFFF))
        y += 92
    if int(t * 3) % 2 == 0 and k < 1:
        cv.drawRect(skia.Rect.MakeXYWH(-W / 2 + 80 + fm.measureText(vis) + 6, y - 92 - 10, 8, 60), pt(0xFFFFFFFF))
    cv.drawString("agora", W / 2 - 160, y + 10, f2, pt(0xFF9A8AC0))
    cv.restore()
    if tl < 0.25:   # vibração de chegada
        GF.texto_contorno(cv, "BZZZ", OW * 0.1, OH * 0.16, skia.Font(GF.ROBOTO, 90), AM)
    return GF.snap(s)


def insert_frase_final(t, k_linhas, sombra_k=0.0):
    """Tela preta + a frase em duas partes, com uma silhueta gigante de olhos roxos surgindo atrás (gancho da parte 2)."""
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.clear(0xFF040308)
    if sombra_k > 0:   # silhueta enorme ao fundo (o "verdadeiro dono")
        a = min(1.0, sombra_k)
        sil = skia.Path(); cx, by = OW / 2, OH * 1.05
        sil.moveTo(cx - 620, by); sil.cubicTo(cx - 560, OH * 0.62, cx - 300, OH * 0.52, cx - 170, OH * 0.48)
        sil.cubicTo(cx - 200, OH * 0.30, cx - 120, OH * 0.2, cx, OH * 0.2); sil.cubicTo(cx + 120, OH * 0.2, cx + 200, OH * 0.30, cx + 170, OH * 0.48)
        sil.cubicTo(cx + 300, OH * 0.52, cx + 560, OH * 0.62, cx + 620, by); sil.close()
        cv.drawPath(sil, pt(0xFF120A22, a))
        cv.drawPath(sil, borda(ROXO, 6, 0.35 * a))
        for sx in (-1, 1):
            ex, ey = cx + sx * 70, OH * 0.31
            brilho(cv, ex, ey, 46, ROXO, a); cv.drawOval(skia.Rect.MakeXYWH(ex - 30, ey - 9, 60, 18), pt(ROXO_C, a))
    y = OH * 0.62
    for i, (ln, k) in enumerate(k_linhas):
        if k <= 0:
            continue
        e = GF.pop(min(1, k)); n = len(ln)
        vis = ln[:max(1, int(n * min(1, k * 1.6)))]
        f = skia.Font(GF.ROBOTO, 84 * e); w = f.measureText(vis)
        cv.drawString(vis, OW / 2 - w / 2, y + i * 110, f, pt(0xFFFFFFFF if i % 2 == 0 else ROXO_C, min(1, k * 3)))
    return GF.snap(s)


def cartela_final(t, k):
    """SEGUE AÍ + PARTE 2 + "MODO CURIOSO" (exatamente; ID-003/ID-004)."""
    s, cv = _fundo(t, 0xFF0B0716, 0xFF2A1250)
    GF.raios(cv, OW / 2, OH * 0.38, t, cor=0xFFB58BFF, a=0.14)
    e = GF.pop(min(1, k * 2.2))
    GF.centro(cv, "NÃO PERCA A", OW / 2, OH * 0.25, 92 * e, BR)
    f = skia.Font(GF.ROBOTO, 250 * e); txt = "PARTE 2"; w = f.measureText(txt)
    GF.texto_contorno(cv, txt, OW / 2 - w / 2, OH * 0.43, f, AM, w=26 * e)
    raio(cv, (OW * 0.12, OH * 0.47), (OW * 0.38, OH * 0.55), t, 3, larg=8, forca=0.9 * e, ramos=1)
    pedra(cv, OW * 0.5, OH * 0.57, 160 * e, 110 * e, semente=8)
    linhas_vento(cv, OW * 0.8, OH * 0.52, 220 * e, t, forca=e, direcao=(0, 1))
    if k > 0.3:
        e2 = GF.pop((k - 0.3) * 2.5); GF.centro(cv, "SEGUE AÍ!", OW / 2, OH * 0.74, 150 * e2, BR)
        f = skia.Font(GF.ROBOTO, 64 * e2); w1, w2, esp = f.measureText("MODO"), f.measureText("CURIOSO"), f.measureText(" ")
        x = OW / 2 - (w1 + esp + w2) / 2; y = OH * 0.81
        GF.texto_contorno(cv, "MODO", x, y, f, BR, w=8); GF.texto_contorno(cv, "CURIOSO", x + w1 + esp, y, f, AM, w=8)
    return GF.snap(s)


def tela_dividida(paineis, t):
    """Três faixas verticais (um quarto por faixa), separadas por linhas de luz (padrão: tela dividida para comparar)."""
    s = skia.Surface(OW, OH); cv = s.getCanvas(); n = len(paineis); w = OW / n
    for i, img in enumerate(paineis):
        cv.save(); cv.clipRect(skia.Rect.MakeXYWH(i * w, 0, w, OH))
        cv.drawImage(GF.skimg(img), i * w + w / 2 - OW / 2, 0); cv.restore()
    for i in range(1, n):
        cv.drawLine(i * w, 0, i * w, OH, borda(0xFFFFFFFF, 8)); cv.drawLine(i * w, 0, i * w, OH, borda(AM, 3))
    return GF.snap(s)
