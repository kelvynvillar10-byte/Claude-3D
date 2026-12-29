#!/usr/bin/env python3
"""EP14 "E se a Terra parasse de girar de repente?" — gráficos 2D (desenho nosso, nada de marca de terceiros).

Convenção do episódio: LESTE = DIREITA DA TELA (o globo gira com a superfície da frente indo para a direita; o voo,
os objetos, o vento e o mar correm para a direita).
- o GLOBO: projeção ortográfica de verdade (continentes nossos em latitude/longitude, simplificados), gira, freia, mostra
  o Polo Norte e o Polo Sul, a costa do Brasil e da África no mesmo desenho (o mapa do Atlântico é o próprio globo de perto);
- rótulos e números ("≈ 1.500 km/h", "> 1.235 km/h", "50 km/h", "× 900", "408 km/h", "× 3,7", "+200 g", "0 km/h",
  "1 DIA = 1 ANO", "+0,002 s"), velocímetro, barras, balança, relógio de 24 h, calendário, cronômetro, contador de anos;
- o carro de teste genérico com o boneco de teste (sprite SP_carro + boneco nosso), anéis de choque, linhas de velocidade,
  papéis e folhas ao vento, nuvens disparando, bandeira lisa, estrelas, facho da lanterna, gotas de suor;
- a casquinha de sorvete (prop na mão e o insert em macro), o gorro e o cachecol do polo, a caneca, a cadeira de praia,
  o ícone de comentário e a etiqueta "PARTE 2".
"""
import math, sys
from pathlib import Path
import numpy as np, cv2, skia

RAIZ = Path(__file__).resolve().parents[3]
for sub in ("producoes/ep02_presente_videogame/codigo", "producoes/ep13_sem_agua/codigo"):
    sys.path.insert(0, str(RAIZ / sub))
import graficos_ep02 as GF          # noqa: E402
import graficos_ep13 as G13         # noqa: E402

OW, OH = GF.OW, GF.OH
pt, borda = GF.pt, GF.borda
ROBOTO, NUNITO = GF.ROBOTO, GF.NUNITO
AMARELO, BRANCO, ESCURO = GF.AMARELO, GF.BRANCO, GF.ESCURO
AZUL = 0xFF3F9BE0; VERMELHO = 0xFFE5392F; VERDE = 0xFF3BB26A; LARANJA = 0xFFFF8A1F
cl, sv, _h, _blur, _sup, _lin, _txt, _mix = G13.cl, G13.sv, G13._h, G13._blur, G13._sup, G13._lin, G13._txt, G13._mix


def volta(x, s=1.7):
    x = cl(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


# ============================================================ o globo
def _anel(lat, passo=12):
    return [(lat, lo) for lo in range(-180, 180, passo)]


# continentes simplificados (lat, lon em graus), desenho nosso
CONT = {
    "america_sul": [(12, -72), (10, -62), (5, -52), (0, -50), (-5, -35), (-8, -35), (-13, -38), (-23, -42), (-25, -48), (-34, -53), (-39, -57),
                    (-42, -63), (-52, -68), (-55, -68), (-50, -75), (-40, -73), (-30, -71), (-18, -70), (-14, -76), (-5, -81), (0, -80),
                    (2, -78), (8, -77)],
    "africa": [(35, -6), (37, 10), (32, 32), (22, 37), (12, 44), (11, 51), (2, 46), (-5, 40), (-15, 41), (-25, 35), (-34, 26), (-35, 19),
               (-29, 16), (-17, 12), (-6, 12), (4, 9), (5, -4), (5, -8), (10, -15), (15, -17), (21, -17), (28, -13)],
    "america_norte": [(70, -160), (70, -130), (68, -100), (73, -80), (60, -64), (47, -53), (44, -66), (35, -76), (30, -81), (25, -80), (30, -85),
                      (29, -95), (22, -97), (18, -95), (15, -88), (8, -80), (9, -78), (15, -92), (20, -105), (30, -115), (40, -124),
                      (50, -127), (58, -137), (60, -150), (55, -162), (65, -168)],
    "groenlandia": [(82, -40), (78, -20), (70, -22), (60, -43), (65, -52), (76, -68), (82, -60)],
    "eurasia": [(36, -9), (43, -9), (48, -5), (51, 2), (54, 8), (57, 10), (60, 5), (70, 20), (71, 30), (69, 60), (73, 80), (77, 105), (73, 130),
                (70, 160), (66, 179), (60, 170), (55, 160), (50, 140), (40, 130), (35, 128), (30, 122), (22, 114), (20, 106), (10, 106),
                (1, 104), (8, 98), (16, 97), (22, 90), (15, 80), (8, 77), (20, 72), (25, 66), (25, 57), (20, 58), (13, 45), (30, 33),
                (36, 36), (37, 27), (40, 26), (38, 15), (40, 0)],
    "australia": [(-11, 131), (-12, 137), (-11, 142), (-18, 146), (-28, 153), (-38, 148), (-38, 140), (-32, 133), (-34, 120), (-22, 114), (-14, 127)],
    "antartida": _anel(-69),
}
BRASIL = [(5, -60), (4, -52), (0, -50), (-5, -35), (-8, -35), (-13, -38), (-23, -42), (-25, -48), (-33, -53), (-30, -57), (-27, -55), (-22, -58),
          (-17, -58), (-10, -65), (-10, -70), (-7, -73), (-4, -70), (1, -67), (2, -64)]
COR_TERRA = {"antartida": (0xFFEFF6FF, 0xFFBCD3EA), "groenlandia": (0xFFE9F2FC, 0xFFB7CBE0)}
LON_BRASIL, LAT_BRASIL = -52.0, -12.0


class Globo:
    """Globo em projeção ortográfica: centro da vista em (lat0, lon0); a superfície da frente vai para a DIREITA quando lon0 diminui."""

    def __init__(self, cx, cy, R, lat0=0.0, lon0=LON_BRASIL, rot=0.0):
        self.cx, self.cy, self.R, self.lat0, self.lon0, self.rot = cx, cy, R, lat0, lon0, rot

    def xyz(self, lat, lon):
        la, lo = math.radians(lat), math.radians(lon - self.lon0); a0 = math.radians(self.lat0)
        x = math.cos(la) * math.sin(lo)
        y = math.cos(a0) * math.sin(la) - math.sin(a0) * math.cos(la) * math.cos(lo)
        z = math.sin(a0) * math.sin(la) + math.cos(a0) * math.cos(la) * math.cos(lo)
        if self.rot:
            r = math.radians(self.rot); x, y = x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r)
        return x, y, z

    def tela(self, lat, lon):
        x, y, z = self.xyz(lat, lon); return self.cx + self.R * x, self.cy - self.R * y, z

    def caminho(self, pts, fechar=True, passo=3.0):
        """Polígono projetado; o que passa para trás do globo é empurrado até a borda (o recorte no disco faz o resto)."""
        dens = []
        L = len(pts) if fechar else len(pts) - 1
        for i in range(L):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            dlo = (b[1] - a[1] + 180.0) % 360.0 - 180.0          # o caminho mais curto em longitude (anéis fecham sem dar a volta)
            n = max(1, int(max(abs(b[0] - a[0]), abs(dlo)) / passo))
            for k in range(n):
                dens.append((a[0] + (b[0] - a[0]) * k / n, a[1] + dlo * k / n))
        if not fechar:
            dens.append(pts[-1])
        p = skia.Path(); vis = 0
        for i, (la, lo) in enumerate(dens):
            x, y, z = self.xyz(la, lo)
            if z < 0:
                n = math.hypot(x, y) or 1.0; x, y = x / n * 1.002, y / n * 1.002
            else:
                vis += 1
            X, Y = self.cx + self.R * x, self.cy - self.R * y
            (p.moveTo if i == 0 else p.lineTo)(X, Y)
        if fechar:
            p.close()
        return p if vis else None

    def disco(self):
        return skia.Path().addCircle(self.cx, self.cy, self.R)


