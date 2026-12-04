#!/usr/bin/env python3
"""EP09 "E se você acordasse sabendo quantos dias ainda tem de vida?": elenco adulto no estilo do elenco v2.1 (PROPOSTA, 03/12/2026).

Personagens originais do canal, para a narração do diretor:
- **Lucas** (~26 anos, 1,75 m, 6,3 cabeças): cabelo curto escuro com topete, sem barba; camiseta mostarda "Modo Curioso",
  jeans e tênis. De pijama (camiseta cinza-azulada "Modo Curioso" e calça de moletom) nas cenas em casa de manhã.
- **O senhor** (~75 anos, 1,68 m, 6,0 cabeças): calvo no alto, cabelo branco nas laterais, bigode branco; camisa bege
  "Modo Curioso" e calça social marrom. Ombros um pouco caídos (a idade), rosto sorridente.
- **A mãe** (~52 anos, 1,63 m): cabelo longo castanho-escuro com fios grisalhos; camiseta lilás "Modo Curioso".
- **O pai** (~55 anos, 1,78 m): cabelo curto grisalho com entradas, sem bigode; camiseta azul-petróleo "Modo Curioso".

As proporções saem do vilão do elenco v2 (via `elenco_ep08._proporcoes`). NENHUM rig aprovado é alterado.

Uso:
    import elenco_ep09 as E9
    LU = E9.carregar("lucas"); SE = E9.carregar("senhor"); MA = E9.carregar("mae"); PA = E9.carregar("pai")
"""
import copy, sys
from pathlib import Path
import skia

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import elenco as EL           # noqa: E402
import rig_crianca as RC      # noqa: E402
import elenco_ep08 as E8      # noqa: E402  (registra os cabelos "social", "social_grisalho", "longo")
RA = EL.RA

_esp = E8._esp

PELE_LUCAS = {"pele": "#e2a274", "pele_s": "#c4835a", "cabelo": "#1f1715", "cabelo_s": "#120c0b", "cabelo_b": "#3e302c",
              "olho": "#2e1a10", "pupila": "#120904", "boca": "#7a3a2c", "boca_interna": "#2e100c", "barba": "#1f1715"}
RUA_LUCAS = {"camisa": "#e0a83a", "camisa_s": "#bf8a26", "gola": "#a1731c", "jeans": "#3f5f96", "jeans_s": "#2c4775", "barra": "#5878b0",
             "tenis": "#f2efe8", "tenis_s": "#d4cfc5", "tenis_faixa": "#c8492f", "sola": "#c9c3b8"}
PIJAMA = {"camisa": "#8fa3b8", "camisa_s": "#71859b", "gola": "#5d7086", "jeans": "#5b6474", "jeans_s": "#454d5b", "barra": "#6a7384",
          "tenis": "#3a4458", "tenis_s": "#2a3242", "tenis_faixa": "#3a4458", "sola": "#222a38"}
L_LUCAS = dict(E8.L_JOSE)

SENHOR_PAL = {"pele": "#e6ab82", "pele_s": "#c98d66", "cabelo": "#e9e6e1", "cabelo_s": "#c5c1ba", "cabelo_b": "#ffffff",
              "olho": "#3a2214", "pupila": "#170c06", "boca": "#8a4636", "boca_interna": "#2e100c", "barba": "#efece7",
              "camisa": "#d8c49a", "camisa_s": "#b9a57c", "gola": "#a08d66", "jeans": "#6a4e3a", "jeans_s": "#503a2a", "barra": "#6a4e3a",
              "tenis": "#3a2418", "tenis_s": "#24160e", "tenis_faixa": "#3a2418", "sola": "#140c08"}
L_SENHOR = dict(E8.L_JOSE, ombro=0.7, cintura=0.66, barra=0.64, quadril=0.6, braco_x=0.64, perfil_frente=[0.3, 0.38, 0.28],
                perfil_costas=[0.31, 0.27, 0.27], braco=[0.29, 0.25], antebraco=[0.27, 0.2], coxa=[0.5, 0.41], canela=[0.42, 0.33])

MAE_PAL = {"pele": "#f0b88c", "pele_s": "#d59a6c", "cabelo": "#3b2620", "cabelo_s": "#261813", "cabelo_b": "#8a7a74",
           "olho": "#3a2214", "pupila": "#170c06", "boca": "#a8483e", "boca_interna": "#4a1410",
           "camisa": "#9a7cc4", "camisa_s": "#7c5fa6", "gola": "#654c8a", "jeans": "#3d4a66", "jeans_s": "#2b354b", "barra": "#4f5d7c",
           "tenis": "#f6f4f0", "tenis_s": "#d9d4cc", "tenis_faixa": "#9a7cc4", "sola": "#c9c3b8"}
PAI_PAL = {"pele": "#d9996c", "pele_s": "#bb7b50", "cabelo": "#6e6a66", "cabelo_s": "#4e4a47", "cabelo_b": "#a3a09c",
           "olho": "#3a2214", "pupila": "#170c06", "boca": "#7a3a2c", "boca_interna": "#2e100c", "barba": "#6e6a66",
           "camisa": "#2f7f86", "camisa_s": "#226369", "gola": "#1a4d52", "jeans": "#4a4f5a", "jeans_s": "#363a43", "barra": "#4a4f5a",
           "tenis": "#3a2418", "tenis_s": "#24160e", "tenis_faixa": "#3a2418", "sola": "#140c08"}
L_PAI = dict(E8.L_JOSE, ombro=0.8, cintura=0.7, barra=0.68, quadril=0.64, braco_x=0.72, perfil_frente=[0.32, 0.4, 0.29])


