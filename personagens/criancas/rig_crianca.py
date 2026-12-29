#!/usr/bin/env python3
"""EP05 — elenco do episódio dos superpoderes (PROPOSTA para o diretor): Heitor "forte", Jubileu, Davi e o vilão de armadura.

Pedido do diretor (02/12/2026): "fazer o Heitor e os personagens com os braços um pouco mais forte e as pernas também".

NENHUM rig aprovado é alterado:
- **Heitor forte** = cópia própria do rig oficial v2.2 (importlib, nome de módulo separado) em que só as FORMAS dos membros
  ficam mais grossas (braço, antebraço, coxa, canela, manga e barra da calça). Cabeça, rosto, tronco, estampa, esqueleto,
  ossos, IK, ciclos e a regra do cotovelo são os do v2.2.
- **Jubileu e Davi** = rig adulto v1.1 (`personagens/adultos/rig_adulto.py`, ele mesmo derivado do Heitor) carregado com
  proporções de criança (4 H, as mesmas do Heitor) e membros fortes; cabelos novos desenhados aqui.
- **Vilão** ("o homem de armadura escura") = rig adulto v1.1 com armadura, capacete aberto, manoplas e patch "Modo Curioso"
  bordado no peito (ID-002: figurino que não é camiseta leva patch).

Uso:
    import rig_crianca as RC
    HE = RC.heitor_forte(); JU = RC.carregar("jubileu"); DA = RC.carregar("davi"); VI = RC.carregar("vilao")
    X.H.desenhar(canvas, x_pe, y_pe, altura_px, vista="frente", direcao=1, pose=None, rosto="alegria")
"""
import copy, json, math, sys
from pathlib import Path
from types import SimpleNamespace
import skia

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
RIG = RAIZ / "personagens" / "heitor" / "rig_v2" / "codigo"
sys.path.insert(0, str(RAIZ / "personagens" / "adultos"))
import rig_adulto as RA   # noqa: E402

ESPECS = json.loads((AQUI / "modelos.json").read_text())
RA.ESPECS.update({k: v for k, v in ESPECS.items() if not k.startswith("_")})

# membros fortes: larguras (H) no topo e na ponta de cada osso, na convenção de capsula() — Heitor v2.2 original entre parênteses
FORTE = {"braco": (0.25, 0.215),       # (0.19, 0.165)
         "antebraco": (0.215, 0.168),  # (0.165, 0.13)
         "coxa": (0.41, 0.345),        # (0.34, 0.29)
         "canela": (0.345, 0.315),     # (0.29, 0.27)
         "manga_r": 0.178,             # (0.15)
         "barra": 0.195}               # (0.16)


def _hex(v):
    return 0xFF000000 | int(v.lstrip("#"), 16)


# ====================================================================== membros fortes (formas por cima de uma cópia do rig)
def _membros_fortes(H, F=FORTE, braco_topo=None):
    lb, la, lc, lk = F["braco"], F["antebraco"], F["coxa"], F["canela"]

    def forma_braco():
        q = H.OSS.get("braco_topo", 0.0) if braco_topo is None else braco_topo
        p = H.capsula(H.OSS["braco"] - q, lb[0], lb[1]); p.offset(0, q); return p
    H.forma_braco = forma_braco
    H.forma_antebraco = lambda: H.capsula(H.OSS["antebraco"] + 0.02, la[0], la[1])
    H.forma_coxa = lambda: H.capsula(H.OSS["coxa"] + 0.04, lc[0], lc[1])

    def forma_canela():
        p = skia.Path(); L = H.OSS["canela"] - 0.02
        p.moveTo(-lk[0] / 2, -0.04); p.lineTo(lk[0] / 2, -0.04); p.lineTo(lk[1] / 2, L); p.lineTo(-lk[1] / 2, L); p.close()
        return p
    H.forma_canela = forma_canela
    r = F["manga_r"]; C = H.C

    def desenhar_manga(c, lado_luz, distante=False):
        """Manga do v2.1 (cúpula) alargada para o braço forte."""
        w = r - 0.01
        mr = skia.Path(); mr.moveTo(-w, 0.27); mr.lineTo(-r, 0.04)
        mr.cubicTo(-r, -0.03, -0.09, -0.075, 0.0, -0.075); mr.cubicTo(0.09, -0.075, r, -0.03, r, 0.04)
        mr.lineTo(w, 0.27); mr.quadTo(0.0, 0.285, -w, 0.27); mr.close()
        cam, cam_s = (C["camisa_s"], C["camisa_s"]) if distante else (C["camisa"], C["camisa_s"])
        H.preenche(c, mr, cam, cam_s, lado_luz, 0.3)
        c.drawLine(-w + 0.02, 0.235, w - 0.02, 0.235, H.traco(C["gola"], 0.012))
    H.desenhar_manga = desenhar_manga
    b = F["barra"]

    def desenhar_barra(c, lado_luz, distante=False):
        L = H.OSS["canela"]
        barra = H.rrect(-b, L - 0.17, b, L - 0.02, 0.04)
        H.preenche(c, barra, C["barra"] if not distante else C["jeans_s"], C["jeans_s"], lado_luz, 0.25)
        c.drawLine(-b + 0.02, L - 0.13, b - 0.02, L - 0.13, H.traco(C["jeans_s"], 0.008))
    H.desenhar_barra = desenhar_barra


