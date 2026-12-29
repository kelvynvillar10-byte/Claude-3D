#!/usr/bin/env python3
"""Minissérie "E se Matheus pudesse ver o futuro…", EP1: grafismo 2D próprio (a linguagem da VISÃO DO FUTURO, que se repete
nos 4 episódios).
- toque: anel ciano com faíscas no ponto de contato; luz que sobe do relógio pelo braço;
- relógio: insert do pulso com o mostrador acendendo (e os ponteiros girando até a noite);
- olho: super close desenhado (estilo do rosto v24), com a visão refletida na íris e o MERGULHO na pupila;
- dentro da visão: moldura oval escura com borda ciano pulsando, cor própria (sombras azul-petróleo, altas luzes ciano,
  tinta vermelha no medo, dourada na alegria), aberração cromática, grão, fragmentos de vidro flutuando;
- saída: a imagem racha em estilhaços que voltam para o relógio, com clarão;
- transição especial "tela rasgando como vidro" (no máximo 2 no episódio); rebobinar (riscos e falhas, sem texto);
- tela dividida esquerda × direita com linha de luz; vislumbre borrado (toques em desconhecidos);
- pistola GENÉRICA escura (desenho próprio, sem marca nem modelo real), a mão que saca na visão (em sombra, sem rosto
  nem manga); carro 3D da visão (sprite do turntable do Blender) com fumaça dos pneus; cartão "CONTINUA NO EPISÓDIO 2".
Nada de marca de terceiros. A única marca legível é "MODO CURIOSO".
"""
import math, sys
from pathlib import Path
import numpy as np, cv2, skia

RAIZ = Path(__file__).resolve().parents[3]
for sub in ("ep02_presente_videogame", "ep08_clone", "ep12_muro_parte2", "ep06_superpoderes_parte2"):
    sys.path.insert(0, str(RAIZ / "producoes" / sub / "codigo"))
import graficos_ep02 as GF                                       # noqa: E402
import graficos_ep12 as GX                                       # noqa: E402
from graficos_ep02 import pt, borda, pop, centro, texto_contorno, ROBOTO, NUNITO, AMARELO, BRANCO, OW, OH   # noqa: E402,F401
from graficos_ep08 import _blur                                  # noqa: E402

CIANO = 0xFF6FF3FF
CIANO_F = (0.44, 0.95, 1.0)


def _cl(x):
    return min(1.0, max(0.0, x))


def _sv(x):
    x = _cl(x); return x * x * (3 - 2 * x)


def _hash(i, s=0):
    return (math.sin(i * 127.1 + s * 311.7) * 43758.5453) % 1.0


def _surf(img=None):
    s = skia.Surface(OW, OH); cv = s.getCanvas()
    if img is not None:
        cv.drawImage(GF.skimg(img), 0, 0)
    return s, cv


# ====================================================================== toque
def anel_toque(cv, x, y, u, t, k=1.0, cor=CIANO):
    """Anel de luz no ponto de contato: 3 ondas que se abrem, brilho no centro e faíscas saindo. u = escala (px)."""
    if k <= 0:
        return
    for i in range(3):
        f = _cl(k * 1.6 - i * 0.22)
        if f <= 0:
            continue
        r = u * (0.15 + 1.6 * f); a = (1 - f) * 0.9
        p = borda(cor, max(2.0, u * 0.05 * (1 - f) + 2), a); cv.drawCircle(x, y, r, p)
        g = borda(cor, u * 0.16, a * 0.35); g.setMaskFilter(_blur(u * 0.08)); cv.drawCircle(x, y, r, g)
    gl = pt(cor, 0.85 * (1 - _cl(k - 0.6) / 0.4 * 0.7)); gl.setMaskFilter(_blur(u * 0.25))
    cv.drawCircle(x, y, u * (0.25 + 0.25 * pop(_cl(k * 3))), gl)
    cv.drawCircle(x, y, u * 0.09 * pop(_cl(k * 3)), pt(0xFFFFFFFF, 0.95))
    for i in range(18):                                  # faíscas
        ang = 2 * math.pi * _hash(i, 1); sp = 0.6 + 0.9 * _hash(i, 2); f = _cl(k * 1.4 - 0.05 * _hash(i, 3))
        if f <= 0 or f >= 1:
            continue
        r0 = u * (0.2 + 1.5 * sp * f); r1 = r0 + u * 0.22 * (1 - f)
        cv.drawLine(x + math.cos(ang) * r0, y + math.sin(ang) * r0, x + math.cos(ang) * r1, y + math.sin(ang) * r1,
                    borda(0xFFFFFFFF if i % 3 == 0 else cor, max(1.5, u * 0.025), 1 - f))


