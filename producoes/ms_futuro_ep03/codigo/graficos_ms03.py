#!/usr/bin/env python3
"""Minissérie "E se Matheus pudesse ver o futuro…", EP3: grafismo 2D próprio, além da linguagem da visão dos EPs 1 e 2
(graficos_ms01 e graficos_ms02, reaproveitados sem mudança). Planejamento aprovado pelo diretor em 12/12/2026.
- a visão "DIFERENTE": anel do toque BRANCO; dentro da visão, a cor passa do azul de sempre para um BRANCO-PÁLIDO parado
  (céu leitoso, sombras cinza-azuladas, pouca cor, sem aberração), a moldura oval fica branca e para de pulsar, os
  fragmentos de vidro ficam parados no ar;
- os prédios voltando ao normal: a imagem destruída é trocada pela inteira de baixo para cima, prédio a prédio, com uma
  linha de luz branca e cacos subindo para as janelas;
- inserts: o celular com a foto dos dois (polegar na frente da tela) que falha para o Rafael da visão; o pulso do relógio
  aceso BRANCO ou ciano (com o reflexo do Rafael no vidro); os dois relógios (o de agora, aceso, e o do futuro, rachado e
  apagado) em cacos de vidro; as duas mãos com os dois relógios; o olho do Matheus do futuro (rugas, olheira, pele mais
  apagada) com a explosão refletida.
Nada de marca de terceiros. A única marca legível é "MODO CURIOSO".
"""
import math, sys
from pathlib import Path
import numpy as np, cv2, skia

RAIZ = Path(__file__).resolve().parents[3]
for sub in ("ep02_presente_videogame", "ep08_clone", "ep12_muro_parte2", "ms_futuro_ep01", "ms_futuro_ep02"):
    sys.path.insert(0, str(RAIZ / "producoes" / sub / "codigo"))
import graficos_ep02 as GF                                       # noqa: E402
import graficos_ms01 as GM                                       # noqa: E402
import graficos_ms02 as G2                                       # noqa: E402
from graficos_ep02 import pt, borda, OW, OH                       # noqa: E402,F401
from graficos_ep08 import _blur                                  # noqa: E402

CIANO = GM.CIANO
BRANCO_FRIO = 0xFFEEF6FF
BRANCO_F = (0.93, 0.97, 1.0)
_cl, _sv, _hash, _surf = GM._cl, GM._sv, GM._hash, GM._surf

PELE_JOVEM = (0xFFC98A5E, 0xFFA96C44)
PELE_VELHO = (0xFFB98463, 0xFF946546)
MANGA_JOVEM = (0xFF6E1F2E, 0xFF57182A)
MANGA_VELHO = (0xFF7F4448, 0xFF62343A)


def _raio(H, W):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    return np.sqrt(((xx - W / 2) / (W * 0.47)) ** 2 + ((yy - H * 0.47) / (H * 0.4)) ** 2)


_R = {}


def raio_oval(H, W):
    if (H, W) not in _R:
        _R[(H, W)] = _raio(H, W)
    return _R[(H, W)]


