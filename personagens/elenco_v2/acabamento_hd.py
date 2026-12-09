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
FORCA = {"malha": 0.55, "sarja": 0.6, "lona": 0.4, "pesponto": 0.55, "cabelo": 1.0}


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

    def preenche(c, forma, cor, cor_s, lado, frac=0.3, linha=True):
        _pre(c, forma, cor, cor_s, lado, frac, linha)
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

    def desenhar_tronco(c, vista, lado_luz, espelhado):
        _tr(c, vista, lado_luz, espelhado)
        if not ATIVO or C["camisa"] not in malha:
            return
        tr = H._forma_tronco(vista); oy = H.OMBRO_TRONCO_Y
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
        pesponto(c, _linha(b.left(), -0.075, b.right(), -0.075), _escuro(C["camisa_s"], 0.15), a=0.6)     # barra
        pesponto(c, _linha(b.left(), -0.105, b.right(), -0.105), _escuro(C["camisa_s"], 0.15), a=0.45)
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
        c.restore()
    H.desenhar_tronco = desenhar_tronco

    # 4. manga: pesponto da barra da manga (a manga já ganha a malha pelo preenche)
    _mg = H.desenhar_manga

    def desenhar_manga(c, lado_luz, distante=False):
        _mg(c, lado_luz, distante)
        if ATIVO and not distante and C["camisa"] in malha:
            pesponto(c, _linha(-0.13, 0.205, 0.13, 0.205), _escuro(C["camisa_s"], 0.15), a=0.55)
    H.desenhar_manga = desenhar_manga

    # 5. quadril do jeans: bolsos, braguilha e passadores com linha de contraste
    _qd = H.desenhar_quadril

    def desenhar_quadril(c, vista, lado_luz):
        _qd(c, vista, lado_luz)
        if not ATIVO or C["jeans"] not in sarja:
            return
        if vista == "frente":
            for s in (-1, 1):
                pesponto(c, _linha(s * 0.36, 0.005, s * 0.17, 0.135, s * 0.31, 0.12), linha_jeans, a=0.6)
                c.drawPath(H.rrect(s * 0.25 - 0.018, -0.03, s * 0.25 + 0.018, 0.05, 0.008), H.tinta(_escuro(C["jeans"], 0.08)))
            pesponto(c, _linha(0.035, 0.0, 0.0, 0.19, 0.045, 0.16), linha_jeans, a=0.6)
            c.drawPath(H.rrect(-0.018, -0.03, 0.018, 0.05, 0.008), H.tinta(_escuro(C["jeans"], 0.08)))
        elif vista in ("tres_quartos", "perfil"):
            pesponto(c, _linha(0.25, 0.005, 0.08, 0.13, 0.2, 0.12), linha_jeans, a=0.55)
        pesponto(c, _linha(-0.42, 0.03, 0.42, 0.03), linha_jeans, a=0.4)           # cós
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
