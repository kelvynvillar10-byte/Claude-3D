#!/usr/bin/env python3
"""EP13 "E se o Brasil ficasse 30 dias sem água?" — PLACAS (cenários 3D no Blender). PROPOSTA (18/12/2026).

Novas (kit `cenografia/componentes/agua_ep13.py`):
- BAN13_*: o banheiro do EP09 com vaso de caixa acoplada, chuveiro, balde com caneca e bacia no box (cortina recolhida).
- MER_*: o supermercado (corredor da água com as gôndolas vazias, placa "ÁGUA", carrinhos, porta automática).
- RUA13_cones: a rua da casa do Caio (a rua da E6 com o sobrado do EP08) de manhã, com cones e cavalete na esquina.
- PIPA_* / FILA_* / SARJETA: a mesma rua no dia 7 (meio-dia seco), com o caminhão-pipa parado e a calçada livre para a fila.
- SERV_*: a rua da E6 com restaurante, escola e hospital nos vãos das quadras (porta de aço, cartaz e aviso entram em 2D
  pelas âncoras).
- CAMPO_*: o campo seco (barro rachado, milharal seco, cerca, açude quase vazio, árvores secas).
- CASA13_sala: a sala do EP02 com bacias, balde, galão e garrafas PET pelo chão.
Reaproveitadas (já renderizadas, achadas pelo nome da receita no cache, porque o kit novo muda a chave):
QUA_a/QUA_b (EP09), CASA_a/CORRE (EP08), CEN_* (minissérie, pelo mapa fixo do EP4).
Uso: placas_ep13.py [--previa] [--so=A,B*] [--lista] [--fixar]"""
import copy, glob, json, os, sys, time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(RAIZ))
for sub in ("producoes/ep08_clone/codigo", "producoes/ep02_presente_videogame/codigo", "producoes/ep04_presidente_economico/codigo"):
    sys.path.insert(0, str(RAIZ / sub))
from cenografia import construir as CO                                     # noqa: E402
from cenografia.nucleo import receita as R, cache as C                     # noqa: E402
import placas_ep08 as P8                                                   # noqa: E402

REC = RAIZ / "cenografia" / "receitas"
AQUI = Path(__file__).resolve().parent
MAPA = AQUI / "placas_ep13.json"

# geometria que o motor também usa (mundo, metros)
VASO = (1.1, 0.55)                  # vaso encostado na parede x = 1,1 (frente para −x)
BOX_BALDE = (0.78, -0.92)
PIPA = dict(x=-1.9, y=10.0, rot=180)          # frente para −y; traseira (registro) em y ≈ 14,2
REST = dict(y0=2.0, y1=9.0)                   # restaurante (quadra da esquerda, fachada x = −6,85)
ESC = dict(y0=9.0, y1=23.15)
HOSP = dict(y0=4.0, y1=16.0)                  # hospital (quadra da direita, fachada x = 6,85, recuo 1,6)
CAMPO_PLANOS = [(-6.0, 16.0, 4.0), (-10.0, 22.0, 3.0), (-2.0, -6.0, 4.0), (-9.0, 28.0, 4.0)]


def banheiro():
    r = R.carregar(REC / "ep09_banheiro.json"); r["nome"] = "ep13_banheiro"
    r["descricao"] = "EP13: o banheiro do EP09 com vaso, chuveiro, balde com caneca e bacia no box (cortina recolhida)."
    for c in r["componentes"]:
        if c["tipo"] == "cortina_box":
            c["params"]["y1"] = -1.18
    r["componentes"] += [
        {"tipo": "vaso_sanitario", "camada": "meio", "params": {"x": VASO[0], "y": VASO[1], "rot_graus": -90}},
        {"tipo": "chuveiro", "camada": "meio", "params": {"x_parede": 1.1, "y": -0.9, "lado": -1}},
        {"tipo": "balde", "camada": "meio", "params": {"x": BOX_BALDE[0], "y": BOX_BALDE[1], "agua": 0.12, "caneca": True}},
        {"tipo": "bacia", "camada": "meio", "params": {"x": 0.62, "y": -1.22, "raio": 0.2, "agua": 0.25, "cor": "#e8a33a"}},
    ]
    return r


