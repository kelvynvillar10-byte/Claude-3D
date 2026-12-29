#!/usr/bin/env python3
"""EP06 (Parte 2) — efeitos e inserts novos (desenho próprio do canal): céu escurecendo, fenda roxa entre as nuvens
(o portal), sombra gigante e olhos da criatura, mão gigante, rachaduras na armadura, luz vermelha no peito, onda de
energia roxa, faísca que falha, quadro de impacto e os inserts (o experimento, os poderes conectados, a criatura presa,
cartela "CONTINUA NA PARTE 3"). Reaproveita os efeitos do EP05 (graficos_ep05)."""
import math, sys
from pathlib import Path
import numpy as np, skia, cv2

AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[2]
sys.path.insert(0, str(RAIZ / "producoes" / "ep05_superpoderes" / "codigo")); sys.path.insert(0, str(RAIZ / "personagens" / "criancas"))
import graficos_ep05 as G5                                                   # noqa: E402
GF = G5.GF
OW, OH = GF.OW, GF.OH; pt, borda, blur, brilho = GF.pt, GF.borda, G5.blur, G5.brilho
ROXO, ROXO_C, VERM, VERM_C = G5.ROXO, G5.ROXO_C, 0xFFFF2E3A, 0xFFFFB3A8
CRIA, CRIA_S = 0xFF140A1E, 0xFF2A1640          # pele da criatura (quase preta, roxa)


# ======================================================================= céu e portal
def ceu_escuro(cv, k, t, y_ate=0.62):
    """O céu escurece de cima para baixo, com nuvens pesadas girando devagar."""
    if k <= 0:
        return
    g = skia.GradientShader.MakeLinear([(0, 0), (0, OH * y_ate)], [0xFF0A0614, 0x000A0614])
    p = skia.Paint(AntiAlias=True, Shader=g); p.setAlphaf(min(1.0, k)); cv.drawRect(skia.Rect.MakeWH(OW, OH * y_ate), p)
    rng = np.random.default_rng(8)
    for i in range(16):
        x = (rng.uniform(-0.2, 1.2) * OW + t * 18 * (1 if i % 2 else -1)) % (OW * 1.4) - OW * 0.2
        y = rng.uniform(0.0, 0.3) * OH; r = rng.uniform(140, 300)
        cv.drawCircle(x, y, r, pt(0xFF1B1228, 0.5 * k, MaskFilter=blur(r * 0.45)))


def _fenda(cx, cy, w, h, k, semente=3):
    """Contorno serrilhado da fenda (abre na vertical com k)."""
    rng = np.random.default_rng(semente); n = 18
    esq, dir_ = [], []
    for i in range(n + 1):
        u = i / n; y = cy - h / 2 + u * h
        larg = w * k * math.sin(math.pi * u) ** 0.8 * (0.7 + 0.3 * rng.uniform())
        dx = rng.normal(0, w * 0.08)
        esq.append((cx + dx - larg / 2, y)); dir_.append((cx + dx + larg / 2 + rng.normal(0, w * 0.03), y))
    p = skia.Path(); p.moveTo(*esq[0])
    for q in esq[1:]:
        p.lineTo(*q)
    for q in reversed(dir_):
        p.lineTo(*q)
    p.close(); return p


