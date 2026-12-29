#!/usr/bin/env python3
"""EP11 "E se você voltasse 100 anos no passado no Brasil?": elenco de 1926 (PROPOSTA, 04/12/2026).

O "você" da narração é o **Dudu** (EP10), de camiseta turquesa "Modo Curioso", jeans e tênis: a roupa de hoje é o
que mostra, em todo plano, que ele é o viajante do tempo. Todo o resto do elenco é de 1926, com o figurino de época de
`figurino_1926.py` (sem texto nas roupas; o patch "Modo Curioso" fica fora das roupas de época).

Personagens originais do canal, no estilo do elenco v2.1 (proporções do vilão v2 via `elenco_ep08._esp`):
- **Senhores na rua** (3): terno de linho creme com chapéu-palheta; terno cinza com chapéu de feltro e bigode;
  terno marrom com colete e palheta. Peles diferentes (o Brasil de 1926 era diverso).
- **Senhoras** (2): vestido de cintura baixa até o joelho ou a canela, chapéu cloche e cabelo curto "chanel".
- **Operário**: camisa de botão arregaçada, suspensórios, boina. **Lavrador** e **lavradora** (café): chapéu de palha,
  camisa simples; vestido longo simples e lenço na cabeça.
- **Seu Bento, o comerciante** da venda: calvo, bigode, camisa e avental.
- **Doutor**: grisalho, bigode, paletó e jaleco branco.
- **Dona Lia, a namorada** (que recebe a carta "Amor, estou chegando"): vestido e cloche.
- **O relojoeiro** (quem faz a pergunta na máquina do tempo): idoso, bigode branco, terno escuro com gravata-borboleta.

NENHUM rig aprovado é alterado: cada um é uma cópia própria, e o figurino é desenhado por fora.

Uso:
    import elenco_ep11 as E11
    P = E11.carregar("senhor_palheta")
"""
import copy, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import elenco as EL           # noqa: E402
import elenco_ep08 as E8      # noqa: E402
import elenco_ep09 as E9      # noqa: E402
import elenco_ep10 as E10     # noqa: E402
import figurino_1926 as F     # noqa: E402
import rig_crianca as RC      # noqa: E402
RA = EL.RA
_esp = E8._esp


def _pele(pele, pele_s, cabelo="#1f1712", cabelo_s="#120d0a", cabelo_b="#3e322b", boca="#7a3a2c", barba=None):
    return {"pele": pele, "pele_s": pele_s, "cabelo": cabelo, "cabelo_s": cabelo_s, "cabelo_b": cabelo_b,
            "olho": "#2e1a10", "pupila": "#120804", "boca": boca, "boca_interna": "#2a0e0a", "barba": barba or cabelo,
            # cores de roupa provisórias (o figurino troca)
            "camisa": "#888888", "camisa_s": "#666666", "gola": "#555555", "jeans": "#4a4c53", "jeans_s": "#35373c", "barra": "#4a4c53",
            "tenis": "#2a1a12", "tenis_s": "#1a100a", "tenis_faixa": "#2a1a12", "sola": "#100a06", "camisa_social": "#f4f2ee", "gravata": "#7a1f2b"}


PELES = {
    "clara": ("#f0b07a", "#d79361"), "rosada": ("#e8a978", "#cc8c5c"), "morena": ("#c98a5c", "#a96d43"),
    "parda": ("#b9784f", "#985b38"), "negra": ("#8a5434", "#6c3e22"), "negra2": ("#9a6040", "#7a4528"),
}
GRIS = dict(cabelo="#a9a6a2", cabelo_s="#85827e", cabelo_b="#d4d2ce")
BRANCO = dict(cabelo="#dcdad6", cabelo_s="#b9b6b0", cabelo_b="#f4f2ee")

L_H = dict(E8.L_JOSE)
L_GORDO = dict(E8.L_JOSE, ombro=0.8, cintura=0.76, barra=0.74, quadril=0.66, braco_x=0.72, perfil_frente=[0.34, 0.44, 0.31])
L_IDOSO = dict(E10.L_SEB)
L_M = dict(E8.L_ESPOSA)
MB = dict(E8.MB_JOSE)
MB_M = {"manga_r": 0.165, "barra": 0.24}


def _terno(nome, T, alt, pele, cabelo, **k):
    return _esp(nome, T, alt, pele, copy.deepcopy(k.pop("larg", L_H)), cabelo=cabelo, calca="social", roupa="terno",
                manga_longa=True, crianca=False, **k)


def _camisa(nome, T, alt, pele, cabelo, **k):
    return _esp(nome, T, alt, pele, copy.deepcopy(k.pop("larg", L_H)), cabelo=cabelo, calca="social", crianca=True,
                manga_barra=dict(MB), **k)


