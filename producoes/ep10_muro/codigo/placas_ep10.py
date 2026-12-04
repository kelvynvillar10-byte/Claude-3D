#!/usr/bin/env python3
"""EP10 — PLACAS (cenários no Blender) da "cidade dividida por um muro".

Receitas novas (kit `cenografia/componentes/muro_ep10.py`):
- BAIRRO: rua de periferia ao longo de y (casas simples e sobrados, buracos com poça, postes e fiação, carros velhos)
  cortada pelo MURO GIGANTE em y = 24 (16 m, porta pequena na calçada da esquerda, x = −5,2). Do outro lado
  (y > 25,4), o MESMO tipo de bairro ("era tudo exatamente igual ao lado pobre").
  Nas câmeras do topo do muro entram as NUVENS e a ESCADA DE OURO que nasce no topo do muro e sobe até o céu.
- MANSAO: no alto, sobre um chão de nuvens: a mansão de mármore, o portão e a grade de ouro, carros de luxo, o
  chafariz e o fim da escada de ouro.
- SALA: a sala de luxo vista de fora pela janela (o sofá de costas para a janela; o ocupante é silhueta 2D).
Uso: placas_ep10.py [--previa] [--so=MUR_geral,MAN_revela]"""
import copy, random, sys, time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(RAIZ))
from cenografia import construir as CO                                     # noqa: E402
from cenografia.nucleo import receita as R, cache as C                     # noqa: E402

MURO_Y = 24.0; MURO_E = 1.4; MURO_H = 16.0; PORTA_X = -5.2
TOPO_Z = MURO_H + 0.25                       # topo da capa do muro (onde o Dudu pisa)
ESC = dict(x=-3.0, y=MURO_Y + MURO_E + 0.15, z=TOPO_Z, degraus=150, espelho=0.18, piso=0.32, largura=2.2)
SAIDA = {"largura": 1080, "altura": 1920, "overscan": 0.25, "amostras": 64, "amostras_por_camada": {"ceu": 4, "longe": 16, "meio": 24, "perto": 24, "frente": 16}}


def _lotes(rng, y0, y1, p_sobrado=0.25):
    out = []; y = y0
    while y1 - y > 0.5:
        est = "sobrado" if rng.random() < p_sobrado else "casa_simples"
        w = rng.uniform(6.5, 8.5) if est == "sobrado" else rng.uniform(5.5, 9.0)
        if y1 - (y + w) < 5.0:
            w = y1 - y
            if w > 10:
                w = w / 2
        out.append({"estilo": est, "largura": round(w, 2)}); y += w
    return out