def luz_braco(cv, a, b, k, u):
    """O ciano sobe do relógio (a) pelo braço até o ombro (b)."""
    if k <= 0:
        return
    m = (a[0] + (b[0] - a[0]) * _sv(k), a[1] + (b[1] - a[1]) * _sv(k))
    p = borda(CIANO, u * 0.12, 0.45); p.setMaskFilter(_blur(u * 0.08)); p.setStrokeCap(skia.Paint.kRound_Cap)
    cv.drawLine(a[0], a[1], m[0], m[1], p)
    cv.drawLine(a[0], a[1], m[0], m[1], borda(0xFFE8FFFF, u * 0.025, 0.7))
    gl = pt(CIANO, 0.7); gl.setMaskFilter(_blur(u * 0.18)); cv.drawCircle(m[0], m[1], u * 0.16, gl)


def luz_rosto(cv, x, y, u, k):
    """O rosto iluminado por baixo pelo ciano do relógio."""
    if k <= 0:
        return
    p = pt(CIANO, 0.32 * k); p.setBlendMode(skia.BlendMode.kScreen); p.setMaskFilter(_blur(u * 0.5))
    cv.drawOval(skia.Rect.MakeXYWH(x - u * 0.8, y - u * 0.2, u * 1.6, u * 1.4), p)


# ====================================================================== relógio
def relogio_close(t, k_aceso=0.0, giro=0.0, noite=0.0, fundo=None, ox=0.0, oy=0.0, zoom=1.0, vermelho=0.0):
    """Insert do pulso esquerdo do Matheus com o relógio (desenho no tamanho da tela).
    giro: voltas extras dos ponteiros (0 = hora normal); noite: o vidro reflete o céu escurecendo; vermelho: pisca de alerta."""
    s, cv = _surf(fundo)
    if fundo is None:
        top = (0xFF3B5470, 0xFF16142E); g = skia.GradientShader.MakeLinear([(0, 0), (0, OH)], [top[0] if noite < 0.5 else top[1], 0xFF0C0A16])
        cv.drawPaint(skia.Paint(Shader=g))
    cv.save(); cv.translate(OW / 2 + ox, OH * 0.5 + oy); cv.scale(zoom, zoom); cv.rotate(-28)
    pele, pele_s = 0xFFC98A5E, 0xFFA96C44
    # antebraço (sai do canto) e a mão fechada
    braco = skia.Path(); braco.moveTo(-1300, -175); braco.cubicTo(-600, -205, 200, -190, 360, -150); braco.lineTo(360, 150)
    braco.cubicTo(200, 190, -600, 210, -1300, 190); braco.close()
    cv.drawPath(braco, pt(pele)); sh = pt(pele_s, 0.8); cv.save(); cv.clipPath(braco); cv.drawRect(skia.Rect.MakeLTRB(-1400, 60, 500, 260), sh); cv.restore()
    mao = skia.Path(); mao.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(330, -190, 720, 200), 150, 160)); cv.drawPath(mao, pt(pele))
    for i in range(4):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(640, -170 + i * 90, 770, -90 + i * 90), 40, 40), pt(pele))
        cv.drawLine(650, -92 + i * 90, 740, -92 + i * 90, borda(pele_s, 6, 0.7))
    # manga vinho no canto
    cv.drawRect(skia.Rect.MakeLTRB(-1500, -260, -1120, 280), pt(0xFF6E1F2E)); cv.drawRect(skia.Rect.MakeLTRB(-1150, -260, -1110, 280), pt(0xFF57182A))
    # pulseira e caixa
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-60, -230, 130, 230), 30, 30), pt(0xFF17181C))
    for i in range(7):
        cv.drawLine(-50, -200 + i * 66, 120, -200 + i * 66, borda(0xFF2A2C33, 5, 0.9))
    R = 205
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(35 - R, -R, 35 + R, R), R * 0.45, R * 0.45), pt(0xFFC9CED6))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(35 - R, -R, 35 + R, R), R * 0.45, R * 0.45), borda(0xFF8A9099, 8))
    cv.drawRect(skia.Rect.MakeLTRB(35 + R - 6, -40, 35 + R + 30, 40), pt(0xFFAEB4BC))          # coroa
    ri = R * 0.8; base = (0.12, 0.31, 0.36); luz = CIANO_F; kk = _cl(k_aceso)
    pisca = vermelho * (0.5 + 0.5 * math.sin(t * 28))
    cor = tuple(base[i] * (1 - kk) + luz[i] * kk for i in range(3))
    cor = tuple(cor[i] * (1 - pisca) + (1.0, 0.18, 0.2)[i] * pisca for i in range(3))
    if kk > 0.02 or pisca > 0.02:
        gl = skia.Paint(AntiAlias=True, Color=skia.Color4f(*cor, 0.65 * max(kk, pisca))); gl.setMaskFilter(_blur(R * 0.9))
        cv.drawCircle(35, 0, R * (1.4 + 1.2 * max(kk, pisca)), gl)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(35 - ri, -ri, 35 + ri, ri), ri * 0.4, ri * 0.4), skia.Paint(AntiAlias=True, Color=skia.Color4f(*cor, 1.0)))
    for i in range(12):                                                                          # marcas (sem número)
        a = math.radians(i * 30); r0 = ri * (0.78 if i % 3 else 0.7)
        cv.drawLine(35 + math.cos(a) * r0, math.sin(a) * r0, 35 + math.cos(a) * ri * 0.88, math.sin(a) * ri * 0.88, borda(0xFFEAF6F8, 6 if i % 3 == 0 else 3, 0.8))
    ah = math.radians(-60 + 360 * giro / 12.0 + 90 * 0); am = math.radians(-90 + 360 * giro)
    cv.drawLine(35, 0, 35 + math.cos(ah) * ri * 0.45, math.sin(ah) * ri * 0.45, borda(0xFFFFFFFF, 14))
    cv.drawLine(35, 0, 35 + math.cos(am) * ri * 0.7, math.sin(am) * ri * 0.7, borda(0xFFFFFFFF, 9))
    cv.drawCircle(35, 0, 14, pt(0xFFF2C230))
    # reflexo do céu no vidro (dia → noite)
    ref = skia.GradientShader.MakeLinear([(35 - ri, -ri), (35 + ri, ri)], [0x66FFFFFF if noite < 0.5 else 0x443A2E7A, 0x00FFFFFF])
    cv.save(); cv.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(35 - ri, -ri, 35 + ri, ri), ri * 0.4, ri * 0.4))
    cv.drawPaint(skia.Paint(Shader=ref)); cv.drawRect(skia.Rect.MakeLTRB(35 - ri, -ri, 35 + ri, -ri * 0.4), pt(skia.Color4f(0.16, 0.12, 0.35, 0.35 * noite)))
    cv.restore()
    cv.restore()
    return GF.snap(s)


