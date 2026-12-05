"""Cenografia — kit de ÉPOCA "Brasil, 1926" (EP11 "E se você voltasse 100 anos no passado no Brasil?"), escala humana.

Peças (metros; rua ao longo de y, pista em |x| < 3,6, calçadas até |x| = 6,85, a 0,15 m):
- rua_1926        pista de paralelepípedo, meio-fio de granito, calçada de pedra portuguesa ou de lajotas, trilhos de bonde
- linha_bonde     postes de ferro com braço de lampião, fio de contato sobre os trilhos e fios de sustentação
- bonde           bonde elétrico aberto (bancos atravessados, colunas, teto com lanternim, alavanca até o fio)
- automovel_1926  automóvel antigo genérico (capô alto, cabine alta, rodas de raio, para-lamas, estribo), sem marca
- lampiao         poste de ferro fundido com lanterna (luz no grupo "artificial")
- estilos de lote (fachada_quadra): casarao, loja_1926, palacete, cinema_1926, casa_colonial, casebre, venda_1926, fabrica_1926
- igreja_colonial igreja de cidade pequena (frontão, duas torres, cruz)
- coreto, chafariz, mesas_cafe, traves (campinho), cafezal (morros com fileiras de café), terra_batida
Textos 3D só genéricos (nomes de loja de época, "SECOS E MOLHADOS", "CINEMA", "PRECISA-SE"); nenhuma marca.
"""
import math
import bpy, bmesh
from mathutils import Vector, noise
from cenografia.nucleo.registro import componente
from cenografia.nucleo import geometria as G, materiais as M
from cenografia.nucleo.materiais import lin, _NT, _CACHE, _guardar, _escurece
from cenografia.componentes import predios as PR
from cenografia.componentes.interior import _marcar, _grade
from cenografia.componentes.ambientacao import _raiz, _adotar

Z0 = 0.15
NOMES_LOJA_1926 = ["CAFÉ", "CHAPELARIA", "ALFAIATARIA", "CONFEITARIA", "ARMAZÉM", "BARBEARIA", "LIVRARIA", "TECIDOS"]
TEXTOS_KIT = NOMES_LOJA_1926 + ["SECOS E MOLHADOS", "CINEMA", "PRECISA-SE", "1926"]
PASTEIS = ["#e8c9a0", "#d9b8b0", "#c7d3b8", "#e6d7a6", "#cfc3d8", "#bcd0d6", "#e3b98f", "#f0e2c4", "#d4a98a"]
FERRO = "#2c3a30"


def _s(o):
    o["suspenso"] = True; return o


def paralelepipedo(cor="#7d776c"):
    """Pedra de rua (paralelepípedo): blocos 0,2 × 0,12 m com juntas fundas e tons variados."""
    chave = ("paralelepipedo_1926", cor)
    if chave in _CACHE:
        return _CACHE[chave]
    t = _NT("paralelepipedo"); v = t.planar()
    br = t.n("ShaderNodeTexBrick", offset=0.5, Scale=5.0, **{"Mortar Size": 0.035, "Brick Width": 0.2, "Row Height": 0.12, "Mortar Smooth": 0.35})
    br.inputs["Color1"].default_value = lin(cor); br.inputs["Color2"].default_value = _escurece(cor, 0.8)
    br.inputs["Mortar"].default_value = lin("#4a463f"); t.l(v, br.inputs["Vector"])
    var = t.ruido(v, 3.0, 3.0, 0.6)
    base = t.mistura(br.outputs["Color"], _escurece(cor, 1.15), t.mat_valor(var, -0.3, 0.45))
    t.l(base, t.b.inputs["Base Color"]); t.b.inputs["Roughness"].default_value = 0.82
    junta = t.n("ShaderNodeMath", operation="SUBTRACT"); junta.inputs[0].default_value = 1.0; t.l(br.outputs["Factor"], junta.inputs[1])
    t.l(t.relevo(junta.outputs[0], 0.7, 0.015), t.b.inputs["Normal"])
    return _guardar(chave, t.m)


def palha(cor="#c4a35e"):
    """Sapé / palha seca do telhado do casebre: fibras longas (ondas esticadas) e manchas escuras."""
    chave = ("palha_1926", cor)
    if chave in _CACHE:
        return _CACHE[chave]
    t = _NT("palha"); v = t.coord("Object", (1.0, 8.0, 1.0))
    r = t.ruido(v, 18.0, 6.0, 0.7)
    base = t.rampa(r, [(0.3, _escurece(cor, 0.62)), (0.75, _escurece(cor, 1.15))])
    t.l(base, t.b.inputs["Base Color"]); t.b.inputs["Roughness"].default_value = 0.95
    t.l(t.relevo(r, 0.8, 0.03), t.b.inputs["Normal"])
    return _guardar(chave, t.m)


def cafe_folha(cor="#2f5a2a", cereja="#b3261e"):
    """Copa do pé de café: folhagem escura com pontinhos vermelhos (cerejas maduras)."""
    chave = ("cafe_folha", cor, cereja)
    if chave in _CACHE:
        return _CACHE[chave]
    t = _NT("cafe"); v = t.coord("Object")
    r = t.ruido(v, 7.0, 4.0, 0.6)
    base = t.rampa(r, [(0.3, _escurece(cor, 0.7)), (0.7, _escurece(cor, 1.25))])
    pt = t.ruido(v, 38.0, 1.0, 0.5)
    mk = t.n("ShaderNodeMapRange"); mk.inputs["From Min"].default_value = 0.68; mk.inputs["From Max"].default_value = 0.71; t.l(pt, mk.inputs["Value"])
    base = t.mistura(base, lin(cereja), mk.outputs["Result"])
    t.l(base, t.b.inputs["Base Color"]); t.b.inputs["Roughness"].default_value = 0.75
    t.l(t.relevo(r, 0.6, 0.05), t.b.inputs["Normal"])
    return _guardar(chave, t.m)


# ====================================================================== rua da capital
@componente("rua_1926")
def rua_1926(ctx, p, rng, col):
    y0, y1 = p["y0"], p["y1"]; W = p.get("meia_pista", 3.6); C = p.get("calcada_ate", 6.85)
    pista = G.caixa(f"{p.get('nome', 'rua')}_pista", (-W, y0, -0.05), (W, y1, 0.0), paralelepipedo(p.get("cor_pedra", "#7d776c")), col)
    pista["chao"] = True
    calc = M.calcada_portuguesa(onda_m=1.4, desgaste=0.45, sujeira=0.45) if p.get("calcada", "portuguesa") == "portuguesa" else \
        M.concreto("#b9b1a2", placa_m=(0.6, 0.6), desgaste=0.6, sujeira=0.5)
    gran = M.concreto("#9b978f", placa_m=(1.0, 0.3), desgaste=0.5)
    for s in (-1, 1):
        a, b = sorted((s * W, s * C))
        G.caixa(f"{p.get('nome', 'rua')}_calc{s}", (a, y0, 0.0), (b, y1, Z0), calc, col)["chao"] = True
        m0, m1 = sorted((s * W, s * (W + 0.14)))
        G.caixa(f"{p.get('nome', 'rua')}_meiofio{s}", (m0, y0, 0.0), (m1, y1, Z0 + 0.005), gran, col)
    if p.get("trilhos", True):
        aco = M.pintura("#5a5752", rug=0.3, metal=0.9, desgaste=0.6); xb = p.get("x_trilho", 0.0)
        for s in (-1, 1):
            for k, dx in enumerate((-0.035, 0.035)):
                _s(G.caixa(f"trilho_{s}_{k}", (xb + s * 0.5 + dx - 0.022, y0, -0.01), (xb + s * 0.5 + dx + 0.022, y1, 0.012), aco, col))
    # remendos de terra e poeira entre as pedras perto do meio-fio
    for k in range(p.get("manchas", 8)):
        x = rng.choice((-1, 1)) * rng.uniform(1.6, 3.3); y = rng.uniform(y0 + 2, y1 - 2); r = rng.uniform(0.4, 1.2)
        o = G.cilindro(f"mancha_rua_{k}", (x, y, 0.0005), r, 0.002, M.terra("#7a6a55"), col, lados=14); _s(o)


