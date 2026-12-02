#!/usr/bin/env python3
"""EP05 — PLACAS (Blender): os três quartos (Heitor, Jubileu, Davi), o quintal do Jubileu, a rua do bairro (manhã,
entardecer e vista alta) e o centro da cidade (rua com prédios altos ao entardecer, para a explosão e o vilão).
Uso: placas_ep05.py [--previa] [--so=QH,QJ]"""
import copy, sys, time
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(RAIZ))
from cenografia import construir as CO                                     # noqa: E402
from cenografia.nucleo import receita as R, cache as C                     # noqa: E402
REC = RAIZ / "cenografia" / "receitas"
SAIDA = {"largura": 1080, "altura": 1920, "overscan": 0.25, "amostras": 64, "amostras_por_camada": {"ceu": 2, "longe": 24, "meio": 32, "perto": 32}}


def rec(nome, desc, preset, cam, comps, semente=51):
    return {"nome": nome, "descricao": desc, "semente": semente, "saida": copy.deepcopy(SAIDA), "camera": cam, "luz": {"preset": preset},
            "camadas": ["ceu", "longe", "meio", "perto"], "ancoras": {}, "textos_permitidos": [],
            "componentes": [{"tipo": "camera_macro", "camada": "meio", "params": {"clip_inicio_m": 0.02}}] + comps}


def quarto(parede, edredom, cortina, piso=("#9a6a43", "#8a5d3a", "#a8774c"), extra=()):
    """Quarto de criança em escala real (3,6 × 3,8 m): cama encostada na parede do fundo, criado-mudo com abajur e celular,
    estante, quadro, tapete, luminária de teto (grupo 'artificial': apaga no apagão)."""
    return [{"tipo": "quarto", "camada": "longe", "params": {"x0": -1.8, "x1": 1.8, "y0": -1.9, "y1": 1.9, "pe_direito": 2.6, "cor_parede": parede,
                                                              "tons_piso": list(piso), "janela_x": [-1.5, -0.35], "janela_z": [0.95, 2.15],
                                                              "cor_cortina": cortina, "janela_w": 240}},
            {"tipo": "cama", "camada": "meio", "params": {"x0": 0.45, "x1": 1.45, "y0": -0.25, "y1": 1.85, "cor_edredom": edredom}},
            {"tipo": "criado_mudo", "camada": "meio", "params": {"x": 0.08, "y": 1.6, "abajur_watts": 25, "lampada_forca": 2.0}},
            {"tipo": "celular", "camada": "meio", "params": {"x": 0.0, "y": 1.5, "z": 0.55, "giro_graus": 30}},
            {"tipo": "estante", "camada": "longe", "params": {"x0": -1.75, "x1": -0.95, "y": 1.9, "z0": 1.25}},
            {"tipo": "quadro", "camada": "longe", "params": {"x": 0.95, "y": 1.9, "z": 1.6}},
            {"tipo": "tapete", "camada": "perto", "params": {"x0": -1.0, "y0": -0.9, "x1": 0.3, "y1": 0.9}},
            {"tipo": "chinelos", "camada": "perto", "params": {"x": 0.25, "y": 0.4, "giro_graus": 10}},
            {"tipo": "luminaria_teto", "camada": "longe", "params": {"x": 0.0, "y": 0.0, "z": 2.6, "watts": 120}}] + list(extra)


