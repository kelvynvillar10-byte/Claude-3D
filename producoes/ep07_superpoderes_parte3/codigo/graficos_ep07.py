#!/usr/bin/env python3
"""EP07 (Parte 3) — efeitos e inserts novos (desenho próprio do canal, sem marca de terceiros):

- a criatura saindo do portal (corpo inteiro acima da cintura, chifres, olhos e veias vermelhas; desenho nosso, que
  continua a silhueta mostrada na Parte 2);
- a energia da armadura sendo absorvida;
- os pilares de pedra do Jubileu, o tornado do Davi;
- a esfera de energia dos três poderes juntos (ciano + rocha + vento);
- a criatura se desfazendo em luz;
- o dispositivo misterioso e o holograma;
- os inserts "jovens com poderes pelo mundo" e "alguém estava procurando";
- a etiqueta "PARTE 3" e a cartela final.

Reaproveita os efeitos do EP05 (graficos_ep05) e do EP06 (graficos_ep06). Tudo em px de tela, determinístico por (t, semente)."""
import math, sys
from pathlib import Path
import numpy as np, skia

AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[2]
sys.path.insert(0, str(RAIZ / "producoes" / "ep06_superpoderes_parte2" / "codigo"))
import graficos_ep06 as G6                                                   # noqa: E402
G5 = G6.G5; GF = G6.GF
OW, OH = GF.OW, GF.OH; pt, borda, blur, brilho = GF.pt, GF.borda, G5.blur, G5.brilho
ROXO, ROXO_C, VERM, VERM_C, CRIA, CRIA_S = G6.ROXO, G6.ROXO_C, G6.VERM, G6.VERM_C, G6.CRIA, G6.CRIA_S
CIANO, TERRA_C, VENTO = G5.HALO, 0xFFE0A060, 0xFFF4F7FF
HOLO, HOLO_C = 0xFF4FC8FF, 0xFFCDF3FF


# ======================================================================= a criatura
def _cabeca(s):
    """Cabeça larga e angulosa (origem no centro da cabeça; s = largura)."""
    p = skia.Path(); w, h = s, s * 1.05
    p.moveTo(-w * 0.5, -h * 0.15); p.cubicTo(-w * 0.52, -h * 0.55, -w * 0.25, -h * 0.62, 0, -h * 0.6)
    p.cubicTo(w * 0.25, -h * 0.62, w * 0.52, -h * 0.55, w * 0.5, -h * 0.15)
    p.lineTo(w * 0.42, h * 0.25); p.lineTo(w * 0.18, h * 0.48); p.lineTo(-w * 0.18, h * 0.48); p.lineTo(-w * 0.42, h * 0.25); p.close()
    return p


def _chifre(s, lado):
    """Chifre grosso na base, curvando para fora e para cima."""
    p = skia.Path(); x0 = lado * s * 0.3
    p.moveTo(x0 - lado * s * 0.16, -s * 0.42)
    p.cubicTo(x0 + lado * s * 0.35, -s * 0.75, x0 + lado * s * 0.85, -s * 0.85, x0 + lado * s * 0.8, -s * 1.5)
    p.cubicTo(x0 + lado * s * 0.62, -s * 1.05, x0 + lado * s * 0.32, -s * 0.9, x0 + lado * s * 0.18, -s * 0.52); p.close()
    return p


def _tronco(s):
    """Ombros, peito e cintura (origem na base da cintura, y para cima negativo)."""
    p = skia.Path()
    p.moveTo(-s * 1.15, 0); p.cubicTo(-s * 1.3, -s * 0.9, -s * 1.7, -s * 1.6, -s * 2.15, -s * 2.05)
    p.cubicTo(-s * 2.35, -s * 2.4, -s * 2.0, -s * 2.85, -s * 1.4, -s * 2.85)
    p.cubicTo(-s * 0.9, -s * 2.9, -s * 0.5, -s * 3.0, 0, -s * 3.0)
    p.cubicTo(s * 0.5, -s * 3.0, s * 0.9, -s * 2.9, s * 1.4, -s * 2.85)
    p.cubicTo(s * 2.0, -s * 2.85, s * 2.35, -s * 2.4, s * 2.15, -s * 2.05)
    p.cubicTo(s * 1.7, -s * 1.6, s * 1.3, -s * 0.9, s * 1.15, 0); p.close()
    return p