def _amarrar(H, nome):
    """Carrega cópias de animacao/gestos ligadas ao módulo H (mesma técnica do rig adulto)."""
    salvo = {k: sys.modules.get(k) for k in ("heitor_v2", "animacao")}
    try:
        sys.modules["heitor_v2"] = H
        A = RA._carregar_modulo(f"animacao_{nome}", RIG / "animacao.py")
        sys.modules["animacao"] = A
        G = RA._carregar_modulo(f"gestos_{nome}", RIG / "gestos.py")
    finally:
        for k, v in salvo.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v
    return A, G


_CACHE = {}


def heitor_forte():
    if "heitor_forte" in _CACHE:
        return _CACHE["heitor_forte"]
    H = RA._carregar_modulo("rig_heitor_forte", RIG / "heitor_v2.py")
    _membros_fortes(H)
    H.ENCAIXE = {k: (x * 1.06, y * 1.06) for k, (x, y) in H.ENCAIXE.items()}
    _mao = H.desenhar_mao

    def desenhar_mao(c, dedos, vista="dorso", espelho=False, lado_luz=1, objeto=None):   # mão 6 % maior (proporcional ao braço)
        c.save(); c.scale(1.06, 1.06)
        obj = None
        if objeto:
            def obj(cc, v):
                cc.save(); cc.scale(1 / 1.06, 1 / 1.06); objeto(cc, v); cc.restore()
        _mao(c, dedos, vista, espelho, lado_luz, obj); c.restore()
    H.desenhar_mao = desenhar_mao
    A, G = _amarrar(H, "heitor_forte")
    r = SimpleNamespace(nome="Heitor", H=H, A=A, G=G, altura_H=4.0, esp={"nome": "Heitor"})
    _CACHE["heitor_forte"] = r
    return r


