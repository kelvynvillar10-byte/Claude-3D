#!/usr/bin/env python3
"""EP12 (muro, Parte 2) — PLACAS. Reaproveita as receitas do EP10 (`producoes/ep10_muro/codigo/placas_ep10.py`) com:
- TARDE DOURADA (a história continua horas depois da Parte 1; luz quente de lado e sombras azuis, como na referência v22);
- DETALHE URBANO no nível das referências (pedido do diretor, 05/12/2026): `detalhe_urbano` (pichação genérica, cartazes,
  estandartes, sujeira no chão) em todo o bairro, dos dois lados do muro;
- a CIDADE UNIDA (fim): o mesmo bairro SEM o muro, só o entulho (`entulho_muro`), no crepúsculo com as luzes acendendo.
Uso: placas_ep12.py [--previa] [--so=A,B]"""
import copy, sys, time
from pathlib import Path

AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[2]
sys.path.insert(0, str(RAIZ)); sys.path.insert(0, str(RAIZ / "producoes/ep10_muro/codigo"))
import placas_ep10 as P10                                                  # noqa: E402
from cenografia import construir as CO                                     # noqa: E402
from cenografia.nucleo import receita as R, cache as C                     # noqa: E402

MURO_Y, PORTA_X, TZ, ESC = P10.MURO_Y, P10.PORTA_X, P10.TOPO_Z, P10.ESC
DETALHE = {"p_pichacao": 0.8, "cartazes": 26, "estandartes": True, "sujeira": 90, "area": [-20, -12, 20, 74],
           "faixas_sujeira": [[-6.6, -9.0, -3.9, 23.0], [3.9, -9.0, 6.6, 23.0], [-3.2, -9.0, 3.2, 23.0], [-6.6, 26.0, 6.6, 70.0]]}


def bairro(escada=False, nuvens=False, unido=False, hora="tarde_dourada"):
    r = P10.bairro(escada=escada, nuvens=nuvens)
    r["luz"] = {"preset": hora}
    comp = r["componentes"]
    if unido:          # o muro caiu: só os tocos e o entulho; a rua atravessa de um lado ao outro
        comp[:] = [c for c in comp if c["tipo"] != "muro_gigante"]
        comp.append({"tipo": "rua_trecho", "camada": "meio", "params": {"nome": "trecho_uniao", "y0": MURO_Y, "y1": MURO_Y + P10.MURO_E,
                                                                       "marcacao": "nenhuma", "remendos": 1, "tampas": 0, "desgaste": 0.9, "calcadas": ["concreto"]}})
        comp.append({"tipo": "entulho_muro", "camada": "meio", "params": {"y": MURO_Y, "x0": -45.0, "x1": 45.0, "espessura": P10.MURO_E,
                                                                         "altura_tocos": 1.4, "n_blocos": 260, "passagem_x": 0.0, "passagem_l": 3.8}})
    comp.append({"tipo": "detalhe_urbano", "camada": "meio", "params": copy.deepcopy(DETALHE)})
    r["textos_permitidos"] = sorted(set(r.get("textos_permitidos", [])) | {"MODO CURIOSO"})
    return r


def mansao():
    r = P10.mansao(); r["luz"] = {"preset": "tarde_dourada"}; return r


def sala():
    """A sala de luxo do EP10 + o lado de fora da janela (o terraço sobre as nuvens), para os planos de dentro para fora."""
    r = P10.sala()
    r["componentes"].append({"tipo": "piso_nuvens", "camada": "longe", "params": {"x0": -40, "x1": 40, "y0": -60, "y1": -3.0, "z": -0.6, "blocos": 40, "livres": []}})
    for k, (x, y, z, t) in enumerate(((-6.0, -18.0, 1.0, 9.0), (7.0, -24.0, 2.5, 11.0), (-14.0, -32.0, 3.0, 14.0), (2.0, -40.0, 5.0, 16.0))):
        r["componentes"].append({"tipo": "nuvem", "camada": "longe", "params": {"nome": f"nvs{k}", "x": x, "y": y, "z": z, "tamanho": t}})
    r["camadas"] = ["ceu", "longe", "meio", "perto"]
    return r


