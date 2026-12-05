"""Cenografia — DETALHE URBANO no nível das referências (v22, 05/12/2026).

Pedido do diretor: "mantenha os detalhes de todos os cenários igual aos vídeos de referência". A referência v22
tem portas de aço pichadas, cartazes colados nas paredes e nos postes, faixas/estandartes coloridos e muita
"sujeira de rua" pequena. Este componente roda DEPOIS das fachadas, postes e calçadas e aplica, por cima do que já
existe:
- pichação GENÉRICA (formas, bolhas, setas, respingos e escorridos; NENHUMA letra, nome ou marca) nas portas de
  enrolar, rodapés e muretas, sempre na face voltada para a rua (decidido por raio: o lado aberto);
- cartazes colados (papel com blocos de cor e faixas que imitam texto ilegível, cantos rasgados) em pilares,
  postes e paredes, em grupos sobrepostos;
- estandartes de tecido nos postes (dois tons, forma geométrica simples);
- sujeira no chão das calçadas: manchas, papéis, tampinhas (decalques rentes ao piso).
Texturas geradas aqui (numpy + OpenCV), por semente, sem arquivo externo e sem texto: o QA de textos da cena
não muda. Tudo é marcado "suspenso" (decalque/peça presa, não apoiada no chão).
params: semente (int), p_pichacao (0.75), cartazes (n grupos, 14), estandartes (bool), sujeira (n, 40),
        alvos_pichacao (lista de pedaços de nome), area (x0, y0, x1, y1: só aplica dentro dela)."""
import math
import numpy as np, cv2
import bpy
from mathutils import Vector
from cenografia.nucleo.registro import componente

PICHO = [(232, 62, 140), (40, 190, 220), (250, 200, 40), (120, 220, 80), (250, 120, 40), (160, 90, 230), (240, 240, 240), (30, 30, 34)]
PAPEL = [(238, 232, 214), (250, 214, 70), (236, 96, 70), (90, 170, 220), (250, 250, 246), (120, 200, 140), (240, 150, 190)]
TECIDO = [((200, 40, 50), (250, 210, 60)), ((30, 90, 170), (245, 245, 240)), ((40, 150, 90), (250, 220, 70)), ((120, 50, 160), (250, 170, 60))]


# ------------------------------------------------------------------ texturas (RGBA float, origem embaixo como o Blender)
def _imagem(nome, rgba):
    h, w = rgba.shape[:2]
    im = bpy.data.images.new(nome, w, h, alpha=True)
    im.pixels.foreach_set(np.flipud(rgba).astype(np.float32).ravel())
    im.pack()
    return im