# ====================================================================== cabelos novos
def _cabelo_crespo_alto(H, vista, hy, rw):
    """Jubileu: crespo com volume no alto (cachos marcados no contorno)."""
    sh = {"frente": 0.0, "tres_quartos": 0.12, "perfil": 0.26, "costas": 0.0}[vista]
    if vista == "frente":
        borda = [(-0.66, hy + 0.04), (-0.5, hy + 0.0), (-0.45, hy - 0.17), (-0.30, hy - 0.27), (0.0, hy - 0.31),
                 (0.30, hy - 0.27), (0.45, hy - 0.17), (0.5, hy + 0.0), (0.66, hy + 0.04)]
    elif vista == "tres_quartos":
        borda = [(-0.7, hy + 0.14), (-0.51, hy + 0.1), (-0.45, hy - 0.06), (-0.30, hy - 0.1), (-0.24, hy + 0.02),
                 (-0.17, hy - 0.22), (0.12, hy - 0.31), (0.40, hy - 0.24), (0.5, hy - 0.1), (0.7, hy - 0.06)]
    elif vista == "perfil":
        borda = [(-0.72, hy + 0.34), (-0.45, hy + 0.3), (-0.22, hy + 0.1), (-0.17, hy - 0.1), (-0.02, hy - 0.08),
                 (0.04, hy + 0.03), (0.09, hy - 0.19), (0.30, hy - 0.30), (0.47, hy - 0.24), (0.72, hy - 0.22)]
    else:
        borda = [(-0.7, hy + 0.28), (-0.48, hy + 0.18), (-0.2, hy + 0.28), (0.0, hy + 0.31), (0.2, hy + 0.28),
                 (0.48, hy + 0.18), (0.7, hy + 0.28)]
    regiao = RA._fecha_cima(RA._suaviza(borda), borda)
    cx = -0.05 if vista == "perfil" else (0.02 if vista == "tres_quartos" else 0.0)
    forma = H.oval(cx, hy - 0.13, rw * 1.13, 0.6)
    n = 17
    for i in range(n + 1):
        t = math.radians(160 + 220 * i / n)
        x = cx + rw * 1.13 * math.cos(t); y = hy - 0.13 + 0.6 * math.sin(t)
        forma = RA._uniao(forma, H.oval(x, y, 0.085, 0.08))
    return RA._inter(forma, regiao), sh


def _cabelo_espetado(H, vista, hy, rw):
    """Davi: cabelo liso espetado para cima e para a frente (pontas em leque)."""
    sh = {"frente": 0.0, "tres_quartos": 0.12, "perfil": 0.26, "costas": 0.0}[vista]
    p = skia.Path()
    if vista == "frente":
        base_y = hy - 0.12
        pts = [(-0.5, hy + 0.02), (-0.52, hy - 0.2)]
        pontas = [(-0.47, hy - 0.52), (-0.33, hy - 0.42), (-0.24, hy - 0.70), (-0.08, hy - 0.52), (0.04, hy - 0.76),
                  (0.16, hy - 0.54), (0.30, hy - 0.70), (0.38, hy - 0.44), (0.52, hy - 0.52)]
        pts += pontas + [(0.52, hy - 0.2), (0.5, hy + 0.02), (0.42, hy - 0.08),
                         (0.30, hy - 0.2), (0.18, hy - 0.14), (0.06, hy - 0.24), (-0.08, hy - 0.16), (-0.22, hy - 0.24), (-0.36, hy - 0.14), (-0.44, hy - 0.06)]
    elif vista == "tres_quartos":
        pts = [(-0.52, hy + 0.12), (-0.56, hy - 0.2), (-0.48, hy - 0.5), (-0.32, hy - 0.44), (-0.22, hy - 0.72), (-0.04, hy - 0.54),
               (0.1, hy - 0.78), (0.22, hy - 0.54), (0.38, hy - 0.70), (0.44, hy - 0.42), (0.6, hy - 0.46), (0.5, hy - 0.16),
               (0.44, hy - 0.12), (0.32, hy - 0.22), (0.18, hy - 0.15), (0.04, hy - 0.25), (-0.1, hy - 0.16), (-0.22, hy - 0.06),
               (-0.30, hy + 0.04), (-0.40, hy + 0.14)]
    elif vista == "perfil":
        pts = [(-0.48, hy + 0.26), (-0.6, hy - 0.1), (-0.56, hy - 0.42), (-0.42, hy - 0.40), (-0.36, hy - 0.66), (-0.16, hy - 0.54),
               (-0.06, hy - 0.80), (0.10, hy - 0.58), (0.28, hy - 0.72), (0.34, hy - 0.46), (0.62, hy - 0.40), (0.48, hy - 0.2),
               (0.40, hy - 0.16), (0.26, hy - 0.22), (0.14, hy - 0.16), (0.04, hy - 0.08), (-0.10, hy - 0.06), (-0.2, hy + 0.06),
               (-0.30, hy + 0.2), (-0.38, hy + 0.3)]
    else:
        pts = [(-0.5, hy + 0.12), (-0.56, hy - 0.2), (-0.48, hy - 0.52), (-0.32, hy - 0.44), (-0.22, hy - 0.72), (-0.06, hy - 0.52),
               (0.06, hy - 0.76), (0.18, hy - 0.52), (0.32, hy - 0.70), (0.40, hy - 0.44), (0.54, hy - 0.5), (0.56, hy - 0.2),
               (0.5, hy + 0.12), (0.3, hy + 0.3), (0.0, hy + 0.34), (-0.3, hy + 0.3)]
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.close()
    calota = H.oval(-0.02 if vista == "perfil" else 0.0, hy - 0.06, rw * 1.04, 0.52)
    if vista == "frente":
        calota = RA._inter(calota, RA._fecha_cima(RA._suaviza([(-0.6, hy + 0.0), (-0.44, hy - 0.06), (-0.2, hy - 0.2), (0.2, hy - 0.2), (0.44, hy - 0.06), (0.6, hy + 0.0)]),
                                                 [(-0.6, hy + 0.0), (0.6, hy + 0.0)]))
    elif vista == "costas":
        pass
    else:
        calota = RA._inter(calota, p if vista != "costas" else calota)
    forma = RA._uniao(p, calota) if vista in ("costas", "frente") else p
    return forma, sh


