#!/usr/bin/env python3
"""Minissérie "E se Matheus pudesse ver o futuro…", EP1 — PLACAS (cenários 3D no Blender).

Um só bairro para o episódio inteiro (continuidade): a rua comercial da E6 (`cenografia/receitas/e6_rua.json`) com a
quadra da esquerda toda de lojas (padaria, lanchonete…) e, na calçada da direita, a AGÊNCIA BANCÁRIA genérica
(`cenografia/componentes/banco_ms01.py`, porta em y = 11) — a mesma que aparece de dia ao fundo e à noite no assalto.
Detalhe urbano no nível das referências (`detalhe_urbano`).
Horários: manhã (esbarrão, a mulher no ponto) · fim de tarde (o reencontro) · crepúsculo (a corrida) · noite molhada (banco).
Avenida da visão 1: a mesma receita ao meio-dia, no cruzamento, com trânsito.
Casa da mulher (visão 2): a sala do EP02 (mesma receita → placas já em cache).
CARRO da visão 1: um carro 3D sozinho (camada "meio" com alfa) fotografado em 16 ângulos à volta dele (turntable):
na cena ele desliza e a cada quadro entra o ângulo da derrapagem.
Uso: placas_ms01.py [--previa] [--so=A,B] [--lista]"""
import copy, json, math, random, sys, time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "producoes/ep02_presente_videogame/codigo"))
from cenografia import construir as CO                                     # noqa: E402
from cenografia.nucleo import receita as R, cache as C                     # noqa: E402

BASE = json.loads((RAIZ / "cenografia/receitas/e6_rua.json").read_text())
BANCO = dict(x=6.85, y0=5.0, y1=17.0, D=12.0)            # a agência (fachada x = 6,85; porta no meio, y = 11)
PORTA_Y = (BANCO["y0"] + BANCO["y1"]) / 2
CORREDOR = [-5.45, -3.0, -4.75, 16.0]                    # calçada da esquerda livre (onde o Matheus anda)
FRENTE_BANCO = [3.6, 4.0, 6.9, 18.0]                     # calçada da agência livre
LIVRES = [[-6.9, -3.0, -3.6, 13.0], FRENTE_BANCO]


def _lotes_comerciais(rng, y0, y1, acesas=0.5):
    out = []; y = y0
    while y1 - y > 0.5:
        w = rng.uniform(5.0, 7.5)
        if y1 - (y + w) < 4.0:
            w = y1 - y
        out.append({"estilo": "comercial", "largura": round(w, 2), "p_aberta": 0.7, "p_toldo": 0.8, "acesas": acesas,
                    "andares": rng.choice([1, 2, 2, 3])}); y += w
    return out


