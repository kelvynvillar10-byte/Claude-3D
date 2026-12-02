"""Cenografia — kit do GOVERNO do EP04 ("E se o Julius fosse presidente do Brasil?"). Escala real, procedural, sem texto 3D,
sem reproduzir prédio real: o palácio é um edifício modernista genérico.

Peças: mesa_escritorio, cadeira_executiva, mesa_reuniao (com cadeiras e copos), ar_condicionado, carteiras (sala de aula),
quadro_negro, podio (púlpito com microfones), painel_fundo, palacio (com janelas acesas no grupo "artificial"),
suporte_soro (hospital).
"""
import math
import bpy
from cenografia.nucleo.registro import componente
from cenografia.nucleo import geometria as G, materiais as M
from cenografia.nucleo.materiais import lin
from cenografia.componentes.interior import tecido, plastico, _marcar

TEXTOS_KIT = []
_MAD = lambda c="#5a3a26": M.madeira(c, escala=2.2)
_PRETO = lambda: M.pintura("#18181c", rug=0.4)
_METAL = lambda: M.pintura("#b9bcc2", rug=0.3, metal=0.85)


@componente("mesa_escritorio")
def mesa_escritorio(ctx, p, rng, col):
    """Mesa de 1,9 × 0,9 m (tampo a 0,76 m) com painel frontal, gavetas, luminária, telefone e papéis. Frente para −y."""
    x, y = p["x"], p["y"]; Lg, Pf, A = 1.9, 0.9, 0.76; m = _MAD(p.get("cor", "#4a2f1e"))
    objs = [G.caixa("mesa_tampo", (x - Lg / 2, y - Pf / 2, A - 0.05), (x + Lg / 2, y + Pf / 2, A), m, col, chanfro=0.01),
            G.caixa("mesa_painel", (x - Lg / 2 + 0.02, y - Pf / 2 + 0.02, 0.05), (x + Lg / 2 - 0.02, y - Pf / 2 + 0.06, A - 0.05), m, col, chanfro=0.005)]
    for s in (-1, 1):
        objs.append(G.caixa(f"mesa_lado_{s}", (x + s * (Lg / 2 - 0.05) - 0.03, y - Pf / 2 + 0.02, 0.0), (x + s * (Lg / 2 - 0.05) + 0.03, y + Pf / 2 - 0.02, A - 0.05), m, col))
    objs.append(G.caixa("mesa_couro", (x - 0.45, y - 0.25, A), (x + 0.45, y + 0.15, A + 0.004), M.pintura("#2a3a2c", rug=0.6), col))
    objs.append(G.cilindro("lum_mesa_base", (x + 0.7, y + 0.2, A), 0.07, 0.02, _METAL(), col, lados=24))
    objs.append(G.cilindro_eixo("lum_mesa_haste", (x + 0.7, y + 0.2, A + 0.02), (x + 0.7, y + 0.2, A + 0.4), 0.01, _METAL(), col))
    cup = G.cilindro("lum_mesa_cup", (x + 0.7, y + 0.12, A + 0.36), 0.09, 0.08, M.pintura("#2f6b3a", rug=0.3), col, lados=24, raio_topo=0.05)
    objs.append(cup)
    objs.append(G.caixa("telefone", (x - 0.75, y + 0.05, A), (x - 0.55, y + 0.25, A + 0.06), _PRETO(), col, chanfro=0.01))
    for k in range(4):
        objs.append(G.caixa(f"papel_{k}", (x - 0.25 + k * 0.004, y + 0.05, A + 0.004 + k * 0.006), (x + 0.0 + k * 0.004, y + 0.38, A + 0.009 + k * 0.006),
                            M.pintura("#f4f1ea", rug=0.8), col))
    _marcar(objs, suspenso=True)