def _capacete(H, c, vista, hy, rw, C, glow):
    """Vilão: capacete com o rosto aberto, crista central e duas faixas de luz roxa."""
    escuro = C["camisa"]; esc_s = C["camisa_s"]; luz = glow
    if vista == "frente":
        cap = skia.Path(); cap.moveTo(-0.56, hy + 0.30)
        cap.cubicTo(-0.70, hy - 0.84, 0.70, hy - 0.84, 0.56, hy + 0.30)
        cap.quadTo(0.50, hy + 0.36, 0.42, hy + 0.30); cap.lineTo(0.42, hy - 0.04); cap.cubicTo(0.30, hy - 0.24, -0.30, hy - 0.24, -0.42, hy - 0.04)
        cap.lineTo(-0.42, hy + 0.30); cap.quadTo(-0.50, hy + 0.36, -0.56, hy + 0.30); cap.close()
    elif vista == "tres_quartos":
        cap = skia.Path(); cap.moveTo(-0.6, hy + 0.36)
        cap.cubicTo(-0.74, hy - 0.84, 0.66, hy - 0.86, 0.56, hy + 0.2)
        cap.lineTo(0.48, hy + 0.2); cap.lineTo(0.44, hy - 0.06); cap.cubicTo(0.30, hy - 0.22, -0.18, hy - 0.22, -0.26, hy - 0.04)
        cap.lineTo(-0.30, hy + 0.36); cap.close()
    elif vista == "perfil":
        cap = skia.Path(); cap.moveTo(-0.56, hy + 0.42)
        cap.cubicTo(-0.74, hy - 0.84, 0.44, hy - 0.90, 0.52, hy - 0.08)
        cap.lineTo(0.30, hy - 0.10); cap.cubicTo(0.20, hy - 0.06, 0.04, hy + 0.02, -0.04, hy + 0.42); cap.close()
    else:
        cap = H.oval(0, hy - 0.04, rw * 1.18, 0.6)
    H.preenche(c, cap, escuro, esc_s, 1, 0.35)
    c.save(); c.clipPath(cap, doAntiAlias=True)
    sh = {"frente": 0.0, "tres_quartos": 0.12, "perfil": 0.3, "costas": 0.0}[vista]
    crista = H.rrect(sh - 0.05, hy - 0.66, sh + 0.05, hy - 0.18, 0.04)
    c.drawPath(crista, H.tinta(esc_s))
    for k, yy in enumerate((hy - 0.34, hy - 0.26)):
        pth = skia.Path(); pth.moveTo(-0.62, yy + 0.1); pth.quadTo(sh, yy - 0.06, 0.62, yy + 0.1)
        g = H.traco(luz, 0.022 if k == 0 else 0.012); c.drawPath(pth, g)
    br = skia.Path(); br.moveTo(-0.34 + sh * 0.5, hy - 0.46); br.quadTo(-0.1 + sh * 0.5, hy - 0.56, 0.1 + sh * 0.5, hy - 0.5)
    pb = H.traco(0xFFFFFFFF, 0.04); pb.setAlphaf(0.18); c.drawPath(br, pb)
    c.restore()
    c.drawPath(cap, H.contorno())