def desenhar_globo(cv, G, t=0.0, noite=0.35, brasil=0.0, nuvens=1.0, faixa_areia=0.0, escuro=0.0, gelo=True, grade=0.0):
    """Desenha o globo G no canvas: brilho da atmosfera, oceano, continentes, o Brasil em destaque, calotas, nuvens, noite."""
    cx, cy, R = G.cx, G.cy, G.R
    cv.drawCircle(cx, cy, R * 1.07, pt(0xFF5FB8FF, 0.32 * (1 - escuro), MaskFilter=_blur(R * 0.07)))
    cv.save(); cv.clipPath(G.disco(), doAntiAlias=True)
    oc = [_mix(0xFF4FA8EA, 0xFF0C2346, escuro), _mix(0xFF1A5BA6, 0xFF06142C, escuro), _mix(0xFF0A2552, 0xFF020812, escuro)]
    cv.drawCircle(cx, cy, R, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((cx - R * 0.3, cy - R * 0.32), R * 1.45, oc)))
    if grade > 0:
        for la in range(-60, 61, 30):
            p = G.caminho(_anel(la, 6), fechar=False)
            if p is not None:
                cv.drawPath(p, borda(0xFFFFFFFF, max(1.0, R * 0.004), 0.12 * grade))
    for nome, pts in CONT.items():
        if nome == "antartida" and not gelo:
            continue
        p = G.caminho(pts)
        if p is None:
            continue
        c0, c1 = COR_TERRA.get(nome, (0xFF5DAA5E, 0xFF3D7F45))
        c0, c1 = _mix(c0, 0xFF1C2A22, escuro), _mix(c1, 0xFF111A15, escuro)
        if faixa_areia > 0 and nome == "america_sul":      # o mar recuando: faixa de areia em volta da costa
            cv.drawPath(p, borda(0xFFE9D3A0, R * 0.05 * faixa_areia, 1.0))
        cv.drawPath(p, skia.Paint(AntiAlias=True, Shader=_lin(cx - R, cy - R, cx + R, cy + R, [c0, c1])))
        cv.drawPath(p, borda(_mix(c1, 0xFF000000, 0.3), max(1.0, R * 0.004), 0.6))
    if gelo:
        p = G.caminho(_anel(80))
        if p is not None:
            cv.drawPath(p, pt(_mix(0xFFF2F8FF, 0xFF34424F, escuro), 0.95))
    pb = G.caminho(BRASIL)
    if pb is not None:
        cv.drawPath(pb, pt(_mix(0xFF66B45C, 0xFF263A26, escuro)))
        if brasil > 0:
            cv.drawPath(pb, pt(AMARELO, 0.35 * brasil * (0.8 + 0.2 * math.sin(t * 5))))
            cv.drawPath(pb, borda(AMARELO, max(2.0, R * 0.008), brasil))
    if nuvens > 0:
        for i in range(26):        # nuvens presas ao globo (giram com ele)
            la = -60 + 120 * _h(i, 5); lo = -180 + 360 * _h(i, 6)
            X, Y, z = G.tela(la, lo)
            if z <= 0.05:
                continue
            w = R * (0.16 + 0.14 * _h(i, 7)) * (0.35 + 0.65 * z)
            cv.drawOval(skia.Rect.MakeXYWH(X - w / 2, Y - w * 0.11, w, w * 0.22), pt(0xFFFFFFFF, 0.5 * nuvens * z * (1 - 0.6 * escuro), MaskFilter=_blur(R * 0.012)))
    if noite > 0:       # o lado da noite, à direita embaixo
        cv.drawCircle(cx + R * 0.55, cy + R * 0.25, R * 1.12, pt(0xFF000814, noite, MaskFilter=_blur(R * 0.35)))
    cv.drawCircle(cx - R * 0.35, cy - R * 0.38, R * 0.5, pt(0xFFFFFFFF, 0.08 * (1 - escuro), MaskFilter=_blur(R * 0.3)))
    cv.restore()
    cv.drawCircle(cx, cy, R, borda(0xFF9ED8FF, max(1.5, R * 0.006), 0.4 * (1 - escuro)))


def espaco(cv, t, deriva=1.0, n=240):
    cv.drawRect(skia.Rect.MakeWH(OW, OH), skia.Paint(Shader=skia.GradientShader.MakeRadial((OW / 2, OH * 0.45), OH * 0.8, [0xFF0B1630, 0xFF02040A])))
    for i in range(n):
        x = (_h(i, 1) * OW + t * 6 * deriva * (0.3 + _h(i, 8))) % OW; y = _h(i, 2) * OH
        r = 0.8 + 2.0 * _h(i, 3); tw = 0.55 + 0.45 * math.sin(t * (1 + 3 * _h(i, 9)) + i)
        cv.drawCircle(x, y, r, pt(0xFFFFFFFF, (0.25 + 0.6 * _h(i, 4)) * tw))


def seta_curva(cv, G, lat, lon_a, lon_b, cor=AMARELO, k=1.0, larg=None):
    """Seta que acompanha a superfície (paralelo lat) de lon_a até lon_b, com a ponta no fim (sentido do giro: leste)."""
    if k <= 0:
        return
    lon_f = lon_a + (lon_b - lon_a) * cl(k)
    pts = [(lat, lon_a + (lon_f - lon_a) * i / 30) for i in range(31)]
    p = G.caminho(pts, fechar=False)
    if p is None:
        return
    larg = larg or G.R * 0.035
    cv.drawPath(p, borda(ESCURO, larg + 10, 0.8)); cv.drawPath(p, borda(cor, larg))
    x1, y1, _ = G.tela(lat, lon_f); x0, y0, _ = G.tela(lat, lon_f - 3 * (1 if lon_b > lon_a else -1))
    a = math.atan2(y1 - y0, x1 - x0); s = larg * 2.2
    tri = skia.Path(); tri.moveTo(x1 + math.cos(a) * s, y1 + math.sin(a) * s)
    tri.lineTo(x1 + math.cos(a + 2.4) * s, y1 + math.sin(a + 2.4) * s); tri.lineTo(x1 + math.cos(a - 2.4) * s, y1 + math.sin(a - 2.4) * s); tri.close()
    cv.drawPath(tri, borda(ESCURO, 10, 0.8)); cv.drawPath(tri, pt(cor))


# ============================================================ rótulos e números
def rotulo(cv, txt, x, y, k, tam=110, cor=AMARELO, fundo=None, ang=0.0, sub=None):
    """Número/rótulo grande com contorno e entrada com overshoot (padrão do canal)."""
    if k <= 0:
        return
    s = GF.pop(k); f = skia.Font(ROBOTO, tam * s); w = f.measureText(txt)
    cv.save(); cv.translate(x, y); cv.rotate(ang)
    if fundo is not None:
        cv.drawRRect(G13._rr(-w / 2 - 36, -tam * 0.95 * s, w + 72, tam * 1.3 * s, 26 * s), pt(fundo, 0.92))
    GF.texto_contorno(cv, txt, -w / 2, 0, f, cor, w=tam * 0.16 * s)
    if sub:
        f2 = skia.Font(ROBOTO, tam * 0.46 * s); w2 = f2.measureText(sub)
        GF.texto_contorno(cv, sub, -w2 / 2, tam * 0.6 * s, f2, BRANCO, w=tam * 0.06 * s)
    cv.restore()


def alfinete(cv, x, y, k, t=0.0, txt="VOCÊ ESTÁ AQUI"):
    """Alfinete que crava no mapa, com a placa de texto."""
    if k <= 0:
        return
    cai = 1 - volta(k * 1.4, 2.2) if k < 0.72 else 0.0
    yy = y - 260 * max(0.0, cai)
    cv.drawOval(skia.Rect.MakeXYWH(x - 26, y - 8, 52, 16), pt(0xFF000000, 0.35 * cl(k * 2), MaskFilter=_blur(4)))
    cv.drawLine(x, yy, x, yy - 120, borda(0xFFD8DCE2, 9))
    cv.drawCircle(x, yy - 140, 40, pt(VERMELHO)); cv.drawCircle(x - 12, yy - 152, 12, pt(0xFFFFFFFF, 0.6))
    kk = cl((k - 0.55) / 0.45)
    if kk > 0:
        rotulo(cv, txt, x, yy - 220, kk, tam=60, cor=BRANCO, fundo=0xFF1B2440)


def velocimetro(cv, x, y, r, valor, vmax=1800, k=1.0, rotulo_txt="km/h", marcas=(0, 300, 600, 900, 1200, 1500, 1800)):
    """Velocímetro nosso (sem marca): arco, marcas, ponteiro e o número embaixo."""
    if k <= 0:
        return
    s = GF.pop(k); cv.save(); cv.translate(x, y); cv.scale(s, s)
    cv.drawCircle(0, 0, r * 1.06, pt(0xFF000000, 0.4, MaskFilter=_blur(18)))
    cv.drawCircle(0, 0, r, pt(0xFF141B2C)); cv.drawCircle(0, 0, r, borda(0xFFBFC7D6, 10))
    a0, a1 = 150, 390
    arco = skia.Path(); arco.addArc(skia.Rect.MakeXYWH(-r * 0.82, -r * 0.82, r * 1.64, r * 1.64), a0, a1 - a0)
    cv.drawPath(arco, borda(0xFF2C3650, r * 0.1))
    fr = cl(valor / vmax)
    arc2 = skia.Path(); arc2.addArc(skia.Rect.MakeXYWH(-r * 0.82, -r * 0.82, r * 1.64, r * 1.64), a0, (a1 - a0) * fr)
    cv.drawPath(arc2, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=r * 0.1,
                                 Shader=skia.GradientShader.MakeSweep(0, 0, [VERDE, AMARELO, VERMELHO, VERDE], [0.0, 0.4, 0.75, 1.0])))
    for m in marcas:
        a = math.radians(a0 + (a1 - a0) * m / vmax)
        cv.drawLine(math.cos(a) * r * 0.64, math.sin(a) * r * 0.64, math.cos(a) * r * 0.72, math.sin(a) * r * 0.72, borda(BRANCO, 6))
        _txt(cv, f"{m:,}".replace(",", "."), math.cos(a) * r * 0.5, math.sin(a) * r * 0.5 + 12, r * 0.11, 0xFFD8DEE9)
    a = math.radians(a0 + (a1 - a0) * fr)
    cv.drawLine(0, 0, math.cos(a) * r * 0.78, math.sin(a) * r * 0.78, borda(VERMELHO, r * 0.045))
    cv.drawCircle(0, 0, r * 0.08, pt(0xFFE8ECF2))
    txt = f"{int(round(valor)):,}".replace(",", ".")
    _txt(cv, txt, 0, r * 0.5, r * 0.26, BRANCO); _txt(cv, rotulo_txt, 0, r * 0.68, r * 0.11, 0xFFAFB8C9)
    cv.restore()