def _tex_pichacao(rng, w=512, h=320):
    """Bolhas e traços grossos com contorno escuro, brilho e escorridos: lê como pichação, sem nenhuma letra."""
    a = np.zeros((h, w, 4), np.float32)
    cor = PICHO[rng.randrange(len(PICHO) - 2)]; cor2 = PICHO[rng.randrange(len(PICHO))]
    base = np.zeros((h, w), np.uint8); n = rng.randint(3, 6)
    x = rng.randint(30, 80)
    for i in range(n):                      # "bolhas" encadeadas (forma de tag, sem letra)
        cx = x + rng.randint(30, 70); cy = h // 2 + rng.randint(-50, 50)
        ax, ay = rng.randint(28, 60), rng.randint(40, 90)
        cv2.ellipse(base, (cx, cy), (ax, ay), rng.uniform(-30, 30), 0, 360, 255, -1)
        x = cx + ax // 2
        if x > w - 90:
            break
    for i in range(rng.randint(1, 3)):      # setas/traços
        p0 = (rng.randint(20, w - 20), rng.randint(40, h - 40)); p1 = (rng.randint(20, w - 20), rng.randint(40, h - 40))
        cv2.line(base, p0, p1, 255, rng.randint(14, 26), cv2.LINE_AA)
    contorno = cv2.dilate(base, np.ones((13, 13), np.uint8))
    luz = cv2.erode(base, np.ones((15, 15), np.uint8)); luz = np.roll(luz, (-6, -6), (0, 1))
    m_c = contorno > 127; m_b = base > 127; m_l = (luz > 127) & m_b
    a[m_c, :3] = np.array((25, 22, 30)) / 255; a[m_c, 3] = 0.95
    a[m_b, :3] = np.array(cor) / 255
    # degradê de duas cores dentro da forma (spray)
    yy = np.linspace(0, 1, h)[:, None] * np.ones((1, w))
    mix = np.clip(yy * 1.4 - 0.2, 0, 1)[m_b][:, None]
    a[m_b, :3] = a[m_b, :3] * (1 - mix * 0.6) + np.array(cor2) / 255 * mix * 0.6
    a[m_l, :3] = np.minimum(1.0, a[m_l, :3] * 0.5 + 0.55)
    # escorridos
    ys, xs = np.nonzero(m_b)
    for _ in range(rng.randint(3, 8)):
        k = rng.randrange(len(xs)); x0, y0 = xs[k], ys[k]
        comp = rng.randint(20, 90); larg = rng.randint(2, 4)
        y1 = min(h - 1, y0 + comp); a[y0:y1, max(0, x0 - larg):x0 + larg, :3] = np.array(cor) / 255; a[y0:y1, max(0, x0 - larg):x0 + larg, 3] = 0.9
    # spray: borda com respingos e falhas
    ruido = cv2.GaussianBlur(np.array([[rng.random() for _ in range(w // 8)] for _ in range(h // 8)], np.float32), (3, 3), 0)
    ruido = cv2.resize(ruido, (w, h))
    a[..., 3] *= np.clip(0.55 + ruido * 0.7, 0, 1)
    return a


def _tex_cartaz(rng, w=300, h=420):
    """Cartaz de papel: fundo, bloco de cor, 'título' grosso e faixas finas que imitam texto ilegível; canto rasgado."""
    a = np.ones((h, w, 4), np.float32)
    fundo = np.array(PAPEL[rng.randrange(len(PAPEL))]) / 255; a[..., :3] = fundo
    tinta = np.array(rng.choice([(30, 30, 40), (180, 30, 40), (20, 60, 140), (20, 110, 60)])) / 255
    img = (a[..., :3] * 255).astype(np.uint8).copy()
    t = tuple(int(c * 255) for c in tinta)
    if rng.random() < 0.6:                      # bloco de imagem (círculo, faixa, retângulo)
        c2 = PAPEL[rng.randrange(len(PAPEL))]
        if rng.random() < 0.5:
            cv2.circle(img, (w // 2, int(h * 0.42)), rng.randint(60, 110), c2, -1, cv2.LINE_AA)
        else:
            cv2.rectangle(img, (20, int(h * 0.25)), (w - 20, int(h * 0.62)), c2, -1)
    y = 24
    for k in range(2):                          # "título": barras grossas
        cv2.rectangle(img, (22, y), (w - rng.randint(22, 90), y + 26), t, -1); y += 36
    y = int(h * 0.68)
    while y < h - 24:                           # "texto": faixas finas de comprimentos variados
        cv2.rectangle(img, (24, y), (w - rng.randint(24, 120), y + 6), t, -1); y += 14
    a[..., :3] = img / 255.0
    # envelhecido: manchas e amarelado
    mancha = cv2.resize(np.array([[rng.random() for _ in range(8)] for _ in range(11)], np.float32), (w, h))
    a[..., :3] *= (0.82 + 0.18 * mancha[..., None]); a[..., 2] *= 0.93
    # rasgo num canto (alfa 0 num polígono irregular)
    m = np.ones((h, w), np.uint8)
    if rng.random() < 0.7:
        cx, cy = rng.choice([(0, 0), (w, 0), (0, h), (w, h)])
        pts = [(cx, cy)] + [(int(cx + (rng.uniform(40, 140)) * (1 if cx == 0 else -1) * math.cos(t_)),
                             int(cy + (rng.uniform(40, 160)) * (1 if cy == 0 else -1) * math.sin(t_))) for t_ in np.linspace(0, math.pi / 2, 7)]
        cv2.fillPoly(m, [np.array(pts, np.int32)], 0)
    a[..., 3] = m.astype(np.float32)
    return a


def _tex_estandarte(rng, w=200, h=520):
    c1, c2 = TECIDO[rng.randrange(len(TECIDO))]
    img = np.zeros((h, w, 3), np.uint8); img[:] = c1
    cv2.rectangle(img, (0, int(h * 0.7)), (w, h), c2, -1)
    forma = rng.randrange(3)
    if forma == 0:
        cv2.circle(img, (w // 2, int(h * 0.35)), 60, c2, -1, cv2.LINE_AA)
    elif forma == 1:
        pts = np.array([(w // 2 + 70 * math.cos(math.pi / 2 + k * 4 * math.pi / 5), int(h * 0.35) - 70 * math.sin(math.pi / 2 + k * 4 * math.pi / 5)) for k in range(5)], np.int32)
        cv2.fillPoly(img, [pts], c2, cv2.LINE_AA)
    else:
        cv2.rectangle(img, (40, int(h * 0.2)), (w - 40, int(h * 0.5)), c2, -1)
    a = np.ones((h, w, 4), np.float32); a[..., :3] = img / 255.0
    yy = np.linspace(0, 1, h)[:, None]; a[..., :3] *= (0.85 + 0.15 * np.cos(np.linspace(0, 6 * math.pi, w))[None, :, None] * 0.5 + 0.075)
    return a


def _tex_sujeira(rng, w=256, h=256):
    a = np.zeros((h, w, 4), np.float32)
    tipo = rng.randrange(3)
    if tipo == 0:   # mancha escura (óleo, água suja)
        m = np.zeros((h, w), np.float32)
        for _ in range(5):
            cv2.circle(m, (rng.randint(60, 196), rng.randint(60, 196)), rng.randint(20, 70), 1.0, -1)
        m = cv2.GaussianBlur(m, (41, 41), 0); a[..., :3] = (0.08, 0.07, 0.06); a[..., 3] = m * 0.55
    elif tipo == 1:  # papel amassado / folheto
        c = np.array(PAPEL[rng.randrange(len(PAPEL))]) / 255
        pts = np.array([(rng.randint(70, 186), rng.randint(70, 186)) for _ in range(6)], np.int32)
        m = np.zeros((h, w), np.uint8); cv2.fillConvexPoly(m, cv2.convexHull(pts), 1)
        a[m > 0, :3] = c; a[m > 0, 3] = 1.0
    else:            # tampinhas, bitucas e cascalho
        for _ in range(rng.randint(6, 14)):
            x, y = rng.randint(10, w - 10), rng.randint(10, h - 10); r = rng.randint(3, 7)
            c = rng.choice([(0.8, 0.75, 0.6), (0.7, 0.15, 0.1), (0.85, 0.85, 0.85), (0.35, 0.3, 0.25)])
            cv2.circle(a, (x, y), r, (*c, 1.0), -1, cv2.LINE_AA)
    return a


def _material(nome, im, rug=0.75, emissao=0.0):
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = im; tex.interpolation = "Linear"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"]); nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    bsdf.inputs["Roughness"].default_value = rug
    if emissao > 0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"]); bsdf.inputs["Emission Strength"].default_value = emissao
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    try:
        m.blend_method = "HASHED"
    except Exception:
        pass
    return m


def _quad(nome, centro, u, v, mat, col):
    """Retângulo centrado em 'centro' com semi-eixos u e v (vetores do mundo), UV 0–1."""
    c = Vector(centro); u = Vector(u); v = Vector(v)
    vs = [c - u - v, c + u - v, c + u + v, c - u + v]
    me = bpy.data.meshes.new(nome); me.from_pydata([tuple(p) for p in vs], [], [(0, 1, 2, 3)]); me.update()
    uv = me.uv_layers.new(name="UVMap")
    for i, (s, t) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = (s, t)
    o = bpy.data.objects.new(nome, me); o.data.materials.append(mat); col.objects.link(o); o["suspenso"] = True
    return o


# ------------------------------------------------------------------ geometria dos alvos
def _caixa_mundo(o):
    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = Vector((min(c.x for c in cs), min(c.y for c in cs), min(c.z for c in cs)))
    hi = Vector((max(c.x for c in cs), max(c.y for c in cs), max(c.z for c in cs)))
    return lo, hi


def _face_rua(cena, dg, lo, hi):
    """Face vertical da caixa voltada para o lado aberto (rua). Devolve (ponto na face, normal, eixo tangente) ou None."""
    d = hi - lo
    eixo = 0 if d.x < d.y else 1                     # eixo fino = normal
    if min(d.x, d.y) > 0.6:                          # caixa grossa (prédio): usa o eixo fino mesmo assim
        pass
    c = (lo + hi) / 2; melhor = None
    for s in (-1, 1):
        n = Vector((s, 0, 0)) if eixo == 0 else Vector((0, s, 0))
        meia = (d.x if eixo == 0 else d.y) / 2
        p = c + n * (meia + 0.03); p.z = lo.z + min(1.2, d.z * 0.5)
        hit, loc, *_ = cena.ray_cast(dg, p, n, distance=3.0)
        livre = 3.0 if not hit else (loc - p).length
        if melhor is None or livre > melhor[0]:
            melhor = (livre, s, n, meia)
    if melhor[0] < 1.2:
        return None
    _, s, n, meia = melhor
    t = Vector((0, 1, 0)) if eixo == 0 else Vector((1, 0, 0))
    return c + n * (meia + 0.006), n, t, (d.y if eixo == 0 else d.x)


def _dentro(area, p):
    return area is None or (area[0] <= p.x <= area[2] and area[1] <= p.y <= area[3])


@componente("detalhe_urbano")
def detalhe_urbano(ctx, p, rng, col):
    bpy.context.view_layer.update()
    cena = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
    area = p.get("area")
    alvos = p.get("alvos_pichacao", ["porta_enr", "rodape", "mureta"])
    objs = [o for o in cena.objects if o.type == "MESH"]
    n_tex = {"p": 0, "c": 0, "e": 0, "s": 0}
    mats_p = [_material(f"v22_picho_{k}", _imagem(f"v22_picho_{k}", _tex_pichacao(rng))) for k in range(p.get("variacoes", 8))]
    mats_c = [_material(f"v22_cartaz_{k}", _imagem(f"v22_cartaz_{k}", _tex_cartaz(rng)), rug=0.85) for k in range(10)]
    mats_e = [_material(f"v22_estand_{k}", _imagem(f"v22_estand_{k}", _tex_estandarte(rng)), rug=0.9) for k in range(4)]
    mats_s = [_material(f"v22_suj_{k}", _imagem(f"v22_suj_{k}", _tex_sujeira(rng)), rug=0.9) for k in range(6)]
    # 1) pichação nas portas de aço, rodapés e muretas (face da rua)
    for o in objs:
        if not any(a in o.name for a in alvos) or rng.random() > p.get("p_pichacao", 0.75):
            continue
        lo, hi = _caixa_mundo(o)
        if not _dentro(area, (lo + hi) / 2) or hi.z - lo.z < 0.4:
            continue
        f = _face_rua(cena, dg, lo, hi)
        if f is None:
            continue
        c, n, t, larg = f
        h = hi.z - lo.z
        w = min(larg * rng.uniform(0.55, 0.9), 3.2); hh = min(h * rng.uniform(0.45, 0.8), w * 0.62)
        cc = c + t * rng.uniform(-(larg - w) / 2, (larg - w) / 2); cc.z = lo.z + rng.uniform(0.15, max(0.16, h - hh - 0.1)) + hh / 2
        _quad(f"v22_picho_{o.name}", cc, t * (w / 2), Vector((0, 0, hh / 2)), rng.choice(mats_p), col); n_tex["p"] += 1
    # 2) cartazes em pilares, postes e paredes do térreo
    cands = [o for o in objs if any(a in o.name for a in ("pilar", "poste_a_", "poste_b_", "_terreo", "_rodape")) and _dentro(area, sum(_caixa_mundo(o), Vector()) / 2)]
    rng.shuffle(cands)
    for o in cands[:p.get("cartazes", 14)]:
        lo, hi = _caixa_mundo(o)
        if "poste_" in o.name:          # poste: os cartazes dão a volta na face voltada para a calçada/rua
            c0 = (lo + hi) / 2; n = Vector((1 if c0.x < 0 else -1, 0, 0)); t = Vector((0, 1, 0))
            c = c0 + n * ((hi.x - lo.x) / 2 + 0.006); larg = hi.y - lo.y
        else:
            f = _face_rua(cena, dg, lo, hi)
            if f is None:
                continue
            c, n, t, larg = f
        for k in range(rng.randint(2, 5)):
            w = min(0.30, larg * 0.45) * rng.uniform(0.85, 1.15); hh = w * 1.4
            cc = c + t * rng.uniform(-max(0.0, larg / 2 - w), max(0.0, larg / 2 - w)) + n * 0.002 * k
            cc.z = rng.uniform(1.2, 2.0)
            ang = math.radians(rng.uniform(-6, 6)); tu = t * math.cos(ang) + Vector((0, 0, 1)) * math.sin(ang); tv = Vector((0, 0, 1)) * math.cos(ang) - t * math.sin(ang)
            _quad(f"v22_cartaz_{o.name}_{k}", cc, tu * (w / 2), tv * (hh / 2), rng.choice(mats_c), col); n_tex["c"] += 1
    # 3) estandartes nos postes (dois por poste, presos num braço curto)
    if p.get("estandartes", True):
        for o in objs:
            if not (o.name.startswith("poste_a_") or o.name.startswith("poste_b_")):
                continue
            if any(k in o.name for k in ("cruzeta", "iso", "braco", "lum", "led", "trafo", "num")):
                continue
            lo, hi = _caixa_mundo(o)
            if not _dentro(area, (lo + hi) / 2):
                continue
            c0 = (lo + hi) / 2; s = 1 if c0.x < 0 else -1
            for k, (yo, z0) in enumerate(((-0.3, 4.3), (0.3, 4.3))):
                c = Vector((c0.x + s * 0.12, c0.y + yo * 1.6, z0 + 0.75))
                _quad(f"v22_estand_{o.name}_{k}", c, Vector((0, 0.26, 0)), Vector((0, 0, 0.72)), rng.choice(mats_e), col); n_tex["e"] += 1
                bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.6, location=(c.x, c.y, z0 + 1.48), rotation=(math.radians(90), 0, 0))
                b = bpy.context.active_object; b.name = f"v22_haste_{o.name}_{k}"; b["suspenso"] = True
                for cc_ in b.users_collection:
                    cc_.objects.unlink(b)
                col.objects.link(b)
    # 4) sujeira rente ao piso das calçadas
    faixas = p.get("faixas_sujeira", [])
    for i in range(p.get("sujeira", 40) if faixas else 0):
        fx0, fy0, fx1, fy1 = faixas[rng.randrange(len(faixas))]
        x, y = rng.uniform(fx0, fx1), rng.uniform(fy0, fy1)
        hit, loc, *_ = cena.ray_cast(dg, Vector((x, y, 3.0)), Vector((0, 0, -1)), distance=5.0)
        if not hit:
            continue
        r = rng.uniform(0.15, 0.5); a = rng.uniform(0, math.pi)
        _quad(f"v22_suj_{i}", (x, y, loc.z + 0.004), (r * math.cos(a), r * math.sin(a), 0), (-r * math.sin(a), r * math.cos(a), 0), rng.choice(mats_s), col)
        n_tex["s"] += 1
    ctx.setdefault("detalhe_v22", n_tex)
    print("detalhe_urbano:", n_tex, flush=True)


@componente("entulho_muro")
def entulho_muro(ctx, p, rng, col):
    """O que sobra de um muro derrubado: tocos do muro, blocos de concreto e tijolos espalhados ao longo da linha y,
    e poeira assentada (decalque claro). params: y, x0, x1, espessura (1,4), altura_tocos (0–1,6), n_blocos (220)."""
    from cenografia.nucleo import geometria as G, materiais as M
    y, x0, x1, e = p["y"], p["x0"], p["x1"], p.get("espessura", 1.4)
    conc = M.concreto("#b9b2a5", placa_m=(1.2, 0.8), desgaste=0.7, sujeira=0.6)
    tij = M.tijolo("#a5532f", desgaste=0.5)
    x = x0
    while x < x1:                                   # tocos irregulares que ficaram de pé
        w = rng.uniform(1.0, 3.0); hz = rng.uniform(0.15, p.get("altura_tocos", 1.6))
        if abs(x + w / 2 - p.get("passagem_x", 0.0)) > p.get("passagem_l", 3.6):   # a rua fica livre (as pessoas passam)
            G.caixa(f"ent_toco_{x:.1f}", (x, y, 0.0), (x + w, y + e, hz), conc, col, chanfro=0.04)
        x += w + rng.uniform(0.0, 0.6)
    for i in range(p.get("n_blocos", 220)):        # blocos e tijolos caídos dos dois lados
        bx = rng.uniform(x0, x1); by = y + e / 2 + rng.gauss(0, 2.2)
        if abs(bx - p.get("passagem_x", 0.0)) < p.get("passagem_l", 3.6) * 0.7 and rng.random() < 0.8:
            continue
        s = rng.uniform(0.15, 0.7) if rng.random() < 0.6 else rng.uniform(0.18, 0.25)
        mat = conc if s > 0.3 else tij
        o = G.caixa(f"ent_bloco_{i}", (-s / 2, -s * 0.35, 0.0), (s / 2, s * 0.35, s * rng.uniform(0.35, 0.7)), mat, col, chanfro=0.015)
        o.location = (bx, by, 0.0); o.rotation_euler = (0.0, 0.0, rng.uniform(0, math.pi))
    return None