def _mulher(nome, T, alt, pele, **k):
    return _esp(nome, T, alt, pele, copy.deepcopy(L_M), cabelo=k.pop("cabelo", "chanel"), cilios=True, queixo=0.05, crianca=True,
                manga_barra=dict(MB_M), **k)


ESPECS = {
    "senhor_palheta": _terno("Senhor de linho", 6.3, 1.76, _pele(*PELES["clara"]), "social",
                             descricao="~35 anos, terno de linho creme, chapéu-palheta, gravata escura"),
    "senhor_feltro": _terno("Senhor de feltro", 6.3, 1.78, _pele(*PELES["negra"]), "social", barba_base=1.0, barba_alpha=0.85,
                            barba_forma="curta", queixo=0.13, descricao="~45 anos, terno cinza, chapéu de feltro, bigode"),
    "senhor_colete": _terno("Senhor de colete", 6.2, 1.72, _pele(*PELES["morena"], **GRIS), "social_grisalho", larg=L_GORDO,
                            queixo=0.14, descricao="~55 anos, terno marrom com colete, palheta, grisalho"),
    "senhora_cloche": _mulher("Senhora", 6.0, 1.62, _pele(*PELES["rosada"], cabelo="#4a2a1c", cabelo_s="#301a10", cabelo_b="#6e4430",
                                                      boca="#a8463e"), descricao="~40 anos, vestido rosa-antigo até a canela, cloche bordô"),
    "moca_cloche": _mulher("Moça", 6.1, 1.64, _pele(*PELES["parda"], boca="#94403a"),
                           descricao="~22 anos, vestido verde-água até o joelho, cloche creme, cabelo chanel"),
    "lia": _mulher("Lia", 6.1, 1.65, _pele(*PELES["clara"], cabelo="#2a1a14", cabelo_s="#180e0a", cabelo_b="#4a342a", boca="#b0473f"),
                   descricao="~23 anos, a namorada da carta: vestido lilás até o joelho, cloche cinza-lilás"),
    "operario": _camisa("Operário", 6.3, 1.75, _pele(*PELES["negra2"]), "social",
                        descricao="~30 anos, camisa bege de manga arregaçada, suspensórios, boina cinza, calça marrom"),
    "lavrador": _camisa("Lavrador", 6.2, 1.72, _pele(*PELES["parda"]), "social",
                        descricao="~40 anos, camisa branca gasta, chapéu de palha, calça cáqui"),
    "lavradora": _mulher("Lavradora", 6.0, 1.6, _pele(*PELES["negra"]), cabelo="social",
                         descricao="~35 anos, vestido simples até a canela, lenço na cabeça"),
    "comerciante": _camisa("Seu Bento", 6.1, 1.7, _pele(*PELES["rosada"], **GRIS), "calvo", larg=L_GORDO, barba_base=1.0, barba_alpha=0.85,
                           barba_forma="curta", queixo=0.14, descricao="~58 anos, o dono da venda: calvo, bigode, avental"),
    "doutor": _terno("Doutor", 6.3, 1.76, _pele(*PELES["clara"], **GRIS), "social_grisalho", barba_base=1.0, barba_alpha=0.85,
                     barba_forma="curta", queixo=0.13, descricao="~50 anos, médico: grisalho, bigode, jaleco branco"),
    "relojoeiro": _terno("Relojoeiro", 6.0, 1.68, _pele(*PELES["morena"], **BRANCO), "calvo", larg=L_IDOSO, barba_base=1.0,
                         barba_alpha=0.85, barba_forma="curta", queixo=0.12,
                         descricao="~75 anos, quem faz a pergunta: bigode branco, terno escuro, gravata-borboleta"),
}
for _k, _e in ESPECS.items():
    _e["versao"] = "elenco v2.1 (EP11, 1926) — PROPOSTA"


