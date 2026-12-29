#!/usr/bin/env python3
"""PROVA v22 — PLACAS: a rua da E6 de NOITE, molhada e carregada de detalhe (nível das referências).

Base: `cenografia/receitas/e6_rua.json` (quarteirão da E5 com o corredor livre na calçada da esquerda).
Mudanças para o padrão v22:
- noite (preset "noite": céu azul-escuro, lua fria; postes, janelas e vitrines acesas no grupo "artificial");
- asfalto, sarjetas e calçadas MOLHADOS (umidade 0,85: poças que refletem as luzes);
- quadra da frente toda comercial: portas de aço, vitrines abertas e acesas, toldos listrados; mais janelas acesas;
- `detalhe_urbano` (cenografia/componentes/detalhe_v22.py): pichação genérica (sem letra), cartazes colados,
  estandartes nos postes, sujeira no chão.
Nada de marca de terceiros; textos só os já permitidos da E6.
Uso: placas_prova.py [--previa] [--so=V_alto,V_close]"""
import copy, json, random, sys, time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(RAIZ))
from cenografia import construir as CO                                     # noqa: E402
from cenografia.nucleo import receita as R, cache as C                     # noqa: E402

BASE = json.loads((RAIZ / "cenografia/receitas/e6_rua.json").read_text())
CORREDOR = [-5.45, -3.0, -4.75, 16.0]
DUDU = (-5.05, 6.2, 0.15)           # onde o Dudu fica nos planos parados (no corredor livre da calçada)


def _lotes_comerciais(rng, y0, y1):
    out = []; y = y0
    while y1 - y > 0.5:
        w = rng.uniform(5.0, 7.5)
        if y1 - (y + w) < 4.0:
            w = y1 - y
        out.append({"estilo": "comercial", "largura": round(w, 2), "p_aberta": 0.55, "p_toldo": 0.8, "acesas": 0.5,
                    "andares": rng.choice([1, 2, 2, 3])}); y += w
    return out


def rua_noite():
    r = copy.deepcopy(BASE); rng = random.Random(2205)
    r["nome"] = "v22_rua_noite"; r["descricao"] = "Prova v22: rua da E6 de noite, molhada, comercial, com pichação genérica, cartazes e estandartes"
    r["luz"] = {"preset": "noite"}
    for c in r["componentes"]:
        t, p = c["tipo"], c["params"]
        if t in ("rua_trecho", "cruzamento"):
            p["umidade"] = 0.85
        if t == "fachada_quadra" and p.get("nome") in ("qe1", "qd1"):
            p["lotes"] = _lotes_comerciais(rng, p["y0"], p["y1"])
        elif t == "fachada_quadra":
            p.setdefault("estilos", {"residencial": 0.3, "comercial": 0.55, "sobrado": 0.15})
    r["componentes"].append({"tipo": "detalhe_urbano", "camada": "meio", "params": {
        "p_pichacao": 0.8, "cartazes": 18, "estandartes": True, "sujeira": 60, "area": [-26, -8, 26, 74],
        "faixas_sujeira": [[-6.6, -5.0, -3.9, 20.0], [3.9, -5.0, 6.6, 20.0], [-3.2, -5.0, 3.2, 20.0]]}})
    return r


CAMS = {   # vertical 1080×1920; o Dudu em DUDU
    "V_alto":   {"pos": [1.6, -5.5, 5.8], "alvo": [-4.4, 11.0, 0.8], "lente_mm": 20},          # aberto de cima (plongée), rua molhada
    "V_close":  {"pos": [-4.95, 4.75, 0.95], "alvo": [-5.05, 6.2, 1.38], "lente_mm": 40},      # close baixo (peito), olhando um pouco para cima
    "V_medio":  {"pos": [-3.55, 3.1, 1.15], "alvo": [-5.05, 6.6, 0.95], "lente_mm": 28},       # médio 3/4, chão à mostra (rachadura)
    "V_ots":    {"pos": [-4.55, 3.55, 1.5], "alvo": [-5.05, 6.2, 1.25], "lente_mm": 32},       # por cima do ombro de quem está diante dele
    "V_revela": {"pos": [0.6, -3.0, 2.3], "alvo": [-3.6, 12.0, 3.0], "lente_mm": 18},          # afastamento de revelação
}


def specs(previa=False):
    S = {}
    for nome, cam in CAMS.items():
        r = rua_noite(); r["camera"] = copy.deepcopy(cam); r["nome"] = f"v22_{nome.lower()}"
        if previa:
            r["saida"].update(largura=270, altura=480, amostras=8, amostras_por_camada={k: 2 for k in r["saida"]["amostras_por_camada"]})
        S[nome] = dict(receita=r)
    return S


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