# ====================================================================== olho
def olho_close(t, abertura=1.0, susto=False, reflexo=None, mergulho=0.0, vermelho=0.0, ciano=0.0, pele=(0xFFC98A5E, 0xFFA96C44),
               iris_cor=0xFF5A3420, olhar=(0.0, 0.0)):
    """Super close do olho direito (desenho do tamanho da tela, no estilo do rosto v24 chamativo: branco visível, íris grande
    com anel, dois brilhos, pálpebra grossa). reflexo = imagem (RGB) refletida na íris. mergulho 0..1 = zoom para dentro
    da pupila (no fim, a pupila cobre a tela). vermelho/ciano = luz no rosto."""
    s, cv = _surf()
    z = math.exp(mergulho * math.log(26.0)); cx, cy = OW * 0.5 + olhar[0] * 60, OH * 0.47 + olhar[1] * 40
    cv.drawPaint(pt(pele[0]))
    g = skia.GradientShader.MakeRadial((OW * 0.5, OH * 0.45), OH * 0.7, [0x00000000, 0x55301810]); cv.drawPaint(skia.Paint(Shader=g))
    cv.save(); cv.translate(cx, cy); cv.scale(z, z); cv.translate(-cx, -cy)
    W2 = 430; H2 = (300 if susto else 215) * (0.15 + 0.85 * abertura)
    olho = skia.Path(); olho.moveTo(cx - W2, cy + 10); olho.cubicTo(cx - W2 * 0.55, cy - H2 * 1.25, cx + W2 * 0.55, cy - H2 * 1.25, cx + W2, cy - 8)
    olho.cubicTo(cx + W2 * 0.55, cy + H2 * 1.05, cx - W2 * 0.55, cy + H2 * 1.05, cx - W2, cy + 10); olho.close()
    sb = pt(pele[1], 0.9); sb.setMaskFilter(_blur(30)); cv.drawPath(olho, sb)
    cv.drawPath(olho, pt(0xFFF6F2EC))
    cv.save(); cv.clipPath(olho)
    ri = 175 if not susto else 135; ix, iy = cx + olhar[0] * 90, cy + 8 + olhar[1] * 50
    cv.drawRect(skia.Rect.MakeLTRB(cx - W2, cy - H2 * 1.3, cx + W2, cy - H2 * 0.55), pt(0x22402010))      # sombra da pálpebra no branco
    cv.drawCircle(ix, iy, ri, pt(iris_cor))
    gi = skia.GradientShader.MakeRadial((ix, iy), ri, [0xFF8A5634, 0xFF5A3420, 0xFF2A140A], [0.0, 0.7, 1.0]); cv.drawCircle(ix, iy, ri, skia.Paint(AntiAlias=True, Shader=gi))
    for i in range(36):                                                                         # fibras da íris
        a = math.radians(i * 10 + 3); cv.drawLine(ix + math.cos(a) * ri * 0.45, iy + math.sin(a) * ri * 0.45, ix + math.cos(a) * ri * 0.92,
                                                  iy + math.sin(a) * ri * 0.92, borda(0xFFB07A4E, 3, 0.35))
    cv.drawCircle(ix, iy, ri, borda(0xFF1A0C06, 14))                                            # anel
    if reflexo is not None:                                                                     # a visão refletida na íris
        rr = int(ri * 0.95); im = cv2.resize(reflexo, (2 * rr, int(2 * rr * reflexo.shape[0] / reflexo.shape[1])))
        im = cv2.flip(im, 1); hh = im.shape[0]; im = im[max(0, hh // 2 - rr):hh // 2 + rr]
        cv.save(); pth = skia.Path(); pth.addCircle(ix, iy, ri * 0.93); cv.clipPath(pth)
        cv.drawImage(GF.skimg(im), ix - rr, iy - im.shape[0] / 2, skia.SamplingOptions(), skia.Paint(Alphaf=0.55))
        cv.restore()
    rp = ri * (0.42 if not susto else 0.3); cv.drawCircle(ix, iy, rp, pt(0xFF070505))
    if reflexo is not None:
        rr = int(rp * 0.95); im = cv2.resize(cv2.flip(reflexo, 1), (2 * rr, 2 * rr))
        cv.save(); pth = skia.Path(); pth.addCircle(ix, iy, rp * 0.92); cv.clipPath(pth)
        cv.drawImage(GF.skimg(im), ix - rr, iy - rr, skia.SamplingOptions(), skia.Paint(Alphaf=0.35 + 0.65 * _cl(mergulho * 1.5)))
        cv.restore()
    cv.drawCircle(ix - ri * 0.42, iy - ri * 0.45, ri * 0.24, pt(0xFFFFFFFF, 0.95))                 # dois brilhos
    cv.drawCircle(ix + ri * 0.38, iy + ri * 0.3, ri * 0.1, pt(0xFFFFFFFF, 0.8))
    cv.restore()
    lid = borda(0xFF1E120C, 34); lid.setStrokeCap(skia.Paint.kRound_Cap)
    top = skia.Path(); top.moveTo(cx - W2, cy + 10); top.cubicTo(cx - W2 * 0.55, cy - H2 * 1.25, cx + W2 * 0.55, cy - H2 * 1.25, cx + W2, cy - 8)
    cv.drawPath(top, lid)
    for i in range(7):                                                                          # cílios
        f = 0.25 + 0.09 * i; bx = cx - W2 + 2 * W2 * f; by = cy - H2 * 1.25 * 3 * f * (1 - f) * 0.98
        cv.drawLine(bx, by, bx + (f - 0.5) * 70 + 18, by - 55, borda(0xFF1E120C, 12))
    dobra = skia.Path(); dobra.moveTo(cx - W2 * 0.85, cy - H2 * 0.9 - 60); dobra.cubicTo(cx - W2 * 0.3, cy - H2 * 1.5 - 90, cx + W2 * 0.4, cy - H2 * 1.45 - 90, cx + W2 * 0.9, cy - H2 * 0.8 - 60)
    cv.drawPath(dobra, borda(pele[1], 16, 0.7))
    sob = skia.Path(); sob.moveTo(cx - W2 * 1.15, cy - H2 * 2.2 - 210); sob.cubicTo(cx - W2 * 0.4, cy - H2 * 2.6 - 300 + (60 if susto else 0), cx + W2 * 0.5,
                                                                                     cy - H2 * 2.5 - 300 + (60 if susto else 0), cx + W2 * 1.2, cy - H2 * 2.0 - 230)
    sp = borda(0xFF2A1A14, 95); sp.setStrokeCap(skia.Paint.kRound_Cap); cv.drawPath(sob, sp)                            # sobrancelha grossa
    cv.restore()
    if ciano > 0:
        p = pt(CIANO, 0.3 * ciano); p.setBlendMode(skia.BlendMode.kScreen)
        p.setShader(skia.GradientShader.MakeLinear([(0, OH), (0, OH * 0.4)], [0xFF6FF3FF, 0x006FF3FF])); cv.drawPaint(p)
    if vermelho > 0:
        p = skia.Paint(Shader=skia.GradientShader.MakeLinear([(OW, 0), (0, OH * 0.6)], [0xFFFF2A2A, 0x00FF2A2A])); p.setAlphaf(0.35 * vermelho)
        p.setBlendMode(skia.BlendMode.kScreen); cv.drawPaint(p)
    img = GF.snap(s)
    if mergulho > 0.55:                                                                          # a pupila já cobre a tela: a visão aparece
        k = _sv((mergulho - 0.55) / 0.45)
        if reflexo is not None:
            img = (img * (1 - k) + cv2.resize(reflexo, (OW, OH)) * k).astype(np.uint8)
    if mergulho > 0:                                                                              # onda de distorção
        img = onda(img, mergulho)
    return img


def onda(img, k, cx=0.5, cy=0.47):
    """Distorção radial em onda (a entrada na pupila)."""
    if k <= 0.01:
        return img
    H, W = img.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = xx - W * cx, yy - H * cy; r = np.sqrt(dx * dx + dy * dy) + 1e-3
    a = 22.0 * math.sin(math.pi * _cl(k)) * np.sin(r / 38.0 - k * 18.0)
    return cv2.remap(img, xx + dx / r * a, yy + dy / r * a, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


# ====================================================================== dentro da visão
_VID = {}


def _vidros(n=26, semente=4):
    if semente not in _VID:
        r = np.random.default_rng(semente); L = []
        for i in range(n):
            x, y = r.uniform(0, OW), r.uniform(0, OH); s = r.uniform(18, 70); pts = []
            for j in range(r.integers(3, 6)):
                a = 2 * math.pi * j / 5 + r.uniform(-0.4, 0.4); pts.append((math.cos(a) * s * r.uniform(0.5, 1.1), math.sin(a) * s * r.uniform(0.5, 1.1)))
            L.append((x, y, pts, r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0.3, 1.0)))
        _VID[semente] = L
    return _VID[semente]


def visao(img, t, k=1.0, tom="medo", moldura=True, semente=4):
    """A cor e a moldura da visão do futuro. tom: 'medo' (vermelho nas bordas), 'alegria' (dourado), 'neutro'."""
    if k <= 0:
        return img
    H, W = img.shape[:2]; f = img.astype(np.float32) / 255.0
    L = (0.299 * f[..., 0] + 0.587 * f[..., 1] + 0.114 * f[..., 2])[..., None]
    sh = np.array([0.04, 0.2, 0.26], np.float32); hi = np.array([0.72, 1.0, 1.0], np.float32)
    if tom == "alegria":
        sh = np.array([0.22, 0.14, 0.06], np.float32); hi = np.array([1.0, 0.93, 0.66], np.float32)
    g = sh * (1 - L) + hi * L
    f2 = f * 0.45 + g * 0.55 * (0.6 + 0.6 * L)
    f2 = np.clip(f2 * 1.08, 0, 1)
    # aberração cromática nas bordas
    d = int(6 * k)
    if d > 0:
        f2[..., 0] = np.roll(f2[..., 0], d, axis=1); f2[..., 2] = np.roll(f2[..., 2], -d, axis=1)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W * 0.47)) ** 2 + ((yy - H * 0.47) / (H * 0.4)) ** 2)
    borda_cor = {"medo": np.array([0.9, 0.08, 0.1], np.float32), "alegria": np.array([1.0, 0.75, 0.25], np.float32)}.get(tom)
    if borda_cor is not None:
        e = np.clip((r - 0.55) / 0.45, 0, 1)[..., None] ** 1.5
        f2 = f2 * (1 - 0.55 * e) + borda_cor * 0.55 * e * (0.8 + 0.2 * math.sin(t * 6))
    rng = np.random.default_rng(int(t * 30) + 7)
    f2 = f2 + rng.normal(0, 0.035, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1)[:H, :W]
    out = f * (1 - k) + np.clip(f2, 0, 1) * k
    if moldura:
        m = np.clip((r - 0.93) / 0.1, 0, 1)[..., None] * k
        out = out * (1 - m) + np.array([0.02, 0.03, 0.05], np.float32) * m
        pul = 0.6 + 0.4 * math.sin(t * 5.0)
        anel = np.exp(-((r - 0.955) / 0.018) ** 2)[..., None] * k * pul
        out = out + anel * np.array(CIANO_F, np.float32) * 0.9
        glow = np.exp(-((r - 0.955) / 0.07) ** 2)[..., None] * k * pul * 0.25
        out = out + glow * np.array(CIANO_F, np.float32)
    img2 = (np.clip(out, 0, 1) * 255).astype(np.uint8)
    s, cv = _surf(img2)
    for x, y, pts, vx, vy, a in _vidros(semente=semente):                                       # fragmentos de vidro flutuando
        X = (x + vx * 30 * t) % OW; Y = (y + vy * 22 * t - 18 * t) % OH; pth = skia.Path(); ang = t * 0.6 * vx
        for j, (px, py) in enumerate(pts):
            qx = X + px * math.cos(ang) - py * math.sin(ang); qy = Y + px * math.sin(ang) + py * math.cos(ang)
            pth.moveTo(qx, qy) if j == 0 else pth.lineTo(qx, qy)
        pth.close(); cv.drawPath(pth, pt(0xFFDFFBFF, 0.10 * a * k)); cv.drawPath(pth, borda(CIANO, 2.0, 0.45 * a * k))
    return GF.snap(s)


