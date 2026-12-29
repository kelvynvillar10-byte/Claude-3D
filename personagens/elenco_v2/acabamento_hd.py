#!/usr/bin/env python3
"""Acabamento HD (09/12/2026) — PROPOSTA em prova. Pedido do diretor: "roupas mais detalhadas igual à referência… parece que
o vídeo dele está em HD… a silhueta, o cabelo bem encaixado, movimentos fluidos, a sombra sempre de acordo com a forma de
gesticular" e "se for necessário alterar pode alterar, só quero que fique parecido".

O que foi visto na referência v24 em resolução cheia (snaptik_7716399568790818055, planos 12 e 21) e que este módulo segue
como ESTILO (cores, roupa, estampa "Modo Curioso" e proporções continuam as do canal):
- tecido com textura visível: malha de tricô/jérsei na camiseta (pontinhos em "V" em colunas), sarja diagonal no jeans;
- gola canelada (riscos curtos na gola), barra com pesponto tracejado, costuras com linha de contraste no jeans
  (bolsos, braguilha, passadores, laterais da perna), vincos no joelho;
- cabelo com mechas: separações escuras e fios claros seguindo o fluxo, cachos com dois tons, borda irregular;
- a densidade de detalhe é o que dá a sensação de "HD" (as duas imagens têm 1080×1920; a referência tem 1,55 Mbit/s).

Tudo é desenhado na CÓPIA do personagem (o arquivo do rig não muda) e só quando ATIVADO:
    import acabamento_hd as HD; HD.instalar(P); HD.ativar(True)
A textura segue o osso (gira e escala com o membro) e some sozinha em plano aberto (mipmap: vira a cor média).
"""
import math
import numpy as np
import skia
import estilo_ref as ER

ATIVO = False
FORCA = {"malha": 0.55, "sarja": 0.6, "lona": 0.4, "pesponto": 0.55, "cabelo": 1.0, "manchas": 1.0, "dobras": 1.0}
# manga da camiseta (pedido do diretor, 09/12/2026: "mangas mais compridas com as sombras, dobras e algumas manchas"):
# comprimento em fração do osso do braço (a manga antiga ia a ~0,25) e folga sobre a largura do braço na barra
MANGA = {"frac": 0.70, "folga": 0.036}     # 09/12: 0,46 → 0,70 (diretor: "mangas mais compridas")
# camiseta mais comprida (pedido do diretor, 09/12/2026: "a camiseta parece curta para o personagem"):
# a barra desce "ext" H abaixo da cintura (cobre o cós e o alto do quadril) e abre um pouco embaixo
CAMISA = {"ext": 0.17, "abre": 0.025}
# tênis diferentes por personagem (pedido do diretor, 09/12/2026). Marcas: SÓ símbolos próprios do canal, sem texto e sem
# lembrar marca de terceiros (raio, lupa, seta dupla, hexágono). modelo, cabedal, sombra, detalhe, sola, marca
TENIS_ELENCO = {
    "Dudu":    ("corrida",   "#e9e4da", "#cbc5b9", "#d1663a", "#f6f3ec", "raio"),
    "Heitor":  ("cano_alto", "#c8423a", "#9e2f2a", "#f3efe6", "#f3efe6", "lupa"),
    "Jubileu": ("robusto",   "#8a8f86", "#6b7068", "#4f7a3a", "#ece8df", "hexagono"),
    "Davi":    ("skate",     "#23252e", "#16171d", "#cf3f3a", "#f3efe6", "seta"),
    "Lucas":   ("corrida",   "#5b8fc9", "#43709f", "#f3efe6", "#f6f3ec", "seta"),
    "Esposa":  ("skate",     "#f6f4f0", "#d9d4ca", "#e0645a", "#f0ece4", "raio"),
    "Mãe":     ("cano_alto", "#9a7cc4", "#7a5fa3", "#f6f4f0", "#f6f4f0", "lupa"),
}
# tênis um pouco maior e mais "robusto" (escala a partir do chão: o pé continua apoiado)
TENIS = {"sx": 1.22, "sy": 1.12}


def ativar(on=True):
    global ATIVO
    ATIVO = bool(on)


# ---------------------------------------------------------------------------------------------- texturas (cinza 0,5 = neutro)
def _tile_malha(n=64, cel=8):
    """Jérsei/tricô: colunas de pontos em "V" (duas pernas inclinadas por célula), vão escuro entre colunas."""
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    u = (x % cel) / cel - 0.5; v = (y % cel) / cel - 0.5
    perna = 0.0
    for s in (-1, 1):
        cx = s * 0.22; ang = math.radians(28 * s)
        xr = (u - cx) * math.cos(ang) + v * math.sin(ang); yr = -(u - cx) * math.sin(ang) + v * math.cos(ang)
        d = (xr / 0.19) ** 2 + (yr / 0.48) ** 2
        perna = np.maximum(perna, np.clip(1 - d, 0, 1))
    vao = np.clip(1 - (u / 0.07) ** 2, 0, 1) * 0.8 + np.clip(1 - ((np.abs(v) - 0.5) / 0.08) ** 2, 0, 1) * 0.3
    rng = np.random.default_rng(7)
    g = 0.5 + 0.16 * perna ** 0.7 - 0.14 * vao + 0.02 * rng.standard_normal((n, n))
    return g


def _tile_sarja(n=64, per=6):
    """Sarja do jeans: diagonais a 45° (linha de urdume clara/escura) + fios irregulares (slub) horizontais."""
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    d = np.sin(2 * math.pi * (x + y) / per * (n / per / round(n / per)))
    rng = np.random.default_rng(11)
    slub = np.repeat(rng.standard_normal((n, 1)), n, axis=1) * 0.035
    g = 0.5 + 0.11 * d + slub + 0.03 * rng.standard_normal((n, n))
    return g


def _tile_lona(n=32, per=4):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    g = 0.5 + 0.07 * np.sin(2 * math.pi * x / per) * np.sin(2 * math.pi * y / per) + 0.03 * np.random.default_rng(3).standard_normal((n, n))
    return g


def _img(g):
    a = (np.clip(g, 0, 1) * 255).astype(np.uint8)
    rgba = np.dstack([a, a, a, np.full_like(a, 255)])
    return skia.Image.fromarray(np.ascontiguousarray(rgba)).withDefaultMipmaps()


_TEX = {}