def supermercado():
    return {"nome": "ep13_mercado", "descricao": "EP13: supermercado de bairro; o corredor da água vazio.", "semente": 1301,
            "saida": {"largura": 1080, "altura": 1920, "overscan": 0.25, "amostras": 64,
                      "amostras_por_camada": {"ceu": 1, "longe": 24, "meio": 48, "perto": 32}},
            "camera": {"pos": [0, 1.5, 1.6], "alvo": [0, 12, 1.6], "lente_mm": 24}, "luz": {"preset": "manha"},
            "camadas": ["ceu", "longe", "meio", "perto"], "ancoras": {}, "textos_permitidos": ["ÁGUA"],
            "componentes": [
                {"tipo": "camera_macro", "camada": "meio", "params": {"clip_inicio_m": 0.02}},
                {"tipo": "chao", "camada": "longe", "params": {"x0": -20, "x1": 20, "y0": -20, "y1": 0, "z": 0.0, "material": "concreto"}},
                {"tipo": "supermercado", "camada": "meio", "params": {"carrinhos": [[-2.8, 2.6, 10, 0], [5.6, 2.2, -20, 3], [3.2, 18.4, 80, 0]]}}]}


def rua_casa(hora="manha", pipa=False):
    r = P8._rua_casa(); r["nome"] = f"ep13_rua_{hora}{'_pipa' if pipa else ''}"; r["luz"] = dict(r.get("luz", {}), preset=hora)
    livre_fila = [-6.9, -4.0, -3.6, 16.5]
    for c in r["componentes"]:
        t, p = c["tipo"], c["params"]
        if t in ("ambientacao", "mesas_bar", "arborizacao"):
            p.setdefault("livres", []).append(livre_fila)
            if t == "ambientacao":
                p.setdefault("corredores", []).append(livre_fila)
        if pipa and t == "estacionamento" and p.get("nome") == "est_e1":
            p["evitar"].append([4.0, 21.0])
    comp = r["componentes"]
    if not pipa:   # cones e cavalete na esquina (manutenção)
        comp.append({"tipo": "mobiliario", "camada": "meio", "params": {"tipo": "cones", "nome": "cones13", "x": -2.6, "y": 15.5, "z": 0.0, "rot_graus": 90}})
        comp.append({"tipo": "mobiliario", "camada": "meio", "params": {"tipo": "cones", "nome": "cones13b", "x": -1.2, "y": 17.5, "z": 0.0, "rot_graus": 0}})
    else:
        comp.append({"tipo": "caminhao_pipa", "camada": "meio", "params": {"x": PIPA["x"], "y": PIPA["y"], "rot_graus": PIPA["rot"]}})
        comp.append({"tipo": "galao", "camada": "meio", "params": {"x": -4.4, "y": 15.2, "z": 0.15}})
    r["textos_permitidos"] = sorted(set(r.get("textos_permitidos", [])) | {"ÁGUA POTÁVEL", "MODO CURIOSO"})
    return r


def servicos():
    r = R.carregar(REC / "e6_rua.json"); r["nome"] = "ep13_servicos"
    r["descricao"] = "EP13: a rua da E6 com restaurante, escola e hospital nos vãos das quadras."
    novos = []
    for c in r["componentes"]:
        t, p = c["tipo"], c["params"]
        if t == "fachada_quadra" and p.get("nome") == "qe1":
            p["y1"] = REST["y0"]; p.pop("esquina_fim", None)
        if t == "fachada_quadra" and p.get("nome") == "qd1":
            p2 = copy.deepcopy(p); p["y1"] = HOSP["y0"]; p.pop("esquina_fim", None)
            p2["y0"] = HOSP["y1"]; p2["nome"] = "qd1b"; p2["estilos"] = {"comercial": 1.0}
            novos.append({"tipo": "fachada_quadra", "camada": "meio", "params": p2})
        if t == "estacionamento" and p.get("nome") == "est_d1":
            p["evitar"] = p.get("evitar", []) + [[4.0, 16.5]]
        if t == "estacionamento" and p.get("nome") == "est_e1":
            p["evitar"] = p.get("evitar", []) + [[1.5, 9.5], [9.5, 17.5]]   # a escola livre de carros na frente
        if t in ("ambientacao", "arborizacao", "mesas_bar"):
            p.setdefault("livres", []).extend([[-6.9, 1.5, -3.6, 23.5], [3.6, 3.5, 6.9, 16.5]])
    r["componentes"] = [c for c in r["componentes"] if not (c["tipo"] == "ambientacao" and c["params"].get("nome") in ("ponto", "banca"))
                        and c["tipo"] != "mesas_bar"] + novos
    r["componentes"] += [
        {"tipo": "predio_servico", "camada": "meio", "params": {"tipo": "restaurante", "x_fachada": -6.85, "lado": -1, **REST, "andares": 2}},
        {"tipo": "predio_servico", "camada": "meio", "params": {"tipo": "escola", "x_fachada": -6.85, "lado": -1, **ESC, "andares": 2}},
        {"tipo": "predio_servico", "camada": "meio", "params": {"tipo": "hospital", "x_fachada": 6.85, "lado": 1, **HOSP, "andares": 3}},
        {"tipo": "veiculo", "camada": "meio", "params": {"nome": "hosp_picape", "tipo": "picape", "x": 2.45, "y": 12.6, "rot_graus": 90, "cor": "#eeeeea"}},
    ]
    yc = (REST["y0"] + REST["y1"]) / 2; xr = -6.78
    yce = (ESC["y0"] + ESC["y1"]) / 2; ych = (HOSP["y0"] + HOSP["y1"]) / 2; xh = 6.85 + 1.6 - 0.05
    r["ancoras"] = {"porta_a": [xr, yc - 1.6, 2.75], "porta_b": [xr, yc + 1.6, 2.75], "porta_c": [xr, yc + 1.6, 0.15], "porta_d": [xr, yc - 1.6, 0.15],
                    "cartaz_a": [-6.88, yce + 0.15, 1.85], "cartaz_b": [-6.88, yce + 0.95, 1.85], "cartaz_c": [-6.88, yce + 0.95, 1.35], "cartaz_d": [-6.88, yce + 0.15, 1.35],
                    "aviso_a": [xh, ych + 0.05, 1.75], "aviso_b": [xh, ych + 0.55, 1.75], "aviso_c": [xh, ych + 0.55, 1.4], "aviso_d": [xh, ych + 0.05, 1.4]}
    r["textos_permitidos"] = sorted(set(r.get("textos_permitidos", [])) | {"ESCOLA", "HOSPITAL", "RESTAURANTE"})
    return r


