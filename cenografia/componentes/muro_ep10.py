"""Cenografia — kit do EP10 ("a cidade dividida por um muro"), escala humana (Dudu 1,72 m).

Peças (metros):
- muro_gigante   muro de concreto que corta a cidade (plano y = y, de x0 a x1), 16 m de altura: painéis com juntas,
                 pilares, manchas de chuva e de umidade, capa no topo e uma PORTA pequena de chapa (1,0 × 2,05 m).
- buracos        buracos na pista: borda de asfalto quebrado, fundo de brita escura e, em alguns, poça d'água.
- casa_simples   estilo de lote para a `fachada_quadra` (registrado em predios.ESTILOS): casa térrea de periferia,
                 reboco gasto ou tijolo aparente, portão de chapa, janela com grade, telhado de fibrocimento ou
                 cerâmico, caixa-d'água azul e, em algumas, a laje com o 2º andar por terminar (tijolo e ferros).
- nuvem          nuvem 3D (blocos arredondados deformados, branco macio).
- escada_ouro    escada reta de ouro (degraus de 0,18 × 0,32 m) com guarda-corpo de balaústres e corrimão.
- mansao         mansão de mármore: base, 2 pavimentos, pórtico de colunas, janelas altas acesas, frisos de ouro,
                 platibanda com balaústres; muro baixo de mármore com portão e grade de ouro.
- piso_nuvens    chão de nuvens (plano branco com relevo macio) + blocos de nuvem na borda.
- sala_luxo      sala de mármore: piso de placas polidas, paredes creme com frisos de ouro, lustre aceso, sofá de
                 couro, lareira e quadro (moldura de ouro, tela abstrata). O ocupante do sofá NÃO é modelado: é a
                 silhueta 2D do compositor (a narração deixa a identidade em aberto).
Nada aqui tem texto 3D.
"""
import math
import bpy, bmesh
from cenografia.nucleo.registro import componente
from cenografia.nucleo import geometria as G, materiais as M
from cenografia.nucleo.materiais import lin, _NT, _CACHE, _guardar, _escurece
from cenografia.componentes import predios as PR
from cenografia.componentes.interior import tecido, _marcar
from cenografia.componentes import veiculos as VE

# Carro esportivo de luxo (baixo, capô longo, teto curto): só existe na mansão do EP10
VE.TIPOS.setdefault("esportivo", dict(L=4.60, W=1.95, r=0.34, tw=0.26, soleira=0.20, cintura=0.80, rodas=(0.18, 0.78), farol_z=0.56,
                                       lanterna_z=0.76, topo=[(0, 0.46), (0.03, 0.60), (0.30, 0.76), (0.47, 1.16), (0.66, 1.18), (0.88, 0.90), (1.0, 0.78)],
                                       para_brisa=(0.305, 0.47), vigia=(0.665, 0.86), laterais=[(0.48, 0.64)], frisos=[0.48]))
VE.NOMES.setdefault("esportivo", "esportivo de luxo")

Z0 = 0.15


# ====================================================================== materiais do kit
def ouro(cor="#d1a24a", rug=0.28):
    chave = ("ouro_ep10", cor, rug)
    if chave in _CACHE:
        return _CACHE[chave]
    t = _NT("ouro"); v = t.coord("Object")
    var = t.ruido(v, 6.0, 3.0, 0.5)
    base = t.mistura(lin(cor), _escurece(cor, 1.12), t.mat_valor(var, 0.0, 0.5))
    t.l(base, t.b.inputs["Base Color"]); t.b.inputs["Metallic"].default_value = 1.0
    t.l(t.mat_valor(var, rug - 0.06, rug + 0.08), t.b.inputs["Roughness"])
    return _guardar(chave, t.m)


def marmore(cor="#e9dfcd", veio="#a39380", escala=1.0, rug=0.12):
    """Mármore polido: veios por ruído distorcido (linhas finas e irregulares), brilho alto."""
    chave = ("marmore_ep10", cor, veio, escala, rug)
    if chave in _CACHE:
        return _CACHE[chave]
    t = _NT("marmore"); v = t.coord("Object")
    r = t.n("ShaderNodeTexNoise", Scale=1.6 * escala, Detail=8.0, Roughness=0.62, Distortion=4.5); t.l(v, r.inputs["Vector"])
    w = t.n("ShaderNodeTexWave", wave_type="BANDS", Scale=0.9 * escala, Distortion=9.0, **{"Detail": 6.0, "Detail Scale": 1.8})
    t.l(v, w.inputs["Vector"])
    linha = t.rampa(w.outputs["Fac"], [(0.0, (1, 1, 1, 1)), (0.47, (1, 1, 1, 1)), (0.5, (0, 0, 0, 1)), (0.53, (1, 1, 1, 1)), (1.0, (1, 1, 1, 1))])
    base = t.mistura(lin(cor), _escurece(cor, 0.94), t.mat_valor(r.outputs["Factor"], -0.3, 0.9))
    sep = t.n("ShaderNodeSeparateColor"); t.l(linha, sep.inputs["Color"])
    inv = t.n("ShaderNodeMath", operation="SUBTRACT"); inv.inputs[0].default_value = 1.0; t.l(sep.outputs[0], inv.inputs[1])
    fac = t.n("ShaderNodeMath", operation="MULTIPLY"); t.l(inv.outputs[0], fac.inputs[0]); fac.inputs[1].default_value = 0.55
    base = t.mistura(base, lin(veio), fac.outputs[0])
    t.l(base, t.b.inputs["Base Color"]); t.b.inputs["Roughness"].default_value = rug
    return _guardar(chave, t.m)


