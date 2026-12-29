#!/usr/bin/env python3
"""Minissérie "E se Matheus pudesse ver o futuro…", EP2: grafismo 2D próprio, além da linguagem da visão do EP1
(graficos_ms01, reaproveitado sem mudança).
- pistola com PEGA: o ferrolho sai de cima do punho fechado e o cano segue a direção do antebraço (regra de 10/12/2026);
- visão com COR SELETIVA: a imagem fica azul, mas o fogo continua laranja (o perigo salta da visão);
- EXPLOSÃO em camadas (clarão, bola de fogo, cogumelo de fumaça mais alto que os prédios, onda de choque, destroços,
  vidros estourando), desenhada numa camada atrás do que está mais perto da câmera (oclusão pela profundidade da placa);
- cidade destruída: fogo nas janelas (achado na própria imagem: as janelas acesas), fumaça, cinzas e brasas, poeira baixa,
  a fachada que desaba (recorte da imagem caindo e virando poeira);
- inserts: dominós ciano e vermelhos, o mapa de luzes da cidade, a mão com o objeto escuro de luz vermelha (forma escondida);
- falha ciano/vermelha, luzes de sirene (só a luz), cacos de vidro com outros desfechos, cartão "CONTINUA NO EPISÓDIO 3".
Nada de marca de terceiros. A única marca legível é "MODO CURIOSO".
"""
import math, sys
from pathlib import Path
import numpy as np, cv2, skia

RAIZ = Path(__file__).resolve().parents[3]
for sub in ("ep02_presente_videogame", "ep08_clone", "ep12_muro_parte2", "ms_futuro_ep01"):
    sys.path.insert(0, str(RAIZ / "producoes" / sub / "codigo"))
import graficos_ep02 as GF                                       # noqa: E402
import graficos_ms01 as GM                                       # noqa: E402
from graficos_ep02 import pt, borda, pop, centro, texto_contorno, ROBOTO, AMARELO, BRANCO, OW, OH   # noqa: E402,F401
from graficos_ep08 import _blur                                  # noqa: E402

CIANO = GM.CIANO
VERMELHO = 0xFFFF3B3B
_cl, _sv, _hash, _surf = GM._cl, GM._sv, GM._hash, GM._surf


def _mix(a, b, k):
    return a + (b - a) * k


# ====================================================================== pistola com pega
def pistola_na_mao(cv, mx, my, s, ang, lado=1, a=1.0):
    """Pistola genérica (desenho próprio) segurada pelo punho fechado em (mx, my): o cabo fica DENTRO da mão (não é desenhado),
    o ferrolho e o cano saem por cima dos dedos na direção 'ang' (graus na tela; lado = ±1, sentido do cano)."""
    cv.save(); cv.translate(mx, my); cv.rotate(ang); cv.scale(lado * s / 100.0, s / 100.0)
    corpo = skia.Path(); corpo.moveTo(-14, -36); corpo.lineTo(80, -36); corpo.lineTo(82, -16); corpo.lineTo(-10, -16); corpo.close()
    cv.drawPath(corpo, pt(0xFF1C1E24, a))
    cv.drawLine(-10, -33, 78, -33, borda(0xFF4A4E58, 2.5, a))                           # brilho no ferrolho
    cv.drawRect(skia.Rect.MakeXYWH(70, -40, 6, 4), pt(0xFF2A2D35, a))                    # massa de mira
    gat = skia.Path(); gat.addArc(skia.Rect.MakeXYWH(10, -22, 24, 20), 0, 180); cv.drawPath(gat, borda(0xFF141519, 4, a))
    for i in range(5):                                                                   # serrilhado de trás do ferrolho
        cv.drawLine(-6 + i * 4, -34, -6 + i * 4, -18, borda(0xFF2A2D33, 1.4, a))
    cv.restore()


def arma_ponta(mx, my, s, ang, lado):
    """Ponta do cano (px) da pistola_na_mao (para o QA e para efeitos)."""
    r = math.radians(ang); x, y = lado * 82 * s / 100.0, -26 * s / 100.0
    return mx + x * math.cos(r) - y * math.sin(r), my + x * math.sin(r) + y * math.cos(r)