@componente("cadeira_executiva")
def cadeira_executiva(ctx, p, rng, col):
    x, y = p["x"], p["y"]; rot = math.radians(p.get("rot_graus", 0.0)); couro = M.pintura(p.get("cor", "#1e1e22"), rug=0.35)
    raiz = bpy.data.objects.new(f"cadeira_ex_{x}_{y}", None); col.objects.link(raiz); raiz.location = (x, y, 0); raiz.rotation_euler = (0, 0, rot)
    partes = [G.caixa("cx_assento", (-0.3, -0.28, 0.45), (0.3, 0.28, 0.58), couro, col, chanfro=0.04),
              G.caixa("cx_encosto", (-0.3, 0.2, 0.58), (0.3, 0.32, 1.35), couro, col, chanfro=0.06),
              G.cilindro("cx_coluna", (0, 0, 0.08), 0.04, 0.38, _METAL(), col, lados=16)]
    for k in range(5):
        a = k * 2 * math.pi / 5
        partes.append(G.cilindro_eixo(f"cx_pe_{k}", (0, 0, 0.08), (0.32 * math.cos(a), 0.32 * math.sin(a), 0.04), 0.02, _METAL(), col))
    for o in partes:
        o.parent = raiz
    _marcar(partes, suspenso=True)


@componente("mesa_reuniao")
def mesa_reuniao(ctx, p, rng, col):
    """Mesa longa ao longo do y (cabeceira em y1), cadeiras dos dois lados e na cabeceira, copos e pastas."""
    x, y0, y1 = p["x"], p["y0"], p["y1"]; Lg = p.get("largura", 1.4); A = 0.76; m = _MAD(p.get("cor", "#6b4a33"))
    objs = [G.caixa("reu_tampo", (x - Lg / 2, y0, A - 0.05), (x + Lg / 2, y1, A), m, col, chanfro=0.015)]
    for k, yy in enumerate((y0 + 0.4, (y0 + y1) / 2, y1 - 0.4)):
        objs.append(G.caixa(f"reu_pe_{k}", (x - 0.25, yy - 0.08, 0.0), (x + 0.25, yy + 0.08, A - 0.05), m, col))
    n = p.get("cadeiras_por_lado", 4)
    for s in (-1, 1):
        for k in range(n):
            yy = y0 + 0.6 + k * (y1 - y0 - 1.2) / max(1, n - 1)
            cadeira_executiva(ctx, {"x": x + s * (Lg / 2 + 0.35), "y": yy, "rot_graus": 90 * s, "cor": "#2a2a30"}, rng, col)
            objs.append(G.cilindro(f"copo_{s}_{k}", (x + s * (Lg / 2 - 0.25), yy - 0.2, A), 0.035, 0.11, M.vidro("#dfe8ee", reflexo=0.2), col, lados=24))
            objs.append(G.caixa(f"pasta_{s}_{k}", (x + s * (Lg / 2 - 0.42) - 0.12, yy - 0.05, A), (x + s * (Lg / 2 - 0.42) + 0.12, yy + 0.25, A + 0.012),
                                plastico(["#2f5d8a", "#8a2f3a", "#3a6b3a"][k % 3], 0.5), col))
    cadeira_executiva(ctx, {"x": x, "y": y1 + 0.35, "rot_graus": 0, "cor": "#121216"}, rng, col)
    _marcar(objs, suspenso=True)


@componente("ar_condicionado")
def ar_condicionado(ctx, p, rng, col):
    """Split na parede y = p['y_parede'] (virado para −y)."""
    x, yp, z = p["x"], p["y_parede"], p.get("z", 2.2)
    o = G.caixa(f"split_{x}", (x - 0.45, yp - 0.22, z - 0.15), (x + 0.45, yp - 0.01, z + 0.15), M.pintura("#f2f2ef", rug=0.4), col, chanfro=0.03)
    a = G.caixa(f"split_aleta_{x}", (x - 0.4, yp - 0.23, z - 0.13), (x + 0.4, yp - 0.2, z - 0.1), M.pintura("#d9d9d4", rug=0.4), col)
    _marcar([o, a], suspenso=True)