def linhas_velocidade(cv, t, k=1.0, sentido=1, n=40, y0=0.0, y1=1.0, cor=0xFFFFFFFF, larg=6, semente=1):
    """Riscos horizontais correndo na direção do movimento (sentido +1 = para a direita da tela)."""
    if k <= 0:
        return
    for i in range(n):
        y = OH * (y0 + (y1 - y0) * _h(i, semente)); L = (140 + 420 * _h(i, semente + 1)) * k
        v = 2600 * (0.6 + 0.8 * _h(i, semente + 2))
        x = (_h(i, semente + 3) * (OW + L) + sentido * v * t) % (OW + L) - L
        if sentido < 0:
            x = OW - x - L
        cv.drawLine(x, y, x + L, y, borda(cor, larg * (0.4 + _h(i, 4)), 0.55 * k * (0.4 + 0.6 * _h(i, 5))))


def aneis_choque(cv, x, y, t, k=1.0, raio=300, sentido=1):
    """Cone de vapor e anéis de choque em volta de quem passa do som (desenho nosso)."""
    if k <= 0:
        return
    for i in range(4):
        f = (t * 2.2 + i / 4) % 1.0
        rx = raio * (0.5 + 0.9 * f); ry = raio * (0.9 + 0.5 * f)
        cv.drawOval(skia.Rect.MakeXYWH(x - sentido * raio * 0.2 - sentido * rx * 0.9 * f - rx * 0.35, y - ry, rx * 0.7, ry * 2), borda(0xFFFFFFFF, 10 * (1 - f) + 2, 0.55 * k * (1 - f)))
    cone = skia.Path(); cone.moveTo(x + sentido * raio * 0.5, y)
    cone.quadTo(x - sentido * raio * 0.2, y - raio * 0.95, x - sentido * raio * 1.6, y - raio * 1.25)
    cone.lineTo(x - sentido * raio * 1.6, y + raio * 1.25); cone.quadTo(x - sentido * raio * 0.2, y + raio * 0.95, x + sentido * raio * 0.5, y); cone.close()
    cv.drawPath(cone, pt(0xFFEFF7FF, 0.32 * k, MaskFilter=_blur(raio * 0.12)))


def papeis(cv, t, k=1.0, n=46, sentido=1, semente=4, cores=(0xFFF4EFE4, 0xFFDCC08A, 0xFF6E9E48, 0xFFB5782E, 0xFFE9E2D2), y0=0.15, y1=0.95, esc=1.0):
    """Papéis, folhas e embalagens voando na horizontal (vento de 1.500 km/h)."""
    if k <= 0:
        return
    for i in range(n):
        v = 1800 * (0.6 + 0.8 * _h(i, semente)); y = OH * (y0 + (y1 - y0) * _h(i, semente + 1)) + 30 * math.sin(t * 9 + i)
        x = (_h(i, semente + 2) * (OW + 400) + v * t) % (OW + 400) - 200
        if sentido < 0:
            x = OW - x
        w = (26 + 50 * _h(i, semente + 3)) * esc; h = w * (0.5 + 0.5 * _h(i, 9)); a = t * 600 * (0.5 + _h(i, 7)) + i * 40
        cv.save(); cv.translate(x, y); cv.rotate(a); cv.scale(1.0, 0.35 + 0.65 * abs(math.sin(t * 7 + i)))
        cor = cores[i % len(cores)]
        if i % 3 == 1:       # folha
            fp = skia.Path(); fp.moveTo(-w / 2, 0); fp.quadTo(0, -h, w / 2, 0); fp.quadTo(0, h, -w / 2, 0); cv.drawPath(fp, pt(cor, 0.9 * k))
        else:
            cv.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt(cor, 0.9 * k))
        cv.restore()
    linhas_velocidade(cv, t, 0.6 * k, sentido, n=28, semente=semente + 20)


def nuvens_disparando(cv, t, k=1.0, y0=0.0, y1=0.45, n=12):
    """Nuvens esticadas correndo para a direita (o ar que não parou)."""
    for i in range(n):
        v = 900 * (0.5 + _h(i, 2)) * k; w = 380 + 500 * _h(i, 3); h = 70 + 80 * _h(i, 4)
        x = (_h(i, 5) * (OW + w) + v * t) % (OW + w * 2) - w; y = OH * (y0 + (y1 - y0) * _h(i, 6))
        cv.drawOval(skia.Rect.MakeXYWH(x, y, w * (1 + 0.8 * k), h * (1 - 0.35 * k)), pt(0xFFFFFFFF, 0.7, MaskFilter=_blur(18)))
        cv.drawOval(skia.Rect.MakeXYWH(x - w * 0.9 * k, y + h * 0.3, w * 1.1 * k, h * 0.3), pt(0xFFFFFFFF, 0.25 * k, MaskFilter=_blur(24)))


def bandeira(cv, x, y, h, t, k_vento=1.0, cor=0xFFE0473A, cor2=0xFFF5F0E6):
    """Mastro com uma bandeira lisa (duas faixas, sem símbolo) esticada na horizontal pelo vento."""
    cv.drawLine(x, y, x, y - h, borda(0xFFB9BEC6, h * 0.025))
    w = h * 0.55; fh = h * 0.3
    pp = skia.Path(); pp.moveTo(x, y - h)
    n = 10
    for i in range(n + 1):
        u = i / n; pp.lineTo(x + w * u, y - h + fh * 0.25 * (1 - k_vento) * u + 14 * k_vento * math.sin(t * 30 + u * 9) * u)
    for i in range(n, -1, -1):
        u = i / n; pp.lineTo(x + w * u, y - h + fh * (1 - 0.15 * u) + fh * 0.6 * (1 - k_vento) * u + 14 * k_vento * math.sin(t * 30 + u * 9 + 0.6) * u)
    pp.close()
    cv.save(); cv.clipPath(pp, doAntiAlias=True)
    cv.drawRect(skia.Rect.MakeXYWH(x, y - h - fh, w, fh * 4), pt(cor)); cv.drawRect(skia.Rect.MakeXYWH(x, y - h + fh * 0.5, w, fh * 3), pt(cor2))
    cv.restore(); cv.drawPath(pp, borda(0xFF000000, 2, 0.25))


def estrelas(cv, t, k=1.0, y1=0.5, n=160):
    for i in range(n):
        x = _h(i, 11) * OW; y = _h(i, 12) * OH * y1; r = 1 + 2.4 * _h(i, 13)
        cv.drawCircle(x, y, r, pt(0xFFFFFFFF, k * (0.35 + 0.6 * _h(i, 14)) * (0.7 + 0.3 * math.sin(t * 2 + i))))


def suor(cv, x, y, u, t, k=1.0):
    """Gotas de suor escorrendo pela testa (u = px por metro)."""
    for i in range(3):
        f = (t * 0.7 + i / 3) % 1.0; gx = x + (i - 1) * 0.07 * u; gy = y + f * 0.12 * u
        G13.gota(cv, gx, gy, 0.016 * u, a=k * (1 - f * 0.6), brilho=0.6, cor=0xFFD8F1FF)


def facho(cv, x, y, ang, L, k=1.0, abre=22):
    """Facho de lanterna (luz quente na noite)."""
    if k <= 0:
        return
    a = math.radians(ang); d1 = math.radians(ang - abre / 2); d2 = math.radians(ang + abre / 2)
    p = skia.Path(); p.moveTo(x, y); p.lineTo(x + math.cos(d1) * L, y + math.sin(d1) * L); p.lineTo(x + math.cos(d2) * L, y + math.sin(d2) * L); p.close()
    g = skia.GradientShader.MakeRadial((x, y), L, [0xC8FFF4D2, 0x55FFF1C8, 0x00FFF1C8], [0.0, 0.55, 1.0])
    pp = skia.Paint(AntiAlias=True, Shader=g, MaskFilter=_blur(L * 0.04), BlendMode=skia.BlendMode.kPlus); pp.setAlphaf(k); cv.drawPath(p, pp)
    cv.drawCircle(x + math.cos(a) * L * 0.8, y + math.sin(a) * L * 0.8, L * 0.12, pt(0xFFFFF1C8, 0.3 * k, MaskFilter=_blur(L * 0.08)))