def rua(hora="manha", molhada=False, transito=False):
    r = copy.deepcopy(BASE); rng = random.Random(9101)
    r["nome"] = f"ms01_rua_{hora}"; r["descricao"] = "MS01: rua comercial do bairro com a agência bancária"
    r["luz"] = {"preset": hora}
    noite = hora in ("noite", "crepusculo")
    for c in r["componentes"]:
        t, p = c["tipo"], c["params"]
        if t in ("rua_trecho", "cruzamento") and molhada:
            p["umidade"] = 0.85
        if t == "fachada_quadra" and p.get("nome") == "qe1":
            p["lotes"] = _lotes_comerciais(rng, p["y0"], p["y1"], 0.6 if noite else 0.3)
        elif t == "fachada_quadra" and p.get("nome") == "qd1":
            p["lotes"] = (_lotes_comerciais(rng, p["y0"], BANCO["y0"], 0.5) + [{"estilo": "agencia", "largura": BANCO["y1"] - BANCO["y0"], "andares": 2}]
                          + _lotes_comerciais(rng, BANCO["y1"], p["y1"], 0.5))
            p["profundidade"] = BANCO["D"]
        elif t == "fachada_quadra":
            p.setdefault("estilos", {"residencial": 0.35, "comercial": 0.5, "sobrado": 0.15})
        if t == "ambientacao" and p.get("nome") == "ponto":
            p["faixas"] = [[4.25, -5.5, 4.6, 3.0, 0]]
        if t == "ambientacao" and p.get("nome") == "banca":
            p["faixas"] = [[5.85, 18.2, 5.95, 22.5, 0]]
        if t in ("ambientacao", "mesas_bar") and "livres" in p:
            p["livres"] = copy.deepcopy(LIVRES)
        if t == "arborizacao" and p.get("nome") == "arb_m":
            p["livres"] = copy.deepcopy(LIVRES)
        if t == "estacionamento" and p.get("nome") == "est_d1":
            p["evitar"] = [[3.5, 18.5], [17.5, 21.0]]
    comp = r["componentes"]
    comp.append({"tipo": "detalhe_urbano", "camada": "meio", "params": {
        "p_pichacao": 0.7, "cartazes": 26, "estandartes": True, "sujeira": 70, "area": [-26, -8, 26, 74],
        "faixas_sujeira": [[-6.6, -5.0, -3.9, 20.0], [3.9, -5.0, 6.6, 3.5], [-3.2, -5.0, 3.2, 20.0]]}})
    # pátina de fachada e chão (pedido do diretor de 09/12/2026: "mais texturas… detalhes igual às referências")
    comp.append({"tipo": "patina", "camada": "meio", "params": {
        "faces": [["x", 1, 6.2, -8, 74, 12], ["x", -1, -6.2, -8, 74, 12],
                  ["y", -1, 23.85, -24.4, -17.0, 10], ["y", -1, 23.85, 17.0, 24.4, 10], ["y", 1, 36.15, -24.4, -17.0, 10],
                  ["y", 1, 36.15, 17.0, 24.4, 10], ["x", -1, -23.8, 17, 43, 10], ["x", 1, 23.8, 17, 43, 10], ["y", 1, 71.3, -16, 18, 10]],
        "chao": [[3.9, -6, 6.8, 23, "calcada"], [-6.8, -6, -3.9, 23, "calcada"], [3.9, 37, 6.8, 72, "calcada"], [-6.8, 37, -3.9, 72, "calcada"],
                 [-3.5, -6, 3.5, 72, "rua"], [-24, 26.5, 24, 33.5, "rua"]],
        "n_chao": 320}})
    if transito:       # avenida da visão: o cruzamento cheio de carros parados no sinal e ônibus
        for k, (tp, x, y, rot, cor) in enumerate((("hatch", 1.75, 22.0, 90, "#2f6fb0"), ("suv", -1.75, 37.5, -90, "#d8d8d4"),
                                                  ("seda", -6.0, 28.25, 0, "#3a3a3e"), ("hatch", 9.5, 31.75, 180, "#d9a93c"),
                                                  ("furgao", -11.0, 28.25, 0, "#f2f2ee"), ("seda", 13.5, 31.75, 180, "#8a1f1f"),
                                                  ("hatch", 1.75, 15.5, 90, "#4a7a4a"))):
            comp.append({"tipo": "veiculo", "camada": "meio", "params": {"nome": f"tr{k}", "tipo": tp, "x": x, "y": y, "rot_graus": rot, "cor": cor, "metal": 0.4}})
    r["textos_permitidos"] = sorted(set(r.get("textos_permitidos", [])) | {"MODO CURIOSO", "BANCO"})
    return r


def carro(ang, cor="#b3261e"):
    """O carro da visão sozinho (camada meio, com alfa), visto de um ângulo ang (graus) à volta dele."""
    a = math.radians(ang); d = 9.5
    pos = [round(d * math.cos(a), 3), round(d * math.sin(a), 3), 1.9]
    return {"nome": f"ms01_carro_{ang:03d}", "descricao": "MS01: carro da visão 1 (turntable)", "semente": 9105,
            "saida": {"largura": 900, "altura": 900, "overscan": 0.0, "amostras": 48, "amostras_por_camada": {"ceu": 1, "meio": 48}},
            "camera": {"pos": pos, "alvo": [0.0, 0.0, 0.62], "lente_mm": 50}, "luz": {"preset": "meio_dia"},
            "camadas": ["ceu", "meio"], "ancoras": {}, "textos_permitidos": [],
            "componentes": [{"tipo": "veiculo", "camada": "meio", "params": {"nome": "carro_visao", "tipo": "hatch", "x": 0.0, "y": 0.0,
                                                                            "rot_graus": 0.0, "cor": cor, "metal": 0.5, "sujeira": 0.1}}]}