def bairro(escada=False, nuvens=False):
    rng = random.Random(1010)
    comp = []
    add = lambda tipo_, camada, **p: comp.append({"tipo": tipo_, "camada": camada, "params": p})
    add("rua_trecho", "meio", nome="trecho_a", y0=-10, y1=MURO_Y, marcacao="nenhuma", remendos=9, tampas=2, desgaste=0.85, calcadas=["concreto"], garagens=0.15)
    add("rua_trecho", "longe", nome="trecho_b", y0=MURO_Y + MURO_E, y1=72, marcacao="nenhuma", remendos=8, tampas=1, desgaste=0.85, folhas=20, calcadas=["concreto"], garagens=0.15)
    for lado, xf in ((-1, -6.85), (1, 6.85)):
        add("fachada_quadra", "meio", nome=f"qa{lado}", x_fachada=xf, lado=lado, y0=-10.0, y1=MURO_Y, profundidade=9.0, lotes=_lotes(rng, -10.0, MURO_Y))
        add("fachada_quadra", "longe", nome=f"qb{lado}", x_fachada=xf, lado=lado, y0=MURO_Y + MURO_E, y1=72.0, profundidade=9.0, lotes=_lotes(rng, MURO_Y + MURO_E, 72.0))
    add("fachada_quadra", "longe", nome="qfundo", y_fachada=72.0, lado=1, x0=-16.0, x1=18.0, profundidade=10.0,
        lotes=_lotes(rng, -16.0, 18.0, 0.4))
    # casario distante dos dois lados (o que se vê do alto do muro) e o chão até o horizonte
    for (xa, xb) in ((-160.0, -17.0), (17.0, 160.0)):
        add("casario", "longe", nome=f"cas{int(xa)}", x0=xa, x1=xb, y0=-200.0, y1=MURO_Y - 0.2)
        add("casario", "longe", nome=f"casb{int(xa)}", x0=xa, x1=xb, y0=MURO_Y + MURO_E + 0.2, y1=320.0)
    add("casario", "longe", nome="cas_fundo", x0=-16.5, x1=16.5, y0=82.0, y1=320.0)
    add("casario", "longe", nome="cas_tras", x0=-16.5, x1=16.5, y0=-200.0, y1=-20.0)
    add("muro_gigante", "meio", y=MURO_Y, x0=-45.0, x1=45.0, altura=MURO_H, espessura=MURO_E, porta_x=PORTA_X)
    add("buracos", "meio", lista=[[0.9, 8.0, 0.55], [-1.4, 12.5, 0.4], [1.8, 15.8, 0.7], [-0.6, 19.5, 0.45], [2.3, 3.5, 0.5], [-2.2, 5.2, 0.35]], faixa=[-2.8, -8.0, 2.8, 22.5], n=8, pocas=0.55)
    add("buracos", "longe", faixa=[-2.8, 27.0, 2.8, 70.0], n=16, pocas=0.5)
    for i, (y, cam) in enumerate(((1.5, "frente"), (14.5, "meio"), (34.0, "longe"), (52.0, "longe"), (68.0, "longe"))):
        add("poste_concreto", cam, x=-3.95, y=y, lado=1, linha="a" if y < MURO_Y else "b", id=301 + i, transformador=(i == 1))   # uma linha de fios de cada lado do muro
    add("fiacao", "meio", sobras=0.9)
    add("estacionamento", "meio", nome="est_a", lado=1, y0=-8.0, y1=22.0, ocupacao=0.35, tipos={"hatch": 3, "picape": 2, "furgao": 1}, evitar=[])
    add("estacionamento", "longe", nome="est_b", lado=-1, y0=28.0, y1=70.0, ocupacao=0.3, tipos={"hatch": 3, "picape": 2}, evitar=[])
    livres = [[-6.9, 17.0, -3.6, 24.0]]       # calçada da porta do muro livre
    add("ambientacao", "meio", nome="amb_a", faixas=[[-6.55, -8.0, -6.0, 22.0, 180], [6.0, -8.0, 6.55, 22.0, 0], [4.15, -8.0, 4.65, 22.0, 0]],
        itens={"sacos": 6, "conteiner": 1, "bicicleta": 2, "vaso": 2, "arbusto": 2, "cones": 1}, livres=livres, dist_min=0.6, corredores=[[-5.6, -8.0, -4.6, 24.0]])
    add("ambientacao", "longe", nome="amb_b", faixas=[[-6.55, 27.0, -6.0, 70.0, 180], [6.0, 27.0, 6.55, 70.0, 0]],
        itens={"sacos": 6, "conteiner": 2, "bicicleta": 2, "vaso": 2}, livres=[], dist_min=0.6, corredores=[])
    add("arborizacao", "longe", nome="arb", faixa_y=[-10, 72], novos_canteiros=[[4.3, -8.0, 20.0], [4.3, 30.0, 70.0]], passo=14.0, livres=livres)
    if escada:
        add("escada_ouro", "meio", **ESC)
    if nuvens:
        for k, (x, y, z, t) in enumerate(((2.5, 30.0, 18.5, 7.0), (-8.0, 33.0, 21.0, 8.0), (4.0, 40.0, 24.5, 9.0), (-6.0, 47.0, 29.0, 10.0),
                                          (3.0, 55.0, 33.5, 10.0), (-4.0, 63.0, 37.5, 12.0), (-2.0, 70.0, 41.5, 14.0), (6.0, 66.0, 44.0, 12.0))):
            add("nuvem", "longe", nome=f"nv{k}", x=x, y=y, z=z, tamanho=t)
    return {"nome": "ep10_bairro", "descricao": "EP10: bairro de periferia cortado pelo muro gigante", "semente": 1010, "saida": copy.deepcopy(SAIDA),
            "camera": {"pos": [0, 0, 1.6], "alvo": [0, 20, 2], "lente_mm": 24}, "luz": {"preset": "manha"},
            "camadas": ["ceu", "longe", "meio", "perto", "frente"], "ancoras": {},
            "textos_permitidos": ["ALUGA-SE", "MODO CURIOSO"], "textos_numericos_permitidos": "números de casa e de poste: só algarismos (1 a 4)",
            "componentes": comp}