# ============================================================ props
def casquinha(cv, x, y, u, direcao=1, derrete=0.0, mordida=0.0, t=0.0, gota=None, a=1.0, ang=0.0):
    """Casquinha de sorvete (morango) em (x, y), u = px por metro: a ponta do cone em (x, y + 0,11 u), a bola em cima.
    ang: inclinação (graus, + = a bola vai para a frente, no sentido de 'direcao')."""
    cv.save(); cv.translate(x, y); cv.rotate(ang * direcao)
    if a < 1:
        cv.saveLayer(None, pt(0xFFFFFFFF, a))
    h = 0.13 * u; w = 0.06 * u; r = 0.042 * u
    top = -0.02 * u
    cone = skia.Path(); cone.moveTo(-w / 2, top); cone.lineTo(w / 2, top); cone.lineTo(0, top + h); cone.close()
    cv.drawPath(cone, pt(0xFFD89A4E)); cv.save(); cv.clipPath(cone, doAntiAlias=True)
    for i in range(-6, 7):       # grade do biscoito
        cv.drawLine(-w + i * w * 0.18, top, w + i * w * 0.18, top + h, borda(0xFFA86A2A, max(1.0, u * 0.004), 0.7))
        cv.drawLine(w - i * w * 0.18, top, -w - i * w * 0.18, top + h, borda(0xFFA86A2A, max(1.0, u * 0.004), 0.7))
    cv.restore()
    cy = top - r * 0.75
    rosa, rosa_s = 0xFFF6A3C0, 0xFFD9708F
    bola = skia.Path().addCircle(0, cy, r)
    if mordida > 0:
        bola = skia.Op(bola, skia.Path().addCircle(direcao * r * 0.95, cy - r * 0.55, r * 0.45 * mordida), skia.PathOp.kDifference_PathOp) or bola
    cv.drawPath(bola, pt(rosa))
    cv.save(); cv.clipPath(bola, doAntiAlias=True); cv.drawCircle(r * 0.35, cy + r * 0.4, r * 0.9, pt(rosa_s, 0.55, MaskFilter=_blur(r * 0.3))); cv.restore()
    cv.drawCircle(-r * 0.35, cy - r * 0.35, r * 0.25, pt(0xFFFFFFFF, 0.55, MaskFilter=_blur(r * 0.1)))
    # borda derretida sobre o cone e escorridos
    bd = skia.Path(); bd.moveTo(-r, cy + r * 0.35)
    for i in range(9):
        u_ = i / 8; xx = -r + 2 * r * u_; yy = cy + r * (0.55 + 0.25 * math.sin(i * 2.1)) + (r * 0.9 * derrete * (0.4 + 0.6 * _h(i, 3)) if i % 2 else 0)
        bd.lineTo(xx, yy)
    bd.lineTo(r, cy); bd.lineTo(-r, cy); bd.close(); cv.drawPath(bd, pt(rosa))
    if derrete > 0:
        for i in range(3):
            xx = (-0.5 + 0.5 * i) * w * 0.7; L = h * (0.25 + 0.5 * _h(i, 7)) * derrete
            cv.drawLine(xx, cy + r * 0.6, xx, cy + r * 0.6 + L, borda(rosa, r * 0.18))
            cv.drawCircle(xx, cy + r * 0.6 + L, r * 0.12, pt(rosa))
    if gota is not None:       # uma gota caindo da casquinha (0..1 da queda)
        gy = cy + r * 0.8 + gota * 0.9 * u
        cv.drawCircle(-w * 0.1, gy, r * 0.13, pt(rosa)); cv.drawCircle(-w * 0.13, gy - r * 0.04, r * 0.04, pt(0xFFFFFFFF, 0.6))
    if a < 1:
        cv.restore()
    cv.restore()


def casquinha_mao(derrete=0.0, ang=0.0, mordida=0.0, gota=None, tl=0.0):
    """Casquinha presa à mão (objeto_mao: f(cv, mx, my, u, dr), u = px por metro): o punho segura a ponta do cone."""
    def f(cv, mx, my, u, dr):
        casquinha(cv, mx, my - 0.1 * u, u, dr, derrete=derrete, mordida=mordida, t=tl, gota=gota, ang=ang)
    return f


def lanterna_mao(ang=-10.0):
    def f(cv, mx, my, u, dr):
        lanterna(cv, mx, my, u, dr, ang * dr)
    return f


def lanterna(cv, x, y, u, direcao=1, ang=0.0):
    cv.save(); cv.translate(x, y); cv.rotate(ang)
    cv.drawRoundRect(skia.Rect.MakeXYWH(-0.025 * u, -0.02 * u, 0.15 * u * direcao if direcao > 0 else 0.15 * u, 0.04 * u), 0.01 * u, 0.01 * u, pt(0xFF2B3442))
    xx = 0.13 * u * direcao
    cv.drawCircle(xx, 0, 0.03 * u, pt(0xFF3A4556)); cv.drawCircle(xx, 0, 0.022 * u, pt(0xFFFFF4CF))
    cv.restore()


def caneca(cv, x, y, u, t=0.0, fumaca=1.0, cor=0xFFE5402F):
    w = 0.08 * u; h = 0.09 * u
    cv.drawRoundRect(skia.Rect.MakeXYWH(x - w / 2, y - h, w, h), 0.012 * u, 0.012 * u, pt(cor))
    cv.drawCircle(x + w / 2 + 0.012 * u, y - h * 0.5, 0.025 * u, borda(cor, 0.012 * u))
    for i in range(3):
        f = (t * 0.5 + i / 3) % 1.0
        cv.drawCircle(x + 0.02 * u * math.sin(t * 2 + i), y - h - f * 0.2 * u, (0.015 + 0.03 * f) * u, pt(0xFFFFFFFF, 0.45 * (1 - f) * fumaca, MaskFilter=_blur(0.012 * u)))


def gorro(cv, hx, hy, u, direcao=1, cor=0xFFE0473A):
    """Gorro de lã (pompom) por cima da cabeça: (hx, hy) = centro da cabeça, u = px por H (unidade do rig)."""
    r = 0.52 * u
    p = skia.Path(); p.moveTo(hx - r * 1.02, hy - r * 0.05)
    p.cubicTo(hx - r * 1.05, hy - r * 1.25, hx + r * 1.05, hy - r * 1.25, hx + r * 1.02, hy - r * 0.05); p.close()
    cv.drawPath(p, pt(cor)); cv.save(); cv.clipPath(p, doAntiAlias=True)
    for i in range(-8, 9):
        cv.drawLine(hx + i * r * 0.14, hy - r * 1.3, hx + i * r * 0.14, hy, borda(_mix(cor, 0xFF000000, 0.25), r * 0.03, 0.5))
    cv.restore()
    cv.drawRoundRect(skia.Rect.MakeXYWH(hx - r * 1.08, hy - r * 0.28, r * 2.16, r * 0.32), r * 0.12, r * 0.12, pt(0xFFF5F0E6))
    cv.drawCircle(hx - direcao * r * 0.15, hy - r * 1.02, r * 0.24, pt(0xFFF5F0E6))


def cachecol(cv, px, py, u, direcao=1, t=0.0, cor=0xFF2F7FD0):
    """Cachecol no pescoço (px, py = base do pescoço), com a ponta solta tremulando para trás."""
    w = 0.42 * u
    cv.drawRoundRect(skia.Rect.MakeXYWH(px - w / 2, py - 0.12 * u, w, 0.2 * u), 0.08 * u, 0.08 * u, pt(cor))
    pp = skia.Path(); x0 = px - direcao * w * 0.3; pp.moveTo(x0, py)
    pp.quadTo(x0 - direcao * 0.25 * u, py + 0.15 * u + 0.05 * u * math.sin(t * 6), x0 - direcao * 0.5 * u, py + 0.08 * u + 0.08 * u * math.sin(t * 6 + 1))
    cv.drawPath(pp, borda(cor, 0.14 * u))
    for i in range(4):
        cv.drawLine(px - w / 2 + (i + 1) * w / 5, py - 0.1 * u, px - w / 2 + (i + 1) * w / 5, py + 0.06 * u, borda(0xFFF5F0E6, 0.025 * u, 0.7))


def cadeira_praia(cv, x, y, u, direcao=1):
    """Cadeira de praia de lado (perfil): x, y = pé da frente no chão; u = px por metro."""
    d = direcao
    p = borda(0xFFB9BEC6, 0.03 * u)
    cv.drawLine(x, y, x - d * 0.45 * u, y - 0.42 * u, p); cv.drawLine(x - d * 0.42 * u, y, x - d * 0.05 * u, y - 0.36 * u, p)
    lona = skia.Path(); lona.moveTo(x - d * 0.02 * u, y - 0.36 * u); lona.lineTo(x - d * 0.42 * u, y - 0.32 * u)
    lona.lineTo(x - d * 0.62 * u, y - 0.85 * u); lona.lineTo(x - d * 0.5 * u, y - 0.88 * u); lona.close()
    cv.drawPath(lona, pt(0xFF2F9AD0)); cv.save(); cv.clipPath(lona, doAntiAlias=True)
    for i in range(6):
        cv.drawLine(x - d * (0.0 + i * 0.12) * u, y - 0.95 * u, x - d * (0.0 + i * 0.12) * u, y - 0.3 * u, borda(0xFFF5F0E6, 0.04 * u))
    cv.restore()