def lenta(tl, fator=0.7):
    """Tempo da visão (câmera lenta)."""
    return tl * fator


# ====================================================================== estilhaços e vidro
_FR = {}


def _fragmentos(n=11, m=19, semente=3):
    """Malha de triângulos irregulares cobrindo a tela."""
    if (n, m, semente) not in _FR:
        r = np.random.default_rng(semente); xs = np.linspace(0, OW, n + 1); ys = np.linspace(0, OH, m + 1)
        P = np.zeros((m + 1, n + 1, 2), np.float32)
        for j in range(m + 1):
            for i in range(n + 1):
                jx = 0 if i in (0, n) else r.uniform(-0.38, 0.38) * OW / n; jy = 0 if j in (0, m) else r.uniform(-0.38, 0.38) * OH / m
                P[j, i] = (xs[i] + jx, ys[j] + jy)
        T = []
        for j in range(m):
            for i in range(n):
                a, b, c, d = P[j, i], P[j, i + 1], P[j + 1, i + 1], P[j + 1, i]
                T += [np.array([a, b, c]), np.array([a, c, d])] if r.random() < 0.5 else [np.array([a, b, d]), np.array([b, c, d])]
        _FR[(n, m, semente)] = [(tri, r.uniform(), r.uniform(-1, 1)) for tri in T]
    return _FR[(n, m, semente)]


