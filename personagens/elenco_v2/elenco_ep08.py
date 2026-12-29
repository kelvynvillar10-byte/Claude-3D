#!/usr/bin/env python3
"""EP08 "O clone do José": elenco adulto no estilo do elenco v2.1 (PROPOSTA, 03/12/2026).

Personagens originais do canal, para a narração do diretor:
- **José** (~32 anos, 1,76 m, 6,3 cabeças): cabelo curto social com risca, barba por fazer leve.
  - Em casa: camiseta verde-oliva "Modo Curioso", calça de moletom cinza e chinelo.
  - No trabalho: o uniforme da empresa (camiseta azul "Modo Curioso", calça social cinza-escura, sapato preto).
- **O clone**: IDÊNTICO ao José, como diz a narração. É a mesma especificação, trocando só o nome.
  - Na tela, quem é quem se lê pela roupa e pela história: o clone fica com o uniforme que o José entrega e, promovido, usa terno (patch "Modo Curioso").
- **A esposa** (~30 anos, 1,66 m, 6,1 cabeças): cabelo longo ondulado castanho-avermelhado, cílios, camiseta coral "Modo Curioso", jeans e tênis.
- **O chefe** (~55 anos, 1,82 m): cabelo grisalho curto, bigode grisalho, terno cinza com patch "Modo Curioso".

As proporções saem do vilão do elenco v2 (adulto, 6,6 H), escaladas para a altura de cada um. A cabeça tem o mesmo tamanho em H; o corpo é escalado.
Rosto, acabamento, músculos discretos, postura em "A" e luz são os do elenco v2.1 (`elenco.carregar`).
NENHUM rig aprovado é alterado: cada variante é uma cópia própria.

Uso:
    import elenco_ep08 as E8
    JO = E8.carregar("jose_casa"); CL = E8.carregar("clone_uniforme"); ES = E8.carregar("esposa"); CH = E8.carregar("chefe")
"""
import copy, json, sys
from pathlib import Path
import skia

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import elenco as EL           # noqa: E402
import rig_crianca as RC      # noqa: E402
RA = EL.RA

BASE = EL.ESPECS["vilao_v2e"]


def _proporcoes(T):
    """Proporções (H) de um adulto com T cabeças: cabeça igual à do vilão, corpo escalado."""
    pb = BASE["proporcoes_H"]; f = (T - 1.23) / (pb["topo_cabeca"] - 1.23)
    out = {}
    for k, v in pb.items():
        if k in ("largura_cabeca", "largura_ombros", "chao", "tornozelo"):
            out[k] = v
        elif k in ("topo_cabeca", "centro_cabeca", "linha_olhos", "queixo", "pescoco", "ombro", "ombro_braco"):
            out[k] = round(T - (pb["topo_cabeca"] - v), 3)
        else:
            out[k] = round(v * f, 3)
    ossos = {k: (round(v * f, 3) if k != "pe" else v) for k, v in BASE["ossos_H"].items()}
    return out, ossos


def _esp(nome, T, altura_m, paleta, larguras, **extra):
    prop, ossos = _proporcoes(T)
    e = {"nome": nome, "cilios": False, "queixo": 0.1, "calca": "jeans", "calcado": "tenis", "multiplicar_sombra": "#c4bfcf",
         "paleta": paleta, "proporcoes_H": prop, "ossos_H": ossos, "larguras_H": larguras, "altura_m": altura_m,
         "versao": "elenco v2.1 (EP08) — PROPOSTA"}
    e.update(extra)
    return e


PELE_JOSE = {"pele": "#f0b07a", "pele_s": "#d79361", "cabelo": "#3a2c27", "cabelo_s": "#261c19", "cabelo_b": "#5e4c45",
             "olho": "#3a2214", "pupila": "#170c06", "boca": "#7a3a2c", "boca_interna": "#2e100c", "barba": "#3a2c27"}
L_JOSE = {"perfil_frente": [0.3, 0.32, 0.28], "perfil_costas": [0.27, 0.26, 0.27], "estampa_y": 0.5, "gola": 0.15, "trapezio": [0.085, 0.22],
          "pescoco_largura": 0.15, "pescoco_baixo": 0.12, "ombro": 0.76, "cintura": 0.58, "barra": 0.58, "braco_x": 0.68, "coxa_x": 0.31,
          "quadril": 0.6, "braco": [0.33, 0.285], "antebraco": [0.3, 0.215], "coxa": [0.58, 0.47], "canela": [0.47, 0.36],
          "escala_mao": 1.45, "braco_ang": 3.0, "escala_pe": 1.2, "perna_ang": 1.6}