def portal(cv, cx, cy, w, h, k, t, sombra=0.0, olhos=0.0):
    """Rachadura roxa no céu: halo, borda elétrica, vazio interno; dentro dela a sombra gigante e os olhos."""
    if k <= 0:
        return
    f = _fenda(cx, cy, w, h, k)
    brilho(cv, cx, cy, max(w, h) * 0.7 * k, ROXO, min(1.0, k * 1.2))
    cv.drawPath(f, pt(0xFF05020A))
    cv.save(); cv.clipPath(f, doAntiAlias=True)
    g = skia.GradientShader.MakeRadial((cx, cy), max(w, h) * 0.6, [0xFF3A1460, 0xFF05020A])
    cv.drawRect(skia.Rect.MakeWH(OW, OH), skia.Paint(AntiAlias=True, Shader=g))
    if sombra > 0:     # silhueta gigante: ombros e cabeça com chifres, vista de dentro da fenda
        s = h * 0.55; a = min(1.0, sombra)
        sil = skia.Path(); sil.moveTo(cx - s * 1.4, cy + h); sil.cubicTo(cx - s * 1.2, cy + s * 0.2, cx - s * 0.7, cy - s * 0.1, cx - s * 0.35, cy - s * 0.2)
        sil.lineTo(cx - s * 0.55, cy - s * 0.85); sil.lineTo(cx - s * 0.2, cy - s * 0.45)
        sil.quadTo(cx, cy - s * 0.6, cx + s * 0.2, cy - s * 0.45); sil.lineTo(cx + s * 0.55, cy - s * 0.85); sil.lineTo(cx + s * 0.35, cy - s * 0.2)
        sil.cubicTo(cx + s * 0.7, cy - s * 0.1, cx + s * 1.2, cy + s * 0.2, cx + s * 1.4, cy + h); sil.close()
        cv.drawPath(sil, pt(0xFF000000, a)); cv.drawPath(sil, borda(ROXO, 4, 0.5 * a))
        if olhos > 0:
            for sx in (-1, 1):
                ex, ey = cx + sx * s * 0.17, cy - s * 0.3
                brilho(cv, ex, ey, s * 0.12, VERM, olhos); cv.drawOval(skia.Rect.MakeXYWH(ex - s * 0.07, ey - s * 0.022, s * 0.14, s * 0.044), pt(VERM_C, olhos))
    cv.restore()
    for j in range(3):   # borda elétrica
        G5.raio(cv, (cx - w * 0.45 * k, cy - h * 0.5 + j * h * 0.3), (cx - w * 0.6 * k, cy - h * 0.3 + j * h * 0.3), t, 50 + j, larg=4, forca=0.7 * k, ramos=1, cor=ROXO, nucleo=ROXO_C)
    cv.drawPath(f, borda(ROXO_C, 6, 0.9 * k)); cv.drawPath(f, borda(ROXO, 18, 0.4 * k))


def tinta_roxa(cv, k):
    if k > 0:
        cv.drawRect(skia.Rect.MakeWH(OW, OH), pt(ROXO, 0.16 * k))


