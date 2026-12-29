"""Cenografia — PÁTINA de fachada e chão no nível das referências (MS01, 09/12/2026).

Pedido do diretor (09/12/2026): "colocar mais texturas no cenário, fazer ele com a melhor edição de cenário possível
com detalhes igual as referências". As fachadas tinham cor chapada e limpa; nas referências (v22, v23, v24) a parede
tem manchas, escorridos de chuva, umidade no pé, reboco descascado mostrando tijolo, rachaduras e fuligem; o chão tem
rachaduras, chicletes, folhas e manchas de óleo.

Este componente roda DEPOIS de tudo e só ACRESCENTA decalques (quadriláteros com textura de alfa, rentes à
superfície), achados por raio: um decalque só entra se os quatro cantos e o centro caem na MESMA parede (nada
flutuando no vão de porta nem passando da quina). Texturas geradas aqui (numpy + OpenCV), por semente, sem arquivo
externo e sem texto (o QA de textos não muda). Não altera nenhum componente existente.

params:
  faces   lista de [eixo ("x"|"y"), sentido (+1|-1), origem (coord. fixa de onde o raio parte), a0, a1 (faixa no outro
          eixo), z_max]; o raio vai no sentido dado, procurando a parede a até `alcance` m.
  alcance (6.0), passo (1.1 m entre amostras ao longo da face), densidade (1.0, multiplica as probabilidades),
  chao    lista de [x0, y0, x1, y1, tipo ("calcada"|"rua")] e n_chao (220)."""
import math, os, json
import numpy as np, cv2
import bpy
from mathutils import Vector
from cenografia.nucleo.registro import componente
from cenografia.componentes.detalhe_v22 import _imagem, _material

EXCLUI = ("folha", "mol", "grade", "_ac", "acg", "toldo", "txt", "porta", "vidro", "letreiro", "v22_", "pat_", "placa",
          "cortina", "persiana", "lum", "veic", "carro", "arv", "copa", "tronco", "banco", "vaso", "lixeira", "poste")


