"""Cenografia — kit do EP13 ("E se o Brasil ficasse 30 dias sem água?"), escala humana (Caio 1,73 m). PROPOSTA.

Peças (metros, medidas reais; nada de marca de terceiros):
- vaso_sanitario   vaso de louça com caixa acoplada e botão de descarga no alto da caixa
- chuveiro         chuveiro elétrico branco na parede, com cano e registro
- balde            balde de plástico com alça (e caneca opcional), nível de água de 0 a 1
- bacia            bacia redonda de plástico, nível de água de 0 a 1
- garrafas_pet     fileira de garrafas PET (cheias ou vazias), sem rótulo de marca
- galao            galão de 20 L com alça
- supermercado     o salão: piso vinílico, paredes, teto com luminárias fluorescentes, gôndolas com produtos sem marca;
                   o corredor da água (x ≈ 0) com as prateleiras VAZIAS, só etiquetas e plástico de fardo rasgado;
                   placa suspensa "ÁGUA"; carrinhos; porta automática de vidro na entrada
- caminhao_pipa    caminhão genérico (cabine sem marca), tanque branco com faixa azul e "ÁGUA POTÁVEL", registro e mangueira
- predio_servico   prédio de escola, hospital ou restaurante encaixado num vão da quadra (letreiro "ESCOLA",
                   "HOSPITAL" com a cruz verde, "RESTAURANTE"); avisos de papel e a porta de aço entram em 2D
                   no compositor pelas âncoras
- campo_seco       barro rachado, milharal seco, cerca de arame, açude quase vazio, árvores secas
Textos 3D: só os da lista TEXTOS_KIT (o QA de OCR da placa confere).
"""
import math
import bpy, bmesh
from mathutils import Vector, noise
from cenografia.nucleo.registro import componente
from cenografia.nucleo import geometria as G, materiais as M
from cenografia.nucleo.materiais import lin
from cenografia.componentes.interior import tecido, plastico, _marcar, _grade
from cenografia.componentes.ambientacao import _raiz, _adotar

TEXTOS_KIT = ["ÁGUA", "ÁGUA POTÁVEL", "ESCOLA", "HOSPITAL", "RESTAURANTE"]
CROMO = dict(rug=0.15, metal=1.0)


def _louca():
    return M.pintura("#f6f5f1", rug=0.1, desgaste=0.02)


def _grupo(nome, col, loc, rot_graus=0.0):
    antes = set(col.objects)
    return _raiz(nome, col, loc, math.radians(rot_graus)), antes


def _fim(col, raiz, antes):
    _adotar(col, raiz, antes)
    for o in col.objects:
        if o not in antes:
            o["suspenso"] = True


# ------------------------------------------------------------------ banheiro
@componente("vaso_sanitario")
def vaso_sanitario(ctx, p, rng, col):
    """Vaso encostado na parede: o corpo vai de +y (parede) para −y (frente) no sistema local; rot_graus gira."""
    raiz, antes = _grupo(p.get("nome", "vaso"), col, (p["x"], p["y"], 0.0), p.get("rot_graus", 0.0))
    lo = _louca()
    # pé (afunilado) e bacia oval
    pe = G.cilindro("vaso_pe", (0, -0.28, 0.0), 0.15, 0.3, lo, col, lados=40, raio_topo=0.17, chanfro=0.01)
    for v in pe.data.vertices:
        v.co.y = -0.28 + (v.co.y + 0.28) * 1.35
    bac = G.cilindro("vaso_bacia", (0, -0.34, 0.28), 0.2, 0.12, lo, col, lados=48, raio_topo=0.22, chanfro=0.02)
    for v in bac.data.vertices:
        v.co.y = -0.34 + (v.co.y + 0.34) * 1.28
    agua = G.cilindro("vaso_agua", (0, -0.36, 0.33), 0.12, 0.005, M.pintura("#9fc4c8", rug=0.05), col, lados=32)
    for v in agua.data.vertices:
        v.co.y = -0.36 + (v.co.y + 0.36) * 1.3
    # assento e tampa erguida
    ass = G.cilindro("vaso_assento", (0, -0.36, 0.4), 0.215, 0.025, M.pintura("#f1efe8", rug=0.25), col, lados=48, chanfro=0.008)
    for v in ass.data.vertices:
        v.co.y = -0.36 + (v.co.y + 0.36) * 1.3
    tampa = G.caixa("vaso_tampa", (-0.2, -0.06, 0.42), (0.2, -0.03, 0.86), M.pintura("#f1efe8", rug=0.25), col, chanfro=0.02)
    tampa.rotation_euler = (math.radians(-8), 0, 0)
    # caixa acoplada e botão
    G.caixa("vaso_caixa", (-0.19, -0.18, 0.4), (0.19, 0.0, 0.82), lo, col, chanfro=0.02)
    G.caixa("vaso_caixa_tampa", (-0.2, -0.19, 0.82), (0.2, 0.0, 0.85), lo, col, chanfro=0.01)
    G.cilindro("vaso_botao", (0, -0.095, 0.85), 0.03, 0.012, M.pintura("#d9d7d0", **CROMO), col, lados=32)
    # engate na parede
    G.cilindro_eixo("vaso_engate", (0.12, 0.0, 0.25), (0.12, -0.05, 0.25), 0.012, M.pintura("#c9c3b8", **CROMO), col)
    _fim(col, raiz, antes)


@componente("chuveiro")
def chuveiro(ctx, p, rng, col):
    """Chuveiro elétrico na parede x = x_parede (virado para −x se lado = −1), cano descendo do teto."""
    x, y, z = p["x_parede"], p["y"], p.get("z", 2.05); s = p.get("lado", -1)
    cano = M.pintura("#f2f1ec", rug=0.3)
    objs = [G.cilindro_eixo("chuv_cano", (x, y, z + 0.5), (x, y, z + 0.06), 0.012, cano, col),
            G.cilindro_eixo("chuv_braco", (x, y, z + 0.06), (x + s * 0.28, y, z + 0.02), 0.012, cano, col),
            G.cilindro_eixo("chuv_corpo", (x + s * 0.28, y, z + 0.08), (x + s * 0.28, y, z - 0.06), 0.075, M.pintura("#f7f6f2", rug=0.2), col, lados=32),
            G.cilindro_eixo("chuv_crivo", (x + s * 0.28, y, z - 0.06), (x + s * 0.28, y, z - 0.08), 0.06, M.pintura("#c9c3b8", **CROMO), col, lados=32),
            G.cilindro_eixo("chuv_reg", (x, y, 1.2), (x + s * 0.06, y, 1.2), 0.03, M.pintura("#c9c3b8", **CROMO), col, lados=24),
            G.cilindro_eixo("chuv_reg_cabo", (x + s * 0.06, y - 0.05, 1.2), (x + s * 0.06, y + 0.05, 1.2), 0.008, M.pintura("#c9c3b8", **CROMO), col)]
    _marcar(objs, suspenso=True)


