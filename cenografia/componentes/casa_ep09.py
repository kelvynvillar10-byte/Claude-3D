"""Cenografia — kit da CASA do EP09 ("E se você acordasse sabendo quantos dias ainda tem de vida?"), escala humana (Lucas 1,75 m).

Peças (tudo em metros, medidas reais de um apartamento brasileiro):
- azulejos        painéis de azulejo nas paredes do banheiro (até 1,45 m) e piso cerâmico por cima do piso do quarto
- pia_espelho     gabinete com tampo, cuba de apoio, torneira, espelho com moldura, copo de escovas e toalha no aro.
                  O ESPELHO é um vidro claro e brilhante (Cycles reflete o banheiro); o reflexo do Lucas, o número e a
                  mensagem entram no compositor pelos 4 cantos (âncoras): nada de texto 3D
- cortina_box     área do chuveiro com varão e cortina de tecido, chuveiro na parede
- mesa_jantar     mesa de madeira com toalha, 4 cadeiras, pratos, travessas e jarra de suco
- luminaria_pendente  pendente sobre a mesa (luz quente, grupo "artificial")
- relogio_parede  relógio redondo (só ponteiros e marcas, sem números nem marca)
Nada aqui tem texto 3D.
"""
import math
import bpy
from cenografia.nucleo.registro import componente
from cenografia.nucleo import geometria as G, materiais as M, luz as L
from cenografia.nucleo.materiais import lin
from cenografia.componentes.interior import tecido, plastico, _marcar
from cenografia.componentes.sala_ep02 import _bolota

TEXTOS_KIT = []
CROMO = dict(rug=0.12, metal=1.0)


@componente("azulejos")
def azulejos(ctx, p, rng, col):
    x0, x1, y0, y1 = p["x0"], p["x1"], p["y0"], p["y1"]; h = p.get("altura", 1.45); e = 0.008
    az = M.azulejo(p.get("cor", "#e8efe9"), tam_m=p.get("tam_m", 0.15))
    objs = [G.caixa("az_y1", (x0, y1 - e, 0.0), (x1, y1, h), az, col),
            G.caixa("az_x0", (x0, y0, 0.0), (x0 + e, y1, h), az, col),
            G.caixa("az_x1", (x1 - e, y0, 0.0), (x1, y1, h), az, col)]
    friso = M.azulejo(p.get("cor_friso", "#3f8f8a"), tam_m=0.05)
    objs += [G.caixa("friso_y1", (x0, y1 - e - 0.004, h - 0.06), (x1, y1, h), friso, col),
             G.caixa("friso_x0", (x0, y0, h - 0.06), (x0 + e + 0.004, y1, h), friso, col),
             G.caixa("friso_x1", (x1 - e - 0.004, y0, h - 0.06), (x1, y1, h), friso, col)]
    objs.append(G.caixa("piso_ceramico", (x0, y0, 0.0), (x1, y1, 0.006), M.azulejo(p.get("cor_piso", "#b9b4ab"), tam_m=0.3), col))
    _marcar(objs, suspenso=True)