def receitas():
    out = {}
    qh = quarto("#cfe0e6", "#5b8fd0", "#f0d9a8", extra=[{"tipo": "carrinho", "camada": "perto", "params": {"x": -0.9, "y": 0.5, "giro_graus": 35}}])
    out["QH_a"] = rec("ep05_qh_a", "Quarto do Heitor (geral, da porta).", "manha", {"pos": [-1.35, -1.75, 1.5], "alvo": [0.55, 1.1, 0.75], "lente_mm": 18}, qh)
    out["QH_b"] = rec("ep05_qh_b", "Quarto do Heitor (cama e criado-mudo, plano médio).", "manha", {"pos": [-1.0, -0.6, 1.1], "alvo": [0.2, 1.45, 0.8], "lente_mm": 26}, qh)
    qj = quarto("#e8dcc0", "#5f8f4a", "#c9d6a8", piso=("#8c6a48", "#7d5d3e", "#9a7652"))
    out["QJ"] = rec("ep05_qj", "Quarto do Jubileu (geral).", "manha", {"pos": [-1.35, -1.75, 1.45], "alvo": [0.5, 1.1, 0.7], "lente_mm": 18}, qj, semente=52)
    qd = quarto("#f1e3c8", "#c9483f", "#f3e3b5", piso=("#a8774c", "#9a6a43", "#b5835a"))
    out["QD_a"] = rec("ep05_qd_a", "Quarto do Davi (geral).", "manha", {"pos": [-1.35, -1.75, 1.45], "alvo": [0.5, 1.1, 0.8], "lente_mm": 18}, qd, semente=53)
    out["QD_b"] = rec("ep05_qd_b", "Quarto do Davi (câmera baixa olhando para o teto).", "manha", {"pos": [-0.9, -1.5, 0.45], "alvo": [0.7, 1.2, 1.75], "lente_mm": 18}, qd, semente=53)
    qui = [{"tipo": "terreno", "camada": "longe", "params": {"area": [-14, -10, 14, 8.2], "material": "grama", "cor": "#4a6b30", "seca": 0.55, "ondulacao": 0.08, "res": 70}},
           {"tipo": "fachada_quadra", "camada": "longe", "params": {"y_fachada": 8.2, "lado": 1, "x0": -14.0, "x1": 14.0, "profundidade": 9.0,
                                                                    "estilos": {"residencial": 0.6, "sobrado": 0.4}, "nome": "casas_quintal"}},
           {"tipo": "arvore", "camada": "longe", "params": {"x": -5.5, "y": 5.0, "especie": "frondosa", "escala": 1.1}},
           {"tipo": "arvore", "camada": "longe", "params": {"x": 6.0, "y": 6.0, "especie": "ipe", "escala": 0.9}},
           {"tipo": "arbusto_vaso", "camada": "meio", "params": {"x": -2.8, "y": 3.2, "raio": 0.5}},
           {"tipo": "banco", "camada": "meio", "params": {"x": 3.2, "y": 3.6, "comprimento": 1.6}},
           {"tipo": "arbusto_vaso", "camada": "meio", "params": {"x": 4.6, "y": 1.2, "raio": 0.4}},
           {"tipo": "arvore", "camada": "meio", "params": {"x": -6.5, "y": -1.0, "especie": "frondosa", "escala": 0.8}},
           {"tipo": "arvore", "camada": "longe", "params": {"x": 1.5, "y": 7.2, "especie": "palmeira", "escala": 0.8}}]
    out["QUI_a"] = rec("ep05_qui_a", "Quintal do Jubileu (altura do olho).", "manha", {"pos": [0.3, -6.0, 1.35], "alvo": [0.0, 4.0, 1.2], "lente_mm": 22}, qui, semente=54)
    out["QUI_b"] = rec("ep05_qui_b", "Quintal do Jubileu (vista alta, para a cratera).", "manha", {"pos": [-1.5, -7.5, 6.5], "alvo": [0.0, 2.0, 0.0], "lente_mm": 22}, qui, semente=54)
    rua = R.carregar(REC / "e6_rua.json")
    for nome, preset, cam in (("RUA_a", "manha", {"pos": [-1.0, -3.0, 1.05], "alvo": [-0.3, 30.0, 1.7], "lente_mm": 24}),
                              ("RUA_alta", "manha", {"pos": [-2.5, -6.0, 10.5], "alvo": [0.5, 28.0, 1.0], "lente_mm": 24}),
                              ("RUA_c", "crepusculo", {"pos": [-1.0, -3.0, 1.05], "alvo": [-0.3, 30.0, 1.7], "lente_mm": 24}),
                              ("RUA_calta", "crepusculo", {"pos": [-2.5, -6.0, 10.5], "alvo": [0.5, 28.0, 1.0], "lente_mm": 24})):
        r = copy.deepcopy(rua); r["camera"] = cam; r["luz"] = dict(r["luz"], preset=preset); r["nome"] = f"ep05_{nome.lower()}"
        out[nome] = r
    cen = copy.deepcopy(rua)   # centro: a mesma malha de ruas com uma linha de prédios altos fechando o fundo
    altos = []
    for i, (x0, alt, cor) in enumerate(((-34, 38, "#b9b2a6"), (-22, 52, "#8fa0b0"), (-10, 44, "#c9b79a"), (2, 60, "#9aa5ad"), (14, 41, "#b5a48e"), (26, 55, "#a8b1b8"))):
        altos.append({"tipo": "predio_bloco", "camada": "longe", "params": {"x0": x0, "x1": x0 + 10.5, "y0": 78.0, "y1": 92.0, "altura": alt, "cor": cor,
                                                                            "lado": 1, "acesas": 0.45, "passo": (2.4, 3.2), "nome": f"alto_{i}"}})
    cen["componentes"] = cen["componentes"] + altos
    for nome, cam in (("CEN_a", {"pos": [0.6, -2.0, 1.1], "alvo": [0.4, 40.0, 3.5], "lente_mm": 24}),
                      ("CEN_b", {"pos": [-1.0, 8.0, 0.55], "alvo": [-0.2, 20.0, 2.6], "lente_mm": 24}),
                      ("CEN_longe", {"pos": [-1.5, -30.0, 7.0], "alvo": [0.5, 60.0, 14.0], "lente_mm": 30})):
        r = copy.deepcopy(cen); r["camera"] = cam; r["luz"] = dict(r["luz"], preset="crepusculo"); r["nome"] = f"ep05_{nome.lower()}"
        out[nome] = r
    return out


def specs(previa=False):
    S = {}
    for nome, r in receitas().items():
        r = copy.deepcopy(r)
        if previa:
            r["saida"].update(largura=270, altura=480, amostras=8, amostras_por_camada={k: 2 for k in r["saida"].get("amostras_por_camada", {"ceu": 1})})
        S[nome] = dict(receita=r)
    return S


def pasta(nome, S):
    return C.pasta(R.chave(S[nome]["receita"]))


if __name__ == "__main__":
    previa = "--previa" in sys.argv
    so = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--so=")), None)
    for nome, sp in specs(previa).items():
        if so and nome not in so and nome.split("_")[0] not in so:
            continue
        t = time.time(); k, m, hit = CO.construir(sp["receita"])
        qa = m.get("qa_cena", {})
        print(nome, k[:12], "cache" if hit else f"{time.time() - t:.0f} s", "flutuando:", qa.get("nada_flutuando", {}).get("flutuando"),
              "textos:", qa.get("textos"), C.pasta(k), flush=True)