# ====================================================================== visão com cor seletiva
def mascara_fogo(img):
    f = img.astype(np.float32) / 255.0
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    m = np.clip((r - b - 0.28) * 3.0, 0, 1) * np.clip((r - 0.55) * 3.0, 0, 1) * np.clip((r - g + 0.05) * 3.0, 0, 1)
    return cv2.GaussianBlur(m, (0, 0), 2.0)


def visao(img, t, k=1.0, tom="medo", moldura=True, semente=4, fogo=None):
    """A visão do EP1 (azul, moldura oval, aberração, grão, vidros) com o fogo mantido laranja (cor seletiva).
    fogo: máscara 0–1 (None = achada na imagem)."""
    out = GM.visao(img, t, k, "neutro" if tom == "medo" else tom, moldura=moldura, semente=semente)
    if tom == "medo" and k > 0:                                                         # EP2: borda AZUL profunda (pedido do diretor)
        H, W = img.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        rr = np.sqrt(((xx - W / 2) / (W * 0.47)) ** 2 + ((yy - H * 0.47) / (H * 0.4)) ** 2)
        e = (np.clip((rr - 0.5) / 0.45, 0, 1) ** 1.4)[..., None] * k * (0.5 + 0.08 * math.sin(t * 6))
        if moldura:
            e = e * np.clip((0.93 - rr) / 0.04, 0, 1)[..., None]                       # não pinta o preto fora da moldura
        azul = np.array([20, 70, 200], np.float32)
        out = (out.astype(np.float32) * (1 - e) + azul * e).astype(np.uint8)
    m = mascara_fogo(img) if fogo is None else fogo
    if m.max() <= 0.01:
        return out
    H, W = img.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rr = np.sqrt(((xx - W / 2) / (W * 0.47)) ** 2 + ((yy - H * 0.47) / (H * 0.4)) ** 2)
    m = m * np.clip((0.95 - rr) / 0.05, 0, 1) * k                                         # nada de fogo por cima da moldura
    quente = np.clip(img.astype(np.float32) * np.array([1.08, 0.95, 0.8]), 0, 255)
    return (out * (1 - m[..., None]) + quente * m[..., None]).astype(np.uint8)