@componente("terra_batida")
def terra_batida(ctx, p, rng, col):
    """Rua de terra (cidade pequena): chão de terra com sulcos de roda e tufos de grama nas bordas."""
    x0, y0, x1, y1 = p["area"]
    o = _grade(p.get("nome", "terra"), x0, y0, x1, y1, p.get("nx", 60), p.get("ny", 60),
               lambda x, y: 0.03 * noise.noise(Vector((x * 0.3, y * 0.3, 1.0))) - 0.035 * math.exp(-((abs(x - p.get("x_sulco", 0.0)) - 0.75) ** 2) / 0.05),
               M.terra(p.get("cor", "#9a7650")), col, liso=True)
    o["chao"] = True
    gr = M.grama("#7a8a45", escala=2.0, seca=0.6)
    for k in range(p.get("tufos", 60)):
        x = rng.uniform(x0, x1); y = rng.uniform(y0, y1)
        if abs(x - p.get("x_sulco", 0.0)) < p.get("livre", 3.0):
            continue
        _s(G.esfera(f"tufo_{k}", (x, y, 0.0), rng.uniform(0.15, 0.35), gr, col, sub=1)).scale = (1.0, 1.0, 0.35)


# ====================================================================== linha de bonde e lampiões
def _lanterna(nome, x, y, z, col, forca=6.0):
    ferro = M.pintura(FERRO, rug=0.4, metal=0.6, desgaste=0.3)
    _s(G.cilindro(f"{nome}_base", (x, y, z - 0.08), 0.06, 0.08, ferro, col, lados=8))
    vid = M.emissor("#ffd79a", forca); o = _s(G.cilindro(f"{nome}_vidro", (x, y, z), 0.14, 0.42, vid, col, lados=6, raio_topo=0.18)); o.lightgroup = "artificial"
    _s(G.cilindro(f"{nome}_chapeu", (x, y, z + 0.42), 0.24, 0.16, ferro, col, lados=6, raio_topo=0.03))
    return o


@componente("lampiao")
def lampiao(ctx, p, rng, col):
    x, y = p["x"], p["y"]; z = p.get("z", Z0); h = p.get("altura", 3.6); nome = p.get("nome", f"lamp_{x:.0f}_{y:.0f}")
    ferro = M.pintura(FERRO, rug=0.4, metal=0.6, desgaste=0.3)
    G.cilindro(f"{nome}_pe", (x, y, z), 0.16, 0.5, ferro, col, lados=8, raio_topo=0.09)
    _s(G.cilindro(f"{nome}_haste", (x, y, z + 0.5), 0.055, h - 0.5, ferro, col, lados=8, raio_topo=0.04))
    _s(G.cilindro(f"{nome}_anel", (x, y, z + 1.2), 0.08, 0.06, ferro, col, lados=8))
    _lanterna(nome, x, y, z + h, col, p.get("forca", 6.0))


@componente("linha_bonde")
def linha_bonde(ctx, p, rng, col):
    """Postes de ferro dos dois lados (x = ±xp) a cada 'passo' m, fio de sustentação atravessado e fio de contato sobre o trilho."""
    y0, y1 = p["y0"], p["y1"]; xp = p.get("x_poste", 3.95); passo = p.get("passo", 24.0); zf = p.get("z_fio", 5.6); xb = p.get("x_trilho", 0.0)
    ferro = M.pintura(FERRO, rug=0.4, metal=0.6, desgaste=0.35); cabo = M.pintura("#1a1a1c", rug=0.4, metal=0.5)
    y = y0 + p.get("fase", 4.0); k = 0
    while y <= y1:
        for s in (-1, 1):
            nm = f"poste_bonde_{k}_{s}"
            G.cilindro(f"{nm}_pe", (s * xp, y, Z0), 0.2, 0.7, ferro, col, lados=10, raio_topo=0.13)
            _s(G.cilindro(f"{nm}_haste", (s * xp, y, Z0 + 0.7), 0.1, 6.6, ferro, col, lados=10, raio_topo=0.07))
            _s(G.esfera(f"{nm}_ponta", (s * xp, y, Z0 + 7.35), 0.12, ferro, col, sub=1))
            if p.get("lampioes", True):   # braço curvo com lanterna, voltado para a calçada
                xl = s * (xp + 0.9)
                _s(G.cilindro_eixo(f"{nm}_braco", (s * xp, y, Z0 + 4.6), (xl, y, Z0 + 4.75), 0.035, ferro, col))
                _lanterna(f"{nm}_lamp", xl, y, Z0 + 4.15, col, p.get("forca", 6.0))
        G.catenaria(f"sust_{k}", (-xp, y, zf + 0.35), (xp, y, zf + 0.35), 0.18, 0.012, cabo, col)
        k += 1; y += passo
    G.catenaria("fio_contato", (xb + 0.5, y0, zf), (xb + 0.5, y1, zf), 0.0, 0.009, cabo, col)
    G.catenaria("fio_contato2", (xb - 0.5, y0, zf), (xb - 0.5, y1, zf), 0.0, 0.009, cabo, col)


# ====================================================================== bonde
@componente("bonde")
def bonde(ctx, p, rng, col):
    """Bonde aberto ao longo de y, centro (x, y), sobre os trilhos (piso a 0,8 m)."""
    antes = set(col.objects); x, y = p["x"], p["y"]; L = p.get("comprimento", 9.0); nome = p.get("nome", "bonde")
    raiz = _raiz(nome, col, (x, y, 0.0), math.radians(p.get("rot", 0.0)))
    verde = M.pintura(p.get("cor", "#2f5a3c"), rug=0.35, desgaste=0.25); amar = M.pintura("#d8b14a", rug=0.35, desgaste=0.2)
    mad = M.madeira("#8a5a3b"); preto = M.pintura("#1d1d1f", rug=0.5, metal=0.4); bronze = M.pintura("#b08a3a", rug=0.3, metal=0.9)
    h = L / 2
    G.caixa(f"{nome}_chassi", (-0.95, -h + 0.7, 0.32), (0.95, h - 0.7, 0.78), preto, col)
    for yy in (-h + 1.8, h - 1.8):
        for s in (-1, 1):
            G.cilindro_eixo(f"{nome}_roda_{yy:.0f}_{s}", (s * 0.48, yy, 0.38), (s * 0.6, yy, 0.38), 0.38, preto, col, lados=18)
    G.caixa(f"{nome}_piso", (-1.18, -h, 0.78), (1.18, h, 0.88), mad, col)
    for s in (-1, 1):
        G.caixa(f"{nome}_saia_{s}", (s * 1.18 - 0.04, -h + 0.5, 0.42), (s * 1.18 + 0.04, h - 0.5, 0.88), verde, col)
        G.caixa(f"{nome}_faixa_{s}", (s * 1.18 - 0.05, -h + 0.5, 0.62), (s * 1.18 + 0.05, h - 0.5, 0.7), amar, col)
        G.caixa(f"{nome}_estribo_{s}", (s * 1.42 - 0.12, -h + 0.9, 0.5), (s * 1.42 + 0.12, h - 0.9, 0.55), mad, col)
    n = int((L - 2.4) / 0.9)
    for i in range(n + 1):
        yy = -h + 1.2 + i * (L - 2.4) / n
        G.caixa(f"{nome}_banco_{i}", (-1.08, yy - 0.22, 1.22), (1.08, yy + 0.22, 1.3), mad, col)
        G.caixa(f"{nome}_encosto_{i}", (-1.08, yy + 0.18, 1.3), (1.08, yy + 0.24, 1.82), mad, col)
        for s in (-1, 1):
            G.caixa(f"{nome}_col_{i}_{s}", (s * 1.14 - 0.035, yy + 0.18, 0.88), (s * 1.14 + 0.035, yy + 0.25, 3.0), verde, col)
    for s in (-1, 1):   # painéis das pontas (plataformas)
        G.caixa(f"{nome}_frente_{s}", (-1.18, s * h - 0.05, 0.88), (1.18, s * h + 0.05, 1.85), verde, col)
        G.caixa(f"{nome}_frente_faixa_{s}", (-1.19, s * h - 0.06, 1.55), (1.19, s * h + 0.06, 1.62), amar, col)
        for c in (-1, 1):
            G.caixa(f"{nome}_colp_{s}_{c}", (c * 1.1 - 0.04, s * h - 0.04, 1.85), (c * 1.1 + 0.04, s * h + 0.04, 3.0), verde, col)
        G.cilindro_eixo(f"{nome}_farol_{s}", (0.0, s * h, 1.45), (0.0, s * (h + 0.14), 1.45), 0.13, bronze, col)
        f = G.cilindro_eixo(f"{nome}_farolv_{s}", (0.0, s * (h + 0.13), 1.45), (0.0, s * (h + 0.15), 1.45), 0.1, M.emissor("#fff0c8", 3.0), col)
        f.lightgroup = "artificial"
    G.caixa(f"{nome}_teto", (-1.28, -h - 0.15, 3.0), (1.28, h + 0.15, 3.12), verde, col)
    G.caixa(f"{nome}_lanternim", (-0.62, -h + 0.9, 3.12), (0.62, h - 0.9, 3.38), verde, col)
    G.caixa(f"{nome}_lanternim_t", (-0.7, -h + 0.85, 3.38), (0.7, h - 0.85, 3.44), preto, col)
    G.caixa(f"{nome}_beiral", (-1.3, -h - 0.17, 2.92), (1.3, h + 0.17, 3.0), amar, col)
    zf = p.get("z_fio", 5.6); base = Vector((0.0, -h + 2.2, 3.44)); topo = Vector((0.5 * p.get("lado_fio", 1), -h + 2.2 + 2.0, zf))
    G.cilindro_eixo(f"{nome}_alavanca", tuple(base), tuple(topo), 0.025, preto, col)
    G.cilindro(f"{nome}_mola", (0.0, -h + 2.2, 3.44), 0.12, 0.18, preto, col, lados=10)
    for o in col.objects:
        if o not in antes and o is not raiz:
            if o.parent is None:
                o.parent = raiz
            o["suspenso"] = True


