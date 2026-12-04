#!/usr/bin/env python3
"""Figurino de época (Brasil, anos 1920) para o elenco v2.1 — PROPOSTA (EP11, 04/12/2026).

Tudo é desenhado FORA do rig, na cópia de cada personagem (como `_so_bigode` do EP08): nenhum rig aprovado muda.

- **Chapéus** (por cima da cabeça, presos ao osso da cabeça; o cabelo acima da aba é recortado):
  `palheta` (chapéu de palha duro, copa baixa e reta, fita escura — o chapéu de rua dos homens nos anos 1920),
  `feltro` (copa com vinco, aba média), `cloche` (sino justo até as sobrancelhas, das mulheres),
  `palha` (aba larga desfiada, do campo), `boina` (boné de operário, com pala curta).
- **Vestido de cintura baixa** (anos 1920): corpete com gola, faixa na altura do quadril e saia até o joelho ou até
  o meio da canela. A saia é o fecho convexo do quadril e dos joelhos, então acompanha a caminhada e o sentar.
  As pernas ficam na cor da meia.
- **Paletó sem patch** (terno de época, com gravata ou gravata-borboleta, colete opcional), **camisa de operário**
  (gola, botões e suspensórios), **avental** (comerciante) e **jaleco** (médico).

As roupas de época NÃO levam texto: a camiseta "Modo Curioso" continua só no protagonista (ID-002/ID-004).
"""
import math
import skia

from estilo_ref import mistura, _pinta, _traco, _SH


def _hex(v):
    v = v.lstrip("#"); return 0xFF000000 | int(v, 16)


def _op(a, b, op):
    return skia.Op(a, b, op) or a


def _ret(x0, y0, x1, y1):
    p = skia.Path(); p.addRect(skia.Rect.MakeLTRB(x0, y0, x1, y1)); return p


def _suave(p, r=0.06):
    pl = skia.Paint(); pl.setPathEffect(skia.CornerPathEffect.Make(r)); out = skia.Path()
    return out if pl.getFillPath(p, out) else p