# ====================================================================== explosão
def explosao(cv, x, y, u, t, k_fumaca=1.0, semente=7):
    """Explosão vista de longe. (x, y) = base na tela; u = px por metro; t = s desde a detonação.
    Bola de fogo que sobe e rola por dentro da fumaça; coluna e chapéu de cogumelo (~3× a altura dos prédios)."""
    if t < 0:
        return
    rng = np.random.default_rng(semente)
    sobe = u * (4.0 + 26.0 * (1 - math.exp(-t / 1.4)))           # altura do centro do chapéu
    raio = u * (3.0 + 9.0 * (1 - math.exp(-t / 0.9)))
    # coluna de fumaça (escura) e chapéu
    for i in range(70):
        f = _hash(i, semente); g = _hash(i, semente + 1)
        if i < 30:   # coluna
            yy = y - sobe * f; xx = x + (g - 0.5) * raio * 0.55 * (0.6 + f); r = raio * (0.28 + 0.2 * _hash(i, 3))
        else:        # chapéu (anel achatado que rola)
            a = 2 * math.pi * g + t * 0.6; xx = x + math.cos(a) * raio * (0.6 + 0.5 * f); yy = y - sobe + math.sin(a) * raio * 0.32 - raio * 0.2 * f
            r = raio * (0.32 + 0.25 * _hash(i, 4))
        cinza = int(40 + 50 * _hash(i, 5)); cor = 0xFF000000 | (cinza << 16) | (int(cinza * 0.9) << 8) | int(cinza * 0.85)
        p = pt(cor, 0.82 * k_fumaca * _cl(t / 0.35)); p.setMaskFilter(_blur(r * 0.35)); cv.drawCircle(xx, yy, r, p)
    # fogo dentro da fumaça (laranja), mais forte no começo
    fogo = math.exp(-t / 1.8)
    for i in range(44):
        f = _hash(i, semente + 9); g = _hash(i, semente + 10)
        if i < 18:
            yy = y - sobe * (0.15 + 0.7 * f); xx = x + (g - 0.5) * raio * 0.4; r = raio * (0.2 + 0.15 * _hash(i, 6))
        else:
            a = 2 * math.pi * g + t * 0.9; xx = x + math.cos(a) * raio * 0.55; yy = y - sobe + math.sin(a) * raio * 0.22; r = raio * (0.22 + 0.2 * _hash(i, 7))
        q = _hash(i, 8)
        cor = 0xFFFFE9A8 if q < 0.2 else (0xFFFFA43A if q < 0.6 else 0xFFE8501E)
        p = pt(cor, (0.35 + 0.6 * fogo) * (0.6 + 0.4 * math.sin(t * 9 + i))); p.setMaskFilter(_blur(r * 0.45))
        cv.drawCircle(xx, yy, r * (0.6 + 0.6 * fogo), p)
    # núcleo
    if t < 1.2:
        c = 1 - t / 1.2; p = pt(0xFFFFFBE8, 0.95 * c); p.setMaskFilter(_blur(raio * 0.4)); cv.drawCircle(x, y - raio * 0.6, raio * (0.6 + 0.6 * c), p)
    # brilho no chão
    g = pt(0xFFFF8A2A, 0.55 * (0.4 + 0.6 * fogo)); g.setMaskFilter(_blur(raio * 0.8))
    cv.drawOval(skia.Rect.MakeXYWH(x - raio * 2.2, y - raio * 0.35, raio * 4.4, raio * 0.7), g)


def destrocos(cv, x, y, u, t, n=90, semente=3):
    """Destroços e cacos voando (balística), escuros com brilho de fogo; cacos de vidro faiscando."""
    if t <= 0:
        return
    for i in range(n):
        a = math.radians(-160 + 140 * _hash(i, semente)); v = u * (8 + 22 * _hash(i, semente + 1))
        xx = x + math.cos(a) * v * t; yy = y + math.sin(a) * v * t + 0.5 * 9.8 * u * t * t
        s = u * (0.08 + 0.3 * _hash(i, semente + 2)); vidro = _hash(i, semente + 4) < 0.35
        cv.save(); cv.translate(xx, yy); cv.rotate(t * 400 * (_hash(i, 9) - 0.5))
        if vidro:
            cv.drawRect(skia.Rect.MakeXYWH(-s, -s * 0.4, 2 * s, 0.8 * s), pt(0xFFCFF4FF, 0.75 * _cl(2 - t)))
        else:
            cv.drawRect(skia.Rect.MakeXYWH(-s, -s * 0.6, 2 * s, 1.2 * s), pt(0xFF221A16, _cl(2.5 - t)))
            cv.drawRect(skia.Rect.MakeXYWH(-s, -s * 0.6, 2 * s, 0.35 * s), pt(0xFFFF9A40, 0.6 * _cl(1.5 - t)))
        cv.restore()