# ====================================================================== cabelo "chanel" (curto na altura do queixo)
def _cabelo_chanel(H, vista, hy, rw):
    sh = {"frente": 0.0, "tres_quartos": 0.12, "perfil": 0.26, "costas": 0.0}[vista]
    if vista == "frente":
        borda = [(-0.6, hy + 0.3), (-0.5, hy + 0.31), (-0.45, hy + 0.04), (-0.34, hy - 0.2), (-0.1, hy - 0.25), (0.15, hy - 0.24),
                 (0.36, hy - 0.19), (0.45, hy + 0.04), (0.5, hy + 0.31), (0.6, hy + 0.3)]
        baixo = H.rrect(-rw * 1.1, hy - 0.1, rw * 1.1, hy + 0.32, 0.08)
    elif vista == "tres_quartos":
        borda = [(-0.62, hy + 0.32), (-0.52, hy + 0.33), (-0.36, hy + 0.06), (-0.22, hy - 0.2), (0.02, hy - 0.26), (0.26, hy - 0.22),
                 (0.42, hy - 0.12), (0.5, hy + 0.06), (0.55, hy + 0.3)]
        baixo = H.rrect(-rw * 1.14, hy - 0.1, rw * 1.08, hy + 0.32, 0.08)
    elif vista == "perfil":
        borda = [(-0.62, hy + 0.34), (-0.12, hy + 0.34), (-0.04, hy + 0.06), (0.12, hy - 0.2), (0.32, hy - 0.27), (0.56, hy - 0.2)]
        baixo = H.rrect(-0.6, hy - 0.1, 0.0, hy + 0.34, 0.08)
    else:
        borda = [(-0.6, hy + 0.34), (0.0, hy + 0.36), (0.6, hy + 0.34)]
        baixo = H.rrect(-rw * 1.12, hy - 0.1, rw * 1.12, hy + 0.35, 0.1)
    cal = RA._uniao(H.oval(sh * 0.2, hy - 0.06, rw * 1.1, 0.545), baixo)
    regiao = RA._fecha_cima(RA._suaviza(borda), borda)
    return RA._inter(cal, regiao), sh


RC.CABELOS["chanel"] = _cabelo_chanel

RA.ESPECS.update(ESPECS)
for _k in ESPECS:
    EL.NOMES.setdefault(_k, _k)

# figurino de cada um: (função, args)
FIGURINO = {
    "senhor_palheta": [("paleto", dict(cor="#e6dcc4", calca="#ddd2b8", gravata="#3a2a20")), ("chapeu", dict(tipo="palheta", cor="#e2cf96", fita="#2a2420"))],
    "senhor_feltro": [("paleto", dict(cor="#4f535c", calca="#454850", gravata="#7a1f2b")), ("chapeu", dict(tipo="feltro", cor="#3d3a38", fita="#1c1a18"))],
    "senhor_colete": [("paleto", dict(cor="#6a4a32", calca="#5e422c", gravata="#2a4a6a", colete="#c9b48a")),
                      ("chapeu", dict(tipo="palheta", cor="#d9c48a", fita="#5a2020"))],
    "senhora_cloche": [("vestido", dict(cor="#c98a8f", faixa="#8a3a48", comprimento="canela")), ("chapeu", dict(tipo="cloche", cor="#7a2a38", fita="#4a1a24"))],
    "moca_cloche": [("vestido", dict(cor="#7fc2b4", faixa="#2f7a6c", meia="#b27a52")), ("chapeu", dict(tipo="cloche", cor="#efe3c8", fita="#c96a5a"))],
    "lia": [("vestido", dict(cor="#b49ad0", faixa="#6a4a8a")), ("chapeu", dict(tipo="cloche", cor="#8a86a0", fita="#4a3a6a"))],
    "operario": [("camisa_operario", dict(cor="#d8c8a4", calca="#5a4632")), ("chapeu", dict(tipo="boina", cor="#5a5c60", fita=None))],
    "lavrador": [("camisa_operario", dict(cor="#ebe6da", calca="#a8946a", suspensorio=None)), ("chapeu", dict(tipo="palha", cor="#d9bf7a", fita="#8a6a3a"))],
    "lavradora": [("vestido", dict(cor="#b8a27a", faixa="#8a7450", gola=None, comprimento="canela", meia="#8a5434", sapato="#4a3020")),
                  ("lenco_cabeca", dict(cor="#e8dcc0"))],
    "comerciante": [("camisa_operario", dict(cor="#c4d0d8", calca="#4a4236", suspensorio=None)), ("avental", dict(cor="#efe9dc"))],
    "doutor": [("paleto", dict(cor="#4a4e58", calca="#40434c", gravata="#2a3a5a")), ("jaleco", dict())],
    "relojoeiro": [("paleto", dict(cor="#2a2a34", calca="#26262e", gravata="#8a1a24", borboleta=True, colete="#5a4a3a"))],
}
BIGODE = {"senhor_feltro", "comerciante", "doutor", "relojoeiro"}

_CACHE = {}


def carregar(nome):
    if nome in ("voce", "dudu"):
        return E10.carregar("dudu")
    if nome in _CACHE:
        return _CACHE[nome]
    P = EL.carregar(nome)
    E9._expressoes(P)
    if nome in BIGODE:
        E8._so_bigode(P)
    for fn, kw in FIGURINO.get(nome, []):
        getattr(F, fn)(P, **kw)
    _CACHE[nome] = P
    return P


if __name__ == "__main__":
    for n in ESPECS:
        P = carregar(n); print(n, P.nome, P.altura_H, P.altura_m)