# ====================================================================== a visão branca
def visao_branca(img, t, k=1.0, moldura=True, semente=4, t_parado=0.0):
    """A visão "diferente" (EP3): branco-pálido e PARADO. Pouca cor, sombras cinza-azuladas, altas luzes brancas e frias,
    névoa leitosa clara; moldura oval com borda branca fixa (não pulsa); os cacos de vidro param no ar (t_parado)."""
    if k <= 0:
        return img
    H, W = img.shape[:2]; f = img.astype(np.float32) / 255.0
    L = (0.299 * f[..., 0] + 0.587 * f[..., 1] + 0.114 * f[..., 2])[..., None]
    sh = np.array([0.36, 0.40, 0.46], np.float32); hi = np.array([0.97, 0.985, 1.0], np.float32)
    g = sh * (1 - L) + hi * L
    f2 = f * 0.64 + g * 0.36
    f2 = 0.03 + 0.97 * f2                                                                  # névoa leitosa: o preto nunca chega a preto
    r = raio_oval(H, W)
    e = np.clip((r - 0.45) / 0.5, 0, 1)[..., None] ** 1.3                                  # borda clareando (luz branca de dentro da visão)
    f2 = f2 * (1 - 0.22 * e) + np.array(BRANCO_F, np.float32) * 0.22 * e
    rng = np.random.default_rng(semente + 3)                                                # grão PARADO (o tempo não passa)
    f2 = f2 + rng.normal(0, 0.012, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1)[:H, :W]
    out = f * (1 - k) + np.clip(f2, 0, 1) * k
    if moldura:
        m = np.clip((r - 0.93) / 0.1, 0, 1)[..., None] * k
        out = out * (1 - m) + np.array([0.05, 0.055, 0.065], np.float32) * m
        anel = np.exp(-((r - 0.955) / 0.016) ** 2)[..., None] * k
        out = out + anel * np.array(BRANCO_F, np.float32) * 0.95
        glow = np.exp(-((r - 0.955) / 0.06) ** 2)[..., None] * k * 0.22
        out = out + glow * np.array(BRANCO_F, np.float32)
    img2 = (np.clip(out, 0, 1) * 255).astype(np.uint8)
    s, cv = _surf(img2)
    tt = t_parado
    for x, y, pts, vx, vy, a in GM._vidros(semente=semente):                                 # cacos de vidro parados no ar
        X = (x + vx * 30 * tt) % OW; Y = (y + vy * 22 * tt - 18 * tt) % OH; pth = skia.Path(); ang = tt * 0.6 * vx
        for j, (px, py) in enumerate(pts):
            qx = X + px * math.cos(ang) - py * math.sin(ang); qy = Y + px * math.sin(ang) + py * math.cos(ang)
            pth.moveTo(qx, qy) if j == 0 else pth.lineTo(qx, qy)
        pth.close(); cv.drawPath(pth, pt(0xFFFFFFFF, 0.10 * a * k)); cv.drawPath(pth, borda(0xFFFFFFFF, 2.0, 0.4 * a * k))
    return GF.snap(s)


def visao_transicao(img, t, kb, fogo=True):
    """Da visão azul de sempre (EP2: cor seletiva, fogo laranja) para a branca: kb 0 = azul, 1 = branca."""
    if kb <= 0:
        return G2.visao(img, t, 1.0, "medo") if fogo else GM.visao(img, t, 1.0, "neutro")
    if kb >= 1:
        return visao_branca(img, t, 1.0)
    a = G2.visao(img, t, 1.0, "medo") if fogo else GM.visao(img, t, 1.0, "neutro")
    b = visao_branca(img, t, 1.0)
    return (a.astype(np.float32) * (1 - kb) + b.astype(np.float32) * kb).astype(np.uint8)


# ====================================================================== os prédios voltando ao normal
def recompor(des, inteiro, k, semente=5):
    """A cidade destruída vira a inteira de BAIXO PARA CIMA, faixa a faixa (cada prédio no seu tempo), com uma linha de luz
    branca na emenda e cacos subindo de volta. k 0 → 1."""
    if k <= 0:
        return des
    if k >= 1:
        return inteiro
    H, W = des.shape[:2]
    n = 18; cols = np.array([_hash(i, semente) for i in range(n)], np.float32)
    xs = np.linspace(0, n - 1, W).astype(np.float32)
    atr = np.interp(xs, np.arange(n), cols)                                                  # atraso por coluna (prédio a prédio)
    atr = cv2.GaussianBlur(atr[None, :], (0, 0), W / 60)[0]
    lim = H * (1.15 - 1.45 * np.clip(k * 1.25 - 0.25 * atr, 0, 1))                          # a linha sobe
    yy = np.arange(H, dtype=np.float32)[:, None]
    m = np.clip((yy - lim[None, :]) / 28.0, 0, 1)
    out = des.astype(np.float32) * (1 - m[..., None]) + inteiro.astype(np.float32) * m[..., None]
    if k > 0.85:                                                                             # termina numa fusão limpa
        q = (k - 0.85) / 0.15; out = out * (1 - q) + inteiro.astype(np.float32) * q
    s, cv = _surf(np.clip(out, 0, 255).astype(np.uint8))
    pth = skia.Path(); step = 8
    for x in range(0, W + step, step):
        xx = min(W - 1, x); y = float(lim[xx])
        pth.moveTo(xx, y) if x == 0 else pth.lineTo(xx, y)
    a = 0.9 * (1 - _sv((k - 0.75) / 0.25))
    g = borda(BRANCO_FRIO, 18, 0.55 * a); g.setMaskFilter(_blur(12)); cv.drawPath(pth, g)
    cv.drawPath(pth, borda(0xFFFFFFFF, 3, 0.8 * a))
    for i in range(70):                                                                      # cacos subindo para as janelas
        x = W * _hash(i, semente + 7); y0 = float(lim[int(min(W - 1, x))])
        up = (0.1 + 0.6 * _hash(i, semente + 8)) * H * _sv(k * 1.2 - 0.2 * _hash(i, 9))
        y = y0 - up * 0.35; sz = 5 + 13 * _hash(i, semente + 9)
        if y < -20 or y > H:
            continue
        cv.save(); cv.translate(x, y); cv.rotate(400 * k * (_hash(i, 3) - 0.5))
        tri = skia.Path(); tri.moveTo(-sz, sz * 0.6); tri.lineTo(0, -sz); tri.lineTo(sz * 0.8, sz * 0.5); tri.close()
        cv.drawPath(tri, pt(0xFFFFFFFF, 0.35 * a)); cv.drawPath(tri, borda(0xFFFFFFFF, 1.5, 0.7 * a))
        cv.restore()
    return GF.snap(s)