def balanca(cv, x, y, w, t=0.0, valor="", k_visor=1.0, a=1.0, persp=0.55):
    """Balança de banheiro (desenho nosso, sem marca) vista de cima em perspectiva: x, y = centro; w = largura em px."""
    if a <= 0:
        return
    h = w * persp
    cv.save()
    if a < 1:
        cv.saveLayer(None, pt(0xFFFFFFFF, a))
    cv.drawOval(skia.Rect.MakeXYWH(x - w * 0.55, y + h * 0.35, w * 1.1, h * 0.4), pt(0xFF000000, 0.35, MaskFilter=_blur(w * 0.04)))
    cv.drawRoundRect(skia.Rect.MakeXYWH(x - w / 2, y - h / 2 + h * 0.08, w, h), w * 0.12, w * 0.12, pt(0xFFB9C1CC))
    cv.drawRoundRect(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), w * 0.12, w * 0.12, pt(0xFFF1F4F8))
    for s in (-1, 1):
        cv.drawRoundRect(skia.Rect.MakeXYWH(x + s * w * 0.27 - w * 0.13, y - h * 0.05, w * 0.26, h * 0.42), w * 0.06, w * 0.06, pt(0xFFD5DBE3))
    vw, vh = w * 0.42, h * 0.24
    cv.drawRoundRect(skia.Rect.MakeXYWH(x - vw / 2, y - h * 0.38, vw, vh), w * 0.03, w * 0.03, pt(0xFF1B2A24))
    if valor and k_visor > 0:
        _txt(cv, valor, x, y - h * 0.38 + vh * 0.78, vh * 0.72, 0xFF8CFFB8, a=k_visor)
    if a < 1:
        cv.restore()
    cv.restore()


def balao(cv, x, y, r, k, desenho, t=0.0):
    """Balão de pensamento redondo com um desenho dentro (rua, polo, avião)."""
    if k <= 0:
        return
    s = GF.pop(k); rr = r * s
    cv.drawCircle(x + 6, y + 10, rr, pt(0xFF000000, 0.3, MaskFilter=_blur(12)))
    cv.drawCircle(x, y, rr, pt(0xFFFFFFFF)); cv.drawCircle(x, y, rr, borda(ESCURO, 8))
    cv.save(); cv.clipPath(skia.Path().addCircle(x, y, rr * 0.9), doAntiAlias=True); desenho(cv, x, y, rr * 0.9, t); cv.restore()


def mini_rua(cv, x, y, r, t):
    cv.drawRect(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), pt(0xFF9ED8FF))
    for i in range(4):
        hh = r * (0.6 + 0.5 * _h(i, 2)); cv.drawRect(skia.Rect.MakeXYWH(x - r + i * r * 0.5, y + r * 0.3 - hh, r * 0.44, hh), pt([0xFFE58B5A, 0xFF5BA7C9, 0xFFF0C75E, 0xFF8BC48A][i]))
    cv.drawRect(skia.Rect.MakeXYWH(x - r, y + r * 0.3, 2 * r, r), pt(0xFF4A4F57))
    cv.drawLine(x - r, y + r * 0.6, x + r, y + r * 0.6, borda(0xFFF5F0E6, r * 0.04))


def mini_polo(cv, x, y, r, t):
    cv.drawRect(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), pt(0xFF7FB8E6))
    cv.drawOval(skia.Rect.MakeXYWH(x - r * 1.4, y + r * 0.1, r * 2.8, r * 1.6), pt(0xFFF2F8FF))
    caneca(cv, x + r * 0.1, y + r * 0.35, r * 2.2, t)
    cv.drawLine(x - r * 0.5, y + r * 0.3, x - r * 0.5, y - r * 0.5, borda(0xFF5A5F66, r * 0.05))
    cv.drawRect(skia.Rect.MakeXYWH(x - r * 0.5, y - r * 0.5, r * 0.4, r * 0.25), pt(VERMELHO))


def mini_aviao(cv, x, y, r, t):
    cv.drawRect(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), pt(0xFF6DB7F0))
    for i in range(3):
        cv.drawOval(skia.Rect.MakeXYWH(x - r + ((i * 0.7 + t * 0.2) % 2) * r, y + r * (0.2 + 0.25 * i), r * 0.7, r * 0.2), pt(0xFFFFFFFF, 0.8))
    cv.save(); cv.translate(x, y - r * 0.1); cv.rotate(-8)
    cv.drawRoundRect(skia.Rect.MakeXYWH(-r * 0.7, -r * 0.1, r * 1.4, r * 0.2), r * 0.1, r * 0.1, pt(0xFFF5F7FA))
    asa = skia.Path(); asa.moveTo(-r * 0.1, 0); asa.lineTo(r * 0.25, 0); asa.lineTo(-r * 0.2, r * 0.45); asa.lineTo(-r * 0.4, r * 0.45); asa.close(); cv.drawPath(asa, pt(0xFFD5DBE3))
    cauda = skia.Path(); cauda.moveTo(-r * 0.7, 0); cauda.lineTo(-r * 0.55, 0); cauda.lineTo(-r * 0.72, -r * 0.3); cauda.lineTo(-r * 0.82, -r * 0.3); cauda.close(); cv.drawPath(cauda, pt(AZUL))
    cv.restore()


def icone_comentario(cv, x, y, k, t=0.0):
    """Ícone de comentário (balão de fala com três pontos), desenho nosso."""
    if k <= 0:
        return
    s = GF.pop(k) * (1 + 0.03 * math.sin(t * 6)); r = 120 * s
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - r, y - r * 0.75, 2 * r, 1.5 * r), r * 0.4, r * 0.4))
    tail = skia.Path(); tail.moveTo(x - r * 0.4, y + r * 0.6); tail.lineTo(x - r * 0.7, y + r * 1.15); tail.lineTo(x - r * 0.05, y + r * 0.7); tail.close()
    p = skia.Op(p, tail, skia.PathOp.kUnion_PathOp) or p
    cv.drawPath(p, pt(0xFF000000, 0.35, MaskFilter=_blur(10))); cv.drawPath(p, pt(BRANCO)); cv.drawPath(p, borda(ESCURO, 9))
    for i in (-1, 0, 1):
        cv.drawCircle(x + i * r * 0.5, y, r * 0.15 * (1 + 0.25 * max(0.0, math.sin(t * 8 - i))), pt(AZUL))


def etiqueta_parte2(cv, x, y, k, t=0.0):
    if k <= 0:
        return
    rotulo(cv, "PARTE 2", x, y, k, tam=120, cor=AMARELO, fundo=0xFF1B2440, ang=-4 + 1.5 * math.sin(t * 3))


# ============================================================ inserts (quadro inteiro)
def insert_globo(t, lon0, lat0=8.0, R=430, cy=0.48, extras=None, noite=0.35, brasil=0.0, deriva=1.0, rot=0.0, nuvens=1.0, escuro=0.0, faixa_areia=0.0,
                 cx=0.5, grade=0.0):
    """A Terra no espaço. extras(cv, G): o que vai por cima (setas, rótulos, mini-Heitor)."""
    s, cv = _sup(); espaco(cv, t, deriva)
    G = Globo(OW * cx, OH * cy, R, lat0, lon0, rot)
    desenhar_globo(cv, G, t, noite=noite, brasil=brasil, nuvens=nuvens, escuro=escuro, faixa_areia=faixa_areia, grade=grade)
    if extras:
        extras(cv, G)
    return GF.snap(s)


def linhas_parada(cv, cx, cy, R, k, t):
    """O solavanco da parada: contorno tremido e riscos curtos em volta do globo (quadro de impacto)."""
    if k <= 0:
        return
    for i in range(28):
        a = i / 28 * 2 * math.pi + 0.1 * math.sin(i)
        r0 = R * (1.1 + 0.05 * _h(i, 3)); r1 = r0 + R * (0.18 + 0.2 * _h(i, 4)) * k
        cv.drawLine(cx + math.cos(a) * r0, cy + math.sin(a) * r0, cx + math.cos(a) * r1, cy + math.sin(a) * r1, borda(BRANCO, 9, 0.85 * k))
    for j in range(3):
        cv.drawCircle(cx + 8 * math.sin(t * 90 + j), cy + 6 * math.cos(t * 80 + j), R * (1.0 + 0.03 * j), borda(AMARELO if j == 0 else BRANCO, 7 - 2 * j, 0.7 * k))


