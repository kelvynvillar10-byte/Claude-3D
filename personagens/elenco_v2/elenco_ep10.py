#!/usr/bin/env python3
"""EP10 "a cidade dividida por um muro": elenco no estilo do elenco v2.1 (PROPOSTA, 04/12/2026).

Personagens originais do canal, para a narração do diretor:
- **Dudu** (~20 anos, 1,72 m, 6,2 cabeças): cabelo crespo alto, sem barba; camiseta turquesa "Modo Curioso" já gasta,
  jeans e tênis. É quem escala o muro com as duas cenouras.
- **Sebastião** (~68 anos, 1,70 m, 6,0 cabeças): cabelo grisalho com entradas e bigode grisalho; uniforme de
  zelador (camisa azul-acinzentada com o patch "Modo Curioso" e calça social cinza). É o único com autorização
  para atravessar a porta do muro. Não é o senhor do EP09 (outro rosto, outro cabelo, outra roupa).

As proporções saem do vilão do elenco v2 (via `elenco_ep08._proporcoes`). NENHUM rig aprovado é alterado.
Quem estava no sofá da mansão NÃO tem personagem: a narração deixa a identidade em aberto (silhueta 2D).

Uso:
    import elenco_ep10 as E10
    DU = E10.carregar("dudu"); SB = E10.carregar("sebastiao")
"""
import copy, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import elenco as EL           # noqa: E402
import elenco_ep08 as E8      # noqa: E402
import elenco_ep09 as E9      # noqa: E402  (registra "topete" e "calvo" e as expressões novas)
RA = EL.RA
_esp = E8._esp

DUDU_PAL = {"pele": "#b9784f", "pele_s": "#985b38", "cabelo": "#1a1210", "cabelo_s": "#0e0907", "cabelo_b": "#3a2a24",
            "olho": "#2a170d", "pupila": "#100703", "boca": "#6e3427", "boca_interna": "#2a0e0a", "barba": "#1a1210",
            "camisa": "#2a9d8f", "camisa_s": "#1f7c71", "gola": "#18645b", "jeans": "#41608f", "jeans_s": "#2e486f", "barra": "#5a78a8",
            "tenis": "#e9e4da", "tenis_s": "#cbc5b9", "tenis_faixa": "#d1663a", "sola": "#bdb6aa"}
SEB_PAL = {"pele": "#dc9f78", "pele_s": "#bf825c", "cabelo": "#a9a6a2", "cabelo_s": "#85827e", "cabelo_b": "#d4d2ce",
           "olho": "#3a2214", "pupila": "#170c06", "boca": "#844233", "boca_interna": "#2e100c", "barba": "#b6b3ae",
           "camisa": "#5d7a99", "camisa_s": "#486280", "gola": "#3a5069", "jeans": "#4f5560", "jeans_s": "#3b4049", "barra": "#4f5560",
           "tenis": "#4a2f1e", "tenis_s": "#2f1d12", "tenis_faixa": "#4a2f1e", "sola": "#1a100a"}
L_DUDU = dict(E8.L_JOSE)
L_SEB = dict(E8.L_JOSE, ombro=0.74, cintura=0.7, barra=0.68, quadril=0.62, braco_x=0.67, perfil_frente=[0.31, 0.39, 0.29])

ESPECS = {
    "dudu": _esp("Dudu", 6.2, 1.72, DUDU_PAL, copy.deepcopy(L_DUDU), cabelo="crespo_alto", crianca=True, queixo=0.08,
                 manga_barra=dict(E8.MB_JOSE), descricao="jovem, ~20 anos, 1,72 m, cabelo crespo alto, camiseta turquesa"),
    "sebastiao": _esp("Sebastião", 6.0, 1.70, SEB_PAL, L_SEB, cabelo="social_grisalho", calca="social", crianca=True, queixo=0.13,
                      manga_barra=dict(E8.MB_JOSE),
                      descricao="idoso, ~68 anos, 1,70 m, grisalho com entradas, bigode grisalho, uniforme de zelador"),
}
RA.ESPECS.update(ESPECS)
for _k in ESPECS:
    EL.NOMES.setdefault(_k, _k)

_CACHE = {}


def carregar(nome):
    if nome in _CACHE:
        return _CACHE[nome]
    P = EL.carregar(nome)
    E9._expressoes(P)
    if nome == "sebastiao":
        E8._so_bigode(P)
    _CACHE[nome] = P
    return P


if __name__ == "__main__":
    for n in ESPECS:
        P = carregar(n); print(n, P.nome, P.altura_H, P.altura_m)