def _tex(nome):
    if nome not in _TEX:
        _TEX[nome] = {"malha": (_img(_tile_malha()), 0.017 / 8), "sarja": (_img(_tile_sarja()), 0.0115 / 6),
                      "lona": (_img(_tile_lona()), 0.01 / 4)}[nome]
    return _TEX[nome]


_SAMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)


def tecido(c, forma, nome, forca=None, giro=0.0):
    """Sobrepõe a textura do tecido (blend overlay: clareia e escurece em volta da cor; 0,5 = neutro) dentro da forma."""
    img, esc = _tex(nome)
    m = skia.Matrix.Scale(esc, esc)
    if giro:
        m = skia.Matrix.Concat(skia.Matrix.RotateDeg(giro), m)
    p = skia.Paint(AntiAlias=True, Shader=img.makeShader(skia.TileMode.kRepeat, skia.TileMode.kRepeat, _SAMP, m),
                   BlendMode=skia.BlendMode.kOverlay)
    p.setAlphaf(FORCA[nome] if forca is None else forca)
    c.drawPath(forma, p)


def pesponto(c, path, cor, w=0.007, a=None, traco=0.022, vao=0.014):
    p = skia.Paint(AntiAlias=True, Color=cor, Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap)
    p.setPathEffect(skia.DashPathEffect.Make([traco, vao], 0.0)); p.setAlphaf(FORCA["pesponto"] if a is None else a)
    c.drawPath(path, p)


def _linha(x0, y0, x1, y1, qx=None, qy=None):
    p = skia.Path(); p.moveTo(x0, y0)
    if qx is None:
        p.lineTo(x1, y1)
    else:
        p.quadTo(qx, qy, x1, y1)
    return p


def _claro(cor, k):
    return ER.mistura(cor, 0xFFFFFFFF, k)


def _escuro(cor, k):
    return ER.mistura(cor, 0xFF000000, k)


def _cor_a(cor, a):
    return (int(max(0, min(1, a)) * 255) << 24) | (cor & 0x00FFFFFF)


def _meia_largura(forma, y):
    r = skia.Path(); r.addRect(skia.Rect.MakeLTRB(-5, y, 5, y + 0.004))
    q = ER._op(forma, r, skia.PathOp.kIntersect_PathOp)
    if q is None or q.isEmpty():
        return 0.18
    b = q.getBounds()
    return max(abs(b.left()), abs(b.right()))


def mancha(c, x, y, rx, ry, cor, a, sigma, semente=0, giro=0.0):
    """Mancha irregular e suave (desgaste, sujeira leve, tecido desbotado). Fixa no osso: não pisca de um quadro a outro."""
    rng = np.random.default_rng(1000 + semente); n = 10
    ang = np.linspace(0, 2 * math.pi, n, endpoint=False) + giro
    rad = np.clip(1 + 0.3 * rng.standard_normal(n), 0.55, 1.45)
    pts = [(x + rx * r_ * math.cos(t), y + ry * r_ * math.sin(t)) for t, r_ in zip(ang, rad)]
    pth = skia.Path(); m0 = ((pts[-1][0] + pts[0][0]) / 2, (pts[-1][1] + pts[0][1]) / 2); pth.moveTo(*m0)
    for i in range(n):
        a0 = pts[i]; a1 = pts[(i + 1) % n]
        pth.quadTo(a0[0], a0[1], (a0[0] + a1[0]) / 2, (a0[1] + a1[1]) / 2)
    pth.close()
    pt = skia.Paint(AntiAlias=True, Color=cor); pt.setAlphaf(a * FORCA["manchas"])
    if sigma > 0:
        pt.setMaskFilter(ER._blur(sigma))
    c.drawPath(pth, pt)


def dobra(c, path, cor, cor_luz, w=0.018, a=0.5):
    """Dobra de tecido: vinco escuro desfocado com um fio de luz logo abaixo (o lado da dobra que pega luz)."""
    k = FORCA["dobras"]
    c.drawPath(path, ER._traco(cor, w, a * k, w * 0.35))
    c.save(); c.translate(0.0, w * 0.75)
    c.drawPath(path, ER._traco(cor_luz, w * 0.55, a * 0.55 * k, w * 0.25))
    c.restore()


def _hexc(h):
    return 0xFF000000 | int(h.lstrip("#"), 16) if isinstance(h, str) else h


def _faixa_x(forma, y):
    r = skia.Path(); r.addRect(skia.Rect.MakeLTRB(-5, y, 5, y + 0.004))
    q = ER._op(forma, r, skia.PathOp.kIntersect_PathOp)
    if q is None or q.isEmpty():
        b = forma.getBounds(); return b.left(), b.right()
    b = q.getBounds(); return b.left(), b.right()


def marca(c, tipo, x, y, s, cor, a=1.0):
    """Marca própria do canal no tênis (só símbolo, sem texto): raio, lupa, seta dupla, hexágono."""
    s *= {"raio": 1.3, "hexagono": 1.15}.get(tipo, 1.0)
    c.save(); c.translate(x, y); c.scale(s, s)
    tinta = skia.Paint(AntiAlias=True, Color=cor); tinta.setAlphaf(a)
    tr = lambda w: ER._traco(cor, w, a)
    if tipo == "raio":
        p = skia.Path(); pts = [(0.15, -0.5), (-0.25, 0.06), (0.02, 0.06), (-0.15, 0.5), (0.26, -0.08), (-0.01, -0.08)]
        p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]; p.close(); c.drawPath(p, tinta)
    elif tipo == "lupa":
        c.drawCircle(-0.08, -0.08, 0.26, tr(0.12)); c.drawLine(0.12, 0.12, 0.38, 0.38, tr(0.15))
    elif tipo == "seta":
        for dx in (-0.18, 0.12):
            p = _linha(dx - 0.14, -0.32, dx - 0.14, 0.32, dx + 0.18, 0.0); c.drawPath(p, tr(0.12))
    elif tipo == "hexagono":
        p = skia.Path()
        for k in range(6):
            t = math.radians(60 * k + 30); (p.moveTo if k == 0 else p.lineTo)(0.4 * math.cos(t), 0.4 * math.sin(t))
        p.close(); c.drawPath(p, tr(0.11)); c.drawCircle(0, 0, 0.11, tinta)
    c.restore()