# ====================================================================== automóvel antigo
def _placa_y(nome, y_a, z_a, y_b, z_b, x0, x1, esp, mat, col):
    """Placa inclinada ao longo de y (borda A em (y_a, z_a), borda B em (y_b, z_b)), de x0 a x1."""
    bm = bmesh.new(); vs = []
    for (y, z) in ((y_a, z_a), (y_b, z_b)):
        for x in (x0, x1):
            vs.append(bm.verts.new((x, y, z))); vs.append(bm.verts.new((x, y, z - esp)))
    for f in ((0, 2, 6, 4), (1, 5, 7, 3), (0, 4, 5, 1), (2, 3, 7, 6), (0, 1, 3, 2), (4, 6, 7, 5)):
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nome, me); o.data.materials.append(mat); col.objects.link(o); o["suspenso"] = True
    return o


def _roda_raios(nome, c, r, col, eixo_x=True, raios=12):
    preto = M.pintura("#161618", rug=0.55); mad = M.pintura("#d8c9a6", rug=0.5)
    cx, cy, cz = c; w = 0.09
    G.cilindro_eixo(f"{nome}_pneu", (cx - w, cy, cz), (cx + w, cy, cz), r, preto, col, lados=24)
    G.cilindro_eixo(f"{nome}_aro", (cx - w - 0.005, cy, cz), (cx + w + 0.005, cy, cz), r * 0.8, preto, col, lados=24)
    G.cilindro_eixo(f"{nome}_cubo", (cx - w - 0.03, cy, cz), (cx + w + 0.03, cy, cz), 0.07, M.pintura("#b08a3a", rug=0.3, metal=0.9), col)
    for k in range(raios):
        a = 2 * math.pi * k / raios
        G.cilindro_eixo(f"{nome}_raio{k}", (cx + w + 0.012, cy, cz), (cx + w + 0.012, cy + math.cos(a) * r * 0.78, cz + math.sin(a) * r * 0.78), 0.012, mad, col, lados=6)


@componente("automovel_1926")
def automovel_1926(ctx, p, rng, col):
    """Automóvel antigo genérico, frente para +y local; (x, y) = centro; rot em graus."""
    antes = set(col.objects); nome = p.get("nome", "auto1926")
    raiz = _raiz(nome, col, (p["x"], p["y"], p.get("z", 0.0)), math.radians(p.get("rot", 0.0)))
    cor = M.pintura_automotiva(p.get("cor", "#16181c"), metal=0.25, sujeira=0.35); preto = M.pintura("#121214", rug=0.5)
    bronze = M.pintura("#b8913c", rug=0.25, metal=0.95); couro = M.pintura("#5a3a28", rug=0.6); vid = M.vidro("#2a3540", reflexo=0.15)
    G.caixa(f"{nome}_chassi", (-0.5, -1.75, 0.42), (0.5, 1.75, 0.58), preto, col)
    G.caixa(f"{nome}_capo", (-0.4, 0.55, 0.58), (0.4, 1.62, 1.12), cor, col, chanfro=0.04)
    G.caixa(f"{nome}_radiador", (-0.43, 1.62, 0.52), (0.43, 1.7, 1.2), bronze, col, chanfro=0.02)
    G.caixa(f"{nome}_grade", (-0.36, 1.695, 0.6), (0.36, 1.705, 1.12), preto, col)
    G.caixa(f"{nome}_cabine", (-0.72, -1.25, 0.58), (0.72, 0.55, 1.3), cor, col, chanfro=0.05)
    G.caixa(f"{nome}_banco", (-0.62, -1.1, 1.0), (0.62, -0.45, 1.42), couro, col, chanfro=0.04)
    G.caixa(f"{nome}_parabrisa", (-0.66, 0.5, 1.3), (0.66, 0.54, 1.82), vid, col)
    G.caixa(f"{nome}_moldura_pb", (-0.7, 0.49, 1.8), (0.7, 0.56, 1.86), preto, col)
    G.caixa(f"{nome}_teto", (-0.78, -1.4, 1.86), (0.78, 0.6, 1.94), preto, col, chanfro=0.03)
    for xx in (-0.72, 0.72):
        for yy in (-1.35, 0.52):
            G.caixa(f"{nome}_coluna_{xx}_{yy}", (xx - 0.025, yy - 0.025, 1.3), (xx + 0.025, yy + 0.025, 1.86), preto, col)
    for yr in (-1.15, 1.2):
        for s in (-1, 1):
            _roda_raios(f"{nome}_r{yr:.0f}{s}", (s * 0.66, yr, 0.38), 0.38, col)
            # para-lama: três placas em arco sobre a roda
            for k, (a0, a1) in enumerate(((-0.45, -0.1), (-0.12, 0.12), (0.1, 0.45))):
                za, zb = 0.38 + 0.47 * math.cos(a0 * 2.6), 0.38 + 0.47 * math.cos(a1 * 2.6)
                _placa_y(f"{nome}_pl_{yr:.0f}{s}{k}", yr + a0 * 1.2, za, yr + a1 * 1.2, zb, *sorted((s * 0.56, s * 0.8)), 0.02, preto, col)
    for s in (-1, 1):
        G.caixa(f"{nome}_estribo_{s}", (s * 0.66 - 0.14, -0.75, 0.48), (s * 0.66 + 0.14, 0.82, 0.52), preto, col)
        G.cilindro_eixo(f"{nome}_farol_{s}", (s * 0.48, 1.55, 1.0), (s * 0.48, 1.78, 1.0), 0.11, bronze, col)
        f = G.cilindro_eixo(f"{nome}_farolv_{s}", (s * 0.48, 1.775, 1.0), (s * 0.48, 1.79, 1.0), 0.085, M.lente("#f4f2ec"), col)
    G.cilindro_eixo(f"{nome}_estepe", (0.0, -1.42, 0.95), (0.0, -1.6, 0.95), 0.36, preto, col, lados=24)
    G.cilindro_eixo(f"{nome}_volante", (0.25, 0.25, 1.3), (0.25, 0.32, 1.38), 0.17, preto, col, lados=16)
    for o in col.objects:
        if o not in antes and o is not raiz:
            if o.parent is None:
                o.parent = raiz
            o["suspenso"] = True


# ====================================================================== fachadas de 1926 (estilos de lote)
def _parede(rng, p, cor=None):
    cor = cor or p.get("cor") or rng.choice(PASTEIS)
    return M.reboco(PR._tinta_real(cor, 0.2), desgaste=rng.uniform(0.35, 0.6), sujeira=0.5, detalhe=1.0), cor


def _mats_1926(rng, p):
    m = PR._mats(rng, dict(p, cor_moldura=p.get("cor_moldura") or rng.choice(["#f4efe2", "#ece4d0", "#e2d6bd"])))
    m["ferro"] = M.pintura(rng.choice([FERRO, "#2b2e33", "#3a2a22"]), rug=0.4, metal=0.6, desgaste=0.3)
    m["p_acesa"] = p.get("acesas", 0.0)
    return m


def _madeira_porta(rng):
    return M.madeira("#6b4226", pintada=rng.choice(["#3e6b4f", "#5a3a2a", "#2f4f6b", "#7a2e2a", "#4a5a3a"]))