@componente("pia_espelho")
def pia_espelho(ctx, p, rng, col):
    """Gabinete de 0,8 m encostado na parede y = y_parede (virado para −y); espelho de 0,64 × 0,8 m acima."""
    x, yp = p["x"], p["y_parede"]; Lg = p.get("largura", 0.8); P = 0.48; A = 0.85
    mad = M.madeira(p.get("cor", "#f1ece2"), escala=2.0, pintada=p.get("pintura", "#f3efe6"))
    branco = M.pintura("#f7f6f2", rug=0.12)
    y0 = yp - P
    objs = [G.caixa("gab_corpo", (x - Lg / 2, y0, 0.12), (x + Lg / 2, yp - 0.01, A - 0.03), mad, col, chanfro=0.005)]
    objs.append(G.caixa("gab_rodape", (x - Lg / 2 + 0.03, y0 + 0.04, 0.0), (x + Lg / 2 - 0.03, yp - 0.03, 0.12), M.pintura("#d9d4c8", rug=0.6), col))
    for i, px in enumerate((x - Lg / 4, x + Lg / 4)):
        objs.append(G.caixa(f"gab_porta_{i}", (px - Lg / 4 + 0.01, y0 - 0.008, 0.15), (px + Lg / 4 - 0.01, y0, A - 0.06), mad, col, chanfro=0.003))
        objs.append(G.caixa(f"gab_pux_{i}", (px + (0.12 if i == 0 else -0.14), y0 - 0.02, 0.58), (px + (0.14 if i == 0 else -0.12), y0 - 0.008, 0.72),
                            M.pintura("#c9c3b8", **CROMO), col))
    objs.append(G.caixa("gab_tampo", (x - Lg / 2 - 0.01, y0 - 0.015, A - 0.03), (x + Lg / 2 + 0.01, yp, A), M.pintura("#e7e2d8", rug=0.2), col, chanfro=0.004))
    # cuba de apoio (oval) e torneira de bica alta na parede
    cuba = G.cilindro("cuba", (x, y0 + 0.24, A), 0.21, 0.13, branco, col, lados=48, raio_topo=0.23, chanfro=0.02)
    for v in cuba.data.vertices:
        v.co.y = (y0 + 0.24) + (v.co.y - (y0 + 0.24)) * 0.72
    objs.append(cuba)
    objs.append(G.cilindro("cuba_fundo", (x, y0 + 0.24, A + 0.03), 0.18, 0.005, M.pintura("#e9e7e1", rug=0.25), col, lados=40))
    objs.append(G.cilindro_eixo("torneira_base", (x, yp, A + 0.28), (x, yp - 0.02, A + 0.28), 0.03, M.pintura("#c9c3b8", **CROMO), col))
    objs.append(G.cilindro_eixo("torneira_bica", (x, yp - 0.02, A + 0.28), (x, yp - 0.2, A + 0.26), 0.012, M.pintura("#c9c3b8", **CROMO), col))
    objs.append(G.cilindro_eixo("torneira_reg", (x + 0.09, yp, A + 0.3), (x + 0.09, yp - 0.05, A + 0.3), 0.018, M.pintura("#c9c3b8", **CROMO), col))
    # copo de escovas, sabonete, plantinha
    objs.append(G.cilindro("copo_escovas", (x - 0.3, yp - 0.12, A), 0.035, 0.1, M.vidro("#cfe3e6", reflexo=0.15), col, lados=24))
    for k, cor in enumerate(("#3f8fd6", "#e2574c")):
        objs.append(G.cilindro_eixo(f"escova_{k}", (x - 0.31 + 0.02 * k, yp - 0.12, A + 0.02), (x - 0.33 + 0.06 * k, yp - 0.13, A + 0.19), 0.006, plastico(cor), col))
    objs.append(G.caixa("sabonete", (x + 0.24, yp - 0.16, A), (x + 0.32, yp - 0.1, A + 0.025), M.pintura("#f0b8c4", rug=0.4), col, chanfro=0.008))
    objs.append(G.cilindro("vasinho", (x + 0.31, yp - 0.3, A), 0.05, 0.08, M.pintura("#d9733f", rug=0.6), col, lados=24, raio_topo=0.06))
    for k in range(6):
        objs.append(G.esfera(f"planta_{k}", (x + 0.31 + rng.uniform(-0.04, 0.04), yp - 0.3 + rng.uniform(-0.04, 0.04), A + 0.12 + rng.uniform(0, 0.08)),
                             0.035, M.folhagem("#4f8a3a"), col, sub=1))
    # espelho: moldura + vidro claro brilhante (reflete o banheiro no Cycles)
    ex0, ex1, ez0, ez1 = x - 0.32, x + 0.32, 1.2, 2.0
    mold = M.madeira(p.get("cor_moldura", "#8a6a4a"), escala=2.0)
    for nome, c0, c1 in [("mold_e", (ex0 - 0.04, yp - 0.03, ez0 - 0.04), (ex0, yp, ez1 + 0.04)), ("mold_d", (ex1, yp - 0.03, ez0 - 0.04), (ex1 + 0.04, yp, ez1 + 0.04)),
                         ("mold_b", (ex0, yp - 0.03, ez0 - 0.04), (ex1, yp, ez0)), ("mold_c", (ex0, yp - 0.03, ez1), (ex1, yp, ez1 + 0.04))]:
        objs.append(G.caixa(nome, c0, c1, mold, col, chanfro=0.004))
    vid = M.pintura(p.get("cor_espelho", "#c9d6da"), rug=0.04, metal=0.85)
    objs.append(G.caixa("espelho", (ex0, yp - 0.02, ez0), (ex1, yp - 0.012, ez1), vid, col))
    # luminária de espelho (arandela) acima
    objs.append(G.caixa("arandela", (x - 0.25, yp - 0.09, 2.1), (x + 0.25, yp - 0.01, 2.15), M.emissor("#fff1d6", 3.0), col, chanfro=0.01))
    objs[-1].lightgroup = "artificial"
    L.luz_ponto("arandela_luz", (x, yp - 0.25, 2.05), p.get("watts", 35.0), "#ffe6c4", "artificial", raio=0.2)
    # toalha no aro, à direita do espelho
    tx = x + p.get("toalha_dx", 0.62)
    objs.append(G.cilindro_eixo("aro_toalha", (tx - 0.1, yp - 0.05, 1.55), (tx + 0.1, yp - 0.05, 1.55), 0.008, M.pintura("#c9c3b8", **CROMO), col))
    t = G.caixa("toalha", (tx - 0.13, yp - 0.07, 1.0), (tx + 0.13, yp - 0.03, 1.56), tecido(p.get("cor_toalha", "#5aa0a8"), 300), col, chanfro=0.015)
    G.deformar_ruido(t, forca=0.01, escala=0.12, semente=3); objs.append(t)
    _marcar(objs, suspenso=True)


