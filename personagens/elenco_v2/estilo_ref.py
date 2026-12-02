#!/usr/bin/env python3
"""Elenco v2.1 — estilo das referências no rosto e no acabamento (PROPOSTA, 02/12/2026).

Pedido do diretor: "faça bem parecido com as referências: os olhos, os cabelos, o nariz, a cabeça, as expressões;
os efeitos, a luminosidade, o brilho".

O que foi visto nos MP4 de referência (closes em snaptik_7708013848229334280 a 12 s e 54 s), e que este módulo segue
como ESTILO (os personagens continuam os do canal: rosto, cabelo, cores e estampa do Modo Curioso):
- cabeça grande e redonda, mais cheia embaixo (bochecha), SEM contorno preto: a forma sai da cor e da luz;
- pele com sombreado suave (degradê), sombra embaixo do queixo e do cabelo, brilho suave no lado da luz;
- olhos pequenos: pontinho escuro com um brilho branco; no susto, olho branco redondo com pupila pequena;
- sobrancelha grossa, curta e arredondada, perto do olho; ela carrega a expressão;
- nariz: um tracinho curvo pequeno, em tom de pele mais escuro;
- boca pequena e simples; pálpebra pesada com linha e olheira no cansaço/tédio;
- pescoço curto; orelha pequena na altura dos olhos;
- cabelo em bloco, com sombra suave e um arco de brilho no alto;
- corpo: contorno quase invisível e sombras de borda suave (aspecto de volume), em vez do traço preto e do crescente duro.

Nenhum rig aprovado é alterado: as trocas são feitas na cópia de cada personagem (como em elenco.py).
"""
import sys
from pathlib import Path
import skia

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path.insert(0, str(RAIZ / "personagens" / "criancas"))
import rig_crianca as RC   # noqa: E402

# intensidades (0 = desliga)
ESTILO = {
    "contorno_alpha": 0.22,   # contorno do corpo: quase invisível (as referências não têm traço preto)
    "contorno_largura": 0.8,  # fração da espessura do rig
    "sombra_suave": 0.10,     # desfoque da sombra (fração do menor lado da forma)
    "brilho_pele": 0.16,      # brilho suave no lado da luz
}
_SH = {"frente": 0.0, "tres_quartos": 0.12, "perfil": 0.26, "costas": 0.0}


def mistura(a, b, k):
    ca = [(a >> s) & 255 for s in (16, 8, 0)]; cb = [(b >> s) & 255 for s in (16, 8, 0)]
    r, g, bl = [int(x + (y - x) * k) for x, y in zip(ca, cb)]
    return 0xFF000000 | (r << 16) | (g << 8) | bl


def _blur(sigma):
    return skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(sigma, 1e-4))


def _pinta(cor, a=1.0, sigma=0.0):
    p = skia.Paint(AntiAlias=True, Color=cor); p.setAlphaf(a)
    if sigma > 0:
        p.setMaskFilter(_blur(sigma))
    return p


