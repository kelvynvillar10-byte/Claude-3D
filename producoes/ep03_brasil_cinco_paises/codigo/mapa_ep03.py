#!/usr/bin/env python3
"""EP03 — o MAPA do Brasil em 2.5D a partir da malha oficial das Grandes Regiões (IBGE, API de malhas v3).

Cada região é um "bloco" com espessura (lateral desenhada em camadas), sombra no mar, cor do país fictício, bandeira
inventada (desenho próprio, sem bandeira real de estado) e ícone. Tudo por estado: deslocamento (separar), elevação,
escala, brilho, muros nas fronteiras, inclinação da "mesa" (perspectiva) e câmera (centro, zoom, giro).
"""
import json, math
from pathlib import Path
import numpy as np, skia

AQUI = Path(__file__).resolve().parent; P_ = AQUI.parent
GEO = json.loads((P_ / "dados" / "regioes_ibge.geojson").read_text())
NOMES = {"1": "Norte", "2": "Nordeste", "3": "Sudeste", "4": "Sul", "5": "Centro-Oeste"}
CORES = {   # cor do "país" (topo, lateral)
    "Norte": ("#2fa35f", "#1f6e40"), "Nordeste": ("#f08a24", "#a85a12"), "Centro-Oeste": ("#e8c140", "#9c7f1e"),
    "Sudeste": ("#3d6fd8", "#24479a"), "Sul": ("#b5426b", "#7a2847"), "Brasil": ("#3aa65a", "#22713b"),
}
LAT0 = -15.0; KX = math.cos(math.radians(LAT0))


def _xy(lon, lat):
    return (lon + 52.0) * KX, -(lat - LAT0)          # graus "planos" (x para a direita, y para baixo), centro ~ no Brasil


def _caminho(geom):
    p = skia.Path()
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    for poly in polys:
        for anel in poly:
            pts = [_xy(*c) for c in anel]
            p.moveTo(*pts[0])
            for q in pts[1:]:
                p.lineTo(*q)
            p.close()
    return p


REG = {NOMES[f["properties"]["codarea"]]: _caminho(f["geometry"]) for f in GEO["features"]}
BRASIL = None
for _p in REG.values():
    BRASIL = _p if BRASIL is None else (skia.Op(BRASIL, _p, skia.PathOp.kUnion_PathOp) or BRASIL)
CENTRO = {n: (p.computeTightBounds().centerX(), p.computeTightBounds().centerY()) for n, p in REG.items()}
CENTRO["Centro-Oeste"] = (CENTRO["Centro-Oeste"][0] + 0.6, CENTRO["Centro-Oeste"][1] + 0.4)
CENTRO["Nordeste"] = (CENTRO["Nordeste"][0] + 0.8, CENTRO["Nordeste"][1] + 0.6)
B = BRASIL.computeTightBounds(); CB = (B.centerX(), B.centerY())
FUGA = {n: np.array([CENTRO[n][0] - CB[0], CENTRO[n][1] - CB[1]]) for n in REG}      # direção para separar


def hexc(h, a=1.0):
    c = 0xFF000000 | int(h.lstrip("#"), 16); return c if a >= 1 else skia.ColorSetA(c, int(255 * a))


def pt(cor, a=1.0, **k):
    p = skia.Paint(AntiAlias=True, Color=cor if isinstance(cor, int) else hexc(cor), **k); p.setAlphaf(a); return p


def borda(cor, w, a=1.0):
    p = skia.Paint(AntiAlias=True, Color=cor if isinstance(cor, int) else hexc(cor), Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                   StrokeJoin=skia.Paint.kRound_Join, StrokeCap=skia.Paint.kRound_Cap); p.setAlphaf(a); return p


# ---------------------------------------------------------------- mar
def mar(cv, W, H, t, cor_a="#0b3a63", cor_b="#1b6fa0"):
    g = skia.GradientShader.MakeRadial((W * 0.5, H * 0.45), H * 0.8, [hexc(cor_b), hexc(cor_a)])
    cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=g))
    for i in range(18):   # ondas: arcos claros que derivam devagar
        y = (i * H / 14 + t * 18) % (H + 80) - 40; x0 = (i * 173) % W
        pth = skia.Path(); pth.moveTo(x0 - 60, y); pth.quadTo(x0, y - 10, x0 + 60, y)
        cv.drawPath(pth, borda(0xFFFFFFFF, 3, 0.10))