def _platibanda(nome, col, rng, F, L, z, mat, mold, frontao=None):
    F.faixa(0.0, L, z - 0.18, z + 0.12, mold, 0.28, "cornija")
    F.faixa(0.0, L, z + 0.12, z + 1.0, mat, 0.08, "platib")
    F.faixa(0.0, L, z + 0.95, z + 1.08, mold, 0.14, "capa")
    for k in range(int(L / 2.0)):   # painéis rebaixados com balaústres
        yc = (k + 0.5) * L / int(L / 2.0)
        for j in range(5):
            yy = yc - 0.5 + j * 0.25
            _s(G.cilindro(F._id("bal"), (-0.13, yy, z + 0.2), 0.045, 0.68, mold, col, lados=8, raio_topo=0.035))
    if frontao:
        bm = bmesh.new(); w = frontao
        vs = [bm.verts.new((-0.1, L / 2 - w, z + 1.08)), bm.verts.new((-0.1, L / 2 + w, z + 1.08)), bm.verts.new((-0.1, L / 2, z + 1.08 + w * 0.42))]
        bm.faces.new(vs); me = bpy.data.meshes.new(F._id("frontao")); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(me.name, me); o.data.materials.append(mold); col.objects.link(o); o["suspenso"] = True
        s = o.modifiers.new("esp", "SOLIDIFY"); s.thickness = 0.3