# ====================================================================== pulsos e relógios
def _relogio_mostrador(cv, x, y, R, k_aceso=0.0, branco=0.0, rachado=False, t=0.0, giro=0.0):
    """Caixa e mostrador do relógio (sem número nem marca). rachado = o relógio do futuro: apagado, vidro rachado."""
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - R, y - R, x + R, y + R), R * 0.45, R * 0.45), pt(0xFF8E939A if rachado else 0xFFC9CED6))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - R, y - R, x + R, y + R), R * 0.45, R * 0.45), borda(0xFF5E636B if rachado else 0xFF8A9099, R * 0.04))
    cv.drawRect(skia.Rect.MakeLTRB(x + R - R * 0.03, y - R * 0.2, x + R + R * 0.15, y + R * 0.2), pt(0xFF7D828A if rachado else 0xFFAEB4BC))
    ri = R * 0.8
    if rachado:
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - ri, y - ri, x + ri, y + ri), ri * 0.4, ri * 0.4), pt(0xFF121A1D))
        cv.drawLine(x, y, x + ri * 0.1, y - ri * 0.5, borda(0xFF8C8C8C, ri * 0.08, 0.8))
        cv.drawLine(x, y, x - ri * 0.3, y + ri * 0.25, borda(0xFF8C8C8C, ri * 0.06, 0.8))
        for (x0, y0, x1, y1) in ((-0.9, -0.85, -0.1, -0.05), (-0.1, -0.05, 0.55, 0.3), (-0.1, -0.05, 0.2, -0.75), (-0.1, -0.05, -0.75, 0.45),
                                 (0.55, 0.3, 0.85, 0.15), (0.55, 0.3, 0.6, 0.8), (-0.75, 0.45, -0.85, 0.85)):
            cv.drawLine(x + ri * x0, y + ri * y0, x + ri * x1, y + ri * y1, borda(0xFFEAF0F4, ri * 0.035, 0.75))
        cv.drawLine(x - R * 0.9, y + R * 0.7, x - R * 0.3, y + R * 0.95, borda(0xFFD8D8D8, R * 0.025, 0.5))
        ref = skia.GradientShader.MakeLinear([(x - ri, y - ri), (x + ri, y + ri)], [0x33FFFFFF, 0x00FFFFFF])
        cv.save(); cv.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - ri, y - ri, x + ri, y + ri), ri * 0.4, ri * 0.4)); cv.drawPaint(skia.Paint(Shader=ref)); cv.restore()
        return
    base = (0.12, 0.31, 0.36); luz = tuple(GM.CIANO_F[i] * (1 - branco) + BRANCO_F[i] * branco for i in range(3)); kk = _cl(k_aceso)
    cor = tuple(base[i] * (1 - kk) + luz[i] * kk for i in range(3))
    if kk > 0.02:
        gl = skia.Paint(AntiAlias=True, Color=skia.Color4f(*luz, 0.6 * kk)); gl.setMaskFilter(_blur(R * 0.9))
        cv.drawCircle(x, y, R * (1.4 + 1.2 * kk), gl)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - ri, y - ri, x + ri, y + ri), ri * 0.4, ri * 0.4), skia.Paint(AntiAlias=True, Color=skia.Color4f(*cor, 1.0)))
    for i in range(12):
        a = math.radians(i * 30); r0 = ri * (0.78 if i % 3 else 0.7)
        cv.drawLine(x + math.cos(a) * r0, y + math.sin(a) * r0, x + math.cos(a) * ri * 0.88, y + math.sin(a) * ri * 0.88,
                    borda(0xFFEAF6F8, ri * (0.04 if i % 3 == 0 else 0.02), 0.8))
    ah = math.radians(-60 + 360 * giro / 12.0); am = math.radians(-90 + 360 * giro)
    cv.drawLine(x, y, x + math.cos(ah) * ri * 0.45, y + math.sin(ah) * ri * 0.45, borda(0xFFFFFFFF, ri * 0.085))
    cv.drawLine(x, y, x + math.cos(am) * ri * 0.7, y + math.sin(am) * ri * 0.7, borda(0xFFFFFFFF, ri * 0.055))
    cv.drawCircle(x, y, ri * 0.085, pt(0xFFF2C230))
    ref = skia.GradientShader.MakeLinear([(x - ri, y - ri), (x + ri, y + ri)], [0x66FFFFFF, 0x00FFFFFF])
    cv.save(); cv.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - ri, y - ri, x + ri, y + ri), ri * 0.4, ri * 0.4)); cv.drawPaint(skia.Paint(Shader=ref)); cv.restore()