# ======================================================================= criatura
def mao_gigante(cv, ox, oy, hx, hy, s, fechar, t, a=1.0):
    """Braço gigante saindo do portal (ox, oy) até a mão em (hx, hy). s = largura da mão (px); fechar 0 → 1."""
    if a <= 0:
        return
    ang = math.atan2(hy - oy, hx - ox); L = math.hypot(hx - ox, hy - oy)
    cv.save(); cv.translate(ox, oy); cv.rotate(math.degrees(ang) - 90)
    braco = skia.Path(); w0, w1 = s * 0.8, s * 0.42
    braco.moveTo(-w0 / 2, -s * 0.3); braco.cubicTo(-w0 * 0.6, L * 0.4, -w1 * 0.7, L * 0.7, -w1 / 2, L - s * 0.3)
    braco.lineTo(w1 / 2, L - s * 0.3); braco.cubicTo(w1 * 0.7, L * 0.7, w0 * 0.6, L * 0.4, w0 / 2, -s * 0.3); braco.close()
    cv.drawPath(braco, pt(CRIA, a)); cv.drawPath(braco, borda(CRIA_S, 6, a))
    rng = np.random.default_rng(5)
    for i in range(5):   # veias de energia
        x0 = rng.uniform(-0.3, 0.3) * w0; pth = skia.Path(); pth.moveTo(x0, 0)
        for j in range(1, 7):
            pth.lineTo(x0 * (1 - j / 7) + rng.normal(0, s * 0.05), L * j / 7 - s * 0.3)
        cv.drawPath(pth, borda(VERM, 3, 0.55 * a * (0.6 + 0.4 * math.sin(t * 6 + i))))
    cv.translate(0, L)
    palma = skia.Path(); palma.addOval(skia.Rect.MakeXYWH(-s * 0.55, -s * 0.5, s * 1.1, s * 0.9)); cv.drawPath(palma, pt(CRIA, a))
    cv.drawPath(palma, borda(CRIA_S, 6, a))
    for i, ang0 in enumerate((-60, -25, 5, 35)):   # dedos com garras (abrem/fecham)
        aa = math.radians(ang0 * (1 - 0.6 * fechar) + 90)
        b0 = (math.cos(aa) * s * 0.35, math.sin(aa) * s * 0.2); comp = s * (1.0 if i in (1, 2) else 0.8)
        dobra = 1.0 + 1.4 * fechar
        j1 = (b0[0] + math.cos(aa) * comp * 0.55, b0[1] + math.sin(aa) * comp * 0.55)
        a2 = aa + 0.6 * dobra * (1 if ang0 < 0 else -1) * 0.5
        j2 = (j1[0] + math.cos(a2) * comp * 0.5, j1[1] + math.sin(a2) * comp * 0.5)
        pth = skia.Path(); pth.moveTo(*b0); pth.lineTo(*j1); pth.lineTo(*j2)
        cv.drawPath(pth, borda(CRIA, s * 0.16, a)); cv.drawPath(pth, borda(CRIA_S, s * 0.16 + 6, 0.0))
        gar = skia.Path(); gar.moveTo(*j2); gar.lineTo(j2[0] + math.cos(a2) * s * 0.14, j2[1] + math.sin(a2) * s * 0.14); cv.drawPath(gar, borda(0xFFD8CFC4, s * 0.05, a))
    pol = math.radians(150 - 50 * fechar); cv.drawLine(-s * 0.3, 0, -s * 0.3 + math.cos(pol) * s * 0.5, math.sin(pol) * s * 0.5, borda(CRIA, s * 0.17, a))
    cv.restore()


def rachaduras_corpo(cv, x, y_topo, y_pe, k, semente=4, cor=ROXO_C):
    """Rachaduras brilhando sobre a armadura (k 0 → 1), com estilhaços saltando."""
    if k <= 0:
        return
    rng = np.random.default_rng(semente); h = y_pe - y_topo
    for i in range(int(4 + 8 * k)):
        x0 = x + rng.uniform(-0.18, 0.18) * h; y0 = y_topo + rng.uniform(0.25, 0.7) * h
        pth = skia.Path(); pth.moveTo(x0, y0)
        for j in range(4):
            x0 += rng.normal(0, h * 0.04); y0 += rng.uniform(-0.05, 0.05) * h; pth.lineTo(x0, y0)
        cv.drawPath(pth, borda(cor, 5, 0.9 * k)); cv.drawPath(pth, borda(ROXO, 14, 0.3 * k))
    for i in range(int(10 * k)):
        f = rng.uniform(0, 1); ang = rng.uniform(0, 2 * math.pi)
        px, py = x + math.cos(ang) * h * 0.3 * f, y_topo + h * 0.45 + math.sin(ang) * h * 0.3 * f
        cv.drawRect(skia.Rect.MakeXYWH(px, py, 8, 5), pt(0xFF2B2D3A, k))


def luz_peito(cv, x, y, r, k, t):
    if k <= 0:
        return
    pul = 1 + 0.15 * math.sin(t * 8)
    brilho(cv, x, y, r * 2.4 * pul * k, VERM, min(1.0, k))
    cv.drawCircle(x, y, r * 0.5 * k, pt(VERM_C, min(1.0, k))); cv.drawCircle(x, y, r * 0.22 * k, pt(0xFFFFFFFF, min(1.0, k)))
    for i in range(6):
        a = i * math.pi / 3 + t * 0.8
        cv.drawLine(x, y, x + math.cos(a) * r * 2.0 * k * pul, y + math.sin(a) * r * 2.0 * k * pul, borda(VERM, 3, 0.5 * k))