def estilhacar(img, fundo, k, alvo=(OW * 0.5, OH * 0.62), semente=3, flash=True):
    """A imagem (img) racha em estilhaços que voam e encolhem em direção ao alvo (o relógio), revelando o fundo."""
    if k <= 0:
        return img
    if k >= 1:
        return fundo
    s, cv = _surf(fundo); sk = GF.skimg(img); sh = sk.makeShader(skia.TileMode.kClamp, skia.TileMode.kClamp, skia.SamplingOptions(skia.FilterMode.kLinear))
    for tri, atr, gi in _fragmentos(semente=semente):
        c = tri.mean(0); f = _sv((k - 0.25 * atr) / 0.7)
        if f >= 1:
            continue
        cv.save()
        dx = (alvo[0] - c[0]) * f; dy = (alvo[1] - c[1]) * f - 140 * math.sin(math.pi * f)
        sc = 1 - 0.92 * f
        cv.translate(c[0] + dx, c[1] + dy); cv.rotate(gi * 160 * f); cv.scale(sc, sc); cv.translate(-c[0], -c[1])
        pth = skia.Path(); pth.addPoly([skia.Point(*p) for p in tri], True)
        cv.drawPath(pth, skia.Paint(AntiAlias=True, Shader=sh))
        cv.drawPath(pth, borda(0xFFE8FFFF, 2.5 / max(sc, 0.2), 0.8))
        cv.restore()
    if k < 0.25:                                                                                  # as rachaduras antes de soltar
        GX.rachaduras(cv, alvo[0], OH * 0.45, OH * 0.9, _cl(k / 0.25), semente=semente, luz=0xFFBFFBFF)
    out = GF.snap(s)
    if flash:
        a = 0.85 * math.exp(-((k - 0.82) / 0.1) ** 2); out = (out * (1 - a) + 255 * a).astype(np.uint8)
    return out


