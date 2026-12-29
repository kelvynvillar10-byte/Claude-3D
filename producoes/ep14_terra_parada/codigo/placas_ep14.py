#!/usr/bin/env python3
"""EP14 "E se a Terra parasse de girar de repente?" — PLACAS (cenários 3D no Blender). Planejamento aprovado em 29/12/2026.

Nenhum cenário novo: o centro da minissérie (`placas_ms01.rua`, a rua comercial da E6 com lojas, pátina e detalhe urbano).
- CEN_*: a manhã (as mesmas câmeras da minissérie) + CEN_chao (rente à calçada, os tênis) e CEN_voo (do alto, céu e telhados).
- MD_calcada / NT_calcada: a MESMA câmera da calçada ao meio-dia e à noite (os "seis meses de sol" e "seis meses de noite").
- SP_*: objetos que voam, sozinhos com alfa (camada meio), fotografados de lado (sprites quadrados 900×900).
O cache de placas (`.cache/cenografia`) não vem no git: num container novo as placas são renderizadas de novo a partir
destas receitas. O mapa fixo `placas_ep14.json` guarda nome → pasta.
Uso: placas_ep14.py [--previa] [--so=A,B*] [--lista] [--fixar]"""
import copy, json, math, sys, time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "producoes/ms_futuro_ep01/codigo"))
from cenografia import construir as CO                                     # noqa: E402
from cenografia.nucleo import receita as R, cache as C                     # noqa: E402
import placas_ms01 as M1                                                   # noqa: E402

AQUI = Path(__file__).resolve().parent
MAPA = AQUI / "placas_ep14.json"
CALCADA = (-5.05, 0.15)          # linha de caminhada na calçada da esquerda (x, z do piso)

CAMS = {   # nome: (horário, câmera)
    "CEN_geral":   ("manha", {"pos": [1.6, -5.5, 5.8], "alvo": [-4.4, 11.0, 0.8], "lente_mm": 20}),        # do alto: a calçada e a rua
    "CEN_rua":     ("manha", {"pos": [0.6, -6.5, 1.7], "alvo": [-0.6, 30.0, 2.6], "lente_mm": 20}),         # a rua de frente
    "CEN_calcada": ("manha", {"pos": [-1.2, 8.0, 1.25], "alvo": [-5.3, 8.6, 1.15], "lente_mm": 24}),        # de lado: andar de perfil
    "CEN_medio":   ("manha", {"pos": [-3.55, 3.1, 1.15], "alvo": [-5.05, 6.6, 0.95], "lente_mm": 28}),      # médio 3/4
    "CEN_close":   ("manha", {"pos": [-4.85, 3.25, 0.9], "alvo": [-5.05, 6.3, 1.4], "lente_mm": 40}),       # close baixo
    "CEN_chao":    ("manha", {"pos": [-3.75, 7.6, 0.34], "alvo": [-5.1, 8.4, 0.22], "lente_mm": 30}),       # rente à calçada: os tênis
    "CEN_voo":     ("manha", {"pos": [0.0, -4.0, 11.5], "alvo": [-1.5, 40.0, 6.5], "lente_mm": 20}),       # do alto: telhados e céu (voo)
    "MD_calcada":  ("meio_dia", {"pos": [-1.2, 8.0, 1.25], "alvo": [-5.3, 8.6, 1.15], "lente_mm": 24}),     # sol a pino
    "NT_calcada":  ("noite", {"pos": [-1.2, 8.0, 1.25], "alvo": [-5.3, 8.6, 1.15], "lente_mm": 24}),        # noite
}