def _braco(cv, s, lado, ang, garra=0.0):
    """Braço em dois segmentos (ombro → cotovelo para fora, antebraço descendo), com mão e garras. ang = abertura (graus)."""
    ox, oy = lado * s * 1.95, -s * 2.35
    a1 = math.radians(ang + 20) * lado; ex, ey = ox + math.sin(a1) * s * 1.5, oy + math.cos(a1) * s * 1.5
    a2 = math.radians(ang * 0.4 - 10) * lado; hx, hy = ex + math.sin(a2) * s * 1.45, ey + math.cos(a2) * s * 1.45
    for (x0, y0, x1, y1, w) in ((ox, oy, ex, ey, s * 0.95), (ex, ey, hx, hy, s * 0.72)):
        p = skia.Paint(AntiAlias=True, Color=CRIA, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap)
        cv.drawLine(x0, y0, x1, y1, p)
        q = skia.Paint(AntiAlias=True, Color=ROXO, Style=skia.Paint.kStroke_Style, StrokeWidth=s * 0.04, StrokeCap=skia.Paint.kRound_Cap); q.setAlphaf(0.5)
        nx, ny = (y1 - y0), -(x1 - x0); L = math.hypot(nx, ny) or 1; nx, ny = nx / L * w / 2 * lado, ny / L * w / 2 * lado
        cv.drawLine(x0 + nx, y0 + ny, x1 + nx, y1 + ny, q)
    cv.drawCircle(hx, hy, s * 0.42, pt(CRIA))
    for j in range(4):                                       # garras
        ga = a2 + math.radians(-45 + 30 * j) * (1 - 0.5 * garra)
        gx, gy = hx + math.sin(ga) * s * 0.38, hy + math.cos(ga) * s * 0.38
        g = skia.Path(); g.moveTo(gx - s * 0.07, gy); g.lineTo(gx + math.sin(ga) * s * 0.34, gy + math.cos(ga) * s * 0.34); g.lineTo(gx + s * 0.07, gy); g.close()
        cv.drawPath(g, pt(0xFFD8CFC4))
    return hx, hy