def _forma_tenis(modelo, vista):
    if vista in ("frente", "costas"):
        top = -0.12 if modelo == "cano_alto" else -0.02
        p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-0.19, top, 0.19, 0.22), 0.1, 0.1)); return p
    p = skia.Path()
    if modelo == "cano_alto":
        p.moveTo(-0.13, -0.17); p.lineTo(0.06, -0.17); p.lineTo(0.09, -0.02); p.quadTo(0.3, 0.04, 0.33, 0.15)
        p.lineTo(0.33, 0.22); p.lineTo(-0.15, 0.22); p.quadTo(-0.18, 0.0, -0.13, -0.17)
    elif modelo == "skate":
        p.moveTo(-0.12, -0.01); p.lineTo(0.06, -0.01); p.quadTo(0.32, 0.05, 0.345, 0.14)
        p.lineTo(0.345, 0.22); p.lineTo(-0.145, 0.22); p.quadTo(-0.17, 0.1, -0.12, -0.01)
    elif modelo == "robusto":
        p.moveTo(-0.12, -0.03); p.lineTo(0.07, -0.03); p.quadTo(0.31, 0.03, 0.345, 0.13)
        p.lineTo(0.355, 0.22); p.lineTo(-0.155, 0.22); p.quadTo(-0.18, 0.08, -0.12, -0.03)
    else:   # corrida
        p.moveTo(-0.12, -0.02); p.lineTo(0.08, -0.02); p.quadTo(0.3, 0.04, 0.33, 0.16)
        p.lineTo(0.33, 0.22); p.lineTo(-0.14, 0.22); p.quadTo(-0.17, 0.1, -0.12, -0.02)
    p.close(); return p


SOLA_Y = {"corrida": 0.165, "cano_alto": 0.16, "skate": 0.14, "robusto": 0.12}


def tenis_modelo(c, H, vista, lado_luz, distante, sp):
    """Tênis por modelo (coordenadas do pé do rig: chão em 0,22, bico em +x). sp = linha de TENIS_ELENCO."""
    modelo, cab, cab_s, det, sola, mc = sp
    cab, cab_s, det, sola = _hexc(cab), _hexc(cab_s), _hexc(det), _hexc(sola)
    if distante:
        cab = cab_s; det = _escuro(det, 0.2); sola = _escuro(sola, 0.15)
    tres = vista == "tres_quartos"
    if tres:
        c.save(); c.scale(0.78, 1.0)
    f = _forma_tenis(modelo, vista); b = f.getBounds(); sy = SOLA_Y[modelo]
    H.preenche(c, f, cab, cab_s, lado_luz, 0.28, linha=False)
    c.save(); c.clipPath(f, doAntiAlias=True)
    tecido(c, f, "lona")
    lateral = vista not in ("frente", "costas")
    if modelo == "robusto":              # sola grossa ondulada em dois tons
        so = skia.Path(); so.moveTo(b.left() - 0.01, 0.23); so.lineTo(b.left() - 0.01, sy + 0.01)
        n = 6
        for k in range(n):
            x0 = b.left() + (b.width() + 0.02) * k / n; x1 = b.left() + (b.width() + 0.02) * (k + 1) / n
            so.quadTo((x0 + x1) / 2, sy - 0.025, x1, sy + 0.01)
        so.lineTo(b.right() + 0.01, 0.23); so.close()
        c.drawPath(so, H.tinta(sola)); c.drawRect(skia.Rect.MakeLTRB(-1, 0.195, 1, 0.23), H.tinta(det))
    else:
        c.drawRect(skia.Rect.MakeLTRB(-1, sy, 1, 0.23), H.tinta(sola))
        c.drawRect(skia.Rect.MakeLTRB(-1, 0.203, 1, 0.23), H.tinta(_escuro(sola, 0.18)))      # piso
        if modelo in ("skate", "cano_alto"):
            c.drawLine(-1, sy + 0.022, 1, sy + 0.022, ER._traco(det if modelo == "skate" else _escuro(sola, 0.25), 0.008, 0.9))
    c.drawLine(-1, sy + 0.004, 1, sy + 0.004, ER._traco(_claro(sola, 0.5), 0.006, 0.7))          # aresta clara da sola
    if not distante:
        esc = _escuro(cab_s, 0.3)
        if lateral:
            if modelo == "corrida":      # faixa curva de destaque
                fx = _linha(-0.12, 0.12, 0.15, 0.085, 0.0, 0.06); c.drawPath(fx, ER._traco(det, 0.028))
            elif modelo == "robusto":    # sobreposições na biqueira e no calcanhar
                ov = skia.Path(); ov.moveTo(0.14, sy + 0.01); ov.quadTo(0.17, 0.03, 0.3, 0.05); ov.lineTo(0.36, sy + 0.01); ov.close()
                c.drawPath(ov, H.tinta(_escuro(cab, 0.12)))
                c.drawPath(H.rrect(-0.2, 0.0, -0.06, sy + 0.01, 0.04), H.tinta(_escuro(cab, 0.12)))
            elif modelo == "cano_alto":  # contraforte em outra cor e círculo no tornozelo com a marca
                ct = skia.Path(); ct.moveTo(-0.2, -0.05); ct.quadTo(-0.04, -0.02, -0.03, sy); ct.lineTo(-0.2, sy); ct.close()
                c.drawPath(ct, H.tinta(_escuro(cab, 0.15)))
            pesponto(c, _linha(0.215, sy, 0.295, 0.06, 0.205, 0.09), esc, a=0.5)                  # biqueira
            for k in range(3):                                                                        # cadarço e ilhoses
                x0 = 0.0 + k * 0.05; y0 = (b.top() + 0.03 if modelo != "cano_alto" else -0.12 + k * 0.045) + k * 0.02
                c.drawLine(x0, y0, x0 + 0.04, y0 + 0.03, ER._traco(_claro(cab, 0.4) if cab_s < 0xFF606060 else esc, 0.01))
                c.drawCircle(x0, y0, 0.008, H.tinta(esc))
            c.drawPath(_linha(b.left() + 0.01, b.top() + 0.01, 0.06, b.top() + 0.01), ER._traco(cab_s, 0.026, 0.8))   # colarinho
            c.drawPath(H.rrect(b.left() - 0.02, b.top() - 0.01, b.left() + 0.04, b.top() + 0.08, 0.015), H.tinta(det))  # lingueta
            # marca na lateral da biqueira: a barra do jeans cai sobre o meio do tênis e esconderia a marca no centro
            mx, my = {"corrida": (0.225, 0.1), "cano_alto": (0.215, 0.098), "skate": (0.235, 0.088), "robusto": (0.24, 0.08)}[modelo]
            if modelo == "cano_alto":
                c.drawCircle(mx, my, 0.048, H.tinta(det)); marca(c, mc, mx, my, 0.07, cab)
            else:
                marca(c, mc, mx, my, 0.085, _escuro(det, 0.15) if mc == "hexagono" else det)
            mancha(c, 0.22, 0.05, 0.06, 0.03, _claro(cab, 0.6), 0.3, 0.02, semente=9)                # brilho
        else:
            for k in range(3):
                yy = b.top() + 0.03 + k * 0.03
                c.drawLine(-0.06, yy, 0.06, yy, ER._traco(_claro(cab, 0.4) if cab_s < 0xFF606060 else esc, 0.01))
                for sx in (-1, 1):
                    c.drawCircle(sx * 0.07, yy, 0.009, H.tinta(esc))
            if modelo == "corrida":
                c.drawRect(skia.Rect.MakeLTRB(-1, sy - 0.045, 1, sy - 0.015), H.tinta(det))
            pesponto(c, _linha(-0.16, sy - 0.05, 0.16, sy - 0.05, 0.0, sy - 0.08), esc, a=0.5)
            marca(c, mc, 0.0, sy - 0.03 if modelo != "corrida" else sy - 0.065, 0.06, det if modelo != "corrida" else cab_s)
            mancha(c, -0.08, b.top() + 0.05, 0.07, 0.035, _claro(cab, 0.6), 0.3, 0.02, semente=7)
    c.restore()
    c.drawPath(f, H.contorno())
    if tres:
        c.restore()