@componente("cortina_box")
def cortina_box(ctx, p, rng, col):
    """Box do chuveiro no canto: cortina ao longo de x = x_cortina, de y0 a y1, varão e chuveiro na parede."""
    xc, y0, y1 = p["x_cortina"], p["y0"], p["y1"]; h = p.get("pe_direito", 2.6)
    import bmesh
    bm = bmesh.new(); n = 30; vs = []
    for j in range(2):
        vs.append([bm.verts.new((xc + 0.04 * math.sin(i * math.pi / 2.0), y0 + (y1 - y0) * i / n, (h - 0.3) if j else 0.12)) for i in range(n + 1)])
    for i in range(n):
        bm.faces.new((vs[0][i], vs[0][i + 1], vs[1][i + 1], vs[1][i]))
    o = G._obj("cortina_box", bm, tecido(p.get("cor", "#f2f4f2"), 400, estampa=(p.get("cor_listra", "#7fb8c4"), 6.0)), col, liso=True)
    s = o.modifiers.new("esp", "SOLIDIFY"); s.thickness = 0.004
    objs = [o, G.cilindro_eixo("varao_box", (xc, y0, h - 0.28), (xc, y1, h - 0.28), 0.012, M.pintura("#c9c3b8", **CROMO), col)]
    _marcar(objs, suspenso=True)


@componente("mesa_jantar")
def mesa_jantar(ctx, p, rng, col):
    """Mesa de 1,6 × 0,9 m (tampo a 0,76 m) com toalha, 4 cadeiras (lados x e lado y1), pratos e travessas."""
    x, y = p["x"], p["y"]; Lg, P, A = p.get("largura", 1.6), p.get("profundidade", 0.9), 0.76
    mad = M.madeira(p.get("cor", "#8a5a3b"), escala=2.5)
    objs = [G.caixa("mj_tampo", (x - Lg / 2, y - P / 2, A - 0.035), (x + Lg / 2, y + P / 2, A), mad, col, chanfro=0.006)]
    for i, (sx, sy) in enumerate([(-1, -1), (1, -1), (-1, 1), (1, 1)]):
        objs.append(G.caixa(f"mj_pe_{i}", (x + sx * (Lg / 2 - 0.07) - 0.03, y + sy * (P / 2 - 0.07) - 0.03, 0), (x + sx * (Lg / 2 - 0.07) + 0.03, y + sy * (P / 2 - 0.07) + 0.03, A - 0.035), mad, col))
    toalha = G.caixa("mj_toalha", (x - Lg / 2 + 0.15, y - P / 2 - 0.02, A), (x + Lg / 2 - 0.15, y + P / 2 + 0.02, A + 0.004), tecido(p.get("cor_toalha", "#e9dcc0"), 500), col)
    objs.append(toalha)
    # cadeiras: (x, y, para onde olha em graus) — encosto do lado oposto
    cad = M.madeira(p.get("cor_cadeira", "#6b4a33"), escala=2.5)
    for k, (cx, cy, ang) in enumerate(p.get("cadeiras", [(x - Lg / 2 - 0.2, y, 0), (x + Lg / 2 + 0.2, y, 180), (x - 0.4, y + P / 2 + 0.2, 270), (x + 0.4, y + P / 2 + 0.2, 270)])):
        a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)

        def R(dx, dy):
            return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)
        s = 0.21
        assento = G.caixa(f"cad_{k}_assento", (-s, -s, 0.43), (s, s, 0.47), cad, col, chanfro=0.006)
        assento.location = (cx, cy, 0); assento.rotation_euler.z = a
        enc = G.caixa(f"cad_{k}_encosto", (-s - 0.02, -s, 0.47), (-s + 0.01, s, 0.95), cad, col, chanfro=0.006)
        enc.location = (cx, cy, 0); enc.rotation_euler.z = a
        objs += [assento, enc]
        for j, (dx, dy) in enumerate([(-s + 0.03, -s + 0.03), (s - 0.03, -s + 0.03), (-s + 0.03, s - 0.03), (s - 0.03, s - 0.03)]):
            px, py = R(dx, dy)
            objs.append(G.caixa(f"cad_{k}_pe_{j}", (px - 0.018, py - 0.018, 0), (px + 0.018, py + 0.018, 0.43), cad, col))
    louca = M.pintura("#f4f1ea", rug=0.25)
    for k, (px, py) in enumerate(p.get("pratos", [(x - Lg / 2 + 0.25, y), (x + Lg / 2 - 0.25, y), (x - 0.4, y + P / 2 - 0.2), (x + 0.4, y + P / 2 - 0.2)])):
        objs.append(G.cilindro(f"mj_prato_{k}", (px, py, A + 0.004), 0.13, 0.016, louca, col, lados=40, raio_topo=0.115, chanfro=0.003))
        objs.append(_bolota(f"mj_comida_{k}", (px, py, A + 0.03), 0.06, (1.0, 1.0, 0.35), M.pintura(["#efe6cf", "#7a3f22", "#5c9a3a", "#e0a44a"][k % 4], rug=0.7), col, sub=2))
    objs.append(G.cilindro("mj_travessa", (x - 0.1, y - 0.05, A + 0.004), 0.17, 0.06, M.pintura("#d9733f", rug=0.35), col, lados=40, raio_topo=0.19))
    objs.append(_bolota("mj_assado", (x - 0.1, y - 0.05, A + 0.08), 0.11, (1.3, 1.0, 0.55), M.pintura("#a8582a", rug=0.6), col, sub=2))
    objs.append(G.cilindro("mj_saladeira", (x + 0.3, y + 0.05, A + 0.004), 0.12, 0.08, M.vidro("#dfe8ee", reflexo=0.2), col, lados=32, raio_topo=0.14))
    for k in range(7):
        objs.append(G.esfera(f"mj_folha_{k}", (x + 0.3 + rng.uniform(-0.06, 0.06), y + 0.05 + rng.uniform(-0.06, 0.06), A + 0.08 + rng.uniform(0, 0.03)), 0.04, M.folhagem("#5c9a3a"), col, sub=1))
    objs.append(G.cilindro("mj_jarra", (x + 0.05, y + 0.22, A + 0.004), 0.06, 0.22, M.vidro("#dfe8ee", reflexo=0.2), col, lados=32, raio_topo=0.05))
    objs.append(G.cilindro("mj_suco", (x + 0.05, y + 0.22, A + 0.01), 0.056, 0.16, M.pintura("#f08a24", rug=0.2), col, lados=32, raio_topo=0.05))
    _marcar(objs, suspenso=True)