def onda_choque(img, cx, cy, t, vel=1400.0, larg=60.0, forca=26.0):
    """Anel de distorção que atravessa a tela em direção à câmera (t em s desde a detonação)."""
    if t <= 0 or t > 1.6:
        return img
    H, W = img.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = xx - cx, (yy - cy) * 1.6; r = np.sqrt(dx * dx + dy * dy) + 1e-3
    R = vel * t; d = (r - R) / larg
    a = forca * np.exp(-d * d) * (1 - t / 1.6)
    out = cv2.remap(img, xx + dx / r * a, yy + dy / r * a / 1.6, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    luz = (np.exp(-d * d) * 0.25 * (1 - t / 1.6))[..., None]
    return np.clip(out + luz * np.array([255, 200, 140]), 0, 255).astype(np.uint8)


def luz_fogo(img, k, cor=(255, 140, 50)):
    """A luz laranja da explosão sobre o cenário (pisca com o fogo)."""
    if k <= 0:
        return img
    f = img.astype(np.float32)
    return np.clip(f * (1 + 0.35 * k) + np.array(cor, np.float32) * 0.28 * k, 0, 255).astype(np.uint8)


# ====================================================================== cidade destruída
_JAN = {}


def janelas_fogo(img, chave, limiar=0.62):
    """Máscara das janelas acesas da placa (onde o fogo fica): pixels claros e quentes. Guardada por placa."""
    if chave not in _JAN:
        f = img.astype(np.float32) / 255.0
        lum = f.max(axis=2); quente = f[..., 0] - f[..., 2]
        m = ((lum > limiar) & (quente > 0.08)).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        _JAN[chave] = m.astype(np.float32)
    return _JAN[chave]


def fogo_janelas(img, mascara, t, forca=1.0):
    """Fogo nas janelas: a janela vira brasa tremulando e as chamas lambem para cima (ruído animado)."""
    if forca <= 0 or mascara.max() <= 0:
        return img
    H, W = img.shape[:2]
    m = mascara
    ruido = cv2.resize(np.random.default_rng(int(t * 12)).random((H // 24 + 2, W // 24 + 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    sobe = np.zeros_like(m); acc = m.copy()
    for k in range(1, 7):                                  # chamas: a máscara arrastada para cima, afinando
        acc = np.roll(acc, -6, axis=0) * 0.82; sobe = np.maximum(sobe, acc)
    chama = np.clip(sobe * (0.6 + 0.8 * ruido) - 0.25, 0, 1)
    brasa = cv2.GaussianBlur(m, (0, 0), 3) * (0.75 + 0.25 * math.sin(t * 11))
    halo = cv2.GaussianBlur(m, (0, 0), 22) * 0.9
    f = img.astype(np.float32)
    f = f + (brasa[..., None] * np.array([255, 150, 40]) + chama[..., None] * np.array([255, 120, 30]) * 1.1 + halo[..., None] * np.array([255, 110, 40]) * 0.6) * forca
    return np.clip(f, 0, 255).astype(np.uint8)


def fumaca_tela(cv, t, k=1.0, semente=5, escura=True, baixa=False):
    """Fumaça andando pela tela (grandes volumes escuros desfocados) e poeira baixa."""
    for i in range(16):
        x = (OW * (_hash(i, semente) * 1.6 - 0.3) + t * (30 + 40 * _hash(i, semente + 1))) % (OW * 1.6) - OW * 0.3
        y = OH * (0.62 + 0.35 * _hash(i, semente + 2)) if baixa else OH * (0.05 + 0.9 * _hash(i, semente + 2)) - t * 12
        r = OW * (0.2 + 0.25 * _hash(i, semente + 3))
        c = 0xFF2A2522 if escura else 0xFFB8AA98
        p = pt(c, 0.28 * k); p.setMaskFilter(_blur(r * 0.5)); cv.drawCircle(x, y, r, p)


def cinzas(cv, t, k=1.0, n=140, semente=11, parado=None, brasas=True):
    """Cinzas caindo devagar e brasas subindo. parado: instante em que o tempo congela (as partículas param)."""
    tt = t if parado is None else min(t, parado)
    for i in range(n):
        x = (OW * _hash(i, semente) + 25 * math.sin(tt * 0.8 + i)) % OW
        y = (OH * _hash(i, semente + 1) + tt * (40 + 60 * _hash(i, semente + 2))) % OH
        r = 1.5 + 3.5 * _hash(i, semente + 3)
        cv.drawCircle(x, y, r, pt(0xFFD8D2CA, 0.55 * k))
    if brasas:
        for i in range(n // 3):
            x = (OW * _hash(i, semente + 7) + 30 * math.sin(tt * 1.3 + i)) % OW
            y = (OH * _hash(i, semente + 8) - tt * (70 + 90 * _hash(i, semente + 9))) % OH
            g = pt(0xFFFF9A3A, 0.85 * k); g.setMaskFilter(_blur(2.5)); cv.drawCircle(x, y, 2.5 + 2 * _hash(i, 5), g)


def fachada_desaba(img, ret, t, poeira=True):
    """A fachada que desaba: o recorte ret=(x0, y0, x1, y1) da própria imagem cai com aceleração e gira um pouco;
    atrás fica fumaça escura com brilho de fogo; na base sobe uma nuvem de poeira. t em s desde o início da queda."""
    if t <= 0:
        return img
    x0, y0, x1, y1 = [int(v) for v in ret]; w, h = x1 - x0, y1 - y0
    pedaco = img[y0:y1, x0:x1].copy()
    s, cv = _surf(img)
    # atrás da fachada: fumaça escura de bordas irregulares (nada de retângulo chapado) com o brilho do fogo
    kk_ = _cl(t / 0.12)
    for i in range(18):
        cx_ = x0 + w * (0.05 + 0.9 * _hash(i, 31)); cy_ = y0 + h * (0.0 + 0.95 * _hash(i, 32)); r_ = w * (0.25 + 0.2 * _hash(i, 33))
        p = pt(0xFF2A2320, 0.72 * kk_); p.setMaskFilter(_blur(r_ * 0.5)); cv.drawCircle(cx_, cy_, r_, p)
    g = pt(0xFFFF7A2A, 0.5 * kk_); g.setMaskFilter(_blur(w * 0.2)); cv.drawOval(skia.Rect.MakeLTRB(x0 + w * 0.2, y0 + h * 0.45, x1 - w * 0.2, y1), g)
    dy = 0.5 * 2.6 * (h * 1.6) * t * t                     # aceleração em px (≈ g na escala da fachada)
    ang = 9 * t * t
    sk = skia.Image.fromarray(np.ascontiguousarray(np.dstack([pedaco, np.full(pedaco.shape[:2], 255, np.uint8)])), colorType=skia.kRGBA_8888_ColorType)
    cv.save(); cv.clipRect(skia.Rect.MakeLTRB(0, 0, OW, y1 + h * 0.02))      # some atrás da linha do chão
    cv.translate(x0 + w / 2, y0 + dy + h); cv.rotate(ang); cv.translate(-w / 2, -h)
    cv.drawImage(sk, 0, 0)
    cv.restore()
    if poeira:
        kk = _cl((dy - h * 0.15) / (h * 0.6))
        for i in range(26):
            a = math.pi * _hash(i, 21); rr = w * (0.15 + 0.6 * kk) * (0.5 + _hash(i, 22))
            px = x0 + w / 2 + math.cos(a) * rr * (1 if i % 2 else -1); py = y1 - math.sin(a) * rr * 0.5 * kk
            p = pt(0xFF9C9086, 0.5 * kk); p.setMaskFilter(_blur(w * 0.1)); cv.drawCircle(px, py, w * 0.12 * (0.5 + kk), p)
    return GF.snap(s)


# ====================================================================== inserts
def _fundo_azul(t, semente=2):
    s = skia.Surface(OW, OH); cv = s.getCanvas()
    cv.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((OW * 0.5, OH * 0.45), OH * 0.8, [0xFF14284A, 0xFF060B18])))
    for i in range(40):                                    # bokeh
        x = OW * _hash(i, semente); y = OH * _hash(i, semente + 1) + 20 * math.sin(t * 0.5 + i); r = 10 + 50 * _hash(i, semente + 2)
        p = pt(0xFF6FF3FF if i % 3 else 0xFF4A7BFF, 0.06 + 0.08 * _hash(i, 4)); p.setMaskFilter(_blur(r * 0.5)); cv.drawCircle(x, y, r, p)
    return s, cv


def dominos(t, cam_x=0.0, zoom=1.0, segura=1.0, queda_vermelha=0.0, dedo=1.0):
    """Dominós em perspectiva: fileira ciano em pé (o dedo do Matheus segura a peça que ia cair) e, na outra ponta,
    uma fileira vermelha que cai sozinha (queda_vermelha 0–1 = quantas já caíram). cam_x: travelling (unidades de peça)."""
    s, cv = _fundo_azul(t)
    hz = OH * 0.36; f = 2300.0 * zoom

    def proj(X, Z, Y):           # X lateral, Z profundidade, Y altura (unidades de peça)
        z = Z + 3.2; return OW / 2 + (X - cam_x) * f / z, hz + (1.2 - Y) * f / z, f / z
    pecas = []
    for i in range(14):          # fileira ciano (diagonal, vindo para a câmera)
        pecas.append(("c", -3.0 + i * 0.55, 6.0 - i * 0.35, 0.0))
    for i in range(12):          # fileira vermelha (ao fundo, à direita)
        pecas.append(("v", 6.5 + i * 0.6, 9.0 + i * 0.3, i))
    pecas.sort(key=lambda p: -p[2])
    for tipo, X, Z, i in pecas:
        if tipo == "c":
            ang = 0.0 if X < 3.5 else -18 * segura     # a primeira peça (perto do dedo) inclinada, segura
        else:
            fr = _cl(queda_vermelha * 13 - i)          # cai uma depois da outra
            ang = 78 * _sv(fr)
        x, y, sc = proj(X, Z, 0.0); w, h = 0.5 * sc, 1.0 * sc
        cv.save(); cv.translate(x, y); cv.rotate(ang)
        cor = 0xFF6FF3FF if tipo == "c" else 0xFFFF4040
        g = pt(cor, 0.35); g.setMaskFilter(_blur(w * 0.3)); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h, w, h), w * 0.12, w * 0.12), g)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h, w, h), w * 0.12, w * 0.12), pt(0xFF0E1830 if tipo == "c" else 0xFF2A0C10))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h, w, h), w * 0.12, w * 0.12), borda(cor, max(1.5, w * 0.06), 0.95))
        cv.drawLine(-w * 0.38, -h / 2, w * 0.38, -h / 2, borda(cor, max(1.0, w * 0.03), 0.8))
        for (dx, dy) in ((0, -0.75), (0, -0.25), (-0.15, -0.3), (0.15, -0.2)):
            cv.drawCircle(dx * w, dy * h, w * 0.06, pt(cor, 0.9))
        cv.restore()
    if dedo > 0:                 # o dedo (silhueta de pele em contraluz ciano) segurando a peça inclinada
        X, Z = -3.0 + 12 * 0.55, 6.0 - 12 * 0.35
        x, y, sc = proj(X + 0.45, Z, 0.95)
        d = skia.Path(); d.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y - sc * 0.14, OW, sc * 0.28), sc * 0.14, sc * 0.14))
        cv.drawPath(d, pt(0xFFB27650, dedo)); cv.drawPath(d, borda(CIANO, 3, 0.7 * dedo))
        un = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x + sc * 0.04, y - sc * 0.1, sc * 0.16, sc * 0.2), sc * 0.06, sc * 0.06); cv.drawRRect(un, pt(0xFFE7C2AE, dedo))
    return GF.snap(s)


