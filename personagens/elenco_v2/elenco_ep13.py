#!/usr/bin/env python3
"""EP13 "sem água": protagonista novo para o "tu" do episódio (PROPOSTA, 18/12/2026, pedido do diretor:
"Fazer com outro personagem principal"). Duas opções para o diretor escolher, no padrão aprovado dos próximos
episódios (elenco v2.1, rosto v24 chamativo, acabamento HD, mãos naturais):

- **Bia** (~18 anos, 1,64 m, 6,1 cabeças): pele morena, cabelo castanho-escuro preso num rabo de cavalo alto (cabelo
  novo "rabo_alto"), camiseta azul-água "Modo Curioso" (o azul conversa com o tema e salta na luz seca do episódio),
  calça preta, tênis de cano alto branco com detalhe azul e a seta.
- **Caio** (~17 anos, 1,73 m, 6,2 cabeças): pele clara, cabelo castanho ondulado com a franja caindo na testa (cabelo
  novo "ondulado"), camiseta verde-garrafa "Modo Curioso", jeans, tênis de skate preto com detalhe amarelo e o hexágono.

Personagens originais do canal; nenhum rig aprovado é alterado (cópias via `elenco.carregar`, como no EP08–EP12).
Uso:
    import elenco_ep13 as E13
    BIA = E13.carregar("bia"); CAIO = E13.carregar("caio")
"""
import copy, sys
from pathlib import Path
import skia

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import elenco as EL           # noqa: E402
import elenco_ep08 as E8      # noqa: E402
import elenco_ep09 as E9      # noqa: E402  (registra "topete" e "calvo" e as expressões novas)
RA = EL.RA
RC = E8.RC
_esp = E8._esp
_SH = {"frente": 0.0, "tres_quartos": 0.12, "perfil": 0.26, "costas": 0.0}

BIA_PAL = {"pele": "#d99a6c", "pele_s": "#bb7c4e", "cabelo": "#2e1d16", "cabelo_s": "#1b110c", "cabelo_b": "#5a3c2e",
           "olho": "#3a2214", "pupila": "#140a05", "boca": "#8a3f35", "boca_interna": "#2e100c", "barba": "#2e1d16",
           "camisa": "#2b7bbf", "camisa_s": "#1f5f96", "gola": "#174a78", "jeans": "#2c2f38", "jeans_s": "#1d1f26", "barra": "#3a3e49",
           "tenis": "#f3efe6", "tenis_s": "#d6d0c4", "tenis_faixa": "#2b7bbf", "sola": "#f6f3ec"}
CAIO_PAL = {"pele": "#f0b07a", "pele_s": "#d79361", "cabelo": "#5b3a26", "cabelo_s": "#3d2516", "cabelo_b": "#8a6247",
            "olho": "#3a2214", "pupila": "#170c06", "boca": "#7a3a2c", "boca_interna": "#2e100c", "barba": "#5b3a26",
            "camisa": "#2f7a55", "camisa_s": "#225c40", "gola": "#184630", "jeans": "#3b5a86", "jeans_s": "#2a4266", "barra": "#557aa8",
            "tenis": "#2b2d36", "tenis_s": "#191a20", "tenis_faixa": "#e8b13a", "sola": "#f3efe6"}


# ====================================================================== cabelo "rabo_alto" (Bia)
def _cr(p, pts):
    """Acrescenta ao caminho uma curva suave (Catmull-Rom → Bézier) pelos pontos (o 1º já é o ponto atual)."""
    for i in range(len(pts) - 1):
        p0 = pts[max(i - 1, 0)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(i + 2, len(pts) - 1)]
        p.cubicTo(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6,
                  p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, *p2)