def criatura(cv, cx, cy, s, t, k=1.0, olhos=1.0, boca=0.0, energia=0.0, dissolve=0.0, bracos=(25, 25), garra=0.0, semente=3):
    """A criatura gigante acima da cintura. (cx, cy) = base da cintura; s = largura da cabeça (px).
    k: saindo do portal (0 → 1: sobe e aparece); boca: rugido (0 → 1); energia: núcleo roxo no peito (o que absorveu);
    dissolve: desfaz-se em luz (0 → 1); bracos: ângulos dos dois braços (graus, para fora)."""
    if k <= 0 or dissolve >= 1:
        return
    a = min(1.0, k * 1.6) * (1 - dissolve)
    cy = cy + (1 - GF.ease(k)) * s * 2.6          # sobe de dentro do portal
    sc = 0.75 + 0.25 * GF.ease(k)
    cv.save(); cv.translate(cx, cy); cv.scale(sc, sc)
    resp = 1 + 0.012 * math.sin(t * 2.2)
    cv.scale(resp, 1 / resp)
    lay = skia.Paint(); lay.setAlphaf(a); cv.saveLayer(None, lay)
    brilho(cv, 0, -s * 2.0, s * 3.2, ROXO, 0.55)
    tr = _tronco(s); grad = skia.GradientShader.MakeLinear([(0, -s * 3.0), (0, 0)], [CRIA_S, CRIA])
    for lado, ang in ((-1, bracos[0]), (1, bracos[1])):          # braços atrás do tronco
        if ang is not None:
            _braco(cv, s, lado, ang, garra)
    cv.saveLayer(None, skia.Paint())                             # tronco e cabeça numa camada: só a cintura some no portal
    cv.drawPath(tr, skia.Paint(AntiAlias=True, Shader=grad)); cv.drawPath(tr, borda(ROXO, s * 0.06, 0.7))
    rng = np.random.default_rng(semente)
    cv.save(); cv.clipPath(tr, doAntiAlias=True)
    for i in range(7):                                           # veias vermelhas no peito e nos ombros
        x0 = rng.uniform(-1.6, 1.6) * s; y0 = -rng.uniform(0.3, 2.6) * s; pth = skia.Path(); pth.moveTo(x0, y0)
        for j in range(1, 5):
            pth.lineTo(x0 + rng.normal(0, 0.18) * s * j, y0 - rng.uniform(0.1, 0.25) * s * j)
        cv.drawPath(pth, borda(VERM, s * 0.035, 0.55 * (0.6 + 0.4 * math.sin(t * 5 + i))))
    cv.restore()
    if energia > 0:                                              # a energia roubada da armadura acende no peito
        brilho(cv, 0, -s * 1.9, s * (0.6 + 0.6 * energia), ROXO, min(1.0, energia * 1.3))
        cv.drawCircle(0, -s * 1.9, s * 0.22 * energia, pt(ROXO_C, min(1.0, energia * 1.5)))
    cv.save(); cv.translate(0, -s * 3.45); cv.scale(1.3, 1.3)    # cabeça
    for lado in (-1, 1):
        ch = _chifre(s, lado); cv.drawPath(ch, pt(0xFF5A4660)); cv.drawPath(ch, borda(ROXO, s * 0.03, 0.5))
    cb = _cabeca(s); cv.drawPath(cb, pt(CRIA)); cv.drawPath(cb, borda(ROXO, s * 0.05, 0.7))
    sb = skia.Path(); sb.moveTo(-s * 0.42, -s * 0.2); sb.lineTo(0, -s * 0.08); sb.lineTo(s * 0.42, -s * 0.2); cv.drawPath(sb, borda(0xFF2B1D2E, s * 0.12))
    if olhos > 0:
        for lado in (-1, 1):
            ex, ey = lado * s * 0.2, -s * 0.05
            brilho(cv, ex, ey, s * 0.22, VERM, olhos)
            o = skia.Path(); o.moveTo(ex - lado * s * 0.13, ey - s * 0.05); o.lineTo(ex + lado * s * 0.13, ey + s * 0.02); o.lineTo(ex - lado * s * 0.1, ey + s * 0.05); o.close()
            cv.drawPath(o, pt(VERM_C, olhos))
    ab = s * (0.04 + 0.22 * boca)                                # boca serrilhada, acesa por dentro no rugido
    m = skia.Path(); m.moveTo(-s * 0.22, s * 0.28)
    for j in range(1, 6):
        m.lineTo(-s * 0.22 + s * 0.088 * j, s * 0.28 + (ab if j % 2 else ab * 0.4))
    m.lineTo(s * 0.22, s * 0.28); m.lineTo(s * 0.18, s * 0.28 - ab * 0.3); m.lineTo(-s * 0.18, s * 0.28 - ab * 0.3); m.close()
    cv.drawPath(m, pt(0xFF05020A)); cv.drawPath(m, pt(VERM, 0.4 + 0.6 * boca))
    if boca > 0:
        brilho(cv, 0, s * 0.35, s * 0.6 * boca, VERM, boca)
    cv.restore()
    g = skia.GradientShader.MakeLinear([(0, -s * 0.9), (0, 0)], [0x00000000, 0xFF000000])   # a cintura some no portal
    pm = skia.Paint(AntiAlias=True, Shader=g, BlendMode=skia.BlendMode.kDstOut); cv.drawRect(skia.Rect.MakeLTRB(-s * 3, -s * 0.9, s * 3, s * 0.2), pm)
    cv.restore()
    cv.restore()
    cv.restore()
    if dissolve > 0:                                             # desfaz-se em luz branca e partículas
        brilho(cv, cx, cy - s * 2.4 * sc, s * (2 + 3 * dissolve), 0xFFFFFFFF, min(1.0, 1.5 * dissolve) * (1 - dissolve * 0.6))
        rng = np.random.default_rng(semente + 9)
        for i in range(70):
            ang = rng.uniform(0, 2 * math.pi); d = rng.uniform(0.2, 1.0) * s * 4 * dissolve
            px, py = cx + math.cos(ang) * d * 1.2, cy - s * 2.2 + math.sin(ang) * d - dissolve * s
            cv.drawCircle(px, py, s * rng.uniform(0.03, 0.09) * (1 - dissolve * 0.5), pt([ROXO_C, 0xFFFFFFFF, VERM_C][i % 3], 1 - dissolve))


def mao_da_criatura(cv, s, cx, cy):
    """Posição (px) da mão direita da criatura, para ligar a mão gigante ao corpo."""
    return cx + s * 2.0, cy - s * 2.4