# objetos que voam (sozinhos com alfa), de lado: (componente, parâmetros, distância da câmera, altura do alvo)
SPRITES = {
    "SP_carro":  ({"tipo": "veiculo", "params": {"nome": "carro", "tipo": "hatch", "x": 0, "y": 0, "rot_graus": 0, "cor": "#2f6fb0", "metal": 0.4}}, 9.0, 0.7, 25),
    "SP_onibus": ({"tipo": "veiculo", "params": {"nome": "onibus", "tipo": "onibus", "x": 0, "y": 0, "rot_graus": 0, "cor": "#e0a130"}}, 31.0, 1.6, 8),
    "SP_arvore": ({"tipo": "arvore", "params": {"nome": "arvore", "x": 0, "y": 0, "especie": "frondosa", "escala": 0.9}}, 16.0, 3.0, 0),
    "SP_bike":   ({"tipo": "mobiliario", "params": {"tipo": "bicicleta", "x": 0, "y": 0, "z": 0.0, "rot_graus": 90}}, 4.0, 0.5, 15),
    "SP_mesa":   ({"tipo": "mobiliario", "params": {"tipo": "mesa_bar", "x": 0, "y": 0, "z": 0.0, "rot_graus": 20}}, 4.2, 0.55, 20),
    "SP_lixo":   ({"tipo": "mobiliario", "params": {"tipo": "conteiner", "x": 0, "y": 0, "z": 0.0, "rot_graus": 30}}, 6.0, 0.7, 20),
}


def sprite(nome):
    comp, d, z, elev = SPRITES[nome]
    a = math.radians(-90); e = math.radians(elev)
    pos = [round(d * math.cos(a) * math.cos(e), 3), round(d * math.sin(a) * math.cos(e), 3), round(z + d * math.sin(e), 3)]
    c = copy.deepcopy(comp); c["camada"] = "meio"
    return {"nome": f"ep14_{nome.lower()}", "descricao": f"EP14: {nome} sozinho (voa quando a Terra para)", "semente": 1414,
            "saida": {"largura": 900, "altura": 900, "overscan": 0.0, "amostras": 48, "amostras_por_camada": {"ceu": 1, "meio": 48}},
            "camera": {"pos": pos, "alvo": [0.0, 0.0, z], "lente_mm": 50}, "luz": {"preset": "manha"},
            "camadas": ["ceu", "meio"], "ancoras": {}, "textos_permitidos": [], "componentes": [c]}


def specs(previa=False):
    S = {}
    for nome, (hora, cam) in CAMS.items():
        r = M1.rua(hora); r["camera"] = copy.deepcopy(cam); r["nome"] = f"ep14_{nome.lower()}"
        S[nome] = dict(receita=r)
    for nome in SPRITES:
        S[nome] = dict(receita=sprite(nome))
    if previa:
        for sp in S.values():
            r = sp["receita"]
            r["saida"].update(largura=270, altura=480 if r["saida"]["altura"] > r["saida"]["largura"] else 270, amostras=8,
                              amostras_por_camada={k: 2 for k in r["saida"].get("amostras_por_camada", {"ceu": 1})})
    return S


def pasta(nome, S):
    return C.pasta(R.chave(S[nome]["receita"]))


def pasta_fixa(nome):
    return RAIZ / json.loads(MAPA.read_text())[nome]


def construir(S, so=None):
    mapa = json.loads(MAPA.read_text()) if MAPA.exists() else {}
    for nome, sp in S.items():
        if so and not any(nome == s or (s.endswith("*") and nome.startswith(s[:-1])) for s in so):
            continue
        t = time.time(); k, m, hit = CO.construir(sp["receita"])
        qa = m.get("qa_cena", {})
        print(nome, k[:12], "cache" if hit else f"{time.time() - t:.0f} s", "flutuando:", len(qa.get("nada_flutuando", {}).get("flutuando") or []),
              "textos:", qa.get("textos"), flush=True)
        if sp["receita"]["saida"]["largura"] >= 900:
            mapa[nome] = str(C.pasta(k).relative_to(RAIZ)); MAPA.write_text(json.dumps(mapa, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    previa = "--previa" in sys.argv
    so = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--so=")), None)
    S = specs(previa)
    if "--lista" in sys.argv:
        for nome in S:
            print(nome, C.valido(R.chave(S[nome]["receita"])))
        sys.exit()
    construir(S, so)