def casarao(nome, col, rng, L, D, p):
    """Sobrado eclético de 2 pavimentos (pé-direito alto), sacadas de ferro, cornija e platibanda com balaústres.
    p["loja"] = nome da loja (térreo com portas abertas, toldo listrado e letreiro); p["cafe"] = loja de café."""
    mats = _mats_1926(rng, p); F = PR.Face(nome + "_f", col, rng, mats)
    mat, cor = _parede(rng, p); mold = M.pintura(p.get("cor_moldura") or "#f1ead8", rug=0.6, desgaste=0.3)
    H1, H2 = 4.1, 3.9; H = Z0 + H1 + H2
    G.caixa(f"{nome}_corpo", (0.0, 0.03, 0.0), (D, L - 0.03, H), mat, col)
    F.faixa(0.0, L, 0.0, Z0 + 0.7, M.reboco(_hex_escuro(cor), desgaste=0.7, sujeira=0.8, detalhe=1.0), 0.06, "embas")
    F.faixa(0.0, L, Z0 + H1 - 0.12, Z0 + H1 + 0.16, mold, 0.14, "cimalha")
    for yy in (0.0, L - 0.42):
        F.faixa(yy, yy + 0.42, Z0 + 0.7, H, mold, 0.07, "pilastra")
    n = max(2, int(L / 2.7)); loja = p.get("loja"); porta_mad = _madeira_porta(rng); ven = M.madeira("#6b4226", pintada=rng.choice(["#3e6b4f", "#2f4f6b", "#5a3a2a"]))
    for i in range(n):
        yc = (i + 0.5) * L / n
        if loja:
            F.janela(yc, Z0, 1.55, 3.0, peitoril=False, acesa=False, folhas=[mats["escuro"], mats["escuro"]])
        else:
            F.janela(yc, Z0, 1.3, 2.9, peitoril=False, acesa=False, folhas=[porta_mad, porta_mad] if i == n // 2 else [ven, ven])
        F.janela(yc, Z0 + 3.05, 1.3 if not loja else 1.55, 0.6, peitoril=False, acesa=False)
        if rng.random() < p.get("acesas", 0.0):
            F.janela(yc, Z0 + H1 + 0.35, 1.15, 2.45, peitoril=False, acesa=True)
        else:
            F.janela(yc, Z0 + H1 + 0.35, 1.15, 2.45, peitoril=False, acesa=False, folhas=[ven, ven])
        F.varanda(yc, Z0 + H1 + 0.35, 1.7, 0.55, "grade")
        F.faixa(yc - 0.82, yc + 0.82, Z0 + H1 + 2.92, Z0 + H1 + 3.12, mold, 0.12, "verga")
    _platibanda(nome, col, rng, F, L, H, mat, mold, frontao=(1.6 if p.get("frontao", rng.random() < 0.4) else None))
    if loja:
        tol = M.listrado(rng.choice(["#b8402f", "#2f5f8a", "#3e6b4f", "#a8742a"]), "#efe6d2", 0.3, desgaste=0.4)
        PR._laje_inclinada(f"{nome}_toldo", -2.1, Z0 + 2.9, 0.0, Z0 + 3.7, 0.25, L - 0.25, 0.03, tol, col)
        G.caixa(F._id("letreiro"), (-0.1, 0.4, Z0 + H1 - 0.82), (0.0, L - 0.4, Z0 + H1 - 0.2), M.pintura("#1f2a24", rug=0.5), col)["suspenso"] = True
        F.texto(loja, L / 2, Z0 + H1 - 0.51, 0.42, M.pintura("#e9d9a6", rug=0.4, metal=0.3), x=-0.11)
        # interior escuro com um brilho quente lá dentro
        G.caixa(F._id("interior"), (1.2, 0.3, Z0), (1.25, L - 0.3, Z0 + 3.0), M.emissor("#ffcf8a", 0.6), col)["suspenso"] = True
    G.caixa(f"{nome}_telhado", (0.6, 0.05, H), (D - 0.2, L - 0.05, H + 0.4), M.telha_ceramica("#a24a2a"), col)["suspenso"] = True
    return H + 1.1


def _hex_escuro(h, f=0.72):
    a = [int(h[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{max(0, min(255, round(x * f))):02x}" for x in a)


def loja_1926(nome, col, rng, L, D, p):
    p = dict(p); p.setdefault("loja", rng.choice(NOMES_LOJA_1926))
    return casarao(nome, col, rng, L, D, p)


def palacete(nome, col, rng, L, D, p):
    """Palacete eclético recuado: grade e portão de ferro na frente, jardim, escadaria, pórtico com colunas e mansarda."""
    mats = _mats_1926(rng, p); rec = p.get("recuo", 7.0)
    mat, cor = _parede(rng, p, p.get("cor", "#ecd9c0")); mold = M.pintura("#f6f0e2", rug=0.5)
    gr = M.grama("#5f8a3a", escala=2.0, seca=0.15); ferro = M.pintura("#1f2622", rug=0.35, metal=0.7)
    G.caixa(f"{nome}_jardim", (0.0, 0.0, 0.0), (rec, L, Z0 + 0.05), gr, col)["chao"] = True
    G.caixa(f"{nome}_caminho", (0.0, L / 2 - 1.0, 0.0), (rec, L / 2 + 1.0, Z0 + 0.07), M.concreto("#d8cfbd", placa_m=(0.5, 0.5)), col)["chao"] = True
    G.caixa(f"{nome}_mureta", (0.0, 0.0, 0.0), (0.35, L, Z0 + 0.6), M.reboco("#d9cdb4", desgaste=0.3), col)
    for k in range(int(L / 0.14)):   # grade de lanças
        yy = 0.07 + k * 0.14
        if abs(yy - L / 2) < 1.4:
            continue
        _s(G.cilindro(f"{nome}_lanca_{k}", (0.17, yy, Z0 + 0.6), 0.014, 1.5, ferro, col, lados=6))
    _s(G.caixa(f"{nome}_grade_trav", (0.15, 0.0, Z0 + 1.9), (0.19, L, Z0 + 1.96), ferro, col))
    for s in (-1, 1):
        G.caixa(f"{nome}_pilar_portao_{s}", (0.0, L / 2 + s * 1.5 - 0.25, 0.0), (0.45, L / 2 + s * 1.5 + 0.25, Z0 + 2.3), M.reboco("#e6dcc6", desgaste=0.3), col)
        _s(G.esfera(f"{nome}_pinha_{s}", (0.22, L / 2 + s * 1.5, Z0 + 2.45), 0.18, mold, col, sub=2))
    for k in range(18):   # portão aberto (duas folhas de lanças)
        yy = L / 2 - 1.25 + k * 0.14
        _s(G.cilindro(f"{nome}_portao_{k}", (0.18 + (0.6 if yy < L / 2 else 0.6) * 0.0, yy, Z0 + 0.1), 0.012, 2.0, ferro, col, lados=6))
    H1, H2 = 4.4, 4.2; Hb = Z0 + 0.9; H = Hb + H1 + H2
    G.caixa(f"{nome}_base", (rec - 0.3, 1.0, 0.0), (D, L - 1.0, Hb), M.reboco("#bfb19a", desgaste=0.5), col)
    G.caixa(f"{nome}_corpo", (rec, 1.2, Hb), (D, L - 1.2, H), mat, col)
    for k in range(5):   # escadaria
        G.caixa(f"{nome}_degrau_{k}", (rec - 2.2 + k * 0.4, L / 2 - 1.8, 0.0), (rec, L / 2 + 1.8, Z0 + 0.15 + k * 0.17), M.concreto("#e2dccf", placa_m=(0.4, 1.0)), col)
    F = PR.Face(nome + "_f", col, rng, mats)
    vid_q = M.emissor("#ffd9a0", 0.9)
    n = max(3, int((L - 2.4) / 2.6))
    for i in range(n):
        yc = 1.2 + (i + 0.5) * (L - 2.4) / n
        F.janela(yc, Hb + 0.5, 1.2, 2.6, peitoril=True, acesa=False, x=rec)
        F.janela(yc, Hb + H1 + 0.4, 1.15, 2.4, peitoril=False, acesa=False, x=rec)
        F.varanda(yc, Hb + H1 + 0.4, 1.6, 0.5, "grade")
    for o in col.objects:   # as varandas da Face foram feitas em x = 0: empurra para a fachada recuada
        if o.name.startswith(nome + "_f_laje") or o.name.startswith(nome + "_f_gc"):
            o.location.x += rec
    for s in (-1, 1):   # pórtico: 4 colunas e laje
        for c in (0.6, 1.8):
            G.cilindro(f"{nome}_col_{s}_{c}", (rec - 1.6, L / 2 + s * c, Hb), 0.2, H1 - 0.2, mold, col, lados=16)
    G.caixa(f"{nome}_portico", (rec - 2.0, L / 2 - 2.3, Hb + H1 - 0.2), (rec, L / 2 + 2.3, Hb + H1 + 0.15), mold, col)["suspenso"] = True
    G.caixa(f"{nome}_porta", (rec - 0.02, L / 2 - 0.8, Hb), (rec, L / 2 + 0.8, Hb + 3.1), _madeira_porta(rng), col)["suspenso"] = True
    G.caixa(f"{nome}_cornija", (rec - 0.35, 1.0, H - 0.2), (D, L - 1.0, H + 0.15), mold, col)["suspenso"] = True
    ard = M.pintura("#3d4248", rug=0.55, desgaste=0.3)
    PR._laje_inclinada(f"{nome}_mansarda", rec - 0.2, H + 0.1, rec + 2.4, H + 2.6, 1.2, L - 1.2, 0.08, ard, col)
    G.caixa(f"{nome}_mansarda_topo", (rec + 2.3, 1.2, H), (D, L - 1.2, H + 2.6), ard, col)["suspenso"] = True
    for i in range(n):   # lucarnas
        yc = 1.2 + (i + 0.5) * (L - 2.4) / n
        G.caixa(f"{nome}_lucarna_{i}", (rec + 0.6, yc - 0.45, H + 0.6), (rec + 1.6, yc + 0.45, H + 1.9), mold, col)["suspenso"] = True
        G.caixa(f"{nome}_lucarna_v_{i}", (rec + 0.58, yc - 0.3, H + 0.8), (rec + 0.6, yc + 0.3, H + 1.7), vid_q, col)["suspenso"] = True
    return H + 2.6


def cinema_1926(nome, col, rng, L, D, p):
    """Cinema de rua: fachada alta com painel central, marquise com lâmpadas, letreiro CINEMA, cartazes (painéis de cor)."""
    mats = _mats_1926(rng, p); F = PR.Face(nome + "_f", col, rng, mats)
    mat, cor = _parede(rng, p, p.get("cor", "#e2c48e")); mold = M.pintura("#f3ead6", rug=0.5)
    H = Z0 + 11.0
    G.caixa(f"{nome}_corpo", (0.0, 0.03, 0.0), (D, L - 0.03, H), mat, col)
    F.faixa(L / 2 - 1.6, L / 2 + 1.6, Z0 + 4.4, H + 1.6, mold, 0.25, "painel")
    for k in range(5):
        F.faixa(L / 2 - 1.3 + k * 0.65 - 0.08, L / 2 - 1.3 + k * 0.65 + 0.08, Z0 + 5.0, H + 1.2, M.pintura("#c99a4a", rug=0.4, metal=0.3), 0.33, "friso")
    for yy in (0.0, L - 0.6):
        F.faixa(yy, yy + 0.6, 0.0, H + 0.6, mold, 0.12, "torre")
    F.faixa(0.0, L, H - 0.2, H + 0.3, mold, 0.25, "cornija")
    G.caixa(F._id("letreiro"), (-0.55, L / 2 - 2.4, Z0 + 4.25), (-0.3, L / 2 + 2.4, Z0 + 5.15), M.pintura("#7a1f22", rug=0.45), col)["suspenso"] = True
    F.texto("CINEMA", L / 2, Z0 + 4.7, 0.72, M.emissor("#ffe2a0", 3.0), x=-0.57)
    G.caixa(F._id("marquise"), (-2.6, 0.3, Z0 + 3.4), (0.0, L - 0.3, Z0 + 3.75), M.pintura("#2a2a2e", rug=0.4, metal=0.4), col)["suspenso"] = True
    lamp = M.emissor("#fff0c0", 4.0)
    for k in range(int((L - 0.8) / 0.35)):
        o = _s(G.esfera(F._id("lampada"), (-2.62, 0.45 + k * 0.35, Z0 + 3.57), 0.05, lamp, col, sub=1)); o.lightgroup = "artificial"
    for k in range(3):
        F.janela(L / 2 - 1.5 + k * 1.5, Z0, 1.2, 2.8, peitoril=False, acesa=False, folhas=[M.emissor("#ffcf8a", 0.8)] * 2)
    for s in (-1, 1):   # cartazes (cores lisas e moldura dourada: o desenho entra no compositor quando aparecer de perto)
        yc = L / 2 + s * (L / 2 - 1.4)
        G.caixa(F._id("cartaz_m"), (-0.08, yc - 0.6, Z0 + 0.9), (0.0, yc + 0.6, Z0 + 2.7), M.pintura("#c99a4a", rug=0.3, metal=0.6), col)["suspenso"] = True
        G.caixa(F._id("cartaz"), (-0.1, yc - 0.52, Z0 + 0.98), (-0.07, yc + 0.52, Z0 + 2.62), M.pintura(rng.choice(["#2c3550", "#5a2a2a", "#2a4a3a"]), rug=0.6), col)["suspenso"] = True
    return H + 1.6


def casa_colonial(nome, col, rng, L, D, p):
    """Casa térrea colonial: paredes caiadas (ou coloridas) com barra, portas e janelas de madeira, beiral e telhado de duas águas."""
    mats = _mats_1926(rng, p); F = PR.Face(nome + "_f", col, rng, mats)
    cor = p.get("cor") or rng.choice(["#f2ece0", "#f2ece0", "#e8d9a8", "#cfd9c4", "#e6c3b0", "#c9d6dc"])
    mat = M.reboco(cor, desgaste=rng.uniform(0.5, 0.8), sujeira=0.6, detalhe=1.0)
    barra = rng.choice(["#3e6b8a", "#7a3a2a", "#3e6b4f", "#b0884a", "#5a5a5a"])
    Dc = min(D, 8.0); H = Z0 + p.get("altura", 3.5)
    G.caixa(f"{nome}_corpo", (0.0, 0.05, 0.0), (Dc, L - 0.05, H), mat, col)
    F.faixa(0.05, L - 0.05, 0.0, Z0 + 0.65, M.reboco(barra, desgaste=0.6, sujeira=0.6, detalhe=1.0), 0.03, "barra")
    for yy in (0.05, L - 0.3):
        F.faixa(yy, yy + 0.25, 0.0, H, M.reboco("#f6f2ea", desgaste=0.5), 0.05, "cunhal")
    mad = M.madeira("#6b4226", pintada=barra)
    n = max(2, int(L / 2.3)); porta_i = p.get("porta", n // 2)
    for i in range(n):
        yc = (i + 0.5) * L / n
        if i == porta_i:
            F.janela(yc, Z0, 1.15, 2.45, peitoril=False, acesa=False, folhas=[mad, mad])
        elif rng.random() < p.get("acesas", 0.0):     # à noite: luz de lamparina na janela
            F.janela(yc, Z0 + 0.95, 1.05, 1.35, peitoril=True, acesa=True)
        else:
            F.janela(yc, Z0 + 0.95, 1.05, 1.35, peitoril=True, acesa=False, folhas=[mad, mad])
    tel = M.telha_ceramica(rng.choice(["#a24a2a", "#b5532f", "#8f4a33"]), desgaste=0.6)
    xm = Dc / 2; zc = H + rng.uniform(1.6, 2.1); bei = 0.75
    PR._laje_inclinada(f"{nome}_tel_f", -bei, H - 0.25, xm, zc, -0.2, L + 0.2, 0.07, tel, col)
    PR._laje_inclinada(f"{nome}_tel_t", xm, zc, Dc + bei, H - 0.25, -0.2, L + 0.2, 0.07, tel, col)
    for yy in (0.05, L - 0.05):
        bm = bmesh.new(); vs = [bm.verts.new((0.0, yy, H)), bm.verts.new((Dc, yy, H)), bm.verts.new((xm, yy, zc - 0.05))]
        bm.faces.new(vs); me = bpy.data.meshes.new(f"{nome}_oitao{yy:.1f}"); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(me.name, me); o.data.materials.append(mat); col.objects.link(o); o["suspenso"] = True
        s = o.modifiers.new("esp", "SOLIDIFY"); s.thickness = 0.12
    if p.get("letreiro"):
        F.texto(p["letreiro"], L / 2, H - 0.42, 0.34, M.pintura("#3a2a1e", rug=0.5), x=-0.01)
    return zc


def venda_1926(nome, col, rng, L, D, p):
    """Venda de secos e molhados: casa colonial com portas largas abertas, interior escuro, sacos e banco na porta."""
    p = dict(p, letreiro="SECOS E MOLHADOS", porta=-1, cor=p.get("cor", "#e8d9a8"))
    zc = casa_colonial(nome, col, rng, L, D, p)
    mats = _mats_1926(rng, p); F = PR.Face(nome + "_v", col, rng, mats)
    esc = M.pintura("#2a2018", rug=0.8)
    for k, yc in enumerate((L * 0.3, L * 0.7)):
        F.janela(yc, Z0, 1.5, 2.6, peitoril=False, acesa=False, folhas=[esc, esc], x=-0.02)
        G.caixa(F._id("int"), (1.0, yc - 0.7, Z0), (1.05, yc + 0.7, Z0 + 2.5), M.emissor("#ffcf8a", 0.35), col)["suspenso"] = True
    saco = M.pintura("#d8c8a0", rug=0.95)
    for k, (dy, cor_g) in enumerate(((-0.5, "#efe9dc"), (0.0, "#3a2418"), (0.5, "#e9c64a"))):
        yy = L * 0.5 + dy
        G.cilindro(F._id("saco"), (-0.45, yy, Z0), 0.22, 0.55, saco, col, lados=12, raio_topo=0.24)
        _s(G.cilindro(F._id("grao"), (-0.45, yy, Z0 + 0.55), 0.2, 0.04, M.pintura(cor_g, rug=0.9), col, lados=12))
    return zc


def casebre(nome, col, rng, L, D, p):
    """Casebre de pau a pique: paredes de barro com a trama de madeira aparecendo, telhado de sapé, porta e janela de tábua."""
    barro = M.reboco("#a07a52", desgaste=0.9, sujeira=0.9, detalhe=1.0)
    Dc = min(D, 5.0); Lc = min(L, 6.0); y0 = (L - Lc) / 2; H = 2.5
    G.caixa(f"{nome}_corpo", (0.0, y0, 0.0), (Dc, y0 + Lc, H), barro, col)
    mad = M.madeira("#5a3a22")
    for k in range(int(Lc / 0.5)):
        _s(G.caixa(f"{nome}_vara_{k}", (-0.02, y0 + 0.25 + k * 0.5, 0.0), (0.0, y0 + 0.3 + k * 0.5, H), mad, col))
    for zz in (0.8, 1.7):
        _s(G.caixa(f"{nome}_trav_{zz}", (-0.025, y0, zz), (0.0, y0 + Lc, zz + 0.05), mad, col))
    tab = M.madeira("#6a4a2e")
    _s(G.caixa(f"{nome}_porta", (-0.04, y0 + Lc * 0.3 - 0.45, 0.0), (0.0, y0 + Lc * 0.3 + 0.45, 1.95), tab, col))
    _s(G.caixa(f"{nome}_janela", (-0.04, y0 + Lc * 0.72 - 0.4, 1.0), (0.0, y0 + Lc * 0.72 + 0.4, 1.65), tab, col))
    sap = palha(); xm = Dc / 2; zc = H + 1.7
    PR._laje_inclinada(f"{nome}_sape_f", -0.7, H - 0.35, xm, zc, y0 - 0.5, y0 + Lc + 0.5, 0.25, sap, col)
    PR._laje_inclinada(f"{nome}_sape_t", xm, zc, Dc + 0.7, H - 0.35, y0 - 0.5, y0 + Lc + 0.5, 0.25, sap, col)
    for yy in (y0, y0 + Lc):
        bm = bmesh.new(); vs = [bm.verts.new((0.0, yy, H)), bm.verts.new((Dc, yy, H)), bm.verts.new((xm, yy, zc - 0.1))]
        bm.faces.new(vs); me = bpy.data.meshes.new(f"{nome}_oitao{yy:.1f}"); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(me.name, me); o.data.materials.append(barro); col.objects.link(o); o["suspenso"] = True
        s = o.modifiers.new("esp", "SOLIDIFY"); s.thickness = 0.12
    return zc


def fabrica_1926(nome, col, rng, L, D, p):
    """Fábrica de tijolo: fachada com janelas altas em arco (retangulares com verga), telhado em serra, portão e placa."""
    mats = _mats_1926(rng, p); F = PR.Face(nome + "_f", col, rng, mats)
    tij = M.tijolo("#9a4a32", desgaste=0.6, sujeira=0.7); H = Z0 + 9.0
    G.caixa(f"{nome}_corpo", (0.0, 0.05, 0.0), (D, L - 0.05, H), tij, col)
    mold = M.concreto("#cfc6b4", placa_m=(1.0, 0.3), desgaste=0.6)
    n = max(3, int(L / 3.2)); yp = p.get("y_portao", L / 2)
    for i in range(n):
        yc = (i + 0.5) * L / n
        if abs(yc - yp) < 2.4:
            continue
        for z in (Z0 + 1.2, Z0 + 5.2):
            F.janela(yc, z, 1.6, 2.8, peitoril=True, acesa=False, folhas=[M.vidro("#3a4650", 0.1)] * 2)
            F.faixa(yc - 0.95, yc + 0.95, z + 2.85, z + 3.15, mold, 0.08, "verga")
    F.faixa(0.0, L, H - 0.3, H + 0.2, mold, 0.15, "cornija")
    ferro = M.pintura("#2a2f2c", rug=0.45, metal=0.6, desgaste=0.5)
    G.caixa(F._id("vao"), (0.0, yp - 2.0, 0.0), (0.06, yp + 2.0, Z0 + 4.0), M.pintura("#1a1612", rug=0.9), col)["suspenso"] = True
    for k in range(int(4.0 / 0.16)):
        _s(G.cilindro(F._id("grade"), (-0.08, yp - 1.95 + k * 0.16, Z0), 0.018, 3.6, ferro, col, lados=6))
    _s(G.caixa(F._id("grade_t"), (-0.1, yp - 2.0, Z0 + 3.5), (-0.06, yp + 2.0, Z0 + 3.6), ferro, col))
    G.caixa(F._id("placa"), (-0.14, yp + 2.3, Z0 + 1.4), (-0.1, yp + 3.5, Z0 + 2.0), M.pintura("#efe6cc", rug=0.6), col)["suspenso"] = True
    F.texto("PRECISA-SE", yp + 2.9, Z0 + 1.7, 0.16, M.pintura("#2a1a14", rug=0.5), x=-0.15)
    vid = M.vidro("#5a6a74", 0.15); tel = M.chapa_ondulada("#6a6a66", passo_m=0.12, desgaste=0.6, metal=0.2)
    k = 0; x = 0.0
    while x < D - 0.1:
        PR._laje_inclinada(f"{nome}_serra_{k}", x, H, x + 3.0, H + 1.8, 0.05, L - 0.05, 0.06, tel, col)
        _s(G.caixa(f"{nome}_serra_v_{k}", (x + 2.98, 0.05, H), (x + 3.02, L - 0.05, H + 1.8), vid, col))
        x += 3.0; k += 1
    for j, (cx, cy) in enumerate(p.get("chamines", [(D * 0.7, L * 0.25), (D * 0.4, L * 0.8)])):
        G.cilindro(f"{nome}_chamine_{j}", (cx, cy, 0.0), 1.2, H + 16.0, tij, col, lados=24, raio_topo=0.85)
        _s(G.cilindro(f"{nome}_chamine_anel_{j}", (cx, cy, H + 15.4), 1.0, 0.6, mold, col, lados=24))
    return H + 1.8


PR.ESTILOS.update({"casarao": casarao, "loja_1926": loja_1926, "palacete": palacete, "cinema_1926": cinema_1926,
                   "casa_colonial": casa_colonial, "venda_1926": venda_1926, "casebre": casebre, "fabrica_1926": fabrica_1926})


# ====================================================================== igreja, praça, campinho, café
@componente("igreja_colonial")
def igreja_colonial(ctx, p, rng, col):
    """Igreja de cidade pequena com a frente voltada para −y, centro da frente em (x, y)."""
    x, y = p["x"], p["y"]; W, Pf, H = 11.0, 20.0, 9.5
    cal = M.reboco("#f4efe4", desgaste=0.5, sujeira=0.5, detalhe=1.0); cor = M.reboco(p.get("cor", "#3e6b8a"), desgaste=0.5); tel = M.telha_ceramica("#a24a2a")
    G.caixa("igr_corpo", (x - W / 2, y, 0.0), (x + W / 2, y + Pf, H), cal, col)
    for s in (-1, 1):
        tx = x + s * (W / 2 - 1.5)
        G.caixa(f"igr_torre_{s}", (tx - 1.6, y - 0.3, 0.0), (tx + 1.6, y + 3.0, H + 5.0), cal, col)
        _s(G.caixa(f"igr_torre_c_{s}", (tx - 1.75, y - 0.45, H + 5.0), (tx + 1.75, y + 3.15, H + 5.4), cor, col))
        _s(G.cilindro(f"igr_coruchéu_{s}", (tx, y + 1.35, H + 5.4), 1.7, 3.0, tel, col, lados=4, raio_topo=0.05)).rotation_euler = (0, 0, math.radians(45))
        _s(G.caixa(f"igr_sino_v_{s}", (tx - 0.6, y - 0.32, H + 2.2), (tx + 0.6, y - 0.3, H + 4.2), M.pintura("#20242a", rug=0.9), col))
        for zz in (0.0, H):
            _s(G.caixa(f"igr_cunhal_{s}_{zz}", (tx - 1.65, y - 0.35, zz), (tx + 1.65, y - 0.3, zz + 0.35), cor, col))
    bm = bmesh.new(); vs = [bm.verts.new((x - W / 2 + 3.0, y - 0.1, H)), bm.verts.new((x + W / 2 - 3.0, y - 0.1, H)), bm.verts.new((x, y - 0.1, H + 3.2))]
    bm.faces.new(vs); me = bpy.data.meshes.new("igr_frontao"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("igr_frontao", me); o.data.materials.append(cal); col.objects.link(o); o["suspenso"] = True
    s = o.modifiers.new("esp", "SOLIDIFY"); s.thickness = 0.4
    _s(G.caixa("igr_cruz_v", (x - 0.1, y - 0.2, H + 3.2), (x + 0.1, y, H + 5.0), cor, col))
    _s(G.caixa("igr_cruz_h", (x - 0.6, y - 0.2, H + 4.1), (x + 0.6, y, H + 4.3), cor, col))
    _s(G.caixa("igr_porta", (x - 1.1, y - 0.06, 0.0), (x + 1.1, y, 3.6), M.madeira("#5a3a22", pintada="#2f4f6b"), col))
    _s(G.caixa("igr_moldura", (x - 1.35, y - 0.12, 0.0), (x + 1.35, y - 0.05, 3.9), cor, col))
    for s in (-1, 1):
        _s(G.caixa(f"igr_janela_{s}", (x + s * 1.9 - 0.5, y - 0.06, 5.0), (x + s * 1.9 + 0.5, y, 6.6), M.madeira("#5a3a22", pintada="#2f4f6b"), col))
    PR._laje_inclinada("igr_tel_e", x - W / 2 - 0.6, H - 0.2, x, H + 3.0, y + 0.2, y + Pf + 0.5, 0.08, tel, col).rotation_euler = (0, 0, 0)
    PR._laje_inclinada("igr_tel_d", x, H + 3.0, x + W / 2 + 0.6, H - 0.2, y + 0.2, y + Pf + 0.5, 0.08, tel, col)
    G.caixa("igr_adro", (x - 8.0, y - 4.0, 0.0), (x + 8.0, y, 0.25), M.concreto("#c9c0ae", placa_m=(0.8, 0.8), desgaste=0.6), col)["chao"] = True


@componente("coreto")
def coreto(ctx, p, rng, col):
    x, y = p["x"], p["y"]; r = p.get("raio", 3.2); n = 8
    base = M.reboco("#efe6d4", desgaste=0.4); ferro = M.pintura("#e9e2d0", rug=0.4, metal=0.3); tel = M.pintura(p.get("cor_teto", "#3e6b4f"), rug=0.5, metal=0.4)
    pts = [(x + r * math.cos(2 * math.pi * k / n + math.pi / 8), y + r * math.sin(2 * math.pi * k / n + math.pi / 8)) for k in range(n)]
    G.prisma("coreto_base", pts, 0.0, 1.1, base, col)
    G.caixa("coreto_degrau1", (x - 0.9, y - r - 0.7, 0.0), (x + 0.9, y - r + 0.3, 0.38), base, col)
    G.caixa("coreto_degrau2", (x - 0.9, y - r - 0.35, 0.0), (x + 0.9, y - r + 0.3, 0.74), base, col)
    for k, (px, py) in enumerate(pts):
        cx, cy = x + (px - x) * 0.92, y + (py - y) * 0.92
        _s(G.cilindro(f"coreto_col_{k}", (cx, cy, 1.1), 0.07, 3.0, ferro, col, lados=10))
        qx, qy = pts[(k + 1) % n]; qx, qy = x + (qx - x) * 0.92, y + (qy - y) * 0.92
        if k != 6:   # vão da escada
            _s(G.cilindro_eixo(f"coreto_gc_{k}", (cx, cy, 2.0), (qx, qy, 2.0), 0.03, ferro, col))
        _s(G.cilindro_eixo(f"coreto_friso_{k}", (cx, cy, 3.9), (qx, qy, 3.9), 0.05, ferro, col))
    _s(G.cilindro("coreto_teto", (x, y, 4.05), r * 1.12, 1.8, tel, col, lados=8, raio_topo=0.12)).rotation_euler = (0, 0, math.pi / 8)
    _s(G.cilindro("coreto_beiral", (x, y, 3.95), r * 1.14, 0.12, ferro, col, lados=8)).rotation_euler = (0, 0, math.pi / 8)
    _s(G.esfera("coreto_pinha", (x, y, 5.95), 0.18, ferro, col, sub=2))


@componente("chafariz")
def chafariz(ctx, p, rng, col):
    x, y = p["x"], p["y"]; ped = M.concreto("#cfc6b4", placa_m=(0.5, 0.5), desgaste=0.5)
    G.cilindro("chaf_bacia", (x, y, 0.0), 1.8, 0.6, ped, col, lados=32)
    _s(G.cilindro("chaf_agua", (x, y, 0.5), 1.62, 0.04, M.vidro("#5a7f8f", 0.3), col, lados=32))
    _s(G.cilindro("chaf_coluna", (x, y, 0.5), 0.25, 1.3, ped, col, lados=16, raio_topo=0.18))
    _s(G.cilindro("chaf_taca", (x, y, 1.8), 0.7, 0.2, ped, col, lados=24, raio_topo=0.8))


@componente("mesas_cafe")
def mesas_cafe(ctx, p, rng, col):
    """Mesas redondas de mármore com pé de ferro e cadeiras de madeira curvada. lista [[x, y], ...]; cadeiras a ±0,62 m em y."""
    mar = M.concreto("#ece6da", placa_m=(1.0, 1.0), desgaste=0.2); ferro = M.pintura("#1f2224", rug=0.4, metal=0.6); mad = M.madeira("#5a3520")
    for k, (x, y) in enumerate(p["lista"]):
        z = p.get("z", Z0)
        G.cilindro(f"mesa_pe_{k}", (x, y, z), 0.22, 0.05, ferro, col, lados=12)
        _s(G.cilindro(f"mesa_haste_{k}", (x, y, z + 0.05), 0.03, 0.68, ferro, col, lados=8))
        _s(G.cilindro(f"mesa_tampo_{k}", (x, y, z + 0.73), 0.38, 0.03, mar, col, lados=24))
        _s(G.cilindro(f"xicara_{k}", (x + 0.1, y + 0.05, z + 0.76), 0.04, 0.06, M.pintura("#f4f1ea", rug=0.3), col, lados=12))
        for s in (-1, 1):
            cy = y + s * 0.62
            for dx in (-0.17, 0.17):
                for dy in (-0.17, 0.17):
                    G.cilindro(f"cad_pe_{k}_{s}_{dx}_{dy}", (x + dx, cy + dy, z), 0.018, 0.46, mad, col, lados=6)
            _s(G.cilindro(f"cad_ass_{k}_{s}", (x, cy, z + 0.46), 0.22, 0.04, mad, col, lados=16))
            _s(G.caixa(f"cad_enc_{k}_{s}", (x - 0.18, cy + s * 0.18 - 0.015, z + 0.5), (x + 0.18, cy + s * 0.18 + 0.015, z + 0.92), mad, col))


@componente("traves")
def traves(ctx, p, rng, col):
    """Duas traves de madeira (campinho), ao longo de y: gols em y0 e y1, centradas em x."""
    x = p["x"]; mad = M.pintura("#f1ece0", rug=0.7, desgaste=0.6)
    for k, y in enumerate((p["y0"], p["y1"])):
        for s in (-1, 1):
            G.cilindro(f"trave_{k}_{s}", (x + s * 2.5, y, 0.0), 0.06, 2.2, mad, col, lados=10)
        _s(G.cilindro_eixo(f"travessao_{k}", (x - 2.5, y, 2.2), (x + 2.5, y, 2.2), 0.06, mad, col))


def _morro(x, y, morros):
    return sum(h * math.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (r * r)) for cx, cy, h, r in morros)


@componente("cafezal")
def cafezal(ctx, p, rng, col):
    """Morros (soma de gaussianas) cobertos de fileiras de café ao longo de x; terreiro de terra e caminho."""
    x0, y0, x1, y1 = p["area"]; morros = p.get("morros", [[0, 60, 14, 40], [-50, 90, 22, 45], [55, 100, 18, 40]])
    pl = p.get("plano")      # [cx, cy, r]: chão plano (terreiro e casa-sede) que sobe suave até os morros
    alt = (lambda x, y: _morro(x, y, morros) * min(1.0, max(0.0, (math.hypot(x - pl[0], y - pl[1]) - pl[2]) / 18.0)) ** 2) if pl else (lambda x, y: _morro(x, y, morros))
    o = _grade("cafezal_chao", x0, y0, x1, y1, 120, 120, alt, M.terra("#8a5a3a"), col, liso=True)
    o["chao"] = True
    variantes = []     # 3 pés de café: esfera alongada, deformada por ruído (copa irregular, mais alta que larga)
    for vi in range(3):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=9, radius=1.0)
        fa = [rng.uniform(0, 6.28) for _ in range(6)]
        for v in bm.verts:
            x_, y_, z_ = v.co
            n = 1.0 + 0.16 * math.sin(3 * x_ + fa[0]) * math.cos(2 * y_ + fa[1]) + 0.12 * math.sin(4 * z_ + fa[2] + 2 * x_) + 0.08 * math.cos(5 * y_ + fa[3] - 3 * z_)
            afina = 1.0 - 0.25 * max(0.0, z_)      # copa mais estreita em cima
            v.co = (x_ * n * afina, y_ * n * afina, z_ * n)
        me = bpy.data.meshes.new(f"pe_cafe_{vi}"); bm.to_mesh(me); bm.free(); me.materials.append(None)
        for f in me.polygons:
            f.use_smooth = True
        variantes.append(me)
    mats = [cafe_folha(c) for c in ("#2f5a2a", "#36652e", "#29502a")]
    passo = p.get("passo", 2.4); esp = p.get("espaco", 1.15); livres = p.get("livres", [])
    y = y0 + 1.0; i = 0
    while y < y1:
        x = x0 + rng.uniform(0, esp)
        while x < x1:
            if not any(a <= x <= c and b <= y <= d for a, b, c, d in livres):
                r = rng.uniform(0.6, 0.75)
                ob = bpy.data.objects.new(f"cafe_{i}", variantes[rng.randrange(3)]); col.objects.link(ob)
                ob.location = (x, y + rng.uniform(-0.1, 0.1), alt(x, y) + r * 1.25)
                ob.scale = (r * 0.9, r * 0.8, r * 1.5); ob.rotation_euler = (0, 0, rng.uniform(0, 6.28))
                ob.material_slots[0].link = "OBJECT"; ob.material_slots[0].material = mats[i % 3]
                ob["suspenso"] = True; i += 1
            x += esp * rng.uniform(0.9, 1.1)
        y += passo


@componente("casario_1926")
def casario_1926(ctx, p, rng, col):
    """Casario distante de 1926 (3 objetos por casa): térreas e sobrados caiados/pastel com telhado cerâmico, sem caixa d'água."""
    x0, x1, y0, y1 = p["x0"], p["x1"], p["y0"], p["y1"]; q = p.get("quadra", 24.0); rua = p.get("rua", 7.0)
    chao = M.terra("#8f7a5e") if p.get("terra") else M.concreto("#8f897c", placa_m=(3.0, 3.0), desgaste=0.8, sujeira=0.7)
    G.caixa(p.get("nome", "casario") + "_chao", (x0, y0, -0.06), (x1, y1, -0.01), chao, col)["chao"] = True
    cores = ["#f2ece0", "#e8d9a8", "#cfd9c4", "#e6c3b0", "#c9d6dc", "#ece2cf", "#e3b98f", "#f0e2c4"]
    tels = [M.telha_ceramica(c) for c in ("#a24a2a", "#b5532f", "#8f4a33")]
    mats = [M.reboco(PR._tinta_real(c, 0.3), desgaste=0.6, detalhe=0.5) for c in cores]
    alto = p.get("p_sobrado", 0.3); i = 0; xx = x0
    while xx < x1 - 4:
        yy = y0
        while yy < y1 - 4:
            if any(a <= xx <= c and b <= yy <= d for a, b, c, d in p.get("livres", [])):
                yy += rng.uniform(5.5, 9.0); continue
            w = rng.uniform(5.5, 9.0); d = rng.uniform(6.0, 9.0); h = rng.uniform(3.4, 4.2) if rng.random() > alto else rng.uniform(7.2, 8.4)
            G.caixa(f"c26_{i}", (xx, yy, 0.0), (xx + d, yy + w - 0.25, h), rng.choice(mats), col)
            xm = xx + d / 2; tel = rng.choice(tels)
            PR._laje_inclinada(f"c26_{i}_ta", xx - 0.4, h - 0.1, xm, h + 1.7, yy - 0.15, yy + w - 0.1, 0.06, tel, col)
            PR._laje_inclinada(f"c26_{i}_tb", xm, h + 1.7, xx + d + 0.4, h - 0.1, yy - 0.15, yy + w - 0.1, 0.06, tel, col)
            i += 1; yy += w
            if (yy - y0) % q < w:
                yy += rua
        xx += rng.uniform(9.0, 11.0)
        if (xx - x0) % q < 10:
            xx += rua


@componente("piso_praca")
def piso_praca(ctx, p, rng, col):
    """Praça: piso de pedra portuguesa (x0..x1 × y0..y1, topo em 0,15) com 4 canteiros de grama, meio-fio, e as ruas de
    paralelepípedo em volta (largura 'rua') até as calçadas das quadras."""
    x0, x1, y0, y1 = p["x0"], p["x1"], p["y0"], p["y1"]; w = p.get("rua", 8.0)
    G.caixa("praca_rua", (x0 - w - 3.0, y0 - w - 3.0, -0.05), (x1 + w + 3.0, y1 + w + 3.0, 0.0), paralelepipedo(), col)["chao"] = True
    calc = M.calcada_portuguesa(onda_m=1.2, desgaste=0.35, sujeira=0.35)
    G.caixa("praca_piso", (x0, y0, 0.0), (x1, y1, Z0), calc, col)["chao"] = True
    for k, (a, b, c, d) in enumerate(((x0 - w - 3.0, y0 - w - 3.0, x0 - w, y1 + w + 3.0), (x1 + w, y0 - w - 3.0, x1 + w + 3.0, y1 + w + 3.0),
                                      (x0 - w, y0 - w - 3.0, x1 + w, y0 - w), (x0 - w, y1 + w, x1 + w, y1 + w + 3.0))):
        G.caixa(f"praca_calc_q{k}", (a, b, 0.0), (c, d, Z0), M.concreto("#b9b1a2", placa_m=(0.6, 0.6), desgaste=0.6, sujeira=0.5), col)["chao"] = True
    gr = M.grama("#5f8a3a", escala=2.0, seca=0.2); mf = M.concreto("#d9d2c2", placa_m=(1.0, 0.3), desgaste=0.4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            a, b = sorted((sx * 4.6, sx * (x1 - 2.6))); c, d = sorted((sy * 4.6, sy * (y1 - 2.6)))
            G.caixa(f"canteiro_{sx}_{sy}", (a, c, Z0), (b, d, Z0 + 0.08), gr, col)["suspenso"] = True
            for (q0, q1) in (((a - 0.1, c - 0.1, Z0), (b + 0.1, c, Z0 + 0.14)), ((a - 0.1, d, Z0), (b + 0.1, d + 0.1, Z0 + 0.14)),
                             ((a - 0.1, c, Z0), (a, d, Z0 + 0.14)), ((b, c, Z0), (b + 0.1, d, Z0 + 0.14))):
                _s(G.caixa(f"meiofio_c_{sx}_{sy}_{q0[0]:.1f}_{q0[1]:.1f}", q0, q1, mf, col))
