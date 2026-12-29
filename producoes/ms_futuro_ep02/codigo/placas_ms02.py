#!/usr/bin/env python3
"""Minissérie "E se Matheus pudesse ver o futuro…", EP2 — PLACAS (cenários 3D no Blender).

Continuidade: o MESMO bairro do EP1 (`placas_ms01.rua`, mesma semente e mesmos lotes). As placas do EP1 (CEN_*, TAR_*,
CRE_*, BAN_*) são as mesmas receitas → já estão no cache. Novas:
- BAN_crim_ots / BAN_perfil / BAN_rente / BAN_calcada: o banco à noite por ângulos novos (por cima do ombro do criminoso;
  de lado, com o vidro da agência ao fundo; rente ao chão molhado; a calçada vista da esquina).
- CEN_faixa: a faixa de pedestres do cruzamento, de manhã (o apressado e o carro).
- TAR_medio2: o fim de tarde de 3/4 (a namorada e o namorado).
- QUA_cama: o quarto do Matheus à noite (kit do quarto do EP09, outras cores, pôsteres sem escrita), de lado para a cama.
- ESC_dentro: o escritório visto pela porta de vidro (o gabinete do EP04, desfocado atrás do vidro desenhado em 2D).
- INT_alto: o centro inteiro, de cima dos telhados, ao crepúsculo (a visão antes da explosão).
- DES_*: o MESMO centro destruído (só na visão): entulho espalhado, carros tombados e virados; fogo, fumaça, vidros
  estourando e a fachada que desaba entram em 2D por cima (graficos_ms02). Nenhum componente novo: mudar um componente
  invalidaria o cache de todas as placas do EP1.
Uso: placas_ms02.py [--previa] [--so=A,B] [--lista]"""
import copy, json, sys, time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(RAIZ))
for sub in ("producoes/ms_futuro_ep01/codigo", "producoes/ep02_presente_videogame/codigo", "producoes/ep04_presidente_economico/codigo"):
    sys.path.insert(0, str(RAIZ / sub))
from cenografia import construir as CO                                     # noqa: E402
from cenografia.nucleo import receita as R, cache as C                     # noqa: E402
import placas_ms01 as P1                                                    # noqa: E402

REC = RAIZ / "cenografia" / "receitas"
PY = P1.PORTA_Y


def destruida():
    """O centro do bairro depois da explosão (visão): mesmo bairro, crepúsculo, entulho e carros tombados."""
    r = P1.rua("crepusculo"); r["nome"] = "ms02_centro_destruido"
    comp = r["componentes"]
    for c in comp:
        if c["tipo"] == "fachada_quadra":
            for l in c["params"].get("lotes", []) or []:
                l["acesas"] = 0.85            # janelas acesas = o brilho do fogo por dentro (o fogo é desenhado por cima)
    for k, (y, x0, x1, alt) in enumerate(((13.5, -6.8, -1.2, 0.5), (24.6, 1.4, 6.8, 0.7), (33.8, -9.0, -1.8, 0.9), (45.0, 0.8, 6.6, 0.6),
                                          (19.0, -2.0, 2.5, 0.3), (52.0, -6.5, -0.5, 0.8))):
        comp.append({"tipo": "entulho_muro", "camada": "meio" if y < 36 else "longe", "params": {
            "y": y, "x0": x0, "x1": x1, "espessura": 1.2, "altura_tocos": alt, "n_blocos": 130, "passagem_x": 99.0}})
    for k, (tp, x, y, rot, incl, z, cor) in enumerate((("seda", -1.6, 16.0, 70, 88, 0.86, "#5c5f66"), ("hatch", 2.1, 27.5, -30, 180, 1.42, "#8a1f1f"),
                                                       ("suv", -2.2, 37.0, 15, -86, 0.95, "#d8d8d4"), ("hatch", 1.4, 9.0, 110, 0, 0.0, "#2f6fb0"))):
        comp.append({"tipo": "veiculo", "camada": "meio", "params": {"nome": f"des{k}", "tipo": tp, "x": x, "y": y, "rot_graus": rot,
                                                                     "inclinacao": incl, "z": z, "cor": cor, "metal": 0.3, "sujeira": 0.8}})
    return r


def quarto():
    r = R.carregar(REC / "ep09_quarto.json"); r["nome"] = "ms02_quarto_matheus"; r["luz"] = {"preset": "noite"}
    for c in r["componentes"]:
        p = c["params"]
        if c["tipo"] == "quarto":
            p["cor_parede"] = "#9fb0c4"
        elif c["tipo"] == "cama":
            p["cor_edredom"] = "#3e4f73"
        elif c["tipo"] == "criado_mudo":
            p["abajur_watts"] = 34; p["lampada_forca"] = 4.0
        elif c["tipo"] == "luminaria_teto":
            p["watts"] = 6
    r["componentes"].append({"tipo": "quadro", "camada": "meio", "params": {"x": -0.2, "y": 1.9, "z": 1.6}})
    return r