def _lucas(nome, roupa):
    pal = dict(PELE_LUCAS); pal.update(RUA_LUCAS if roupa == "rua" else PIJAMA)
    extra = dict(cabelo="topete", crianca=True, manga_barra=dict(E8.MB_JOSE),
                 descricao="adulto, ~26 anos, 1,75 m, cabelo curto escuro com topete, sem barba")
    if roupa == "pijama":
        extra.update(calca="moletom", calcado="chinelo")
    return _esp(nome, 6.3, 1.75, pal, copy.deepcopy(L_LUCAS), **extra)


ESPECS = {
    "lucas": _lucas("Lucas", "rua"),
    "lucas_pijama": _lucas("Lucas", "pijama"),
    "senhor": _esp("Senhor", 6.0, 1.68, SENHOR_PAL, L_SENHOR, cabelo="calvo", calca="social", crianca=True, queixo=0.12,
                   manga_barra=dict(E8.MB_JOSE),
                   descricao="idoso, ~75 anos, 1,68 m, calvo no alto, cabelo e bigode brancos, camisa bege, calça marrom"),
    "mae": _esp("Mãe", 6.0, 1.63, MAE_PAL, copy.deepcopy(E8.L_ESPOSA), cabelo="longo", cilios=True, queixo=0.06, crianca=True,
                manga_barra={"manga_r": 0.165, "barra": 0.24},
                descricao="adulta, ~52 anos, 1,63 m, cabelo longo castanho-escuro com fios grisalhos, camiseta lilás"),
    "pai": _esp("Pai", 6.3, 1.78, PAI_PAL, L_PAI, cabelo="social_grisalho", calca="social", crianca=True, queixo=0.14,
                manga_barra=dict(E8.MB_JOSE),
                descricao="adulto, ~55 anos, 1,78 m, cabelo curto grisalho com entradas, camiseta azul-petróleo"),
}


# ====================================================================== cabelos novos
def _cabelo_topete(H, vista, hy, rw):
    """O social do José com mais volume no topo (topete para a frente) e sem risca marcada."""
    forma, sh = E8._cabelo_social(H, vista, hy, rw)
    dx = {"frente": 0.04, "tres_quartos": 0.12, "perfil": 0.2, "costas": 0.0}[vista]
    top = H.oval(dx, hy - 0.52, rw * (0.8 if vista != "perfil" else 0.62), 0.16)
    lim = H.oval(sh * 0.3, hy - 0.1, rw * 1.14, 0.6)
    return RA._uniao(forma, RA._inter(top, lim)), sh


def _cabelo_calvo(H, vista, hy, rw):
    """Calvo no alto: tufos brancos rentes à cabeça nas têmporas e uma faixa na nuca; o topo fica de pele."""
    cal = H.oval(0.0, hy - 0.05, rw * 1.05, 0.53)
    if vista == "frente":
        f = RA._uniao(H.oval(-0.47, hy - 0.1, 0.075, 0.15), H.oval(0.47, hy - 0.1, 0.075, 0.15))
    elif vista == "tres_quartos":
        f = RA._uniao(H.oval(-0.46, hy - 0.06, 0.11, 0.17), H.oval(0.48, hy - 0.1, 0.05, 0.12))
    elif vista == "perfil":
        f = H.oval(-0.38, hy - 0.04, 0.2, 0.2)
    else:
        f = H.oval(0.0, hy + 0.08, rw * 1.05, 0.2)
    r = RA._inter(f, cal)
    return (r if r is not None else f), {"frente": 0.0, "tres_quartos": 0.12, "perfil": 0.26, "costas": 0.0}[vista]


RC.CABELOS["topete"] = _cabelo_topete
RC.CABELOS["calvo"] = _cabelo_calvo

RA.ESPECS.update(ESPECS)
for _k in ESPECS:
    EL.NOMES.setdefault(_k, _k)


def _expressoes(P):
    E8._expressoes(P)
    X = P.H._expr if hasattr(P.H, "_expr") else None
    if X is None:
        return
    P.H.EXPRESSOES.update({
        "sereno": X(palp_inf=0.35, palp_sup=0.28, sobr=(0.04, 0.02, 0.01), boca="meio_sorriso", sorriso=0.75, assimetria=0.05),
        "preocupado": X(palp_sup=0.2, olhar=(0.0, 0.15), sobr=(0.14, -0.04, 0.0), boca="linha", sorriso=-0.45, largura=0.85),
        "aflito": X(palp_sup=0.12, sobr=(0.15, -0.05, 0.0), boca="aberta", abertura=0.35, sorriso=-0.6, largura=0.9),
        "emocionado": X(palp_inf=0.4, palp_sup=0.32, sobr=(0.12, -0.03, 0.0), boca="meio_sorriso", sorriso=0.6, assimetria=0.1),
        "pensativo2": X(palp_sup=0.3, olhar=(0.4, -0.2), sobr=(0.06, -0.02, 0.0), boca="linha", sorriso=-0.1, largura=0.8),
    })


def _bigode_branco(P):
    """O senhor: bigode branco (mesmo traçado do bigode do chefe do EP08)."""
    E8._so_bigode(P)


_CACHE = {}


def carregar(nome):
    if nome in _CACHE:
        return _CACHE[nome]
    P = EL.carregar(nome)
    _expressoes(P)
    if nome == "senhor":
        _bigode_branco(P)
    _CACHE[nome] = P
    return P


if __name__ == "__main__":
    for n in ESPECS:
        P = carregar(n); print(n, P.nome, P.altura_H, P.altura_m)