def nuvem_mat(cor="#fbfbfd"):
    chave = ("nuvem_ep10", cor)
    if chave in _CACHE:
        return _CACHE[chave]
    t = _NT("nuvem"); v = t.coord("Object")
    var = t.ruido(v, 1.2, 4.0, 0.55)
    base = t.mistura(lin(cor), _escurece(cor, 0.9), t.mat_valor(var, -0.2, 0.6))
    t.l(base, t.b.inputs["Base Color"]); t.b.inputs["Roughness"].default_value = 1.0
    t.b.inputs["Subsurface Weight"].default_value = 0.25; t.b.inputs["Subsurface Radius"].default_value = (0.6, 0.6, 0.6)
    t.b.inputs["Subsurface Scale"].default_value = 0.4
    t.l(t.relevo(t.ruido(v, 3.0, 4.0, 0.6), 0.35, 0.08), t.b.inputs["Normal"])
    return _guardar(chave, t.m)


# ====================================================================== o muro
@componente("muro_gigante")
def muro_gigante(ctx, p, rng, col):
    """Muro no plano y = p["y"] (face voltada para −y; a de trás é igual), de x0 a x1; porta em porta_x (calçada)."""
    y, x0, x1 = p["y"], p["x0"], p["x1"]; H = p.get("altura", 16.0); E = p.get("espessura", 1.4)
    conc = M.concreto_aparente(p.get("cor", "#7c786f"), tabua_m=0.25, desgaste=0.85)
    pil = M.concreto_aparente(_escurece_hex(p.get("cor", "#7c786f"), 0.88), tabua_m=0.18, desgaste=0.85)
    px = p.get("porta_x", -5.2); pw, ph = 1.0, 2.05
    # corpo (dividido em volta da porta: o vão é real)
    G.caixa("muro_esq", (x0, y, 0.0), (px - pw / 2, y + E, H), conc, col)
    G.caixa("muro_dir", (px + pw / 2, y, 0.0), (x1, y + E, H), conc, col)
    G.caixa("muro_sobre_porta", (px - pw / 2, y, Z0 + ph), (px + pw / 2, y + E, H), conc, col)["suspenso"] = True
    G.caixa("muro_capa", (x0 - 0.1, y - 0.12, H), (x1 + 0.1, y + E + 0.12, H + 0.25), M.concreto("#8b877f", placa_m=(2.0, 1.6), desgaste=0.7), col)["suspenso"] = True
    # pilares a cada 6 m (salientes nas duas faces) e faixas de junta
    xx = x0 + 3.0; i = 0
    while xx < x1 - 1.0:
        if abs(xx - px) > 1.3:
            for s, (ya, yb) in enumerate(((y - 0.35, y), (y + E, y + E + 0.35))):
                G.caixa(f"muro_pilar_{i}_{s}", (xx - 0.4, ya, 0.0), (xx + 0.4, yb, H + 0.05), pil, col)
        xx += 6.0; i += 1
    for k, z in enumerate((4.0, 8.0, 12.0)):
        for s, (ya, yb) in enumerate(((y - 0.03, y), (y + E, y + E + 0.03))):
            G.caixa(f"muro_junta_{k}_{s}", (x0, ya, z - 0.03), (x1, yb, z + 0.03), M.concreto("#7a766f", placa_m=(1.0, 0.1)), col)["suspenso"] = True
    # escorridos verticais finos (umidade) a partir das juntas e da capa: tiras estreitas e escuras
    lim = M.concreto("#6f6b63", placa_m=(0.4, 3.0), desgaste=0.9, sujeira=0.9)
    for k in range(p.get("manchas", 40)):
        cx = rng.uniform(x0 + 1, x1 - 1); w = rng.uniform(0.06, 0.22); z1 = rng.choice((H, 12.0, 8.0, 4.0)); h = rng.uniform(0.8, 3.5)
        if abs(cx - px) < 1.0:
            continue
        G.caixa(f"muro_escorrido_{k}", (cx - w / 2, y - 0.004, z1 - h), (cx + w / 2, y, z1 - 0.03), lim, col)["suspenso"] = True
    G.caixa("muro_sujeira_base", (x0, y - 0.005, 0.0), (x1, y, 0.55), M.concreto("#5f5b54", placa_m=(1.0, 0.55), desgaste=0.9, sujeira=1.0), col)["suspenso"] = True
    # porta de chapa (fechada), batente, maçaneta e uma lâmpada de grade sobre ela
    bat = M.pintura("#3e4a46", rug=0.5, metal=0.6, desgaste=0.5)
    G.caixa("porta_batente_e", (px - pw / 2 - 0.08, y - 0.05, Z0), (px - pw / 2, y + 0.12, Z0 + ph + 0.08), bat, col)
    G.caixa("porta_batente_d", (px + pw / 2, y - 0.05, Z0), (px + pw / 2 + 0.08, y + 0.12, Z0 + ph + 0.08), bat, col)
    G.caixa("porta_batente_c", (px - pw / 2 - 0.08, y - 0.05, Z0 + ph), (px + pw / 2 + 0.08, y + 0.12, Z0 + ph + 0.08), bat, col)["suspenso"] = True
    G.caixa("porta_folha", (px - pw / 2, y + 0.02, Z0), (px + pw / 2, y + 0.07, Z0 + ph), M.metal_ferrugem("#3f5a52", ferrugem=0.12), col)
    for k in range(4):
        G.caixa(f"porta_friso_{k}", (px - pw / 2 + 0.08, y + 0.005, Z0 + 0.25 + k * 0.45), (px + pw / 2 - 0.08, y + 0.02, Z0 + 0.29 + k * 0.45), bat, col)["suspenso"] = True
    G.caixa("porta_macaneta", (px + pw / 2 - 0.16, y - 0.04, Z0 + 1.0), (px + pw / 2 - 0.06, y + 0.02, Z0 + 1.04), M.pintura("#c9c3b8", rug=0.2, metal=1.0), col)["suspenso"] = True
    G.caixa("porta_fechadura", (px + pw / 2 - 0.13, y - 0.01, Z0 + 1.08), (px + pw / 2 - 0.09, y + 0.02, Z0 + 1.16), M.pintura("#2b2b2e", rug=0.3, metal=0.8), col)["suspenso"] = True
    lamp = G.caixa("porta_luz", (px - 0.12, y - 0.18, Z0 + ph + 0.35), (px + 0.12, y, Z0 + ph + 0.55), M.emissor("#ffe2b0", 3.0), col)
    lamp.lightgroup = "artificial"; lamp["suspenso"] = True


