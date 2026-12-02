#!/usr/bin/env python3
"""EP04 — PLACAS (Blender): gabinete (2 câmeras), reunião (2), sala de aula, hospital, coletiva, palácio à noite e a rua
aprovada da E6 com o ônibus. Uso: placas_ep04.py [--previa] [--so=GAB,REU]"""
import copy, sys, time
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(RAIZ))
from cenografia import construir as CO                                     # noqa: E402
from cenografia.nucleo import receita as R, cache as C                     # noqa: E402
REC = RAIZ / "cenografia" / "receitas"
SAIDA = {"largura": 1080, "altura": 1920, "overscan": 0.25, "amostras": 64, "amostras_por_camada": {"ceu": 2, "longe": 24, "meio": 32, "perto": 32}}


def rec(nome, desc, preset, cam, comps, semente=41, ancoras=None):
    return {"nome": nome, "descricao": desc, "semente": semente, "saida": copy.deepcopy(SAIDA), "camera": cam, "luz": {"preset": preset},
            "camadas": ["ceu", "longe", "meio", "perto"], "ancoras": ancoras or {}, "textos_permitidos": [],
            "componentes": [{"tipo": "camera_macro", "camada": "meio", "params": {"clip_inicio_m": 0.02}}] + comps}


def sala(x0, x1, y0, y1, parede, piso=("#7d5233", "#8d5f3c", "#6f4a2e"), janela=(-1.0, 1.0), h=2.9, cortina="#d8c7a6"):
    return {"tipo": "quarto", "camada": "longe", "params": {"x0": x0, "x1": x1, "y0": y0, "y1": y1, "pe_direito": h, "janela_x": list(janela),
                                                          "janela_z": [0.95, 2.3], "cor_parede": parede, "tons_piso": list(piso), "cor_cortina": cortina, "janela_w": 320}}