# ---------------------------------------------------------------------------------------------- instalação na cópia
def instalar(P):
    H = P.H
    if getattr(H, "_hd", False):
        return P
    H._hd = True
    C = H.C
    malha = {C[k] for k in ("camisa", "camisa_s") if k in C}
    sarja = {C[k] for k in ("jeans", "jeans_s", "barra") if k in C}
    if P.esp.get("calca") == "social":       # calça social: sem sarja de jeans (lona fina)
        sarja = set()
    lona = {C[k] for k in ("tenis", "tenis_s") if k in C}
    linha_jeans = 0xFFE0A548                 # linha de costura do jeans (mostarda), como na calça da referência

    def tipo(cor):
        return "malha" if cor in malha else "sarja" if cor in sarja else "lona" if cor in lona else None

    # 1. todo preenchimento de roupa (mangas, quadril, barra, gola…) ganha o tecido
    _pre = H.preenche

    ultima_sarja = {}

    def preenche(c, forma, cor, cor_s, lado, frac=0.3, linha=True):
        _pre(c, forma, cor, cor_s, lado, frac, linha)
        if cor == C.get("jeans"):
            ultima_sarja["forma"] = forma          # o quadril do jeans: os pespontos do cós ficam dentro dela
        if ATIVO and tipo(cor):
            tecido(c, forma, tipo(cor))
    H.preenche = preenche

    # 2. membros vestidos (perna da calça, manga longa): tecido no osso + pesponto lateral + vincos no joelho
    _mem = H.membro

    def membro(c, segs, cor, cor_s, distante=False):
        _mem(c, segs, cor, cor_s, distante)
        tp = tipo(cor)
        if not ATIVO or tp is None:
            return
        for i, (m, forma, ll) in enumerate(segs):
            c.save(); c.concat(m); c.clipPath(forma, doAntiAlias=True)
            tecido(c, forma, tp)
            if tp == "sarja" and not distante:
                b = forma.getBounds(); hw = b.width() / 2; cx = b.centerX()
                for s in (-1, 1):            # costura de dentro e de fora da perna
                    pesponto(c, _linha(cx + s * hw * 0.82, b.top() + 0.02, cx + s * hw * 0.8, b.bottom() - 0.02), linha_jeans, a=0.42)
                if i == len(segs) - 1 and len(segs) > 1:      # vincos do joelho (topo da canela) e acima da barra
                    for k, yy in enumerate((0.02, 0.07)):
                        q = _linha(cx - hw * 0.55, b.top() + yy, cx + hw * 0.5, b.top() + yy + 0.012, cx, b.top() + yy + 0.035)
                        c.drawPath(q, ER._traco(cor_s, 0.016, 0.45 - 0.12 * k, 0.006))
                    for k, yy in enumerate((0.2, 0.26)):
                        q = _linha(cx - hw * 0.6, b.bottom() - yy, cx + hw * 0.55, b.bottom() - yy - 0.01, cx, b.bottom() - yy + 0.03)
                        c.drawPath(q, ER._traco(cor_s, 0.014, 0.35 - 0.1 * k, 0.006))
            c.restore()
    H.membro = membro

    # 3. tronco: malha (fora do decote), gola canelada, pesponto da barra, vinco lateral
    _tr = H.desenhar_tronco

    camiseta = P.esp.get("roupa") in (None, "camiseta")
    mult = P.esp.get("multiplicar_sombra")

    def desenhar_tronco(c, vista, lado_luz, espelhado):
        _tr(c, vista, lado_luz, espelhado)
        if not ATIVO or C["camisa"] not in malha:
            return
        tr0 = H._forma_tronco(vista); oy = H.OMBRO_TRONCO_Y
        ext = CAMISA["ext"] if camiseta else 0.0
        tr = tr0
        if ext > 0:                          # camiseta mais comprida: a barra desce sobre o cós e abre um pouco
            l, r = _faixa_x(tr0, -0.03); a = CAMISA["abre"]
            sk = skia.Path(); sk.moveTo(l, -0.14); sk.lineTo(r, -0.14); sk.lineTo(r + a, ext - 0.035)
            sk.quadTo(r + a, ext, r + a - 0.045, ext); sk.quadTo((l + r) / 2, ext + 0.014, l - a + 0.045, ext)
            sk.quadTo(l - a, ext, l - a, ext - 0.035); sk.close()
            tr = ER._op(tr0, sk, skia.PathOp.kUnion_PathOp) or tr0
            corte = skia.Path(); corte.addRect(skia.Rect.MakeLTRB(-5, -0.14, 5, 5))
            saia = ER._op(tr, corte, skia.PathOp.kIntersect_PathOp) or sk
            c.saveLayer(None)
            c.drawPath(saia, H.tinta(C["camisa"]))
            try:
                H.sombra(c, saia, C["camisa_s"], lado_luz, 0.28, multiplicar=_hexc(mult) if mult else None)
            except TypeError:
                H.sombra(c, saia, C["camisa_s"], lado_luz, 0.28)
            tecido(c, saia, "malha")
            g = skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, -0.14), (0, -0.075)], [0x00000000, 0xFF000000]),
                           BlendMode=skia.BlendMode.kDstIn)
            c.drawRect(skia.Rect.MakeLTRB(-5, -0.15, 5, 5), g)          # emenda suave com a camiseta original
            c.restore()
            c.save(); c.clipRect(skia.Rect.MakeLTRB(-5, -0.06, 5, 5)); c.drawPath(tr, H.contorno()); c.restore()
            c.save(); c.clipPath(tr, doAntiAlias=True)
            c.drawLine(-5, ext - 0.035, 5, ext - 0.035, H.traco(C.get("gola", C["camisa_s"]), 0.012))
            c.restore()
        dec = None
        if vista == "frente":
            dec = _linha(-0.17, oy - 0.1, 0.17, oy - 0.1, 0.0, oy + 0.1)
        elif vista == "tres_quartos":
            dec = _linha(-0.08, oy - 0.1, 0.2, oy - 0.1, 0.06, oy + 0.08)
        corpo = tr
        if dec is not None:
            d2 = skia.Path(dec); d2.close(); corpo = ER._op(tr, d2, skia.PathOp.kDifference_PathOp)
        c.save(); c.clipPath(tr, doAntiAlias=True)
        tecido(c, corpo, "malha")
        b = tr.getBounds()
        pesponto(c, _linha(b.left(), ext - 0.075, b.right(), ext - 0.075), _escuro(C["camisa_s"], 0.15), a=0.6)     # barra
        pesponto(c, _linha(b.left(), ext - 0.105, b.right(), ext - 0.105), _escuro(C["camisa_s"], 0.15), a=0.45)
        if dec is not None:                  # gola canelada: riscos curtos perpendiculares à curva do decote
            g = C.get("gola", C["camisa_s"]); pm = skia.PathMeasure(dec, False); L = pm.getLength(); n = max(8, int(L / 0.022))
            for i in range(n + 1):
                r = pm.getPosTan(L * i / n)
                if not r:
                    continue
                (px, py), (tx, ty) = r[0], r[1]
                nx, ny = -ty, tx
                c.drawLine(px - nx * 0.022, py - ny * 0.022, px + nx * 0.022, py + ny * 0.022, ER._traco(_escuro(g, 0.25), 0.006, 0.55))
            c.drawPath(dec, ER._traco(_claro(g, 0.25), 0.006, 0.5))
        if vista in ("frente", "tres_quartos", "costas"):      # vincos de tecido no flanco
            for s in (-1, 1):
                x0 = s * (b.width() * 0.4)
                q = _linha(x0, -0.42, x0 - s * 0.05, -0.18, x0 - s * 0.07, -0.3)
                c.drawPath(q, ER._traco(C["camisa_s"], 0.016, 0.45, 0.008))
        if vista != "perfil":                # manchas leves longe da estampa: desbotado e sujeirinha na barra
            mancha(c, b.left() + 0.24 * b.width(), -0.5, 0.1, 0.07, _claro(C["camisa"], 0.35), 0.2, 0.028, semente=3)
            mancha(c, b.left() + 0.72 * b.width(), -0.3, 0.045, 0.03, _escuro(C["camisa_s"], 0.4), 0.24, 0.009, semente=4)
            mancha(c, b.left() + 0.8 * b.width(), -0.85, 0.07, 0.05, _claro(C["camisa"], 0.3), 0.16, 0.028, semente=5)
        else:
            mancha(c, b.centerX(), -0.45, 0.06, 0.05, _claro(C["camisa"], 0.3), 0.12, 0.025, semente=6)
        c.restore()
    H.desenhar_tronco = desenhar_tronco

    # 4. manga: pesponto da barra da manga (a manga já ganha a malha pelo preenche)
    _mg = H.desenhar_manga
    longa = P.esp.get("manga_longa", False)

    def desenhar_manga(c, lado_luz, distante=False):
        if not ATIVO or longa or C["camisa"] not in malha or MANGA["frac"] <= 0:
            _mg(c, lado_luz, distante)
            if ATIVO and not distante and C["camisa"] in malha:
                pesponto(c, _linha(-0.13, 0.205, 0.13, 0.205), _escuro(C["camisa_s"], 0.15), a=0.55)
            return
        # manga comprida (até ~46 % do braço), mesma cúpula do ombro da v2.1, um pouco solta na barra
        braco = H.forma_braco()
        L = H.OSS["braco"] * MANGA["frac"]
        r = _meia_largura(braco, 0.2) + 0.014
        wb = max(_meia_largura(braco, L) + MANGA["folga"], r * 0.98)
        mr = skia.Path(); mr.moveTo(-wb, L); mr.lineTo(-r, 0.04)
        mr.cubicTo(-r, -0.03, -0.09, -0.075, 0.0, -0.075); mr.cubicTo(0.09, -0.075, r, -0.03, r, 0.04)
        mr.lineTo(wb, L); mr.quadTo(0.0, L + 0.032, -wb, L); mr.close()
        if not distante:                     # sombra que a manga projeta no braço, logo abaixo da barra
            ps = C.get("pele_s", 0xFF985B38)
            c.save(); c.clipPath(braco, doAntiAlias=True)
            g = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
                [(0.0, L - 0.01), (0.0, L + 0.12)], [_cor_a(_escuro(ps, 0.25), 0.6), _cor_a(ps, 0.0)]))
            c.drawRect(skia.Rect.MakeLTRB(-1, L - 0.01, 1, L + 0.12), g)
            c.restore()
        cam, cam_s = (C["camisa_s"], C["camisa_s"]) if distante else (C["camisa"], C["camisa_s"])
        H.preenche(c, mr, cam, cam_s, lado_luz, 0.3)
        if distante:
            return
        esc = _escuro(cam_s, 0.22); luz = _claro(cam, 0.22)
        c.save(); c.clipPath(mr, doAntiAlias=True)
        # barra dobrada: faixa um pouco mais escura, aresta clara e pesponto duplo
        faixa = skia.Path(); faixa.addRect(skia.Rect.MakeLTRB(-1, L - 0.06, 1, L + 0.1))
        c.drawPath(ER._op(mr, faixa, skia.PathOp.kIntersect_PathOp) or faixa, H.tinta(_cor_a(cam_s, 0.32)))
        c.drawPath(_linha(-wb, L - 0.06, wb, L - 0.06, 0.0, L - 0.05), ER._traco(luz, 0.008, 0.35, 0.002))
        pesponto(c, _linha(-wb, L - 0.032, wb, L - 0.032, 0.0, L - 0.012), _escuro(cam_s, 0.15), a=0.55)
        # dobras: duas diagonais saindo da axila/ombro e uma ondulada de compressão acima da barra
        for (x0, y0, x1, y1, w_, a_) in ((-r * 0.95, 0.15, -r * 0.25, 0.25, 0.024, 0.46),     # rugas curtas saindo da axila
                                         (-r * 0.95, 0.25, -r * 0.3, 0.31, 0.02, 0.38),
                                         (r * 0.95, 0.22, r * 0.4, 0.29, 0.018, 0.3)):
            dobra(c, _linha(x0, y0, x1, y1, (x0 + x1) / 2, (y0 + y1) / 2 + 0.02), esc, luz, w_, a_)
        dobra(c, _linha(-wb * 0.7, L - 0.12, wb * 0.55, L - 0.13, 0.0, L - 0.09), esc, luz, 0.016, 0.26)
        if L > 0.6:                          # manga comprida: mais uma ruga diagonal no meio e uma dobra caída perto da barra
            dobra(c, _linha(-wb * 0.85, L * 0.5, wb * 0.2, L * 0.62, -wb * 0.2, L * 0.6), esc, luz, 0.02, 0.32)
            dobra(c, _linha(wb * 0.8, L * 0.66, wb * 0.05, L * 0.76, wb * 0.4, L * 0.74), esc, luz, 0.016, 0.26)
        # sombra de volume embaixo da cúpula (onde a manga encosta no corpo)
        g = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
            [(-wb, 0.0), (wb, 0.0)], [_cor_a(esc, 0.0), _cor_a(esc, 0.0), _cor_a(esc, 0.22)], [0.0, 0.55, 1.0]))
        c.drawPath(mr, g)
        # manchas leves: tecido desbotado e uma sujeirinha
        mancha(c, -0.05, L * 0.42, 0.07, 0.045, _claro(cam, 0.4), 0.24, 0.018, semente=1)
        mancha(c, 0.07, L * 0.66, 0.032, 0.024, _escuro(cam_s, 0.4), 0.26, 0.007, semente=2)
        c.restore()
    H.desenhar_manga = desenhar_manga

    # 5. quadril do jeans: bolsos, braguilha e passadores com linha de contraste
    _qd = H.desenhar_quadril

    def desenhar_quadril(c, vista, lado_luz):
        ultima_sarja.pop("forma", None)
        _qd(c, vista, lado_luz)
        if not ATIVO or C["jeans"] not in sarja:
            return
        forma_q = ultima_sarja.get("forma")
        c.save()
        if forma_q is not None:     # 29/12/2026: de perfil o cós (±0,42 H) saía para fora do quadril (0,24 H)
            c.clipPath(forma_q, doAntiAlias=True)
        if vista == "frente":
            for s in (-1, 1):
                pesponto(c, _linha(s * 0.36, 0.005, s * 0.17, 0.135, s * 0.31, 0.12), linha_jeans, a=0.6)
                c.drawPath(H.rrect(s * 0.25 - 0.018, -0.03, s * 0.25 + 0.018, 0.05, 0.008), H.tinta(_escuro(C["jeans"], 0.08)))
            pesponto(c, _linha(0.035, 0.0, 0.0, 0.19, 0.045, 0.16), linha_jeans, a=0.6)
            c.drawPath(H.rrect(-0.018, -0.03, 0.018, 0.05, 0.008), H.tinta(_escuro(C["jeans"], 0.08)))
        elif vista in ("tres_quartos", "perfil"):
            pesponto(c, _linha(0.25, 0.005, 0.08, 0.13, 0.2, 0.12), linha_jeans, a=0.55)
        pesponto(c, _linha(-0.42, 0.03, 0.42, 0.03), linha_jeans, a=0.4)           # cós
        c.restore()
    H.desenhar_quadril = desenhar_quadril

    # 6. cabelo: mechas/cachos em dois tons dentro da forma do cabelo
    _cab = H.desenhar_cabeca
    estilo = P.esp.get("cabelo", "heitor")

    def desenhar_cabeca(c, vista, e, ll):
        _cab(c, vista, e, ll)
        if not ATIVO or estilo in ("capacete", "calvo"):
            return
        try:
            cb = ER._forma_cabelo(H, estilo if estilo in ("crespo_alto", "espetado", "heitor") else estilo, vista, -0.58,
                                  H.PROP["largura_cabeca"] / 2)
        except Exception:
            return
        if cb is None or cb.isEmpty():
            return
        cabelo(c, cb, estilo, vista, ll, C)
        if estilo == "crespo_alto":
            cachos_borda(c, cb, C, ll)
    H.desenhar_cabeca = desenhar_cabeca

    # 7. tênis: biqueira com pesponto, ilhoses, colarinho acolchoado, sola com friso, brilho e um arranhado leve
    _pe = H.desenhar_pe
    casual = P.esp.get("calcado", "tenis") == "tenis" and P.esp.get("calca", "jeans") != "social" and P.esp.get("roupa") in (None, "camiseta")
    if "tenis" in C or casual:
        def desenhar_pe(c, vista, lado_luz, distante=False):
            if not ATIVO:
                _pe(c, vista, lado_luz, distante); return
            ep = P.esp.get("larguras_H", {}).get("escala_pe", 1.0)      # o elenco v2 já escala o pé a partir da origem
            y0 = 0.22 * ep                                                # sola no chão
            c.save(); c.translate(0.0, y0); c.scale(TENIS["sx"], TENIS["sy"]); c.translate(0.0, -y0)
            sp_tenis = P.esp.get("tenis_modelo") or (TENIS_ELENCO.get(P.esp.get("nome")) if casual else None)
            try:
                if sp_tenis is not None:
                    c.save(); c.scale(ep, ep); tenis_modelo(c, H, vista, lado_luz, distante, sp_tenis); c.restore()
                else:
                    _pe(c, vista, lado_luz, distante)
                    if not distante:
                        c.save(); c.scale(ep, ep); _detalhe_pe(c, vista); c.restore()
            finally:
                c.restore()

        def _detalhe_pe(c, vista):
            t, ts = C["tenis"], C["tenis_s"]; sola = C.get("sola", ts); fx = C.get("tenis_faixa", ts)
            esc = _escuro(ts, 0.3)
            if vista in ("frente", "costas"):
                f = H.rrect(-0.19, -0.02, 0.19, 0.22, 0.1)
                c.save(); c.clipPath(f, doAntiAlias=True)
                if vista == "frente":
                    for k in range(3):       # ilhoses nas pontas dos cadarços
                        for sx in (-1, 1):
                            c.drawCircle(sx * 0.07, 0.01 + k * 0.03, 0.009, H.tinta(esc))
                    pesponto(c, _linha(-0.16, 0.115, 0.16, 0.115, 0.0, 0.085), esc, a=0.5)      # biqueira
                else:
                    c.drawPath(H.rrect(-0.04, -0.03, 0.04, 0.06, 0.015), H.tinta(fx))            # lingueta do calcanhar
                pesponto(c, _linha(-0.18, 0.16, 0.18, 0.16), _escuro(fx, 0.25), a=0.45)
                c.drawLine(-0.18, 0.187, 0.18, 0.187, ER._traco(_claro(sola, 0.5), 0.006, 0.6))  # aresta clara da sola
                c.drawLine(-0.18, 0.205, 0.18, 0.205, ER._traco(_escuro(sola, 0.3), 0.005, 0.6))  # friso
                mancha(c, -0.08, 0.03, 0.07, 0.035, _claro(t, 0.6), 0.35, 0.02, semente=7)       # brilho
                mancha(c, 0.1, 0.19, 0.03, 0.012, _escuro(sola, 0.35), 0.25, 0.006, semente=8)   # arranhado
                c.restore()
            else:
                if vista == "tres_quartos":
                    c.save(); c.scale(0.78, 1.0)
                f = skia.Path(); f.moveTo(-0.12, -0.02); f.lineTo(0.08, -0.02); f.quadTo(0.3, 0.04, 0.33, 0.16)
                f.lineTo(0.33, 0.22); f.lineTo(-0.14, 0.22); f.quadTo(-0.17, 0.1, -0.12, -0.02); f.close()
                c.save(); c.clipPath(f, doAntiAlias=True)
                c.drawPath(_linha(-0.13, -0.012, 0.08, -0.012), ER._traco(ts, 0.026, 0.8))                 # colarinho
                c.drawPath(H.rrect(-0.16, -0.03, -0.1, 0.06, 0.015), H.tinta(fx))                         # lingueta
                pesponto(c, _linha(0.215, 0.183, 0.295, 0.06, 0.205, 0.09), esc, a=0.5)                  # biqueira
                pesponto(c, _linha(-0.14, 0.16, -0.06, 0.0, -0.05, 0.12), esc, a=0.45)                 # contraforte
                for k in range(3):
                    c.drawCircle(0.0 + k * 0.05, 0.0 + k * 0.02, 0.008, H.tinta(esc))                    # ilhoses
                c.drawLine(-0.15, 0.187, 0.335, 0.187, ER._traco(_claro(sola, 0.5), 0.006, 0.6))
                c.drawLine(-0.15, 0.205, 0.335, 0.205, ER._traco(_escuro(sola, 0.3), 0.005, 0.6))
                mancha(c, 0.22, 0.07, 0.06, 0.03, _claro(t, 0.6), 0.35, 0.02, semente=9)
                mancha(c, -0.02, 0.15, 0.035, 0.014, _escuro(ts, 0.3), 0.22, 0.008, semente=10)
                c.restore()
                if vista == "tres_quartos":
                    c.restore()
        H.desenhar_pe = desenhar_pe
    return P