def mansao():
    comp = []
    add = lambda tipo_, camada, **p: comp.append({"tipo": tipo_, "camada": camada, "params": p})
    add("piso_nuvens", "meio", x0=-70, x1=70, y0=-60, y1=60, z=0.0, blocos=70, livres=[[-25, -45, 25, 20]])
    add("mansao", "meio", x=0.0, y=0.0, z=0.0, largura=30.0, profundidade=16.0, recuo_portao=14.0)
    for k, (tp, x, y, rot, cor, met) in enumerate((("esportivo", -9.0, -8.5, 20, "#b3121c", 0.8), ("suv", -12.5, -5.5, 15, "#111214", 0.7),
                                                   ("esportivo", 9.0, -9.0, 160, "#d9a93c", 0.95), ("esportivo", 12.8, -6.0, 165, "#121418", 0.8),
                                                   ("seda", -16.0, -10.0, 90, "#1c2f55", 0.8), ("esportivo", 16.5, -10.5, 90, "#f4f4f2", 0.5))):
        add("veiculo", "meio", nome=f"luxo{k}", tipo=tp, x=x, y=y, rot_graus=rot, cor=cor, metal=met, sujeira=0.0)
    for k, (x, y, z, t) in enumerate(((-30, 25, 3, 16), (32, 20, 2, 18), (-40, -20, 1, 14), (38, -30, 1, 14), (0, 45, 5, 22), (-18, -50, -1, 12))):
        add("nuvem", "longe", nome=f"nvm{k}", x=x, y=y, z=z, tamanho=t)
    return {"nome": "ep10_mansao", "descricao": "EP10: mansão de mármore sobre as nuvens", "semente": 1011, "saida": copy.deepcopy(SAIDA),
            "camera": {"pos": [0, -36, 1.7], "alvo": [0, 0, 6], "lente_mm": 20}, "luz": {"preset": "manha"},
            "camadas": ["ceu", "longe", "meio", "perto", "frente"], "ancoras": {}, "textos_permitidos": [], "componentes": comp}


def sala():
    comp = [{"tipo": "camera_macro", "camada": "meio", "params": {"clip_inicio_m": 0.02}},
            {"tipo": "sala_luxo", "camada": "meio", "params": {"x0": -4.0, "x1": 4.0, "y0": -2.8, "y1": 3.6, "pe_direito": 4.2, "janela_x": [-0.9, 0.9],
                                                                "janela_z": [0.7, 2.6], "sofa": [0.0, 0.6], "lareira_x": 0.0}}]
    return {"nome": "ep10_sala_luxo", "descricao": "EP10: sala de luxo vista pela janela", "semente": 1012,
            "saida": {"largura": 1080, "altura": 1920, "overscan": 0.25, "amostras": 64, "amostras_por_camada": {"ceu": 2, "longe": 32, "meio": 40, "perto": 32}},
            "camera": {"pos": [0.3, -3.4, 1.75], "alvo": [0.0, 0.6, 1.0], "lente_mm": 24}, "luz": {"preset": "tarde_sala"},
            "camadas": ["ceu", "longe", "meio", "perto"], "ancoras": {}, "textos_permitidos": [], "componentes": comp}