def _casco(pts):
    """Fecho convexo (monotone chain)."""
    pts = sorted(set((round(x, 5), round(y, 5)) for x, y in pts))
    if len(pts) < 3:
        return pts

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cr(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def _poligono(pts):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.close(); return p


# ====================================================================== esqueleto guardado (para a saia seguir as pernas)
def _guardar_esqueleto(H):
    if getattr(H, "_fig_guardar", False):
        return
    _esq = H.esqueleto

    def esqueleto(pose, vista):
        M = _esq(pose, vista); H._fig_M = M; return M
    H.esqueleto = esqueleto
    H._fig_guardar = True


def _no_tronco(H, nome):
    """Origem do osso `nome` nas coordenadas do tronco."""
    M = H._fig_M; inv = skia.Matrix()
    if not M["tronco"].invert(inv):
        return (0.0, 0.0)
    w = M[nome].mapXY(0, 0)
    q = inv.mapXY(w.x(), w.y())
    return (q.x(), q.y())


# ====================================================================== chapéus
def _chapeu_formas(tipo, vista, hy, rw):
    """Devolve (aba, copa, fita, recorte_y, extra) em coordenadas da cabeça. recorte_y: acima disto o cabelo some (fora da copa)."""
    sh = _SH[vista]
    cx = {"frente": 0.0, "tres_quartos": sh * 0.35, "perfil": -0.02, "costas": 0.0}[vista]
    k = {"frente": 1.0, "tres_quartos": 0.97, "perfil": 1.0, "costas": 1.0}[vista]
    ry_aba = {"frente": 0.055, "tres_quartos": 0.075, "perfil": 0.04, "costas": 0.055}[vista]
    if tipo in ("palheta", "feltro", "palha"):
        yb = hy - (0.31 if tipo != "palha" else 0.29)
        larg_aba = {"palheta": 0.66, "feltro": 0.64, "palha": 0.92}[tipo]
        alt = {"palheta": 0.25, "feltro": 0.33, "palha": 0.3}[tipo]
        lc = {"palheta": 0.43, "feltro": 0.44, "palha": 0.45}[tipo] * k
        ax0, ax1 = cx - larg_aba * k, cx + larg_aba * k
        if vista == "perfil":
            ax0, ax1 = cx - larg_aba * 0.92, cx + larg_aba * 1.04
        aba = skia.Path(); aba.addOval(skia.Rect.MakeLTRB(ax0, yb - ry_aba, ax1, yb + ry_aba))
        if tipo == "feltro" and vista != "costas":     # aba do feltro desce na frente
            d = skia.Path(); fx = cx + (0.18 if vista == "perfil" else 0.0)
            d.addOval(skia.Rect.MakeLTRB(fx - 0.36 * k, yb - 0.01, fx + 0.36 * k + (0.2 if vista == "perfil" else 0), yb + ry_aba + 0.04))
            aba = _op(aba, d, skia.PathOp.kUnion_PathOp)
        copa = skia.Path(); top = yb - alt
        if tipo == "palheta":
            copa.moveTo(cx - lc, yb); copa.lineTo(cx - lc, top + 0.02); copa.quadTo(cx - lc, top, cx - lc + 0.03, top)
            copa.lineTo(cx + lc - 0.03, top); copa.quadTo(cx + lc, top, cx + lc, top + 0.02); copa.lineTo(cx + lc, yb)
            copa.quadTo(cx, yb + ry_aba * 0.8, cx - lc, yb)
        elif tipo == "feltro":
            copa.moveTo(cx - lc, yb); copa.cubicTo(cx - lc * 1.02, top + 0.12, cx - lc * 0.9, top, cx - lc * 0.45, top + 0.01)
            copa.quadTo(cx, top + 0.07, cx + lc * 0.45, top + 0.01)       # vinco no alto
            copa.cubicTo(cx + lc * 0.9, top, cx + lc * 1.02, top + 0.12, cx + lc, yb)
            copa.quadTo(cx, yb + ry_aba * 0.8, cx - lc, yb)
        else:   # palha: copa arredondada
            copa.moveTo(cx - lc, yb); copa.cubicTo(cx - lc * 1.05, top - 0.02, cx + lc * 1.05, top - 0.02, cx + lc, yb)
            copa.quadTo(cx, yb + ry_aba * 0.8, cx - lc, yb)
        copa.close()
        fh = {"palheta": 0.075, "feltro": 0.07, "palha": 0.05}[tipo]
        fita = _op(copa, _ret(cx - 2, yb - fh - 0.005, cx + 2, yb + 0.2), skia.PathOp.kIntersect_PathOp)
        return aba, copa, fita, yb, {"cx": cx, "top": top, "yb": yb, "lc": lc}
    if tipo == "cloche":
        yb = hy - 0.17
        lc = 0.535 * k
        copa = skia.Path()
        if vista == "perfil":
            copa.moveTo(cx - 0.56, yb + 0.12); copa.cubicTo(cx - 0.64, hy - 0.72, cx + 0.5, hy - 0.78, cx + 0.56, yb - 0.02)
            copa.quadTo(cx + 0.1, yb + 0.06, cx - 0.56, yb + 0.12)
        else:
            copa.moveTo(cx - lc, yb + 0.06); copa.cubicTo(cx - lc * 1.08, hy - 0.78, cx + lc * 1.08, hy - 0.78, cx + lc, yb + 0.06)
            copa.quadTo(cx, yb + 0.0, cx - lc, yb + 0.06)
        copa.close()
        aba = skia.Path()
        if vista == "perfil":
            aba.moveTo(cx - 0.6, yb + 0.16); aba.quadTo(cx, yb + 0.04, cx + 0.62, yb + 0.02); aba.lineTo(cx + 0.6, yb - 0.04)
            aba.quadTo(cx, yb - 0.02, cx - 0.58, yb + 0.08); aba.close()
        else:
            aba.moveTo(cx - lc - 0.05, yb + 0.1); aba.quadTo(cx, yb + 0.06, cx + lc + 0.05, yb + 0.1)
            aba.lineTo(cx + lc, yb + 0.02); aba.quadTo(cx, yb - 0.03, cx - lc, yb + 0.02); aba.close()
        fita = _op(copa, _ret(cx - 2, yb - 0.07, cx + 2, yb - 0.01), skia.PathOp.kIntersect_PathOp)
        return aba, copa, fita, yb - 0.02, {"cx": cx, "yb": yb, "lc": lc, "top": hy - 0.68}
    if tipo == "boina":
        yb = hy - 0.29
        copa = skia.Path()
        if vista == "perfil":
            copa.moveTo(cx - 0.5, yb + 0.03); copa.cubicTo(cx - 0.6, hy - 0.66, cx + 0.3, hy - 0.72, cx + 0.5, yb - 0.04)
            copa.quadTo(cx, yb + 0.02, cx - 0.5, yb + 0.03)
        else:
            copa.moveTo(cx - 0.52 * k, yb + 0.02); copa.cubicTo(cx - 0.62 * k, hy - 0.7, cx + 0.62 * k, hy - 0.7, cx + 0.52 * k, yb + 0.02)
            copa.quadTo(cx, yb - 0.02, cx - 0.52 * k, yb + 0.02)
        copa.close()
        aba = skia.Path()
        if vista == "perfil":
            aba.moveTo(cx + 0.3, yb - 0.02); aba.quadTo(cx + 0.62, yb - 0.03, cx + 0.74, yb + 0.03); aba.quadTo(cx + 0.55, yb + 0.06, cx + 0.3, yb + 0.03); aba.close()
        elif vista == "costas":
            aba = skia.Path()
        else:
            ax = cx + (0.06 if vista == "tres_quartos" else 0.0)
            aba.addOval(skia.Rect.MakeLTRB(ax - 0.4 * k, yb - 0.02, ax + 0.4 * k, yb + 0.09))
        fita = skia.Path()
        return aba, copa, fita, yb, {"cx": cx, "yb": yb, "top": hy - 0.68, "lc": 0.52}
    raise KeyError(tipo)


def _desenhar_chapeu(H, c, tipo, vista, lado_luz, cor, cor_fita):
    hy = -0.58; rw = H.PROP["largura_cabeca"] / 2
    aba, copa, fita, _, info = _chapeu_formas(tipo, vista, hy, rw)
    cor_s = mistura(cor, 0xFF1A1208, 0.32)
    escuro = mistura(cor, 0xFF000000, 0.45)
    if vista == "costas" or tipo == "boina":
        H.preenche(c, copa, cor, cor_s, lado_luz, 0.3, linha=False)
        if not aba.isEmpty():
            H.preenche(c, aba, mistura(cor, 0xFF000000, 0.12), cor_s, lado_luz, 0.3, linha=False)
    else:
        H.preenche(c, aba, cor, cor_s, lado_luz, 0.25, linha=False)
        H.preenche(c, copa, cor, cor_s, lado_luz, 0.3, linha=False)
    if not fita.isEmpty() and cor_fita is not None:
        c.drawPath(fita, _pinta(cor_fita))
    # textura: palha trançada (palheta/palha) ou costura (boina) — discreta
    c.save(); c.clipPath(_op(copa, aba, skia.PathOp.kUnion_PathOp), doAntiAlias=True)
    if tipo in ("palheta", "palha"):
        for i in range(-12, 13):
            x = info["cx"] + i * 0.07
            c.drawLine(x, info["yb"] - 0.5, x + 0.05, info["yb"] + 0.12, _traco(cor_s, 0.007, 0.35))
        if tipo == "palha":
            for i in range(-14, 15):   # aba desfiada
                x = info["cx"] + i * 0.065
                c.drawLine(x, info["yb"] - 0.02, x + 0.02, info["yb"] + 0.07, _traco(escuro, 0.008, 0.25))
    elif tipo == "boina":
        c.drawLine(info["cx"], info["top"] + 0.05, info["cx"] + 0.05, info["yb"], _traco(cor_s, 0.012, 0.5))
    elif tipo == "cloche":
        p = skia.Path(); p.moveTo(info["cx"] - 0.35, info["yb"] - 0.1); p.quadTo(info["cx"], info["yb"] - 0.42, info["cx"] + 0.3, info["yb"] - 0.12)
        c.drawPath(p, _traco(cor_s, 0.012, 0.45))
    c.restore()
    # brilho e contorno suave
    b = copa.getBounds()
    c.save(); c.clipPath(copa, doAntiAlias=True)
    c.drawOval(skia.Rect.MakeXYWH(b.centerX() - lado_luz * b.width() * 0.25 - 0.12, b.top() + 0.02, 0.24, 0.12), _pinta(0xFFFFFFFF, 0.14, 0.04))
    c.restore()
    c.drawPath(copa, H.contorno(H.LW * 0.7))
    if not aba.isEmpty():
        c.drawPath(aba, H.contorno(H.LW * 0.7))


def chapeu(P, tipo, cor="#d9c48a", fita="#2a2420"):
    """Põe um chapéu na cópia do personagem P (por cima do cabelo; o cabelo acima da aba e fora da copa é recortado)."""
    H = P.H; _cab = H.desenhar_cabeca
    cor_i = _hex(cor); fita_i = _hex(fita) if fita else None

    def desenhar_cabeca(c, vista, e, ll):
        hy = -0.58; rw = H.PROP["largura_cabeca"] / 2
        aba, copa, _, ycorte, _ = _chapeu_formas(tipo, vista, hy, rw)
        clip = _op(_ret(-3, ycorte, 3, 3), copa, skia.PathOp.kUnion_PathOp)
        c.save(); c.clipPath(clip, doAntiAlias=True)
        _cab(c, vista, e, ll)
        c.restore()
        _desenhar_chapeu(H, c, tipo, vista, ll, cor_i, fita_i)
    H.desenhar_cabeca = desenhar_cabeca
    P.chapeu = tipo
    return P


# ====================================================================== saia (fecho convexo do quadril e dos joelhos)
def _forma_saia(H, esp, vista, cintura_y, alem, folga=0.22, so_frente=False):
    L = esp["larguras_H"]
    if vista == "perfil":
        fr, _, fb = L["perfil_frente"]; tr_, _, tb = L["perfil_costas"]
        pts = [(-tb - 0.02, cintura_y), (fb + 0.02, cintura_y), (-tb - 0.03, 0.06), (fb + 0.03, 0.06)]
    else:
        k = {"frente": 1.0, "costas": 1.0, "tres_quartos": 0.88}[vista]
        w = L["quadril"] * k + 0.03
        pts = [(-w, cintura_y), (w, cintura_y), (-w - 0.02, 0.08), (w + 0.02, 0.08)]
    for s in "de":
        jx, jy = _no_tronco(H, f"canela_{s}")
        tx, ty = _no_tronco(H, f"pe_{s}")
        dx, dy = tx - jx, ty - jy; n = math.hypot(dx, dy) or 1.0
        ux, uy = dx / n, dy / n; px, py = -uy, ux
        ex, ey = jx + dx * alem, jy + dy * alem
        for (x, y), f in (((jx, jy), folga), ((ex, ey), folga + 0.03)):
            pts += [(x + px * f, y + py * f), (x - px * f, y - py * f)]
    casco = _casco(pts)
    p = _suave(_poligono(casco), 0.09)
    if so_frente and vista == "perfil":
        p = _op(p, _ret(-0.02, -3, 3, 3), skia.PathOp.kIntersect_PathOp)
    return p


def _desenhar_saia(H, c, forma, cor, cor_s, lado_luz, pregas=True):
    H.preenche(c, forma, cor, cor_s, lado_luz, 0.28, linha=False)
    b = forma.getBounds()
    c.save(); c.clipPath(forma, doAntiAlias=True)
    if pregas:
        for i in range(1, 6):
            x = b.left() + b.width() * i / 6
            pth = skia.Path(); pth.moveTo(x, b.top() + b.height() * 0.35); pth.quadTo(x + 0.02, b.top() + b.height() * 0.7, x - 0.01, b.bottom())
            c.drawPath(pth, _traco(cor_s, 0.014, 0.45))
    bainha = skia.Path(forma); bainha.offset(0, -0.035)
    c.drawPath(_op(forma, bainha, skia.PathOp.kDifference_PathOp), _pinta(cor_s, 0.55))
    c.restore()
    c.drawPath(forma, H.contorno(H.LW * 0.7))


# ====================================================================== tronco: peças de época
def _base_tronco(H, c, vista, lado_luz, cor, cor_s, multiplicar):
    tr = H._forma_tronco(vista)
    c.drawPath(tr, H.tinta(cor))
    H.sombra(c, tr, cor_s, lado_luz, 0.28, multiplicar=multiplicar)
    return tr


def _gola_redonda(H, c, vista, cor):
    OY = H.OMBRO_TRONCO_Y
    if vista == "frente":
        for s in (-1, 1):
            g = skia.Path(); g.moveTo(0, OY - 0.06); g.quadTo(s * 0.12, OY + 0.02, s * 0.2, OY - 0.1); g.quadTo(s * 0.16, OY - 0.13, 0, OY - 0.1); g.close()
            c.drawPath(g, H.tinta(cor)); c.drawPath(g, H.contorno(H.LW * 0.6))
    elif vista == "tres_quartos":
        g = skia.Path(); g.moveTo(-0.06, OY - 0.11); g.quadTo(0.07, OY + 0.04, 0.22, OY - 0.11); g.quadTo(0.08, OY - 0.06, -0.06, OY - 0.11); g.close()
        c.drawPath(g, H.tinta(cor)); c.drawPath(g, H.contorno(H.LW * 0.6))
    elif vista == "perfil":
        c.drawLine(-0.02, OY - 0.1, 0.17, OY - 0.06, H.traco(cor, 0.05))


def _decote(H, c, vista):
    OY = H.OMBRO_TRONCO_Y; C = H.C
    if vista == "frente":
        d = skia.Path(); d.moveTo(-0.16, OY - 0.1); d.quadTo(0, OY + 0.1, 0.16, OY - 0.1); d.close(); c.drawPath(d, H.tinta(C["pele_s"]))
    elif vista == "tres_quartos":
        d = skia.Path(); d.moveTo(-0.07, OY - 0.1); d.quadTo(0.07, OY + 0.08, 0.2, OY - 0.1); d.close(); c.drawPath(d, H.tinta(C["pele_s"]))


def vestido(P, cor, faixa=None, gola="#f4efe4", comprimento="joelho", meia="#d9b48f", sapato="#3a2418"):
    """Vestido de cintura baixa: corpete com gola, faixa no quadril, saia até o joelho (ou 'canela')."""
    H = P.H; esp = P.esp; _guardar_esqueleto(H)
    cor_i = _hex(cor); cor_s = mistura(cor_i, 0xFF2A1A20, 0.3)
    faixa_i = _hex(faixa) if faixa else mistura(cor_i, 0xFF000000, 0.3)
    gola_i = _hex(gola) if gola else None
    alem = {"joelho": 0.18, "canela": 0.5}[comprimento]
    mult = _hex(esp.get("multiplicar_sombra", "#c4bfcf"))
    _pintar_pernas(H, meia, sapato)
    H.C["camisa"] = cor_i; H.C["camisa_s"] = cor_s; H.C["gola"] = mistura(cor_i, 0xFF000000, 0.25)

    def desenhar_tronco(c, vista, lado_luz, espelhado):
        saia = _forma_saia(H, esp, vista, -0.1, alem)
        _desenhar_saia(H, c, saia, cor_i, cor_s, lado_luz)
        tr = _base_tronco(H, c, vista, lado_luz, cor_i, cor_s, mult)
        c.save(); c.clipPath(tr, doAntiAlias=True)
        c.drawRect(skia.Rect.MakeLTRB(-2, -0.13, 2, -0.03), H.tinta(faixa_i))        # faixa de cintura baixa
        if vista in ("frente", "tres_quartos"):
            cx = 0.0 if vista == "frente" else 0.07
            c.drawCircle(cx + 0.12, -0.08, 0.05, H.tinta(mistura(faixa_i, 0xFFFFFFFF, 0.2)))   # laço
        c.restore()
        c.drawPath(tr, H.contorno(H.LW * 0.7))
        _decote(H, c, vista)
        if gola_i is not None:
            _gola_redonda(H, c, vista, gola_i)
    H.desenhar_tronco = desenhar_tronco
    H.desenhar_barra = lambda c, ll, dist=False: None
    return P


def _pintar_pernas(H, meia, sapato):
    m = _hex(meia); s = _hex(sapato)
    H.C.update({"jeans": m, "jeans_s": mistura(m, 0xFF3A2010, 0.22), "barra": m,
                "tenis": s, "tenis_s": mistura(s, 0xFF000000, 0.35), "tenis_faixa": s, "sola": mistura(s, 0xFF000000, 0.55)})


def paleto(P, cor, calca=None, gravata="#7a1f2b", borboleta=False, colete=None, camisa="#f4f2ee", sapato="#2a1a12"):
    """Terno de época SEM patch: paletó, camisa clara, gravata (ou borboleta) e colete opcional."""
    H = P.H; esp = P.esp
    cor_i = _hex(cor); cor_s = mistura(cor_i, 0xFF101018, 0.3)
    cam_i = _hex(camisa); grav_i = _hex(gravata); col_i = _hex(colete) if colete else None
    mult = _hex(esp.get("multiplicar_sombra", "#c4bfcf"))
    H.C["camisa"] = cor_i; H.C["camisa_s"] = cor_s; H.C["gola"] = mistura(cor_i, 0xFF000000, 0.3); H.C["camisa_social"] = cam_i
    if calca:
        ci = _hex(calca); H.C.update({"jeans": ci, "jeans_s": mistura(ci, 0xFF000000, 0.25), "barra": ci})
    sp = _hex(sapato); H.C.update({"tenis": sp, "tenis_s": mistura(sp, 0xFF000000, 0.35), "tenis_faixa": sp, "sola": mistura(sp, 0xFF000000, 0.6)})

    def desenhar_tronco(c, vista, lado_luz, espelhado):
        L = esp["larguras_H"]
        if vista == "perfil":   # abas do paletó cobrindo o cinto (anos 1920: paletó comprido)
            fb = L["perfil_frente"][2]; tb = L["perfil_costas"][2]
            aba = H.rrect(-tb - 0.02, -0.1, fb + 0.03, 0.24, 0.05)
        else:
            k_ = {"frente": 1.0, "costas": 1.0, "tres_quartos": 0.88}[vista]; w = L["quadril"] * k_ + 0.03
            aba = skia.Path(); aba.moveTo(-L["barra"] * k_, -0.12); aba.lineTo(L["barra"] * k_, -0.12); aba.lineTo(w, 0.24); aba.lineTo(-w, 0.24); aba.close()
            aba = _suave(aba, 0.05)
        H.preenche(c, aba, cor_i, cor_s, lado_luz, 0.28, linha=False)
        if vista in ("frente", "tres_quartos"):
            cx_ = 0.0 if vista == "frente" else 0.06
            c.drawLine(cx_, -0.05, cx_ - 0.04, 0.24, H.traco(cor_s, 0.016))
        c.drawPath(aba, H.contorno(H.LW * 0.6))
        tr = _base_tronco(H, c, vista, lado_luz, cor_i, cor_s, mult)
        top = H.OMBRO_TRONCO_Y - 0.1
        if vista in ("frente", "tres_quartos"):
            k = 1.0 if vista == "frente" else 0.84; cx = 0.0 if vista == "frente" else 0.06
            c.save(); c.clipPath(tr, doAntiAlias=True)
            v = skia.Path(); v.moveTo(cx - 0.17 * k, top - 0.02); v.lineTo(cx + 0.17 * k, top - 0.02); v.lineTo(cx, top + 0.6); v.close()
            if col_i is not None:   # colete
                cv = skia.Path(); cv.moveTo(cx - 0.24 * k, top + 0.05); cv.lineTo(cx + 0.24 * k, top + 0.05); cv.lineTo(cx + 0.22 * k, top + 0.95)
                cv.lineTo(cx, top + 1.02); cv.lineTo(cx - 0.22 * k, top + 0.95); cv.close()
                c.drawPath(cv, H.tinta(col_i))
                for b in range(3):
                    c.drawCircle(cx, top + 0.55 + b * 0.14, 0.016, H.tinta(mistura(col_i, 0xFF000000, 0.5)))
            c.drawPath(v, H.tinta(cam_i))
            if borboleta:
                bb = skia.Path(); bb.moveTo(cx, top + 0.06); bb.lineTo(cx - 0.09, top + 0.01); bb.lineTo(cx - 0.09, top + 0.12); bb.close()
                bb.moveTo(cx, top + 0.06); bb.lineTo(cx + 0.09, top + 0.01); bb.lineTo(cx + 0.09, top + 0.12); bb.close()
                c.drawPath(bb, H.tinta(grav_i)); c.drawCircle(cx, top + 0.065, 0.025, H.tinta(mistura(grav_i, 0xFF000000, 0.3)))
            else:
                g = skia.Path(); g.moveTo(cx - 0.03, top + 0.06); g.lineTo(cx + 0.03, top + 0.06); g.lineTo(cx + 0.05, top + 0.48); g.lineTo(cx, top + 0.56)
                g.lineTo(cx - 0.05, top + 0.48); g.close()
                c.drawPath(g, H.tinta(grav_i)); c.drawPath(H.rrect(cx - 0.045, top - 0.01, cx + 0.045, top + 0.075, 0.02), H.tinta(grav_i))
            for s in (-1, 1):   # lapelas
                lp = skia.Path(); lp.moveTo(cx + s * 0.17 * k, top - 0.02); lp.lineTo(cx + s * 0.28 * k, top + 0.24); lp.lineTo(cx + s * 0.09 * k, top + 0.3)
                lp.lineTo(cx, top + 0.6); c.drawPath(lp, H.traco(cor_s, 0.022))
            for b in range(2):
                c.drawCircle(cx + 0.03, top + 0.75 + b * 0.2, 0.02, H.tinta(mistura(cor_i, 0xFF000000, 0.55)))
            c.drawLine(cx + 0.33 * k, top + 0.34, cx + 0.46 * k, top + 0.34, H.traco(cam_i, 0.03))   # lenço no bolso
            c.restore()
        elif vista == "perfil":
            c.drawLine(0.08, top + 0.0, 0.16, top + 0.45, H.traco(cor_s, 0.02))
            c.drawLine(0.12, top - 0.02, 0.2, top + 0.05, H.traco(cam_i, 0.04))
        c.drawPath(tr, H.contorno(H.LW * 0.7))
    H.desenhar_tronco = desenhar_tronco
    if not esp.get("manga_longa"):
        pass
    return P


def camisa_operario(P, cor, calca="#4a4236", suspensorio="#3a2a1e", sapato="#2a1a12", gola=True):
    """Camisa de botão sem texto (manga arregaçada), com suspensórios opcionais."""
    H = P.H; esp = P.esp
    cor_i = _hex(cor); cor_s = mistura(cor_i, 0xFF2A2018, 0.25)
    sus_i = _hex(suspensorio) if suspensorio else None
    mult = _hex(esp.get("multiplicar_sombra", "#c4bfcf"))
    H.C["camisa"] = cor_i; H.C["camisa_s"] = cor_s; H.C["gola"] = mistura(cor_i, 0xFF000000, 0.22)
    ci = _hex(calca); H.C.update({"jeans": ci, "jeans_s": mistura(ci, 0xFF000000, 0.25), "barra": ci})
    sp = _hex(sapato); H.C.update({"tenis": sp, "tenis_s": mistura(sp, 0xFF000000, 0.35), "tenis_faixa": sp, "sola": mistura(sp, 0xFF000000, 0.6)})

    def desenhar_tronco(c, vista, lado_luz, espelhado):
        tr = _base_tronco(H, c, vista, lado_luz, cor_i, cor_s, mult)
        top = H.OMBRO_TRONCO_Y - 0.1; L = esp["larguras_H"]
        c.save(); c.clipPath(tr, doAntiAlias=True)
        if vista in ("frente", "tres_quartos"):
            cx = 0.0 if vista == "frente" else 0.06
            c.drawLine(cx, top + 0.05, cx, -0.02, H.traco(cor_s, 0.014))
            for b in range(4):
                c.drawCircle(cx + 0.025, top + 0.2 + b * 0.2, 0.014, H.tinta(mistura(cor_i, 0xFF000000, 0.35)))
            if sus_i is not None:
                for s in (-1, 1):
                    x0 = cx + s * L["ombro"] * 0.55 * (1 if vista == "frente" else 0.84)
                    c.drawLine(x0, top - 0.05, cx + s * 0.2, 0.02, H.traco(sus_i, 0.05))
        elif vista == "costas" and sus_i is not None:
            for s in (-1, 1):
                c.drawLine(s * L["ombro"] * 0.5, top - 0.05, 0.0, top + 0.55, H.traco(sus_i, 0.05))
            c.drawLine(0.0, top + 0.55, 0.0, 0.02, H.traco(sus_i, 0.05))
        elif vista == "perfil" and sus_i is not None:
            c.drawLine(0.02, top - 0.05, 0.1, 0.02, H.traco(sus_i, 0.05))
        c.restore()
        c.drawPath(tr, H.contorno(H.LW * 0.7))
        _decote(H, c, vista)
        if gola:
            OY = H.OMBRO_TRONCO_Y
            if vista == "frente":
                for s in (-1, 1):
                    g = skia.Path(); g.moveTo(s * 0.02, OY - 0.03); g.lineTo(s * 0.17, OY - 0.13); g.lineTo(s * 0.13, OY + 0.03); g.close()
                    c.drawPath(g, H.tinta(mistura(cor_i, 0xFFFFFFFF, 0.15))); c.drawPath(g, H.contorno(H.LW * 0.5))
            elif vista == "tres_quartos":
                g = skia.Path(); g.moveTo(0.07, OY - 0.02); g.lineTo(0.22, OY - 0.13); g.lineTo(0.17, OY + 0.03); g.close()
                c.drawPath(g, H.tinta(mistura(cor_i, 0xFFFFFFFF, 0.15)))
            elif vista == "perfil":
                c.drawLine(-0.02, OY - 0.1, 0.17, OY - 0.06, H.traco(mistura(cor_i, 0xFFFFFFFF, 0.15), 0.05))
    H.desenhar_tronco = desenhar_tronco
    return P


def avental(P, cor="#efe9dc"):
    """Avental de comerciante por cima da roupa atual (peito e até o joelho; de perfil, só na frente)."""
    H = P.H; esp = P.esp; _guardar_esqueleto(H); _tr = H.desenhar_tronco
    cor_i = _hex(cor); cor_s = mistura(cor_i, 0xFF5A4A3A, 0.22)

    def desenhar_tronco(c, vista, lado_luz, espelhado):
        _tr(c, vista, lado_luz, espelhado)
        if vista == "costas":
            c.drawLine(-0.4, -0.12, 0.4, -0.12, H.traco(cor_i, 0.04)); return
        saia = _forma_saia(H, esp, vista, -0.14, 0.05, folga=0.17, so_frente=True)
        if vista != "perfil":
            k = 1.0 if vista == "frente" else 0.84; cx = 0.0 if vista == "frente" else 0.06
            saia = _op(saia, _ret(cx - esp["larguras_H"]["quadril"] * 0.8 * k, -3, cx + esp["larguras_H"]["quadril"] * 0.8 * k, 3), skia.PathOp.kIntersect_PathOp)
            top = H.OMBRO_TRONCO_Y - 0.1
            peito = H.rrect(cx - 0.22 * k, top + 0.22, cx + 0.22 * k, -0.1, 0.03)
            saia = _op(saia, peito, skia.PathOp.kUnion_PathOp)
            for s in (-1, 1):
                c.drawLine(cx + s * 0.2 * k, top + 0.24, cx + s * 0.13 * k, top - 0.04, H.traco(cor_s, 0.025))
        else:
            top = H.OMBRO_TRONCO_Y - 0.1; fr = esp["larguras_H"]["perfil_frente"][0]
            saia = _op(saia, _ret(fr - 0.06, top + 0.24, fr + 0.03, 0.0), skia.PathOp.kUnion_PathOp)
        _desenhar_saia(H, c, saia, cor_i, cor_s, lado_luz, pregas=False)
        c.drawLine(-0.6, -0.12, 0.6, -0.12, H.traco(cor_s, 0.02))
    H.desenhar_tronco = desenhar_tronco
    return P


def jaleco(P, cor="#f2f2ee"):
    """Jaleco branco de médico até o meio da coxa, aberto na frente, mangas longas brancas."""
    H = P.H; esp = P.esp; _guardar_esqueleto(H); _tr = H.desenhar_tronco
    cor_i = _hex(cor); cor_s = mistura(cor_i, 0xFF6A7080, 0.22)

    def desenhar_tronco(c, vista, lado_luz, espelhado):
        aba = _forma_saia(H, esp, vista, -0.2, -0.35, folga=0.16)
        _tr(c, vista, lado_luz, espelhado)
        tr = H._forma_tronco(vista); top = H.OMBRO_TRONCO_Y - 0.1
        if vista in ("frente", "tres_quartos"):   # jaleco aberto: a roupa de baixo aparece no meio
            cx0 = 0.0 if vista == "frente" else 0.06; m0 = 0.2 * (1.0 if vista == "frente" else 0.84)
            aba = _op(aba, _ret(cx0 - m0, -0.05, cx0 + m0, 3), skia.PathOp.kDifference_PathOp)
        _desenhar_saia(H, c, aba, cor_i, cor_s, lado_luz, pregas=False)
        if vista in ("frente", "tres_quartos"):
            k = 1.0 if vista == "frente" else 0.84; cx = 0.0 if vista == "frente" else 0.06
            meio = 0.22 * k
            for s in (-1, 1):   # as duas bandas do jaleco, deixando ver a roupa no meio
                b = _op(tr, _ret(cx + (meio if s > 0 else -3), -3, cx + (3 if s > 0 else -meio), 3), skia.PathOp.kIntersect_PathOp)
                c.drawPath(b, H.tinta(cor_i)); H.sombra(c, b, cor_s, lado_luz, 0.3)
                lp = skia.Path(); lp.moveTo(cx + s * 0.17 * k, top - 0.02); lp.lineTo(cx + s * 0.3 * k, top + 0.26); lp.lineTo(cx + s * meio, top + 0.4)
                c.drawPath(lp, H.traco(cor_s, 0.02))
            c.drawPath(H.rrect(cx + 0.3 * k, top + 0.5, cx + 0.46 * k, top + 0.62, 0.02), H.traco(cor_s, 0.015))
        else:
            c.drawPath(tr, H.tinta(cor_i)); H.sombra(c, tr, cor_s, lado_luz, 0.3)
            if vista == "costas":
                c.drawLine(0.0, top + 0.3, 0.0, -0.02, H.traco(cor_s, 0.015))
        c.drawPath(tr, H.contorno(H.LW * 0.7))
        _decote(H, c, vista)
    H.desenhar_tronco = desenhar_tronco
    H.C["camisa"] = cor_i; H.C["camisa_s"] = cor_s
    return P


def lenco_cabeca(P, cor="#e8dcc0"):
    """Lenço amarrado na cabeça (lavradora): usa a forma da boina, sem pala, com o nó atrás."""
    H = P.H; _cab = H.desenhar_cabeca; cor_i = _hex(cor)

    def desenhar_cabeca(c, vista, e, ll):
        hy = -0.58; rw = H.PROP["largura_cabeca"] / 2
        _, copa, _, ycorte, info = _chapeu_formas("boina", vista, hy, rw)
        clip = _op(_ret(-3, ycorte, 3, 3), copa, skia.PathOp.kUnion_PathOp)
        c.save(); c.clipPath(clip, doAntiAlias=True); _cab(c, vista, e, ll); c.restore()
        H.preenche(c, copa, cor_i, mistura(cor_i, 0xFF3A2A1A, 0.3), ll, 0.3, linha=False)
        if vista in ("perfil", "tres_quartos", "costas"):
            nx = -0.5 if vista != "costas" else 0.0
            c.drawCircle(nx, info["yb"] + 0.02, 0.07, H.tinta(mistura(cor_i, 0xFF3A2A1A, 0.2)))
        c.drawPath(copa, H.contorno(H.LW * 0.6))
    H.desenhar_cabeca = desenhar_cabeca
    return P