def onda_roxa(cv, x, y, s, k):
    """Explosão de energia roxa: clarão, anel de choque e raios saindo."""
    if not 0 <= k < 1.2:
        return
    if k < 0.2:
        cv.drawRect(skia.Rect.MakeWH(OW, OH), pt(0xFFE9D8FF, 0.5 * (1 - k / 0.2)))
    r = s * (0.3 + 3.5 * k)
    cv.drawOval(skia.Rect.MakeLTRB(x - r, y - r * 0.5, x + r, y + r * 0.5), borda(ROXO_C, 22 * max(0.1, 1 - k), max(0.0, 0.9 * (1 - k))))
    cv.drawOval(skia.Rect.MakeLTRB(x - r * 0.75, y - r * 0.38, x + r * 0.75, y + r * 0.38), borda(ROXO, 40 * max(0.1, 1 - k), max(0.0, 0.5 * (1 - k))))
    brilho(cv, x, y, s * 2.2 * (1 - min(1, k)), ROXO, 1.0)


def falha(cv, x, y, t, k, semente=2):
    """Poder que falha: dois estalos cinza e uma fumacinha que sobe."""
    if k <= 0:
        return
    G5.faiscas(cv, x, y, t, semente, n=4, alcance=40, cor=0xFFB8BCC4)
    for i in range(3):
        f = (t * 0.8 + i / 3) % 1.0
        cv.drawCircle(x + 10 * math.sin(t * 2 + i), y - 60 * f, 14 + 20 * f, pt(0xFF8C8F99, 0.35 * (1 - f) * k, MaskFilter=blur(10)))


def quadro_impacto(img, k):
    """Quadro de impacto (1–2 quadros): silhuetas claras sobre azul-marinho com linhas radiais (padrão do canal)."""
    if k <= 0:
        return img
    g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY); m = (g > np.percentile(g, 62)).astype(np.float32)
    base = np.zeros_like(img); base[:] = (18, 22, 48)
    out = base * (1 - m[..., None]) + np.array([240, 236, 255]) * m[..., None]
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.drawImage(GF.skimg(out.astype(np.uint8)), 0, 0)
    GF.raios(cv, OW / 2, OH * 0.45, 0.0, cor=0xFFFFFFFF, n=22, r0=200, r1=1600, a=0.35)
    return GF.snap(s)


# ======================================================================= inserts
def _fundo(t, a=0xFF0B0716, b=0xFF2A1250):
    return G5._fundo(t, a, b)


def insert_experimento(t, k, cabecas):
    """Holograma roxo: o núcleo da armadura ligado a três "amostras" (as cabeças dos três, em tom de holograma)
    com os símbolos dos poderes — raio, pedra e vento. cabecas: 3 funções desenho(cv, cx, cy, tam)."""
    s, cv = _fundo(t)
    cx, cy = OW / 2, OH * 0.5
    for i in range(14):   # linhas de varredura
        y = (t * 120 + i * OH / 14) % OH; cv.drawLine(0, y, OW, y, borda(ROXO, 2, 0.08))
    G5.orbe_roxo(cv, cx, cy + 40, 70, t, min(1.0, k * 2))
    pos = [(cx - 300, OH * 0.27), (cx + 300, OH * 0.27), (cx, OH * 0.74)]
    for i, ((x, y), des) in enumerate(zip(pos, cabecas)):
        kk = GF.ease((k - 0.12 * i) * 2.2)
        if kk <= 0:
            continue
        cv.drawLine(cx, cy + 40, cx + (x - cx) * kk, cy + 40 + (y - cy - 40) * kk, borda(ROXO_C, 5, 0.8))
        cv.drawCircle(x, y, 150 * kk, pt(0xFF1C1034, 0.9)); cv.drawCircle(x, y, 150 * kk, borda(ROXO_C, 6, 0.9))
        cv.save(); cv.clipPath(skia.Path().addCircle(x, y, 146 * kk))
        lay = skia.Paint(); lay.setAlphaf(0.85); cv.saveLayer(None, lay); des(cv, x, y + 40, 260 * kk)
        tint = skia.Paint(BlendMode=skia.BlendMode.kColor, Color=0xFF9F7BFF); cv.drawRect(skia.Rect.MakeWH(OW, OH), tint); cv.restore(); cv.restore()
        sx, sy = x + 120 * kk, y + 110 * kk
        if i == 0:
            G5.raio(cv, (sx - 30, sy - 30), (sx + 30, sy + 30), t, 9, larg=4, forca=kk, ramos=0)
        elif i == 1:
            G5.pedra(cv, sx, sy + 25, 60 * kk, 45 * kk, semente=3)
        else:
            G5.linhas_vento(cv, sx, sy, 80 * kk, t, kk, (1, 0), n=5)
    GF.centro(cv, "EXPERIMENTO", OW / 2, OH * 0.12, 110 * GF.pop(min(1, k * 2)), ROXO_C)
    return GF.snap(s)