@componente("luminaria_pendente")
def luminaria_pendente(ctx, p, rng, col):
    x, y, z = p["x"], p["y"], p.get("z_teto", 2.6); zc = p.get("z_cupula", 1.75)
    met = M.pintura(p.get("cor", "#2f5f5a"), rug=0.35, metal=0.4)
    objs = [G.cilindro_eixo("pend_fio", (x, y, z), (x, y, zc + 0.2), 0.004, M.pintura("#1a1a1a", rug=0.5), col),
            G.cilindro("pend_cupula", (x, y, zc), 0.26, 0.2, met, col, lados=48, raio_topo=0.06)]
    s = objs[-1].modifiers.new("esp", "SOLIDIFY"); s.thickness = 0.004
    lamp = G.esfera("pend_lampada", (x, y, zc + 0.03), 0.05, M.emissor("#ffd59a", 6.0), col); lamp.lightgroup = "artificial"; objs.append(lamp)
    L.luz_ponto("pend_luz", (x, y, zc - 0.02), p.get("watts", 140.0), "#ffcf96", "artificial", raio=0.15)
    _marcar(objs, suspenso=True)


@componente("relogio_parede")
def relogio_parede(ctx, p, rng, col):
    """Relógio redondo na parede y = y_parede (virado para −y): aro, mostrador claro, 12 marcas e ponteiros (10h10)."""
    x, yp, z = p["x"], p["y_parede"], p["z"]; r = p.get("raio", 0.17)
    objs = [G.cilindro_eixo("rel_aro", (x, yp, z), (x, yp - 0.04, z), r, M.pintura("#2b2b2e", rug=0.4), col, lados=48),
            G.cilindro_eixo("rel_mostrador", (x, yp - 0.04, z), (x, yp - 0.045, z), r * 0.9, M.pintura("#f4f1ea", rug=0.5), col, lados=48)]
    for k in range(12):
        a = k * math.pi / 6
        cx, cz = x + math.sin(a) * r * 0.78, z + math.cos(a) * r * 0.78
        objs.append(G.caixa(f"rel_marca_{k}", (cx - 0.006, yp - 0.05, cz - 0.012), (cx + 0.006, yp - 0.045, cz + 0.012), M.pintura("#2b2b2e"), col))
    for nome, ang, comp in (("rel_hora", -60, 0.45), ("rel_min", 60, 0.7)):
        a = math.radians(ang)
        objs.append(G.cilindro_eixo(nome, (x, yp - 0.052, z), (x + math.sin(a) * r * comp, yp - 0.052, z + math.cos(a) * r * comp), 0.006, M.pintura("#2b2b2e"), col))
    _marcar(objs, suspenso=True)