# ------------------------------------------------------------------ texturas (linha 0 = topo; _imagem vira para o Blender)
def _ruido(rng, w, h, celula, oitavas=3):
    out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0.0
    for o in range(oitavas):
        c = max(2, celula // (2 ** o))
        g = np.array([[rng.random() for _ in range(w // c + 2)] for _ in range(h // c + 2)], np.float32)
        out += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); tot += amp; amp *= 0.5
    out /= tot
    return (out - out.min()) / (out.max() - out.min() + 1e-6)


def _borda_suave(h, w, m=0.18):
    """Alfa que some nas bordas do quadrilátero (decalque sem recorte reto)."""
    y = np.linspace(0, 1, h)[:, None]; x = np.linspace(0, 1, w)[None, :]
    fy = np.clip(np.minimum(y, 1 - y) / m, 0, 1); fx = np.clip(np.minimum(x, 1 - x) / m, 0, 1)
    return (fy * fx) ** 0.8


def tex_mancha(rng, w=256, h=256):
    """Mancha grande e suave (sujeira, poluição, sol): quebra a cor chapada da parede."""
    n = _ruido(rng, w, h, 64); n2 = _ruido(rng, w, h, 16)
    a = np.zeros((h, w, 4), np.float32)
    tom = rng.choice([(0.20, 0.17, 0.14), (0.16, 0.16, 0.15), (0.24, 0.20, 0.15), (0.55, 0.52, 0.46)])   # o último: desbotado claro
    a[..., :3] = tom
    a[..., 3] = np.clip((n - 0.35) * 1.6, 0, 1) ** 1.4 * (0.55 + 0.45 * n2) * _borda_suave(h, w, 0.3) * rng.uniform(0.22, 0.34)
    return a


def tex_escorrido(rng, w=192, h=512):
    """Escorridos de chuva/ferrugem descendo de um peitoril ou da platibanda."""
    a = np.zeros((h, w, 4), np.float32); m = np.zeros((h, w), np.float32)
    for _ in range(rng.randint(5, 12)):
        x = rng.randint(6, w - 6); larg = rng.uniform(2, 9); comp = rng.uniform(0.35, 1.0) * h
        ys = np.arange(int(comp))
        xx = (x + np.cumsum(np.array([rng.uniform(-0.6, 0.6) for _ in ys]))).astype(int).clip(0, w - 1)
        for yy, xc in zip(ys, xx):
            f = (1 - yy / comp) ** 0.7
            m[yy, max(0, int(xc - larg / 2)):int(xc + larg / 2) + 1] = np.maximum(m[yy, max(0, int(xc - larg / 2)):int(xc + larg / 2) + 1], f)
    m = cv2.GaussianBlur(m, (0, 0), 2.2)
    faixa = np.clip(1 - np.linspace(0, 1, h) / 0.08, 0, 1)[:, None] * 0.7            # mancha escura logo abaixo da beirada
    m = np.maximum(m, faixa * (0.6 + 0.4 * _ruido(rng, w, h, 24)))
    ferr = rng.random() < 0.3
    a[..., :3] = (0.30, 0.17, 0.08) if ferr else (0.12, 0.11, 0.10)
    a[..., 3] = np.clip(m, 0, 1) * rng.uniform(0.32, 0.5) * _borda_suave(h, w, 0.08)
    return a


def tex_umidade(rng, w=512, h=160):
    """Umidade subindo do pé da parede: faixa escura esverdeada com a borda de cima irregular e a linha de maré."""
    n = _ruido(rng, w, 8, 40)[0]
    topo = (0.35 + 0.5 * n) * h                                         # altura da mancha em cada coluna (px a partir de baixo)
    y = (h - 1 - np.arange(h))[:, None].astype(np.float32)              # 0 embaixo
    dentro = np.clip((topo[None, :] - y) / 10.0, 0, 1)
    mare = np.exp(-((y - topo[None, :]) / 3.0) ** 2) * 0.6
    tex = _ruido(rng, w, h, 12)
    a = np.zeros((h, w, 4), np.float32)
    a[..., :3] = np.dstack([0.15 + 0.03 * tex, 0.16 + 0.03 * tex, 0.11 + 0.02 * tex])
    a[..., 3] = np.clip(dentro * (0.42 + 0.25 * tex) + mare * 0.35, 0, 0.75) * _borda_suave(h, w, 0.06)[..., :] ** 0.3
    return a


def tex_descascado(rng, w=256, h=256):
    """Reboco caído mostrando tijolo (ou bloco cinza), com a borda do reboco clara e a sombra embaixo."""
    n = _ruido(rng, w, h, 48)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
    m = ((n * 0.9 + (1 - r) * 0.9) > 0.95).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    a = np.zeros((h, w, 4), np.float32)
    tijolo = rng.random() < 0.7
    if tijolo:
        base = np.zeros((h, w, 3), np.float32); bh = 22; bw = 52
        cor = np.array(rng.choice([(0.62, 0.30, 0.18), (0.70, 0.36, 0.22), (0.55, 0.26, 0.16)]), np.float32)
        for i in range(h // bh + 1):
            off = (bw // 2) * (i % 2)
            for j in range(-1, w // bw + 2):
                c = cor * rng.uniform(0.85, 1.12)
                cv2.rectangle(base, (j * bw + off + 2, i * bh + 2), (j * bw + off + bw - 2, i * bh + bh - 2), tuple(float(v) for v in c), -1)
        base[(base.sum(2) == 0)] = (0.62, 0.60, 0.55)                # argamassa
    else:
        t = _ruido(rng, w, h, 10)
        base = np.dstack([0.55 + 0.1 * t, 0.54 + 0.1 * t, 0.50 + 0.1 * t])
    a[..., :3] = base * (0.85 + 0.15 * _ruido(rng, w, h, 8))[..., None]
    borda = cv2.dilate(m, np.ones((7, 7), np.uint8)) - m
    sombra = np.roll(m, -4, 0) & (1 - m)                               # borda de cima do buraco faz sombra para baixo
    a[m > 0, 3] = 1.0
    a[sombra > 0, :3] = (0.10, 0.09, 0.08); a[sombra > 0, 3] = 0.55
    a[(borda > 0) & (sombra == 0), :3] = (0.92, 0.90, 0.84); a[(borda > 0) & (sombra == 0), 3] = 0.85
    return a


def tex_rachadura(rng, w=512, h=512, chao=False):
    """Rachadura fina ramificada (parede ou piso)."""
    m = np.zeros((h, w), np.uint8)

    def galho(x, y, ang, comp, esp):
        for _ in range(int(comp)):
            ang += rng.uniform(-0.35, 0.35)
            nx, ny = x + math.cos(ang) * 4, y + math.sin(ang) * 4
            cv2.line(m, (int(x), int(y)), (int(nx), int(ny)), 255, max(1, int(esp)), cv2.LINE_AA)
            x, y = nx, ny; esp *= 0.985
            if rng.random() < 0.05 and esp > 1.2:
                galho(x, y, ang + rng.choice([-1, 1]) * rng.uniform(0.5, 1.1), comp * 0.4, esp * 0.7)
            if not (0 < x < w and 0 < y < h):
                break
    galho(rng.uniform(0.2, 0.4) * w, rng.uniform(0.1, 0.3) * h, rng.uniform(0.9, 1.6) if not chao else rng.uniform(0, 6.28), rng.randint(70, 120), rng.uniform(2.5, 4))
    a = np.zeros((h, w, 4), np.float32); a[..., :3] = (0.09, 0.08, 0.07)
    a[..., 3] = cv2.GaussianBlur(m.astype(np.float32) / 255, (3, 3), 0) * 0.85
    return a


def tex_fuligem(rng, w=256, h=256):
    """Fuligem/escurecido acima de porta, exaustor ou luminária: mais forte embaixo, some para cima."""
    y = np.linspace(0, 1, h)[:, None]                                   # linha 0 = topo; 1 embaixo
    x = np.linspace(-1, 1, w)[None, :]
    m = np.clip(y ** 1.6 * (1 - x ** 2) * (0.6 + 0.4 * _ruido(rng, w, h, 32)), 0, 1)
    a = np.zeros((h, w, 4), np.float32); a[..., :3] = (0.08, 0.07, 0.07); a[..., 3] = m * 0.5
    return a


def tex_chiclete(rng, w=256, h=256):
    a = np.zeros((h, w, 4), np.float32)
    for _ in range(rng.randint(10, 26)):
        x, y = rng.randint(8, w - 8), rng.randint(8, h - 8); r = rng.randint(3, 8)
        c = rng.choice([(0.18, 0.18, 0.19), (0.28, 0.27, 0.26), (0.12, 0.12, 0.13)])
        cv2.circle(a, (x, y), r, (*c, 0.8), -1, cv2.LINE_AA)
    return a


def tex_folhas(rng, w=256, h=256):
    a = np.zeros((h, w, 4), np.float32)
    for _ in range(rng.randint(6, 16)):
        x, y = rng.randint(14, w - 14), rng.randint(14, h - 14)
        c = rng.choice([(0.55, 0.36, 0.12), (0.62, 0.48, 0.18), (0.35, 0.42, 0.16), (0.45, 0.25, 0.10)])
        cv2.ellipse(a, (x, y), (rng.randint(6, 11), rng.randint(3, 5)), rng.uniform(0, 180), 0, 360, (*c, 1.0), -1, cv2.LINE_AA)
    return a


def tex_oleo(rng, w=256, h=256):
    n = _ruido(rng, w, h, 40)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot(xx - w / 2, yy - h / 2) / (w / 2)
    m = np.clip((n * 0.8 + (1 - r)) - 0.85, 0, 1) * 2.5
    a = np.zeros((h, w, 4), np.float32); a[..., :3] = (0.05, 0.05, 0.06); a[..., 3] = np.clip(m, 0, 0.7)
    return a



# ------------------------------------------------------------------ desgaste no MATERIAL das paredes
# Os decalques só cabem em parede lisa; fachada de loja é cheia de recortes (pilar, vitrine, moldura), e no teste de
# 09/12/2026 só 99 decalques couberam em ~400 m de fachada. O desgaste no material cobre TODA parede por igual:
# manchas grandes de poluição, escorridos verticais de chuva, umidade subindo do pé da parede com linha de maré e
# granulado. Só nas faces verticais (normal horizontal), em coordenadas de MUNDO (nada se repete de parede a parede).
MATS_PAREDE = ("reboco", "tijolo", "pastilha", "concreto", "azulejo", "pintura", "concreto_aparente", "chapa")
_SUJOS = {}


def _desgastar(mat, forca):
    if mat.name in _SUJOS:
        return _SUJOS[mat.name]
    m = mat.copy(); m.name = mat.name + "_pat"; nt = m.node_tree
    b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None:
        _SUJOS[mat.name] = mat; return mat
    N = lambda tipo, **kw: _no(nt, tipo, **kw)
    L = nt.links.new
    ent = b.inputs["Base Color"]
    if ent.is_linked:
        base = ent.links[0].from_socket
    else:
        rgb = N("ShaderNodeRGB"); rgb.outputs[0].default_value = tuple(ent.default_value); base = rgb.outputs[0]
    geo = N("ShaderNodeNewGeometry")
    pos = N("ShaderNodeSeparateXYZ"); L(geo.outputs["Position"], pos.inputs["Vector"])
    nrm = N("ShaderNodeSeparateXYZ"); L(geo.outputs["Normal"], nrm.inputs["Vector"])
    ab = N("ShaderNodeMath", operation="ABSOLUTE"); L(nrm.outputs["Z"], ab.inputs[0])
    vert = N("ShaderNodeMath", operation="SUBTRACT"); vert.inputs[0].default_value = 1.0; L(ab.outputs[0], vert.inputs[1])
    vert2 = N("ShaderNodeMath", operation="POWER"); L(vert.outputs[0], vert2.inputs[0]); vert2.inputs[1].default_value = 4.0

    def ruido(escala_xyz, escala, det, rug=0.6):
        mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = escala_xyz; L(geo.outputs["Position"], mp.inputs["Vector"])
        r = N("ShaderNodeTexNoise", Scale=escala, Detail=det, Roughness=rug); L(mp.outputs["Vector"], r.inputs["Vector"])
        return r.outputs["Factor"]

    def faixa(fac, a, b_, ate=1.0):
        mr = N("ShaderNodeMapRange", clamp=True); mr.inputs["From Min"].default_value = a; mr.inputs["From Max"].default_value = b_
        mr.inputs["To Min"].default_value = 0.0; mr.inputs["To Max"].default_value = ate; L(fac, mr.inputs["Value"]); return mr.outputs["Result"]

    def vezes(*fs):
        out = fs[0]
        for f in fs[1:]:
            mm = N("ShaderNodeMath", operation="MULTIPLY")
            for i, v in enumerate((out, f)):
                if isinstance(v, (int, float)):
                    mm.inputs[i].default_value = v
                else:
                    L(v, mm.inputs[i])
            out = mm.outputs[0]
        return out

    def mistura(a, cor, fac, modo="MULTIPLY"):
        mx = N("ShaderNodeMix", data_type="RGBA", blend_type=modo); L(fac, mx.inputs["Factor"]); L(a, mx.inputs[6])
        mx.inputs[7].default_value = (*cor, 1.0); return mx.outputs[2]

    c = base
    # 1) manchas grandes de poluição/sol (tom sujo, ~1–3 m)
    c = mistura(c, (0.46, 0.41, 0.35), vezes(faixa(ruido((1, 1, 1), 0.45, 6.0), 0.47, 0.66), vert2.outputs[0], 0.8 * forca))
    # 2) escorridos verticais (ruído esticado em z), mais fortes logo abaixo de beirais (topo do andar: z mód 3 m)
    esc = faixa(ruido((2.2, 2.2, 0.09), 1.0, 5.0, 0.55), 0.53, 0.68)
    c = mistura(c, (0.45, 0.43, 0.40), vezes(esc, vert2.outputs[0], 0.62 * forca))
    # 3) umidade no pé da parede (0–0,9 m, borda irregular) com linha de maré mais escura
    borda = vezes(ruido((1, 1, 0.2), 1.6, 3.0), 0.55)
    alt = N("ShaderNodeMath", operation="SUBTRACT"); L(pos.outputs["Z"], alt.inputs[0]); L(borda, alt.inputs[1])
    umi = faixa(alt.outputs[0], 0.62, 0.12)
    c = mistura(c, (0.36, 0.40, 0.31), vezes(umi, vert2.outputs[0], 0.85 * forca))
    # 4) granulado fino e respingos (quebra a cor chapada de perto)
    c = mistura(c, (0.74, 0.72, 0.68), vezes(faixa(ruido((1, 1, 1), 18.0, 4.0, 0.7), 0.42, 0.72), vert2.outputs[0], 0.7 * forca))
    L(c, ent)
    _SUJOS[mat.name] = m
    return m


def _no(nt, tipo, **kw):
    no = nt.nodes.new(tipo)
    for k, v in kw.items():
        if k in no.inputs:
            no.inputs[k].default_value = v
        else:
            setattr(no, k, v)
    return no


def desgastar_paredes(forca=1.0):
    n = 0
    for o in list(bpy.data.objects):
        if o.type != "MESH" or any(k in o.name.lower() for k in EXCLUI) or not o.material_slots:
            continue
        for sl in o.material_slots:
            mt = sl.material
            if mt is None or mt.name.endswith("_pat") or not mt.use_nodes:
                continue
            raiz = mt.name.split(".")[0].lower()
            if not any(raiz.startswith(k) for k in MATS_PAREDE) or raiz.startswith("pintura_auto"):
                continue
            novo = _desgastar(mt, forca)
            if novo is not mt:
                if sl.link == "OBJECT":
                    sl.material = novo
                else:
                    o.data.materials[sl.slot_index] = novo
                n += 1
    return n


# ------------------------------------------------------------------ colocação
def _quad(nome, centro, u, v, mat, col):
    c = Vector(centro); u = Vector(u); v = Vector(v)
    vs = [c - u - v, c + u - v, c + u + v, c - u + v]
    me = bpy.data.meshes.new(nome); me.from_pydata([tuple(p) for p in vs], [], [(0, 1, 2, 3)]); me.update()
    uv = me.uv_layers.new(name="UVMap")
    for i, (s, t) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = (s, t)
    o = bpy.data.objects.new(nome, me); o.data.materials.append(mat); col.objects.link(o); o["suspenso"] = True
    return o


def _parede(cena, dg, origem, d, alcance):
    hit, loc, nrm, _, obj, _ = cena.ray_cast(dg, origem, d, distance=alcance)
    if not hit or obj is None or any(k in obj.name.lower() for k in EXCLUI):
        return None
    if nrm.dot(-d) < 0.9:                                                # só superfície de frente para o raio
        return None
    return loc, obj


def _cabe(cena, dg, eixo, s, pos_face, a, z, w, h, d, alcance):
    """Os 4 cantos e o centro caem na mesma parede, à mesma profundidade (±6 cm)."""
    pontos = [(a, z), (a - w / 2, z - h / 2), (a + w / 2, z - h / 2), (a - w / 2, z + h / 2), (a + w / 2, z + h / 2)]
    prof = None
    for aa, zz in pontos:
        o = Vector((pos_face, aa, zz)) if eixo == "x" else Vector((aa, pos_face, zz))
        r = _parede(cena, dg, o, d, alcance)
        if r is None:
            return None
        pr = r[0].x if eixo == "x" else r[0].y
        if prof is None:
            prof = pr
        elif abs(pr - prof) > 0.06:
            return None
    return prof


@componente("patina")
def patina(ctx, p, rng, col):
    bpy.context.view_layer.update()
    cena = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
    _SUJOS.clear()
    n_sujos = desgastar_paredes(p.get("forca_material", 1.0)) if p.get("forca_material", 1.0) > 0 else 0
    print("patina: material desgastado em", n_sujos, "faces de objeto", flush=True)
    dens = p.get("densidade", 1.0); alcance = p.get("alcance", 6.0); passo = p.get("passo", 1.1)
    nv = p.get("variacoes", 6)
    mats = {
        "mancha": [_material(f"pat_mancha_{k}", _imagem(f"pat_mancha_{k}", tex_mancha(rng)), rug=0.9) for k in range(nv)],
        "escorrido": [_material(f"pat_esc_{k}", _imagem(f"pat_esc_{k}", tex_escorrido(rng)), rug=0.9) for k in range(nv)],
        "umidade": [_material(f"pat_umi_{k}", _imagem(f"pat_umi_{k}", tex_umidade(rng)), rug=0.95) for k in range(nv)],
        "descascado": [_material(f"pat_desc_{k}", _imagem(f"pat_desc_{k}", tex_descascado(rng)), rug=0.95) for k in range(nv)],
        "rachadura": [_material(f"pat_rach_{k}", _imagem(f"pat_rach_{k}", tex_rachadura(rng)), rug=0.9) for k in range(nv)],
        "fuligem": [_material(f"pat_ful_{k}", _imagem(f"pat_ful_{k}", tex_fuligem(rng)), rug=0.9) for k in range(3)],
        "rach_chao": [_material(f"pat_rchao_{k}", _imagem(f"pat_rchao_{k}", tex_rachadura(rng, chao=True)), rug=0.9) for k in range(nv)],
        "chiclete": [_material(f"pat_chic_{k}", _imagem(f"pat_chic_{k}", tex_chiclete(rng)), rug=0.6) for k in range(3)],
        "folhas": [_material(f"pat_folha_{k}", _imagem(f"pat_folha_{k}", tex_folhas(rng)), rug=0.8) for k in range(4)],
        "oleo": [_material(f"pat_oleo_{k}", _imagem(f"pat_oleo_{k}", tex_oleo(rng)), rug=0.7) for k in range(3)],
    }
    # (tipo, prob., faixa de z do centro, largura, altura)
    regras = [("umidade", 0.6, None, (1.2, 2.6), (0.35, 0.9)),
              ("mancha", 0.65, (0.8, 9.0), (1.5, 3.4), (1.2, 2.8)),
              ("escorrido", 0.5, (1.6, 10.5), (0.35, 1.0), (0.9, 2.4)),
              ("descascado", 0.24, (0.5, 3.2), (0.25, 0.8), (0.22, 0.6)),
              ("rachadura", 0.22, (0.5, 6.0), (0.5, 1.3), (0.5, 1.3)),
              ("fuligem", 0.14, (2.4, 3.6), (1.0, 2.0), (0.8, 1.4))]
    n = {k: 0 for k in mats}; _log = []; _rej = []
    for eixo, s, origem, a0, a1, zmax in p.get("faces", []):
        d = Vector((s, 0, 0)) if eixo == "x" else Vector((0, s, 0))
        a = a0 + rng.uniform(0, passo)
        while a < a1:
            for tipo, prob, zf, wf, hf in regras:
                if rng.random() > prob * dens:
                    continue
                w, h = rng.uniform(*wf), rng.uniform(*hf)
                if tipo == "umidade":
                    z = None
                    o = Vector((origem, a, 0.5)) if eixo == "x" else Vector((a, origem, 0.5))
                    hb, lb, *_ = cena.ray_cast(dg, o + d * 0.2 + Vector((0, 0, 0.5)), Vector((0, 0, -1)), distance=3.0)
                    chao = lb.z if hb else 0.15
                    z = chao + h / 2 + 0.01
                else:
                    if zf[0] >= zmax:
                        continue
                    z = rng.uniform(zf[0], min(zf[1], zmax))
                aa = a + rng.uniform(-passo / 2, passo / 2)
                prof = _cabe(cena, dg, eixo, s, origem, aa, z, w, h, d, alcance)
                if prof is None:
                    w, h = w * 0.6, h * 0.6
                    prof = _cabe(cena, dg, eixo, s, origem, aa, z, w, h, d, alcance)
                if prof is None:
                    continue
                off = -s * (0.004 + 0.0015 * (n[tipo] % 4))                     # rente à parede, do lado da rua
                if eixo == "x":
                    c = (prof + off, aa, z); u = (0, -s * w / 2, 0)
                else:
                    c = (aa, prof + off, z); u = (s * w / 2, 0, 0)
                _quad(f"pat_{tipo}_{n[tipo]}", c, u, (0, 0, h / 2), rng.choice(mats[tipo]), col); n[tipo] += 1
                _log.append((tipo, round(c[0], 2), round(c[1], 2), round(z, 2), round(w, 2), round(h, 2)))
            a += passo
    # chão: rachaduras, chicletes, folhas, óleo (rente ao piso, só sobre calçada ou asfalto de verdade)
    zonas = p.get("chao", [])
    for i in range(int(p.get("n_chao", 220) * dens) if zonas else 0):
        x0, y0, x1, y1, tz = zonas[rng.randrange(len(zonas))]
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        hit, loc, nrm, _, obj, _ = cena.ray_cast(dg, Vector((x, y, 3.0)), Vector((0, 0, -1)), distance=5.0)
        if not hit or loc.z > 0.25 or nrm.z < 0.95 or (obj is not None and any(k in obj.name.lower() for k in ("veic", "carro", "v22_", "pat_"))):
            continue
        tipo = rng.choices(["rach_chao", "chiclete", "folhas", "oleo"], weights=[3, 3, 2, 0] if tz == "calcada" else [3, 0, 1, 2])[0]
        r = {"rach_chao": rng.uniform(0.5, 1.4), "chiclete": rng.uniform(0.35, 0.7), "folhas": rng.uniform(0.3, 0.6), "oleo": rng.uniform(0.4, 1.1)}[tipo]
        ang = rng.uniform(0, math.pi)
        _quad(f"pat_{tipo}_{n[tipo]}", (x, y, loc.z + 0.003 + 0.0007 * (i % 5)), (r * math.cos(ang), r * math.sin(ang), 0),
              (-r * math.sin(ang), r * math.cos(ang), 0), rng.choice(mats[tipo]), col)
        n[tipo] += 1
    if os.environ.get("PATINA_LOG"):
        json.dump(_log, open(os.environ["PATINA_LOG"], "w"))
    ctx.setdefault("patina", n)
    print("patina:", n, flush=True)