def mapa_luzes(t, k, semente=6):
    """A rua vira o bairro e depois a cidade: pontos ciano de 'futuro' em ruas cada vez mais numerosas (pull-out enorme).
    k 0–1 = afastamento (escala exponencial)."""
    s, cv = _fundo_azul(t, 9)
    esc = math.exp(-k * 4.2)            # 1 = uma rua; ~0,015 = a cidade
    passo = 220.0 * esc
    if passo < 3:
        passo = 3
    nx = int(OW / passo) + 2; ny = int(OH / passo) + 2
    cx, cy = OW / 2, OH / 2
    rua = borda(0xFF2A4A7A, max(1.0, 26 * esc), 0.6)
    lim = min(nx, 140)
    for i in range(-lim // 2, lim // 2 + 1):
        x = cx + i * passo; cv.drawLine(x, 0, x, OH, rua)
    for j in range(-min(ny, 240) // 2, min(ny, 240) // 2 + 1):
        y = cy + j * passo * 1.3; cv.drawLine(0, y, OW, y, rua)
    # pontos em oitavas: cada oitava cobre uma área 4× maior do mundo (a rua, o quarteirão, o bairro, a cidade)
    for j in range(6):
        ext = 1.3 * (4.0 ** j)                      # meia-largura do mundo coberta (em larguras de tela com esc = 1)
        for i in range(420):
            wx = (_hash(i, semente + 3 * j) - 0.5) * 2 * ext * OW; wy = (_hash(i, semente + 3 * j + 1) - 0.5) * 2 * ext * OH * 0.6
            x = cx + wx * esc; y = cy + wy * esc
            if not (-20 < x < OW + 20 and -20 < y < OH + 20):
                continue
            r = max(1.3, 10 * esc ** 0.5) * (0.6 + 0.4 * math.sin(t * 3 + i + j))
            g = pt(CIANO, 0.75); g.setMaskFilter(_blur(r)); cv.drawCircle(x, y, r * 1.6, g); cv.drawCircle(x, y, r * 0.5, pt(0xFFE8FFFF))
    return GF.snap(s)


def mao_objeto(t, k, fundo, luz=1.0):
    """Insert da visão: a mão de alguém segurando um objeto pequeno e escuro com uma luz vermelha piscando. A forma do
    objeto fica escondida pela mão, pela sombra e pela fumaça (o motivo não é revelado)."""
    s, cv = _surf(fundo)
    v = skia.Paint(Shader=skia.GradientShader.MakeRadial((OW * 0.5, OH * 0.5), OH * 0.6, [0x00000000, 0xEE000000])); cv.drawPaint(v)
    e = _sv(k); px, py = OW * 0.5, OH * 0.52 + (1 - e) * 60
    obj_ = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(px - 70, py - 120, 140, 170), 26, 26)
    cv.drawRRect(obj_, pt(0xFF0A0B0E))
    pisca = 1.0 if (t * 2.2) % 1.0 < 0.45 else 0.15
    g = pt(VERMELHO, 0.9 * pisca * luz); g.setMaskFilter(_blur(26)); cv.drawCircle(px + 20, py - 70, 46, g)
    cv.drawCircle(px + 20, py - 70, 9, pt(0xFFFFD0D0, pisca * luz))
    m = skia.Path()                                                        # a mão por cima (dedos fechados escondem a forma)
    m.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(px - 150, py - 30, 260, 210), 90, 90))
    for i in range(4):
        m.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(px - 160 + i * 62, py - 70, 58, 150), 28, 28))
    m.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(px - 120, py + 150, 190, 520), 80, 80))
    cv.drawPath(m, pt(0xFF0C0C0E))
    rim = borda(0xFFFF8A3A, 6, 0.7); rim.setMaskFilter(_blur(4)); cv.drawPath(m, rim)
    rim2 = borda(VERMELHO, 4, 0.5 * pisca * luz); rim2.setMaskFilter(_blur(6)); cv.drawPath(m, rim2)
    fumaca_tela(cv, t, 0.9, 13, escura=True)
    return GF.snap(s)