def cabelo(c, cb, estilo, vista, lado_luz, C):
    b = cb.getBounds(); rng = np.random.default_rng(5 + len(estilo))
    esc = _escuro(C["cabelo_s"], 0.25); clr = _claro(C.get("cabelo_b", C["cabelo"]), 0.2)
    c.save(); c.clipPath(cb, doAntiAlias=True)
    if estilo == "crespo_alto":
        # cachos pequenos: um arco escuro (vão) e um arco claro (brilho) por cacho, mais claros do lado da luz
        n = 0
        y = b.top() + 0.02
        while y < b.bottom():
            x = b.left() + (0.025 if n % 2 else 0.0)
            while x < b.right():
                jx, jy = rng.uniform(-0.012, 0.012, 2); r = rng.uniform(0.026, 0.036)
                lado = (x - b.centerX()) / max(b.width() / 2, 1e-3) * -lado_luz
                a = skia.Path(); a.addArc(skia.Rect.MakeXYWH(x + jx - r, y + jy - r * 0.8, 2 * r, 1.6 * r), 20, 160)
                c.drawPath(a, ER._traco(esc, 0.011, 0.5))
                if lado > -0.2:
                    h = skia.Path(); h.addArc(skia.Rect.MakeXYWH(x + jx - r * 0.8, y + jy - r * 0.75, 1.6 * r, 1.3 * r), 200, 110)
                    c.drawPath(h, ER._traco(clr, 0.009, 0.32 + 0.3 * max(0.0, lado)))
                x += 0.05
            y += 0.042; n += 1
    else:
        # mechas: faixas escuras de separação e fios claros acompanhando o caimento (do alto para a franja/nuca)
        k = 9 if estilo != "espetado" else 7
        for i in range(k):
            f = (i + 0.5) / k; x0 = b.left() + f * b.width(); cur = (f - 0.5) * 0.18
            y1 = b.bottom() - (0.02 if vista != "costas" else 0.0)
            p = _linha(x0 - cur * 0.4, b.top() + 0.02, x0 + cur, y1, x0 + cur * 1.4 + 0.03, (b.top() + y1) / 2)
            c.drawPath(p, ER._traco(esc, 0.016, 0.45, 0.004))
            q = _linha(x0 + 0.03 - cur * 0.4, b.top() + 0.05, x0 + 0.035 + cur, y1 - 0.08, x0 + cur * 1.4 + 0.06, (b.top() + y1) / 2)
            c.drawPath(q, ER._traco(clr, 0.011, 0.35, 0.003))
    c.restore()