def insert_conexao(t, k):
    """Os poderes conectados: três esferas (ciano, terra, vento) se aproximam; quanto mais perto, mais forte o elo."""
    s, cv = _fundo(t, 0xFF07101E, 0xFF14284A)
    cx, cy = OW / 2, OH * 0.5; d = 380 * (1 - 0.55 * GF.ease(k))
    pts = [(cx + d * math.cos(a), cy + d * math.sin(a)) for a in (-math.pi / 2, math.pi / 6, 5 * math.pi / 6)]
    forca = 0.3 + 0.7 * GF.ease(k)
    for i in range(3):
        a, b = pts[i], pts[(i + 1) % 3]
        G5.raio(cv, a, b, t, 20 + i, larg=3 + 9 * forca, forca=forca, ramos=1, cor=[G5.HALO, 0xFFFFC27A, 0xFFF4F7FF][i], nucleo=0xFFFFFFFF)
    cores = [G5.HALO, 0xFFC08A4A, 0xFFF4F7FF]
    for (x, y), c in zip(pts, cores):
        brilho(cv, x, y, 90 + 90 * forca, c, 1.0); cv.drawCircle(x, y, 55, pt(c)); cv.drawCircle(x, y, 55, borda(0xFF0B0F1A, 6))
    G5.raio(cv, (pts[0][0] - 20, pts[0][1] - 25), (pts[0][0] + 18, pts[0][1] + 25), t, 3, larg=4, forca=1.0, ramos=0, cor=0xFF0B3A66, nucleo=0xFF0B3A66)
    G5.pedra(cv, pts[1][0], pts[1][1] + 26, 60, 46, semente=6)
    G5.linhas_vento(cv, pts[2][0], pts[2][1], 70, t, 1.0, (1, 0), n=4)
    brilho(cv, cx, cy, 260 * forca, 0xFFFFFFFF, 0.5 * forca)
    GF.rotulo(cv, f"×{1 + 2 * GF.ease(k):.0f}", "JUNTOS = MAIS FORTES", OW * 0.5, OH * 0.2, 1, k=min(1, (k - 0.35) / 0.3))
    return GF.snap(s)


def insert_prisao(t, k):
    """A criatura presa: silhueta gigante acorrentada num vazio roxo; rótulo "MILHARES DE ANOS"."""
    s, cv = _fundo(t, 0xFF05020A, 0xFF2A0E44)
    cx, cy = OW / 2, OH * 0.55; z = 1.0 + 0.1 * GF.ease(k)
    cv.save(); cv.translate(cx, cy); cv.scale(z, z); cv.translate(-cx, -cy)
    portal(cv, cx, cy, 760, 1300, 1.0, t, sombra=1.0, olhos=0.4 + 0.6 * GF.ease(k))
    for sx in (-1, 1):   # correntes
        for j in range(12):
            u = j / 11; x = cx + sx * (120 + 380 * u); y = cy + 60 - 300 * u
            cv.drawOval(skia.Rect.MakeXYWH(x - 22, y - 13, 44, 26), borda(0xFF9A8FB0, 8))
    cv.restore()
    GF.rotulo(cv, "MILHARES", "DE ANOS PRESA", OW * 0.3, OH * 0.2, 1, k=min(1, (k - 0.3) / 0.3), cor=ROXO_C)
    return GF.snap(s)