# ---------------------------------------------------------------- bandeiras inventadas (sem bandeira real)
def bandeira(cv, nome, x, y, L, t=0.0, onda=1.0):
    """Bandeira fictícia do 'país' (listras + símbolo próprio), tremulando, presa num mastro."""
    cv.save(); cv.translate(x, y)
    cv.drawLine(0, 0, 0, 1.6 * L, borda(0xFF3A3A3E, L * 0.06))
    topo, lat = CORES.get(nome, CORES["Brasil"])
    w, h = L * 1.4, L * 0.9; n = 14
    def tecido(dy0, dy1, cor):
        p = skia.Path()
        for i in range(n + 1):
            u = i / n; xx = u * w; yy = dy0 + onda * L * 0.06 * math.sin(u * 5 - t * 6) * u
            (p.moveTo if i == 0 else p.lineTo)(xx, yy)
        for i in range(n, -1, -1):
            u = i / n; xx = u * w; yy = dy1 + onda * L * 0.06 * math.sin(u * 5 - t * 6) * u
            p.lineTo(xx, yy)
        p.close(); cv.drawPath(p, pt(cor)); return p
    tecido(0, h, topo); tecido(h * 0.62, h, lat); tecido(h * 0.0, h * 0.18, "#f4f1ea")
    sx, sy, r = w * 0.42, h * 0.4, h * 0.2
    if nome == "Nordeste":      # sol
        cv.drawCircle(sx, sy, r, pt("#fff1a8"))
        for k in range(8):
            a = k * math.pi / 4; cv.drawLine(sx + math.cos(a) * r * 1.2, sy + math.sin(a) * r * 1.2, sx + math.cos(a) * r * 1.6, sy + math.sin(a) * r * 1.6, borda("#fff1a8", r * 0.18))
    elif nome == "Norte":       # folha
        f = skia.Path(); f.moveTo(sx - r, sy + r * 0.6); f.cubicTo(sx - r * 0.6, sy - r * 1.2, sx + r * 1.2, sy - r, sx + r, sy - r * 0.6)
        f.cubicTo(sx + r * 0.8, sy + r * 0.8, sx - r * 0.2, sy + r, sx - r, sy + r * 0.6); cv.drawPath(f, pt("#d9f5c4"))
    elif nome == "Centro-Oeste":  # grão
        cv.drawOval(skia.Rect.MakeXYWH(sx - r * 0.55, sy - r, r * 1.1, r * 2), pt("#fff6d6"))
    elif nome == "Sudeste":     # engrenagem
        cv.drawCircle(sx, sy, r * 0.7, pt("#e6ecff"))
        for k in range(8):
            a = k * math.pi / 4; cv.drawCircle(sx + math.cos(a) * r * 0.85, sy + math.sin(a) * r * 0.85, r * 0.22, pt("#e6ecff"))
        cv.drawCircle(sx, sy, r * 0.3, pt(topo))
    elif nome == "Sul":         # estrela
        s = skia.Path()
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5; rr = r if k % 2 == 0 else r * 0.45
            (s.moveTo if k == 0 else s.lineTo)(sx + math.cos(a) * rr, sy + math.sin(a) * rr)
        s.close(); cv.drawPath(s, pt("#ffe3ee"))
    cv.restore()