def faiscas_freio(cv, x, y, t, k=1.0, sentido=-1, n=40, semente=3):
    """Faíscas do freio (cartum): jorram para trás do ponto de contato."""
    if k <= 0:
        return
    for i in range(n):
        f = (t * 3 + _h(i, semente)) % 1.0; a = math.radians(-160 + 140 * _h(i, semente + 1)) if sentido < 0 else math.radians(-20 - 140 * _h(i, semente + 1))
        L = 40 + 260 * f; xx = x + math.cos(a) * L; yy = y + math.sin(a) * L + 300 * f * f
        cv.drawLine(xx, yy, xx - math.cos(a) * 26, yy - math.sin(a) * 26, borda([0xFFFFE27A, 0xFFFFA733, 0xFFFFFFFF][i % 3], 5, k * (1 - f)))


def freio_cartum(cv, x, y, s, k_aperto=1.0):
    """Sapata de freio cartunesca (bloco com braço) encostando na borda do globo."""
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    cv.drawRect(skia.Rect.MakeXYWH(0, -20, 220, 40), pt(0xFF7A828F)); cv.drawRect(skia.Rect.MakeXYWH(200, -60, 30, 120), pt(0xFF5A616C))
    cv.drawRoundRect(skia.Rect.MakeXYWH(-40 + 30 * (1 - k_aperto), -70, 60, 140), 14, 14, pt(0xFF2F3540))
    cv.drawRoundRect(skia.Rect.MakeXYWH(-46 + 30 * (1 - k_aperto), -64, 14, 128), 6, 6, pt(0xFFB26A3A))
    cv.restore()


def insert_crash(t, k_bate, spr_carro=None, k_rot=0.0):
    """Teste de colisão genérico: o carro (sprite SP_carro) com um boneco de teste bate numa barreira a 50 km/h."""
    s, cv = _sup()
    cv.drawRect(skia.Rect.MakeWH(OW, OH), skia.Paint(Shader=_lin(0, 0, 0, OH, [0xFFDDE2E8, 0xFFB9C0C9])))
    for i in range(12):        # parede do laboratório com marcas de régua
        cv.drawRect(skia.Rect.MakeXYWH(i * OW / 6 - 6, OH * 0.2, 12, OH * 0.38), pt(0xFF9AA3AF, 0.5))
        _txt(cv, f"{i}", i * OW / 6, OH * 0.19, 36, 0xFF6E7784)
    cv.drawRect(skia.Rect.MakeXYWH(0, OH * 0.58, OW, OH * 0.42), pt(0xFF8A919B))
    for i in range(20):
        cv.drawRect(skia.Rect.MakeXYWH(i * 120 - 60, OH * 0.585, 60, 10), pt(AMARELO, 0.8))
    bx = OW * 0.86      # barreira com faixas
    cv.drawRect(skia.Rect.MakeXYWH(bx, OH * 0.36, OW * 0.2, OH * 0.23), pt(0xFF2A2F37))
    cv.save(); cv.clipRect(skia.Rect.MakeXYWH(bx, OH * 0.36, OW * 0.2, OH * 0.23))
    for i in range(-4, 12):
        cv.drawLine(bx + i * 70, OH * 0.36, bx + i * 70 + 300, OH * 0.6, borda(AMARELO, 26))
    cv.restore()
    kb = cl(k_bate); amass = cl((kb - 0.82) / 0.18)
    largura = OW * 0.72; x_frente = OW * 0.05 + (bx - OW * 0.05) * min(1.0, kb / 0.82) + 6
    x0 = x_frente - largura * (1 - 0.16 * amass); y_ch = OH * 0.585
    if spr_carro is not None:
        h_, w_ = spr_carro.shape[:2]
        im = skia.Image.fromarray(np.ascontiguousarray(spr_carro), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)
        esc = largura / w_
        cv.save(); cv.translate(x0, y_ch - h_ * esc * 0.73); cv.scale(esc * (1 - 0.16 * amass), esc)
        if amass > 0:
            cv.translate(4 * math.sin(t * 90) * amass, 0)
        cv.drawImageRect(im, skia.Rect.MakeWH(w_, h_), skia.SamplingOptions(skia.FilterMode.kLinear))
        cv.restore()
    # boneco de teste no banco (cabeça com os marcadores de quadrante, desenho nosso)
    hx = x0 + largura * 0.52 + 120 * amass; hy = y_ch - largura * 0.29 + 30 * amass
    cv.save(); cv.translate(hx, hy); cv.rotate(28 * amass)
    cv.drawRoundRect(skia.Rect.MakeXYWH(-34, 30, 68, 110), 20, 20, pt(0xFFE9B84A))
    cv.drawCircle(0, 0, 44, pt(0xFFF0C34E)); cv.drawCircle(0, 0, 44, borda(0xFF1E2228, 4))
    for q in (0, 2):
        pa = skia.Path(); pa.moveTo(0, 0); pa.arcTo(skia.Rect.MakeXYWH(-22, -22, 44, 44), q * 90, 90, False); pa.close(); cv.drawPath(pa, pt(0xFF1E2228))
    cv.restore()
    if amass > 0:       # vidro estilhaçado e poeira do impacto
        for i in range(24):
            f = cl(amass * 1.2); a = _h(i, 3) * 6.28
            cv.drawRect(skia.Rect.MakeXYWH(bx - 20 + math.cos(a) * 240 * f * _h(i, 4), y_ch - 220 + math.sin(a) * 200 * f * _h(i, 5), 14, 9), pt(0xFFE8F6FF, 0.8 * (1 - f * 0.5)))
        G13.poeira(cv, t, amass, n=30, semente=7, cor=0xFFE8E2D6)
    rotulo(cv, "50 km/h", OW * 0.5, OH * 0.12, k_rot, tam=120, cor=AMARELO)
    return GF.snap(s)


def insert_barras(t, alturas, rotulos, cores, k_rot=1.0, titulo=None, k_tit=0.0, extra=None, base_y=0.68, escala=0.47):
    """Barras de comparação (energia 50 km/h × 900; rajada 408 × 1.500 km/h). alturas: 0..1 da altura útil."""
    s, cv = _sup(); G13.fundo_marinho(cv, t)
    n = len(alturas); w = OW * 0.3; gap = OW * 0.12; x0 = OW / 2 - (n * w + (n - 1) * gap) / 2
    yb = OH * base_y; Hmax = OH * escala
    cv.drawLine(OW * 0.08, yb, OW * 0.92, yb, borda(0xFFAFC4E2, 6, 0.8))
    for i, (a, r, c) in enumerate(zip(alturas, rotulos, cores)):
        h = Hmax * a; x = x0 + i * (w + gap)
        if h > 1:
            cv.drawRoundRect(skia.Rect.MakeXYWH(x, yb - h, w, h), 18, 18, skia.Paint(AntiAlias=True, Shader=_lin(0, yb - h, 0, yb, [c, _mix(c, 0xFF000000, 0.35)])))
            cv.drawRoundRect(skia.Rect.MakeXYWH(x, yb - h, w, h), 18, 18, borda(0xFFFFFFFF, 5, 0.6))
        if r:
            rotulo(cv, r[0], x + w / 2, yb - h - 40, k_rot, tam=r[1] if len(r) > 1 else 84, cor=BRANCO, sub=r[2] if len(r) > 2 else None)
    if titulo:
        rotulo(cv, titulo, OW / 2, OH * 0.12, k_tit, tam=150, cor=AMARELO)
    if extra:
        extra(cv)
    return GF.snap(s)


def trinca(img, k, cx=OW / 2, cy=OH * 0.45, semente=5):
    """A tela trinca a partir de (cx, cy) (quadro de impacto do × 900)."""
    if k <= 0:
        return img
    s, cv = _sup(img)
    for i in range(14):
        a = _h(i, semente) * 6.28; L = (300 + 900 * _h(i, semente + 1)) * cl(k * 1.4)
        p = skia.Path(); p.moveTo(cx, cy); x, y = cx, cy
        for j in range(5):
            a2 = a + 0.4 * (_h(i * 7 + j, 3) - 0.5); x += math.cos(a2) * L / 5; y += math.sin(a2) * L / 5; p.lineTo(x, y)
        cv.drawPath(p, borda(0xFFFFFFFF, 6, 0.9)); cv.drawPath(p, borda(0xFF0A0F1C, 2, 0.6))
    cv.drawCircle(cx, cy, 60 * cl(k * 2), pt(0xFFFFFFFF, 0.5, MaskFilter=_blur(20)))
    return GF.snap(s)


