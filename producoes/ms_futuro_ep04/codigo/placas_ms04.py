#!/usr/bin/env python3
"""Minissérie "E se Matheus pudesse ver o futuro…", EP4 — PLACAS (cenários 3D no Blender).

Continuidade: o MESMO bairro dos EPs 1–3 (`placas_ms01.rua`). Reaproveitadas (já no cache): CEN_*, TAR_*, CRE_*, BAN_*,
DES_*, INT_alto, QUA_cama. Novas (PROPOSTA, 14/12/2026):
- MAQ_*: a câmara subterrânea com a máquina (`cenografia/componentes/maquina_ms04.py`). A luz do núcleo, dos anéis e do
  giroflex está no grupo "efeito": o compositor faz o núcleo ciano (ligada), vermelho (sobrecarga) ou apagado (desligada)
  na MESMA placa. As telas e as luminárias estão no grupo "artificial".
- CEN_tampa: a calçada do centro de manhã com a tampa de serviço (a entrada secreta), câmera baixa olhando a tampa.
Uso: placas_ms04.py [--previa] [--so=A,B] [--lista] [--fixar]  (--fixar: renderiza as que faltam e grava placas_ms04.json)"""
import copy, sys, time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(RAIZ))
for sub in ("producoes/ms_futuro_ep03/codigo", "producoes/ms_futuro_ep02/codigo", "producoes/ms_futuro_ep01/codigo",
            "producoes/ep02_presente_videogame/codigo", "producoes/ep04_presidente_economico/codigo"):
    sys.path.insert(0, str(RAIZ / sub))
from cenografia import construir as CO                                     # noqa: E402
from cenografia.nucleo import receita as R, cache as C                     # noqa: E402
import placas_ms01 as P1                                                    # noqa: E402
import placas_ms03 as P3                                                    # noqa: E402

TAMPA = (-4.7, 10.5)


def maquina():
    return {"nome": "ms04_maquina", "descricao": "EP4: a câmara subterrânea com a máquina (núcleo, anéis, console, escada).",
            "semente": 404, "saida": {"largura": 1080, "altura": 1920, "overscan": 0.25, "amostras": 64,
                                      "amostras_por_camada": {"ceu": 1, "longe": 32, "meio": 48, "perto": 32}},
            "camera": {"pos": [-7.0, 2.5, 6.0], "alvo": [0.0, 19.0, 5.0], "lente_mm": 18},
            "luz": {"preset": "noite"}, "camadas": ["ceu", "longe", "meio", "perto"], "ancoras": {}, "textos_permitidos": [],
            "componentes": [{"tipo": "camara_maquina", "camada": "meio", "params": {}}]}


def tampa():
    r = P1.rua("manha"); r["nome"] = "ms04_centro_tampa"
    r["componentes"].append({"tipo": "alcapao_calcada", "camada": "meio", "params": {"x": TAMPA[0], "y": TAMPA[1]}})
    return r


CAMS = {   # nome: (receita, câmera)
    "MAQ_geral":   ("maq", {"pos": [-7.4, 2.2, 6.2], "alvo": [0.0, 19.0, 5.0], "lente_mm": 18}),     # a escala: a câmara inteira
    "MAQ_baixo":   ("maq", {"pos": [5.6, 12.0, 0.6], "alvo": [0.0, 19.0, 7.0], "lente_mm": 16}),     # de baixo: a máquina enorme
    "MAQ_console": ("maq", {"pos": [-3.6, 10.2, 1.65], "alvo": [0.2, 13.4, 1.3], "lente_mm": 24}),   # 3/4 do console e do operador
    "MAQ_ots":     ("maq", {"pos": [0.7, 9.0, 1.7], "alvo": [0.0, 19.0, 3.0], "lente_mm": 24}),      # atrás do operador: a máquina à frente
    "MAQ_nucleo":  ("maq", {"pos": [3.6, 13.4, 3.2], "alvo": [0.0, 19.0, 6.0], "lente_mm": 35}),     # o núcleo de perto
    "MAQ_escada":  ("maq", {"pos": [-4.6, 8.6, 1.6], "alvo": [-8.0, 4.0, 6.5], "lente_mm": 18}),     # a escada em caracol e o alçapão
    "MAQ_lado":    ("maq", {"pos": [-6.8, 12.6, 1.3], "alvo": [0.5, 13.0, 1.15], "lente_mm": 26}),   # de lado: os dois no console
    "CEN_tampa":   ("tampa", {"pos": [-2.5, 8.0, 1.45], "alvo": [-4.7, 10.6, 0.3], "lente_mm": 24}),  # a tampa na calçada
}
_BASE = {}