# ====================================================================== efeitos de tela
def falha(img, t, k=1.0, semente=0):
    """Falha ciano/vermelha: faixas deslocadas e separação de cor (algo estranho começa a acontecer)."""
    if k <= 0:
        return img
    out = img.copy(); H, W = img.shape[:2]; rng = np.random.default_rng(int(t * 30) + semente)
    d = int(10 * k)
    out[..., 0] = np.roll(img[..., 0], d, axis=1); out[..., 2] = np.roll(img[..., 2], -d, axis=1)
    for _ in range(int(8 * k)):
        y = rng.integers(0, H - 40); h = rng.integers(6, 40); dx = int(rng.integers(-60, 60) * k)
        out[y:y + h] = np.roll(out[y:y + h], dx, axis=1)
    tint = np.zeros_like(out, np.float32); tint[..., 1:] = 40 * k
    return np.clip(out.astype(np.float32) + tint * (rng.random() < 0.5), 0, 255).astype(np.uint8)


def sirene(cv, t, k=1.0):
    """Luz de sirene passando (azul e vermelho alternando), sem viatura em quadro."""
    if k <= 0:
        return
    fase = (t * 1.6) % 1.0
    for cor, x0, a in ((0xFF3060FF, -0.2, fase), (0xFFFF2A2A, 1.2, (fase + 0.5) % 1.0)):
        x = OW * (x0 + (0.9 if x0 < 0 else -0.9) * a)
        p = pt(cor, 0.32 * k * math.sin(math.pi * a)); p.setMaskFilter(_blur(260)); cv.drawCircle(x, OH * 0.4, 520, p)


