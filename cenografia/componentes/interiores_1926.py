"""Cenografia — INTERIORES de época "Brasil, 1926" (EP11), escala humana.

Peças (metros; chão em z = 0):
- comodo_1926      cômodo com paredes caiadas (ou de tijolo), piso de tábua/tijolo/cimento, barra pintada, vigas no teto,
                   aberturas (janelas de madeira com as folhas abertas para dentro, portas) e a luz do dia entrando por elas
- cama_ferro       cama de ferro com grade na cabeceira e nos pés, colchão de palha (tecido listrado), travesseiro, coberta de chita
- lamparina        lamparina de lata com chama (luz no grupo "artificial")
- lavatorio        lavatório de madeira com bacia e jarro de ágata
- bau, cadeira_1926, mesa_1926, folhinha (calendário de parede com "1926")
- balcao, prateleiras (latas, vidros, garrafas), sacos_graos (arroz, feijão, farinha, milho), balanca, carne_seca, barril
- armario_vidros (farmácia), maca
- bancada (relojoeiro), relogio_pendulo, maquina_tempo (anéis de latão; o brilho fica no grupo "efeito": apagado
  até a cena acender), maquinas_fabrica (teares em fileira, eixo de transmissão e correias)
Textos 3D: só "1926" (folhinha).
"""
import math
import bpy, bmesh
from mathutils import Vector, Matrix
from cenografia.nucleo.registro import componente
from cenografia.nucleo import geometria as G, materiais as M
from cenografia.nucleo.materiais import lin
from cenografia.componentes.interior import tecido

TEXTOS_KIT = ["1926"]


def _s(o):
    o["suspenso"] = True; return o


