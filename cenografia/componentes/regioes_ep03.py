"""Cenografia — kit das REGIÕES do EP03 ("E se o Brasil virasse 5 países?"). Escala real, procedural, sem texto 3D.

Peças:
- terreno        chão grande (grama, terra, areia) com ondulação suave
- lavoura        fileiras de plantação (soja verde, trigo dourado…) em relevo, com rua de terra entre os talhões
- silos          bateria de silos metálicos com telhado cônico e passarela
- aerogerador    torre e nacele (as pás são desenhadas em 2D no compositor, girando, no ponto 'cubo' da receita)
- mar            superfície do mar (pintura azul-esverdeada de baixa rugosidade, reflete o céu) e faixa de espuma
- floresta       dossel denso (aglomerados de folhas instanciados) para vista aérea, com clareira opcional para um rio
- rio            fita de água sinuosa
- fabrica        galpões com chaminé (indústria genérica, sem marca)
"""
import math
import bpy, bmesh
from mathutils import Vector, noise
from cenografia.nucleo.registro import componente
from cenografia.nucleo import geometria as G, materiais as M
from cenografia.componentes.ambientacao import _aglomerado, _inst, FOLHAS
from cenografia.componentes.interior import _grade, _marcar

TEXTOS_KIT = []


def _mar_mat(cor="#1f6f8b"):
    return M.pintura(cor, rug=0.06)


@componente("terreno")
def terreno(ctx, p, rng, col):
    x0, y0, x1, y1 = p["area"]; amp = p.get("ondulacao", 0.4); esc = p.get("escala_ondas", 0.02)
    tipo = p.get("material", "grama")
    mat = {"grama": lambda: M.grama(p.get("cor", "#6a8f3a"), escala=2.0, seca=p.get("seca", 0.3)),
           "terra": lambda: M.terra(p.get("cor", "#7a4a2e")),
           "areia": lambda: M.terra(p.get("cor", "#e6d2a2"))}[tipo]()
    sem = p.get("semente_ondas", 3)
    o = _grade("terreno", x0, y0, x1, y1, p.get("res", 90), p.get("res", 90),
               lambda x, y: amp * noise.noise(Vector((x * esc + sem, y * esc, 0.0))), mat, col)
    o["chao"] = True


@componente("lavoura")
def lavoura(ctx, p, rng, col):
    """Fileiras paralelas ao eixo y entre x0..x1, 'passo' m entre fileiras. Cada fileira é uma malha própria (perfil de
    copa arredondado extrudado ao longo do y, com o topo ondulado por ruído), sem subdivisão (que encolheria a fileira)."""
    x0, y0, x1, y1 = p["area"]; passo = p.get("passo", 0.55); h = p.get("altura", 0.55); w = passo * 0.66
    cores = p.get("cores", ["#4f8a2e", "#5c9a36", "#467e29"]); seg = p.get("segmento", 0.35); rz = p.get("ruido", 0.09)
    x = x0; i = 0
    while x < x1:
        bm = bmesh.new(); anel = []; n = int((y1 - y0) / seg) + 1; sem = rng.uniform(0, 100)
        for k in range(n + 1):
            y = y0 + (y1 - y0) * k / n
            nz = noise.noise(Vector((x * 0.7 + sem, y * 2.3, 0.0))); nl = noise.noise(Vector((x * 0.7 + sem, y * 1.7, 5.0)))
            hz = h * (0.92 + rz * 3.0 * nz); ww = w * (1.0 + 0.35 * nl)          # moitas: altura e largura variam planta a planta
            perfil = [(-ww / 2, 0.0), (-ww * 0.46, hz * 0.62), (-ww * 0.25, hz * 0.95), (0.0, hz), (ww * 0.25, hz * 0.93), (ww * 0.46, hz * 0.6), (ww / 2, 0.0)]
            anel.append([bm.verts.new((x + dx, y, dz)) for dx, dz in perfil])
            if k:
                for j in range(len(perfil) - 1):
                    bm.faces.new((anel[k - 1][j], anel[k - 1][j + 1], anel[k][j + 1], anel[k][j]))
        for anel_fim in (anel[0], anel[-1]):                      # tampas nas pontas (sem ver o "túnel" por dentro)
            bm.faces.new(anel_fim if anel_fim is anel[-1] else list(reversed(anel_fim)))
        o = G._obj(f"fileira_{i}", bm, M.folhagem(cores[i % len(cores)], 3.0, sss=0.0), col, liso=True); o["suspenso"] = True
        x += passo; i += 1