def _mecha(pts_meio, larg):
    """Faixa suave ao longo de uma linha (rabo de cavalo): largura por ponto, ponta arredondada."""
    esq, dir_ = [], []
    for i, (x, y) in enumerate(pts_meio):
        a = pts_meio[max(i - 1, 0)]; b = pts_meio[min(i + 1, len(pts_meio) - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; n = (dx * dx + dy * dy) ** 0.5 or 1.0
        nx, ny = -dy / n, dx / n; w = larg[i] / 2
        esq.append((x + nx * w, y + ny * w)); dir_.append((x - nx * w, y - ny * w))
    p = skia.Path(); p.moveTo(*esq[0]); _cr(p, esq)
    f, g = pts_meio[-1], pts_meio[-2]
    p.quadTo(f[0] + (f[0] - g[0]) * 0.5, f[1] + (f[1] - g[1]) * 0.5, *dir_[-1])
    _cr(p, list(reversed(dir_))); p.close()
    return p


def _cabelo_rabo_alto(H, vista, hy, rw):
    """Puxado para trás, testa à mostra com uma risca leve; rabo de cavalo alto que cai atrás da cabeça."""
    sh = _SH[vista]
    if vista == "frente":
        borda = [(-0.52, hy + 0.08), (-0.48, hy - 0.1), (-0.38, hy - 0.24), (-0.2, hy - 0.31), (-0.06, hy - 0.33),
                 (0.06, hy - 0.31), (0.24, hy - 0.3), (0.39, hy - 0.23), (0.48, hy - 0.1), (0.52, hy + 0.08)]
        cal = H.oval(0.0, hy - 0.05, rw * 1.05, 0.535)
        rabo = H.oval(0.0, hy - 0.59, 0.15, 0.075)   # a base do rabo aparece por cima da cabeça
    elif vista == "tres_quartos":
        borda = [(-0.54, hy + 0.12), (-0.47, hy - 0.06), (-0.32, hy - 0.24), (-0.1, hy - 0.33), (0.1, hy - 0.31),
                 (0.3, hy - 0.26), (0.44, hy - 0.16), (0.52, hy - 0.02)]
        cal = H.oval(-0.02, hy - 0.05, rw * 1.06, 0.535)
        rabo = _mecha([(-0.36, hy - 0.42), (-0.52, hy - 0.4), (-0.62, hy - 0.22), (-0.64, hy + 0.04), (-0.6, hy + 0.3)],
                      [0.2, 0.2, 0.17, 0.13, 0.07])
    elif vista == "perfil":
        borda = [(-0.5, hy + 0.3), (-0.34, hy + 0.24), (-0.18, hy + 0.1), (-0.08, hy - 0.08), (0.12, hy - 0.24),
                 (0.3, hy - 0.32), (0.44, hy - 0.28), (0.56, hy - 0.22)]
        cal = H.oval(-0.03, hy - 0.06, rw * 1.08, 0.54)
        rabo = _mecha([(-0.36, hy - 0.4), (-0.56, hy - 0.42), (-0.72, hy - 0.26), (-0.76, hy + 0.02), (-0.7, hy + 0.32),
                       (-0.62, hy + 0.5)], [0.22, 0.22, 0.2, 0.16, 0.11, 0.06])
    else:
        borda = [(-0.52, hy + 0.28), (-0.3, hy + 0.32), (0.0, hy + 0.33), (0.3, hy + 0.32), (0.52, hy + 0.28)]
        cal = H.oval(0.0, hy - 0.04, rw * 1.06, 0.55)
        rabo = _mecha([(0.0, hy - 0.42), (0.03, hy - 0.16), (0.05, hy + 0.16), (0.04, hy + 0.46), (0.0, hy + 0.7)],
                      [0.3, 0.3, 0.26, 0.18, 0.08])
    regiao = RA._fecha_cima(RA._suaviza(borda), borda)
    forma = RA._inter(cal, regiao)
    return RA._uniao(forma, rabo), sh


# ====================================================================== cabelo "ondulado" (Caio)
def _cabelo_ondulado(H, vista, hy, rw):
    """Castanho ondulado, volume no alto com ondas no contorno e a franja caindo na testa em mechas."""
    sh = _SH[vista]
    if vista == "frente":
        borda = [(-0.52, hy + 0.08), (-0.48, hy - 0.1), (-0.4, hy - 0.17), (-0.3, hy - 0.11), (-0.18, hy - 0.2), (-0.06, hy - 0.12),
                 (0.06, hy - 0.21), (0.19, hy - 0.13), (0.31, hy - 0.22), (0.42, hy - 0.15), (0.49, hy - 0.02), (0.52, hy + 0.08)]
        cal = H.oval(0.01, hy - 0.07, rw * 1.08, 0.55)
        ondas = [(-0.44, hy - 0.42, 0.13), (-0.24, hy - 0.56, 0.14), (0.0, hy - 0.6, 0.15), (0.24, hy - 0.56, 0.14), (0.44, hy - 0.42, 0.12)]
    elif vista == "tres_quartos":
        borda = [(-0.54, hy + 0.14), (-0.48, hy - 0.06), (-0.36, hy - 0.16), (-0.24, hy - 0.1), (-0.1, hy - 0.2), (0.04, hy - 0.12),
                 (0.17, hy - 0.22), (0.3, hy - 0.14), (0.42, hy - 0.2), (0.5, hy - 0.06), (0.54, hy + 0.04)]
        cal = H.oval(-0.01, hy - 0.07, rw * 1.09, 0.55)
        ondas = [(-0.46, hy - 0.4, 0.13), (-0.26, hy - 0.56, 0.14), (0.0, hy - 0.61, 0.15), (0.24, hy - 0.55, 0.13), (0.43, hy - 0.4, 0.11)]
    elif vista == "perfil":
        borda = [(-0.6, hy + 0.34), (-0.42, hy + 0.3), (-0.2, hy + 0.1), (-0.08, hy - 0.08), (0.1, hy - 0.16), (0.22, hy - 0.1),
                 (0.34, hy - 0.2), (0.46, hy - 0.12), (0.6, hy - 0.16)]
        cal = H.oval(-0.03, hy - 0.07, rw * 1.1, 0.555)
        ondas = [(-0.48, hy - 0.3, 0.14), (-0.3, hy - 0.52, 0.15), (-0.04, hy - 0.6, 0.15), (0.22, hy - 0.56, 0.14), (0.42, hy - 0.42, 0.11)]
    else:
        borda = [(-0.54, hy + 0.26), (-0.36, hy + 0.33), (-0.18, hy + 0.3), (0.0, hy + 0.35), (0.18, hy + 0.3),
                 (0.36, hy + 0.33), (0.54, hy + 0.26)]
        cal = H.oval(0.0, hy - 0.05, rw * 1.09, 0.56)
        ondas = [(-0.46, hy - 0.4, 0.13), (-0.24, hy - 0.55, 0.14), (0.0, hy - 0.6, 0.15), (0.24, hy - 0.55, 0.14), (0.46, hy - 0.4, 0.13)]
    regiao = RA._fecha_cima(RA._suaviza(borda), borda)
    forma = RA._inter(cal, regiao)
    lim = H.oval(sh * 0.3, hy - 0.08, rw * 1.1, 0.585)          # volume baixo: nada de pontas espetadas
    for x, y, r in ondas:
        forma = RA._uniao(forma, RA._inter(H.oval(x + sh * 0.2, y + 0.05, r * 0.95, r * 0.7), lim))
    return forma, sh


RC.CABELOS["rabo_alto"] = _cabelo_rabo_alto
RC.CABELOS["ondulado"] = _cabelo_ondulado

ESPECS = {
    "bia": _esp("Bia", 6.1, 1.64, BIA_PAL, copy.deepcopy(E8.L_ESPOSA), cabelo="rabo_alto", cilios=True, queixo=0.05, crianca=True,
                manga_barra={"manga_r": 0.165, "barra": 0.24},
                tenis_modelo=("cano_alto", "#f3efe6", "#d6d0c4", "#2b7bbf", "#f6f3ec", "seta"),
                calca="jeans", descricao="~18 anos, 1,64 m, rabo de cavalo alto castanho-escuro, camiseta azul-água, calça preta"),
    "caio": _esp("Caio", 6.2, 1.73, CAIO_PAL, copy.deepcopy(E8.L_JOSE), cabelo="ondulado", crianca=True, queixo=0.09,
                 manga_barra=dict(E8.MB_JOSE),
                 tenis_modelo=("skate", "#2b2d36", "#191a20", "#e8b13a", "#f3efe6", "hexagono"),
                 descricao="~17 anos, 1,73 m, cabelo castanho ondulado com franja, camiseta verde-garrafa, jeans"),
}
for _k, _e in ESPECS.items():
    _e["versao"] = "elenco v2.1 (EP13) — PROPOSTA"
RA.ESPECS.update(ESPECS)
for _k in ESPECS:
    EL.NOMES.setdefault(_k, _k)