CABELOS = {"crespo_alto": _cabelo_crespo_alto, "espetado": _cabelo_espetado}


def _desenhar_cabeca(H, esp, c, vista, e, lado_luz):
    """Cabeça do rig adulto (rosto, olhos, boca) sem cabelo + cabelo/capacete deste módulo."""
    e2 = dict(esp); e2["cabelo"] = "careca"
    RA._desenhar_cabeca(H, e2, c, vista, e, lado_luz)
    hy = -0.58; rw = H.PROP["largura_cabeca"] / 2; C = H.C
    if esp["cabelo"] == "capacete":
        _capacete(H, c, vista, hy, rw, C, _hex(esp["paleta"].get("luz_armadura", "#a86bff")))
        return
    cb, sh = CABELOS[esp["cabelo"]](H, vista, hy, rw)
    c.drawPath(cb, H.tinta(C["cabelo"])); H.sombra(c, cb, C["cabelo_s"], lado_luz, 0.32)
    c.save(); c.clipPath(cb, doAntiAlias=True)
    if esp["cabelo"] == "crespo_alto":
        for i in range(-5, 6):
            for j in range(5):
                x = i * 0.1 + (0.05 if j % 2 else 0); y = hy - 0.66 + j * 0.11
                a = skia.Path(); a.addArc(skia.Rect.MakeXYWH(x - 0.032, y - 0.026, 0.064, 0.052), 200, 220)
                c.drawPath(a, H.traco(C["cabelo_s"], 0.015))
        br = skia.Path(); br.moveTo(-0.3 + sh * 0.5, hy - 0.58); br.quadTo(-0.05 + sh * 0.5, hy - 0.68, 0.16 + sh * 0.5, hy - 0.6)
        c.drawPath(br, H.traco(C["cabelo_b"], 0.05))
    else:
        for k in range(6):
            x0 = -0.38 + k * 0.15
            pth = skia.Path(); pth.moveTo(x0, hy - 0.62); pth.quadTo(x0 + 0.03, hy - 0.4, x0 + 0.05, hy - 0.2)
            c.drawPath(pth, H.traco(C["cabelo_s"], 0.016))
        br = skia.Path(); br.moveTo(-0.26 + sh * 0.5, hy - 0.45); br.quadTo(-0.05 + sh * 0.5, hy - 0.56, 0.16 + sh * 0.5, hy - 0.47)
        c.drawPath(br, H.traco(C["cabelo_b"], 0.045))
    c.restore()
    c.drawPath(cb, H.contorno())