# ---------------------------------------------------------------------------------------------- sombra da silhueta real
SOMBRA = dict(k=0.22, s=0.5, alfa=0.5, contato=0.6, cor=(0.30, 0.30, 0.42), blur=0.006)


class SombraSilhueta:
    """Sombra projetada no chão a partir do DESENHO do ator (acompanha cada gesto) + sombra de contato sob os pés.
    Desenhada numa máscara à parte (não entra no alfa do personagem: não ganha contorno de luz nem foco do personagem)
    e aplicada no FUNDO antes de o personagem ser composto por cima.
    Uso: s = SombraSilhueta(); na camada dos personagens chame s.desenhar(W, H, proj, atores_px, desenhar_ator, luz_x)
    e componha com s.aplicar(d) (d = fundo em 0–1, alterado no lugar)."""

    def __init__(self):
        self.mask = None

    def desenhar(self, W, H, atores_px, desenhar, luz_x):
        s = skia.Surface(int(W), int(H)); cv = s.getCanvas(); cv.clear(0)
        for st, x, y, tam in atores_px:
            rec = skia.PictureRecorder(); rc = rec.beginRecording(skia.Rect.MakeLTRB(-4000, -4000, W + 4000, H + 4000))
            desenhar(rc, st, x, y, tam); pic = rec.finishRecordingAsPicture()
            k = SOMBRA["k"]; sk = -luz_x * SOMBRA["s"]       # luz da esquerda → sombra para a direita e para trás
            M = skia.Matrix.MakeAll(1, -sk, sk * y, 0, k, (1 - k) * y, 0, 0, 1)
            p = skia.Paint(AntiAlias=True)
            p.setColorFilter(skia.ColorFilters.Blend(0xFFFFFFFF, skia.BlendMode.kSrcIn))
            p.setImageFilter(skia.ImageFilters.Blur(SOMBRA["blur"] * tam, SOMBRA["blur"] * tam)); p.setAlphaf(SOMBRA["alfa"])
            cv.drawPicture(pic, M, p)
            cv.drawOval(skia.Rect.MakeXYWH(x - 0.13 * tam, y - 0.016 * tam, 0.26 * tam, 0.032 * tam),
                        skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(255 * SOMBRA["contato"]), 255, 255, 255),
                                   MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 0.01 * tam)))
        a = s.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)[..., 3].astype(np.float32) / 255.0
        self.mask = np.minimum(a, 0.85)

    def aplicar(self, d):
        if self.mask is None or self.mask.shape[:2] != d.shape[:2]:
            return d
        m = self.mask[..., None]; cor = np.array(SOMBRA["cor"], np.float32)
        d *= (1 - m) + m * cor
        self.mask = None
        return d