def _bloco(nome, c, d, mat, col, rz=0.0, rx=0.0, ry=0.0, susp=True):
    """Caixa orientada: centro c, dimensões d, rotação (graus) em x, y e z (nessa ordem)."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    R = Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(ry), 4, "Y") @ Matrix.Rotation(math.radians(rx), 4, "X")
    for v in bm.verts:
        v.co = R @ Vector((v.co.x * d[0], v.co.y * d[1], v.co.z * d[2])) + Vector(c)
    o = G._obj(nome, bm, mat, col)
    if susp:
        o["suspenso"] = True
    return o


def _rot(px, py, cx, cy, rz):
    a = math.radians(rz); dx, dy = px - cx, py - cy
    return cx + dx * math.cos(a) - dy * math.sin(a), cy + dx * math.sin(a) + dy * math.cos(a)


def _toro(nome, c, R, r, mat, col, eixo="y", seg=72, lados=12):
    bm = bmesh.new(); anel = []
    for i in range(seg):
        a = 2 * math.pi * i / seg; linha = []
        for j in range(lados):
            b = 2 * math.pi * j / lados; rr = R + r * math.cos(b); h = r * math.sin(b)
            if eixo == "y":      # anel no plano xz (de frente para quem olha ao longo de y)
                p = (c[0] + rr * math.cos(a), c[1] + h, c[2] + rr * math.sin(a))
            else:
                p = (c[0] + h, c[1] + rr * math.cos(a), c[2] + rr * math.sin(a))
            linha.append(bm.verts.new(p))
        anel.append(linha)
    for i in range(seg):
        for j in range(lados):
            bm.faces.new((anel[i][j], anel[(i + 1) % seg][j], anel[(i + 1) % seg][(j + 1) % lados], anel[i][(j + 1) % lados]))
    o = G._obj(nome, bm, mat, col, liso=True); o["suspenso"] = True
    return o


def caiado(cor="#efe9dc", sujeira=0.45):
    return M.reboco(cor, desgaste=0.55, sujeira=sujeira, detalhe=1.0)


# ====================================================================== cômodo
@componente("comodo_1926")
def comodo_1926(ctx, p, rng, col):
    """Cômodo de x0..x1 × y0..y1, pé-direito h. aberturas: [{"parede": "y0"|"y1"|"x0"|"x1", "a0", "a1", "z0", "z1",
    "tipo": "janela"|"porta"|"vao", "luz": W}] (a0/a1 ao longo da parede)."""
    x0, x1, y0, y1 = p["x0"], p["x1"], p["y0"], p["y1"]; h = p.get("h", 3.0); e = 0.2; nm = p.get("nome", "comodo")
    if p.get("parede") == "tijolo":
        par = M.tijolo(p.get("cor", "#9a4a32"), desgaste=0.6, sujeira=0.7)
    else:
        par = caiado(p.get("cor", "#efe9dc"), p.get("sujeira", 0.45))
    piso = p.get("piso", "tabua")
    if piso == "tabua":
        tons = ["#7a5236", "#6b472e", "#86593a"]; x = x0; i = 0
        while x < x1 - 1e-6:
            xe = min(x1, x + 0.22)
            G.caixa(f"{nm}_tabua_{i}", (x + 0.002, y0, -0.03), (xe - 0.002, y1, 0.0), M.madeira(tons[i % 3], escala=2.5), col)["chao"] = True
            x = xe; i += 1
        G.caixa(f"{nm}_contrapiso", (x0, y0, -0.08), (x1, y1, -0.03), M.concreto("#3a3028"), col)["chao"] = True
    elif piso == "tijolo":
        G.caixa(f"{nm}_piso", (x0, y0, -0.05), (x1, y1, 0.0), M.tijolo("#8a4a34", escala=1.6, desgaste=0.7, sujeira=0.6), col)["chao"] = True
    elif piso == "ladrilho":
        G.caixa(f"{nm}_piso", (x0, y0, -0.05), (x1, y1, 0.0), M.ladrilho_hidraulico("#e8dcc4", "#9a3a2a", "#2f4f5a", tam_m=0.2, desgaste=0.5), col)["chao"] = True
    else:
        G.caixa(f"{nm}_piso", (x0, y0, -0.05), (x1, y1, 0.0), M.concreto("#8f877a", placa_m=(1.0, 1.0), desgaste=0.7, sujeira=0.6), col)["chao"] = True
    ab = p.get("aberturas", [])
    paredes = {"y0": ((x0 - e, x1 + e), lambda a, b, za, zb: ((a, y0 - e, za), (b, y0, zb))),
               "y1": ((x0 - e, x1 + e), lambda a, b, za, zb: ((a, y1, za), (b, y1 + e, zb))),
               "x0": ((y0, y1), lambda a, b, za, zb: ((x0 - e, a, za), (x0, b, zb))),
               "x1": ((y0, y1), lambda a, b, za, zb: ((x1, a, za), (x1 + e, b, zb)))}
    for lado, ((lo, hi), cx) in paredes.items():
        vaos = sorted([a for a in ab if a["parede"] == lado], key=lambda a: a["a0"]); cur = lo; k = 0
        for v in vaos:
            if v["a0"] > cur:
                G.caixa(f"{nm}_par_{lado}_{k}", *cx(cur, v["a0"], 0.0, h), par, col); k += 1
            if v["z0"] > 0:
                G.caixa(f"{nm}_par_{lado}_{k}", *cx(v["a0"], v["a1"], 0.0, v["z0"]), par, col); k += 1
            _s(G.caixa(f"{nm}_par_{lado}_{k}", *cx(v["a0"], v["a1"], v["z1"], h), par, col)); k += 1
            cur = v["a1"]
        if cur < hi:
            G.caixa(f"{nm}_par_{lado}_{k}", *cx(cur, hi, 0.0, h), par, col)
    # barra pintada (rodapé alto) nas paredes internas
    if p.get("barra"):
        bm_ = M.pintura(p["barra"], rug=0.6, desgaste=0.5); hb = p.get("altura_barra", 0.9)
        for lado, c0, c1 in (("y0", (x0, y0, 0), (x1, y0 + 0.008, hb)), ("y1", (x0, y1 - 0.008, 0), (x1, y1, hb)),
                             ("x0", (x0, y0, 0), (x0 + 0.008, y1, hb)), ("x1", (x1 - 0.008, y0, 0), (x1, y1, hb))):
            pecas = [(c0, c1)]
            for v in [a for a in ab if a["parede"] == lado and a["z0"] < hb]:
                nov = []
                for (q0, q1) in pecas:
                    ei = 0 if lado in ("y0", "y1") else 1
                    if v["a1"] <= q0[ei] or v["a0"] >= q1[ei]:
                        nov.append((q0, q1)); continue
                    if v["a0"] > q0[ei]:
                        a1_ = list(q1); a1_[ei] = v["a0"]; nov.append((q0, tuple(a1_)))
                    if v["a1"] < q1[ei]:
                        a0_ = list(q0); a0_[ei] = v["a1"]; nov.append((tuple(a0_), q1))
                pecas = nov
            for j, (q0, q1) in enumerate(pecas):
                _s(G.caixa(f"{nm}_barra_{lado}_{j}", q0, q1, bm_, col))
    # teto: forro de tábuas ou telha vã com vigas
    mad_teto = M.madeira("#6a4a30", escala=2.0)
    _s(G.caixa(f"{nm}_teto", (x0 - e, y0 - e, h), (x1 + e, y1 + e, h + 0.05), M.madeira("#8a6a48", escala=3.0) if p.get("forro", True) else M.telha_ceramica("#8f4a33"), col))
    if p.get("vigas", True):
        n = max(2, int((x1 - x0) / 1.1))
        for k in range(n):
            xx = x0 + (k + 0.5) * (x1 - x0) / n
            _s(G.caixa(f"{nm}_viga_{k}", (xx - 0.07, y0, h - 0.16), (xx + 0.07, y1, h), mad_teto, col))
    # aberturas: caixilhos, folhas abertas para dentro, luz do dia
    madj = M.madeira("#5a3a22", pintada=p.get("cor_janela", "#3e6b4f"))
    for j, v in enumerate(ab):
        lado = v["parede"]; a0, a1, z0, z1 = v["a0"], v["a1"], v["z0"], v["z1"]; w = a1 - a0; ac = (a0 + a1) / 2; zc = (z0 + z1) / 2
        if lado in ("y0", "y1"):
            yy = y0 if lado == "y0" else y1; s_in = 1 if lado == "y0" else -1
            for k, (q0, q1) in enumerate((((a0 - 0.06, yy - 0.06 * s_in, z0), (a0, yy + 0.02 * s_in, z1)), ((a1, yy - 0.06 * s_in, z0), (a1 + 0.06, yy + 0.02 * s_in, z1)),
                                          ((a0 - 0.06, yy - 0.06 * s_in, z1), (a1 + 0.06, yy + 0.02 * s_in, z1 + 0.08)))):
                _s(G.caixa(f"{nm}_caix_{j}_{k}", tuple(min(a, b) for a, b in zip(q0, q1)), tuple(max(a, b) for a, b in zip(q0, q1)), madj, col))
            if v.get("tipo", "janela") != "vao":
                fw = w / 2 if v.get("tipo", "janela") == "janela" else w
                folhas = ((a0, 1), (a1, -1)) if v.get("tipo", "janela") == "janela" else ((a0, 1),)
                for k, (ha, sg) in enumerate(folhas):
                    ang = v.get("abre", 100.0)
                    cxp = ha + sg * fw / 2 * math.cos(math.radians(ang)); cyp = yy + s_in * fw / 2 * math.sin(math.radians(ang))
                    _bloco(f"{nm}_folha_{j}_{k}", (cxp, cyp, zc + (0 if v.get("tipo", "janela") == "janela" else -0.0)), (fw, 0.04, z1 - z0 - 0.02), madj, col,
                           rz=sg * s_in * ang if sg > 0 else -s_in * ang)
            if v.get("tipo", "janela") == "janela":
                _s(G.caixa(f"{nm}_peit_{j}", (a0 - 0.08, min(yy, yy + 0.1 * s_in) - 0.12, z0 - 0.05), (a1 + 0.08, max(yy, yy + 0.1 * s_in) + 0.0, z0), M.madeira("#5a3a22"), col))
            loc = (ac, yy - s_in * 0.25, zc); rot = (math.radians(-90 * s_in), 0, 0)
        else:
            xx = x0 if lado == "x0" else x1; s_in = 1 if lado == "x0" else -1
            for k, (q0, q1) in enumerate((((xx - 0.06 * s_in, a0 - 0.06, z0), (xx + 0.02 * s_in, a0, z1)), ((xx - 0.06 * s_in, a1, z0), (xx + 0.02 * s_in, a1 + 0.06, z1)),
                                          ((xx - 0.06 * s_in, a0 - 0.06, z1), (xx + 0.02 * s_in, a1 + 0.06, z1 + 0.08)))):
                _s(G.caixa(f"{nm}_caix_{j}_{k}", tuple(min(a, b) for a, b in zip(q0, q1)), tuple(max(a, b) for a, b in zip(q0, q1)), madj, col))
            if v.get("tipo", "janela") != "vao":
                fw = w / 2 if v.get("tipo", "janela") == "janela" else w
                folhas = ((a0, 1), (a1, -1)) if v.get("tipo", "janela") == "janela" else ((a0, 1),)
                for k, (ha, sg) in enumerate(folhas):
                    ang = v.get("abre", 100.0)
                    cyp = ha + sg * fw / 2 * math.cos(math.radians(ang)); cxp = xx + s_in * fw / 2 * math.sin(math.radians(ang))
                    _bloco(f"{nm}_folha_{j}_{k}", (cxp, cyp, zc), (0.04, fw, z1 - z0 - 0.02), madj, col, rz=-sg * s_in * ang if sg > 0 else s_in * ang)
            if v.get("tipo", "janela") == "janela":
                _s(G.caixa(f"{nm}_peit_{j}", (min(xx, xx - 0.12 * s_in), a0 - 0.08, z0 - 0.05), (max(xx, xx + 0.1 * s_in), a1 + 0.08, z0), M.madeira("#5a3a22"), col))
            loc = (xx - s_in * 0.25, ac, zc); rot = (0, math.radians(90 * s_in), 0)
        if v.get("luz", 0) > 0:      # luz difusa do céu entrando pelo vão (grupo "ceu")
            L = bpy.data.lights.new(f"{nm}_luzvao_{j}", "AREA"); L.shape = "RECTANGLE"; L.size = w; L.size_y = z1 - z0
            L.energy = v["luz"]; L.color = lin(v.get("cor_luz", "#e6eeff"))[:3]
            o = bpy.data.objects.new(L.name, L); bpy.context.scene.collection.objects.link(o)
            o.location = loc; o.rotation_euler = rot; o.lightgroup = "ceu"
    # preenchimento suave do teto (luz rebatida no cômodo; grupo "ceu" de dia, "artificial" à noite)
    if p.get("luz_teto", 0) > 0:
        L = bpy.data.lights.new(f"{nm}_luzteto", "AREA"); L.shape = "RECTANGLE"; L.size = (x1 - x0) * 0.8; L.size_y = (y1 - y0) * 0.8
        L.energy = p["luz_teto"]; L.color = lin(p.get("cor_teto", "#fff1dc"))[:3]
        o = bpy.data.objects.new(L.name, L); bpy.context.scene.collection.objects.link(o)
        o.location = ((x0 + x1) / 2, (y0 + y1) / 2, h - 0.25); o.lightgroup = p.get("grupo_teto", "ceu")
    # lado de fora: chão de terra e um muro de fundo claro (o que se vê pelos vãos)
    if p.get("fora", True):
        G.caixa(f"{nm}_fora", (x0 - 30, y0 - 30, -0.12), (x1 + 30, y1 + 30, -0.09), M.terra("#9a7a56"), col)["chao"] = True


# ====================================================================== quarto
@componente("cama_ferro")
def cama_ferro(ctx, p, rng, col):
    """Cama de solteiro de ferro (x0..x1 × y0..y1; cabeceira em y1). Topo do colchão em z = 0,58."""
    x0, x1, y0, y1 = p["x0"], p["x1"], p["y0"], p["y1"]
    ferro = M.pintura(p.get("cor", "#2f3a3a"), rug=0.4, metal=0.6, desgaste=0.35); lat = M.pintura("#c9a85a", rug=0.3, metal=0.9)
    zs = 0.38
    for (yy, hh) in ((y1, 1.15), (y0, 0.85)):
        for xx in (x0, x1):
            G.cilindro(f"cama_col_{xx:.1f}_{yy:.1f}", (xx, yy, 0.0), 0.025, hh, ferro, col, lados=10)
            _s(G.esfera(f"cama_pomo_{xx:.1f}_{yy:.1f}", (xx, yy, hh + 0.02), 0.04, lat, col, sub=2))
        for zz in (zs + 0.05, hh - 0.08):
            _s(G.cilindro_eixo(f"cama_trav_{yy:.1f}_{zz:.2f}", (x0, yy, zz), (x1, yy, zz), 0.016, ferro, col, lados=8))
        n = int((x1 - x0) / 0.12)
        for k in range(1, n):
            xx = x0 + k * (x1 - x0) / n
            _s(G.cilindro_eixo(f"cama_barra_{yy:.1f}_{k}", (xx, yy, zs + 0.05), (xx, yy, hh - 0.08), 0.009, ferro, col, lados=6))
    for xx in (x0, x1):
        _s(G.caixa(f"cama_lat_{xx:.1f}", (xx - 0.02, y0, zs - 0.06), (xx + 0.02, y1, zs), ferro, col))
    _s(G.caixa("cama_estrado", (x0 + 0.02, y0 + 0.02, zs - 0.03), (x1 - 0.02, y1 - 0.02, zs), M.madeira("#6b4a2e"), col))
    colch = tecido(p.get("cor_colchao", "#d9cdb0"), 500, estampa=("#5a6f8f", 14.0))
    c = _s(G.caixa("colchao_palha", (x0 + 0.03, y0 + 0.03, zs), (x1 - 0.03, y1 - 0.03, zs + 0.2), colch, col, chanfro=0.06))
    G.deformar_ruido(c, forca=0.012, escala=0.25, semente=3)
    t = _s(G.caixa("cama_travesseiro", (x0 + 0.1, y1 - 0.45, zs + 0.2), (x1 - 0.1, y1 - 0.1, zs + 0.33), tecido("#ece6d6", 700), col))
    sub = t.modifiers.new("sub", "SUBSURF"); sub.levels = 2; sub.render_levels = 2
    if p.get("coberta", True):
        cob = tecido(p.get("cor_coberta", "#a8452f"), 600, estampa=("#e9c64a", 22.0))
        o = _s(G.caixa("cama_coberta", (x0 - 0.02, y0 + 0.02, zs + 0.2), (x1 + 0.02, y0 + (y1 - y0) * 0.45, zs + 0.23), cob, col, chanfro=0.01))
        G.deformar_ruido(o, forca=0.01, escala=0.2, semente=5)
        for s, xx in ((-1, x0 - 0.02), (1, x1 + 0.02)):
            _s(G.caixa(f"cama_coberta_lado{s}", (min(xx, xx + s * 0.015), y0 + 0.02, zs - 0.05), (max(xx, xx + s * 0.015), y0 + (y1 - y0) * 0.45, zs + 0.23), cob, col))


def _lamparina(nome, x, y, z, col, forca=1.0, watts=12.0):
    lata = M.pintura("#8a8a84", rug=0.35, metal=0.85, desgaste=0.5)
    _s(G.cilindro(f"{nome}_corpo", (x, y, z), 0.05, 0.08, lata, col, lados=16, raio_topo=0.035))
    _s(G.cilindro(f"{nome}_bico", (x, y, z + 0.08), 0.008, 0.05, lata, col, lados=8))
    _s(G.cilindro_eixo(f"{nome}_alca", (x + 0.05, y, z + 0.02), (x + 0.08, y, z + 0.07), 0.005, lata, col, lados=6))
    ch = _s(G.esfera(f"{nome}_chama", (x, y, z + 0.155), 0.016, M.emissor("#ffb347", 18.0 * forca), col, sub=2)); ch.lightgroup = "artificial"
    for v in ch.data.vertices:   # chama alongada em torno do próprio centro (ch.scale escalaria em torno da origem do mundo e a chama sairia do pavio)
        v.co.x = x + (v.co.x - x) * 0.7; v.co.y = y + (v.co.y - y) * 0.7; v.co.z = z + 0.155 + (v.co.z - z - 0.155) * 1.8
    L = bpy.data.lights.new(f"{nome}_luz", "POINT"); L.energy = watts; L.shadow_soft_size = 0.02; L.color = lin("#ffa040")[:3]
    o = bpy.data.objects.new(L.name, L); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z + 0.17); o.lightgroup = "artificial"


@componente("lamparina")
def lamparina(ctx, p, rng, col):
    _lamparina(p.get("nome", "lamparina"), p["x"], p["y"], p["z"], col, p.get("forca", 1.0), p.get("watts", 12.0))


@componente("criado_1926")
def criado_1926(ctx, p, rng, col):
    x, y = p["x"], p["y"]; mad = M.madeira("#6b4426", escala=2.0)
    for dx in (-0.2, 0.2):
        for dy in (-0.17, 0.17):
            G.caixa(f"criado_pe_{dx}_{dy}", (x + dx - 0.02, y + dy - 0.02, 0.0), (x + dx + 0.02, y + dy + 0.02, 0.62), mad, col)
    _s(G.caixa("criado_tampo", (x - 0.24, y - 0.21, 0.62), (x + 0.24, y + 0.21, 0.66), mad, col, chanfro=0.004))
    _s(G.caixa("criado_gaveta", (x - 0.2, y - 0.2, 0.48), (x + 0.2, y + 0.17, 0.6), mad, col))
    if p.get("lamparina", True):
        _lamparina("criado_lamp", x - 0.05, y, 0.66, col, p.get("forca", 1.0), p.get("watts", 12.0))
    if p.get("pano", True):
        _s(G.caixa("criado_pano", (x - 0.18, y - 0.16, 0.66), (x + 0.12, y + 0.16, 0.664), tecido("#f1ead8", 500), col))


@componente("lavatorio")
def lavatorio(ctx, p, rng, col):
    """Lavatório de madeira com bacia e jarro de ágata (branco com borda azul)."""
    x, y = p["x"], p["y"]; rz = p.get("rot", 0.0); mad = M.madeira("#6b4426", escala=2.0)
    agata = M.pintura("#eef0ee", rug=0.15); borda = M.pintura("#2f4f8a", rug=0.2)
    for dx in (-0.25, 0.25):
        for dy in (-0.18, 0.18):
            px, py = _rot(x + dx, y + dy, x, y, rz)
            G.caixa(f"lav_pe_{dx}_{dy}", (px - 0.02, py - 0.02, 0.0), (px + 0.02, py + 0.02, 0.78), mad, col)
    _bloco("lav_tampo", (x, y, 0.8), (0.58, 0.44, 0.04), mad, col, rz=rz)
    _bloco("lav_prat", (x, y, 0.2), (0.54, 0.4, 0.025), mad, col, rz=rz)
    _bloco("lav_espaldar", _rot(x, y + 0.2, x, y, rz) + (1.0,), (0.58, 0.03, 0.4), mad, col, rz=rz)
    _s(G.cilindro("lav_bacia", (x, y - 0.02, 0.82), 0.14, 0.09, agata, col, lados=28, raio_topo=0.2))
    _s(G.cilindro("lav_bacia_b", (x, y - 0.02, 0.905), 0.205, 0.012, borda, col, lados=28))
    jx, jy = x + 0.02, y - 0.02
    _s(G.cilindro("lav_jarro", (jx, jy, 0.84), 0.07, 0.16, agata, col, lados=20, raio_topo=0.05))
    _s(G.cilindro("lav_jarro_b", (jx, jy, 1.0), 0.05, 0.06, agata, col, lados=20, raio_topo=0.065))
    _s(G.cilindro("lav_jarro_aro", (jx, jy, 1.055), 0.066, 0.008, borda, col, lados=20))
    _s(G.caixa("lav_toalha", _rot(x + 0.29, y - 0.1, x, y, rz) + (0.5,), _rot(x + 0.3, y + 0.1, x, y, rz) + (0.79,), tecido("#efe7d4", 600, estampa=("#b8402f", 30.0)), col)) \
        if abs(rz) < 1 else None


@componente("bau")
def bau(ctx, p, rng, col):
    x0, y0, x1, y1 = p["x0"], p["y0"], p["x1"], p["y1"]; h = p.get("altura", 0.5)
    mad = M.madeira("#5a3a22", escala=1.8); ferro = M.pintura("#2a2a2a", rug=0.4, metal=0.7)
    G.caixa("bau_corpo", (x0, y0, 0.0), (x1, y1, h), mad, col, chanfro=0.01)
    _s(G.caixa("bau_tampa", (x0 - 0.01, y0 - 0.01, h), (x1 + 0.01, y1 + 0.01, h + 0.08), mad, col, chanfro=0.02))
    alongx = (x1 - x0) > (y1 - y0)
    for t in (0.2, 0.8):
        if alongx:
            xx = x0 + (x1 - x0) * t; _s(G.caixa(f"bau_cinta_{t}", (xx - 0.025, y0 - 0.012, 0.0), (xx + 0.025, y1 + 0.012, h + 0.09), ferro, col))
        else:
            yy = y0 + (y1 - y0) * t; _s(G.caixa(f"bau_cinta_{t}", (x0 - 0.012, yy - 0.025, 0.0), (x1 + 0.012, yy + 0.025, h + 0.09), ferro, col))


@componente("cadeira_1926")
def cadeira_1926(ctx, p, rng, col):
    """Cadeira de madeira com assento de palhinha; encosto do lado +y local, girada por rot (graus)."""
    x, y, rz = p["x"], p["y"], p.get("rot", 0.0); mad = M.madeira(p.get("cor", "#5a3520"), escala=2.0); nm = p.get("nome", "cad")
    for dx in (-0.2, 0.2):
        for dy in (-0.2, 0.2):
            px, py = _rot(x + dx, y + dy, x, y, rz)
            G.caixa(f"{nm}_pe_{dx}_{dy}", (px - 0.018, py - 0.018, 0.0), (px + 0.018, py + 0.018, 0.45 if dy < 0 else 0.98), mad, col)
    _bloco(f"{nm}_assento", (x, y, 0.46), (0.44, 0.44, 0.03), M.palha_trama() if hasattr(M, "palha_trama") else M.pintura("#c9a86a", rug=0.9), col, rz=rz)
    for zz in (0.72, 0.9):
        _bloco(f"{nm}_enc_{zz}", _rot(x, y + 0.2, x, y, rz) + (zz,), (0.42, 0.025, 0.06), mad, col, rz=rz)


@componente("mesa_1926")
def mesa_1926(ctx, p, rng, col):
    x, y = p["x"], p["y"]; w, d, h = p.get("w", 1.0), p.get("d", 0.7), p.get("h", 0.78); mad = M.madeira(p.get("cor", "#6b4426"), escala=2.0)
    for dx in (-w / 2 + 0.05, w / 2 - 0.05):
        for dy in (-d / 2 + 0.05, d / 2 - 0.05):
            G.caixa(f"mesa_pe_{dx:.2f}_{dy:.2f}", (x + dx - 0.03, y + dy - 0.03, 0.0), (x + dx + 0.03, y + dy + 0.03, h - 0.04), mad, col)
    _s(G.caixa("mesa_tampo", (x - w / 2, y - d / 2, h - 0.04), (x + w / 2, y + d / 2, h), mad, col, chanfro=0.005))
    if p.get("toalha"):
        _s(G.caixa("mesa_toalha", (x - w / 2 - 0.02, y - d / 2 - 0.02, h), (x + w / 2 + 0.02, y + d / 2 + 0.02, h + 0.004), tecido(p["toalha"], 500, estampa=("#f4efe2", 12.0)), col))


@componente("folhinha")
def folhinha(ctx, p, rng, col):
    """Folhinha (calendário de parede de papel) na parede y = y_parede (virada para −y) ou x = x_parede (virada para +x)."""
    z = p["z"]; papel = M.pintura("#f1e9d2", rug=0.85); verm = M.pintura("#a8231f", rug=0.6); tinta = M.pintura("#2a2420", rug=0.6)
    if "y_parede" in p:
        x, yp = p["x"], p["y_parede"]
        _s(G.caixa("folhinha_papel", (x - 0.16, yp - 0.006, z - 0.22), (x + 0.16, yp, z + 0.2), papel, col))
        _s(G.caixa("folhinha_topo", (x - 0.17, yp - 0.012, z + 0.14), (x + 0.17, yp, z + 0.22), verm, col))
        G.texto("folhinha_ano", "1926", (x, yp - 0.014, z + 0.18), 0.06, M.pintura("#f4e2a8", rug=0.5), col, rot=(math.radians(90), 0, 0))
        for r in range(4):
            for c in range(7):
                _s(G.caixa(f"folhinha_d_{r}_{c}", (x - 0.13 + c * 0.04, yp - 0.008, z - 0.18 + r * 0.07), (x - 0.11 + c * 0.04, yp - 0.006, z - 0.155 + r * 0.07), tinta, col))
    else:
        y, xp = p["y"], p["x_parede"]
        _s(G.caixa("folhinha_papel", (xp, y - 0.16, z - 0.22), (xp + 0.006, y + 0.16, z + 0.2), papel, col))
        _s(G.caixa("folhinha_topo", (xp, y - 0.17, z + 0.14), (xp + 0.012, y + 0.17, z + 0.22), verm, col))
        G.texto("folhinha_ano", "1926", (xp + 0.014, y, z + 0.18), 0.06, M.pintura("#f4e2a8", rug=0.5), col, rot=(math.radians(90), 0, math.radians(90)))
        for r in range(4):
            for c in range(7):
                _s(G.caixa(f"folhinha_d_{r}_{c}", (xp + 0.006, y + 0.13 - c * 0.04 - 0.02, z - 0.18 + r * 0.07), (xp + 0.008, y + 0.13 - c * 0.04, z - 0.155 + r * 0.07), tinta, col))


@componente("cabide_chapeu")
def cabide_chapeu(ctx, p, rng, col):
    """Prego/cabide na parede y = y_parede com um chapéu de palha pendurado."""
    x, yp, z = p["x"], p["y_parede"], p["z"]
    _s(G.cilindro_eixo("cabide_prego", (x, yp, z), (x, yp - 0.06, z), 0.006, M.pintura("#2a2a2a", metal=0.7), col, lados=6))
    pal = M.pintura("#d9bf7a", rug=0.9)
    _s(G.cilindro_eixo("chapeu_aba", (x, yp - 0.005, z - 0.06), (x, yp - 0.02, z - 0.06), 0.17, pal, col, lados=24))
    _s(G.cilindro_eixo("chapeu_copa", (x, yp - 0.02, z - 0.06), (x, yp - 0.09, z - 0.06), 0.09, pal, col, lados=20))


# ====================================================================== venda
@componente("balcao")
def balcao(ctx, p, rng, col):
    """Balcão de madeira de x0 a x1, frente em y (virada para −y), profundidade prof."""
    x0, x1, y = p["x0"], p["x1"], p["y"]; d = p.get("prof", 0.6); h = p.get("altura", 1.0)
    mad = M.madeira("#6b4426", escala=2.0, pintada=p.get("pintura")); tam = M.madeira("#4a2e1c", escala=3.0)
    G.caixa("balcao_corpo", (x0, y, 0.0), (x1, y + d, h - 0.05), mad, col)
    _s(G.caixa("balcao_tampo", (x0 - 0.04, y - 0.05, h - 0.05), (x1 + 0.04, y + d, h), tam, col, chanfro=0.006))
    n = max(2, int((x1 - x0) / 0.8))
    for k in range(n):
        xa = x0 + k * (x1 - x0) / n + 0.06; xb = x0 + (k + 1) * (x1 - x0) / n - 0.06
        _s(G.caixa(f"balcao_painel_{k}", (xa, y - 0.015, 0.15), (xb, y, h - 0.15), tam, col))


@componente("prateleiras")
def prateleiras(ctx, p, rng, col):
    """Estante de parede (y = y_parede, virada para −y) de x0 a x1, níveis de z0 a z1, cheia de latas, vidros e garrafas."""
    x0, x1, yp = p["x0"], p["x1"], p["y_parede"]; z0, z1 = p.get("z0", 0.4), p.get("z1", 2.4); n = p.get("niveis", 5); d = p.get("prof", 0.35)
    mad = M.madeira("#5a3a22", escala=2.0)
    for s, xx in ((0, x0), (1, x1)):
        G.caixa(f"prat_lado_{s}", (xx - 0.02, yp - d, 0.0), (xx + 0.02, yp, z1 + 0.05), mad, col)
    _s(G.caixa("prat_fundo", (x0, yp - 0.015, 0.0), (x1, yp, z1), mad, col))
    cores_lata = ["#b8402f", "#2f5f8a", "#d8b14a", "#3e6b4f", "#8a8a84", "#a8742a", "#5a2a4a"]
    vid = [M.vidro("#7a8f6a", 0.12), M.vidro("#8a6a3a", 0.12), M.vidro("#5a7a8a", 0.12)]
    mats = {c: M.pintura(c, rug=0.35, metal=0.5) for c in cores_lata}
    for k in range(n):
        z = z0 + k * (z1 - z0) / (n - 1)
        _s(G.caixa(f"prat_tab_{k}", (x0, yp - d, z - 0.025), (x1, yp, z), mad, col))
        if k == n - 1 and not p.get("cheio_topo", True):
            continue
        x = x0 + 0.06; i = 0
        while x < x1 - 0.1:
            tipo = rng.random(); r = 0.045
            if tipo < 0.5:
                r = rng.uniform(0.04, 0.06); hh = rng.uniform(0.1, 0.18)
                _s(G.cilindro(f"lata_{k}_{i}", (x + r, yp - d / 2, z), r, hh, mats[rng.choice(cores_lata)], col, lados=14))
            elif tipo < 0.8:
                r = rng.uniform(0.05, 0.07); hh = rng.uniform(0.14, 0.22)
                _s(G.cilindro(f"vidro_{k}_{i}", (x + r, yp - d / 2, z), r, hh, rng.choice(vid), col, lados=14))
                _s(G.cilindro(f"tampa_{k}_{i}", (x + r, yp - d / 2, z + hh), r * 0.9, 0.025, mats["#8a8a84"], col, lados=14))
            else:
                r = 0.035; hh = rng.uniform(0.24, 0.3)
                _s(G.cilindro(f"garrafa_{k}_{i}", (x + r, yp - d / 2, z), r, hh * 0.65, rng.choice(vid), col, lados=12))
                _s(G.cilindro(f"gargalo_{k}_{i}", (x + r, yp - d / 2, z + hh * 0.65), r * 0.4, hh * 0.35, rng.choice(vid), col, lados=10, raio_topo=0.012))
            x += 2 * r + rng.uniform(0.01, 0.05); i += 1


GRAOS = {"arroz": "#f1ece0", "feijao": "#3a2418", "farinha": "#ecdcb0", "milho": "#e9b83a", "acucar": "#f4efe6", "cafe": "#3a2414", "sal": "#f7f7f4"}


@componente("sacos_graos")
def sacos_graos(ctx, p, rng, col):
    """Sacos de estopa abertos (borda dobrada) com o grão à mostra e uma concha de lata. lista [[x, y, grao]]."""
    est = M.pintura("#c9b48a", rug=0.95); dob = M.pintura("#b8a37a", rug=0.95); lata = M.pintura("#9a9a94", rug=0.3, metal=0.8)
    for k, (x, y, g) in enumerate(p["lista"]):
        h = p.get("altura", 0.62); r = p.get("raio", 0.26)
        s = G.cilindro(f"saco_{k}", (x, y, 0.0), r * 0.92, h, est, col, lados=18, raio_topo=r)
        G.deformar_ruido(s, forca=0.02, escala=0.2, semente=k)
        _s(G.cilindro(f"saco_dobra_{k}", (x, y, h - 0.07), r + 0.03, 0.1, dob, col, lados=18))
        gr = _s(G.esfera(f"saco_grao_{k}", (x, y, h + 0.02), r * 0.97, M.pintura(GRAOS[g], rug=0.9), col, sub=2))
        for v in gr.data.vertices:   # achata em torno do próprio centro (gr.scale achataria em torno da origem do mundo)
            v.co.z = h + 0.02 + (v.co.z - h - 0.02) * 0.42
        if k % 2 == 0:
            _s(G.cilindro_eixo(f"concha_{k}", (x + 0.05, y - 0.03, h + 0.04), (x + 0.2, y - 0.1, h + 0.12), 0.035, lata, col, lados=10))


@componente("balanca")
def balanca(ctx, p, rng, col):
    """Balança de pratos sobre o balcão (ferro e latão)."""
    x, y, z = p["x"], p["y"], p["z"]; ferro = M.pintura("#2a3a34", rug=0.4, metal=0.6); lat = M.pintura("#c9a85a", rug=0.25, metal=0.9)
    _s(G.caixa("bal_base", (x - 0.22, y - 0.1, z), (x + 0.22, y + 0.1, z + 0.08), ferro, col, chanfro=0.01))
    _s(G.cilindro("bal_coluna", (x, y, z + 0.08), 0.02, 0.22, ferro, col, lados=8))
    _s(G.cilindro_eixo("bal_braco", (x - 0.2, y, z + 0.3), (x + 0.2, y, z + 0.3), 0.012, lat, col, lados=8))
    for s in (-1, 1):
        _s(G.cilindro(f"bal_prato_{s}", (x + s * 0.2, y, z + 0.1), 0.12, 0.03, lat, col, lados=24, raio_topo=0.14))
        _s(G.cilindro(f"bal_haste_{s}", (x + s * 0.2, y, z + 0.13), 0.008, 0.17, lat, col, lados=6))
    _s(G.cilindro("bal_peso", (x + 0.2, y, z + 0.13), 0.035, 0.05, lat, col, lados=12))


@componente("carne_seca")
def carne_seca(ctx, p, rng, col):
    """Mantas de carne-seca e linguiças penduradas numa vara presa ao teto."""
    x0, x1, y, z = p["x0"], p["x1"], p["y"], p["z"]
    mad = M.madeira("#5a3a22"); carne = M.pintura("#7a2a22", rug=0.7); sal = M.pintura("#e9ddd0", rug=0.9); ling = M.pintura("#8a3a2a", rug=0.5)
    _s(G.cilindro_eixo("cs_vara", (x0, y, z), (x1, y, z), 0.025, mad, col, lados=8))
    n = max(3, int((x1 - x0) / 0.32));
    for k in range(n):
        xx = x0 + (k + 0.5) * (x1 - x0) / n
        if k % 3 == 2:
            for j in range(3):
                _s(G.cilindro(f"ling_{k}_{j}", (xx + (j - 1) * 0.05, y, z - 0.55), 0.022, 0.5, ling, col, lados=8))
        else:
            o = _s(G.caixa(f"cs_manta_{k}", (xx - 0.11, y - 0.02, z - 0.65), (xx + 0.11, y + 0.02, z - 0.04), carne, col))
            G.deformar_ruido(o, forca=0.02, escala=0.1, semente=k)
            _s(G.caixa(f"cs_sal_{k}", (xx - 0.1, y - 0.023, z - 0.5), (xx + 0.1, y - 0.021, z - 0.12), sal, col))


@componente("barril")
def barril(ctx, p, rng, col):
    x, y = p["x"], p["y"]; h = p.get("altura", 0.85); r = p.get("raio", 0.3)
    mad = M.madeira("#7a5232", escala=1.5); ferro = M.pintura("#2a2a2a", rug=0.4, metal=0.7)
    G.cilindro("barril_baixo", (x, y, 0.0), r * 0.88, h / 2, mad, col, lados=20, raio_topo=r)
    _s(G.cilindro("barril_cima", (x, y, h / 2), r, h / 2, mad, col, lados=20, raio_topo=r * 0.88))
    for zz in (0.08, h * 0.35, h * 0.65, h - 0.1):
        rr = r * (0.9 + 0.1 * (1 - abs(zz - h / 2) / (h / 2)))
        _s(G.cilindro(f"barril_aro_{zz:.2f}", (x, y, zz), rr + 0.006, 0.035, ferro, col, lados=20))
    if p.get("conteudo"):
        _s(G.cilindro("barril_cont", (x, y, h - 0.03), r * 0.84, 0.02, M.pintura(GRAOS.get(p["conteudo"], "#f7f7f4"), rug=0.9), col, lados=20))


@componente("lampiao_teto")
def lampiao_teto(ctx, p, rng, col):
    """Lampião a querosene pendurado (corrente) com chama acesa (grupo "artificial")."""
    x, y, z = p["x"], p["y"], p["z"]; zt = p.get("z_teto", z + 0.8)
    ferro = M.pintura("#2a2a2a", rug=0.4, metal=0.7)
    _s(G.cilindro_eixo("lamp_corrente", (x, y, z + 0.3), (x, y, zt), 0.006, ferro, col, lados=6))
    _s(G.cilindro("lamp_base", (x, y, z - 0.05), 0.08, 0.07, M.pintura("#8a7a5a", rug=0.3, metal=0.8), col, lados=16))
    o = _s(G.cilindro("lamp_vidro", (x, y, z + 0.02), 0.06, 0.2, M.emissor("#ffcf8a", 6.0 * p.get("forca", 1.0)), col, lados=16, raio_topo=0.045)); o.lightgroup = "artificial"
    _s(G.cilindro("lamp_chapeu", (x, y, z + 0.22), 0.12, 0.08, ferro, col, lados=16, raio_topo=0.02))
    L = bpy.data.lights.new("lamp_teto_luz", "POINT"); L.energy = p.get("watts", 40.0); L.shadow_soft_size = 0.05; L.color = lin("#ffb060")[:3]
    lo = bpy.data.objects.new(L.name, L); bpy.context.scene.collection.objects.link(lo); lo.location = (x, y, z + 0.1); lo.lightgroup = "artificial"


# ====================================================================== consultório
@componente("armario_vidros")
def armario_vidros(ctx, p, rng, col):
    """Armário de farmácia de madeira com portas de vidro (parede y = y_parede, virado para −y), frascos de remédio."""
    x0, x1, yp = p["x0"], p["x1"], p["y_parede"]; h = p.get("altura", 2.1); d = 0.4
    mad = M.madeira("#4a2e1c", escala=2.0); vid = M.pintura("#eef6f8", rug=0.1)
    G.caixa("arm_corpo_l", (x0, yp - d, 0.0), (x0 + 0.04, yp, h), mad, col); G.caixa("arm_corpo_r", (x1 - 0.04, yp - d, 0.0), (x1, yp, h), mad, col)
    _s(G.caixa("arm_fundo", (x0, yp - 0.02, 0.0), (x1, yp, h), mad, col)); _s(G.caixa("arm_topo", (x0 - 0.04, yp - d - 0.04, h), (x1 + 0.04, yp, h + 0.1), mad, col, chanfro=0.01))
    _s(G.caixa("arm_base", (x0, yp - d, 0.0), (x1, yp, 0.8), mad, col))
    cores = ["#7a5a2a", "#2f5a3a", "#3a4a7a", "#f1ece0", "#8a2a2a"]
    for k in range(4):
        z = 0.85 + k * 0.32
        _s(G.caixa(f"arm_prat_{k}", (x0, yp - d, z - 0.02), (x1, yp, z), mad, col))
        x = x0 + 0.08
        while x < x1 - 0.1:
            r = rng.uniform(0.03, 0.045); hh = rng.uniform(0.1, 0.2)
            _s(G.cilindro(f"frasco_{k}_{x:.2f}", (x + r, yp - d / 2, z), r, hh, M.vidro(rng.choice(cores), 0.15), col, lados=12))
            _s(G.cilindro(f"frasco_t_{k}_{x:.2f}", (x + r, yp - d / 2, z + hh), r * 0.6, 0.03, mad, col, lados=10))
            x += 2 * r + 0.03
    n = max(2, int((x1 - x0) / 0.5))
    for k in range(n):
        xa = x0 + k * (x1 - x0) / n; xb = x0 + (k + 1) * (x1 - x0) / n
        for j, fr in enumerate((0.22, 0.34)):   # vidro sem transmissão esconderia os frascos: só dois reflexos diagonais finos sugerem o vidro
            xm = xa + 0.04 + fr * (xb - xa - 0.08)
            _s(G.cilindro_eixo(f"arm_reflexo_{k}_{j}", (xm, yp - d - 0.005, 0.95), (xm + 0.12, yp - d - 0.005, 1.45), 0.008 + 0.006 * j, vid, col, lados=6))
        for (q0, q1) in (((xa, yp - d - 0.03, 0.8), (xa + 0.04, yp - d, h)), ((xa, yp - d - 0.03, h - 0.06), (xb, yp - d, h)), ((xa, yp - d - 0.03, 0.8), (xb, yp - d, 0.85))):
            _s(G.caixa(f"arm_mold_{k}_{q0[2]:.2f}_{q0[0]:.2f}", q0, q1, mad, col))
        _s(G.caixa(f"arm_gav_{k}", (xa + 0.05, yp - d - 0.01, 0.45), (xb - 0.05, yp - d, 0.72), mad, col))


@componente("maca")
def maca(ctx, p, rng, col):
    """Maca de exame (x0..x1 × y0..y1), estrutura de ferro esmaltado branco, colchonete de couro; topo em z = 0,72."""
    x0, x1, y0, y1 = p["x0"], p["x1"], p["y0"], p["y1"]; z = 0.66
    br = M.pintura("#eceae2", rug=0.3, metal=0.3); couro = M.pintura("#3a2a22", rug=0.45)
    for xx in (x0 + 0.03, x1 - 0.03):
        for yy in (y0 + 0.03, y1 - 0.03):
            G.cilindro(f"maca_pe_{xx:.1f}_{yy:.1f}", (xx, yy, 0.0), 0.02, z, br, col, lados=8)
    _s(G.caixa("maca_quadro", (x0, y0, z - 0.04), (x1, y1, z), br, col))
    _s(G.caixa("maca_colch", (x0 + 0.01, y0 + 0.01, z), (x1 - 0.01, y1 - 0.01, z + 0.06), couro, col, chanfro=0.02))
    _s(G.caixa("maca_lencol", (x0 + 0.02, y0 + 0.4, z + 0.06), (x1 - 0.02, y1 - 0.02, z + 0.065), tecido("#f4f2ea", 600), col))


@componente("diploma")
def diploma(ctx, p, rng, col):
    x, yp, z = p["x"], p["y_parede"], p["z"]
    _s(G.caixa("dipl_mold", (x - 0.24, yp - 0.025, z - 0.18), (x + 0.24, yp, z + 0.18), M.pintura("#8a6a2a", rug=0.3, metal=0.7), col))
    _s(G.caixa("dipl_papel", (x - 0.2, yp - 0.03, z - 0.14), (x + 0.2, yp - 0.025, z + 0.14), M.pintura("#f1e6c8", rug=0.8), col))


# ====================================================================== oficina do relojoeiro
@componente("bancada")
def bancada(ctx, p, rng, col):
    """Bancada de relojoeiro (parede y = y_parede, virada para −y): tampo, gavetinhas, lupa com braço, peças miúdas."""
    x0, x1, yp = p["x0"], p["x1"], p["y_parede"]; d = 0.6; h = 0.95
    mad = M.madeira("#5a3a22", escala=2.0); lat = M.pintura("#c9a85a", rug=0.25, metal=0.9); ferro = M.pintura("#2a2a2a", rug=0.4, metal=0.7)
    G.caixa("banc_corpo", (x0, yp - d, 0.0), (x1, yp, h - 0.05), mad, col)
    _s(G.caixa("banc_tampo", (x0 - 0.03, yp - d - 0.04, h - 0.05), (x1 + 0.03, yp, h), M.madeira("#3a2414", escala=3.0), col))
    for k in range(int((x1 - x0) / 0.25)):
        for j in range(3):
            _s(G.caixa(f"banc_gav_{k}_{j}", (x0 + k * 0.25 + 0.02, yp - d - 0.008, 0.25 + j * 0.2), (x0 + (k + 1) * 0.25 - 0.02, yp - d, 0.42 + j * 0.2), M.madeira("#6b4426"), col))
    xm = (x0 + x1) / 2
    _s(G.cilindro("lupa_base", (xm + 0.4, yp - 0.15, h), 0.07, 0.03, ferro, col, lados=16))
    _s(G.cilindro_eixo("lupa_braco", (xm + 0.4, yp - 0.15, h + 0.03), (xm + 0.2, yp - 0.35, h + 0.35), 0.01, lat, col, lados=8))
    _s(G.cilindro_eixo("lupa_aro", (xm + 0.2, yp - 0.37, h + 0.36), (xm + 0.2, yp - 0.39, h + 0.33), 0.07, lat, col, lados=24))
    for k in range(9):
        _s(G.cilindro(f"peca_{k}", (xm - 0.3 + rng.uniform(-0.3, 0.4), yp - rng.uniform(0.2, 0.45), h), rng.uniform(0.01, 0.03), 0.006, lat, col, lados=12))
    for k in range(3):   # relógios de bolso abertos
        cx = xm - 0.5 + k * 0.18
        _s(G.cilindro(f"bolso_{k}", (cx, yp - 0.3, h), 0.035, 0.012, lat, col, lados=20))
        _s(G.cilindro(f"bolso_m_{k}", (cx, yp - 0.3, h + 0.012), 0.03, 0.002, M.pintura("#f4f1ea", rug=0.4), col, lados=20))
    _lamparina("banc_lamp", x1 - 0.25, yp - 0.2, h, col, 1.0, p.get("watts", 15.0))


@componente("relogio_pendulo")
def relogio_pendulo(ctx, p, rng, col):
    """Relógio de pêndulo de pé (caixa alta de madeira), encostado na parede y = y_parede, virado para −y."""
    x, yp = p["x"], p["y_parede"]; mad = M.madeira("#4a2a1a", escala=2.0); lat = M.pintura("#c9a85a", rug=0.25, metal=0.9)
    G.caixa("rp_base", (x - 0.28, yp - 0.3, 0.0), (x + 0.28, yp, 0.4), mad, col)
    _s(G.caixa("rp_caixa", (x - 0.22, yp - 0.26, 0.4), (x + 0.22, yp, 1.6), mad, col))
    _s(G.caixa("rp_vidro", (x - 0.15, yp - 0.265, 0.55), (x + 0.15, yp - 0.26, 1.5), M.vidro("#2a2a2a", 0.15), col))
    _s(G.cilindro_eixo("rp_haste", (x, yp - 0.2, 1.48), (x + 0.04, yp - 0.2, 0.85), 0.006, lat, col, lados=6))
    _s(G.cilindro_eixo("rp_disco", (x + 0.045, yp - 0.21, 0.82), (x + 0.045, yp - 0.19, 0.82), 0.07, lat, col, lados=20))
    _s(G.caixa("rp_cabeca", (x - 0.28, yp - 0.3, 1.6), (x + 0.28, yp, 2.15), mad, col))
    _s(G.cilindro_eixo("rp_most", (x, yp - 0.3, 1.87), (x, yp - 0.305, 1.87), 0.2, M.pintura("#f1ead8", rug=0.5), col, lados=40))
    _s(G.cilindro_eixo("rp_aro", (x, yp - 0.305, 1.87), (x, yp - 0.31, 1.87), 0.21, lat, col, lados=40))
    for k in range(12):
        a = k * math.pi / 6; cx, cz = x + math.sin(a) * 0.16, 1.87 + math.cos(a) * 0.16
        _s(G.caixa(f"rp_marca_{k}", (cx - 0.006, yp - 0.312, cz - 0.014), (cx + 0.006, yp - 0.308, cz + 0.014), M.pintura("#2b2b2e"), col))
    for nome, ang, comp in (("rp_hora", 120, 0.09), ("rp_min", 0, 0.14)):
        a = math.radians(ang); _s(G.cilindro_eixo(nome, (x, yp - 0.315, 1.87), (x + math.sin(a) * comp, yp - 0.315, 1.87 + math.cos(a) * comp), 0.005, M.pintura("#2b2b2e"), col))
    _s(G.caixa("rp_topo", (x - 0.32, yp - 0.34, 2.15), (x + 0.32, yp, 2.25), mad, col))


@componente("maquina_tempo")
def maquina_tempo(ctx, p, rng, col):
    """A máquina do tempo do relojoeiro: dois anéis de latão de pé (de frente para −y) sobre um estrado com degraus,
    engrenagens, mostradores e alavanca. Os filetes de luz e o miolo ficam no grupo "efeito" (apagados até a cena acender)."""
    x, y = p["x"], p["y"]; R = p.get("raio", 1.15); zc = 0.3 + R + 0.15
    lat = M.pintura("#c9a04a", rug=0.22, metal=0.95); cobre = M.pintura("#b8703a", rug=0.3, metal=0.9); ferro = M.pintura("#2a2a2c", rug=0.4, metal=0.7)
    mad = M.madeira("#4a2a1a", escala=2.0)
    G.caixa("mq_estrado", (x - R - 0.5, y - 0.7, 0.0), (x + R + 0.5, y + 0.7, 0.3), mad, col)
    _s(G.caixa("mq_degrau", (x - 0.6, y - 1.05, 0.0), (x + 0.6, y - 0.7, 0.15), mad, col))
    _toro("mq_anel_ext", (x, y, zc), R, 0.09, lat, col)
    _toro("mq_anel_int", (x, y + 0.05, zc), R * 0.82, 0.05, cobre, col)
    for s in (-1, 1):   # suportes
        _s(G.cilindro_eixo(f"mq_sup_{s}", (x + s * (R + 0.25), y, 0.3), (x + s * R * 0.9, y, zc - 0.35), 0.07, ferro, col, lados=10))
    for k in range(10):   # engrenagens no anel (dentes = caixinhas)
        a = 2 * math.pi * k / 10
        px, pz = x + R * math.cos(a), zc + R * math.sin(a)
        _s(G.cilindro_eixo(f"mq_eng_{k}", (px, y - 0.12, pz), (px, y - 0.04, pz), 0.11 if k % 2 else 0.07, lat if k % 3 else cobre, col, lados=12))
    efe = M.emissor("#7fe7ff", 6.0)
    o = _toro("mq_filete", (x, y - 0.1, zc), R * 0.91, 0.018, efe, col); o.lightgroup = "efeito"
    o = _toro("mq_filete2", (x, y - 0.08, zc), R * 0.74, 0.014, efe, col); o.lightgroup = "efeito"
    # painel lateral com mostradores e alavanca
    px = x + R + 0.75
    G.caixa("mq_painel", (px - 0.25, y - 0.25, 0.0), (px + 0.25, y + 0.25, 1.15), mad, col)
    for k, zz in enumerate((0.75, 0.98)):
        _s(G.cilindro_eixo(f"mq_most_{k}", (px - 0.1, y - 0.26, zz), (px - 0.1, y - 0.28, zz), 0.07, M.pintura("#f1ead8", rug=0.4), col, lados=24))
        _s(G.cilindro_eixo(f"mq_most_a_{k}", (px - 0.1, y - 0.28, zz), (px - 0.1, y - 0.29, zz), 0.075, lat, col, lados=24))
    _s(G.cilindro_eixo("mq_alavanca", (px + 0.1, y - 0.26, 0.85), (px + 0.1, y - 0.5, 1.3), 0.018, lat, col, lados=8))
    _s(G.esfera("mq_pomo", (px + 0.1, y - 0.5, 1.32), 0.045, M.pintura("#7a1f22", rug=0.3), col, sub=2))
    lz = _s(G.esfera("mq_luz_p", (px + 0.12, y - 0.26, 0.55), 0.03, M.emissor("#ff5a3a", 8.0), col, sub=1)); lz.lightgroup = "efeito"
    L = bpy.data.lights.new("mq_brilho", "POINT"); L.energy = p.get("watts", 120.0); L.shadow_soft_size = 0.5; L.color = lin("#7fe7ff")[:3]
    lo = bpy.data.objects.new(L.name, L); bpy.context.scene.collection.objects.link(lo); lo.location = (x, y - 0.3, zc); lo.lightgroup = "efeito"


# ====================================================================== fábrica
@componente("maquinas_fabrica")
def maquinas_fabrica(ctx, p, rng, col):
    """Fileiras de teares mecânicos ao longo de y (x de cada fileira em 'fileiras'), eixo de transmissão no alto com
    polias e correias descendo até cada máquina."""
    y0, y1 = p["y0"], p["y1"]; passo = p.get("passo", 2.6); zt = p.get("z_eixo", 4.2)
    ferro = M.pintura("#3a4a44", rug=0.45, metal=0.6, desgaste=0.4); mad = M.madeira("#6b4426", escala=2.0)
    aco = M.pintura("#8a8a84", rug=0.3, metal=0.9); couro = M.pintura("#3a2418", rug=0.6); fio = tecido("#f1ece0", 400)
    for fi, xf in enumerate(p["fileiras"]):
        _s(G.cilindro_eixo(f"eixo_{fi}", (xf, y0 - 1, zt), (xf, y1 + 1, zt), 0.05, aco, col, lados=12))
        y = y0; k = 0
        while y <= y1:
            nm = f"tear_{fi}_{k}"
            for dx in (-0.55, 0.55):
                for dy in (-0.45, 0.45):
                    G.caixa(f"{nm}_pe_{dx}_{dy}", (xf + dx - 0.05, y + dy - 0.05, 0.0), (xf + dx + 0.05, y + dy + 0.05, 1.3), ferro, col)
            _s(G.caixa(f"{nm}_quadro", (xf - 0.6, y - 0.5, 1.2), (xf + 0.6, y + 0.5, 1.32), ferro, col))
            _s(G.caixa(f"{nm}_mesa", (xf - 0.55, y - 0.4, 0.85), (xf + 0.55, y + 0.4, 0.9), mad, col))
            _s(G.caixa(f"{nm}_pano", (xf - 0.5, y - 0.35, 0.9), (xf + 0.5, y + 0.35, 0.91), fio, col))
            for j, dy in enumerate((-0.38, 0.0, 0.38)):
                _s(G.cilindro_eixo(f"{nm}_rolo_{j}", (xf - 0.58, y + dy, 1.0 + 0.12 * (j % 2)), (xf + 0.58, y + dy, 1.0 + 0.12 * (j % 2)), 0.06, aco if j != 1 else fio, col, lados=14))
            _s(G.cilindro_eixo(f"{nm}_volante", (xf + 0.62, y - 0.2, 1.05), (xf + 0.68, y - 0.2, 1.05), 0.32, ferro, col, lados=20))
            _s(G.cilindro_eixo(f"{nm}_polia", (xf - 0.06, y - 0.2, zt), (xf + 0.06, y - 0.2, zt), 0.2, ferro, col, lados=18))
            _s(G.caixa(f"{nm}_correia", (xf + 0.62, y - 0.24, 1.05), (xf + 0.68, y - 0.16, zt), couro, col))
            y += passo; k += 1
    for k in range(int((y1 - y0) / 6) + 1):   # suportes do eixo (tesouras de ferro do telhado)
        yy = y0 + k * 6
        _s(G.cilindro_eixo(f"tirante_{k}", (p["fileiras"][0] - 1.5, yy, zt + 0.15), (p["fileiras"][-1] + 1.5, yy, zt + 0.15), 0.06, ferro, col, lados=8))