PY = PORTA_Y
CAMS = {   # nome: (horário, opções, câmera)
    # ---- manhã (esbarrão, primeira visão, a mulher no ponto)
    "CEN_geral":   ("manha", {}, {"pos": [1.6, -5.5, 5.8], "alvo": [-4.4, 11.0, 0.8], "lente_mm": 20}),        # do alto: a calçada e a rua
    "CEN_rua":     ("manha", {}, {"pos": [0.6, -6.5, 1.7], "alvo": [-0.6, 30.0, 2.6], "lente_mm": 20}),         # a rua de frente: ônibus, lojas
    "CEN_calcada": ("manha", {}, {"pos": [-1.2, 8.0, 1.25], "alvo": [-5.3, 8.6, 1.15], "lente_mm": 24}),        # de lado: andar de perfil
    "CEN_medio":   ("manha", {}, {"pos": [-3.55, 3.1, 1.15], "alvo": [-5.05, 6.6, 0.95], "lente_mm": 28}),      # médio 3/4
    "CEN_close":   ("manha", {}, {"pos": [-4.85, 3.25, 0.9], "alvo": [-5.05, 6.3, 1.4], "lente_mm": 40}),     # close baixo
    "CEN_ots":     ("manha", {}, {"pos": [-4.55, 3.55, 1.5], "alvo": [-5.05, 6.2, 1.25], "lente_mm": 32}),      # por cima do ombro
    "CEN_ponto":   ("manha", {}, {"pos": [6.65, 1.0, 1.35], "alvo": [3.0, 0.4, 1.1], "lente_mm": 18}),        # o ponto: da calçada (junto às lojas) para a rua; o abrigo atrás
    # ---- fim de tarde (o reencontro)
    "TAR_geral":   ("tarde_dourada", {}, {"pos": [1.6, -5.5, 5.8], "alvo": [-4.4, 11.0, 0.8], "lente_mm": 20}),
    "TAR_calcada": ("tarde_dourada", {}, {"pos": [-1.2, 8.0, 1.25], "alvo": [-5.3, 8.6, 1.15], "lente_mm": 24}),
    "TAR_medio":   ("tarde_dourada", {}, {"pos": [-3.55, 3.1, 1.15], "alvo": [-5.05, 6.6, 0.95], "lente_mm": 28}),
    "TAR_close":   ("tarde_dourada", {}, {"pos": [-4.85, 3.25, 0.9], "alvo": [-5.05, 6.3, 1.4], "lente_mm": 40}),
    "TAR_cruza":   ("tarde_dourada", {}, {"pos": [-6.2, 6.9, 1.6], "alvo": [5.2, 12.5, 1.45], "lente_mm": 24}),     # do outro lado: o homem e o banco
    "TAR_ots":     ("tarde_dourada", {}, {"pos": [3.9, 9.6, 1.5], "alvo": [4.9, 12.4, 1.3], "lente_mm": 30}),        # calçada do banco: os dois de perto
    # ---- crepúsculo (a corrida, o aviso, "maluco")
    "CRE_calcada": ("crepusculo", {}, {"pos": [-1.2, 8.0, 1.25], "alvo": [-5.3, 8.6, 1.15], "lente_mm": 24}),
    "CRE_ots":     ("crepusculo", {}, {"pos": [3.9, 9.6, 1.5], "alvo": [4.9, 12.4, 1.3], "lente_mm": 30}),        # calçada do banco: o aviso
    "CRE_close":   ("crepusculo", {}, {"pos": [-4.85, 3.25, 0.9], "alvo": [-5.05, 6.3, 1.4], "lente_mm": 40}),
    # ---- noite (o banco)
    "BAN_geral":   ("noite", {"molhada": True}, {"pos": [-6.0, -1.0, 3.4], "alvo": [6.85, 11.5, 2.2], "lente_mm": 18}),   # a fachada de longe
    "BAN_fachada": ("noite", {"molhada": True}, {"pos": [-2.6, 4.0, 1.55], "alvo": [6.85, 11.5, 2.4], "lente_mm": 20}),
    "BAN_porta":   ("noite", {"molhada": True}, {"pos": [4.2, 6.6, 0.85], "alvo": [6.85, PY, 1.55], "lente_mm": 24}),    # baixo, a porta
    "BAN_vidro":   ("noite", {"molhada": True}, {"pos": [5.5, 15.2, 1.55], "alvo": [12.5, 11.5, 1.25], "lente_mm": 24}),  # de fora para dentro
    "BAN_rua":     ("noite", {"molhada": True}, {"pos": [6.0, 15.5, 1.5], "alvo": [3.6, 4.0, 1.45], "lente_mm": 24}),    # da porta para a calçada
    "BAN_interior": ("noite", {"molhada": True}, {"pos": [8.1, 9.0, 1.5], "alvo": [15.5, 12.8, 1.15], "lente_mm": 20}),   # dentro: caixas e fila
    "BAN_saida":   ("noite", {"molhada": True}, {"pos": [14.2, 14.2, 1.5], "alvo": [6.85, 9.8, 1.35], "lente_mm": 22}),  # dentro, olhando a porta e a rua
    "BAN_chao":    ("noite", {"molhada": True}, {"pos": [9.2, 8.6, 3.75], "alvo": [11.6, 12.2, 0.15], "lente_mm": 18}),  # de cima, o piso
    # ---- avenida da visão 1 (meio-dia, trânsito)
    "AVE_geral":   ("meio_dia", {"transito": True}, {"pos": [-13.0, 25.5, 3.2], "alvo": [10.0, 31.0, 0.6], "lente_mm": 20}),
    "AVE_rua":     ("meio_dia", {"transito": True}, {"pos": [0.6, 52.0, 1.0], "alvo": [0.0, 26.0, 0.7], "lente_mm": 24}),
}
ANGULOS = [round(i * 22.5) for i in range(16)]