def cachos_borda(c, cb, C, lado_luz, hy=-0.58):
    """Cabelo crespo: a borda de cima e dos lados vira uma sequência de cachos (silhueta irregular, como na referência)."""
    pm = skia.PathMeasure(cb, True); L = pm.getLength()
    if L <= 0:
        return
    rng = np.random.default_rng(21); n = int(L / 0.055)
    esc = _escuro(C["cabelo_s"], 0.25); clr = _claro(C.get("cabelo_b", C["cabelo"]), 0.2)
    for i in range(n):
        r_ = pm.getPosTan(L * i / n)
        if not r_:
            continue
        (px, py), (tx, ty) = r_[0], r_[1]
        if py > hy + 0.02:                   # só no alto e nos lados (não na linha da testa nem na nuca)
            continue
        nx, ny = ty, -tx                     # normal (o lado de fora depende do sentido do contorno)
        cx, cy = cb.getBounds().centerX(), cb.getBounds().centerY()
        if (px - cx) * nx + (py - cy) * ny < 0:
            nx, ny = -nx, -ny
        if ny > 0.55:
            continue
        r = rng.uniform(0.03, 0.042); ox, oy = px + nx * r * 0.25, py + ny * r * 0.25
        c.drawCircle(ox, oy, r, ER._pinta(C["cabelo"]))
        a = skia.Path(); a.addArc(skia.Rect.MakeXYWH(ox - r * 0.85, oy - r * 0.7, 1.7 * r, 1.4 * r), 20, 150)
        c.drawPath(a, ER._traco(esc, 0.01, 0.5))
        if (ox - cx) * -lado_luz > -0.05:
            h = skia.Path(); h.addArc(skia.Rect.MakeXYWH(ox - r * 0.7, oy - r * 0.7, 1.4 * r, 1.2 * r), 200, 100)
            c.drawPath(h, ER._traco(clr, 0.009, 0.45))