def receitas():
    out = {}
    gab = [sala(-2.8, 2.8, -2.6, 2.6, "#e8dcc6", janela=(-1.2, 1.2)),
           {"tipo": "mesa_escritorio", "camada": "meio", "params": {"x": 0.0, "y": 0.9}},
           {"tipo": "cadeira_executiva", "camada": "meio", "params": {"x": 0.0, "y": 1.75, "rot_graus": 0}},
           {"tipo": "estante", "camada": "longe", "params": {"x0": -2.2, "x1": -0.9, "y": 2.6, "z0": 1.0, "prateleiras": 3}},
           {"tipo": "quadro", "camada": "longe", "params": {"x": 0.3, "y": 2.6, "z": 1.75, "largura": 0.9, "altura": 0.6}},
           {"tipo": "ar_condicionado", "camada": "longe", "params": {"x": 1.7, "y_parede": 2.6, "z": 2.35}},
           {"tipo": "tapete", "camada": "perto", "params": {"x0": -1.6, "y0": -1.2, "x1": 1.6, "y1": 1.9, "cor": "#7a2f2f", "cor_listra": "#8c3d38"}},
           {"tipo": "mobiliario", "camada": "meio", "params": {"tipo": "vaso", "x": 2.2, "y": 2.1, "z": 0.0}},
           {"tipo": "luminaria_teto", "camada": "longe", "params": {"x": 0.0, "y": 0.0, "z": 2.9, "watts": 160}},
           {"tipo": "luminaria_pe", "camada": "meio", "params": {"x": -2.2, "y": 1.9, "watts": 90}}]
    out["GAB_a"] = rec("ep04_gab_a", "Gabinete do presidente (vista da porta).", "tarde_dourada", {"pos": [1.1, -2.2, 1.55], "alvo": [-0.1, 1.2, 1.0], "lente_mm": 20}, gab)
    out["GAB_b"] = rec("ep04_gab_b", "Gabinete do presidente (frente da mesa, plano médio).", "tarde_dourada", {"pos": [0.15, -0.9, 1.3], "alvo": [0.0, 1.7, 1.2], "lente_mm": 28}, gab)
    reu = [sala(-3.0, 3.0, -4.0, 4.0, "#dfe3e6", janela=(-1.5, 1.5), cortina="#c9d6de"),
           {"tipo": "mesa_reuniao", "camada": "meio", "params": {"x": 0.0, "y0": -2.6, "y1": 2.2}},
           {"tipo": "quadro", "camada": "longe", "params": {"x": 0.0, "y": 4.0, "z": 1.7, "largura": 1.2, "altura": 0.8}},
           {"tipo": "luminaria_teto", "camada": "longe", "params": {"x": 0.0, "y": -0.2, "z": 2.9, "watts": 180}}]
    out["REU_a"] = rec("ep04_reu_a", "Sala de reunião (ponta da mesa, o presidente na cabeceira ao fundo).", "meio_dia", {"pos": [0.0, -3.75, 1.95], "alvo": [0.0, 1.6, 0.85], "lente_mm": 22}, reu)
    out["REU_b"] = rec("ep04_reu_b", "Sala de reunião (da cabeceira, os ministros dos dois lados).", "meio_dia", {"pos": [1.4, 3.4, 1.55], "alvo": [-0.3, -1.2, 0.9], "lente_mm": 22}, reu)
    esc = [sala(-3.2, 3.2, -3.5, 3.5, "#f0e2b6", piso=("#b9a68a", "#a8957a", "#c4b194"), janela=(-1.8, 1.0)),
           {"tipo": "quadro_negro", "camada": "longe", "params": {"x": 0.0, "y_parede": 3.5, "largura": 3.2}},
           {"tipo": "carteiras", "camada": "meio", "params": {"x0": -1.5, "y0": -1.8, "nx": 4, "ny": 4, "dx": 1.0, "dy": 1.15}}]
    out["ESC"] = rec("ep04_esc", "Sala de aula com carteiras e quadro-negro.", "manha", {"pos": [1.9, -3.1, 1.75], "alvo": [-0.6, 2.5, 0.8], "lente_mm": 20}, esc)
    hos = [sala(-2.2, 2.2, -2.2, 2.2, "#eef3f2", piso=("#d9dedd", "#cfd5d4", "#e2e6e5"), janela=(-1.0, 0.4), cortina="#cfe3e6"),
           {"tipo": "cama", "camada": "meio", "params": {"x0": -0.5, "x1": 0.45, "y0": -0.2, "y1": 1.95, "cor_edredom": "#f4f6f6"}},
           {"tipo": "suporte_soro", "camada": "meio", "params": {"x": 0.75, "y": 1.4}},
           {"tipo": "criado_mudo", "camada": "meio", "params": {"x": -0.95, "y": 1.6}}]
    out["HOS"] = rec("ep04_hos", "Quarto de hospital.", "manha", {"pos": [1.7, -1.8, 1.55], "alvo": [-0.2, 0.9, 0.8], "lente_mm": 20}, hos)
    col = [sala(-3.0, 3.0, -3.0, 3.0, "#cfd6de", piso=("#4a4f5a", "#40444e", "#545a66"), janela=(-2.6, -1.6), cortina="#9fb2c6"),
           {"tipo": "painel_fundo", "camada": "longe", "params": {"x": 0.0, "y_parede": 3.0, "largura": 4.2}},
           {"tipo": "podio", "camada": "meio", "params": {"x": 0.0, "y": 2.15}},
           {"tipo": "luminaria_teto", "camada": "longe", "params": {"x": 0.0, "y": 1.2, "z": 2.9, "watts": 260}},
           {"tipo": "luminaria_teto", "camada": "longe", "params": {"x": 0.0, "y": -1.0, "z": 2.9, "watts": 200}}]
    out["COL"] = rec("ep04_col", "Sala de imprensa: púlpito com microfones (vista dos jornalistas).", "meio_dia", {"pos": [0.2, -1.6, 1.5], "alvo": [0.0, 2.2, 1.2], "lente_mm": 26}, col)
    pal = [{"tipo": "terreno", "camada": "longe", "params": {"area": [-300, -80, 300, 400], "material": "grama", "cor": "#3f6b2e", "ondulacao": 0.2, "res": 80}},
           {"tipo": "palacio", "camada": "meio", "params": {"x": 0.0, "y": 70.0}}]
    out["PAL"] = rec("ep04_pal", "Palácio governamental genérico, à noite, com as janelas acesas.", "noite", {"pos": [-22.0, -8.0, 3.0], "alvo": [4.0, 70.0, 7.0], "lente_mm": 24}, pal)
    rua = R.carregar(REC / "e6_rua.json"); rua["camera"] = {"pos": [5.6, 39.0, 1.65], "alvo": [1.2, 47.5, 1.6], "lente_mm": 26}
    out["RUA"] = rua
    return out


def specs(previa=False):
    S = {}
    for nome, r in receitas().items():
        r = copy.deepcopy(r)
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