def pulso(cv, x, y, ang, esc, pele, manga, rachado=False, k_aceso=0.0, branco=0.0, t=0.0, punho=True, comprimento=1300):
    """Antebraço com a mão e o relógio, no sistema do relogio_close do EP1 (o pulso no centro, a mão para +x).
    pele/manga = (cor, sombra). rachado = o relógio do futuro (pele mais apagada, manga desbotada, pulseira gasta)."""
    cv.save(); cv.translate(x, y); cv.scale(esc, esc); cv.rotate(ang)
    braco = skia.Path(); braco.moveTo(-comprimento, -175); braco.cubicTo(-600, -205, 200, -190, 360, -150); braco.lineTo(360, 150)
    braco.cubicTo(200, 190, -600, 210, -comprimento, 190); braco.close()
    cv.drawPath(braco, pt(pele[0])); cv.save(); cv.clipPath(braco); cv.drawRect(skia.Rect.MakeLTRB(-comprimento - 100, 60, 500, 260), pt(pele[1], 0.8)); cv.restore()
    if rachado:                                                       # pele mais vivida: veias e manchas leves
        for i in range(3):
            v = skia.Path(); y0 = -60 + 50 * i; v.moveTo(-700, y0); v.cubicTo(-400, y0 - 30, -150, y0 + 25, 150, y0 - 10)
            cv.drawPath(v, borda(pele[1], 9, 0.45))
        for i in range(6):
            cv.drawCircle(-900 + 260 * i * _hash(i, 2) + 120 * i, -90 + 160 * _hash(i, 3), 14 + 10 * _hash(i, 4), pt(pele[1], 0.35))
    mao = skia.Path(); mao.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(330, -190, 720, 200), 150, 160)); cv.drawPath(mao, pt(pele[0]))
    if punho:
        for i in range(4):
            cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(640, -170 + i * 90, 770, -90 + i * 90), 40, 40), pt(pele[0]))
            cv.drawLine(650, -92 + i * 90, 740, -92 + i * 90, borda(pele[1], 6, 0.7))
            cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(735, -160 + i * 90, 768, -120 + i * 90), 14, 14), pt(0xFFF0D6C4, 0.75))   # unhas
    cv.drawRect(skia.Rect.MakeLTRB(-comprimento - 200, -260, -comprimento + 180, 280), pt(manga[0]))
    cv.drawRect(skia.Rect.MakeLTRB(-comprimento + 150, -260, -comprimento + 190, 280), pt(manga[1]))
    cor_puls = 0xFF17181C if not rachado else 0xFF26272B
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-60, -230, 130, 230), 30, 30), pt(cor_puls))
    for i in range(7):
        cv.drawLine(-50, -200 + i * 66, 120, -200 + i * 66, borda(0xFF2A2C33 if not rachado else 0xFF3A3B40, 5, 0.9))
    for i, dy in enumerate((-14, 0, 14)):                             # pulseira de cordão (o vermelho desbota no futuro)
        c0 = (0xFF7D4A44 if i != 1 else 0xFF93605A) if rachado else (0xFFC0392B if i != 1 else 0xFFE0574A)
        cv.drawLine(-200 + dy, -200, -200 + dy, 200, borda(c0, 12))
    _relogio_mostrador(cv, 35, 0, 205, k_aceso, branco, rachado, t)
    cv.restore()