# ---------------------------------------------------------------------------------------------- imagem final "HD"
def final_hd(img, sat=1.22, gama=0.94, nitidez=0.7, sig=1.0, limiar=0.035):
    """Imagem limpa e nítida como na referência: sem grão (o grão é desligado antes), saturação +22 %, meios-tons um pouco
    mais claros e nitidez SÓ nas bordas (máscara de gradiente: superfícies lisas não ganham ruído)."""
    import cv2
    f = img.astype(np.float32) / 255.0
    lum = (0.2126 * f[..., 0] + 0.7152 * f[..., 1] + 0.0722 * f[..., 2])[..., None]
    f = np.clip(lum + (f - lum) * sat, 0, 1) ** gama
    b = cv2.GaussianBlur(f, (0, 0), sig)
    lb = cv2.cvtColor((b * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32) / 255.0
    g = np.hypot(cv2.Sobel(lb, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(lb, cv2.CV_32F, 0, 1, ksize=3))
    m = np.clip(g / limiar, 0, 1)[..., None]
    f = f + nitidez * m * (f - b)
    return (np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8)


def desfoque_movimento(img0, img1, amostras=9, escala=0.6, teto_px=8.0):
    """Desfoque de movimento VETORIAL (obturador de 180°): mede o fluxo óptico entre o quadro em t e em t + 1/60 s e borra
    cada pixel ao longo do seu próprio movimento (rastro contínuo, sem cópias fantasma). Parado = imagem intacta."""
    import cv2
    H, W = img0.shape[:2]
    a = cv2.cvtColor(cv2.resize(img0, (W // 2, H // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
    b = cv2.cvtColor(cv2.resize(img1, (W // 2, H // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
    fl = cv2.calcOpticalFlowFarneback(a, b, None, 0.5, 4, 21, 3, 5, 1.1, 0)
    fl = cv2.resize(fl, (W, H), interpolation=cv2.INTER_LINEAR) * 2.0 * escala
    mag = np.hypot(fl[..., 0], fl[..., 1])
    k = np.minimum(1.0, teto_px / np.maximum(mag, 1e-6))[..., None]      # rastro limitado: sugere o movimento sem apagar o rosto
    fl = fl * k; mag = np.minimum(mag, teto_px)
    if float(np.percentile(mag, 99.5)) < 0.8:
        return img0
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    acc = np.zeros((H, W, 3), np.float32)
    for k in range(amostras):
        s = (k / (amostras - 1)) - 0.5
        acc += cv2.remap(img0, xx + s * fl[..., 0], yy + s * fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    return (acc / amostras + 0.5).astype(np.uint8)