def campo():
    return {"nome": "ep13_campo", "descricao": "EP13: campo seco (barro rachado, milharal seco, cerca, açude quase vazio).", "semente": 1313,
            "saida": {"largura": 1080, "altura": 1920, "overscan": 0.25, "amostras": 48,
                      "amostras_por_camada": {"ceu": 2, "longe": 24, "meio": 40, "perto": 24}},
            "camera": {"pos": [-2.0, -6.0, 2.2], "alvo": [10.0, 60.0, 1.0], "lente_mm": 20}, "luz": {"preset": "meio_dia"},
            "camadas": ["ceu", "longe", "meio", "perto"], "ancoras": {}, "textos_permitidos": [],
            "componentes": [{"tipo": "campo_seco", "camada": "meio", "params": {"planos": CAMPO_PLANOS}}]}


def sala():
    r = R.carregar(REC / "ep02_sala.json"); r["nome"] = "ep13_sala"
    r["descricao"] = "EP13: a sala do EP02 nos dias 15–30: bacias, balde, galão e garrafas PET pelo chão."
    r["componentes"] = [c for c in r["componentes"] if c["tipo"] != "prato_comida"]
    r["componentes"] += [
        {"tipo": "bacia", "camada": "meio", "params": {"nome": "bacia_a", "x": 1.7, "y": -0.6, "raio": 0.26, "agua": 0.5, "cor": "#3f86c6"}},
        {"tipo": "bacia", "camada": "meio", "params": {"nome": "bacia_b", "x": -1.85, "y": -0.1, "raio": 0.22, "agua": 0.3, "cor": "#e8a33a"}},
        {"tipo": "balde", "camada": "meio", "params": {"nome": "balde_s", "x": 1.95, "y": 0.6, "agua": 0.7, "cor": "#58a65c"}},
        {"tipo": "galao", "camada": "meio", "params": {"x": -2.15, "y": 1.5}},
        {"tipo": "garrafas_pet", "camada": "meio", "params": {"x": -1.0, "y": 1.75, "n": 9, "passo": 0.115}},
        {"tipo": "garrafas_pet", "camada": "meio", "params": {"x": 0.9, "y": 1.75, "n": 4, "passo": 0.115, "cheia": False}},
    ]
    return r


BASES = {"ban": banheiro, "mer": supermercado, "rua": lambda: rua_casa("manha"), "pipa": lambda: rua_casa("meio_dia", True),
         "serv": servicos, "campo": campo, "sala": sala}