def cartela_continua(t, k, tres=None):
    """CONTINUA NA PARTE 3! + SEGUE O MODO CURIOSO (marca exatamente "MODO CURIOSO", ID-003/ID-004)."""
    s, cv = _fundo(t, 0xFF0B0716, 0xFF3A0E1A)
    GF.raios(cv, OW / 2, OH * 0.4, t, cor=0xFFFF6A6A, a=0.12)
    if tres:
        tres(cv, k)
    e = GF.pop(min(1, k * 2.2))
    GF.centro(cv, "CONTINUA NA", OW / 2, OH * 0.17, 96 * e, GF.BRANCO)
    f = skia.Font(GF.ROBOTO, 250 * e); txt = "PARTE 3!"; w = f.measureText(txt)
    GF.texto_contorno(cv, txt, OW / 2 - w / 2, OH * 0.31, f, GF.AMARELO, w=26 * e)
    if k > 0.3:
        e2 = GF.pop((k - 0.3) * 2.5); GF.centro(cv, "SEGUE O", OW / 2, OH * 0.80, 110 * e2, GF.BRANCO)
        f = skia.Font(GF.ROBOTO, 110 * e2); w1, w2, esp = f.measureText("MODO"), f.measureText("CURIOSO"), f.measureText(" ")
        x = OW / 2 - (w1 + esp + w2) / 2; y = OH * 0.87
        GF.texto_contorno(cv, "MODO", x, y, f, GF.BRANCO, w=12); GF.texto_contorno(cv, "CURIOSO", x + w1 + esp, y, f, GF.AMARELO, w=12)
    return GF.snap(s)


def cartela_olhos(t, k):
    """Corte de abertura em "DONO": crash-zoom nos olhos vermelhos da silhueta dentro da fenda (prévia da criatura)."""
    s, cv = _fundo(t, 0xFF05020A, 0xFF2A1250)
    cx, cy, h = OW / 2, OH * 0.42, 1000; ey = cy - h * 0.55 * 0.3
    z = 2.4 + 0.5 * k + 0.35 * max(0.0, 1 - k * 6)        # entra com soco de câmera e segue aproximando
    cv.save(); cv.translate(OW / 2, OH * 0.40); cv.scale(z, z); cv.translate(-cx, -ey)
    portal(cv, cx, cy, 520, 1000, 1.0, t, sombra=1.0, olhos=min(1.0, 0.6 + 0.4 * abs(math.sin(t * 9))))
    cv.restore()
    GF.centro(cv, "O VERDADEIRO DONO", OW / 2, OH * 0.87, 88, GF.BRANCO); GF.centro(cv, "DOS PODERES", OW / 2, OH * 0.92, 88, ROXO_C)
    return GF.snap(s)


def cartela_titulo(t, k):
    """Abertura da Parte 2: a fenda roxa com a silhueta ao fundo, "PARTE 2" e o subtítulo."""
    s, cv = _fundo(t, 0xFF05020A, 0xFF2A1250)
    portal(cv, OW / 2, OH * 0.42, 520, 1000, min(1.0, 0.4 + k), t, sombra=0.8, olhos=max(0.0, (k - 0.5) * 2))
    e = GF.pop(min(1, k * 2.5))
    f = skia.Font(GF.ROBOTO, 250 * e); w = f.measureText("PARTE 2")
    GF.texto_contorno(cv, "PARTE 2", OW / 2 - w / 2, OH * 0.80, f, GF.AMARELO, w=24 * e)
    if k > 0.3:
        e2 = GF.pop((k - 0.3) * 2.5)
        GF.centro(cv, "O VERDADEIRO DONO", OW / 2, OH * 0.87, 88 * e2, GF.BRANCO); GF.centro(cv, "DOS PODERES", OW / 2, OH * 0.92, 88 * e2, ROXO_C)
    return GF.snap(s)