def absorver(cv, a, b, t, k, semente=7):
    """Fios de energia roxa saindo do núcleo da armadura (a) e subindo até a criatura (b)."""
    if k <= 0:
        return
    for j in range(3):
        G5.raio(cv, a, b, t + j * 0.13, semente + j, larg=5 - j, forca=0.75 * k, ramos=1, cor=ROXO, nucleo=ROXO_C)
    for m in range(18):
        f = (t * 1.6 + m / 18) % 1.0; px = a[0] + (b[0] - a[0]) * f + 30 * math.sin(f * 9 + m); py = a[1] + (b[1] - a[1]) * f
        cv.drawCircle(px, py, 7 * (1 - 0.5 * f), pt(ROXO_C, k * (1 - 0.4 * f)))
    brilho(cv, a[0], a[1], 70, ROXO, k)


# ======================================================================= os poderes juntos
def pilar(cv, x, y, w, h_max, k, semente=1, a=1.0):
    """Pilar de pedra subindo do chão (x, y = centro da base; w, h_max em px; k 0 → 1)."""
    if k <= 0:
        return
    h = h_max * GF.ease(k); rng = np.random.default_rng(semente)
    topo = [(-w / 2, -h + rng.uniform(-0.05, 0.05) * w), (-w * 0.2, -h - rng.uniform(0.05, 0.2) * w), (w * 0.15, -h - rng.uniform(0.1, 0.3) * w),
            (w / 2, -h + rng.uniform(-0.05, 0.08) * w)]
    p = skia.Path(); p.moveTo(-w * 0.55, 0)
    for q in topo:
        p.lineTo(x * 0 + q[0], q[1])
    p.lineTo(w * 0.55, 0); p.close()
    cv.save(); cv.translate(x, y)
    cv.drawPath(p, pt(G5.ROCHA, a))
    cv.save(); cv.clipPath(p, doAntiAlias=True)
    cv.drawRect(skia.Rect.MakeLTRB(w * 0.12, -h * 1.3, w * 0.7, 0), pt(G5.ROCHA_S, a))
    cv.drawRect(skia.Rect.MakeLTRB(-w * 0.7, -h * 1.3, -w * 0.3, 0), pt(G5.ROCHA_C, 0.6 * a))
    for j in range(int(3 + h / max(1.0, w) * 2)):
        y0 = -rng.uniform(0.05, 0.95) * h; cv.drawLine(-w * 0.45, y0, w * rng.uniform(-0.1, 0.4), y0 - rng.uniform(0.02, 0.1) * h, borda(0xFF3A2C22, max(2.0, w * 0.03), a))
    brilho(cv, 0, -h * 0.1, w * 0.5, TERRA_C, 0.35 * a)          # o brilho do poder na base
    cv.restore()
    cv.drawPath(p, borda(0xFF2A1D17, max(2.0, w * 0.04), a))
    cv.restore()
    if k < 1:
        G5.poeira(cv, x, y, w * 1.4, k * 3, min(1.0, 1.4 * (1 - k)))


def tornado(cv, cx, y_top, y_bot, w_top, w_bot, t, k, semente=5):
    """Funil de vento em volta da criatura: anéis claros girando, mais largos em cima; detritos orbitando."""
    if k <= 0:
        return
    n = 16; rng = np.random.default_rng(semente)
    for i in range(n):
        u = i / (n - 1); y = y_bot + (y_top - y_bot) * u; w = (w_bot + (w_top - w_bot) * u ** 0.8) * (0.4 + 0.6 * GF.ease(k))
        ph = t * 7 + i * 0.6; dx = math.sin(t * 1.3 + u * 3) * w * 0.08
        r = skia.Rect.MakeLTRB(cx + dx - w / 2, y - w * 0.09, cx + dx + w / 2, y + w * 0.09)
        ini = (math.degrees(ph) % 360)
        cv.drawArc(r, ini, 200, False, borda(VENTO, 6 + 6 * u, 0.55 * k))
        cv.drawArc(r, ini + 210, 110, False, borda(0xFFB8C8D8, 4 + 4 * u, 0.35 * k))
    for i in range(26):
        u = rng.uniform(0, 1); y = y_bot + (y_top - y_bot) * u; w = w_bot + (w_top - w_bot) * u
        ang = t * (5 + rng.uniform(0, 3)) + rng.uniform(0, 6.3); px = cx + math.cos(ang) * w * 0.5; py = y + math.sin(ang) * w * 0.08
        if math.sin(ang) > -0.2:
            G5.pedra(cv, px, py, 18 + rng.uniform(0, 26), 14 + rng.uniform(0, 18), semente=i, ang=ang * 40, a=k)