def relogio_close(t, k_aceso=0.0, branco=0.0, zoom=1.0, reflexo=None, reflexo_a=0.0, fundo=None, noite=0.0):
    """O insert do pulso do Matheus (o mesmo do EP1) com a luz BRANCA ou ciano e, opcionalmente, o reflexo de alguém no vidro."""
    s, cv = _surf(fundo)
    if fundo is None:
        g = skia.GradientShader.MakeLinear([(0, 0), (0, OH)], [0xFF3B5470 if noite < 0.5 else 0xFF16142E, 0xFF0C0A16]); cv.drawPaint(skia.Paint(Shader=g))
    pulso(cv, OW / 2, OH * 0.5, -28, zoom, PELE_JOVEM, MANGA_JOVEM, k_aceso=k_aceso, branco=branco, t=t)
    if reflexo is not None and reflexo_a > 0:
        a = math.radians(-28); cx = OW / 2 + 35 * zoom * math.cos(a); cy = OH * 0.5 + 35 * zoom * math.sin(a)
        ri = 205 * 0.8 * zoom; rr = int(ri)
        im = cv2.resize(reflexo, (2 * rr, int(2 * rr * reflexo.shape[0] / reflexo.shape[1])))
        hh = im.shape[0]; im = cv2.flip(im[max(0, hh // 2 - rr):hh // 2 + rr], 1)
        cv.save(); cv.translate(cx, cy); cv.rotate(-28)
        cv.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-ri, -ri, ri, ri), ri * 0.4, ri * 0.4))
        p = skia.Paint(Alphaf=reflexo_a); p.setBlendMode(skia.BlendMode.kScreen)
        cv.drawImage(GF.skimg(im), -rr, -im.shape[0] / 2, skia.SamplingOptions(), p)
        cv.restore()
    return GF.snap(s)


def maos_relogios(t, k_jovem=0.3, k_velho=1.0, fundo=None):
    """As duas mãos: a do Matheus (de baixo, pela esquerda, relógio aceso fraco) e a do Matheus do futuro por cima (pela
    direita, relógio rachado e apagado), lado a lado. k_velho = a mão do futuro chegando."""
    s, cv = _surf(fundo)
    if fundo is None:
        cv.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((OW * 0.5, OH * 0.48), OH * 0.75, [0xFFE9EEF2, 0xFFA9B3BC])))
    pulso(cv, OW * 0.42, OH * 0.6, -18, 0.62, PELE_JOVEM, MANGA_JOVEM, k_aceso=k_jovem, branco=0.0, t=t)
    if k_velho > 0:
        dx = (1 - _sv(k_velho)) * OW * 0.5
        cv.save(); cv.translate(OW * 0.6 + dx, OH * 0.4); cv.scale(-1, 1)
        pulso(cv, 0, 0, -18, 0.62, PELE_VELHO, MANGA_VELHO, rachado=True, t=t)
        cv.restore()
    return GF.snap(s)