MB_JOSE = {"manga_r": 0.2, "barra": 0.29}

CASA = {"camisa": "#5f8a4c", "camisa_s": "#466a37", "gola": "#3a5a2c", "jeans": "#8d929c", "jeans_s": "#6f7480", "barra": "#9aa0aa",
        "tenis": "#2d3a52", "tenis_s": "#1f2a3d", "tenis_faixa": "#2d3a52", "sola": "#1a2233"}
UNIFORME = {"camisa": "#2f6db0", "camisa_s": "#22528a", "gola": "#1b406c", "jeans": "#3a3f4a", "jeans_s": "#2a2e37", "barra": "#3a3f4a",
            "tenis": "#1c1c22", "tenis_s": "#101014", "tenis_faixa": "#1c1c22", "sola": "#0c0c0f"}
TERNO = {"camisa": "#2a3550", "camisa_s": "#1c2540", "gola": "#141b30", "jeans": "#2a3045", "jeans_s": "#1d2132", "barra": "#2a3045",
         "tenis": "#1c1c22", "tenis_s": "#101014", "tenis_faixa": "#1c1c22", "sola": "#0c0c0f", "camisa_social": "#f4f2ee", "gravata": "#7a1f2b"}


def _jose(nome, roupa):
    pal = dict(PELE_JOSE)
    extra = dict(cabelo="social", barba_base=0.35, barba_alpha=0.22, crianca=True, manga_barra=dict(MB_JOSE),
                 descricao="adulto, ~32 anos, 1,76 m, cabelo curto social com risca, barba por fazer leve")
    if roupa == "casa":
        pal.update(CASA); extra.update(calca="moletom", calcado="chinelo")
    elif roupa == "uniforme":
        pal.update(UNIFORME); extra.update(calca="social")
    else:
        pal.update(TERNO); extra.update(calca="social", roupa="terno", manga_longa=True, crianca=False)
    return _esp(nome, 6.3, 1.76, pal, copy.deepcopy(L_JOSE), **extra)


ESPOSA_PAL = {"pele": "#f3bf93", "pele_s": "#dc9f72", "cabelo": "#5a2a1e", "cabelo_s": "#3b1a12", "cabelo_b": "#8a4a34",
              "olho": "#4a2a18", "pupila": "#1f1008", "boca": "#b0473f", "boca_interna": "#4a1410",
              "camisa": "#e0645a", "camisa_s": "#bf4a44", "gola": "#a63c37", "jeans": "#3f5f96", "jeans_s": "#2c4775", "barra": "#5878b0",
              "tenis": "#f6f4f0", "tenis_s": "#d9d4cc", "tenis_faixa": "#e0645a", "sola": "#c9c3b8"}
L_ESPOSA = {"perfil_frente": [0.3, 0.26, 0.29], "perfil_costas": [0.25, 0.22, 0.3], "estampa_y": 0.5, "gola": 0.13, "trapezio": [0.07, 0.18],
            "pescoco_largura": 0.125, "pescoco_baixo": 0.12, "ombro": 0.64, "cintura": 0.47, "barra": 0.56, "braco_x": 0.58, "coxa_x": 0.3,
            "quadril": 0.6, "braco": [0.27, 0.23], "antebraco": [0.245, 0.18], "coxa": [0.54, 0.43], "canela": [0.42, 0.31],
            "escala_mao": 1.3, "braco_ang": 3.0, "escala_pe": 1.1, "perna_ang": 1.2}

CHEFE_PAL = {"pele": "#e8a978", "pele_s": "#cc8c5c", "cabelo": "#a9a7a4", "cabelo_s": "#84827f", "cabelo_b": "#d6d4d0",
             "olho": "#3a2214", "pupila": "#170c06", "boca": "#7a3a2c", "boca_interna": "#2e100c", "barba": "#9c9a96",
             "camisa": "#55585f", "camisa_s": "#3e4047", "gola": "#2c2e33", "jeans": "#4a4c53", "jeans_s": "#35373c", "barra": "#4a4c53",
             "tenis": "#3a2418", "tenis_s": "#24160e", "tenis_faixa": "#3a2418", "sola": "#140c08", "camisa_social": "#f4f2ee", "gravata": "#2a5aa0"}