def feixe(cv, a, b, t, cor, forca, semente=1, larg=10):
    """Feixe de poder de a até b (raio com núcleo claro), para os ataques combinados."""
    if forca > 0:
        G5.raio(cv, a, b, t, semente, larg=larg, forca=forca, ramos=1, cor=cor, nucleo=0xFFFFFFFF)
        brilho(cv, a[0], a[1], larg * 4, cor, forca)


def esfera(cv, x, y, r, t, k):
    """A esfera de energia dos três poderes: núcleo branco, arcos ciano, lascas de rocha girando e um anel de vento."""
    if k <= 0 or r <= 1:
        return
    brilho(cv, x, y, r * 2.4, 0xFFFFFFFF, 0.55 * k)
    brilho(cv, x, y, r * 1.6, CIANO, 0.8 * k)
    g = skia.GradientShader.MakeRadial((x, y), r, [0xFFFFFFFF, 0xFFBFF6FF, 0xFF6FB8FF])
    pc = skia.Paint(AntiAlias=True, Shader=g); pc.setAlphaf(min(1.0, k)); cv.drawCircle(x, y, r, pc)
    G5.arcos(cv, x, y, r * 1.25, t, 17, n=6, forca=k)
    for i in range(7):                                           # lascas de rocha em órbita
        ang = t * 3.2 + i * 2 * math.pi / 7; px, py = x + math.cos(ang) * r * 1.45, y + math.sin(ang) * r * 0.5
        if math.sin(ang) > -0.3:
            G5.pedra(cv, px, py + r * 0.08, r * 0.22, r * 0.17, semente=40 + i, ang=math.degrees(ang), a=k)
    rr = skia.Rect.MakeLTRB(x - r * 1.7, y - r * 0.32, x + r * 1.7, y + r * 0.32)
    cv.drawArc(rr, math.degrees(t * 5) % 360, 240, False, borda(VENTO, r * 0.07, 0.7 * k))
    cv.drawArc(rr.makeOutset(r * 0.12, r * 0.05), math.degrees(t * 5 + 2) % 360, 150, False, borda(TERRA_C, r * 0.04, 0.6 * k))


def impacto_luz(cv, x, y, s, k):
    """Explosão de luz branca e anel de choque (o último ataque acertando)."""
    if k <= 0 or k >= 1:
        return
    brilho(cv, x, y, s * (0.8 + 3 * k), 0xFFFFFFFF, 1 - k)
    for j in range(2):
        r = s * (0.5 + 3.5 * max(0.0, k - 0.1 * j))
        cv.drawCircle(x, y, r, borda([CIANO, 0xFFFFFFFF][j], s * 0.08 * (1 - k) + 2, 0.8 * (1 - k)))
    GF.raios(cv, x, y, k * 3, cor=0xFFFFFFFF, n=16, r0=s * 0.4, r1=s * 4, a=0.18 * (1 - k))


# ======================================================================= o dispositivo
def dispositivo(cv, x, y, s, t, ligado=0.0, ang=0.0):
    """Disco hexagonal de metal escuro, com núcleo azul que pulsa e três luzinhas (s = largura em px)."""
    cv.save(); cv.translate(x, y); cv.rotate(ang)
    hx = skia.Path()
    for i in range(6):
        a = math.radians(60 * i + 30); q = (math.cos(a) * s / 2, math.sin(a) * s / 2 * 0.62)
        hx.moveTo(*q) if i == 0 else hx.lineTo(*q)
    hx.close()
    sh = skia.Path(hx); sh.offset(0, s * 0.08); cv.drawPath(sh, pt(0xFF15171C))           # espessura
    cv.drawPath(hx, pt(0xFF3A3F4A)); cv.drawPath(hx, borda(0xFFB8C2CF, max(1.5, s * 0.03)))
    pul = 0.5 + 0.5 * math.sin(t * 5)
    brilho(cv, 0, 0, s * (0.3 + 0.4 * ligado), HOLO, (0.3 + 0.7 * ligado) * (0.6 + 0.4 * pul))
    cv.drawOval(skia.Rect.MakeXYWH(-s * 0.14, -s * 0.09, s * 0.28, s * 0.18), pt(HOLO_C if ligado > 0.2 else 0xFF2E6A8A))
    for i in range(3):
        a = math.radians(-150 + 60 * i); on = (int(t * 4) + i) % 3 == 0
        cv.drawCircle(math.cos(a) * s * 0.32, math.sin(a) * s * 0.2, s * 0.03, pt(HOLO_C if on else 0xFF26303A))
    cv.restore()