CAMS = {   # nome: (receita, câmera)
    "BAN_crim_ots": ("noite", {"pos": [3.05, 7.7, 1.62], "alvo": [5.9, 12.5, 1.3], "lente_mm": 30}),     # atrás do ombro do criminoso
    "BAN_perfil":   ("noite", {"pos": [0.5, 10.2, 1.2], "alvo": [5.6, 10.5, 1.05], "lente_mm": 24}),     # de lado: a calçada e o vidro
    "BAN_rente":    ("noite", {"pos": [3.7, 8.6, 0.2], "alvo": [5.6, 11.4, 0.12], "lente_mm": 26}),      # rente ao chão molhado
    "BAN_calcada":  ("noite", {"pos": [3.2, 21.5, 1.75], "alvo": [5.3, 8.0, 1.15], "lente_mm": 22}),     # a calçada do banco, da esquina
    "CEN_faixa":    ("manha", {"pos": [-6.4, 21.6, 1.35], "alvo": [2.0, 24.4, 0.95], "lente_mm": 22}),   # a faixa de pedestres
    "TAR_medio2":   ("tarde", {"pos": [-1.4, 9.6, 1.3], "alvo": [-5.2, 12.0, 1.05], "lente_mm": 26}),     # fim de tarde, 3/4
    "QUA_cama":     ("quarto", {"pos": [0.15, -1.7, 1.05], "alvo": [0.6, 1.0, 0.72], "lente_mm": 20}),
    "INT_alto":     ("crep", {"pos": [2.5, -16.0, 15.5], "alvo": [0.0, 31.0, 4.0], "lente_mm": 22}),      # de cima dos telhados
    "DES_alto":     ("des", {"pos": [2.5, -16.0, 15.5], "alvo": [0.0, 31.0, 4.0], "lente_mm": 22}),
    "DES_rua":      ("des", {"pos": [0.4, 3.5, 0.95], "alvo": [0.0, 30.0, 3.2], "lente_mm": 20}),         # a rua de frente, baixa
    "DES_geral":    ("des", {"pos": [-2.8, 1.0, 5.2], "alvo": [3.0, 30.0, 5.5], "lente_mm": 20}),         # aberto: as fachadas
    "DES_meio":     ("des", {"pos": [1.25, 13.6, 1.5], "alvo": [1.1, 24.0, 1.35], "lente_mm": 28}),      # dentro da fumaça
    "DES_lado":     ("des", {"pos": [-1.2, 19.5, 1.55], "alvo": [4.6, 23.2, 1.45], "lente_mm": 30}),      # o ponto de vista do Matheus
}
_BASES = {}


def _base(nome):
    if nome not in _BASES:
        if nome == "noite":
            _BASES[nome] = P1.rua("noite", molhada=True)
        elif nome == "manha":
            _BASES[nome] = P1.rua("manha")
        elif nome == "tarde":
            _BASES[nome] = P1.rua("tarde_dourada")
        elif nome == "crep":
            _BASES[nome] = P1.rua("crepusculo")
        elif nome == "des":
            _BASES[nome] = destruida()
        elif nome == "quarto":
            _BASES[nome] = quarto()
    return _BASES[nome]


def specs(previa=False):
    S = {}
    s1 = P1.specs()
    for nome in P1.CAMS:
        S[nome] = s1[nome]
    for nome, (base, cam) in CAMS.items():
        r = copy.deepcopy(_base(base)); r["camera"] = copy.deepcopy(cam); r["nome"] = f"ms02_{nome.lower()}"
        S[nome] = dict(receita=r)
    import placas_ep04 as P4
    S["ESC_dentro"] = dict(receita=copy.deepcopy(P4.receitas()["GAB_a"]))
    for k in [f"CARRO_{a:03d}" for a in P1.ANGULOS]:          # os 16 ângulos do sprite do carro (já renderizados no EP1)
        S[k] = s1[k]
    if previa:
        for sp in S.values():
            r = sp["receita"] = copy.deepcopy(sp["receita"])
            r["saida"].update(largura=270, altura=480 if r["saida"]["altura"] > r["saida"]["largura"] else 270, amostras=8,
                              amostras_por_camada={k: 2 for k in r["saida"].get("amostras_por_camada", {"ceu": 1})})
    return S


def pasta(nome, S):
    return C.pasta(R.chave(S[nome]["receita"]))


NOVAS = list(CAMS) + ["ESC_dentro", "TAR_medio", "TAR_close", "CRE_close"]

if __name__ == "__main__":
    previa = "--previa" in sys.argv
    so = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--so=")), None)
    S = specs(previa)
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