def cacos_desfechos(cv, imgs, t, cx, cy, u, k=1.0):
    """Cacos de vidro flutuando à volta de alguém, cada um com um desfecho diferente (imagens de outros planos)."""
    for i, img in enumerate(imgs):
        a = 2 * math.pi * i / len(imgs) + 0.25 * t + 0.6; r = u * (2.4 + 0.3 * math.sin(t + i))
        x = cx + math.cos(a) * r * 0.75; y = cy + math.sin(a) * r * 1.05
        w = u * 1.25; h = u * 1.6
        pth = skia.Path(); pts = [(-0.5, -0.45), (0.35, -0.55), (0.55, 0.1), (0.2, 0.55), (-0.45, 0.4)]
        cv.save(); cv.translate(x, y); cv.rotate(12 * math.sin(t * 0.7 + i))
        for j, (px, py) in enumerate(pts):
            pth.moveTo(px * w, py * h) if j == 0 else pth.lineTo(px * w, py * h)
        pth.close()
        cv.save(); cv.clipPath(pth, doAntiAlias=True)
        im = cv2.resize(img, (int(w * 1.3), int(w * 1.3 * OH / OW)))
        sk = GF.skimg(im); cv.drawImage(sk, -im.shape[1] / 2, -im.shape[0] / 2, skia.SamplingOptions(), skia.Paint(Alphaf=0.85 * k))
        cv.drawPaint(pt(0xFF6FF3FF, 0.12 * k))
        cv.restore()
        g = borda(CIANO, 4, 0.8 * k); g.setMaskFilter(_blur(3)); cv.drawPath(pth, g); cv.drawPath(pth, borda(0xFFE8FFFF, 1.6, 0.9 * k))
        cv.restore()