def _escurece_hex(h, f):
    a = [min(255, int(int(h[i:i + 2], 16) * f)) for i in (1, 3, 5)]
    return "#" + "".join(f"{x:02x}" for x in a)


def _transparencia(o, a):
    """Mancha translúcida: mistura o material com transparente (cópia do material por objeto)."""
    m = o.data.materials[0].copy(); nt = m.node_tree; out = nt.nodes["Material Output"]; bs = nt.nodes["Principled BSDF"]
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = a
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(bs.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"])
    o.data.materials[0] = m


# ====================================================================== buracos
@componente("buracos")
def buracos(ctx, p, rng, col):
    """Lista de [x, y, raio] (ou n aleatórios em faixa [x0, y0, x1, y1]): fundo escuro + borda quebrada + poça opcional."""
    itens = list(p.get("lista", []))
    if p.get("faixa"):
        x0, y0, x1, y1 = p["faixa"]
        for _ in range(p.get("n", 8)):
            itens.append([rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(0.25, 0.7)])
    fundo = M.asfalto(cor="#252527", desgaste=0.9, sujeira=0.8, detalhe=1.0)
    brita = M.concreto("#56524c", placa_m=(0.3, 0.3), desgaste=0.9, sujeira=0.8)
    agua = M.vidro("#2b3238", reflexo=0.14)
    for k, (x, y, r) in enumerate(itens):
        sx = rng.uniform(0.8, 1.3)
        d = G.cilindro(f"buraco_{k}", (x, y, -0.004), r, 0.007, fundo, col, lados=28)
        for v in d.data.vertices:
            v.co.x *= sx
            a = math.atan2(v.co.y, v.co.x); f = 1.0 + 0.18 * math.sin(3 * a + k) + 0.1 * math.sin(7 * a + 2 * k)
            v.co.x *= f; v.co.y *= f
        for j in range(rng.randint(5, 9)):     # lascas de asfalto e brita na borda
            a = rng.uniform(0, 2 * math.pi); rr = r * rng.uniform(0.95, 1.25)
            cx, cy = x + math.cos(a) * rr * sx, y + math.sin(a) * rr; s = rng.uniform(0.03, 0.08)
            G.caixa(f"buraco_{k}_lasca{j}", (cx - s, cy - s * 0.7, 0.0), (cx + s, cy + s * 0.7, rng.uniform(0.008, 0.02)), brita, col)
        if rng.random() < p.get("pocas", 0.5):
            w = G.cilindro(f"buraco_{k}_poca", (x, y, 0.0), r * 0.7, 0.0045, agua, col, lados=24)
            for v in w.data.vertices:
                v.co.x *= sx


# ====================================================================== casa simples (estilo de lote)
def casa_simples(nome, col, rng, L, D, p):
    """Casa térrea na frente do lote (fachada em x = 0, voltada para −x), corpo até x = 7."""
    mats = PR._mats(rng, p); F = PR.Face(nome + "_f", col, rng, mats)
    tij = rng.random() < p.get("p_tijolo", 0.35)
    mat = M.tijolo(rng.choice(["#a5583b", "#9c4f35", "#b0623f"]), desgaste=0.5, sujeira=0.6) if tij else \
        M.reboco(PR._tinta_real(rng.choice(["#e6d3a3", "#cfd8c4", "#e3c2b0", "#c9d6dc", "#ece2cf", "#d8b89a"]), 0.35), desgaste=rng.uniform(0.55, 0.85), detalhe=1.0)
    Dc = min(D, 7.0); H = Z0 + 2.75
    G.caixa(f"{nome}_corpo", (0.0, 0.15, 0.0), (Dc, L - 0.15, H), mat, col, chanfro=0.01)
    G.caixa(f"{nome}_rodape", (-0.02, 0.15, 0.0), (0.0, L - 0.15, Z0 + 0.45), M.reboco("#8d8478", desgaste=0.8, detalhe=1.0), col)["suspenso"] = True
    # porta de chapa ou madeira e janela com grade
    yp = rng.uniform(0.9, 1.5) if rng.random() < 0.5 else L - rng.uniform(1.9, 2.5)
    porta = M.chapa_ondulada(rng.choice(["#2f5d62", "#7d5f4a", "#a8442b", "#5c6b73", "#ede6d8"]), desgaste=0.6) if rng.random() < 0.6 else M.madeira("#6e4428")
    F.janela(yp + 0.45, Z0, 0.9, 2.05, peitoril=False, acesa=False, folhas=[porta, porta])
    yj = L / 2 + (1.0 if yp < L / 2 else -1.0)
    F.janela(yj, Z0 + 1.0, min(1.4, L * 0.25), 1.05, grade=True)
    if L > 8.5:
        F.janela(yj + (2.2 if yp < L / 2 else -2.2), Z0 + 1.0, 1.0, 1.0, grade=rng.random() < 0.5)
    # cobertura: laje com 2º andar por terminar OU telhado de fibrocimento/cerâmico em uma água
    if rng.random() < p.get("p_laje", 0.35):
        G.caixa(f"{nome}_laje", (-0.1, 0.1, H), (Dc + 0.05, L - 0.1, H + 0.14), M.concreto("#a9a397", desgaste=0.7), col)["suspenso"] = True
        t2 = M.tijolo("#a8603f", desgaste=0.2, sujeira=0.3)
        h2 = rng.uniform(0.9, 2.2)
        G.caixa(f"{nome}_2andar", (0.6, 0.3, H + 0.14), (Dc - 0.4, L - 0.3, H + 0.14 + h2), t2, col)
        ferro = M.metal_ferrugem("#5a3a2a", ferrugem=0.8)
        for k, yy in enumerate((0.35, L / 2, L - 0.35)):
            for xx in (0.65, Dc - 0.45):
                G.cilindro(f"{nome}_ferro_{k}_{xx:.1f}", (xx, yy, H + 0.14 + h2), 0.008, 0.6, ferro, col, lados=6)
    else:
        fib = M.chapa_ondulada(rng.choice(["#9c9c97", "#b3b0a8", "#8d8b85"]), passo_m=0.18, desgaste=0.7, metal=0.0) if rng.random() < 0.6 else M.telha_ceramica("#a24a2a")
        PR._laje_inclinada(f"{nome}_tel", -0.4, H + 0.55, Dc + 0.3, H - 0.05, 0.05, L - 0.05, 0.05, fib, col)
        G.caixa(f"{nome}_platib", (-0.02, 0.15, H), (0.18, L - 0.15, H + 0.45), mat, col)["suspenso"] = True
    G.cilindro(f"{nome}_cx", (Dc - 1.4, L * rng.uniform(0.3, 0.7), H + (0.6 if rng.random() < 0.5 else 0.15)), 0.5, 0.75,
               M.pintura("#3a6fb0", rug=0.5, desgaste=0.5), col, raio_topo=0.46, lados=20)["suspenso"] = True
    # fio e relógio de luz na fachada; pichação abstrata (só manchas de cor, sem letras) em algumas
    G.caixa(F._id("relogio"), (-0.12, L - 0.7, Z0 + 1.3), (0.0, L - 0.4, Z0 + 1.75), M.pintura("#d9d4c8", rug=0.5, desgaste=0.6), col)["suspenso"] = True
    if rng.random() < 0.3:
        for k in range(3):
            cx = rng.uniform(0.4, L - 0.4); o = G.caixa(F._id("tinta"), (-0.004, cx - 0.4, Z0 + 0.3 + k * 0.15), (0.0, cx + 0.4, Z0 + 0.6 + k * 0.15),
                                                         M.pintura(rng.choice(["#2d6cb5", "#c43b3b", "#2a2a2a", "#3f9e5a"]), rug=0.6), col)
            o["suspenso"] = True
    return H + 0.6


PR.ESTILOS["casa_simples"] = casa_simples


@componente("casario")
def casario(ctx, p, rng, col):
    """Casas distantes, baratas (3 objetos cada), em quadras de x0..x1 × y0..y1 com ruas a cada 'quadra' m; chão de terra."""
    x0, x1, y0, y1 = p["x0"], p["x1"], p["y0"], p["y1"]; q = p.get("quadra", 24.0); rua = p.get("rua", 7.0)
    G.caixa(p.get("nome", "casario") + "_chao", (x0, y0, -0.06), (x1, y1, -0.01), M.concreto("#8f897c", placa_m=(3.0, 3.0), desgaste=0.8, sujeira=0.7), col)
    cores = ["#e6d3a3", "#cfd8c4", "#e3c2b0", "#c9d6dc", "#ece2cf", "#d8b89a", "#b9a58c", "#a5583b"]
    tels = [M.chapa_ondulada(c, passo_m=0.25, desgaste=0.7, metal=0.0) for c in ("#9c9c97", "#8d8b85")] + [M.telha_ceramica(c) for c in ("#a24a2a", "#b5532f")]
    mats = [M.reboco(PR._tinta_real(c, 0.35), desgaste=0.7, detalhe=0.5) if c != "#a5583b" else M.tijolo(c, desgaste=0.5) for c in cores]
    cx_ = M.pintura("#3a6fb0", rug=0.5, desgaste=0.5); i = 0
    xx = x0
    while xx < x1 - 4:
        yy = y0
        while yy < y1 - 4:
            if any(a <= xx <= c and b <= yy <= d for a, b, c, d in p.get("livres", [])):
                yy += rng.uniform(5.5, 9.0); continue
            w = rng.uniform(5.5, 8.5); d = rng.uniform(6.0, 9.0); h = rng.uniform(2.8, 3.2) if rng.random() < 0.7 else rng.uniform(5.6, 6.2)
            m = rng.choice(mats)
            G.caixa(f"cas_{i}", (xx, yy, 0.0), (xx + d, yy + w - 0.2, h), m, col)
            PR._laje_inclinada(f"cas_{i}_tel", xx - 0.3, h + 0.5, xx + d + 0.3, h - 0.05, yy - 0.1, yy + w - 0.1, 0.05, rng.choice(tels), col)
            if rng.random() < 0.6:
                G.cilindro(f"cas_{i}_cx", (xx + d * 0.6, yy + w / 2, h + 0.3), 0.45, 0.7, cx_, col, raio_topo=0.42, lados=12)["suspenso"] = True
            i += 1; yy += w
            if (yy - y0) % q < w:
                yy += rua
        xx += rng.uniform(9.0, 11.0)
        if (xx - x0) % q < 10:
            xx += rua


# ====================================================================== nuvens
def _bloco_nuvem(nome, c, r, col, rng, mat, achatar=0.62):
    o = G.esfera(nome, c, r, mat, col, sub=3)
    o.scale = (rng.uniform(1.0, 1.5), rng.uniform(0.9, 1.3), achatar)
    G.deformar_ruido(o, forca=0.18 * r, escala=0.9 / max(0.5, r), semente=rng.randint(0, 999))
    o["suspenso"] = True
    return o


@componente("nuvem")
def nuvem(ctx, p, rng, col):
    """Nuvem em (x, y, z) com tamanho t (m): 6–12 blocos arredondados."""
    x, y, z, t = p["x"], p["y"], p["z"], p.get("tamanho", 6.0); mat = nuvem_mat(p.get("cor", "#fbfbfd"))
    nm = p.get("nome", f"nuvem_{int(x)}_{int(y)}_{int(z)}")
    for k in range(p.get("blocos", rng.randint(6, 12))):
        r = t * rng.uniform(0.22, 0.42)
        _bloco_nuvem(f"{nm}_{k}", (x + rng.uniform(-t / 2, t / 2), y + rng.uniform(-t / 3, t / 3), z + rng.uniform(-t / 10, t / 6)), r, col, rng, mat)


@componente("piso_nuvens")
def piso_nuvens(ctx, p, rng, col):
    """Chão de nuvens em z (topo), retângulo x0..x1 × y0..y1, com blocos na borda e espalhados."""
    x0, x1, y0, y1, z = p["x0"], p["x1"], p["y0"], p["y1"], p["z"]; mat = nuvem_mat()
    base = G.caixa("piso_nuvens_base", (x0, y0, z - 1.5), (x1, y1, z), mat, col)
    base["suspenso"] = True
    for k in range(p.get("blocos", 60)):
        cx, cy = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if any(a <= cx <= c and b <= cy <= d for a, b, c, d in p.get("livres", [])):
            continue
        _bloco_nuvem(f"pn_{k}", (cx, cy, z - 0.3), rng.uniform(1.2, 3.2), col, rng, mat, achatar=0.4)


# ====================================================================== escada de ouro
@componente("escada_ouro")
def escada_ouro(ctx, p, rng, col):
    """Escada reta subindo em +y a partir de (x, y, z): n degraus de espelho e e piso pi, largura w; guarda-corpo."""
    x, y, z = p["x"], p["y"], p["z"]; n = p.get("degraus", 120); e = p.get("espelho", 0.18); pi = p.get("piso", 0.32); w = p.get("largura", 2.2)
    au = ouro("#e0b45c", 0.3); au2 = ouro("#c8963c", 0.2); esc = ouro("#8a6424", 0.35)
    bp, be = bmesh.new(), bmesh.new()
    for k in range(n):   # piso (claro) e espelho (escuro) de cada degrau em duas malhas: o degrau se lê de longe
        ya, yb = y + k * pi, y + (k + 1) * pi; zt = z + (k + 1) * e
        for bm, c in ((bp, ((x - w / 2, ya - 0.02, zt - 0.04), (x + w / 2, yb + 0.02, zt))), (be, ((x - w / 2, ya - 0.015, zt - e - 0.04), (x + w / 2, ya, zt - 0.04)))):
            (a0, b0, c0), (a1, b1, c1) = c
            vs = [bm.verts.new(v) for v in ((a0, b0, c0), (a1, b0, c0), (a1, b1, c0), (a0, b1, c0), (a0, b0, c1), (a1, b0, c1), (a1, b1, c1), (a0, b1, c1))]
            for f in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
                bm.faces.new([vs[i] for i in f])
    G._obj("escada_pisos", bp, au, col)["suspenso"] = True
    G._obj("escada_espelhos", be, esc, col)["suspenso"] = True
    bm = bmesh.new()   # laje inclinada por baixo dos degraus
    y1, z1 = y + n * pi, z + n * e
    vs = [bm.verts.new(c) for c in ((x - w / 2, y, z - 0.35), (x + w / 2, y, z - 0.35), (x + w / 2, y1, z1 - 0.35), (x - w / 2, y1, z1 - 0.35),
                                     (x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y1, z1), (x - w / 2, y1, z1))]
    for f in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new([vs[i] for i in f])
    G._obj("escada_laje", bm, esc, col)["suspenso"] = True
    # viga de baixo (longarina) em cada lado
    for s in (-1, 1):
        bm = bmesh.new(); xa, xb = x + s * w / 2 - 0.08, x + s * w / 2 + 0.08
        y1, z1 = y + n * pi, z + n * e
        vs = [bm.verts.new(c) for c in ((xa, y, z - 0.45), (xb, y, z - 0.45), (xb, y1, z1 - 0.45), (xa, y1, z1 - 0.45),
                                         (xa, y, z + 0.05), (xb, y, z + 0.05), (xb, y1, z1 + 0.05), (xa, y1, z1 + 0.05))]
        for f in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
            bm.faces.new([vs[i] for i in f])
        G._obj(f"escada_viga_{s}", bm, au2, col)["suspenso"] = True
        # balaústres a cada 2 degraus e corrimão inclinado
        for k in range(0, n, 2):
            yy = y + (k + 0.5) * pi; zz = z + (k + 1) * e
            G.cilindro(f"escada_bal_{s}_{k}", (x + s * (w / 2 - 0.06), yy, zz), 0.025, 0.95, au2, col, lados=10, raio_topo=0.018)["suspenso"] = True
        G.cilindro_eixo(f"escada_corrimao_{s}", (x + s * (w / 2 - 0.06), y, z + 1.0), (x + s * (w / 2 - 0.06), y + n * pi, z + n * e + 1.0), 0.04, au2, col, lados=14)["suspenso"] = True


# ====================================================================== mansão
@componente("mansao")
def mansao(ctx, p, rng, col):
    """Mansão com fachada no plano y = y (voltada para −y), centrada em x, largura L, profundidade D, piso em z."""
    x, y, z = p["x"], p["y"], p.get("z", 0.0); L = p.get("largura", 30.0); D = p.get("profundidade", 16.0)
    mm = marmore(); mm2 = marmore("#ddd2bf", "#9a8a76", 1.4); au = ouro(); vid = M.vidro("#1c2733", 0.05)
    luz = M.emissor("#ffd9a0", 3.2)
    h1, h2 = 5.2, 4.8; H = h1 + h2
    G.caixa("man_base", (x - L / 2 - 1.5, y - 2.5, z - 0.6), (x + L / 2 + 1.5, y + D, z + 0.45), mm2, col)
    for k in range(3):   # degraus de entrada
        G.caixa(f"man_deg_{k}", (x - 4.0 - k * 0.4, y - 2.5 - (k + 1) * 0.42, z - 0.6), (x + 4.0 + k * 0.4, y - 2.5 - k * 0.42, z + 0.45 - (k + 1) * 0.15), mm2, col)
    G.caixa("man_corpo1", (x - L / 2, y, z + 0.45), (x + L / 2, y + D, z + 0.45 + h1), mm, col)
    G.caixa("man_corpo2", (x - L / 2 + 1.0, y + 0.6, z + 0.45 + h1), (x + L / 2 - 1.0, y + D, z + 0.45 + H), mm, col)
    for k, zz in enumerate((z + 0.45 + h1, z + 0.45 + H)):     # frisos de ouro
        G.caixa(f"man_friso_{k}", (x - L / 2 - 0.15, y - 0.15, zz - 0.18), (x + L / 2 + 0.15, y + D + 0.15, zz + 0.12), au, col)["suspenso"] = True
    # platibanda com balaústres
    zt = z + 0.45 + H + 0.12
    G.caixa("man_platib", (x - L / 2 + 0.8, y + 0.4, zt), (x + L / 2 - 0.8, y + 0.7, zt + 0.15), mm2, col)["suspenso"] = True
    G.caixa("man_platib_t", (x - L / 2 + 0.8, y + 0.4, zt + 1.05), (x + L / 2 - 0.8, y + 0.7, zt + 1.2), mm2, col)["suspenso"] = True
    xx = x - L / 2 + 1.1
    while xx < x + L / 2 - 1.0:
        G.cilindro(f"man_bal_{xx:.1f}", (xx, y + 0.55, zt + 0.15), 0.07, 0.9, mm2, col, lados=10, raio_topo=0.05)["suspenso"] = True
        xx += 0.38
    # janelas altas nos dois pavimentos (moldura de ouro; algumas acesas)
    nj = int(L / 3.2)
    for k in range(nj):
        cx = x - L / 2 + (k + 0.5) * L / nj
        if abs(cx - x) < 3.6:
            continue
        for a, (z0, hh) in enumerate(((z + 0.45 + 0.9, 3.2), (z + 0.45 + h1 + 0.8, 3.0))):
            yy = y if a == 0 else y + 0.6
            G.caixa(f"man_jan_{k}_{a}_mol", (cx - 0.85, yy - 0.12, z0 - 0.15), (cx + 0.85, yy + 0.02, z0 + hh + 0.15), au, col)["suspenso"] = True
            acesa = rng.random() < 0.6
            jv = G.caixa(f"man_jan_{k}_{a}", (cx - 0.7, yy - 0.14, z0), (cx + 0.7, yy - 0.12, z0 + hh), luz if acesa else vid, col)
            jv["suspenso"] = True
            if acesa:
                jv.lightgroup = "artificial"
            G.caixa(f"man_jan_{k}_{a}_cruz", (cx - 0.03, yy - 0.16, z0), (cx + 0.03, yy - 0.14, z0 + hh), au, col)["suspenso"] = True
    # pórtico: 6 colunas de mármore com capitel de ouro, frontão
    for k in range(6):
        cx = x - 3.6 + k * 1.44
        G.cilindro(f"man_col_{k}", (cx, y - 2.0, z + 0.45), 0.36, H - 0.4, mm2, col, lados=24, raio_topo=0.3)
        G.caixa(f"man_cap_{k}", (cx - 0.45, y - 2.45, z + 0.45 + H - 0.4), (cx + 0.45, y - 1.55, z + 0.45 + H - 0.1), au, col)["suspenso"] = True
    G.caixa("man_portico_viga", (x - 4.3, y - 2.6, z + 0.45 + H - 0.1), (x + 4.3, y, z + 0.45 + H + 0.5), mm2, col)["suspenso"] = True
    bm = bmesh.new(); zf = z + 0.45 + H + 0.5
    vs = [bm.verts.new(c) for c in ((x - 4.5, y - 2.65, zf), (x + 4.5, y - 2.65, zf), (x, y - 2.65, zf + 2.0))]
    bm.faces.new(vs); fr = G._obj("man_frontao", bm, mm2, col); fr["suspenso"] = True
    s = fr.modifiers.new("esp", "SOLIDIFY"); s.thickness = 2.6
    G.caixa("man_porta", (x - 1.3, y - 0.05, z + 0.45), (x + 1.3, y + 0.02, z + 0.45 + 4.0), au, col)["suspenso"] = True
    G.caixa("man_porta_vao", (x - 1.1, y - 0.08, z + 0.45), (x + 1.1, y - 0.05, z + 0.45 + 3.7), M.madeira("#3a2416"), col)["suspenso"] = True
    # muro baixo de mármore com grade de ouro e PORTÃO central (2 folhas)
    yg = y - p.get("recuo_portao", 14.0); hm = 0.9; hg = 2.6
    for s_, (xa, xb) in enumerate(((x - L / 2 - 6, x - 3.0), (x + 3.0, x + L / 2 + 6))):
        G.caixa(f"man_muro_{s_}", (xa, yg - 0.3, z), (xb, yg, z + hm), mm2, col)
        xx = xa + 0.15
        while xx < xb - 0.1:
            G.cilindro(f"man_grade_{s_}_{xx:.2f}", (xx, yg - 0.15, z + hm), 0.022, hg - hm, au, col, lados=8)["suspenso"] = True
            xx += 0.22
        G.caixa(f"man_grade_bar_{s_}", (xa, yg - 0.18, z + hg - 0.3), (xb, yg - 0.12, z + hg - 0.25), au, col)["suspenso"] = True
    for s_ in (-1, 1):   # pilares do portão com esfera de ouro
        cx = x + s_ * 3.3
        G.caixa(f"man_pil_{s_}", (cx - 0.35, yg - 0.5, z), (cx + 0.35, yg + 0.2, z + 3.6), mm2, col)
        G.esfera(f"man_pil_bola_{s_}", (cx, yg - 0.15, z + 3.95), 0.32, au, col)["suspenso"] = True
    for s_ in (-1, 1):   # folhas do portão: barras verticais + arabesco (arcos)
        xa, xb = (x - 2.9, x) if s_ < 0 else (x, x + 2.9)
        xx = xa + 0.1
        while xx < xb - 0.05:
            G.cilindro(f"man_portao_{s_}_{xx:.2f}", (xx, yg - 0.15, z + 0.1), 0.028, 3.0, au, col, lados=8)["suspenso"] = True
            xx += 0.2
        for zz in (z + 0.3, z + 1.6, z + 3.0):
            G.caixa(f"man_portao_bar_{s_}_{zz:.1f}", (xa, yg - 0.2, zz), (xb, yg - 0.1, zz + 0.07), au, col)["suspenso"] = True
        for k in range(5):
            a0 = k / 5 * math.pi
            G.esfera(f"man_portao_orn_{s_}_{k}", ((xa + xb) / 2 + 1.0 * math.cos(a0), yg - 0.15, z + 2.3 + 0.45 * math.sin(a0)), 0.07, au, col)["suspenso"] = True
    # caminho de mármore do portão à entrada e piso do pátio
    G.caixa("man_caminho", (x - 2.6, yg, z - 0.02), (x + 2.6, y - 2.5 - 1.3, z + 0.02), mm2, col)
    G.caixa("man_patio", (x - L / 2 - 6, yg, z - 0.06), (x + L / 2 + 6, y - 2.5, z - 0.01), M.azulejo("#ece6db", tam_m=1.0), col)
    # chafariz
    fx, fy = x - L / 4 - 1.0, (yg + y) / 2
    G.cilindro("man_chafariz", (fx, fy, z), 1.8, 0.6, mm2, col, lados=40)
    G.cilindro("man_chafariz_agua", (fx, fy, z + 0.55), 1.6, 0.03, M.vidro("#7fb3c9", 0.02), col, lados=40)["suspenso"] = True
    G.cilindro("man_chafariz_haste", (fx, fy, z + 0.55), 0.18, 1.6, mm2, col, lados=16)["suspenso"] = True
    G.cilindro("man_chafariz_taca", (fx, fy, z + 2.1), 0.7, 0.18, au, col, lados=28, raio_topo=0.9)["suspenso"] = True


# ====================================================================== sala de luxo (interior visto pela janela)
@componente("sala_luxo")
def sala_luxo(ctx, p, rng, col):
    """Sala de x0..x1 × y0..y1, pé-direito h; parede y0 com a janela (vão jx0..jx1 × jz0..jz1) por onde a câmera olha."""
    x0, x1, y0, y1, h = p["x0"], p["x1"], p["y0"], p["y1"], p.get("pe_direito", 4.2); esp = 0.2
    piso = M.azulejo("#efe9df", tam_m=0.9); mm = marmore("#f3eee6", "#c7bba8", 1.2, 0.18); au = ouro()
    parede = M.pintura("#efe2c8", rug=0.6, desgaste=0.05)
    G.caixa("sl_piso", (x0, y0, -0.05), (x1, y1, 0.0), piso, col)
    G.caixa("sl_piso_brilho", (x0, y0, 0.0), (x1, y1, 0.002), mm, col)
    jx0, jx1 = p.get("janela_x", (-0.8, 0.8)); jz0, jz1 = p.get("janela_z", (0.7, 2.6))
    for nm, c0, c1 in [("y0e", (x0 - esp, y0 - esp, 0), (jx0, y0, h)), ("y0d", (jx1, y0 - esp, 0), (x1 + esp, y0, h)),
                       ("y0b", (jx0, y0 - esp, 0), (jx1, y0, jz0)), ("y0c", (jx0, y0 - esp, jz1), (jx1, y0, h)),
                       ("y1", (x0 - esp, y1, 0), (x1 + esp, y1 + esp, h)), ("x0", (x0 - esp, y0, 0), (x0, y1, h)), ("x1", (x1, y0, 0), (x1 + esp, y1, h))]:
        o = G.caixa("sl_par_" + nm, c0, c1, parede, col)
        if nm == "y0c":
            o["suspenso"] = True
    G.caixa("sl_teto", (x0 - esp, y0 - esp, h), (x1 + esp, y1 + esp, h + esp), M.pintura("#f6f1e6", rug=0.8), col)["suspenso"] = True
    for k, zz in enumerate((0.0, h - 0.25)):     # rodapé e sanca de ouro
        for nm, c0, c1 in [("y1", (x0, y1 - 0.03, zz), (x1, y1, zz + 0.2)), ("x0", (x0, y0, zz), (x0 + 0.03, y1, zz + 0.2)), ("x1", (x1 - 0.03, y0, zz), (x1, y1, zz + 0.2))]:
            G.caixa(f"sl_friso_{k}_{nm}", c0, c1, au, col)["suspenso"] = k == 1
    # lareira de mármore na parede do fundo, com fogo (emissor) e quadro com moldura de ouro acima
    cx = p.get("lareira_x", 0.0)
    G.caixa("sl_lareira", (cx - 1.1, y1 - 0.5, 0.0), (cx + 1.1, y1, 1.3), mm, col)
    G.caixa("sl_lareira_boca", (cx - 0.6, y1 - 0.52, 0.15), (cx + 0.6, y1 - 0.3, 0.9), M.pintura("#1a1412", rug=0.9), col)["suspenso"] = True
    fogo = G.caixa("sl_fogo", (cx - 0.45, y1 - 0.45, 0.2), (cx + 0.45, y1 - 0.35, 0.6), M.emissor("#ff9a3c", 6.0), col); fogo.lightgroup = "artificial"; fogo["suspenso"] = True
    G.caixa("sl_quadro_mol", (cx - 1.0, y1 - 0.06, 1.8), (cx + 1.0, y1, 3.1), au, col)["suspenso"] = True
    G.caixa("sl_quadro_tela", (cx - 0.88, y1 - 0.07, 1.92), (cx + 0.88, y1 - 0.06, 2.98), M.listrado("#3b6d8f", "#d8b56a", 0.22), col)["suspenso"] = True
    # lustre (anel de ouro + lâmpadas acesas) e luz quente
    lz = h - 1.1
    G.cilindro_eixo("sl_lustre_haste", (0, (y0 + y1) / 2, h), (0, (y0 + y1) / 2, lz + 0.3), 0.02, au, col)["suspenso"] = True
    for k in range(10):
        a = 2 * math.pi * k / 10
        l = G.esfera(f"sl_lustre_{k}", (0.7 * math.cos(a), (y0 + y1) / 2 + 0.7 * math.sin(a), lz), 0.08, M.emissor("#ffe0a8", 8.0), col); l.lightgroup = "artificial"; l["suspenso"] = True
    G.cilindro("sl_lustre_anel", (0, (y0 + y1) / 2, lz - 0.05), 0.75, 0.06, au, col, lados=32)["suspenso"] = True
    L = bpy.data.lights.new("sl_luz", "POINT"); L.energy = p.get("lustre_w", 900.0); L.color = lin("#ffd9a0")[:3]; L.shadow_soft_size = 0.6
    o = bpy.data.objects.new("sl_luz", L); bpy.context.scene.collection.objects.link(o); o.location = (0, (y0 + y1) / 2, lz - 0.2); o.lightgroup = "artificial"
    # sofá de couro (virado para a lareira, as COSTAS para a janela) e tapete
    sx, sy = p.get("sofa", (0.0, (y0 + y1) / 2 - 0.4))
    couro = M.pintura("#5a2e22", rug=0.35, desgaste=0.15); Lw, P = 2.4, 1.0
    G.caixa("sl_tapete", (sx - 1.8, sy - 0.2, 0.002), (sx + 1.8, y1 - 0.8, 0.012), tecido("#7a2531", 500), col)
    G.caixa("sl_sofa_base", (sx - Lw / 2, sy - P / 2, 0.1), (sx + Lw / 2, sy + P / 2, 0.42), couro, col, chanfro=0.04)["suspenso"] = True
    G.caixa("sl_sofa_encosto", (sx - Lw / 2, sy - P / 2, 0.42), (sx + Lw / 2, sy - P / 2 + 0.25, 1.0), couro, col, chanfro=0.06)
    for s in (-1, 1):
        G.caixa(f"sl_sofa_braco_{s}", (sx + s * Lw / 2 - (0.22 if s > 0 else 0), sy - P / 2, 0.42), (sx + s * Lw / 2 + (0.22 if s < 0 else 0), sy + P / 2, 0.72), couro, col, chanfro=0.05)
    for k in range(4):
        G.cilindro(f"sl_sofa_pe_{k}", (sx + (-1 if k % 2 else 1) * (Lw / 2 - 0.1), sy + (-1 if k < 2 else 1) * (P / 2 - 0.1), 0.0), 0.03, 0.1, au, col, lados=10)