def rasgar_vidro(a, b, k, centro_=(OW * 0.5, OH * 0.45), semente=8):
    """Transição especial 'tela rasgando como vidro': a imagem A trinca a partir do centro (0–0,3), os cacos caem girando
    e revelam B (0,3–1). Usada no máximo 2 vezes no episódio."""
    if k <= 0:
        return a
    if k >= 1:
        return b
    s, cv = _surf(b if k > 0.3 else a)
    if k <= 0.3:
        GX.rachaduras(cv, centro_[0], centro_[1], OH * 1.1, _sv(k / 0.3), semente=semente, luz=0xFFFFFFFF)
        img = GF.snap(s); fl = 0.5 * math.exp(-((k - 0.03) / 0.03) ** 2); return (img * (1 - fl) + 255 * fl).astype(np.uint8)
    sk = GF.skimg(a); sh = sk.makeShader(skia.TileMode.kClamp, skia.TileMode.kClamp, skia.SamplingOptions(skia.FilterMode.kLinear))
    f0 = (k - 0.3) / 0.7
    for tri, atr, gi in _fragmentos(8, 13, semente):
        c = tri.mean(0); dist = math.hypot(c[0] - centro_[0], c[1] - centro_[1]) / OH
        f = _cl(f0 * 1.6 - dist * 0.8 - 0.15 * atr)
        if f >= 1:
            continue
        cv.save(); cv.translate(c[0] + gi * 260 * f, c[1] + 2200 * f * f); cv.rotate(gi * 220 * f); cv.translate(-c[0], -c[1])
        pth = skia.Path(); pth.addPoly([skia.Point(*p) for p in tri], True)
        cv.drawPath(pth, skia.Paint(AntiAlias=True, Shader=sh)); cv.drawPath(pth, borda(0xFFFFFFFF, 3, 0.9 * (1 - f)))
        cv.restore()
    return GF.snap(s)


def rebobinar(img, t, k=1.0):
    """Rebobinar: riscos horizontais, faixas deslocadas, RGB separado e o símbolo ◀◀ (sem texto)."""
    if k <= 0:
        return img
    H, W = img.shape[:2]; out = img.copy(); r = np.random.default_rng(int(t * 60))
    for _ in range(int(9 * k)):
        y = int(r.uniform(0, H)); h = int(r.uniform(8, 60)); d = int(r.uniform(-60, 60) * k)
        out[y:y + h] = np.roll(out[y:y + h], d, axis=1)
    out[..., 0] = np.roll(out[..., 0], int(8 * k), 1); out[..., 2] = np.roll(out[..., 2], -int(8 * k), 1)
    lines = (np.arange(H) % 6 < 2)[:, None, None] * 0.12 * k; out = (out * (1 - lines)).astype(np.uint8)
    yb = int((t * 900) % H); out[yb:yb + 40] = np.clip(out[yb:yb + 40].astype(np.int16) + 70, 0, 255).astype(np.uint8)
    s, cv = _surf(out)
    for i in range(2):
        x0 = OW * 0.1 + i * 70; pth = skia.Path(); pth.moveTo(x0 + 60, OH * 0.12 - 40); pth.lineTo(x0, OH * 0.12); pth.lineTo(x0 + 60, OH * 0.12 + 40); pth.close()
        cv.drawPath(pth, pt(0xFFFFFFFF, 0.85 * k))
    return GF.snap(s)