def _torno(nome, c, perfil, mat, col, lados=40):
    """Sólido de revolução em volta do eixo z por (c): perfil [(r, z), …] de fora para dentro (casca aberta, com espessura)."""
    bm = bmesh.new(); aneis = []
    for k in range(lados):
        a = 2 * math.pi * k / lados
        aneis.append([bm.verts.new((c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2] + z)) for r, z in perfil])
    for k in range(lados):
        A, B = aneis[k], aneis[(k + 1) % lados]
        for j in range(len(perfil) - 1):
            bm.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
    return G._obj(nome, bm, mat, col, liso=True)


def _balde_malha(nome, c, r0, r1, h, cor, col, agua=0.0, cor_agua="#8fbfd0"):
    e = 0.006
    perfil = [(0.0, 0.0), (r0, 0.0), (r1, h), (r1 + 0.008, h), (r1 + 0.008, h - 0.014), (r1 - e, h - 0.014), (r0 - e, e), (0.0, e)]
    objs = [_torno(f"{nome}_corpo", c, perfil, plastico(cor), col)]
    if agua > 0:
        za = c[2] + e + (h - 0.03) * agua; ra = (r0 + (r1 - r0) * (za - c[2]) / h) - e
        objs.append(G.cilindro(f"{nome}_agua", (c[0], c[1], za - 0.002), ra * 0.99, 0.002, M.pintura(cor_agua, rug=0.04), col, lados=40))
    return objs


@componente("balde")
def balde(ctx, p, rng, col):
    x, y, z = p["x"], p["y"], p.get("z", 0.0); cor = p.get("cor", "#2f6fb0"); h = p.get("altura", 0.3)
    objs = _balde_malha(p.get("nome", "balde"), (x, y, z), 0.13, 0.16, h, cor, col, p.get("agua", 0.0))
    # alça de arame (arco) caída para um lado
    pts = []
    for i in range(13):
        a = math.pi * i / 12
        pts.append((x + 0.165 * math.cos(a), y + 0.03 * math.sin(a), z + h + 0.1 * math.sin(a)))
    for i in range(12):
        objs.append(G.cilindro_eixo(f"balde_alca_{i}", pts[i], pts[i + 1], 0.004, M.pintura("#9a9ca0", rug=0.3, metal=0.8), col, lados=6))
    if p.get("caneca"):
        cx, cy = x + 0.05, y - 0.02
        objs.append(G.cilindro("caneca", (cx, cy, z + h + 0.002), 0.045, 0.09, plastico(p.get("cor_caneca", "#e2574c")), col, lados=28))
        objs.append(G.cilindro_eixo("caneca_cabo", (cx + 0.045, cy, z + h + 0.07), (cx + 0.11, cy, z + h + 0.05), 0.01, plastico(p.get("cor_caneca", "#e2574c")), col))
    _marcar(objs, suspenso=True)


@componente("bacia")
def bacia(ctx, p, rng, col):
    x, y, z = p["x"], p["y"], p.get("z", 0.0); r = p.get("raio", 0.24)
    objs = _balde_malha(p.get("nome", "bacia"), (x, y, z), r * 0.72, r, p.get("altura", 0.12), p.get("cor", "#e8a33a"), col, p.get("agua", 0.0))
    _marcar(objs, suspenso=True)


@componente("garrafas_pet")
def garrafas_pet(ctx, p, rng, col):
    """Fileira de garrafas PET de 2 L ao longo do eixo x a partir de (x, y, z); cheias (água azulada) ou vazias."""
    x, y, z = p["x"], p["y"], p.get("z", 0.0); n = p.get("n", 6); passo = p.get("passo", 0.12); cheia = p.get("cheia", True)
    pet = M.vidro("#cfe7ee", reflexo=0.05)
    objs = []
    for i in range(n):
        cx = x + i * passo + rng.uniform(-0.01, 0.01); cy = y + rng.uniform(-0.015, 0.015)
        objs.append(G.cilindro(f"pet_{i}", (cx, cy, z), 0.05, 0.24, pet, col, lados=24))
        objs.append(G.cilindro(f"pet_ombro_{i}", (cx, cy, z + 0.24), 0.05, 0.06, pet, col, lados=24, raio_topo=0.016))
        objs.append(G.cilindro(f"pet_tampa_{i}", (cx, cy, z + 0.3), 0.017, 0.02, plastico(rng.choice(["#2f6fb0", "#3f9a52", "#e8e6e0"])), col, lados=16))
        if cheia:
            objs.append(G.cilindro(f"pet_agua_{i}", (cx, cy, z + 0.01), 0.046, 0.24 * rng.uniform(0.7, 0.95), M.pintura("#8fc2d6", rug=0.05), col, lados=20))
    _marcar(objs, suspenso=True)


@componente("galao")
def galao(ctx, p, rng, col):
    x, y, z = p["x"], p["y"], p.get("z", 0.0); cor = p.get("cor", "#3f86c6")
    objs = [G.cilindro("galao", (x, y, z), 0.14, 0.36, plastico(cor), col, lados=32),
            G.cilindro("galao_ombro", (x, y, z + 0.36), 0.14, 0.1, plastico(cor), col, lados=32, raio_topo=0.04),
            G.cilindro("galao_tampa", (x, y, z + 0.46), 0.045, 0.04, plastico("#1e5f9a"), col, lados=20)]
    _marcar(objs, suspenso=True)


# ------------------------------------------------------------------ supermercado
def _produtos(nome, x0, x1, y0, y1, z, alt, rng, col, densidade=0.9):
    """Caixinhas e frascos sem marca numa prateleira (x0..x1 ao longo, y0..y1 profundidade)."""
    cores = ["#d84a3a", "#f2b63a", "#3f86c6", "#58a65c", "#f4efe4", "#8a4fb0", "#e8783a", "#2f9a8f", "#c93f6a"]
    x = x0; i = 0; objs = []
    while x < x1 - 0.06:
        w = rng.uniform(0.07, 0.16)
        if rng.random() < densidade:
            h = alt * rng.uniform(0.55, 0.95); cor = rng.choice(cores)
            if rng.random() < 0.35:
                objs.append(G.cilindro(f"{nome}_f{i}", ((x + x + w) / 2, (y0 + y1) / 2, z), w * 0.42, h, plastico(cor), col, lados=16))
            else:
                objs.append(G.caixa(f"{nome}_c{i}", (x, y0 + 0.02, z), (x + w - 0.01, y1 - 0.02, z + h), plastico(cor, rug=0.5), col))
        x += w; i += 1
    return objs