def insert_mapa_atlantico(t, k_onda=0.0, k_x=0.0, k_recua=0.0, k_corre=0.0, zoom=1.0, foco=(0.5, 0.5)):
    """O Atlântico: o Brasil à esquerda e a África à direita (o próprio globo de perto). k_onda: a onda "esperada" na costa;
    k_x: ela é riscada (e o "?"); k_recua: o mar recua da praia (faixa de areia, barcos encalhados); k_corre: a massa de água
    corre para a direita até a África."""
    s, cv = _sup(); cv.drawRect(skia.Rect.MakeWH(OW, OH), pt(0xFF02040A))
    R = 950 * zoom
    cx = OW * 0.5 - (foco[0] - 0.5) * OW * 2 * zoom; cy = OH * 0.5 + 220 * zoom - (foco[1] - 0.5) * OH * zoom
    G = Globo(cx, cy, R, lat0=-8.0, lon0=-17.0)
    desenhar_globo(cv, G, t, noite=0.0, nuvens=0.5, faixa_areia=k_recua, grade=0.6)
    cv.save(); cv.clipPath(G.disco(), doAntiAlias=True)
    for i in range(30):    # ondulação do mar (riscos claros) que corre para a direita com k_corre
        la = -30 + 45 * _h(i, 2); lo = -34 + 34 * _h(i, 3) + 40 * k_corre * (0.3 + 0.7 * _h(i, 4)) + 2 * math.sin(t * 1.5 + i)
        x, y, z = G.tela(la, lo)
        if z > 0:
            cv.drawLine(x - 30 * zoom, y, x + 30 * zoom, y, borda(0xFFBFE6FF, 5 * zoom, 0.45))
    cv.restore()
    xc, yc, _ = G.tela(-9, -35)     # a costa do Nordeste
    if k_recua > 0:
        for i in range(3):
            bx, by, _ = G.tela(-12 + 4 * i, -37.6 + 0.5 * _h(i, 2))
            sb = 24 * zoom; cv.save(); cv.translate(bx, by); cv.rotate(20 * (i - 1))
            casco = skia.Path(); casco.moveTo(-sb, 0); casco.lineTo(sb, 0); casco.lineTo(sb * 0.7, sb * 0.45); casco.lineTo(-sb * 0.7, sb * 0.45); casco.close()
            cv.drawPath(casco, pt(0xFFB5523A)); cv.drawLine(0, 0, 0, -sb * 1.3, borda(0xFF3A2E26, 3 * zoom))
            vela = skia.Path(); vela.moveTo(0, -sb * 1.2); vela.lineTo(sb * 0.8, -sb * 0.1); vela.lineTo(0, -sb * 0.1); vela.close(); cv.drawPath(vela, pt(0xFFF5F0E6))
            cv.restore()
    if k_onda > 0:     # a onda gigante "esperada" chegando na costa brasileira
        ox, oy = xc + 230 * zoom, yc; sc = 1.4 * zoom * GF.pop(k_onda)
        on = skia.Path(); on.moveTo(ox - 160 * sc, oy + 60 * sc); on.cubicTo(ox - 120 * sc, oy - 170 * sc, ox + 120 * sc, oy - 200 * sc, ox + 140 * sc, oy - 40 * sc)
        on.cubicTo(ox + 60 * sc, oy - 120 * sc, ox - 10 * sc, oy - 40 * sc, ox + 20 * sc, oy + 60 * sc); on.close()
        cv.drawPath(on, pt(0xFF3F9BE0, 0.95)); cv.drawPath(on, borda(0xFFE8F6FF, 8 * sc))
        if k_x > 0:
            kk = cl(k_x * 1.5)
            cv.drawLine(ox - 190 * sc, oy - 180 * sc, ox - 190 * sc + 380 * sc * kk, oy - 180 * sc + 280 * sc * kk, borda(VERMELHO, 26 * sc))
            if k_x > 0.5:
                cv.drawLine(ox + 190 * sc, oy - 180 * sc, ox + 190 * sc - 380 * sc * cl((k_x - 0.5) * 3), oy - 180 * sc + 280 * sc * cl((k_x - 0.5) * 3), borda(VERMELHO, 26 * sc))
            if k_x > 0.7:
                rotulo(cv, "?", ox + 260 * sc, oy - 160 * sc, cl((k_x - 0.7) / 0.3), tam=260, cor=AMARELO)
    if k_corre > 0:     # a seta grande até a África
        xa, ya, _ = G.tela(-8, -33); xb, yb, _ = G.tela(-2, -33 + 25 * cl(k_corre))
        cv.drawLine(xa, ya, xb, yb, borda(ESCURO, 66 * zoom, 0.8)); cv.drawLine(xa, ya, xb, yb, borda(AMARELO, 46 * zoom))
        a = math.atan2(yb - ya, xb - xa); sz = 80 * zoom
        tri = skia.Path(); tri.moveTo(xb + math.cos(a) * sz, yb + math.sin(a) * sz); tri.lineTo(xb + math.cos(a + 2.3) * sz, yb + math.sin(a + 2.3) * sz)
        tri.lineTo(xb + math.cos(a - 2.3) * sz, yb + math.sin(a - 2.3) * sz); tri.close(); cv.drawPath(tri, pt(AMARELO))
    for nome, (la, lo) in (("BRASIL", (-6, -41)), ("ÁFRICA", (6, 6))):
        x, y, z = G.tela(la, lo)
        if z > 0 and -100 < x < OW + 100:
            f = skia.Font(ROBOTO, 74 * min(1.4, zoom)); w = f.measureText(nome); x = min(OW - 40 - w / 2, max(40 + w / 2, x))
            GF.texto_contorno(cv, nome, x - w / 2, y, f, BRANCO, w=12)
    return GF.snap(s)


def insert_balanca(t, k_gira=1.0, zoom=1.0):
    """O visor da balança girando até "+200 g" (o resto do peso fica embaçado)."""
    s, cv = _sup()
    cv.drawRect(skia.Rect.MakeWH(OW, OH), skia.Paint(Shader=_lin(0, 0, 0, OH, [0xFF8A8F96, 0xFF5E636B])))
    for i in range(40):       # asfalto e pedrinhas
        cv.drawCircle(_h(i, 1) * OW, _h(i, 2) * OH, 4 + 10 * _h(i, 3), pt(0xFF3E4249, 0.5))
    cv.save(); cv.translate(OW / 2, OH * 0.52); cv.scale(zoom, zoom); cv.translate(-OW / 2, -OH * 0.52)
    balanca(cv, OW / 2, OH * 0.52, OW * 0.86, t, persp=0.62)
    vw, vh = OW * 0.86 * 0.42, OW * 0.86 * 0.62 * 0.24; vx = OW / 2 - vw / 2; vy = OH * 0.52 - OW * 0.86 * 0.62 * 0.38
    cv.save(); cv.clipRect(skia.Rect.MakeXYWH(vx, vy, vw, vh))
    k = sv(k_gira); n = int(k * 200)
    for j, off in enumerate((-1, 0, 1)):     # números rolando
        val = max(0, n + off * 37)
        _txt(cv, f"+{val} g", OW / 2, vy + vh * 0.78 + off * vh * (1 - k) * 0.9, vh * 0.62, 0xFF8CFFB8, a=1.0 if off == 0 else 0.4 * (1 - k))
    cv.restore()
    cv.restore()
    if k_gira >= 1:
        rotulo(cv, "+200 g", OW / 2, OH * 0.22, cl((t - 0.0) * 3), tam=150, cor=AMARELO)
    return GF.snap(s)


def insert_relogio(t, ang_h, ang_m, k_trava=0.0, k_rot=0.0):
    """Relógio de 24 horas (desenho nosso). Os ponteiros giram e travam (k_trava: tremida na trava)."""
    s, cv = _sup(); G13.fundo_marinho(cv, t)
    cx, cy, r = OW / 2, OH * 0.48, OW * 0.38
    if k_trava > 0:
        cx += 10 * math.sin(t * 70) * (1 - k_trava); cy += 6 * math.cos(t * 60) * (1 - k_trava)
    cv.drawCircle(cx, cy, r * 1.08, pt(0xFF000000, 0.4, MaskFilter=_blur(20)))
    cv.drawCircle(cx, cy, r, pt(0xFFFBF7EE)); cv.drawCircle(cx, cy, r, borda(0xFFC8372D, r * 0.07))
    for i in range(24):
        a = math.radians(-90 + i * 15)
        cv.drawLine(cx + math.cos(a) * r * 0.86, cy + math.sin(a) * r * 0.86, cx + math.cos(a) * r * 0.93, cy + math.sin(a) * r * 0.93, borda(ESCURO, 6 if i % 6 == 0 else 3))
        if i % 2 == 0:
            _txt(cv, str(i if i else 24), cx + math.cos(a) * r * 0.72, cy + math.sin(a) * r * 0.72 + r * 0.04, r * 0.11, ESCURO)
    _txt(cv, "24 h", cx, cy + r * 0.42, r * 0.12, 0xFFC8372D)
    for ang, L, w in ((ang_h, 0.48, 0.045), (ang_m, 0.7, 0.025)):
        a = math.radians(ang - 90); cv.drawLine(cx, cy, cx + math.cos(a) * r * L, cy + math.sin(a) * r * L, borda(ESCURO, r * w))
    cv.drawCircle(cx, cy, r * 0.05, pt(0xFFC8372D))
    if k_trava > 0:
        linhas_parada(cv, cx, cy, r, 1 - k_trava, t)
    rotulo(cv, "24 h", OW / 2, OH * 0.14, k_rot, tam=120, cor=AMARELO)
    return GF.snap(s)