def dois_relogios(t, k=1.0, k_aceso=1.0, branco=0.0):
    """Os dois relógios flutuando em cacos de vidro num fundo escuro: o de agora (aceso) e o do futuro (rachado, apagado)."""
    s, cv = G2._fundo_azul(t, 6)
    cv.drawPaint(pt(0xFF000000, 0.35))
    for i, (rach, x, y, ang) in enumerate(((False, OW * 0.36, OH * 0.44, -14), (True, OW * 0.66, OH * 0.56, 18))):
        e = GF.pop(_cl(k * 1.6 - 0.25 * i)); fl = 18 * math.sin(t * 1.3 + i * 2)
        if e <= 0:
            continue
        cv.save(); cv.translate(x, y + fl); cv.rotate(ang + 4 * math.sin(t * 0.9 + i)); cv.scale(e, e)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-95, -330, 95, 330), 30, 30), pt(0xFF17181C if not rach else 0xFF26272B))
        for j in range(10):
            cv.drawLine(-85, -300 + j * 66, 85, -300 + j * 66, borda(0xFF2A2C33, 5, 0.9))
        _relogio_mostrador(cv, 0, 0, 205, 0.0 if rach else k_aceso, branco, rach, t)
        cv.restore()
    for i in range(34):                                                                     # cacos de vidro em volta
        x = OW * _hash(i, 21); y = OH * _hash(i, 22) + 25 * math.sin(t * 0.8 + i); sz = 18 + 60 * _hash(i, 23)
        cv.save(); cv.translate(x, y); cv.rotate(360 * _hash(i, 24) + 20 * t * (_hash(i, 25) - 0.5))
        tri = skia.Path(); tri.moveTo(-sz, sz * 0.5); tri.lineTo(sz * 0.1, -sz); tri.lineTo(sz * 0.9, sz * 0.6); tri.close()
        cv.drawPath(tri, pt(0xFFDFFBFF, 0.08 * k)); cv.drawPath(tri, borda(CIANO if i % 3 else 0xFFFFFFFF, 2, 0.4 * k))
        cv.restore()
    return GF.snap(s)


# ====================================================================== celular com a foto
def celular_foto(t, foto, foto2=None, k_falha=0.0, fundo=None, zoom=1.0):
    """O celular na mão, de perto, no quarto escuro: a tela com a foto dos dois (polegar na FRENTE da tela, como o MN.Celular);
    k_falha > 0 = a foto falha (ciano) e mostra foto2 por um instante (o Rafael sujo de poeira da visão)."""
    s, cv = _surf(fundo)
    if fundo is None:
        cv.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((OW * 0.5, OH * 0.5), OH * 0.7, [0xFF2A3346, 0xFF07090F])))
    cv.save(); cv.translate(OW * 0.5, OH * 0.52); cv.scale(zoom, zoom); cv.rotate(-6)
    w, h = 640, 1240
    gl = pt(0xFFBFD8FF, 0.35); gl.setMaskFilter(_blur(120)); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2 - 60, -h / 2 - 60, w + 120, h + 120), 120, 120), gl)
    pele = PELE_JOVEM
    mao = skia.Path(); mao.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w * 0.62, h * 0.08, w * 1.24, h * 0.75), 260, 260)); cv.drawPath(mao, pt(pele[0]))
    for i in range(3):                                                                      # dedos atrás do aparelho, do lado direito
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(w * 0.42, -h * 0.05 + i * 150, 140, 120), 55, 55), pt(pele[0]))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(w * 0.42 + 92, -h * 0.05 + i * 150 + 22, 40, 70), 18, 18), pt(0xFFF0D6C4, 0.7))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), 70, 70), pt(0xFF15161B))
    tw, th = w * 0.9, h * 0.92
    im = foto
    if foto2 is not None and k_falha > 0.5:
        im = foto2
    im = cv2.resize(im, (int(tw), int(tw * im.shape[0] / im.shape[1])))
    hh = im.shape[0]; y0 = max(0, (hh - int(th)) // 2); im = im[y0:y0 + int(th)]
    if k_falha > 0:
        im = G2.falha(im, t, k_falha)
    cv.save(); cv.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-tw / 2, -th / 2, tw, th), 50, 50))
    cv.drawImage(GF.skimg(im), -tw / 2, -th / 2); cv.restore()
    ref = skia.GradientShader.MakeLinear([(-tw / 2, -th / 2), (tw / 2, th / 2)], [0x22FFFFFF, 0x00FFFFFF]); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-tw / 2, -th / 2, tw, th), 50, 50), skia.Paint(Shader=ref))
    # o polegar na frente da tela (pela esquerda, de baixo)
    pol = skia.Path(); pol.moveTo(-w * 0.62, h * 0.32); pol.cubicTo(-w * 0.45, h * 0.12, -w * 0.25, h * 0.08, -w * 0.12, h * 0.16)
    pol.cubicTo(-w * 0.05, h * 0.22, -w * 0.12, h * 0.3, -w * 0.25, h * 0.33); pol.cubicTo(-w * 0.4, h * 0.38, -w * 0.52, h * 0.45, -w * 0.62, h * 0.5); pol.close()
    cv.drawPath(pol, pt(pele[0])); cv.drawPath(pol, borda(pele[1], 8, 0.6))
    cv.drawOval(skia.Rect.MakeXYWH(-w * 0.2, h * 0.135, 70, 46), pt(0xFFF0D6C4, 0.8))
    cv.restore()
    return GF.snap(s)