def _gondola(nome, xc, y0, y1, rng, col, vazio_mx=False, vazio_px=False, prat=5, H=1.9):
    """Gôndola dupla centrada em x = xc (0,9 m de fundo), de y0 a y1. Lados −x e +x com prateleiras."""
    aco = M.pintura("#e9e7e2", rug=0.35, metal=0.3); fundo = M.pintura("#d8d6d0", rug=0.5)
    objs = [G.caixa(f"{nome}_painel", (xc - 0.03, y0, 0.12), (xc + 0.03, y1, H), fundo, col),
            G.caixa(f"{nome}_base", (xc - 0.45, y0, 0.0), (xc + 0.45, y1, 0.12), M.pintura("#3a3d42", rug=0.5), col),
            G.caixa(f"{nome}_ponta0", (xc - 0.45, y0 - 0.03, 0.0), (xc + 0.45, y0, H), aco, col),
            G.caixa(f"{nome}_ponta1", (xc - 0.45, y1, 0.0), (xc + 0.45, y1 + 0.03, H), aco, col)]
    zs = [0.12 + (H - 0.3) * k / (prat - 1) for k in range(prat)]
    for lado, vazio in ((-1, vazio_mx), (1, vazio_px)):
        xa, xb = (xc - 0.45, xc - 0.03) if lado < 0 else (xc + 0.03, xc + 0.45)
        for k, z in enumerate(zs):
            objs.append(G.caixa(f"{nome}_p{lado}_{k}", (xa, y0, z), (xb, y1, z + 0.025), aco, col))
            # canaleta de preço na frente da prateleira (faixa amarela) e etiquetas brancas
            xe = xa if lado < 0 else xb
            objs.append(G.caixa(f"{nome}_can{lado}_{k}", (xe - 0.012, y0, z - 0.035), (xe + 0.012, y1, z + 0.02), M.pintura("#f2c230", rug=0.4), col))
            y = y0 + 0.25
            while y < y1 - 0.2:
                objs.append(G.caixa(f"{nome}_et{lado}_{k}_{int(y * 10)}", (xe - 0.016 * (1 if lado < 0 else -1) - 0.002, y, z - 0.03),
                                    (xe - 0.016 * (1 if lado < 0 else -1) + 0.002, y + 0.07, z + 0.01), M.pintura("#f7f6f1", rug=0.6), col))
                y += rng.uniform(0.45, 0.8)
            if k == prat - 1:
                continue
            alt = zs[k + 1] - z - 0.06
            if not vazio:
                yy = y0 + 0.03
                while yy < y1 - 0.3:
                    seg = rng.uniform(0.5, 1.2)
                    objs += _produtos(f"{nome}_pr{lado}_{k}_{int(yy * 10)}", yy, min(y1 - 0.03, yy + seg), xa, xb, z + 0.025, alt, rng, col)
                    yy += seg
            elif rng.random() < 0.45:
                # plástico de fardo rasgado e uma tampinha esquecida
                yy = rng.uniform(y0 + 0.4, y1 - 0.8)
                bm = bmesh.new(); vs = []
                for i in range(6):
                    for j in range(2):
                        vs.append(bm.verts.new((xa + 0.05 + (xb - xa - 0.1) * j + rng.uniform(-0.03, 0.03), yy + 0.12 * i, z + 0.03 + rng.uniform(0, 0.05))))
                for i in range(5):
                    bm.faces.new((vs[2 * i], vs[2 * i + 1], vs[2 * i + 3], vs[2 * i + 2]))
                o = G._obj(f"{nome}_plast{lado}_{k}", bm, M.vidro("#e6eef0", reflexo=0.15), col, liso=True)
                objs.append(o)
                if rng.random() < 0.5:
                    objs.append(G.cilindro(f"{nome}_tamp{lado}_{k}", ((xa + xb) / 2 + rng.uniform(-0.1, 0.1), yy + 0.9, z + 0.025), 0.016, 0.018,
                                           plastico("#2f6fb0"), col, lados=12))
    return objs