@componente("carteiras")
def carteiras(ctx, p, rng, col):
    """Grade de carteiras escolares (mesa + cadeira) voltadas para +y (o quadro fica em y maior)."""
    x0, y0 = p["x0"], p["y0"]; nx, ny = p.get("nx", 4), p.get("ny", 4); dx, dy = p.get("dx", 1.0), p.get("dy", 1.1)
    mad = _MAD("#c9a06b"); ferro = M.pintura("#2f5d8a", rug=0.4, metal=0.4); objs = []
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + i * dx, y0 + j * dy
            objs.append(G.caixa(f"cart_tampo_{i}_{j}", (x - 0.3, y - 0.2, 0.7), (x + 0.3, y + 0.2, 0.73), mad, col, chanfro=0.005))
            for s in (-1, 1):
                objs.append(G.caixa(f"cart_pe_{i}_{j}_{s}", (x + s * 0.27 - 0.015, y - 0.015, 0.0), (x + s * 0.27 + 0.015, y + 0.015, 0.7), ferro, col))
            objs.append(G.caixa(f"cad_ass_{i}_{j}", (x - 0.2, y - 0.62, 0.42), (x + 0.2, y - 0.25, 0.45), mad, col, chanfro=0.005))
            objs.append(G.caixa(f"cad_enc_{i}_{j}", (x - 0.2, y - 0.66, 0.5), (x + 0.2, y - 0.63, 0.8), mad, col, chanfro=0.005))
            for s in (-1, 1):
                objs.append(G.caixa(f"cad_pe_{i}_{j}_{s}", (x + s * 0.17 - 0.012, y - 0.64, 0.0), (x + s * 0.17 + 0.012, y - 0.61, 0.8), ferro, col))
    _marcar(objs, suspenso=True)


@componente("quadro_negro")
def quadro_negro(ctx, p, rng, col):
    x, yp = p["x"], p["y_parede"]; L = p.get("largura", 3.0)
    o = [G.caixa("quadro_mold", (x - L / 2 - 0.05, yp - 0.04, 0.85), (x + L / 2 + 0.05, yp, 2.15), _MAD("#7a5636"), col),
         G.caixa("quadro_verde", (x - L / 2, yp - 0.05, 0.9), (x + L / 2, yp - 0.04, 2.1), M.pintura("#2f4a3a", rug=0.9), col),
         G.caixa("quadro_calha", (x - L / 2, yp - 0.12, 0.86), (x + L / 2, yp - 0.04, 0.9), _MAD("#7a5636"), col)]
    _marcar(o, suspenso=True)


@componente("podio")
def podio(ctx, p, rng, col):
    """Púlpito de coletiva (frente para −y) com dois microfones."""
    x, y = p["x"], p["y"]; m = _MAD("#5a3a26")
    o = [G.caixa("podio_corpo", (x - 0.35, y - 0.25, 0.0), (x + 0.35, y + 0.25, 1.1), m, col, chanfro=0.02),
         G.caixa("podio_tampo", (x - 0.4, y - 0.32, 1.1), (x + 0.4, y + 0.3, 1.16), m, col, chanfro=0.01),
         G.caixa("podio_brasao", (x - 0.18, y - 0.255, 0.55), (x + 0.18, y - 0.25, 0.85), M.pintura("#d9b44a", rug=0.3, metal=0.6), col)]
    for s in (-1, 1):
        o.append(G.cilindro_eixo(f"mic_haste_{s}", (x + s * 0.08, y - 0.2, 1.16), (x + s * 0.12, y - 0.4, 1.42), 0.008, _PRETO(), col))
        o.append(G.esfera(f"mic_cabeca_{s}", (x + s * 0.12, y - 0.41, 1.44), 0.03, _PRETO(), col, sub=2))
    _marcar(o, suspenso=True)


@componente("painel_fundo")
def painel_fundo(ctx, p, rng, col):
    x, yp = p["x"], p["y_parede"]; L = p.get("largura", 4.0)
    o = [G.caixa("painel", (x - L / 2, yp - 0.06, 0.0), (x + L / 2, yp - 0.02, 2.6), M.pintura(p.get("cor", "#1f3a6b"), rug=0.6), col)]
    for k in range(5):   # faixas decorativas (sem texto)
        o.append(G.caixa(f"painel_faixa_{k}", (x - L / 2, yp - 0.065, 0.3 + k * 0.45), (x + L / 2, yp - 0.06, 0.33 + k * 0.45),
                         M.pintura("#2f5aa0", rug=0.6), col))
    _marcar(o, suspenso=True)