def holograma(cv, x, y, w, h, t, k, conteudo=None, dx=0.0, dy=0.0):
    """Cone de luz azul saindo do dispositivo (x, y) e o painel do holograma acima (w × h px), deslocado dx (px) para o lado
    (para não cobrir o rosto de quem segura)."""
    if k <= 0:
        return
    e = GF.ease(k); xc = x + dx * e; yb = y - h * 0.25 - dy * e
    px0, py0 = xc - w / 2 * e, yb - h * e; px1, py1 = xc + w / 2 * e, yb
    cone = skia.Path(); cone.moveTo(x - 8, y); cone.lineTo(px0, py1); cone.lineTo(px1, py1); cone.lineTo(x + 8, y); cone.close()
    g = skia.GradientShader.MakeLinear([(0, y), (0, py1)], [0x884FC8FF, 0x104FC8FF]); cv.drawPath(cone, skia.Paint(AntiAlias=True, Shader=g))
    r = skia.Rect.MakeLTRB(px0, py0, px1, py1)
    cv.drawRect(r, pt(0xFF0A2A44, 0.55 * k)); cv.drawRect(r, borda(HOLO, 4, 0.9 * k))
    cv.save(); cv.clipRect(r)
    for i in range(int(h / 14)):
        yy = py0 + (t * 60 + i * 14) % max(1.0, (py1 - py0)); cv.drawLine(px0, yy, px1, yy, borda(HOLO, 1.5, 0.12 * k))
    if conteudo:
        conteudo(cv, r, k)
    cv.restore()
    if int(t * 14) % 9 == 0:                                     # tremulação do holograma
        cv.drawRect(r, pt(HOLO_C, 0.08 * k))


def mapa_pontos(cv, r, t, k, cor=0xFFFFC21F, alvo=False, semente=12):
    """Globo estilizado (meridianos e paralelos) com pontos acendendo: os outros jovens com poderes."""
    cx, cy = r.centerX(), r.centerY(); R = min(r.width(), r.height()) * 0.42
    cv.drawCircle(cx, cy, R, pt(0xFF0B2236, 0.6)); cv.drawCircle(cx, cy, R, borda(HOLO, 3, 0.8))
    for j in range(-2, 3):
        yy = cy + j * R * 0.35; ww = math.sqrt(max(0.0, R * R - (j * R * 0.35) ** 2))
        cv.drawOval(skia.Rect.MakeLTRB(cx - ww, yy - ww * 0.06, cx + ww, yy + ww * 0.06), borda(HOLO, 1.5, 0.4))
    for j in range(6):
        ph = (t * 0.4 + j / 6) % 1.0; ww = R * math.cos(math.pi * ph)
        cv.drawOval(skia.Rect.MakeLTRB(cx - abs(ww), cy - R, cx + abs(ww), cy + R), borda(HOLO, 1.5, 0.35))
    rng = np.random.default_rng(semente)
    for i in range(16):
        ang = rng.uniform(0, 2 * math.pi); d = math.sqrt(rng.uniform(0.05, 0.85)) * R; px, py = cx + math.cos(ang) * d, cy + math.sin(ang) * d * 0.9
        on = GF.ease((k - i / 20) * 4)
        if on <= 0:
            continue
        pul = 0.6 + 0.4 * math.sin(t * 6 + i)
        brilho(cv, px, py, R * 0.09, cor, on * pul); cv.drawCircle(px, py, R * 0.025, pt(0xFFFFFFFF, on))
        if alvo:                                                   # mira vermelha travando no ponto
            rr = R * (0.16 - 0.08 * on)
            cv.drawCircle(px, py, rr, borda(VERM, 3, on))
            for q in range(4):
                a = q * math.pi / 2; cv.drawLine(px + math.cos(a) * rr * 0.7, py + math.sin(a) * rr * 0.7, px + math.cos(a) * rr * 1.4, py + math.sin(a) * rr * 1.4, borda(VERM, 3, on))