def _carrinho(nome, x, y, rot, col, rng, cheio=0):
    raiz, antes = _grupo(nome, col, (x, y, 0.0), rot)
    aram = M.pintura("#b9bcc2", rug=0.3, metal=0.9); azul = plastico("#c8352d")
    # cesto (paredes em grade fina = caixas finas semitransparentes não; barras)
    for i in range(9):
        yy = -0.4 + 0.1 * i
        G.cilindro_eixo(f"{nome}_bl{i}", (-0.26, yy, 0.45), (-0.26, yy, 0.95), 0.005, aram, col, lados=6)
        G.cilindro_eixo(f"{nome}_br{i}", (0.26, yy, 0.45), (0.26, yy, 0.95), 0.005, aram, col, lados=6)
    for zz in (0.45, 0.62, 0.78, 0.95):
        for xx in (-0.26, 0.26):
            G.cilindro_eixo(f"{nome}_h{xx}_{zz}", (xx, -0.4, zz), (xx, 0.4, zz), 0.006, aram, col, lados=6)
        G.cilindro_eixo(f"{nome}_f{zz}", (-0.26, -0.4, zz), (0.26, -0.4, zz), 0.006, aram, col, lados=6)
        G.cilindro_eixo(f"{nome}_t{zz}", (-0.26, 0.4, zz), (0.26, 0.4, zz), 0.006, aram, col, lados=6)
    G.caixa(f"{nome}_fundo", (-0.26, -0.4, 0.44), (0.26, 0.4, 0.455), aram, col)
    G.cilindro_eixo(f"{nome}_puxador", (-0.27, 0.46, 1.0), (0.27, 0.46, 1.0), 0.016, azul, col)
    for xx in (-0.22, 0.22):
        G.cilindro_eixo(f"{nome}_haste{xx}", (xx, 0.4, 0.95), (xx, 0.46, 1.0), 0.008, aram, col, lados=6)
        for yy in (-0.35, 0.35):
            G.cilindro_eixo(f"{nome}_perna{xx}{yy}", (xx, yy, 0.44), (xx, yy, 0.09), 0.01, aram, col, lados=6)
            G.cilindro_eixo(f"{nome}_roda{xx}{yy}", (xx - 0.02, yy, 0.05), (xx + 0.02, yy, 0.05), 0.05, M.borracha(), col, lados=12)
    for k in range(cheio):       # fardos de garrafa no cesto
        cx = rng.uniform(-0.12, 0.12); cy = -0.25 + 0.17 * (k % 4); cz = 0.46 + 0.16 * (k // 4)
        G.caixa(f"{nome}_fardo{k}", (cx - 0.12, cy - 0.08, cz), (cx + 0.12, cy + 0.08, cz + 0.15), M.vidro("#bcdbe4", reflexo=0.08), col)
    _fim(col, raiz, antes)


@componente("supermercado")
def supermercado(ctx, p, rng, col):
    """Salão de x0..x1, y0..y1 (entrada no y0, porta de vidro no meio). Gôndolas duplas em xs_gondolas, de y_g0 a y_g1.
    O corredor da água fica entre as duas gôndolas centrais: os lados virados para ele ficam vazios."""
    x0, x1, y0, y1 = p.get("x0", -7.0), p.get("x1", 7.0), p.get("y0", 0.0), p.get("y1", 22.0); h = p.get("pe_direito", 3.8)
    piso = M.azulejo(p.get("cor_piso", "#d9d4c7"), tam_m=0.6)
    G.caixa("mer_piso", (x0, y0, -0.05), (x1, y1, 0.0), piso, col)
    par = M.pintura(p.get("cor_parede", "#ece8de"), rug=0.7, desgaste=0.1)
    faixa = M.pintura(p.get("cor_faixa", "#2f7a55"), rug=0.5)
    G.caixa("mer_par_y1", (x0, y1, 0), (x1, y1 + 0.15, h), par, col)
    G.caixa("mer_par_x0", (x0 - 0.15, y0, 0), (x0, y1, h), par, col)
    G.caixa("mer_par_x1", (x1, y0, 0), (x1 + 0.15, y1, h), par, col)
    for nome, c0, c1 in (("mer_fx_y1", (x0, y1 - 0.01, 2.5), (x1, y1, 2.75)), ("mer_fx_x0", (x0, y0, 2.5), (x0 + 0.01, y1, 2.75)),
                         ("mer_fx_x1", (x1 - 0.01, y0, 2.5), (x1, y1, 2.75))):
        G.caixa(nome, c0, c1, faixa, col)
    # fachada de entrada (vidro com a porta automática aberta no meio)
    vd = M.vidro("#9fb7bf", reflexo=0.05)
    G.caixa("mer_ent_esq", (x0, y0 - 0.1, 0), (-1.1, y0, h), par, col)
    G.caixa("mer_ent_dir", (1.1, y0 - 0.1, 0), (x1, y0, h), par, col)
    G.caixa("mer_ent_cima", (-1.1, y0 - 0.1, 2.4), (1.1, y0, h), par, col)
    for k, (a, b) in enumerate(((-2.0, -1.05), (1.05, 2.0))):        # folhas da porta recolhidas nas laterais
        G.caixa(f"mer_folha{k}", (a, y0 + 0.02, 0.0), (b, y0 + 0.05, 2.35), vd, col)
        G.caixa(f"mer_folha_trilho{k}", (a, y0 + 0.0, 2.35), (b, y0 + 0.07, 2.42), M.pintura("#9a9ca0", rug=0.3, metal=0.8), col)
    G.caixa("mer_sensor", (-0.2, y0 + 0.02, 2.42), (0.2, y0 + 0.1, 2.5), M.pintura("#2b2d33", rug=0.4), col)
    # vitrines de vidro dos dois lados da porta
    G.caixa("mer_vit_esq", (-4.5, y0 + 0.02, 0.3), (-1.4, y0 + 0.05, 2.3), vd, col)
    G.caixa("mer_vit_dir", (1.4, y0 + 0.02, 0.3), (4.5, y0 + 0.05, 2.3), vd, col)
    for k, (a_, b_) in enumerate(((-4.5, -1.4), (1.4, 4.5))):        # mureta de alvenaria sob as vitrines
        G.caixa(f"mer_mureta{k}", (a_, y0 - 0.02, 0.0), (b_, y0 + 0.12, 0.3), par, col)
    # teto, forro e calhas fluorescentes (luz no grupo "artificial")
    G.caixa("mer_teto", (x0 - 0.15, y0 - 0.15, h), (x1 + 0.15, y1 + 0.15, h + 0.1), M.pintura("#f3f1ec", rug=0.9), col)
    emis = M.emissor("#f4fbff", p.get("forca_calha", 6.0))
    for xc in p.get("xs_calhas", (-4.2, -1.4, 1.4, 4.2)):
        y = y0 + 2.0
        while y < y1 - 1.0:
            o = G.caixa(f"mer_calha_{xc}_{y:.1f}", (xc - 0.1, y, h - 0.06), (xc + 0.1, y + 1.2, h - 0.01), emis, col); o.lightgroup = "artificial"
            y += 2.4
        L = bpy.data.lights.new(f"mer_luz_{xc}", "AREA"); L.shape = "RECTANGLE"; L.size = 0.5; L.size_y = y1 - y0 - 3
        L.energy = p.get("watts_calha", 900.0); L.color = lin("#eef6ff")[:3]
        lo = bpy.data.objects.new(f"mer_luz_{xc}", L); bpy.context.scene.collection.objects.link(lo)
        lo.location = (xc, (y0 + y1) / 2, h - 0.1); lo.lightgroup = "artificial"
    # gôndolas
    xs = p.get("xs_gondolas", (-4.2, -1.4, 1.4, 4.2)); yg0, yg1 = p.get("y_g0", 4.0), p.get("y_g1", 17.0)
    objs = []
    for i, xc in enumerate(xs):
        objs += _gondola(f"gon{i}", xc, yg0, yg1, rng, col, vazio_mx=(xc > 0 and abs(xc) < 2), vazio_px=(xc < 0 and abs(xc) < 2))
    # geladeiras na parede do fundo, com produtos atrás do vidro
    for i, xa in enumerate(range(int(x0) + 1, int(x1) - 1, 2)):
        G.caixa(f"mer_gel{i}", (xa, y1 - 0.8, 0), (xa + 1.9, y1 - 0.02, 2.2), M.pintura("#dfe2e6", rug=0.3, metal=0.4), col)
        objs += _produtos(f"mer_gel_p{i}a", xa + 0.1, xa + 1.8, y1 - 0.75, y1 - 0.15, 0.9, 0.3, rng, col)
        objs += _produtos(f"mer_gel_p{i}b", xa + 0.1, xa + 1.8, y1 - 0.75, y1 - 0.15, 1.4, 0.3, rng, col)
        G.caixa(f"mer_gel_vid{i}", (xa + 0.05, y1 - 0.82, 0.5), (xa + 1.85, y1 - 0.8, 2.1), M.vidro("#cfe0e8", reflexo=0.04), col)
    # placa suspensa "ÁGUA" sobre o corredor central (as outras placas são só cores, sem texto)
    for k, (xc, yy, cor, txt) in enumerate(((0.0, p.get("y_placa", 7.0), "#2f7ad0", "ÁGUA"), (-2.8, 9.5, "#d8833a", None), (2.8, 11.0, "#58a65c", None))):
        G.caixa(f"mer_placa{k}", (xc - 0.7, yy, 2.75), (xc + 0.7, yy + 0.04, 3.15), M.pintura(cor, rug=0.5), col)
        for s in (-0.6, 0.6):
            G.cilindro_eixo(f"mer_placa{k}_fio{s}", (xc + s, yy + 0.02, 3.15), (xc + s, yy + 0.02, h), 0.004, M.pintura("#555555", rug=0.4), col, lados=6)
        if txt:
            G.texto(f"mer_placa{k}_txt", txt, (xc, yy - 0.004, 2.95), 0.28, M.pintura("#ffffff", rug=0.5), col, rot=(math.radians(90), 0, 0))
            G.texto(f"mer_placa{k}_txt_b", txt, (xc, yy + 0.044, 2.95), 0.28, M.pintura("#ffffff", rug=0.5), col, rot=(math.radians(90), 0, math.radians(180)))
    # carrinhos
    for k, (cx, cy, rot, cheio) in enumerate(p.get("carrinhos", [(-2.8, 3.0, 10, 0), (5.6, 2.2, -20, 0)])):
        _carrinho(f"carr{k}", cx, cy, rot, col, rng, cheio)
    _marcar(objs, suspenso=True)
    # presos no teto ou na parede (faixa, sensor, forro, calhas, placas, vidro da geladeira) e as vitrines sobre a mureta: fora do QA de flutuação
    for o in col.objects:
        if o.name.startswith(("mer_fx_", "mer_sensor", "mer_teto", "mer_calha_", "mer_placa", "mer_gel_vid", "mer_vit_")):
            o["suspenso"] = True


# ------------------------------------------------------------------ caminhão-pipa
@componente("caminhao_pipa")
def caminhao_pipa(ctx, p, rng, col):
    """Caminhão-pipa genérico: frente para +y local; rot_graus gira. Comprimento ~8 m, cabine branca sem marca."""
    raiz, antes = _grupo(p.get("nome", "pipa"), col, (p["x"], p["y"], p.get("z", 0.0)), p.get("rot_graus", 0.0))
    W = 2.4; cab = M.pintura_automotiva(p.get("cor_cabine", "#f0efe9"), metal=0.3, sujeira=0.45); chassi = M.pintura("#1e1f22", rug=0.6)
    G.caixa("pipa_chassi", (-0.45, -3.9, 0.55), (0.45, 3.4, 0.85), chassi, col)
    # cabine (bloco com chanfro) + para-brisa + vidros laterais + grade + faróis + para-choque
    G.caixa("pipa_cab", (-W / 2, 2.0, 0.85), (W / 2, 3.95, 2.9), cab, col, chanfro=0.08)
    G.caixa("pipa_parab", (-W / 2 + 0.12, 3.92, 1.85), (W / 2 - 0.12, 3.99, 2.7), M.vidro("#2a3640", reflexo=0.05), col)
    for s in (-1, 1):
        G.caixa(f"pipa_vlat{s}", (s * W / 2 - 0.03 * s - (0.02 if s > 0 else 0), 2.6, 1.85), (s * W / 2 + (0.02 if s > 0 else 0.0) + (0.0 if s > 0 else 0.03), 3.7, 2.6),
                M.vidro("#2a3640", reflexo=0.05), col)
        G.caixa(f"pipa_farol{s}", (s * 0.85 - 0.18, 3.95, 1.0), (s * 0.85 + 0.18, 4.0, 1.18), M.lente("#f4f2ec") if hasattr(M, "lente") else M.pintura("#f4f2ec"), col)
        G.cilindro_eixo(f"pipa_retrov{s}", (s * W / 2, 3.6, 2.2), (s * (W / 2 + 0.35), 3.65, 2.25), 0.02, chassi, col)
        G.caixa(f"pipa_retro{s}", (s * (W / 2 + 0.3) - 0.06, 3.6, 1.95), (s * (W / 2 + 0.3) + 0.06, 3.7, 2.4), chassi, col)
    G.caixa("pipa_grade", (-0.7, 3.95, 1.2), (0.7, 4.0, 1.7), M.pintura("#2b2d31", rug=0.4, metal=0.5), col)
    G.caixa("pipa_parachoque", (-W / 2, 3.9, 0.55), (W / 2, 4.15, 0.85), chassi, col)
    G.caixa("pipa_degrau", (-W / 2 - 0.05, 2.3, 0.5), (W / 2 + 0.05, 2.9, 0.56), M.pintura("#8a8d92", rug=0.4, metal=0.7), col)
    # rodas (eixo dianteiro e dois traseiros)
    for yy in (3.1, -1.6, -2.9):
        for s in (-1, 1):
            G.cilindro_eixo(f"pipa_pneu{yy}{s}", (s * (W / 2 - 0.25), yy, 0.52), (s * (W / 2 + 0.02), yy, 0.52), 0.52, M.borracha(), col, lados=28)
            G.cilindro_eixo(f"pipa_aro{yy}{s}", (s * (W / 2 + 0.0), yy, 0.52), (s * (W / 2 + 0.03), yy, 0.52), 0.28, M.pintura("#c9c7c0", rug=0.3, metal=0.8), col, lados=20)
    for s in (-1, 1):
        G.caixa(f"pipa_paralama{s}", (s * W / 2 - (0.0 if s > 0 else 0.0) - 0.3 * (s < 0), -3.5, 1.05), (s * W / 2 + 0.3 * (s > 0), -1.0, 1.12), chassi, col)
    # tanque: cilindro branco deitado com faixa azul e as palavras "ÁGUA POTÁVEL"
    tq = M.pintura(p.get("cor_tanque", "#f3f2ee"), rug=0.3, metal=0.2, desgaste=0.35)
    G.cilindro_eixo("pipa_tanque", (0, -4.0, 1.95), (0, 1.85, 1.95), 1.1, tq, col, lados=48)
    for yy in (-4.0, 1.85):
        G.cilindro_eixo(f"pipa_tampa{yy}", (0, yy, 1.95), (0, yy + (-0.06 if yy < 0 else 0.06), 1.95), 1.06, tq, col, lados=48)
    for s_ in (-1, 1):     # faixa azul ao longo do tanque, dos dois lados (tira de casca um pouco maior que o tanque)
        bm = bmesh.new(); vs = []
        for j, ang in enumerate((-0.42, -0.2)):
            for yy in (-3.9, 1.75):
                vs.append(bm.verts.new((s_ * 1.108 * math.cos(ang), yy, 1.95 + 1.108 * math.sin(ang))))
        bm.faces.new((vs[0], vs[1], vs[3], vs[2]) if s_ > 0 else (vs[0], vs[2], vs[3], vs[1]))
        G._obj(f"pipa_faixa{s_}", bm, M.pintura("#2f6fc0", rug=0.35), col)
        G.texto(f"pipa_txt{s_}", "ÁGUA POTÁVEL", (s_ * 1.13, -1.05, 2.08), 0.42, M.pintura("#1f5fb0", rug=0.4), col,
                rot=(math.radians(90), 0, math.radians(90 if s_ > 0 else -90)))
    G.cilindro("pipa_boca", (0, -1.0, 3.0), 0.25, 0.12, tq, col, lados=24)
    for yy in (-3.3, -1.0, 1.2):       # cintas
        G.cilindro_eixo(f"pipa_cinta{yy}", (0, yy, 1.95), (0, yy + 0.08, 1.95), 1.115, M.pintura("#8a8d92", rug=0.4, metal=0.7), col, lados=48)
    # registro traseiro e mangueira enrolada (a mangueira em uso entra no compositor)
    G.cilindro_eixo("pipa_registro", (0.6, -4.0, 1.0), (0.6, -4.35, 1.0), 0.07, M.pintura("#c9c3b8", **CROMO), col, lados=16)
    G.cilindro_eixo("pipa_volante", (0.6, -4.35, 1.0), (0.6, -4.4, 1.0), 0.13, M.pintura("#c8352d", rug=0.4), col, lados=16)
    for k in range(3):
        G.cilindro_eixo(f"pipa_mang{k}", (-0.9, -3.8, 1.05 + 0.09 * k), (-0.9, -3.8, 1.13 + 0.09 * k), 0.28, M.borracha("#2b2b2e"), col, lados=24)
    G.caixa("pipa_parachoque_t", (-W / 2, -4.2, 0.5), (W / 2, -3.95, 0.75), chassi, col)
    _fim(col, raiz, antes)


# ------------------------------------------------------------------ prédios de serviço
@componente("predio_servico")
def predio_servico(ctx, p, rng, col):
    """Prédio no vão y0..y1 de uma quadra com a fachada no plano x = x_fachada; lado = para onde vai o corpo (−1 = −x).
    tipo: escola | hospital | restaurante."""
    tipo = p["tipo"]; xf = p["x_fachada"]; s = p.get("lado", -1); y0, y1 = p["y0"], p["y1"]; D = p.get("profundidade", 10.0)
    and_ = p.get("andares", 2); Ha = 3.1; H = and_ * Ha + 0.6; Z0 = 0.15
    cor = {"escola": "#f0d29a", "hospital": "#eef0ee", "restaurante": "#c25a36"}[tipo]
    par = M.reboco(p.get("cor", cor), desgaste=0.35, sujeira=0.35)
    xb = xf + s * D
    xa_, xb_ = min(xf, xb), max(xf, xb)
    recuo = p.get("recuo", 2.4 if tipo == "escola" else (1.6 if tipo == "hospital" else 0.0))
    xp = xf + s * recuo                                   # plano da fachada do prédio
    G.caixa(f"{tipo}_corpo", (min(xp, xb), y0 + 0.05, Z0), (max(xp, xb), y1 - 0.05, Z0 + H), par, col)
    G.caixa(f"{tipo}_platib", (min(xp, xb) - 0.05, y0, Z0 + H), (max(xp, xb) + 0.05, y1, Z0 + H + 0.25), M.pintura("#d9d4c8", rug=0.6), col)
    if recuo > 0:   # pátio na frente
        G.caixa(f"{tipo}_patio", (min(xf, xp), y0, 0.0), (max(xf, xp), y1, Z0 + 0.005), M.concreto("#b8b2a6", placa_m=(1.0, 1.0)), col)
    vid = M.vidro("#2c3b46", reflexo=0.06); quad = M.pintura("#f3f1ea", rug=0.4)
    # janelas dos andares
    for a in range(and_):
        zb = Z0 + a * Ha + 1.0
        if a == 0 and tipo != "escola":
            continue
        y = y0 + 1.0
        while y + 1.4 < y1 - 0.8:
            G.caixa(f"{tipo}_jan{a}_{y:.1f}", (xp - s * 0.02 - 0.03, y, zb), (xp - s * 0.02 + 0.03, y + 1.4, zb + 1.3), vid, col)
            G.caixa(f"{tipo}_jmold{a}_{y:.1f}", (xp - 0.05, y - 0.06, zb - 0.08), (xp + 0.05, y + 1.46, zb - 0.02), quad, col)
            y += 2.0
    yc = (y0 + y1) / 2
    if tipo == "restaurante":
        # vitrine larga e a porta (vão aberto, a porta de aço descendo entra em 2D pelas âncoras)
        G.caixa("rest_vao_fundo", (xp + s * 1.2, yc - 1.6, Z0), (xp + s * 1.25, yc + 1.6, Z0 + 2.6), M.pintura("#6b4a32", rug=0.6), col)
        G.caixa("rest_balcao", (xp + s * 0.9, yc - 1.2, Z0), (xp + s * 1.15, yc + 1.2, Z0 + 1.05), M.madeira("#7a4a2e"), col)
        for k in range(4):
            G.cilindro(f"rest_banq{k}", (xp + s * 0.6, yc - 0.9 + 0.6 * k, Z0), 0.15, 0.7, M.pintura("#c8352d", rug=0.4), col, lados=16)
        G.caixa("rest_rolo", (xp - 0.25, yc - 1.65, Z0 + 2.6), (xp + 0.05, yc + 1.65, Z0 + 2.95), M.pintura("#9a9ca0", rug=0.4, metal=0.7), col)
        for nome, c0, c1 in (("rest_lat0", (xp - 0.06, yc - 1.75, Z0), (xp + 0.06, yc - 1.6, Z0 + 2.6)),
                             ("rest_lat1", (xp - 0.06, yc + 1.6, Z0), (xp + 0.06, yc + 1.75, Z0 + 2.6))):
            G.caixa(nome, c0, c1, M.pintura("#8a8d92", rug=0.4, metal=0.7), col)
        G.caixa("rest_toldo", (xp - s * 1.2 - 0.0 * s, y0 + 0.4, Z0 + 3.0), (xp, y1 - 0.4, Z0 + 3.12), M.listrado("#c8382f", "#f1e9d8", 0.3), col)
        tb = G.caixa("rest_letreiro", (xp - s * 0.06 - 0.04, yc - 2.2, Z0 + 3.3), (xp - s * 0.06 + 0.04, yc + 2.2, Z0 + 3.95), M.pintura("#f2c230", rug=0.4), col)
        G.texto("rest_txt", "RESTAURANTE", (xp - s * 0.11, yc, Z0 + 3.62), 0.45, M.pintura("#7a1f14", rug=0.5), col,
                rot=(math.radians(90), 0, math.radians(90 if s < 0 else -90)))
    elif tipo == "escola":
        # muro baixo com grade e portão de grade (fechado com corrente), letreiro "ESCOLA", desenho de lápis na parede
        ferro = M.pintura("#2f4f7a", rug=0.4, metal=0.5)
        G.caixa("esc_muro_a", (xf - 0.1, y0, 0.0), (xf + 0.1, yc - 1.6, 1.0), par, col)
        G.caixa("esc_muro_b", (xf - 0.1, yc + 1.6, 0.0), (xf + 0.1, y1, 1.0), par, col)
        y = y0 + 0.1
        while y < y1:
            if not (yc - 1.6 < y < yc + 1.6):
                G.cilindro_eixo(f"esc_gr_{y:.2f}", (xf, y, 1.0), (xf, y, 2.2), 0.012, ferro, col, lados=6)
            y += 0.14
        for zz in (1.05, 2.15):
            G.cilindro_eixo(f"esc_grh_a{zz}", (xf, y0, zz), (xf, yc - 1.6, zz), 0.018, ferro, col)
            G.cilindro_eixo(f"esc_grh_b{zz}", (xf, yc + 1.6, zz), (xf, y1, zz), 0.018, ferro, col)
        for k in range(2):     # duas folhas do portão
            ya, yb = (yc - 1.6, yc - 0.02) if k == 0 else (yc + 0.02, yc + 1.6)
            y = ya + 0.06
            while y < yb:
                G.cilindro_eixo(f"esc_port{k}_{y:.2f}", (xf, y, 0.1), (xf, y, 2.3), 0.014, ferro, col, lados=6)
                y += 0.13
            for zz in (0.15, 1.2, 2.25):
                G.cilindro_eixo(f"esc_porth{k}_{zz}", (xf, ya, zz), (xf, yb, zz), 0.022, ferro, col)
        for nome, yy in (("esc_pilar_a", yc - 1.75), ("esc_pilar_b", yc + 1.75)):
            G.caixa(nome, (xf - 0.18, yy - 0.15, 0), (xf + 0.18, yy + 0.15, 2.6), par, col)
        # corrente e cadeado no meio do portão
        for k in range(9):
            a = 2 * math.pi * k / 9
            G.cilindro_eixo(f"esc_corr{k}", (xf - 0.03, yc + 0.08 * math.cos(a), 1.2 + 0.08 * math.sin(a)),
                            (xf - 0.03, yc + 0.08 * math.cos(a + 0.7), 1.2 + 0.08 * math.sin(a + 0.7)), 0.008, M.pintura("#9a9ca0", rug=0.3, metal=0.9), col, lados=6)
        G.caixa("esc_cadeado", (xf - 0.05, yc - 0.035, 1.02), (xf - 0.01, yc + 0.035, 1.1), M.pintura("#c9a23a", rug=0.3, metal=0.9), col)
        G.caixa("esc_letreiro", (xp - s * 0.04 - 0.03, yc - 2.0, Z0 + Ha + 0.0), (xp - s * 0.04 + 0.03, yc + 2.0, Z0 + Ha + 0.6), M.pintura("#2f6fb0", rug=0.4), col)
        G.texto("esc_txt", "ESCOLA", (xp - s * 0.09, yc, Z0 + Ha + 0.3), 0.42, M.pintura("#ffffff", rug=0.5), col,
                rot=(math.radians(90), 0, math.radians(90 if s < 0 else -90)))
        G.caixa("esc_porta", (xp - 0.04, yc - 0.8, Z0), (xp + 0.04, yc + 0.8, Z0 + 2.3), M.madeira("#6b4a32"), col)
        # mural colorido (lápis, sol) sem texto
        for k, (cy, cz, cr) in enumerate(((y0 + 1.4, Z0 + 1.6, "#e8783a"), (y1 - 1.6, Z0 + 1.9, "#58a65c"))):
            G.cilindro_eixo(f"esc_mural{k}", (xp - s * 0.01, cy, cz), (xp - s * 0.03, cy, cz), 0.55, M.pintura(cr, rug=0.6), col, lados=24)
    elif tipo == "hospital":
        verde = M.emissor("#2fbf63", 1.6)
        G.caixa("hosp_marquise", (xp - s * 1.6, yc - 2.4, Z0 + 2.7), (xp, yc + 2.4, Z0 + 2.9), M.pintura("#d9dcdf", rug=0.4), col)
        for yy in (yc - 2.2, yc + 2.2):
            G.cilindro(f"hosp_col{yy}", (xp - s * 1.45, yy, Z0), 0.08, 2.7, M.pintura("#d9dcdf", rug=0.4), col, lados=16)
        G.caixa("hosp_porta", (xp - 0.04, yc - 1.2, Z0), (xp + 0.04, yc + 1.2, Z0 + 2.4), vid, col)
        G.caixa("hosp_porta_div", (xp - 0.06, yc - 0.02, Z0), (xp + 0.06, yc + 0.02, Z0 + 2.4), M.pintura("#9a9ca0", rug=0.3, metal=0.8), col)
        G.caixa("hosp_letreiro", (xp - s * 0.06 - 0.03, yc - 2.6, Z0 + 3.2), (xp - s * 0.06 + 0.03, yc + 1.4, Z0 + 3.8), M.pintura("#ffffff", rug=0.4), col)
        G.texto("hosp_txt", "HOSPITAL", (xp - s * 0.1, yc - 0.6, Z0 + 3.5), 0.42, M.pintura("#1f7a45", rug=0.5), col,
                rot=(math.radians(90), 0, math.radians(90 if s < 0 else -90)))
        cz = Z0 + 3.5; cy = yc + 2.1
        o1 = G.caixa("hosp_cruz_v", (xp - s * 0.1 - 0.04, cy - 0.12, cz - 0.38), (xp - s * 0.1 + 0.04, cy + 0.12, cz + 0.38), verde, col)
        o2 = G.caixa("hosp_cruz_h", (xp - s * 0.1 - 0.04, cy - 0.38, cz - 0.12), (xp - s * 0.1 + 0.04, cy + 0.38, cz + 0.12), verde, col)
        o1.lightgroup = o2.lightgroup = "artificial"
        G.caixa("hosp_rampa", (xp - s * 1.5, yc + 2.4, 0.0), (xp, yc + 3.6, Z0 + 0.05), M.concreto("#b8b2a6"), col)
    for o in col.objects:
        if o.name.startswith(("rest_", "esc_", "hosp_", tipo)):
            o["suspenso"] = True


# ------------------------------------------------------------------ campo seco
def barro_rachado(cor="#b88a5a", escala=1.6):
    """Barro seco rachado: placas de Voronoi claras, rachaduras escuras e fundas, poeira."""
    chave = ("barro_rachado", cor, escala)
    if chave in M._CACHE:
        return M._CACHE[chave]
    t = M._NT("barro_rachado"); v = t.coord("Object")
    vo = t.n("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE"); vo.inputs["Scale"].default_value = escala
    rd = t.n("ShaderNodeTexNoise", Scale=escala * 2.0, Detail=3.0); t.l(v, rd.inputs["Vector"])
    dist = t.n("ShaderNodeVectorMath", operation="SCALE"); dist.inputs["Scale"].default_value = 0.18
    t.l(rd.outputs["Color"], dist.inputs[0])
    soma = t.n("ShaderNodeVectorMath", operation="ADD"); t.l(v, soma.inputs[0]); t.l(dist.outputs[0], soma.inputs[1])
    t.l(soma.outputs[0], vo.inputs["Vector"])
    fenda = t.mat_valor(vo.outputs["Distance"], 0.0, 1.0)
    mr = t.n("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 0.035
    t.l(vo.outputs["Distance"], mr.inputs["Value"])
    var = t.ruido(v, 3.0, 4.0, 0.6)
    base = t.mistura(lin(cor), M._escurece(cor, 1.15), var)
    cor_f = t.mistura(M._escurece(cor, 0.35), base, mr.outputs["Result"])
    t.l(cor_f, t.b.inputs["Base Color"]); t.b.inputs["Roughness"].default_value = 0.95
    t.l(t.relevo(mr.outputs["Result"], 0.9, 0.03), t.b.inputs["Normal"])
    return M._guardar(chave, t.m)


@componente("campo_seco")
def campo_seco(ctx, p, rng, col):
    """Campo de x0..x1, y0..y1: barro rachado ondulado, milharal seco numa faixa, cerca ao longo de y = y_cerca,
    açude (bacia rasa com lama e uma poça) em (ax, ay), árvores secas."""
    x0, y0, x1, y1 = p.get("area", (-60.0, -10.0, 60.0, 160.0))
    o = _grade("campo_chao", x0, y0, x1, y1, 160, 160,
               lambda x, y: _z(x, y, p), barro_rachado(p.get("cor", "#b88a5a"), p.get("escala_rachadura", 1.6)), col)
    o["chao"] = True
    # milharal seco: fileiras altas, palha
    mx0, my0, mx1, my1 = p.get("milharal", (4.0, 10.0, 60.0, 160.0))
    xx = mx0; i = 0
    cores = ["#b89a5a", "#a88a4a", "#c9aa66", "#9c7e44"]
    while xx < mx1:
        bm = bmesh.new(); n = int((my1 - my0) / 0.5); anel = []
        for k in range(n + 1):
            y = my0 + (my1 - my0) * k / n
            nz = noise.noise(Vector((xx * 0.7 + i, y * 1.9, 0.0)))
            hz = 1.7 * (0.85 + 0.3 * nz); ww = 0.5 * (1.0 + 0.4 * noise.noise(Vector((xx, y * 1.3, 4.0))))
            perfil = [(-ww / 2, 0.0), (-ww * 0.35, hz * 0.7), (-ww * 0.1, hz), (ww * 0.12, hz * 0.96), (ww * 0.4, hz * 0.6), (ww / 2, 0.0)]
            zc = _z(xx, y, p) - 0.05
            anel.append([bm.verts.new((xx + dx, y, dz + zc)) for dx, dz in perfil])
            if k:
                for j in range(len(perfil) - 1):
                    bm.faces.new((anel[k - 1][j], anel[k - 1][j + 1], anel[k][j + 1], anel[k][j]))
        f = G._obj(f"milho_{i}", bm, M.folhagem(cores[i % len(cores)], 3.0, sss=0.0), col, liso=True); f["suspenso"] = True
        xx += 0.9; i += 1
    # cerca: mourões de madeira a cada 2,5 m e 3 fios
    yc = p.get("y_cerca", 6.0); cx0, cx1 = p.get("cerca_x", (-40.0, 40.0))
    mad = M.madeira("#6b5038", escala=3.0); arame = M.pintura("#7a7570", rug=0.4, metal=0.7)
    x = cx0; k = 0; posts = []
    while x <= cx1:
        z = _z(x, yc, p)
        G.cilindro(f"mourao_{k}", (x, yc + rng.uniform(-0.05, 0.05), z - 0.2), 0.06, 1.45, mad, col, lados=8)["suspenso"] = True
        posts.append((x, z)); x += 2.5; k += 1
    for a, b in zip(posts, posts[1:]):
        for zz in (0.45, 0.8, 1.1):
            G.catenaria(f"arame_{a[0]:.1f}_{zz}", (a[0], yc, a[1] + zz), (b[0], yc, b[1] + zz), 0.04, 0.004, arame, col)["suspenso"] = True
    # açude: lama escura brilhante no fundo e uma poça rasa
    ax, ay, ar = p.get("acude", (-14.0, 40.0, 11.0))
    # (criados na origem e movidos depois: a escala do objeto é em torno da origem dele)
    poca = G.cilindro("acude_poca", (0.0, 0.0, _z(ax + 1.0, ay + 0.5, p) + 0.06), ar * 0.32, 0.02, M.pintura("#5d5a3c", rug=0.08), col, lados=48)
    poca.scale = (1.4, 0.8, 1.0); poca.location = (ax + 1.0, ay + 0.5, 0.0); poca["suspenso"] = True
    lama = G.cilindro("acude_lama", (0.0, 0.0, _z(ax, ay, p) + 0.03), ar * 0.55, 0.03, M.pintura("#5b4a36", rug=0.25), col, lados=48)
    lama.scale = (1.3, 0.85, 1.0); lama.location = (ax, ay, 0.0); lama["suspenso"] = True
    # árvores secas (só galhos)
    for k, (tx, ty, esc) in enumerate(p.get("arvores", [(-24.0, 70.0, 1.2), (-6.0, 95.0, 1.0), (-38.0, 55.0, 0.9)])):
        _arvore_seca(f"arv_seca{k}", tx, ty, _z(tx, ty, p), esc, col, rng)


def _z(x, y, p):
    """Altura do chão: ondulação suave (zerada perto dos pontos 'planos' [(x, y, r)], onde ficam as câmeras e o ator)
    menos a bacia do açude."""
    amp = p.get("ondulacao", 0.5)
    for px, py, pr in p.get("planos", []):
        d = math.hypot(x - px, y - py) / pr
        amp *= min(1.0, max(0.0, d - 1.0)) ** 2 if d < 2.0 else 1.0
    return amp * noise.noise(Vector((x * 0.02 + 3, y * 0.02, 0.0))) - _bacia(x, y, p)


def _bacia(x, y, p):
    ax, ay, ar = p.get("acude", (-14.0, 40.0, 11.0))
    d = math.hypot((x - ax) / 1.3, (y - ay) / 0.85) / ar
    return 1.6 * max(0.0, 1 - d * d) ** 1.5


def _arvore_seca(nome, x, y, z, esc, col, rng):
    cas = M.madeira("#4a3a2c", escala=3.0)

    def galho(p0, ang, inc, comp, r, nivel):
        d = Vector((math.cos(ang) * math.sin(inc), math.sin(ang) * math.sin(inc), math.cos(inc)))
        p1 = Vector(p0) + d * comp
        G.cilindro_eixo(f"{nome}_{nivel}_{rng.randint(0, 1 << 30)}", tuple(p0), tuple(p1), r, cas, col, lados=8)["suspenso"] = True
        if nivel < 3:
            for _ in range(rng.randint(2, 3)):
                galho(p1, ang + rng.uniform(-1.2, 1.2), min(1.4, inc + rng.uniform(0.2, 0.6)), comp * rng.uniform(0.5, 0.75), r * 0.6, nivel + 1)
    galho((x, y, z - 0.2), 0.0, 0.05, 3.2 * esc, 0.16 * esc, 0)