def _folha(cv, x, y, w, h, num, topo="DIAS"):
    """Folha de calendário nossa: faixa vermelha no topo com a palavra e o número grande."""
    cv.drawRRect(G13._rr(x, y, w, h, 18), pt(0xFFFBF7EE)); cv.drawRRect(G13._rr(x, y, w, h * 0.22, 18), pt(0xFFC8372D))
    cv.drawRect(skia.Rect.MakeXYWH(x, y + h * 0.12, w, h * 0.1), pt(0xFFC8372D))
    _txt(cv, topo, x + w / 2, y + h * 0.16, h * 0.11, BRANCO)
    _txt(cv, num, x + w / 2, y + h * 0.78, h * (0.5 if len(num) < 3 else 0.42), 0xFF1F2A44)


def insert_calendario(t, k_voa, k_rot=0.0):
    """Calendário de parede: as 365 folhas voam de uma vez; rótulo "1 DIA = 1 ANO"."""
    s, cv = _sup(); G13._parede(cv, t)
    x, y, w, h = OW * 0.2, OH * 0.3, OW * 0.6, OH * 0.4
    for i in range(60):       # folhas soltas voando (as 365 viram um bolo de folhas)
        f = cl(k_voa * 1.3 - _h(i, 4) * 0.3)
        if f <= 0:
            continue
        a = _h(i, 1) * 6.28; L = 1400 * f * (0.4 + 0.6 * _h(i, 2))
        px = OW / 2 + math.cos(a) * L * 0.8 + 400 * f; py = OH * 0.5 + math.sin(a) * L * 0.6 - 300 * f
        cv.save(); cv.translate(px, py); cv.rotate(f * 700 * (_h(i, 3) - 0.5)); cv.scale(0.5, 0.5)
        _folha(cv, -w / 2, -h / 2, w, h, str(1 + int(_h(i, 5) * 364)))
        cv.restore()
    _folha(cv, x, y, w, h, "365" if k_voa < 0.5 else "1", topo="DIAS" if k_voa < 0.5 else "DIA")
    rotulo(cv, "1 DIA = 1 ANO", OW / 2, OH * 0.16, k_rot, tam=118, cor=AMARELO)
    return GF.snap(s)


def insert_cronometro(t, k_num, zoom=1.0):
    """Cronômetro: "+0,002 s" (o dia ficando mais longo)."""
    s, cv = _sup(); G13.fundo_marinho(cv, t)
    cv.save(); cv.translate(OW / 2, OH * 0.5); cv.scale(zoom, zoom); cv.translate(-OW / 2, -OH * 0.5)
    cx, cy, r = OW / 2, OH * 0.5, OW * 0.34
    cv.drawRoundRect(skia.Rect.MakeXYWH(cx - 40, cy - r - 90, 80, 70), 14, 14, pt(0xFFBFC7D6))
    cv.drawCircle(cx, cy, r * 1.06, pt(0xFF000000, 0.4, MaskFilter=_blur(18)))
    cv.drawCircle(cx, cy, r, pt(0xFFEFF2F7)); cv.drawCircle(cx, cy, r, borda(0xFF7A8597, 18))
    for i in range(60):
        a = math.radians(-90 + i * 6)
        cv.drawLine(cx + math.cos(a) * r * 0.88, cy + math.sin(a) * r * 0.88, cx + math.cos(a) * r * (0.8 if i % 5 == 0 else 0.84), cy + math.sin(a) * r * (0.8 if i % 5 == 0 else 0.84), borda(ESCURO, 4))
    a = math.radians(-90 + 0.72 * k_num)      # 0,002 s: o ponteiro mal se mexe
    cv.drawLine(cx, cy, cx + math.cos(a) * r * 0.82, cy + math.sin(a) * r * 0.82, borda(VERMELHO, 9)); cv.drawCircle(cx, cy, 16, pt(VERMELHO))
    cv.drawRoundRect(skia.Rect.MakeXYWH(cx - r * 0.62, cy + r * 0.22, r * 1.24, r * 0.34), 20, 20, pt(0xFF1B2A24))
    val = f"+0,{int(round(2 * cl(k_num))):03d} s"
    _txt(cv, val, cx, cy + r * 0.48, r * 0.24, 0xFF8CFFB8)
    cv.restore()
    rotulo(cv, "+0,002 s", OW / 2, OH * 0.16, cl((k_num - 0.7) / 0.3), tam=140, cor=AMARELO)
    return GF.snap(s)


def contador_anos(cv, x, y, k, t=0.0, a0=2026, a1=2126):
    """Contador de anos (placar mecânico) que passa de 2026 para 2126."""
    if k <= 0:
        return
    ano = int(a0 + (a1 - a0) * sv(k)); txt = str(ano); w = 120
    cv.drawRoundRect(skia.Rect.MakeXYWH(x - 2.2 * w, y - w * 0.95, 4.4 * w, w * 1.3), 26, 26, pt(0xFF1B2440, 0.92))
    for i, ch in enumerate(txt):
        xx = x - 1.5 * w + i * w
        cv.drawRoundRect(skia.Rect.MakeXYWH(xx - w * 0.42, y - w * 0.8, w * 0.84, w * 1.0), 12, 12, pt(0xFF2C3650))
        _txt(cv, ch, xx, y, w * 0.82, AMARELO if i >= 2 else BRANCO)
    _txt(cv, "ANOS", x, y + w * 0.75, 52, BRANCO)


def insert_oceanos(t, k_escorre, zoom=1.0):
    """A Terra parada e escura; os oceanos escorrem do equador para os polos (gancho da parte 2)."""
    s, cv = _sup(); espaco(cv, t * 0.3, deriva=0.2)
    R = 440 * zoom; G = Globo(OW / 2, OH * 0.48, R, lat0=6.0, lon0=-30.0)
    desenhar_globo(cv, G, t, noite=0.25, nuvens=0.2, escuro=0.55)
    cv.save(); cv.clipPath(G.disco(), doAntiAlias=True)
    k = sv(k_escorre)
    for s_ in (1, -1):        # dois bojos de água subindo para os polos
        for i in range(10):
            lo = -90 + 18 * i; la_a = s_ * 8; la_b = s_ * (8 + 55 * k * (0.6 + 0.4 * _h(i, 3)))
            pts = [(la_a + (la_b - la_a) * j / 12, lo + 3 * math.sin(j * 0.8 + t)) for j in range(13)]
            p = G.caminho(pts, fechar=False)
            if p is not None:
                cv.drawPath(p, borda(0xFF7FD0FF, R * 0.035, 0.55 * k))
        x, y, z = G.tela(s_ * (8 + 60 * k), -30)
        cv.drawCircle(x, y, R * 0.16 * k, pt(0xFF3F9BE0, 0.6 * k, MaskFilter=_blur(R * 0.06)))
    cv.restore()
    cv.drawCircle(OW / 2, OH * 0.48, R * 1.5, pt(0xFF000000, 0.0))
    return GF.snap(s)


def macro_casquinha(t, fundo, k_gota):
    """Insert da casquinha em macro, sobre o fundo da rua bem desfocado: uma gota escorre pela bola e pinga."""
    s, cv = _sup()
    if fundo is not None:
        b = cv2.GaussianBlur(fundo, (0, 0), 28); cv.drawImage(GF.skimg(b), 0, 0)
    else:
        cv.drawRect(skia.Rect.MakeWH(OW, OH), skia.Paint(Shader=_lin(0, 0, 0, OH, [0xFFFFE2B8, 0xFFB98C6A])))
    for i in range(14):     # bokeh quente da manhã
        cv.drawCircle(_h(i, 1) * OW, _h(i, 2) * OH * 0.6, 40 + 80 * _h(i, 3), pt(0xFFFFE6B0, 0.12, MaskFilter=_blur(30)))
    u = 5200 * (1 + 0.06 * t)
    casquinha(cv, OW * 0.47, OH * 0.58, u, derrete=0.25 + 0.3 * k_gota, gota=None, t=t)
    # a gota: escorre pela bola (0–0,6) e pinga (0,6–1)
    r = 0.042 * u; cy = OH * 0.58 - 0.02 * u - r * 0.75
    if k_gota < 0.6:
        f = k_gota / 0.6; gx = OW * 0.47 + r * 0.55; gy = cy + r * 0.2 + f * r * 0.7
        cv.drawLine(gx, cy, gx, gy, borda(0xFFF6A3C0, r * 0.14)); cv.drawCircle(gx, gy, r * 0.12 * (1 + f * 0.5), pt(0xFFF6A3C0))
    else:
        f = (k_gota - 0.6) / 0.4; gx = OW * 0.47 + r * 0.55; gy = cy + r * 0.9 + f * f * OH * 0.6
        cv.drawCircle(gx, gy, r * 0.16, pt(0xFFF6A3C0)); cv.drawCircle(gx - r * 0.05, gy - r * 0.05, r * 0.05, pt(0xFFFFFFFF, 0.7))
    return GF.snap(s)