CAMS = {   # nome: (base, câmera)
    "BAN13_esp":    ("ban", {"pos": [0.42, -0.35, 1.62], "alvo": [0.0, 1.4, 1.45], "lente_mm": 24}),      # por cima do ombro, no espelho
    "BAN13_pia":    ("ban", {"pos": [0.5, 0.72, 1.22], "alvo": [0.0, 1.2, 1.0], "lente_mm": 35}),          # a cuba e a torneira de lado
    "BAN13_porta":  ("ban", {"pos": [0.95, 0.05, 1.45], "alvo": [-1.1, -0.05, 1.15], "lente_mm": 18}),    # a porta e a pia (entrar)
    "BAN13_vaso":   ("ban", {"pos": [-0.7, -0.6, 1.55], "alvo": [0.85, 0.45, 1.05], "lente_mm": 18}),    # o vaso em 3/4 (câmera mais alta no alvo: a cabeça do Caio cabe)
    "BAN13_box":    ("ban", {"pos": [-0.65, 0.55, 1.65], "alvo": [0.8, -1.0, 0.85], "lente_mm": 20}),      # o box: chuveiro e balde
    "MER_entrada":  ("mer", {"pos": [5.6, 2.6, 1.45], "alvo": [-0.6, 1.1, 1.15], "lente_mm": 18}),        # entrar de perfil pela porta (vidro atrás)
    "MER_corredor": ("mer", {"pos": [0.0, 1.2, 1.6], "alvo": [0.0, 12.0, 1.7], "lente_mm": 24}),          # o corredor e a placa ÁGUA
    "MER_vazio":    ("mer", {"pos": [0.55, 7.2, 1.3], "alvo": [-0.95, 9.6, 1.0], "lente_mm": 24}),        # a gôndola vazia
    "MER_close":    ("mer", {"pos": [-0.7, 7.5, 1.5], "alvo": [0.15, 9.3, 1.45], "lente_mm": 35}),        # close: o Caio olha as prateleiras
    "MER_aberto":   ("mer", {"pos": [-5.6, 0.9, 2.6], "alvo": [1.5, 6.5, 0.9], "lente_mm": 18}),          # aberto: carrinhos passando
    "MER_prat":     ("mer", {"pos": [0.35, 10.0, 1.2], "alvo": [-0.95, 10.7, 1.05], "lente_mm": 40}),     # a prateleira de perto
    "RUA13_cones":  ("rua", {"pos": [-1.2, 3.0, 1.55], "alvo": [-3.4, 15.5, 0.9], "lente_mm": 24}),       # a rua de manhã, cones na esquina
    "PIPA_baixo":   ("pipa", {"pos": [0.9, -1.8, 0.45], "alvo": [-1.9, 7.5, 1.6], "lente_mm": 22}),       # o caminhão-pipa de baixo
    "PIPA_traseira": ("pipa", {"pos": [0.3, 20.0, 1.45], "alvo": [-2.8, 14.2, 0.95], "lente_mm": 30}),     # o registro e o balde
    "PIPA_ots":     ("pipa", {"pos": [-1.7, 15.6, 1.75], "alvo": [-5.0, 13.6, 1.3], "lente_mm": 30}),     # por cima do ombro do motorista
    "FILA_alto":    ("pipa", {"pos": [2.6, -4.5, 6.8], "alvo": [-4.6, 8.5, 0.4], "lente_mm": 20}),        # do alto: a fila na calçada
    "FILA_lado":    ("pipa", {"pos": [-0.5, 3.6, 1.3], "alvo": [-5.2, 4.4, 1.15], "lente_mm": 24}),       # de lado: a fila
    "SARJETA":      ("pipa", {"pos": [-3.15, 0.6, 0.26], "alvo": [-3.55, 8.0, 0.12], "lente_mm": 24}),    # rente ao chão: a nota na sarjeta
    "SERV_rest":    ("serv", {"pos": [-1.2, 0.8, 1.6], "alvo": [-6.85, 5.5, 1.8], "lente_mm": 24}),        # o restaurante
    "SERV_escola":  ("serv", {"pos": [-1.6, 11.5, 1.5], "alvo": [-6.85, 16.1, 1.7], "lente_mm": 24}),      # a escola
    "SERV_hosp":    ("serv", {"pos": [0.4, 1.4, 1.7], "alvo": [7.6, 10.0, 2.3], "lente_mm": 20}),          # o hospital
    "SERV_hosp_porta": ("serv", {"pos": [4.1, 6.4, 1.5], "alvo": [8.4, 10.3, 1.35], "lente_mm": 26}),     # a porta do hospital
    "CAMPO_geral":  ("campo", {"pos": [-2.0, -6.0, 2.2], "alvo": [10.0, 60.0, 1.0], "lente_mm": 20}),
    "CAMPO_chao":   ("campo", {"pos": [-6.0, 14.4, 0.42], "alvo": [-6.0, 16.6, 0.0], "lente_mm": 35}),
    "CAMPO_acude":  ("campo", {"pos": [-10.0, 24.0, 2.6], "alvo": [-14.0, 38.5, -0.9], "lente_mm": 26}),
    "CASA13_sala":  ("sala", {"pos": [2.35, 1.95, 1.75], "alvo": [-0.7, -1.0, 0.75], "lente_mm": 15}),
}
NOVAS = list(CAMS)
REUSO_NOMES = {"QUA_a": "ep09_qua_a", "QUA_b": "ep09_qua_b", "CASA_a": "ep08_casa_a", "CASA_b": "ep08_casa_b", "CORRE": "ep08_corre"}
REUSO_MS04 = ("CEN_geral", "CEN_rua", "CEN_calcada", "CEN_medio", "CEN_close", "CEN_ots", "CEN_faixa")
_BASE = {}