L_CHEFE = dict(L_JOSE, ombro=0.82, cintura=0.74, barra=0.72, quadril=0.66, braco_x=0.74, perfil_frente=[0.34, 0.42, 0.3],
               perfil_costas=[0.3, 0.3, 0.3])

ESPECS = {
    "jose_casa": _jose("José", "casa"),
    "jose_uniforme": _jose("José", "uniforme"),
    "clone_casa": _jose("Clone", "casa"),
    "clone_uniforme": _jose("Clone", "uniforme"),
    "clone_gerente": _jose("Clone", "terno"),
    "esposa": _esp("Esposa", 6.1, 1.66, ESPOSA_PAL, L_ESPOSA, cabelo="longo", cilios=True, queixo=0.05, crianca=True,
                   manga_barra={"manga_r": 0.165, "barra": 0.24},
                   descricao="adulta, ~30 anos, 1,66 m, cabelo longo ondulado castanho-avermelhado, camiseta coral, jeans, tênis"),
    "chefe": _esp("Chefe", 6.4, 1.82, CHEFE_PAL, L_CHEFE, cabelo="social_grisalho", roupa="terno", manga_longa=True, calca="social",
                  barba_base=1.0, barba_alpha=0.85, barba_forma="curta", queixo=0.14,
                  descricao="adulto, ~55 anos, 1,82 m, cabelo grisalho curto, bigode grisalho, terno cinza com patch 'Modo Curioso'"),
}
# o chefe só tem bigode (a barba curta do rig adulto é queixo + bigode; aqui fica só o bigode, ver _so_bigode)


# ====================================================================== cabelo social (José/clone) e grisalho (chefe)
def _cabelo_social(H, vista, hy, rw, entradas=0.0):
    """Curto, risca do lado esquerdo da tela, volume leve no topo caindo para a direita; nuca curta."""
    sh = {"frente": 0.0, "tres_quartos": 0.12, "perfil": 0.26, "costas": 0.0}[vista]
    e = entradas
    if vista == "frente":
        borda = [(-0.5, hy + 0.06), (-0.47, hy - 0.12), (-0.36, hy - 0.26 - e * 0.5), (-0.2, hy - 0.33 - e), (-0.1, hy - 0.3 - e),
                 (0.08, hy - 0.28), (0.26, hy - 0.25), (0.42, hy - 0.16), (0.49, hy - 0.02), (0.5, hy + 0.06)]
        cal = H.oval(0.01, hy - 0.06, rw * 1.07, 0.535)
        topete = H.oval(0.06, hy - 0.5, rw * 0.88, 0.13)
    elif vista == "tres_quartos":
        borda = [(-0.52, hy + 0.14), (-0.46, hy - 0.08), (-0.3, hy - 0.26), (-0.1, hy - 0.34 - e), (0.02, hy - 0.31 - e),
                 (0.2, hy - 0.27), (0.36, hy - 0.22), (0.46, hy - 0.12), (0.52, hy + 0.02)]
        cal = H.oval(-0.01, hy - 0.06, rw * 1.08, 0.535)
        topete = H.oval(0.12, hy - 0.5, rw * 0.82, 0.13)
    elif vista == "perfil":
        borda = [(-0.6, hy + 0.32), (-0.42, hy + 0.3), (-0.2, hy + 0.12), (-0.08, hy - 0.06), (0.1, hy - 0.2), (0.28, hy - 0.3 - e),
                 (0.42, hy - 0.26), (0.55, hy - 0.2)]
        cal = H.oval(-0.03, hy - 0.06, rw * 1.08, 0.54)
        topete = H.oval(0.14, hy - 0.5, rw * 0.7, 0.12)
    else:
        borda = [(-0.52, hy + 0.3), (-0.3, hy + 0.36), (0.0, hy + 0.38), (0.3, hy + 0.36), (0.52, hy + 0.3)]
        cal = H.oval(0.0, hy - 0.04, rw * 1.08, 0.55)
        topete = H.oval(0.0, hy - 0.5, rw * 0.85, 0.12)
    if vista == "costas":
        reg = skia.Path(); reg.addRect(skia.Rect.MakeLTRB(-1, hy + 0.36, 1, 3)); forma = skia.Op(cal, reg, skia.PathOp.kDifference_PathOp) or cal
        nuca = RA._fecha_cima(RA._suaviza(borda), borda); forma = RA._inter(cal, nuca)
    else:
        regiao = RA._fecha_cima(RA._suaviza(borda), borda)
        forma = RA._inter(cal, regiao)
    forma = RA._uniao(forma, RA._inter(topete, H.oval(sh * 0.3, hy - 0.08, rw * 1.1, 0.56)))
    return forma, sh