def split_lr(a, b, k=1.0, t=0.0):
    """Tela dividida esquerda × direita (metade central de cada imagem) com linha de luz na emenda."""
    w = OW // 2; x0 = OW // 4
    img = np.concatenate([a[:, x0:x0 + w], b[:, x0:x0 + w]], axis=1)
    s, cv = _surf(img)
    g = borda(CIANO, 26, 0.5 * k); g.setMaskFilter(_blur(14)); cv.drawLine(w, 0, w, OH, g)
    cv.drawLine(w, 0, w, OH * _sv(k * 1.5), borda(0xFFFFFFFF, 6))
    return GF.snap(s)


def vislumbre(img, t, k=1.0, semente=0):
    """Toque em desconhecido: um vislumbre rápido e borrado do futuro (nenhum acontecimento legível)."""
    b = cv2.GaussianBlur(img, (0, 0), 22); b = cv2.resize(cv2.resize(b, (OW // 12, OH // 12)), (OW, OH), interpolation=cv2.INTER_LINEAR)
    v = visao(b, t + semente, 1.0, tom="neutro", semente=semente + 11)
    s, cv = _surf(v)
    for i in range(14):
        y = OH * _hash(i, semente); cv.drawRect(skia.Rect.MakeXYWH(0, y, OW, 3 + 9 * _hash(i, semente + 2)), pt(CIANO, 0.25))
    return (img * (1 - k) + GF.snap(s) * k).astype(np.uint8)


def clarao(img, k, cor=(255, 255, 255)):
    if k <= 0:
        return img
    return (img * (1 - k) + np.array(cor) * k).astype(np.uint8)


# ====================================================================== objetos
def pistola(cv, x, y, s, ang=0.0, a=1.0, lado=1):
    """Pistola genérica escura (desenho próprio, sem marca nem modelo real). (x, y) = empunhadura; s = comprimento (px); lado=1 cano para a direita."""
    cv.save(); cv.translate(x, y); cv.rotate(ang); cv.scale(lado * s / 100.0, s / 100.0)
    corpo = skia.Path(); corpo.moveTo(-18, -32); corpo.lineTo(82, -32); corpo.lineTo(84, -14); corpo.lineTo(-10, -14); corpo.close()
    cabo = skia.Path(); cabo.moveTo(-12, -16); cabo.lineTo(12, -16); cabo.lineTo(4, 34); cabo.lineTo(-22, 34); cabo.close()
    gat = skia.Path(); gat.addArc(skia.Rect.MakeXYWH(8, -18, 26, 24), 0, 180)
    cv.drawPath(cabo, pt(0xFF141519, a)); cv.drawPath(corpo, pt(0xFF1C1E24, a)); cv.drawPath(gat, borda(0xFF141519, 4, a))
    cv.drawLine(-14, -29, 80, -29, borda(0xFF4A4E58, 2.5, a)); cv.drawRect(skia.Rect.MakeXYWH(70, -36, 6, 4), pt(0xFF2A2D35, a))
    for i in range(4):
        cv.drawLine(-14 + i * 6, -6, -18 + i * 6, 28, borda(0xFF24262C, 1.6, a))
    cv.restore()


def mao_saca(t, k, fundo):
    """Insert da visão: uma mão em sombra (sem rosto, sem manga) tira a pistola genérica da cintura. k 0..1 = o saque."""
    s, cv = _surf(fundo)
    v = skia.Paint(Shader=skia.GradientShader.MakeRadial((OW * 0.5, OH * 0.5), OH * 0.65, [0x00000000, 0xDD000000])); cv.drawPaint(v)
    cint = skia.Path(); cint.addRect(skia.Rect.MakeXYWH(-100, OH * 0.56, OW + 200, OH * 0.5)); cv.drawPath(cint, pt(0xFF0C0D10))
    cv.drawRect(skia.Rect.MakeXYWH(-100, OH * 0.555, OW + 200, 46), pt(0xFF050506))                       # cinto
    cv.drawRect(skia.Rect.MakeXYWH(OW * 0.44, OH * 0.552, 70, 52), borda(0xFF3A3A40, 5))                  # fivela
    e = _sv(k); px = OW * 0.62; py = OH * 0.6 - e * OH * 0.2
    pistola(cv, px - 10, py + 20, 520, ang=-8 + 20 * (1 - e), lado=1)
    m = skia.Path(); m.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(px - 120, py - 40, 200, 220), 80, 80))
    for i in range(4):
        m.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(px + 40, py - 20 + i * 48, 120, 44), 22, 22))
    m.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(px - 170, py + 120, 160, 460), 70, 70))           # punho e começo do antebraço
    cv.drawPath(m, pt(0xFF0A0A0C))
    rim = borda(0xFFFF4A3A, 6, 0.75); rim.setMaskFilter(_blur(3)); cv.drawPath(m, rim)
    return GF.snap(s)