def specs(previa=False):
    S = {}
    for nome, (hora, op, cam) in CAMS.items():
        r = rua(hora, **op); r["camera"] = copy.deepcopy(cam); r["nome"] = f"ms01_{nome.lower()}"
        S[nome] = dict(receita=r)
    for a in ANGULOS:
        S[f"CARRO_{a:03d}"] = dict(receita=carro(a))
    if previa:
        for sp in S.values():
            r = sp["receita"]
            r["saida"].update(largura=270, altura=480 if r["saida"]["altura"] > r["saida"]["largura"] else 270, amostras=8,
                              amostras_por_camada={k: 2 for k in r["saida"].get("amostras_por_camada", {"ceu": 1})})
    return S


def pasta(nome, S):
    return C.pasta(R.chave(S[nome]["receita"]))


# a sala do EP02 (casa da mulher na visão 2): mesmas receitas do EP02 → mesmas placas do cache
import placas_ep02 as P02                                                    # noqa: E402
SALA = {k: k for k in ("C1_geral", "C2_sofa", "C3_lado", "C4_ombro")}


def specs_sala(previa=False):
    return {k: v for k, v in P02.specs(previa).items() if k in SALA}


if __name__ == "__main__":
    previa = "--previa" in sys.argv
    so = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--so=")), None)
    S = specs(previa); S.update(specs_sala(previa))
    if "--lista" in sys.argv:
        for nome in S:
            print(nome, C.valido(R.chave(S[nome]["receita"])))
        sys.exit()
    for nome, sp in S.items():
        if so and not any(nome == s or (s.endswith("*") and nome.startswith(s[:-1])) for s in so):
            continue
        t = time.time(); k, m, hit = CO.construir(sp["receita"])
        qa = m.get("qa_cena", {})
        print(nome, k[:12], "cache" if hit else f"{time.time() - t:.0f} s", "flutuando:", len(qa.get("nada_flutuando", {}).get("flutuando") or []),
              "textos:", qa.get("textos"), C.pasta(k), flush=True)