RC.CABELOS["social"] = _cabelo_social
RC.CABELOS["social_grisalho"] = lambda H, v, hy, rw: _cabelo_social(H, v, hy, rw, entradas=0.08)
RC.CABELOS["longo"] = lambda H, v, hy, rw: (RA._cabelo_jandira(H, v, hy, rw)[0], 0.0)

RA.ESPECS.update(ESPECS)
for _k in ESPECS:
    EL.NOMES.setdefault(_k, _k)


def _expressoes(P):
    """Expressões do EP08 (o olho branco arregalado continua só para susto/espanto: nenhuma destas usa)."""
    X = P.H._expr if hasattr(P.H, "_expr") else None
    if X is None:
        return
    P.H.EXPRESSOES.update({
        "furioso": X(palp_sup=0.3, sobr=(-0.1, 0.05, 0.0), boca="aberta", abertura=0.95, sorriso=-0.6, largura=1.2, dentes=True),
        "grito_feliz": X(palp_inf=0.35, palp_sup=0.08, sobr=(0.05, 0.05, 0.03), boca="sorriso_aberto", abertura=0.9, sorriso=1.0, largura=1.2, dentes=True),
        "apaixonada": X(palp_inf=0.4, palp_sup=0.35, sobr=(0.05, 0.03, 0.02), boca="sorriso_aberto", abertura=0.25, sorriso=0.9, largura=1.0),
        "sorriso": X(palp_inf=0.3, palp_sup=0.1, sobr=(0.03, 0.03, 0.02), boca="meio_sorriso", sorriso=0.9, assimetria=0.15),
        "destruido": X(palp_sup=0.45, olhar=(0.0, 0.45), sobr=(0.12, -0.06, 0.0), boca="ondulada", sorriso=-0.8, largura=0.9),
        "exausto": X(palp_sup=0.58, olhar=(0.0, 0.2), sobr=(0.04, -0.04, -0.01), boca="linha", sorriso=-0.3, largura=0.8, olheira=1.0),
        "determinado": X(palp_sup=0.35, sobr=(-0.06, 0.02, 0.0), boca="linha", sorriso=-0.15, largura=0.9),
        "falando": X(palp_sup=0.1, sobr=(0.03, 0.02, 0.01), boca="aberta", abertura=0.4, sorriso=0.2, largura=1.0),
        "desespero": X(palp_sup=0.05, sobr=(0.13, -0.05, 0.0), boca="aberta", abertura=0.7, sorriso=-0.7, largura=1.1, dentes=True),
    })


def _so_bigode(P):
    """Chefe: no rosto do estilo das referências, a barba curta vira só um bigode grisalho."""
    H = P.H; _cab = H.desenhar_cabeca

    def desenhar_cabeca(c, vista, e, ll):
        _cab(c, vista, e, ll)
        if vista == "costas":
            return
        hy = -0.58; sh = {"frente": 0.0, "tres_quartos": 0.12, "perfil": 0.26}[vista]
        bx = {"frente": 0.0, "tres_quartos": sh * 1.05, "perfil": 0.46 * 0.7}[vista]; w = 0.12 if vista != "perfil" else 0.06
        b = skia.Path(); b.moveTo(bx - w, hy + 0.255); b.quadTo(bx - w * 0.5, hy + 0.19, bx, hy + 0.205); b.quadTo(bx + w * 0.5, hy + 0.19, bx + w, hy + 0.255)
        b.quadTo(bx, hy + 0.235, bx - w, hy + 0.255); b.close()
        pt = skia.Paint(AntiAlias=True, Color=H.C.get("barba", H.C["cabelo"])); c.drawPath(b, pt)
    H.desenhar_cabeca = desenhar_cabeca


_CACHE = {}


def carregar(nome):
    if nome in _CACHE:
        return _CACHE[nome]
    P = EL.carregar(nome)
    if ESPECS[nome].get("roupa") != "terno":
        pass
    _expressoes(P)
    if nome == "chefe":
        _so_bigode(P)
    _CACHE[nome] = P
    return P


if __name__ == "__main__":
    for n in ESPECS:
        P = carregar(n); print(n, P.nome, P.altura_H, P.altura_m)