def specs(previa=False):
    S = P3.specs(previa=False)
    if not _BASE:
        _BASE["maq"] = maquina(); _BASE["tampa"] = tampa()
    for nome, (rec, cam) in CAMS.items():
        r = copy.deepcopy(_BASE[rec]); r["camera"] = copy.deepcopy(cam); r["nome"] = f"ms04_{nome.lower()}"
        S[nome] = dict(receita=r)
    if previa:
        for sp in S.values():
            r = sp["receita"] = copy.deepcopy(sp["receita"])
            r["saida"].update(largura=270, altura=480 if r["saida"]["altura"] > r["saida"]["largura"] else 270, amostras=8,
                              amostras_por_camada={k: 2 for k in r["saida"].get("amostras_por_camada", {"ceu": 1})})
    return S


def pasta(nome, S):
    return C.pasta(R.chave(S[nome]["receita"]))


NOVAS = list(CAMS)

# ---------------------------------------------------------------------------------------------------- mapa fixo das placas
# A chave do cache inclui o hash de TODOS os arquivos de `cenografia/componentes/`: criar `maquina_ms04.py` mudou a chave de
# todas as placas já renderizadas dos EPs 1–3 (os arquivos continuam no disco, iguais). Para não renderizar tudo de novo (e
# sem mexer no núcleo), as reaproveitadas são localizadas pela chave ANTIGA (o hash sem o componente novo) e as novas pela
# chave atual; o caminho de cada uma fica gravado em `placas_ms04.json`, que o motor do EP4 usa no lugar da chave.
COMP_NOVO = "maquina_ms04.py"
MAPA = Path(__file__).resolve().parent / "placas_ms04.json"
RENDERIZAR_ANTIGAS = {"DES_alto"}          # reaproveitadas que não estavam no cache com a chave antiga


def _hash_sem_novo():
    import hashlib
    h = hashlib.sha256()
    for nome in R.MODULOS_DA_PLACA:
        q = R.CENOGRAFIA / "nucleo" / nome; h.update(nome.encode()); h.update(q.read_bytes())
    for q in sorted((R.CENOGRAFIA / "componentes").glob("*.py")):
        if q.name != COMP_NOVO:
            h.update(q.name.encode()); h.update(q.read_bytes())
    return h.hexdigest()


def chave_antiga(receita):
    orig = R.hash_codigo; R.hash_codigo = _hash_sem_novo
    try:
        return R.chave(receita)
    finally:
        R.hash_codigo = orig


def fixar(S):
    import json
    mapa = {}
    for nome, sp in S.items():
        if nome not in NOVAS:
            k = chave_antiga(sp["receita"])
            if C.valido(k):
                mapa[nome] = str(C.pasta(k).relative_to(RAIZ)); continue
            if nome not in RENDERIZAR_ANTIGAS:
                continue
        t = time.time(); k, m, hit = CO.construir(sp["receita"])
        print(nome, k[:12], "cache" if hit else f"{time.time() - t:.0f} s", flush=True)
        mapa[nome] = str(C.pasta(k).relative_to(RAIZ))
        MAPA.write_text(json.dumps(mapa, indent=1, ensure_ascii=False))
    MAPA.write_text(json.dumps(mapa, indent=1, ensure_ascii=False))
    print(len(mapa), "placas no mapa", MAPA)


def pasta_fixa(nome):
    import json
    return RAIZ / json.loads(MAPA.read_text())[nome]


if __name__ == "__main__":
    previa = "--previa" in sys.argv
    so = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--so=")), None)
    S = specs(previa)
    if "--fixar" in sys.argv:
        fixar(S); sys.exit()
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