@componente("silos")
def silos(ctx, p, rng, col):
    x, y = p["x"], p["y"]; n = p.get("n", 3); r = p.get("raio", 4.0); h = p.get("altura", 14.0)
    met = M.pintura("#c9ccd1", rug=0.35, metal=0.85); teto = M.pintura("#b7bac0", rug=0.3, metal=0.85)
    objs = []
    for k in range(n):
        cx = x + k * (2 * r + 1.2)
        objs.append(G.cilindro(f"silo_{k}", (cx, y, 0.0), r, h, met, col, lados=48))
        objs.append(G.cilindro(f"silo_teto_{k}", (cx, y, h), r * 1.02, r * 0.55, teto, col, lados=48, raio_topo=0.4))
        for a in range(8):   # anéis (frisos)
            objs.append(G.cilindro(f"silo_anel_{k}_{a}", (cx, y, 1.5 + a * h / 9), r * 1.01, 0.12, M.pintura("#a9adb3", rug=0.4, metal=0.8), col, lados=48))
    objs.append(G.caixa("silo_passarela", (x - r, y - 0.6, h + r * 0.45), (x + (n - 1) * (2 * r + 1.2) + r, y + 0.6, h + r * 0.45 + 0.4),
                        M.pintura("#8a8f96", rug=0.5, metal=0.7), col))
    _marcar(objs, suspenso=True)


@componente("aerogerador")
def aerogerador(ctx, p, rng, col):
    x, y = p["x"], p["y"]; h = p.get("altura", 80.0); s = h / 80.0
    branco = M.pintura("#eef0f2", rug=0.35)
    t = G.cilindro(f"aero_torre_{x}_{y}", (x, y, 0.0), 2.2 * s, h, branco, col, lados=40, raio_topo=1.3 * s)
    rot = math.radians(p.get("rot_graus", 0.0)); dx, dy = math.cos(rot), math.sin(rot)
    nac = G.caixa(f"aero_nacele_{x}_{y}", (-2.0 * s, -1.6 * s, -1.6 * s), (6.0 * s, 1.6 * s, 1.8 * s), branco, col, chanfro=0.4 * s)
    nac.location = (x, y, h); nac.rotation_euler = (0, 0, rot)
    cubo = G.esfera(f"aero_cubo_{x}_{y}", (0, 0, 0), 1.5 * s, branco, col, sub=2); cubo.location = (x - dx * 2.6 * s, y - dy * 2.6 * s, h)
    _marcar([t, nac, cubo], suspenso=True)


@componente("mar")
def mar(ctx, p, rng, col):
    x0, y0, x1, y1 = p["area"]
    o = _grade("mar", x0, y0, x1, y1, 80, 80, lambda x, y: 0.12 * math.sin(0.7 * x + 0.3 * y) + 0.06 * noise.noise(Vector((x * 0.2, y * 0.2, 1.0))),
               _mar_mat(p.get("cor", "#1f6f8b")), col)
    o.location.z = p.get("z", -0.15); o["suspenso"] = True
    if p.get("espuma"):   # faixa de espuma na beira (linha y = espuma)
        ye = p["espuma"]
        f = _grade("espuma", x0, ye - 1.2, x1, ye + 0.6, 120, 4, lambda x, y: 0.04 * math.sin(1.3 * x), M.pintura("#f4f6f4", rug=0.6), col)
        f.location.z = p.get("z", -0.15) + 0.06; f["suspenso"] = True