# ======================================================================= inserts
def insert_mundo(t, k, zoom=0.0):
    """A mensagem do dispositivo: o globo com pontos acendendo pelo mundo."""
    s, cv = G5._fundo(t, 0xFF04101E, 0xFF0B2E4A)
    z = 1.0 + 0.12 * GF.ease(k) + 0.35 * GF.ease(zoom)
    cv.save(); cv.translate(OW / 2, OH * 0.5); cv.scale(z, z); cv.translate(-OW / 2, -OH * 0.5)
    r = skia.Rect.MakeXYWH(OW * 0.06, OH * 0.28, OW * 0.88, OW * 0.88)
    mapa_pontos(cv, r, t, k)
    cv.restore()
    for i in range(18):
        y = (t * 90 + i * OH / 18) % OH; cv.drawLine(0, y, OW, y, borda(HOLO, 2, 0.06))
    GF.rotulo(cv, "JOVENS", "COM SUPERPODERES", OW * 0.62, OH * 0.36, -1, k=min(1, (k - 0.25) / 0.3))
    GF.centro(cv, "PELO MUNDO", OW / 2, OH * 0.88, 96 * GF.pop(min(1, max(0.0, (k - 0.45) * 2.5))), HOLO_C)
    return GF.snap(s)


def insert_procurando(t, k, zoom=0.0):
    """Alguém estava procurando: silhueta encapuzada, de costas, diante de uma tela com o mesmo globo; miras vermelhas
    travam nos pontos, um por um."""
    s, cv = G5._fundo(t, 0xFF0A0306, 0xFF3A0A12)
    r = skia.Rect.MakeXYWH(OW * 0.1, OH * 0.16, OW * 0.8, OW * 0.8)
    cv.drawRect(r.makeOutset(30, 30), pt(0xFF12060A, 0.8)); cv.drawRect(r.makeOutset(30, 30), borda(VERM, 4, 0.6))
    cv.save(); zz = 1.0 + 0.5 * GF.ease(zoom); cv.translate(r.centerX(), r.centerY()); cv.scale(zz, zz); cv.translate(-r.centerX(), -r.centerY())
    mapa_pontos(cv, r, t, min(1.0, 0.3 + k), cor=0xFFFFD27A, alvo=True)
    cv.restore()
    cv.save(); cv.clipRect(r.makeOutset(30, 30))
    yv = r.top() + (t * 0.6 % 1.0) * r.height(); cv.drawRect(skia.Rect.MakeLTRB(r.left() - 30, yv - 6, r.right() + 30, yv + 6), pt(VERM, 0.25))
    cv.restore()
    brilho(cv, OW / 2, OH * 0.45, OW * 0.6, VERM, 0.25)
    z = 1.0 + 0.06 * GF.ease(k); cx, base = OW * 0.5, OH * 1.02          # a silhueta (de costas, sem rosto)
    cv.save(); cv.translate(cx, base); cv.scale(z, z)
    sil = skia.Path(); sil.moveTo(-430, 0); sil.cubicTo(-420, -300, -330, -520, -170, -560)
    sil.cubicTo(-200, -700, -150, -880, 0, -900); sil.cubicTo(150, -880, 200, -700, 170, -560)
    sil.cubicTo(330, -520, 420, -300, 430, 0); sil.close()
    cv.drawPath(sil, pt(0xFF050204)); cv.drawPath(sil, borda(VERM, 5, 0.5))
    cv.restore()
    if int(t * 2.5) % 2 == 0:
        GF.centro(cv, "PROCURANDO...", OW / 2, OH * 0.12, 70, VERM_C)
    return GF.snap(s)


def tag_parte(cv, k):
    """Etiqueta "PARTE 3" no alto, nos primeiros segundos (não é falada; situa a série)."""
    if k <= 0:
        return
    e = GF.pop(min(1.0, k))
    f = skia.Font(GF.ROBOTO, 74 * e); txt = "PARTE 3"; w = f.measureText(txt)
    x, y = 48, 210
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 22, y - 70 * e, w + 44, 92 * e), 18, 18), pt(0xFF120A1E, 0.75 * min(1.0, k)))
    GF.texto_contorno(cv, txt, x, y, f, GF.AMARELO, w=10 * e)