TZ = TOPO_Z
CAMS = {   # nome: (receita, opções, câmera)
    "MUR_geral": ("bairro", {}, {"pos": [2.0, -14.0, 7.5], "alvo": [-0.5, MURO_Y, 9.0], "lente_mm": 18}),
    "MUR_rua": ("bairro", {}, {"pos": [0.5, 2.0, 1.6], "alvo": [-0.8, MURO_Y, 3.0], "lente_mm": 18}),
    "MUR_calcada": ("bairro", {}, {"pos": [-1.2, 12.0, 1.5], "alvo": [-6.5, 14.5, 2.0], "lente_mm": 20}),
    "POB_casas": ("bairro", {}, {"pos": [2.5, 4.0, 1.6], "alvo": [-6.85, 7.5, 2.4], "lente_mm": 22}),
    "POB_buraco": ("bairro", {}, {"pos": [-0.6, 2.0, 0.55], "alvo": [0.9, 9.0, 0.0], "lente_mm": 24}),
    "MUR_porta": ("bairro", {}, {"pos": [-2.6, 20.0, 1.45], "alvo": [PORTA_X, MURO_Y, 1.4], "lente_mm": 22}),
    "MUR_base": ("bairro", {}, {"pos": [-1.6, 17.5, 1.0], "alvo": [-3.2, MURO_Y, 7.5], "lente_mm": 18}),
    "MUR_esc_baixo": ("bairro", {}, {"pos": [-1.2, MURO_Y - 3.6, 1.05], "alvo": [-3.2, MURO_Y, 1.9], "lente_mm": 24}),       # escalada de perto, 3/4 de trás
    "MUR_esc_lado": ("bairro", {}, {"pos": [0.5, MURO_Y - 3.0, 9.7], "alvo": [-3.2, MURO_Y - 0.3, 6.4], "lente_mm": 24}),        # escalada de lado, no alto
    "MUR_topo": ("bairro", {}, {"pos": [-2.0, 22.4, TZ + 2.3], "alvo": [-3.0, 44.0, 6.0], "lente_mm": 20}),
    "MUR_alem": ("bairro", {}, {"pos": [-3.0, MURO_Y + 0.7, TZ + 1.65], "alvo": [-1.0, 58.0, 1.5], "lente_mm": 22}),
    "MUR_frente": ("bairro", {}, {"pos": [-1.2, MURO_Y + 6.0, TZ + 1.0], "alvo": [-3.0, MURO_Y + 0.7, TZ + 0.9], "lente_mm": 26}),
    "MUR_ladob": ("bairro", {}, {"pos": [1.0, 30.0, 1.6], "alvo": [-1.0, 52.0, 2.5], "lente_mm": 22}),
    "ESC_revela": ("bairro", {"escada": True, "nuvens": True}, {"pos": [-0.4, MURO_Y + 0.5, TZ + 1.5], "alvo": [-3.4, 46.0, TZ + 13.0], "lente_mm": 20}),
    "ESC_lado": ("bairro", {"escada": True, "nuvens": True}, {"pos": [16.0, 40.0, TZ + 11.0], "alvo": [-3.0, 44.0, TZ + 9.5], "lente_mm": 30}),
    "ESC_subida": ("bairro", {"escada": True, "nuvens": True}, {"pos": [8.0, 50.0, TZ + 14.3], "alvo": [-3.0, 50.3, TZ + 14.0], "lente_mm": 30}),
    "ESC_base": ("bairro", {"escada": True, "nuvens": True}, {"pos": [-0.2, MURO_Y - 1.2, TZ + 1.3], "alvo": [-3.0, MURO_Y + 4.0, TZ + 2.4], "lente_mm": 20}),
    "MAN_revela": ("mansao", {}, {"pos": [1.5, -36.5, 1.7], "alvo": [0.0, 0.0, 6.0], "lente_mm": 20}),
    "MAN_portao": ("mansao", {}, {"pos": [1.0, -20.0, 1.6], "alvo": [0.0, -14.0, 2.2], "lente_mm": 22}),
    "MAN_carros": ("mansao", {}, {"pos": [-3.0, -13.0, 1.4], "alvo": [10.0, -8.0, 0.9], "lente_mm": 22}),
    "MAN_fachada": ("mansao", {}, {"pos": [-1.0, -11.5, 1.5], "alvo": [-5.0, 0.0, 4.5], "lente_mm": 20}),
    "MAN_janela": ("mansao", {}, {"pos": [-9.6, -3.4, 1.65], "alvo": [-6.67, 0.0, 1.9], "lente_mm": 24}),
    "SAL_janela": ("sala", {}, {"pos": [0.25, -4.7, 1.7], "alvo": [0.0, 0.6, 1.15], "lente_mm": 24}),
    "SAL_perto": ("sala", {}, {"pos": [0.15, -1.6, 1.55], "alvo": [0.0, 0.6, 1.05], "lente_mm": 26}),
}


def specs(previa=False):
    S = {}
    for nome, (rec, op, cam) in CAMS.items():
        r = bairro(**op) if rec == "bairro" else (mansao() if rec == "mansao" else sala())
        r["camera"] = copy.deepcopy(cam); r["nome"] = f"ep10_{nome.lower()}"
        S[nome] = dict(receita=r)
    if previa:
        for sp in S.values():
            r = sp["receita"]
            r["saida"].update(largura=270, altura=480, amostras=8, amostras_por_camada={k: 2 for k in r["saida"].get("amostras_por_camada", {"ceu": 1})})
    return S


def pasta(nome, S):
    return C.pasta(R.chave(S[nome]["receita"]))


if __name__ == "__main__":
    previa = "--previa" in sys.argv
    so = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--so=")), None)
    for nome, sp in specs(previa).items():
        if so and nome not in so:
            continue
        t = time.time(); k, m, hit = CO.construir(sp["receita"])
        qa = m.get("qa_cena", {})
        print(nome, k[:12], "cache" if hit else f"{time.time() - t:.0f} s", "flutuando:", qa.get("nada_flutuando", {}).get("flutuando"),
              "textos:", qa.get("textos"), C.pasta(k), flush=True)