def cartela_continua(img, t, k, ep=3):
    """Cartão 'CONTINUA NO EPISÓDIO N' (e a marca do canal, exatamente "MODO CURIOSO")."""
    if k <= 0:
        return img
    f = img.astype(np.float32) * (1 - 0.55 * _cl(k * 1.5)); s, cv = _surf(f.astype(np.uint8))
    e = pop(_cl(k * 1.8))
    centro(cv, "CONTINUA NO", OW / 2, OH * 0.40, 96 * e, BRANCO)
    fo = skia.Font(ROBOTO, 190 * e); txt = f"EPISÓDIO {ep}"; w = fo.measureText(txt)
    texto_contorno(cv, txt, OW / 2 - w / 2, OH * 0.40 + 190 * e, fo, AMARELO, w=22 * e)
    g = borda(CIANO, 8, 0.8 * _cl(k * 2)); g.setMaskFilter(_blur(6))
    cv.drawLine(OW * 0.18, OH * 0.40 + 240, OW * 0.18 + OW * 0.64 * _sv(k * 1.5), OH * 0.40 + 240, g)
    if k > 0.35:
        e2 = pop((k - 0.35) * 2.5); fo = skia.Font(ROBOTO, 84 * e2); w1, w2, esp = fo.measureText("MODO"), fo.measureText("CURIOSO"), fo.measureText(" ")
        x = OW / 2 - (w1 + esp + w2) / 2; y = OH * 0.62
        texto_contorno(cv, "MODO", x, y, fo, BRANCO, w=10); texto_contorno(cv, "CURIOSO", x + w1 + esp, y, fo, AMARELO, w=10)
    return GF.snap(s)