def carro_sprite(cv, spr, x, y, alt_px, a=1.0, borrao=0.0):
    """Sprite RGBA do carro (turntable do Blender), com a base em (x, y) e a altura alt_px na tela."""
    h, w = spr.shape[:2]; ys, xs = np.nonzero(spr[..., 3] > 20)
    if len(ys) == 0:
        return
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max(); sc = alt_px / max(1, (y1 - y0))
    crop = spr[y0:y1 + 1, x0:x1 + 1]
    if borrao > 0:
        k = max(1, int(borrao)); crop = cv2.blur(crop, (k, 1))
    ww, hh = max(1, int(crop.shape[1] * sc)), max(1, int(crop.shape[0] * sc))
    im = cv2.resize(crop, (ww, hh), interpolation=cv2.INTER_AREA)
    sk = skia.Image.fromarray(np.ascontiguousarray(im), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)
    sh = pt(0xFF000000, 0.45 * a); sh.setMaskFilter(_blur(hh * 0.08))
    cv.drawOval(skia.Rect.MakeXYWH(x - ww * 0.5, y - hh * 0.08, ww, hh * 0.16), sh)
    cv.drawImage(sk, x - ww / 2, y - hh, skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint(Alphaf=a))


def fumaca(cv, x, y, u, t, k=1.0, semente=1):
    """Fumaça branca dos pneus derrapando."""
    if k <= 0:
        return
    for i in range(14):
        f = (t * 1.6 + _hash(i, semente)) % 1.0; r = u * (0.12 + 0.5 * f)          # (0,33 e 0,2–1,1 u cobriam o carro inteiro)
        px = x + (_hash(i, semente + 1) - 0.5) * u * 2.0 - f * u * 0.9; py = y - f * u * 0.45
        p = pt(0xFFE6E6E2, 0.13 * (1 - f) * k); p.setMaskFilter(_blur(r * 0.5)); cv.drawCircle(px, py, r, p)


def farois(cv, pts, k=1.0):
    """Os faróis estourando em branco (o carro vem na direção da câmera; corte antes de qualquer impacto)."""
    for (x, y, r) in pts:
        g = pt(0xFFFFFFFF, 0.9 * k); g.setMaskFilter(_blur(r * 0.9)); cv.drawCircle(x, y, r * (1 + 2.5 * k), g)
        cv.drawCircle(x, y, r * 0.5, pt(0xFFFFFFFF))


def cartela_continua(img, t, k):
    """Cartão 'CONTINUA NO EPISÓDIO 2' sobre o último plano (e a marca do canal, exatamente "MODO CURIOSO")."""
    if k <= 0:
        return img
    f = img.astype(np.float32) * (1 - 0.55 * _cl(k * 1.5)); s, cv = _surf(f.astype(np.uint8))
    e = pop(_cl(k * 1.8))
    centro(cv, "CONTINUA NO", OW / 2, OH * 0.40, 96 * e, BRANCO)
    fo = skia.Font(ROBOTO, 190 * e); txt = "EPISÓDIO 2"; w = fo.measureText(txt)
    texto_contorno(cv, txt, OW / 2 - w / 2, OH * 0.40 + 190 * e, fo, AMARELO, w=22 * e)
    g = borda(CIANO, 8, 0.8 * _cl(k * 2)); g.setMaskFilter(_blur(6))
    cv.drawLine(OW * 0.18, OH * 0.40 + 240, OW * 0.18 + OW * 0.64 * _sv(k * 1.5), OH * 0.40 + 240, g)
    if k > 0.35:
        e2 = pop((k - 0.35) * 2.5); fo = skia.Font(ROBOTO, 84 * e2); w1, w2, esp = fo.measureText("MODO"), fo.measureText("CURIOSO"), fo.measureText(" ")
        x = OW / 2 - (w1 + esp + w2) / 2; y = OH * 0.62
        texto_contorno(cv, "MODO", x, y, fo, BRANCO, w=10); texto_contorno(cv, "CURIOSO", x + w1 + esp, y, fo, AMARELO, w=10)
    return GF.snap(s)


def rotulo_nome(cv, txt, x, y, k, traco=None):
    GX.etiqueta(cv, txt, x, y, k, tam=64.0, cor=AMARELO, traco=traco)


def timelapse_sombra(cv, k):
    """Time-lapse: listras de luz e sombra varrendo a tela (o sol andando)."""
    if k <= 0:
        return
    for i in range(3):
        x = (k * 2.2 - 0.6 + i * 0.45) * OW; p = pt(0xFF000000, 0.12); p.setMaskFilter(_blur(60))
        cv.save(); cv.rotate(-18); cv.drawRect(skia.Rect.MakeXYWH(x, -400, 220, OH + 800), p); cv.restore()


def grito_ondas(cv, x, y, u, t, k=1.0):
    GX.onda_grito(cv, x, y, u, t, k)