def cartela_final(t, k, tres=None):
    """CONTINUA… + SEGUE O MODO CURIOSO (marca exatamente "MODO CURIOSO", ID-003/ID-004)."""
    s, cv = G5._fundo(t, 0xFF07101E, 0xFF14284A)
    GF.raios(cv, OW / 2, OH * 0.42, t, cor=0xFF9FE8FF, a=0.14)
    if tres:
        tres(cv, k)
    e = GF.pop(min(1, k * 2.2))
    GF.centro(cv, "A PRIMEIRA MISSÃO", OW / 2, OH * 0.17, 92 * e, GF.BRANCO)
    f = skia.Font(GF.ROBOTO, 170 * e); txt = "CONTINUA..."; w = f.measureText(txt)
    GF.texto_contorno(cv, txt, OW / 2 - w / 2, OH * 0.30, f, GF.AMARELO, w=24 * e)
    if k > 0.3:
        e2 = GF.pop((k - 0.3) * 2.5); GF.centro(cv, "SEGUE O", OW / 2, OH * 0.80, 110 * e2, GF.BRANCO)
        f = skia.Font(GF.ROBOTO, 110 * e2); w1, w2, esp = f.measureText("MODO"), f.measureText("CURIOSO"), f.measureText(" ")
        x = OW / 2 - (w1 + esp + w2) / 2; y = OH * 0.87
        GF.texto_contorno(cv, "MODO", x, y, f, GF.BRANCO, w=12); GF.texto_contorno(cv, "CURIOSO", x + w1 + esp, y, f, GF.AMARELO, w=12)
    return GF.snap(s)


def insert_libertar(t, k, zoom=0.0):
    """O plano do vilão: a criatura acorrentada atrás da fenda; as correntes se partem (k > 0,45) e os olhos acendem.
    zoom: aproxima dos olhos (corte em "monstruosa")."""
    s, cv = G5._fundo(t, 0xFF05020A, 0xFF2A0E44)
    cx, cy = OW / 2, OH * 0.55; z = 1.0 + 0.1 * GF.ease(k) + 0.8 * GF.ease(zoom); zo = GF.ease(zoom)
    ey = OH * 0.43                                               # altura dos olhos: o zoom centra neles
    cv.save(); cv.translate(cx, cy + (OH * 0.42 - cy) * zo); cv.scale(z, z); cv.translate(-cx, -(cy + (ey - cy) * zo))
    G6.portal(cv, cx, cy, 760, 1300, 1.0, t, sombra=1.0, olhos=0.4 + 0.6 * GF.ease(max(k, zoom)))
    solta = GF.ease((k - 0.45) / 0.4)
    for sx in (-1, 1):                                           # correntes que se partem e caem
        for j in range(12):
            u = j / 11; x = cx + sx * (120 + 380 * u); y = cy + 60 - 300 * u
            if u > 0.45:
                x += sx * 160 * solta * u; y += 420 * solta * solta * u
            cv.drawOval(skia.Rect.MakeXYWH(x - 22, y - 13, 44, 26), borda(0xFF9A8FB0, 8, 1 - 0.6 * solta * (u > 0.45)))
        if 0 < solta < 1:
            brilho(cv, cx + sx * 290, cy - 80, 90, ROXO_C, 1 - solta)
    cv.restore()
    GF.rotulo(cv, "LIBERTAR", "A CRIATURA", OW * 0.3, OH * 0.2, 1, k=min(1, (k - 0.15) / 0.3), cor=ROXO_C)
    return GF.snap(s)


def insert_dispositivo(t, k):
    """Close no dispositivo misterioso entre os destroços: pedras, poeira no ar e o núcleo azul pulsando."""
    s, cv = G5._fundo(t, 0xFF0E0C12, 0xFF2A2430)
    cv.drawRect(skia.Rect.MakeLTRB(0, OH * 0.58, OW, OH), pt(0xFF3A3238))
    rng = np.random.default_rng(4)
    for i in range(14):
        x = rng.uniform(-0.1, 1.1) * OW; y = OH * (0.6 + rng.uniform(0, 0.38)); w = rng.uniform(90, 300)
        G5.pedra(cv, x, y, w, w * 0.6, semente=i, ang=rng.uniform(-20, 20))
    z = 1.0 + 0.15 * GF.ease(k)
    cv.save(); cv.translate(OW / 2, OH * 0.66); cv.scale(z, z)
    dispositivo(cv, 0, 0, 380, t, ligado=0.35 + 0.25 * math.sin(t * 3), ang=-6)
    cv.restore()
    for i in range(30):                                           # poeira no ar, na luz azul
        x = (rng.uniform(0, 1) * OW + t * 20) % OW; y = OH * rng.uniform(0.3, 0.8) - (t * 15 * (1 + i % 3)) % 300
        cv.drawCircle(x, y, rng.uniform(2, 5), pt(HOLO_C, 0.4))
    GF.rotulo(cv, "?", "MISTERIOSO", OW * 0.58, OH * 0.6, 1, k=min(1, (k - 0.3) / 0.3), cor=HOLO_C)
    return GF.snap(s)