def _traco(cor, w, a=1.0, sigma=0.0):
    p = skia.Paint(AntiAlias=True, Color=cor, Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                   StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
    p.setAlphaf(a)
    if sigma > 0:
        p.setMaskFilter(_blur(sigma))
    return p


def _op(a, b, op):
    return skia.Op(a, b, op) or a


def _uniao(a, b):
    return _op(a, b, skia.PathOp.kUnion_PathOp)


# ====================================================================== acabamento do corpo
def _instalar_acabamento(H):
    cor_c = H.C["contorno"]; lw = H.LW

    def contorno(w=None):
        return _traco(cor_c, (w or lw) * ESTILO["contorno_largura"], ESTILO["contorno_alpha"])

    def sombra(c, forma, cor, lado, frac=0.3, multiplicar=None):
        """Mesmo crescente do rig, com a borda desfocada (volume), recortado na forma."""
        b = forma.getBounds()
        if b.isEmpty():
            return
        d = skia.Path(forma); d.offset(-lado * b.width() * frac, -b.height() * 0.02)
        cr = skia.Op(forma, d, skia.PathOp.kDifference_PathOp)
        if cr is None:
            return
        sig = ESTILO["sombra_suave"] * min(b.width(), b.height())
        c.save(); c.clipPath(forma, doAntiAlias=True)
        cr.offset(-lado * sig * 0.6, 0)        # o desfoque não deixa o crescente encolher
        if multiplicar is not None:
            p = _pinta(multiplicar, 1.0, sig); p.setBlendMode(skia.BlendMode.kMultiply); c.drawPath(cr, p)
        else:
            c.drawPath(cr, _pinta(cor, 1.0, sig))
        c.restore()
    H.contorno = contorno
    H.sombra = sombra


# ====================================================================== cabelo (forma) de cada personagem
def _cabelo_heitor(H, vista, hy, rw):
    """Mesma forma do cabelo do Heitor (liso, franja lateral) do rig oficial v2.2."""
    cb = skia.Path()
    if vista == "frente":
        cb.moveTo(-0.49, hy + 0.02); cb.cubicTo(-0.55, hy - 0.62, 0.55, hy - 0.66, 0.49, hy)
        cb.lineTo(0.42, hy - 0.08); cb.cubicTo(0.30, hy - 0.18, 0.05, hy - 0.12, -0.12, hy - 0.27)
        cb.cubicTo(-0.22, hy - 0.16, -0.34, hy - 0.16, -0.42, hy - 0.04); cb.close()
    elif vista == "tres_quartos":
        cb.moveTo(-0.50, hy + 0.12); cb.cubicTo(-0.58, hy - 0.60, 0.50, hy - 0.70, 0.49, hy - 0.04)
        cb.lineTo(0.44, hy - 0.12); cb.cubicTo(0.36, hy - 0.2, 0.18, hy - 0.14, 0.02, hy - 0.28)
        cb.cubicTo(-0.08, hy - 0.18, -0.2, hy - 0.16, -0.26, hy - 0.05)
        cb.cubicTo(-0.32, hy + 0.02, -0.38, hy + 0.1, -0.44, hy + 0.2); cb.close()
    elif vista == "perfil":
        cb.moveTo(-0.47, hy + 0.26); cb.cubicTo(-0.62, hy - 0.5, 0.2, hy - 0.72, 0.47, hy - 0.2)
        cb.lineTo(0.5, hy - 0.12); cb.cubicTo(0.38, hy - 0.2, 0.25, hy - 0.18, 0.16, hy - 0.24)
        cb.cubicTo(0.08, hy - 0.1, -0.02, hy - 0.04, -0.12, hy - 0.06)
        cb.cubicTo(-0.2, hy + 0.06, -0.28, hy + 0.2, -0.36, hy + 0.3); cb.close()
    else:
        cb.moveTo(-0.49, hy + 0.1); cb.cubicTo(-0.56, hy - 0.66, 0.56, hy - 0.66, 0.49, hy + 0.1)
        cb.cubicTo(0.4, hy + 0.42, -0.4, hy + 0.42, -0.49, hy + 0.1); cb.close()
    return cb


def _forma_cabelo(H, estilo, vista, hy, rw):
    if estilo == "heitor":   # a calota completa o alto da cabeça (sem pele aparecendo acima do cabelo)
        cal = skia.Path(); cal.addRect(skia.Rect.MakeLTRB(-1, hy - 1, 1, hy - 0.3))
        cal = skia.Op(H.oval(0.0, hy - 0.005, rw * 1.015, 0.505), cal, skia.PathOp.kIntersect_PathOp)
        return _uniao(_cabelo_heitor(H, vista, hy, rw), cal) if vista != "costas" else _cabelo_heitor(H, vista, hy, rw)
    return RC.CABELOS[estilo](H, vista, hy, rw)[0]


# ====================================================================== rosto
def _olho(H, c, x, y, e, ex, pele_lid, cor_ponto):
    C = H.C; ox, oy = e["olhar"]; ps, pi = e["palp_sup"], e.get("palp_inf", 0.0)
    escuro = mistura(C["pupila"], 0xFF000000, 0.25)
    c.save(); c.translate(x, y); c.scale(ex, 1.0)
    if ps >= 0.99:                                   # fechado: arco
        p = skia.Path(); p.moveTo(-0.045, -0.004); p.quadTo(0, 0.03, 0.045, -0.004)
        c.drawPath(p, _traco(escuro, 0.018)); c.restore(); return
    if e["branco"]:                                  # susto: olho branco redondo, pupila pequena
        r = 0.066
        c.drawCircle(0, 0, r, _pinta(C["branco_olho"]))
        c.save(); c.clipPath(H.oval(0, 0, r, r), doAntiAlias=True)
        c.drawCircle(ox * 0.026, oy * 0.026, 0.022 * e["pupila"] + 0.011, _pinta(escuro))
        if ps > 0:
            c.drawRect(skia.Rect.MakeLTRB(-r - 0.01, -r - 0.01, r + 0.01, -r + 2 * r * ps), _pinta(pele_lid))
        c.restore()
        c.drawCircle(0, 0, r, _traco(escuro, 0.012))
        if ps > 0.15:
            yl = -r + 2 * r * ps; dx = max(0.0, r * r - yl * yl) ** 0.5
            c.drawLine(-dx, yl, dx, yl, _traco(escuro, 0.014))
        c.restore(); return
    rx, ry = 0.034, 0.045                            # pontinho escuro com brilho
    gx, gy = ox * 0.016, oy * 0.014
    clip = skia.Path(); clip.addRect(skia.Rect.MakeLTRB(-0.1, -ry + 2 * ry * ps if ps > 0 else -0.1, 0.1, 0.1))
    c.save(); c.clipPath(clip, doAntiAlias=True)
    if pi > 0:                                       # sorriso nos olhos: a bochecha sobe
        b = skia.Path(); b.addRect(skia.Rect.MakeLTRB(-0.1, -0.1, 0.1, 0.1))
        cut = skia.Path(); cut.moveTo(-0.08, 0.1); cut.lineTo(-0.08, ry - 2 * ry * pi * 0.5)
        cut.quadTo(0, ry - 2 * ry * pi * 1.25, 0.08, ry - 2 * ry * pi * 0.5); cut.lineTo(0.08, 0.1); cut.close()
        c.clipPath(_op(b, cut, skia.PathOp.kDifference_PathOp), doAntiAlias=True)
    c.drawOval(skia.Rect.MakeLTRB(gx - rx, gy - ry, gx + rx, gy + ry), _pinta(cor_ponto))
    c.drawCircle(gx - rx * 0.32, gy - ry * 0.38, 0.0115, _pinta(0xFFFFFFFF, 0.95))
    c.restore()
    if ps > 0.15:                                    # pálpebra: linha e, se pesada, a dobra em tom de pele
        yl = -ry + 2 * ry * ps
        p = skia.Path(); p.moveTo(-rx * 1.55, yl + 0.006); p.quadTo(0, yl - 0.012, rx * 1.55, yl + 0.006)
        if ps > 0.35:
            dob = skia.Path(p); dob.offset(0, -0.022)
            c.drawPath(dob, _traco(H.C["pele_s"], 0.02, 0.9))
        c.drawPath(p, _traco(escuro, 0.014))
    c.restore()


def _olheira(H, c, x, y, ex, k):
    if k <= 0:
        return
    for i, a in ((0, 0.75), (1, 0.45)):
        p = skia.Path(); p.moveTo(x - 0.045 * ex, y + 0.06 + i * 0.022); p.quadTo(x, y + 0.085 + i * 0.03, x + 0.045 * ex, y + 0.06 + i * 0.022)
        c.drawPath(p, _traco(mistura(H.C["pele_s"], 0xFF000000, 0.12), 0.012, a * min(1.0, k + 0.3)))


def _sobrancelha(c, x, y, sob, lado, ex, cor):
    hi, he, arco = [v * 0.85 for v in sob]
    xi, xe = x - lado * 0.06 * ex, x + lado * 0.072 * ex
    yi, ye = y - hi, y - he
    p = skia.Path(); p.moveTo(xi, yi); p.quadTo((xi + xe) / 2, (yi + ye) / 2 - 0.02 - arco, xe, ye)
    c.drawPath(p, _traco(cor, 0.042))


def _boca(H, c, x, y, e, esc):
    c.save(); c.translate(x, y); c.scale(0.78 * esc, 0.78)
    H._boca(c, 0.0, 0.0, e, 1.0)
    c.restore()


def desenhar_cabeca(H, esp, estilo, c, vista, e, lado_luz):
    C = H.C; hy = -0.58; rw = H.PROP["largura_cabeca"] / 2; rh = 0.5; sh = _SH[vista]
    L = esp["larguras_H"]; pb = L.get("pescoco_baixo", 0.18); pw = L.get("pescoco_largura", 0.12)
    pele, pele_s = C["pele"], C["pele_s"]
    pele_ss = mistura(pele_s, 0xFF000000, 0.12)
    # pescoço curto, com a sombra do queixo
    pesc = H.rrect(-pw, -0.22, pw, pb, 0.03)
    c.drawPath(pesc, _pinta(mistura(pele, pele_s, 0.55)))
    c.save(); c.clipPath(pesc, doAntiAlias=True)
    c.drawOval(skia.Rect.MakeLTRB(-pw * 1.6, -0.24, pw * 1.6, -0.02), _pinta(pele_ss, 0.75, 0.025))
    c.restore()

    def orelha(x, esc=1.0):
        o = H.oval(x, hy + 0.08, 0.072 * esc, 0.092)
        c.drawPath(o, _pinta(pele if x * lado_luz < 0 else mistura(pele, pele_s, 0.6)))
        d = skia.Path(); s = 1 if x > 0 else -1
        d.moveTo(x - 0.012 * s * esc, hy + 0.035); d.quadTo(x + 0.035 * s * esc, hy + 0.08, x - 0.008 * s * esc, hy + 0.13)
        c.drawPath(d, _traco(pele_s, 0.014))
    if vista in ("frente", "costas"):
        orelha(-rw * 0.97); orelha(rw * 0.97)
    elif vista == "tres_quartos":
        orelha(-rw * 0.93)
    # crânio: redondo, mais cheio embaixo
    if vista == "perfil":
        cab = _uniao(H.oval(0, hy, rw * 1.03, rh), H.oval(rw * 0.22, hy + 0.14, rw * 0.82, 0.36))
        cab = _uniao(cab, H.oval(rw * 0.99, hy + 0.13, 0.05, 0.048))           # nariz pequeno
    else:
        cab = _uniao(H.oval(0, hy, rw, rh), H.oval(sh * 0.25, hy + 0.13, rw * (0.97 - sh * 0.4), 0.37))
    c.drawPath(cab, _pinta(pele))
    c.save(); c.clipPath(cab, doAntiAlias=True)
    b = cab.getBounds()
    lado = skia.Path(cab); lado.offset(-lado_luz * b.width() * 0.3, -0.02)
    cr = _op(cab, lado, skia.PathOp.kDifference_PathOp); cr.offset(-lado_luz * 0.03, 0)
    c.drawPath(cr, _pinta(pele_s, 0.95, 0.06))                                   # lado da sombra (degradê)
    base = skia.Path(cab); base.offset(0, -0.12)
    c.drawPath(_op(cab, base, skia.PathOp.kDifference_PathOp), _pinta(pele_s, 0.55, 0.05))   # embaixo do queixo
    if vista != "costas":
        c.drawOval(skia.Rect.MakeXYWH(-lado_luz * 0.2 - 0.18 + sh * 0.4, hy - 0.36, 0.36, 0.24), _pinta(0xFFFFFFFF, ESTILO["brilho_pele"], 0.07))
    if esp["cabelo"] != "capacete":
        sombra_cab = skia.Path(_forma_cabelo(H, estilo, vista, hy, rw)); sombra_cab.offset(0.0, 0.05)
        c.drawPath(sombra_cab, _pinta(pele_s, 0.7, 0.03))                        # sombra do cabelo na testa
    c.restore()
    c.drawPath(cab, H.contorno(H.LW * 0.8))
    if vista == "perfil":
        orelha(-0.05, 0.9)
    sobrancelhas = []          # desenhadas por último, por cima da franja (como nas referências)

    def desenha_sobrancelhas():
        for a in sobrancelhas:
            _sobrancelha(c, *a)
    if vista != "costas":
        olho_y = hy + 0.035
        cor_ponto = mistura(C.get("olho", C["pupila"]), C["pupila"], 0.55)
        cor_sobr = mistura(C["cabelo"], 0xFF140C08, 0.45) if estilo != "espetado" else mistura(C["cabelo_s"], 0xFF000000, 0.15)
        nar_c = mistura(pele_s, 0xFF000000, 0.1)

        def pl(x):
            return mistura(pele, pele_s, 0.7) if x * lado_luz > 0.08 else pele
        if vista == "perfil":
            c.save(); c.clipPath(cab, doAntiAlias=True)
        if vista == "frente":
            olhos = [(-0.155, 1.0, -1), (0.155, 1.0, 1)]
        elif vista == "tres_quartos":
            olhos = [(-0.15 + sh * 1.1, 1.0, -1), (0.16 + sh * 0.9, 0.8, 1)]
        else:
            olhos = [(rw * 0.6, 0.65, 1)]
        for x, ex, ld in olhos:
            _olheira(H, c, x, olho_y, ex, e.get("olheira", 0.0) + (0.5 if e["palp_sup"] > 0.45 else 0.0))
            _olho(H, c, x, olho_y, e, ex, pl(x), cor_ponto)
            so = e["sobr"] if ld < 0 or vista == "perfil" and not e["sobr_e"] else (e["sobr_e"] or e["sobr"])
            sobrancelhas.append((x, olho_y - 0.115, so, ld, ex, cor_sobr))
        if vista == "frente":
            n = skia.Path(); n.moveTo(0.008, hy + 0.115); n.quadTo(0.042, hy + 0.17, -0.012, hy + 0.177)
            c.drawPath(n, _traco(nar_c, 0.017))
            _boca(H, c, e["assimetria"] * 0.015, hy + 0.27, e, 1.0)
        elif vista == "tres_quartos":
            n = skia.Path(); n.moveTo(0.05 + sh, hy + 0.10); n.quadTo(0.105 + sh, hy + 0.17, 0.035 + sh, hy + 0.18)
            c.drawPath(n, _traco(nar_c, 0.018))
            _boca(H, c, sh * 1.05, hy + 0.27, e, 0.85)
        else:
            _boca(H, c, rw * 0.7, hy + 0.28, e, 0.5)
            c.restore()
    if e.get("palido", 0) > 0 and vista != "costas":
        c.drawPath(cab, _pinta(0xFFF2EEE8, 0.75 * e["palido"]))
    # cabelo / capacete
    if esp["cabelo"] == "capacete":
        RC._capacete(H, c, vista, hy, rw, C, RC._hex(esp["paleta"].get("luz_armadura", "#a86bff")))
        desenha_sobrancelhas()
        return
    cb = _forma_cabelo(H, estilo, vista, hy, rw)
    c.drawPath(cb, _pinta(C["cabelo"]))
    c.save(); c.clipPath(cb, doAntiAlias=True)
    bb = cb.getBounds()
    d = skia.Path(cb); d.offset(-lado_luz * bb.width() * 0.3, -0.03)
    cr = _op(cb, d, skia.PathOp.kDifference_PathOp); cr.offset(-lado_luz * 0.03, 0)
    c.drawPath(cr, _pinta(C["cabelo_s"], 0.95, 0.05))
    base = skia.Path(cb); base.offset(0, -0.08)
    c.drawPath(_op(cb, base, skia.PathOp.kDifference_PathOp), _pinta(C["cabelo_s"], 0.6, 0.03))
    if estilo == "crespo_alto":                       # cachos: textura discreta
        for i in range(-5, 6):
            for j in range(5):
                x = i * 0.1 + (0.05 if j % 2 else 0); y = hy - 0.66 + j * 0.11
                a = skia.Path(); a.addArc(skia.Rect.MakeXYWH(x - 0.032, y - 0.026, 0.064, 0.052), 200, 220)
                c.drawPath(a, _traco(C["cabelo_b"], 0.013, 0.35))
        topo = hy - 0.62
    elif estilo == "espetado":
        for k in range(6):
            x0 = -0.38 + k * 0.15
            p = skia.Path(); p.moveTo(x0, hy - 0.62); p.quadTo(x0 + 0.03, hy - 0.4, x0 + 0.05, hy - 0.2)
            c.drawPath(p, _traco(C["cabelo_s"], 0.014, 0.45))
        topo = hy - 0.47
    else:                                             # Heitor: mechas finas
        for k in range(5):
            x0 = -0.35 + k * 0.17
            p = skia.Path(); p.moveTo(x0, hy - 0.48); p.quadTo(x0 + 0.08, hy - 0.3, x0 + 0.02, hy - 0.08 + (0.25 if vista == "costas" else 0))
            c.drawPath(p, _traco(C["cabelo_s"], 0.014, 0.5))
        topo = hy - 0.43
    br = skia.Path(); br.moveTo(-0.24 + sh * 0.5 + lado_luz * -0.04, topo + 0.03); br.quadTo(-0.06 + sh * 0.5, topo - 0.04, 0.12 + sh * 0.5, topo + 0.01)
    c.drawPath(br, _traco(mistura(C["cabelo_b"], 0xFFFFFFFF, 0.25), 0.034, 0.75, 0.006))   # arco de brilho
    c.restore()
    c.drawPath(cb, H.contorno(H.LW * 0.8))
    desenha_sobrancelhas()


def aplicar(P, estilo_cabelo):
    """Troca o rosto e o acabamento na cópia do personagem P (já montado por elenco.py)."""
    H = P.H
    _instalar_acabamento(H)
    H.desenhar_cabeca = lambda c, vista, e, ll: desenhar_cabeca(H, P.esp, estilo_cabelo, c, vista, e, ll)