@componente("floresta")
def floresta(ctx, p, rng, col):
    """Dossel denso: aglomerados de folhas (instâncias) em grade irregular; 'livre' = faixa sem árvores (rio)."""
    x0, y0, x1, y1 = p["area"]; passo = p.get("passo", 6.0); livre = p.get("livre")
    cores = FOLHAS["frondosa"] + ["#2f5a24", "#3b6b2b"]
    i = 0; y = y0
    while y < y1:
        x = x0 + (passo / 2 if int((y - y0) / passo) % 2 else 0)
        while x < x1:
            px, py = x + rng.uniform(-passo * 0.4, passo * 0.4), y + rng.uniform(-passo * 0.4, passo * 0.4)
            if livre and abs(px - livre(py)) < p.get("largura_livre", 30.0) / 2 + 4:
                x += passo; continue
            s = passo * rng.uniform(0.55, 0.85); z = p.get("altura", 22.0) * rng.uniform(0.85, 1.1)
            _inst(f"copa_{i}", _aglomerado(rng.randint(0, 3)), (px, py, z), (s, s, s * 0.8), (0, 0, rng.uniform(0, 6.28)),
                  M.folhagem(rng.choice(cores), 0.2, sss=0.0), col)
            i += 1; x += passo
        y += passo * 0.86


def _curva_rio(p):
    a, f, x0 = p.get("amplitude", 60.0), p.get("frequencia", 0.006), p.get("x_centro", 0.0)
    return lambda y: x0 + a * math.sin(f * y * 2 * math.pi)


@componente("rio")
def rio(ctx, p, rng, col):
    y0, y1 = p["y0"], p["y1"]; L = p.get("largura", 30.0); c = _curva_rio(p); n = 160
    bm = bmesh.new(); esq, dir_ = [], []
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n; x = c(y)
        esq.append(bm.verts.new((x - L / 2, y, p.get("z", 0.6)))); dir_.append(bm.verts.new((x + L / 2, y, p.get("z", 0.6))))
        if i:
            bm.faces.new((esq[i - 1], esq[i], dir_[i], dir_[i - 1]))
    o = G._obj("rio", bm, _mar_mat(p.get("cor", "#3f6f5a")), col)
    o["suspenso"] = True


@componente("floresta_rio")
def floresta_rio(ctx, p, rng, col):
    """Floresta com o rio cortando no meio (mesma curva nos dois)."""
    c = _curva_rio(p.get("rio", {}))
    floresta(ctx, dict(p, livre=c, largura_livre=p.get("rio", {}).get("largura", 30.0)), rng, col)
    rp = dict(p.get("rio", {})); rp.setdefault("y0", p["area"][1]); rp.setdefault("y1", p["area"][3])
    rio(ctx, rp, rng, col)


@componente("fabrica")
def fabrica(ctx, p, rng, col):
    x, y = p["x"], p["y"]; objs = []
    parede = M.pintura(p.get("cor", "#d9d4c8"), rug=0.7, desgaste=0.3); telhado = M.chapa_ondulada("#8a9098")
    for k in range(p.get("galpoes", 3)):
        gx = x + k * 22
        objs.append(G.caixa(f"galpao_{k}", (gx, y, 0.0), (gx + 20, y + 40, 9.0), parede, col, chanfro=0.1))
        tp = G.prisma(f"galpao_teto_{k}", [(gx - 0.5, y - 0.5), (gx + 20.5, y - 0.5), (gx + 20.5, y + 40.5), (gx - 0.5, y + 40.5)], 9.0, 9.6, telhado, col)
        objs.append(tp)
    ch = G.cilindro("chamine", (x + 66, y + 10, 0.0), 1.6, 32.0, M.tijolo("#9c4f35"), col, lados=32, raio_topo=1.2)
    objs.append(ch)
    _marcar(objs, suspenso=True)