# ====================================================================== armadura do vilão
def _armadura_tronco(H, esp, c, vista, lado_luz, espelhado):
    """Peitoral de placas escuras com núcleo de luz roxa e patch bordado "Modo Curioso" no peito (ID-002)."""
    C = H.C; L = esp["larguras_H"]; luz = _hex(esp["paleta"]["luz_armadura"])
    tr = RA._forma_tronco(H, esp, vista); top = H.OMBRO_TRONCO_Y - 0.1
    c.drawPath(tr, H.tinta(C["camisa"]))
    c.save(); c.clipPath(tr, doAntiAlias=True)
    b = tr.getBounds()
    if vista in ("frente", "tres_quartos", "costas"):
        k = 1.0 if vista != "tres_quartos" else 0.84; cx = 0.0 if vista != "tres_quartos" else 0.06
        # placas do abdômen
        for i in range(3):
            y0 = top + 0.78 + i * 0.2
            c.drawPath(H.rrect(cx - 0.28 * k, y0, cx + 0.28 * k, y0 + 0.16, 0.04), H.tinta(C["camisa_s"]))
            c.drawLine(cx, y0 + 0.01, cx, y0 + 0.15, H.traco(C["gola"], 0.012))
        # peitoral (duas placas grandes)
        for s in (-1, 1):
            pl = skia.Path(); x0 = cx + s * 0.03
            pl.moveTo(x0, top + 0.1); pl.lineTo(x0 + s * 0.5 * k, top + 0.14); pl.quadTo(x0 + s * 0.56 * k, top + 0.45, x0 + s * 0.4 * k, top + 0.66)
            pl.lineTo(x0, top + 0.7); pl.close()
            H.preenche(c, pl, C["camisa"], C["camisa_s"], lado_luz, 0.4)
            c.drawPath(pl, H.contorno(0.012))
        if vista != "costas":
            # núcleo de luz roxa (centro do peito) e linhas de energia
            for rr, a in ((0.15, 0.25), (0.1, 0.55), (0.065, 1.0)):
                pnt = H.tinta(luz, a); c.drawCircle(cx, top + 0.48, rr, pnt)
            c.drawCircle(cx, top + 0.48, 0.035, H.tinta(0xFFF4EAFF))
            for s in (-1, 1):
                pth = skia.Path(); pth.moveTo(cx + s * 0.1, top + 0.5); pth.lineTo(cx + s * 0.3 * k, top + 0.62); pth.lineTo(cx + s * 0.32 * k, top + 0.95)
                c.drawPath(pth, H.traco(luz, 0.016))
            # patch bordado "Modo Curioso" (peito esquerdo do personagem: direita da tela, de frente)
            px = cx + 0.30 * k * (-1 if espelhado else 1); py = top + 0.27; pw_ = 0.28 * k
            c.drawPath(H.rrect(px - pw_ / 2, py - 0.065, px + pw_ / 2, py + 0.03, 0.03), H.tinta(0xFF1F2A44))
            c.drawPath(H.rrect(px - pw_ / 2, py - 0.065, px + pw_ / 2, py + 0.03, 0.03), H.traco(0xFF3A4566, 0.008))
            H._estampa(c, px, py, pw_ * 0.86, curva=0.0, perspectiva=0.0 if vista == "frente" else 0.18, espelhado=espelhado)
        else:
            c.drawLine(0.0, top + 0.1, 0.0, top + 1.3, H.traco(C["gola"], 0.02))
    else:   # perfil
        c.drawPath(H.rrect(-0.05, top + 0.2, b.right(), top + 0.7, 0.05), H.tinta(C["camisa_s"]))
        c.drawCircle(b.right() - 0.06, top + 0.48, 0.05, H.tinta(luz, 0.8))
    c.drawLine(b.left(), -0.06, b.right(), -0.06, H.traco(luz, 0.014))   # cinto de energia
    c.restore()
    H.sombra(c, tr, C["camisa_s"], lado_luz, 0.22)
    c.drawPath(tr, H.contorno())
    # gola alta da armadura
    OY = H.OMBRO_TRONCO_Y
    if vista != "perfil":
        g = H.rrect(-0.2, OY - 0.2, 0.2, OY - 0.02, 0.06); H.preenche(c, g, C["camisa_s"], C["gola"], lado_luz, 0.3)
    else:
        g = H.rrect(-0.14, OY - 0.2, 0.18, OY - 0.02, 0.06); H.preenche(c, g, C["camisa_s"], C["gola"], lado_luz, 0.3)


def _ombreira(H, esp, c, lado_luz, distante=False):
    C = H.C; luz = _hex(esp["paleta"]["luz_armadura"])
    o = skia.Path(); r = 0.24
    o.moveTo(-r, 0.22); o.lineTo(-r, 0.02); o.cubicTo(-r, -0.1, -0.1, -0.15, 0.0, -0.15); o.cubicTo(0.1, -0.15, r, -0.1, r, 0.02)
    o.lineTo(r, 0.22); o.quadTo(0, 0.27, -r, 0.22); o.close()
    H.preenche(c, o, C["camisa_s"] if distante else C["camisa"], C["camisa_s"], lado_luz, 0.35)
    c.drawLine(-r + 0.03, 0.17, r - 0.03, 0.17, H.traco(luz, 0.014))