CAMS = {   # nome: (receita, opções, câmera)
    "MUR_rua": ("bairro", {}, {"pos": [0.5, 2.0, 1.6], "alvo": [-0.8, MURO_Y, 3.0], "lente_mm": 18}),
    "MUR_calcada": ("bairro", {}, {"pos": [-1.2, 12.0, 1.5], "alvo": [-6.5, 14.5, 2.0], "lente_mm": 20}),
    "MUR_corrida": ("bairro", {}, {"pos": [1.6, 9.0, 1.15], "alvo": [-5.0, 11.0, 1.1], "lente_mm": 22}),           # de lado, rente: o Dudu correndo pela calçada
    "POB_casas": ("bairro", {}, {"pos": [2.5, 4.0, 1.6], "alvo": [-6.85, 7.5, 2.4], "lente_mm": 22}),
    "MUR_porta": ("bairro", {}, {"pos": [-2.6, 20.0, 1.45], "alvo": [PORTA_X, MURO_Y, 1.4], "lente_mm": 22}),
    "MUR_porta_perto": ("bairro", {}, {"pos": [-4.0, 21.6, 1.25], "alvo": [PORTA_X, MURO_Y, 1.5], "lente_mm": 30}),  # close baixo na porta
    "MUR_multidao": ("bairro", {}, {"pos": [-4.7, 23.15, 1.7], "alvo": [-2.4, 10.0, 1.2], "lente_mm": 22}),        # da porta: a multidão esperando
    "MUR_alto_mult": ("bairro", {}, {"pos": [1.5, 8.0, 9.5], "alvo": [-3.6, 19.5, 0.3], "lente_mm": 20}),          # de cima: a multidão diante da porta
    "MUR_base": ("bairro", {}, {"pos": [-1.6, 17.5, 1.0], "alvo": [-3.2, MURO_Y, 7.5], "lente_mm": 18}),
    "MUR_esc_lado": ("bairro", {}, {"pos": [0.5, MURO_Y - 3.0, 9.7], "alvo": [-3.2, MURO_Y - 0.3, 6.4], "lente_mm": 24}),
    "MUR_cidade": ("bairro", {"escada": True, "nuvens": True}, {"pos": [9.0, -16.0, 30.0], "alvo": [-1.0, 24.0, 4.0], "lente_mm": 22}),  # de cima, o poder lá de cima
    "ESC_lado": ("bairro", {"escada": True, "nuvens": True}, {"pos": [16.0, 40.0, TZ + 11.0], "alvo": [-3.0, 44.0, TZ + 9.5], "lente_mm": 30}),
    "ESC_base": ("bairro", {"escada": True, "nuvens": True}, {"pos": [-0.2, MURO_Y - 1.2, TZ + 1.3], "alvo": [-3.0, MURO_Y + 4.0, TZ + 2.4], "lente_mm": 20}),
    "MAN_revela": ("mansao", {}, {"pos": [1.5, -36.5, 1.7], "alvo": [0.0, 0.0, 6.0], "lente_mm": 20}),
    "MAN_nuvens": ("mansao", {}, {"pos": [-14.0, -30.0, 1.2], "alvo": [6.0, -26.0, 0.9], "lente_mm": 22}),          # o caminho entre as nuvens, de lado
    "MAN_fachada": ("mansao", {}, {"pos": [-1.0, -11.5, 1.5], "alvo": [-5.0, 0.0, 4.5], "lente_mm": 20}),
    "MAN_janela": ("mansao", {}, {"pos": [-9.6, -3.4, 1.65], "alvo": [-6.67, 0.0, 1.9], "lente_mm": 24}),
    "SAL_janela": ("sala", {}, {"pos": [0.25, -4.7, 1.7], "alvo": [0.0, 0.6, 1.15], "lente_mm": 24}),
    "SAL_frente": ("sala", {}, {"pos": [0.35, 3.05, 1.12], "alvo": [-0.15, 0.5, 1.05], "lente_mm": 26}),            # da lareira: o Sebastião de frente e a janela atrás
    "SAL_dudu": ("sala", {}, {"pos": [0.25, -1.05, 1.42], "alvo": [0.05, -3.1, 1.5], "lente_mm": 30}),             # de dentro: o Dudu na janela, de frente
    "SAL_lado": ("sala", {}, {"pos": [2.9, 0.75, 1.85], "alvo": [-0.35, 0.75, 0.7], "lente_mm": 30}),               # de lado, um pouco de cima: sentado de PERFIL
    "SAL_perto": ("sala", {}, {"pos": [0.05, 2.35, 1.22], "alvo": [-0.3, 0.62, 1.1], "lente_mm": 42}),             # da lareira, bem perto: o rosto dele por cima do sofá
    "UNI_rua": ("unido", {}, {"pos": [0.5, 12.0, 1.6], "alvo": [-0.5, 36.0, 2.5], "lente_mm": 20}),
    "UNI_alto": ("unido", {}, {"pos": [7.0, 2.0, 15.0], "alvo": [-1.0, 30.0, 0.0], "lente_mm": 20}),
}


def specs(previa=False):
    S = {}
    for nome, (rec, op, cam) in CAMS.items():
        r = (bairro(**op) if rec == "bairro" else bairro(unido=True, hora="crepusculo") if rec == "unido"
             else mansao() if rec == "mansao" else sala())
        r["camera"] = copy.deepcopy(cam); r["nome"] = f"ep12_{nome.lower()}"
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
        if so and nome not in so:
            continue
        t = time.time(); k, m, hit = CO.construir(sp["receita"])
        qa = m.get("qa_cena", {})
        print(nome, k[:12], "cache" if hit else f"{time.time() - t:.0f} s", "flutuando:", qa.get("nada_flutuando", {}).get("flutuando"),
              "textos:", qa.get("textos"), C.pasta(k), flush=True)