def specs(previa=False):
    S = {}
    for nome, (b, cam) in CAMS.items():
        if b not in _BASE:
            _BASE[b] = BASES[b]()
        r = copy.deepcopy(_BASE[b]); r["camera"] = copy.deepcopy(cam); r["nome"] = f"ep13_{nome.lower()}"
        S[nome] = dict(receita=r)
    if previa:
        for sp in S.values():
            r = sp["receita"]
            r["saida"].update(largura=270, altura=480, amostras=8, amostras_por_camada={k: 2 for k in r["saida"].get("amostras_por_camada", {"ceu": 1})})
    return S


def pasta(nome, S):
    return C.pasta(R.chave(S[nome]["receita"]))


def achar_por_nome(nome_receita):
    """Pasta do cache com a placa em resolução cheia de uma receita já renderizada (a mais recente)."""
    melhor = None
    for m in glob.glob(str(RAIZ / ".cache/cenografia/*/manifest.json")):
        try:
            j = json.loads(Path(m).read_text())
        except Exception:
            continue
        rc = j.get("receita", {})
        if rc.get("nome") == nome_receita and list(j.get("resolucao", [])) == [1350, 2400]:     # só a vertical cheia (há cópias 16:9 do EP11)
            t = os.path.getmtime(m)
            if melhor is None or t > melhor[0]:
                melhor = (t, Path(m).parent)
    return melhor[1] if melhor else None


def fixar(S, so=None):
    mapa = json.loads(MAPA.read_text()) if MAPA.exists() else {}
    for nome, rec in REUSO_NOMES.items():
        p = achar_por_nome(rec)
        if p:
            mapa[nome] = str(p.relative_to(RAIZ))
        else:
            print("FALTA no cache:", nome, rec)
    ms4 = json.loads((RAIZ / "producoes/ms_futuro_ep04/codigo/placas_ms04.json").read_text())
    for nome in REUSO_MS04:
        if nome in ms4:
            mapa[nome] = ms4[nome]
    MAPA.write_text(json.dumps(mapa, indent=1, ensure_ascii=False))
    for nome, sp in S.items():
        if so and not any(nome == s or (s.endswith("*") and nome.startswith(s[:-1])) for s in so):
            continue
        t = time.time(); k, m, hit = CO.construir(sp["receita"])
        qa = m.get("qa_cena", {})
        print(nome, k[:12], "cache" if hit else f"{time.time() - t:.0f} s", "flutuando:", len(qa.get("nada_flutuando", {}).get("flutuando") or []),
              "textos:", qa.get("textos"), flush=True)
        mapa[nome] = str(C.pasta(k).relative_to(RAIZ))
        MAPA.write_text(json.dumps(mapa, indent=1, ensure_ascii=False))
    print(len(mapa), "placas no mapa", MAPA)


def pasta_fixa(nome):
    p = RAIZ / json.loads(MAPA.read_text())[nome]
    if nome in REUSO_NOMES:            # confere a orientação (o mapa antigo podia apontar a cópia 16:9)
        try:
            if list(json.loads((p / "manifest.json").read_text()).get("resolucao", [])) != [1350, 2400]:
                p = achar_por_nome(REUSO_NOMES[nome]) or p
        except FileNotFoundError:
            pass
    return p


if __name__ == "__main__":
    previa = "--previa" in sys.argv
    so = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--so=")), None)
    S = specs(previa)
    if "--fixar" in sys.argv:
        fixar(S, so); sys.exit()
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