def _vilao(P):
    H = P.H; esp = P.esp; C = H.C
    H.desenhar_tronco = lambda c, vista, ll, esp_: _armadura_tronco(H, esp, c, vista, ll, esp_)
    H.desenhar_manga = lambda c, ll, dist=False: _ombreira(H, esp, c, ll, dist)
    luva = _hex(esp["paleta"]["luva"]); luva_s = _hex(esp["paleta"]["luva_s"])
    _mao = H.desenhar_mao

    def desenhar_mao(c, dedos, vista="dorso", espelho=False, lado_luz=1, objeto=None):   # manoplas escuras
        pele, pele_s = H.C["pele"], H.C["pele_s"]
        H.C["pele"], H.C["pele_s"] = luva, luva_s
        try:
            _mao(c, dedos, vista, espelho, lado_luz, objeto)
        finally:
            H.C["pele"], H.C["pele_s"] = pele, pele_s
    H.desenhar_mao = desenhar_mao
    _barra = H.desenhar_barra

    def bota(c, lado_luz, distante=False):   # cano da bota no lugar da barra da calça
        L = H.OSS["canela"]; b = H.rrect(-0.2, L - 0.3, 0.2, L - 0.01, 0.05)
        H.preenche(c, b, C["tenis"], C["tenis_s"], lado_luz, 0.3)
        c.drawLine(-0.18, L - 0.24, 0.18, L - 0.24, H.traco(_hex(esp["paleta"]["luz_armadura"]), 0.012))
    H.desenhar_barra = bota
    H.EXPRESSOES.update({
        "sorriso_mau": H._expr(palp_sup=0.42, sobr=(-0.08, 0.05, 0.02), boca="meio_sorriso", sorriso=0.9, assimetria=0.9, largura=1.1),
        "ameaca": H._expr(palp_sup=0.3, sobr=(-0.09, 0.04, 0.0), boca="sorriso_aberto", abertura=0.35, sorriso=0.7, largura=1.1, dentes=True),
    })


def carregar(nome):
    if nome in _CACHE:
        return _CACHE[nome]
    if nome == "heitor_forte":
        return heitor_forte()
    esp = RA.ESPECS[nome]
    P = RA.carregar(nome)
    H = P.H
    if esp.get("cabelo") in CABELOS or esp.get("cabelo") == "capacete":
        H.desenhar_cabeca = lambda c, vista, e, ll: _desenhar_cabeca(H, esp, c, vista, e, ll)
    if esp.get("crianca"):
        # as formas dos membros vêm de esp["larguras_H"] (rig adulto); aqui só alargamos manga e barra para casar com o membro forte
        F = dict(FORTE, **esp.get("manga_barra", {}))
        r = F["manga_r"]; Cc = H.C

        def desenhar_manga(c, lado_luz, distante=False, H=H):
            w = r - 0.01
            mr = skia.Path(); mr.moveTo(-w, 0.27); mr.lineTo(-r, 0.04)
            mr.cubicTo(-r, -0.03, -0.09, -0.075, 0.0, -0.075); mr.cubicTo(0.09, -0.075, r, -0.03, r, 0.04)
            mr.lineTo(w, 0.27); mr.quadTo(0.0, 0.285, -w, 0.27); mr.close()
            cam, cam_s = (Cc["camisa_s"], Cc["camisa_s"]) if distante else (Cc["camisa"], Cc["camisa_s"])
            H.preenche(c, mr, cam, cam_s, lado_luz, 0.3)
            c.drawLine(-w + 0.02, 0.235, w - 0.02, 0.235, H.traco(Cc["gola"], 0.012))
        H.desenhar_manga = desenhar_manga
        b = F["barra"]

        def desenhar_barra(c, lado_luz, distante=False, H=H):
            L = H.OSS["canela"]
            barra = H.rrect(-b, L - 0.17, b, L - 0.02, 0.04)
            H.preenche(c, barra, Cc["barra"] if not distante else Cc["jeans_s"], Cc["jeans_s"], lado_luz, 0.25)
            c.drawLine(-b + 0.02, L - 0.13, b - 0.02, L - 0.13, H.traco(Cc["jeans_s"], 0.008))
        H.desenhar_barra = desenhar_barra
    if esp.get("roupa") == "armadura":
        _vilao(P)
    _CACHE[nome] = P
    return P
