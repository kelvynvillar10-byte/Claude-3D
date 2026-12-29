#!/usr/bin/env python3
"""EP03 — PLACAS (Blender): quarto do Heitor (receita aprovada da E10, câmera humana) + 4 regiões (kit regioes_ep03)
+ a rua aprovada da E6 (reaproveitada para o Sudeste, já em cache). Uso: placas_ep03.py [--previa] [--so=Q1,CO]"""
import copy, sys, time
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(RAIZ))
from cenografia import construir as CO                                     # noqa: E402
from cenografia.nucleo import receita as R, cache as C                     # noqa: E402
REC = RAIZ / "cenografia" / "receitas"
SAIDA = {"largura": 1080, "altura": 1920, "overscan": 0.25, "amostras": 64, "amostras_por_camada": {"ceu": 4, "longe": 24, "meio": 32, "perto": 32}}


def base(nome, desc, preset, cam, comps, camadas=("ceu", "longe", "meio", "perto"), ancoras=None, semente=31):
    return {"nome": nome, "descricao": desc, "semente": semente, "saida": copy.deepcopy(SAIDA), "camera": cam, "luz": {"preset": preset},
            "camadas": list(camadas), "ancoras": ancoras or {}, "textos_permitidos": [], "componentes": comps}


def receitas():
    out = {}
    q = R.carregar(REC / "e10_quarto.json")
    q["componentes"] = [c for c in q["componentes"] if c["tipo"] not in ("moeda", "gota", "poca", "migalhas", "poeira")]
    for c in q["componentes"]:
        if c["tipo"] == "camera_macro":
            c["params"] = {"clip_inicio_m": 0.02}
    q["camera"] = {"pos": [-1.35, -1.25, 1.32], "alvo": [0.6, 1.0, 0.75], "lente_mm": 20}
    out["Q1_quarto"] = q
    out["CO_lavoura"] = base("ep03_co_lavoura", "Centro-Oeste: lavoura de soja até o horizonte, estrada de terra, silos e caminhões.", "tarde_dourada",
        {"pos": [0.3, -6.0, 1.7], "alvo": [4.0, 40.0, -1.5], "lente_mm": 22},
        [{"tipo": "terreno", "camada": "longe", "params": {"area": [-260, -40, 260, 900], "material": "terra", "cor": "#8a5236", "ondulacao": 0.12, "res": 120}},
         {"tipo": "lavoura", "camada": "meio", "params": {"area": [-45, -14, 40, 300], "passo": 0.6, "altura": 0.6}},
         {"tipo": "silos", "camada": "meio", "params": {"x": 58, "y": 150, "n": 4}},
         {"tipo": "veiculo", "camada": "meio", "params": {"tipo": "furgao", "x": 47, "y": 40, "rot_graus": 90, "cor": "#d9d4c8"}},
         {"tipo": "veiculo", "camada": "meio", "params": {"tipo": "furgao", "x": 47, "y": 55, "rot_graus": 90, "cor": "#c23b2f"}},
         {"tipo": "veiculo", "camada": "meio", "params": {"tipo": "picape", "x": 47, "y": 70, "rot_graus": 90, "cor": "#2f5d8a"}}])
    ae = [[x, -18.0] for x in (40, 110, 180, 250, 320)]
    out["NE_praia"] = base("ep03_ne_praia", "Nordeste: praia com coqueiros, mar e parque eólico nas dunas.", "tarde_dourada",
        {"pos": [-20.0, 4.0, 1.7], "alvo": [110.0, 40.0, 10.0], "lente_mm": 22},
        [{"tipo": "terreno", "camada": "longe", "params": {"area": [-200, -120, 700, 34], "material": "areia", "cor": "#cfb27a", "ondulacao": 0.3, "res": 120}},
         {"tipo": "mar", "camada": "longe", "params": {"area": [-300, 30, 900, 900], "espuma": 33.5, "cor": "#1d7f94"}}]
        + [{"tipo": "aerogerador", "camada": "longe", "params": {"x": x, "y": y, "altura": 80}} for x, y in ae]
        + [{"tipo": "arvore", "camada": "meio", "params": {"x": x, "y": y, "especie": "palmeira", "nome": f"coq_{i}"}}
           for i, (x, y) in enumerate([(8, 14), (16, 10), (27, 16), (40, 12), (55, 15), (70, 11)])],
        ancoras={f"cubo_{i}": [x - 2.6, y, 80.0] for i, (x, y) in enumerate(ae)})
    out["N_floresta"] = base("ep03_n_floresta", "Norte: a floresta amazônica vista do alto, com um rio sinuoso.", "tarde_dourada",
        {"pos": [0.0, -120.0, 230.0], "alvo": [0.0, 360.0, 0.0], "lente_mm": 24},
        [{"tipo": "terreno", "camada": "longe", "params": {"area": [-900, -300, 900, 2400], "material": "grama", "cor": "#2f5a24", "ondulacao": 3.0, "res": 100}},
         {"tipo": "floresta_rio", "camada": "meio", "params": {"area": [-520, -60, 520, 2300], "passo": 17.0, "altura": 20.0,
                                                               "rio": {"amplitude": 90.0, "frequencia": 0.0016, "largura": 70.0, "cor": "#5a6f4a"}}}],
        semente=7)
    out["S_campo"] = base("ep03_s_campo", "Sul: trigo dourado, silos e indústria ao fundo.", "manha",
        {"pos": [0.3, -6.0, 1.8], "alvo": [10.0, 60.0, 0.5], "lente_mm": 22},
        [{"tipo": "terreno", "camada": "longe", "params": {"area": [-260, -40, 260, 900], "material": "grama", "cor": "#6f9a3c", "ondulacao": 0.1, "res": 120}},
         {"tipo": "lavoura", "camada": "meio", "params": {"area": [-40, -14, 36, 200], "passo": 0.5, "altura": 0.8, "cores": ["#d9b44a", "#c9a43a", "#e2c060"], "ruido": 0.1}},
         {"tipo": "fabrica", "camada": "longe", "params": {"x": 60, "y": 150}},
         {"tipo": "silos", "camada": "meio", "params": {"x": 48, "y": 70, "n": 3, "altura": 12}}])
    return out


def specs(previa=False):
    S = {}
    for nome, r in receitas().items():
        r = R.validar(copy.deepcopy(r)) if not isinstance(r, dict) or "nome" in r else r
        if previa:
            r["saida"].update(largura=270, altura=480, amostras=8, amostras_por_camada={k: 2 for k in r["saida"]["amostras_por_camada"]})
        S[nome] = dict(receita=r)
    return S


def pasta(nome, S):
    return C.pasta(R.chave(S[nome]["receita"]))


if __name__ == "__main__":
    previa = "--previa" in sys.argv
    so = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--so=")), None)
    for nome, sp in specs(previa).items():
        if so and nome.split("_")[0] not in so:
            continue
        t = time.time(); k, m, hit = CO.construir(sp["receita"])
        qa = m.get("qa_cena", {})
        print(nome, k[:12], "cache" if hit else f"{time.time() - t:.0f} s", "flutuando:", qa.get("nada_flutuando", {}).get("flutuando"), "textos:", qa.get("textos"), flush=True)