# ====================================================================== o olho do Matheus do futuro
def olho_velho(t, reflexo=None, mergulho=0.0, abertura=0.82):
    """Super close do olho do Matheus do futuro: o mesmo olho do Matheus, com pele mais apagada, olheira funda, rugas no canto
    (pés de galinha) e sobrancelha grisalha por cima; a explosão refletida na íris."""
    img = GM.olho_close(t, abertura=abertura, susto=False, reflexo=reflexo, mergulho=mergulho, pele=PELE_VELHO, vermelho=0.25)
    s, cv = _surf(img)
    cx, cy = OW * 0.5, OH * 0.47; W2 = 430; H2 = 215 * (0.15 + 0.85 * abertura)
    for i in range(4):                                                                      # pés de galinha (canto de fora)
        a = math.radians(-28 + 20 * i); r0 = W2 * 1.08
        p = skia.Path(); p.moveTo(cx + math.cos(a) * r0, cy + math.sin(a) * r0 * 0.6)
        p.cubicTo(cx + math.cos(a) * (r0 + 80), cy + math.sin(a) * (r0 * 0.6 + 40), cx + math.cos(a) * (r0 + 150), cy + math.sin(a) * (r0 * 0.6 + 60),
                  cx + math.cos(a) * (r0 + 220), cy + math.sin(a) * (r0 * 0.6 + 95))
        cv.drawPath(p, borda(PELE_VELHO[1], 10, 0.7))
    for j in range(2):                                                                      # olheira funda (duas linhas)
        ol = skia.Path(); yb = cy + H2 * 1.05 + 70 + 70 * j
        ol.moveTo(cx - W2 * 0.85, yb - 40); ol.cubicTo(cx - W2 * 0.3, yb + 50, cx + W2 * 0.4, yb + 55, cx + W2 * 0.95, yb - 30)
        g = borda(PELE_VELHO[1], 26 - 10 * j, 0.55 - 0.15 * j); g.setMaskFilter(_blur(8)); cv.drawPath(ol, g)
    sob = skia.Path(); sob.moveTo(cx - W2 * 1.15, cy - H2 * 2.2 - 210); sob.cubicTo(cx - W2 * 0.4, cy - H2 * 2.6 - 300, cx + W2 * 0.5, cy - H2 * 2.5 - 300, cx + W2 * 1.2, cy - H2 * 2.0 - 230)
    sp = borda(0xFF8F8A85, 95); sp.setStrokeCap(skia.Paint.kRound_Cap); cv.drawPath(sob, sp)      # sobrancelha grisalha
    for i in range(26):
        f = i / 25; x = cx - W2 * 1.1 + 2.3 * W2 * f; y = cy - H2 * 2.25 - 210 - 290 * 4 * f * (1 - f) * 0.85
        cv.drawLine(x, y + 20, x + 30, y - 25, borda(0xFFC2BDB6 if i % 3 else 0xFF6B6661, 6, 0.8))
    return GF.snap(s)