@componente("palacio")
def palacio(ctx, p, rng, col):
    """Edifício governamental modernista genérico: caixa de vidro elevada sobre pilares finos, laje de cobertura, rampa,
    espelho d'água e gramado. As janelas são emissores do grupo 'artificial' (acendem/apagam no compositor)."""
    x, y = p["x"], p["y"]; L, P, A = p.get("comprimento", 80.0), p.get("profundidade", 22.0), p.get("altura", 12.0)
    branco = M.concreto("#ecebe6", desgaste=0.1, sujeira=0.1); vidro = M.vidro("#1c2a36", reflexo=0.15)
    objs = [G.caixa("pal_base", (x - L / 2 - 6, y - P / 2 - 6, 0.0), (x + L / 2 + 6, y + P / 2 + 6, 1.2), branco, col),
            G.caixa("pal_laje", (x - L / 2 - 3, y - P / 2 - 3, A + 1.2), (x + L / 2 + 3, y + P / 2 + 3, A + 2.0), branco, col)]
    objs.append(G.caixa("pal_vidro", (x - L / 2, y - P / 2, 3.2), (x + L / 2, y + P / 2, A + 1.2), vidro, col))
    for k in range(int(L / 6) + 1):   # pilares finos na frente
        px = x - L / 2 - 2 + k * (L + 4) / int(L / 6)
        objs.append(G.caixa(f"pal_pilar_{k}", (px - 0.25, y - P / 2 - 3.0, 1.2), (px + 0.25, y - P / 2 - 2.5, A + 1.2), branco, col))
    jan = M.emissor("#ffd59a", 3.0)
    for k in range(int(L / 3)):
        for nivel in range(2):
            jx = x - L / 2 + 1.5 + k * 3; jz = 4.0 + nivel * 4.0
            j = G.caixa(f"pal_jan_{k}_{nivel}", (jx - 1.1, y - P / 2 - 0.05, jz), (jx + 1.1, y - P / 2 - 0.02, jz + 2.4), jan, col)
            j.lightgroup = "artificial"; objs.append(j)
    rampa = G.rampa("pal_rampa", x - 4, x + 4, y - P / 2 - 30, y - P / 2 - 6, 0.0, 1.2, "+y", branco, col) if hasattr(G, "rampa") else None
    if rampa is not None:
        objs.append(rampa)
    objs.append(G.caixa("pal_espelho", (x - L / 2 - 20, y - P / 2 - 40, -0.05), (x - 6, y - P / 2 - 12, 0.02), M.pintura("#1d4f6b", rug=0.05), col))
    for s in (-1, 1):
        luz = bpy.data.lights.new(f"pal_luz_{s}", "AREA"); luz.size = L * 0.4; luz.energy = 4000.0; luz.color = lin("#ffd59a")[:3]
        lo = bpy.data.objects.new(f"pal_luz_{s}", luz); bpy.context.scene.collection.objects.link(lo)
        lo.location = (x + s * L / 4, y - P / 2 - 2.0, 6.0); lo.rotation_euler = (math.radians(90), 0, 0); lo.lightgroup = "artificial"
    _marcar(objs, suspenso=True)


@componente("suporte_soro")
def suporte_soro(ctx, p, rng, col):
    x, y = p["x"], p["y"]
    o = [G.cilindro("soro_base", (x, y, 0.0), 0.25, 0.03, _METAL(), col, lados=24),
         G.cilindro_eixo("soro_haste", (x, y, 0.03), (x, y, 1.9), 0.012, _METAL(), col),
         G.caixa("soro_bolsa", (x + 0.05, y - 0.04, 1.55), (x + 0.17, y + 0.04, 1.8), M.vidro("#e8f2f4", reflexo=0.2), col, chanfro=0.01)]
    _marcar(o, suspenso=True)