# ---------------------------------------------------------------- mapa
def desenhar(cv, W, H, est, t=0.0):
    """est: dict com
       centro (x,y em graus planos), zoom (px por grau), giro (graus), inclinacao (0–1: mesa inclinada),
       regioes: {nome: dict(sep 0–1, elev px, esc, cor 'Brasil' ou nome, alfa, brilho 0–1)}, unido (0–1: cor única do Brasil),
       muros (0–1), bandeiras (0–1), rotulos (0–1), destaque (nome), espessura (px)."""
    cx, cy = est.get("centro", CB); z = est.get("zoom", 52.0); inc = est.get("inclinacao", 0.35)
    m = skia.Matrix()
    if inc > 0:   # mesa inclinada: trapézio (a parte de cima mais estreita e achatada)
        topo_enc = 1 - 0.32 * inc; alt = 1 - 0.38 * inc
        src = [skia.Point(0, 0), skia.Point(W, 0), skia.Point(W, H), skia.Point(0, H)]
        dst = [skia.Point(W * (1 - topo_enc) / 2, H * (1 - alt)), skia.Point(W * (1 + topo_enc) / 2, H * (1 - alt)), skia.Point(W, H), skia.Point(0, H)]
        m.setPolyToPoly(src, dst)
    cv.save(); cv.concat(m)
    cv.translate(W / 2, H * 0.5); cv.rotate(est.get("giro", 0.0)); cv.scale(z, z); cv.translate(-cx, -cy)
    esp = est.get("espessura", 14.0) / z; regs = est.get("regioes", {}); unido = est.get("unido", 0.0)
    ordem = sorted(REG, key=lambda n: CENTRO[n][1] + FUGA[n][1] * regs.get(n, {}).get("sep", 0) * 0.0)
    # sombras no mar
    for n in ordem:
        r = regs.get(n, {}); off = FUGA[n] * r.get("sep", 0.0) * est.get("dist_sep", 0.35)
        cv.save(); cv.translate(off[0] + 0.25, off[1] + 0.35 + r.get("elev", 0) / z * 0.4)
        cv.drawPath(REG[n], pt(0xFF000000, 0.28 * r.get("alfa", 1.0), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 0.25)))
        cv.restore()
    for n in ordem:
        r = regs.get(n, {}); a = r.get("alfa", 1.0)
        if a <= 0.01:
            continue
        off = FUGA[n] * r.get("sep", 0.0) * est.get("dist_sep", 0.35); el = r.get("elev", 0.0) / z; s = r.get("esc", 1.0)
        topo_c, lat_c = CORES[n]; bt, bl = CORES["Brasil"]
        def mix(c1, c2, k):
            a1 = np.array([int(c1[i:i + 2], 16) for i in (1, 3, 5)]); a2 = np.array([int(c2[i:i + 2], 16) for i in (1, 3, 5)])
            return "#%02x%02x%02x" % tuple((a1 * (1 - k) + a2 * k).astype(int))
        ct, cl = mix(topo_c, bt, unido), mix(lat_c, bl, unido)
        cv.save(); cx0, cy0 = CENTRO[n]; cv.translate(off[0], off[1] - el)
        cv.translate(cx0, cy0); cv.scale(s, s); cv.translate(-cx0, -cy0)
        for k in range(8, 0, -1):   # lateral (espessura)
            cv.save(); cv.translate(0, esp * k / 8); cv.drawPath(REG[n], pt(cl, a)); cv.restore()
        cv.drawPath(REG[n], pt(ct, a))
        if r.get("brilho", 0) > 0:
            cv.drawPath(REG[n], pt(0xFFFFFFFF, 0.35 * r["brilho"] * a))
        cv.drawPath(REG[n], borda(0xFF14202E, 1.6 / z, a))
        cv.restore()
    if est.get("muros", 0) > 0:   # muros nas fronteiras: contorno grosso e claro subindo
        k = est["muros"]
        for n in ordem:
            r = regs.get(n, {}); off = FUGA[n] * r.get("sep", 0.0) * est.get("dist_sep", 0.35)
            cv.save(); cv.translate(off[0], off[1] - r.get("elev", 0) / z)
            for j in range(int(6 * k) + 1):
                cv.save(); cv.translate(0, -j * 0.06); cv.drawPath(REG[n], borda("#e9e4da" if j < int(6 * k) else "#ffffff", 3.2 / z, 0.9)); cv.restore()
            cv.restore()
    cv.restore()
    # bandeiras e rótulos (em tela, sem perspectiva)
    def tela(n):
        r = regs.get(n, {}); off = FUGA[n] * r.get("sep", 0.0) * est.get("dist_sep", 0.35)
        x, y = CENTRO[n][0] + off[0], CENTRO[n][1] + off[1] - r.get("elev", 0) / z
        q = skia.Matrix(); q.setTranslate(W / 2, H * 0.5); q.preRotate(est.get("giro", 0.0)); q.preScale(z, z); q.preTranslate(-cx, -cy)
        p0 = q.mapXY(x, y); p1 = m.mapXY(p0.x(), p0.y()); return p1.x(), p1.y()
    return tela
