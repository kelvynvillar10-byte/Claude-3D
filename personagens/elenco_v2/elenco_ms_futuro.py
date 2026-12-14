#!/usr/bin/env python3
"""Minissérie "E se Matheus pudesse ver o futuro de qualquer pessoa?" (4 episódios): elenco no padrão aprovado em
09/12/2026 (elenco v2.1 + rosto v24 chamativo + acabamento HD + camiseta comprida + tênis próprio). PROPOSTA, 09/12/2026.

Personagens originais do canal (nenhum rig aprovado é alterado; cada um é uma especificação nova):
- **Matheus** (~17 anos, 1,70 m, 6,1 cabeças): pele morena clara, cabelo castanho-escuro com topete; camiseta vinho
  "Modo Curioso", jeans escuro, tênis cano alto preto com o raio amarelo. **Apetrechos (pedido do diretor):** relógio de
  pulso no braço esquerdo (pulseira preta, mostrador azul-petróleo que ACENDE durante as visões: o fio visual da série) e
  pulseira de cordão vermelho trançado no direito. Desenho nosso, sem copiar acessório de outro criador.
- **O homem** (Rui, ~38 anos, 1,80 m, 6,3 cabeças; o nome não é dito na narração do EP1): cabelo curto preto, barba rala;
  camiseta cinza-azulada "Modo Curioso", calça cáqui, tênis robusto. É o homem do esbarrão, da corrida e do banco; volta
  nos episódios seguintes, então o visual fica fixo.
- **A mulher da notícia** (~30 anos, 1,65 m): cabelo longo castanho, camiseta amarela-mostarda "Modo Curioso".
- **O criminoso** (~35 anos, 1,82 m): roupa toda escura (camiseta grafite, calça preta, tênis preto), **boné preto e
  balaclava preta** (pedido do diretor, 09/12/2026): só os olhos e o começo das sobrancelhas aparecem pela abertura. Boné
  liso, sem logotipo. O rosto nunca aparece, o que guarda a identidade para os próximos episódios.

Uso:
    import elenco_ms_futuro as MS
    MT = MS.carregar("matheus"); HO = MS.carregar("homem"); MU = MS.carregar("mulher"); CR = MS.carregar("criminoso")
    MS.relogio_aceso(0.0..1.0)      # brilho do mostrador (visão)
"""
import copy, math, sys
from pathlib import Path

import skia

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import elenco as EL           # noqa: E402
import elenco_ep08 as E8      # noqa: E402
import elenco_ep09 as E9      # noqa: E402  (registra "topete" e "calvo" e as expressões novas)
import acabamento_hd as HD    # noqa: E402
RA = EL.RA
_esp = E8._esp

MATHEUS_PAL = {"pele": "#c98a5e", "pele_s": "#a96c44", "cabelo": "#2a1a14", "cabelo_s": "#170e0a", "cabelo_b": "#4d342a",
               "olho": "#3a2214", "pupila": "#140a05", "boca": "#7a3a2c", "boca_interna": "#2a0e0a", "barba": "#2a1a14",
               "camisa": "#9c3a3f", "camisa_s": "#7a2a30", "gola": "#5e1f24", "jeans": "#33425f", "jeans_s": "#232f47", "barra": "#4a5b7d",
               "tenis": "#1f2024", "tenis_s": "#131417", "tenis_faixa": "#f2c230", "sola": "#ece8df"}
HOMEM_PAL = {"pele": "#b8774f", "pele_s": "#985a35", "cabelo": "#16100d", "cabelo_s": "#0b0807", "cabelo_b": "#3a2b25",
             "olho": "#2a170d", "pupila": "#100703", "boca": "#6e3427", "boca_interna": "#2a0e0a", "barba": "#16100d",
             "camisa": "#5d7184", "camisa_s": "#475868", "gola": "#36434f", "jeans": "#a08a68", "jeans_s": "#806c4f", "barra": "#a08a68",
             "tenis": "#6b5a48", "tenis_s": "#4e4134", "tenis_faixa": "#6b5a48", "sola": "#2a241e"}
MULHER_PAL = {"pele": "#f0b98c", "pele_s": "#d89a6b", "cabelo": "#4a2a1c", "cabelo_s": "#2f1a11", "cabelo_b": "#7a4a34",
              "olho": "#3a2214", "pupila": "#170c06", "boca": "#a14a45", "boca_interna": "#3a1210",
              "camisa": "#e0b23a", "camisa_s": "#bb8f24", "gola": "#946f18", "jeans": "#41608f", "jeans_s": "#2e486f", "barra": "#5a78a8",
              "tenis": "#f6f4f0", "tenis_s": "#d9d4ca", "tenis_faixa": "#e0b23a", "sola": "#ece8df"}
CRIM_PAL = {"pele": "#c88a62", "pele_s": "#a46a45", "cabelo": "#121212", "cabelo_s": "#080808", "cabelo_b": "#2a2a2a",
            "olho": "#2a170d", "pupila": "#100703", "boca": "#6e3427", "boca_interna": "#2a0e0a", "barba": "#121212",
            "camisa": "#2b2e35", "camisa_s": "#1d1f25", "gola": "#15171b", "jeans": "#1c1d22", "jeans_s": "#121317", "barra": "#1c1d22",
            "tenis": "#1a1a1d", "tenis_s": "#0f0f11", "tenis_faixa": "#1a1a1d", "sola": "#2a2a2e"}

L_MATHEUS = dict(E8.L_JOSE)
L_HOMEM = dict(E8.L_JOSE, ombro=0.8, cintura=0.66, barra=0.64, quadril=0.62, braco_x=0.72, perfil_frente=[0.32, 0.38, 0.29])
L_CRIM = dict(E8.L_JOSE, ombro=0.82, cintura=0.68, barra=0.66, quadril=0.63, braco_x=0.73, perfil_frente=[0.32, 0.4, 0.29])

ESPECS = {
    "matheus": _esp("Matheus", 6.1, 1.70, MATHEUS_PAL, copy.deepcopy(L_MATHEUS), cabelo="topete", crianca=True, queixo=0.08,
                    manga_barra=dict(E8.MB_JOSE), apetrechos=("relogio", "pulseira"),
                    tenis_modelo=("cano_alto", "#1f2024", "#131417", "#f2c230", "#ece8df", "raio"),
                    descricao="~17 anos, 1,70 m, topete castanho-escuro, camiseta vinho, relógio e pulseira de cordão"),
    "homem": _esp("Homem", 6.3, 1.80, HOMEM_PAL, copy.deepcopy(L_HOMEM), cabelo="social", crianca=True, queixo=0.13,
                  manga_barra=dict(E8.MB_JOSE), tenis_modelo=("robusto", "#6b5a48", "#4e4134", "#c9a56a", "#2a241e", "hexagono"),
                  descricao="~38 anos, 1,80 m, cabelo curto, barba rala, camiseta cinza-azulada, calça cáqui"),
    "mulher": _esp("Mulher", 6.1, 1.65, MULHER_PAL, copy.deepcopy(E8.L_ESPOSA), cabelo="longo", cilios=True, queixo=0.05, crianca=True,
                   manga_barra=dict(E8.MB_JOSE), tenis_modelo=("corrida", "#f6f4f0", "#d9d4ca", "#e0b23a", "#ece8df", "seta"),
                   descricao="~30 anos, 1,65 m, cabelo longo castanho, camiseta mostarda"),
    "criminoso": _esp("Criminoso", 6.4, 1.82, CRIM_PAL, copy.deepcopy(L_CRIM), cabelo="calvo", crianca=True, queixo=0.14,
                      manga_barra=dict(E8.MB_JOSE), tenis_modelo=("skate", "#1a1a1d", "#0f0f11", "#2a2a2e", "#2a2a2e", "seta"),
                      apetrechos=("balaclava", "bone"),
                      descricao="~35 anos, 1,82 m, roupa toda escura, boné preto e balaclava preta (só os olhos à mostra)"),
}
# ---------------------------------------------------------------------------------------------- EP2 (PROPOSTA, 11/12/2026)
# Rafael, o melhor amigo do Matheus (cabelo crespo alto preto; volta nos EPs 3 e 4: visual fixo), e os figurantes que têm papel no EP2.
RAFAEL_PAL = {"pele": "#7c4a2d", "pele_s": "#5f3620", "cabelo": "#120c0a", "cabelo_s": "#080505", "cabelo_b": "#33241e",
              "olho": "#24140b", "pupila": "#0c0603", "boca": "#5a2a22", "boca_interna": "#240b08", "barba": "#120c0a",
              "camisa": "#2f7f86", "camisa_s": "#226167", "gola": "#18494e", "jeans": "#5c6650", "jeans_s": "#454d3c", "barra": "#6a7560",
              "tenis": "#f2f0ea", "tenis_s": "#d4d0c6", "tenis_faixa": "#2f7f86", "sola": "#2a2a2e"}
APRESSADO_PAL = {"pele": "#e8a878", "pele_s": "#cc8a5a", "cabelo": "#3b2a22", "cabelo_s": "#261a14", "cabelo_b": "#5c463b",
                 "olho": "#3a2214", "pupila": "#140a05", "boca": "#8a4235", "boca_interna": "#2a0e0a", "barba": "#3b2a22",
                 "camisa": "#8fb3d6", "camisa_s": "#6f93b6", "gola": "#5a7c9e", "jeans": "#3a3f4a", "jeans_s": "#2a2e37", "barra": "#3a3f4a",
                 "tenis": "#2a1e18", "tenis_s": "#1a120e", "tenis_faixa": "#2a1e18", "sola": "#141010"}
NAMORADA_PAL = {"pele": "#a8693f", "pele_s": "#8a5130", "cabelo": "#1a1210", "cabelo_s": "#0e0a08", "cabelo_b": "#3a2a24",
                "olho": "#2a170d", "pupila": "#100703", "boca": "#8e3c3a", "boca_interna": "#300e0c",
                "camisa": "#e0745e", "camisa_s": "#bd5a46", "gola": "#9a4434", "jeans": "#2f3f66", "jeans_s": "#212d4c", "barra": "#43588a",
                "tenis": "#f6f4f0", "tenis_s": "#d9d4ca", "tenis_faixa": "#e0745e", "sola": "#ece8df"}
VIGIA_PAL = {"pele": "#8a5536", "pele_s": "#6c3f25", "cabelo": "#1a1210", "cabelo_s": "#0e0907", "cabelo_b": "#3a2a24",
             "olho": "#2a170d", "pupila": "#100703", "boca": "#6e3427", "boca_interna": "#2a0e0a", "barba": "#1a1210",
             "camisa": "#26324a", "camisa_s": "#1a2336", "gola": "#121a29", "jeans": "#1f2433", "jeans_s": "#151925", "barra": "#1f2433",
             "tenis": "#151517", "tenis_s": "#0c0c0e", "tenis_faixa": "#151517", "sola": "#222226"}
NAMORADO_PAL = {"pele": "#d9a074", "pele_s": "#bb8156", "cabelo": "#5a3a24", "cabelo_s": "#3c2616", "cabelo_b": "#80583c",
                "olho": "#3a2214", "pupila": "#140a05", "boca": "#7a3a2c", "boca_interna": "#2a0e0a", "barba": "#5a3a24",
                "camisa": "#6a5a9c", "camisa_s": "#524478", "gola": "#3c3260", "jeans": "#7a6a55", "jeans_s": "#5c4f3e", "barra": "#7a6a55",
                "tenis": "#3a3f4a", "tenis_s": "#2a2e37", "tenis_faixa": "#c9c2b0", "sola": "#ece8df"}
L_RAFAEL = dict(E8.L_JOSE, ombro=0.78, cintura=0.6, barra=0.6, braco_x=0.7)
ESPECS.update({
    "rafael": _esp("Rafael", 6.2, 1.74, RAFAEL_PAL, copy.deepcopy(L_RAFAEL), cabelo="crespo_alto", crianca=True, queixo=0.1,
                   manga_barra=dict(E8.MB_JOSE), tenis_modelo=("skate", "#f2f0ea", "#d4d0c6", "#2f7f86", "#2a2a2e", "lupa"),
                   descricao="~17 anos, 1,74 m, melhor amigo do Matheus: cabelo crespo alto preto, camiseta azul-petróleo, calça verde-oliva, tênis branco"),
    "apressado": _esp("Apressado", 6.3, 1.76, APRESSADO_PAL, copy.deepcopy(L_HOMEM), cabelo="social_grisalho", crianca=True, queixo=0.12, oculos=True,
                      manga_barra=dict(E8.MB_JOSE), tenis_modelo=("robusto", "#2a1e18", "#1a120e", "#2a1e18", "#141010", "hexagono"),
                      descricao="~30 anos, camisa azul-clara, calça grafite, sapato escuro, cabelo com entradas, óculos, pasta na mão (o homem do acidente)"),
    "namorada": _esp("Namorada", 6.1, 1.66, NAMORADA_PAL, copy.deepcopy(E8.L_ESPOSA), cabelo="longo", cilios=True, queixo=0.05, crianca=True,
                     manga_barra=dict(E8.MB_JOSE), tenis_modelo=("corrida", "#f6f4f0", "#d9d4ca", "#e0745e", "#ece8df", "seta"),
                     descricao="~25 anos, cabelo longo preto, camiseta coral (a mulher avisada da traição)"),
    "namorado": _esp("Namorado", 6.2, 1.78, NAMORADO_PAL, copy.deepcopy(L_HOMEM), cabelo="heitor", crianca=True, queixo=0.11,
                     barba_base=1.0, barba_alpha=0.85, barba_forma="curta",
                     manga_barra=dict(E8.MB_JOSE), tenis_modelo=("corrida", "#3a3f4a", "#2a2e37", "#c9c2b0", "#ece8df", "raio"),
                     descricao="~27 anos, cabelo castanho com franja, barba curta, camiseta roxa (o namorado)"),
    "vigia": _esp("Vigia", 6.5, 1.84, VIGIA_PAL, copy.deepcopy(L_CRIM), cabelo="social", crianca=True, queixo=0.14,
                  barba_base=1.0, barba_alpha=0.9, barba_forma="curta",
                  manga_barra=dict(E8.MB_JOSE), tenis_modelo=("robusto", "#151517", "#0c0c0e", "#151517", "#222226", "hexagono"),
                  descricao="~45 anos, vigia do banco: uniforme azul-marinho com a estampa \"Modo Curioso\" e nenhuma outra escrita; cabelo curto, barba cheia curta"),
})
RA.ESPECS.update(ESPECS)
for _k in ESPECS:
    EL.NOMES.setdefault(_k, _k)

# ---------------------------------------------------------------------------------------------- apetrechos
_RELOGIO = {"aceso": 0.0, "branco": 0.0}


def relogio_aceso(k, branco=0.0):
    """0 = mostrador normal; 1 = aceso (azul-ciano com brilho), usado durante as visões.
    branco 0..1 (EP3, a visão "diferente"): a luz do mostrador passa do ciano para um branco frio."""
    _RELOGIO["aceso"] = max(0.0, min(1.0, float(k))); _RELOGIO["branco"] = max(0.0, min(1.0, float(branco)))


def _p(cor, a=1.0, estilo=skia.Paint.kFill_Style, w=0.0, blur=0.0):
    p = skia.Paint(AntiAlias=True, Color=skia.Color4f(*cor[:3], a) if isinstance(cor, tuple) else cor, Style=estilo, StrokeWidth=w)
    if blur > 0:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def _rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _relogio(c, larg, frente=True, rachado=False):
    """Relógio no pulso (sistema do antebraço/mão: o pulso em y≈0, o antebraço para y<0). larg = largura do pulso.
    rachado=True (o Matheus do futuro, EP3): mostrador apagado, vidro rachado, caixa riscada; nunca acende."""
    y = -0.13; bw = larg * 1.08; bh = 0.062
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-bw / 2, y - bh / 2, bw / 2, y + bh / 2), 0.02, 0.02), _p(_rgb("#17181c")))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-bw / 2, y - bh / 2, bw / 2, y - bh / 2 + 0.012), 0.01, 0.01), _p(_rgb("#3a3d45"), 0.8))
    if not frente:
        return
    r = larg * 0.36; k = 0.0 if rachado else _RELOGIO["aceso"]
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-r, y - r, r, y + r), r * 0.45, r * 0.45), _p(_rgb("#8e939a" if rachado else "#c9ced6")))   # caixa
    ri = r * 0.78
    if rachado:                      # mostrador morto, sem ponteiro aceso; vidro rachado do canto ao centro
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-ri, y - ri, ri, y + ri), ri * 0.4, ri * 0.4), _p(_rgb("#121a1d")))
        c.drawLine(0, y, ri * 0.1, y - ri * 0.5, _p((0.55, 0.55, 0.55), 0.8, skia.Paint.kStroke_Style, ri * 0.12))
        tr = _p((0.92, 0.95, 0.97), 0.75, skia.Paint.kStroke_Style, ri * 0.07)
        for (x0, y0, x1, y1) in ((-0.9, -0.85, -0.1, -0.05), (-0.1, -0.05, 0.55, 0.3), (-0.1, -0.05, 0.2, -0.75), (-0.1, -0.05, -0.75, 0.45),
                                 (0.55, 0.3, 0.85, 0.15), (0.55, 0.3, 0.6, 0.8)):
            c.drawLine(ri * x0, y + ri * y0, ri * x1, y + ri * y1, tr)
        c.drawLine(-r * 0.9, y + r * 0.7, -r * 0.3, y + r * 0.95, _p((0.85, 0.85, 0.85), 0.5, skia.Paint.kStroke_Style, ri * 0.05))   # risco na caixa
        return
    base = _rgb("#1f4f5c"); luz = _rgb("#6ff3ff"); kb = _RELOGIO["branco"]
    luz = tuple(luz[i] * (1 - kb) + (0.93, 0.97, 1.0)[i] * kb for i in range(3))
    cor = tuple(base[i] * (1 - k) + luz[i] * k for i in range(3))
    if k > 0.02:
        c.drawCircle(0, y, r * (1.6 + 1.4 * k), _p(luz, 0.55 * k, blur=r * 0.9))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-ri, y - ri, ri, y + ri), ri * 0.4, ri * 0.4), _p(cor))
    # ponteiros + marcador (sem número nem marca)
    c.drawLine(0, y, 0, y - ri * 0.62, _p((0.95, 0.95, 0.95), 0.9, skia.Paint.kStroke_Style, ri * 0.14))
    c.drawLine(0, y, ri * 0.45, y + ri * 0.12, _p((0.95, 0.95, 0.95), 0.9, skia.Paint.kStroke_Style, ri * 0.14))
    c.drawCircle(-ri * 0.55, y - ri * 0.55, ri * 0.1, _p(_rgb("#f2c230")))
    c.drawCircle(-ri * 0.3, y - ri * 0.35, ri * 0.22, _p((1, 1, 1), 0.35))                                                  # reflexo


def _pulseira(c, larg, gasta=False):
    y = -0.12; bw = larg * 1.06
    cores = (_rgb("#7d4a44"), _rgb("#93605a")) if gasta else (_rgb("#c0392b"), _rgb("#e0574a"))   # gasta: o vermelho desbotado
    for i, dy in enumerate((-0.012, 0.0, 0.012)):
        c.drawLine(-bw / 2, y + dy, bw / 2, y + dy + 0.004, _p(cores[0] if i != 1 else cores[1], 1.0, skia.Paint.kStroke_Style, 0.014))
    c.drawCircle(bw * 0.18, y + 0.02, 0.016, _p(_rgb("#a08a52" if gasta else "#f2c230")))       # continha


def _instalar_apetrechos(P):
    H = P.H
    if getattr(H, "_apetrechos", False):
        return
    H._apetrechos = True
    ap = P.esp.get("apetrechos", ())
    estado = {"vista": "frente"}
    _esq = H.esqueleto

    def esqueleto(pose, vista):
        estado["vista"] = vista
        return _esq(pose, vista)
    H.esqueleto = esqueleto
    larg = P.esp["larguras_H"]["antebraco"][1]
    _mao = H.desenhar_mao

    def desenhar_mao(c, dedos, mv, espelho, ll, objeto=None):
        vista = estado["vista"]
        lado = "e" if espelho == (vista != "costas") else "d"
        _mao(c, dedos, mv, espelho, ll, objeto)
        if lado == "e" and ("relogio" in ap or "relogio_rachado" in ap):
            _relogio(c, larg, frente=vista != "costas", rachado="relogio_rachado" in ap)
        elif lado == "d" and ("pulseira" in ap or "pulseira_gasta" in ap):
            _pulseira(c, larg, gasta="pulseira_gasta" in ap)
    H.desenhar_mao = desenhar_mao


# ---------------------------------------------------------------------------------------------- boné e balaclava
_SHV = {"frente": 0.0, "tres_quartos": 0.12, "perfil": 0.26, "costas": 0.0}
_PRETO = _rgb("#18191d"); _PRETO_S = _rgb("#0c0c0f"); _PRETO_L = _rgb("#34363d")
_BONE = _rgb("#141518"); _BONE_S = _rgb("#08080a"); _BONE_L = _rgb("#3b3e46")


def _ov(cx, cy, rx, ry):
    p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry)); return p


def _rr(x0, y0, x1, y1, r):
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y0, x1, y1), r, r)); return p


def _un(a, b):
    return skia.Op(a, b, skia.PathOp.kUnion_PathOp) or a


def _dif(a, b):
    return skia.Op(a, b, skia.PathOp.kDifference_PathOp) or a


def _inter(a, b):
    return skia.Op(a, b, skia.PathOp.kIntersect_PathOp) or a


def _sombreia(c, forma, base, sombra, luz, lado_luz, blur=0.05):
    """Preenche com o lado da sombra em degradê e um brilho suave (malha/tecido escuro)."""
    c.drawPath(forma, _p(base))
    c.save(); c.clipPath(forma, doAntiAlias=True)
    b = forma.getBounds()
    lado = skia.Path(forma); lado.offset(-lado_luz * b.width() * 0.32, -0.02)
    cr = _dif(forma, lado); cr.offset(-lado_luz * 0.03, 0)
    c.drawPath(cr, _p(sombra, 0.95, blur=blur))
    c.drawOval(skia.Rect.MakeXYWH(b.centerX() - lado_luz * b.width() * 0.22 - 0.14, b.top() + 0.06, 0.28, 0.2), _p(luz, 0.35, blur=0.06))
    c.restore()


def _balaclava(c, vista, hy, rw, pw, pb, lado_luz):
    """Gorro-máscara de malha preta: cobre cabeça, orelhas e pescoço; abertura só nos olhos."""
    sh = _SHV[vista]
    if vista == "perfil":
        cab = _un(_ov(0, hy, rw * 1.07, 0.52), _ov(rw * 0.22, hy + 0.15, rw * 0.86, 0.38))
        cab = _un(cab, _ov(rw * 1.0, hy + 0.13, 0.055, 0.05))
    else:
        cab = _un(_ov(0, hy, rw * 1.07, 0.52), _ov(sh * 0.25, hy + 0.14, rw * (1.0 - sh * 0.4), 0.39))
    # orelhas cobertas pela malha (volume arredondado no lugar da orelha)
    if vista in ("frente", "costas"):
        for xo in (-rw * 0.97, rw * 0.97):
            cab = _un(cab, _ov(xo, hy + 0.08, 0.1, 0.12))
    elif vista == "tres_quartos":
        cab = _un(cab, _ov(-rw * 0.93, hy + 0.08, 0.1, 0.12))
    elif vista == "perfil":
        pass                                            # a orelha do perfil fica dentro do crânio
    larg_p = pw * 1.25
    forma = _un(cab, _rr(-larg_p, hy + 0.2, larg_p, pb + 0.02, 0.05))
    oy = hy + 0.035                                   # linha dos olhos (estilo_ref)
    if vista == "frente":
        abertura = _rr(-0.29, oy - 0.13, 0.29, oy + 0.075, 0.085)
    elif vista == "tres_quartos":
        abertura = _rr(-0.15 + sh * 1.1 - 0.13, oy - 0.13, 0.16 + sh * 0.9 + 0.11, oy + 0.075, 0.08)
    elif vista == "perfil":
        abertura = _rr(rw * 0.6 - 0.11, oy - 0.12, rw * 1.3, oy + 0.07, 0.07)
    else:
        abertura = skia.Path()
    abertura = _inter(abertura, cab) if not abertura.isEmpty() else abertura
    malha = _dif(forma, abertura) if not abertura.isEmpty() else forma
    _sombreia(c, malha, _PRETO, _PRETO_S, _PRETO_L, lado_luz)
    c.save(); c.clipPath(malha, doAntiAlias=True)
    b = malha.getBounds()
    x = b.left()
    while x < b.right():                              # malha canelada: nervuras finas verticais
        c.drawLine(x, b.top(), x + 0.01, b.bottom(), _p(_PRETO_L, 0.18, skia.Paint.kStroke_Style, 0.008))
        x += 0.045
    gola = _rr(-larg_p, pb - 0.09, larg_p, pb + 0.02, 0.03)  # punho canelado no pescoço
    c.drawPath(gola, _p(_PRETO_S, 0.6))
    c.restore()
    if not abertura.isEmpty():                        # borda dobrada da abertura (espessura da malha)
        c.drawPath(abertura, _p(_PRETO_L, 0.9, skia.Paint.kStroke_Style, 0.022))
        c.save(); c.clipPath(abertura, doAntiAlias=True)
        sb = skia.Path(abertura); sb.offset(0, 0.03)
        c.drawPath(_dif(abertura, sb), _p((0.0, 0.0, 0.0), 0.35, blur=0.015))   # sombra da malha sobre a pele
        c.restore()
    c.drawPath(malha, _p(_rgb("#050507"), 0.55, skia.Paint.kStroke_Style, 0.012))


def _bone(c, vista, hy, rw, lado_luz):
    """Boné liso preto, sem logotipo: copa com gomos e botão, aba curva na frente; atrás, a regulagem."""
    sh = _SHV[vista]
    top = hy - 0.53; yb = hy - 0.15
    cx = {"frente": 0.0, "tres_quartos": sh * 0.3, "perfil": -0.03, "costas": 0.0}[vista]
    lc = rw * 1.1
    copa = skia.Path()
    copa.moveTo(cx - lc, yb + 0.02)
    copa.cubicTo(cx - lc * 1.04, top - 0.05, cx + lc * 1.04, top - 0.05, cx + lc, yb + 0.02)
    copa.quadTo(cx, yb - 0.03, cx - lc, yb + 0.02); copa.close()
    if vista == "costas":                             # abertura da regulagem mostrando a balaclava
        reg = _rr(cx - 0.13, yb - 0.13, cx + 0.13, yb + 0.05, 0.1)
        copa_v = _dif(copa, reg)
    else:
        copa_v = copa
    _sombreia(c, copa_v, _BONE, _BONE_S, _BONE_L, lado_luz, 0.04)
    c.save(); c.clipPath(copa_v, doAntiAlias=True)
    pesp = _p(_BONE_L, 0.55, skia.Paint.kStroke_Style, 0.009)
    for k in (-0.55, 0.0, 0.55):                      # costuras dos gomos
        p = skia.Path(); p.moveTo(cx, top + 0.01); p.quadTo(cx + k * lc * 0.6, (top + yb) / 2, cx + k * lc * 0.95, yb)
        c.drawPath(p, pesp)
    c.drawLine(cx - lc, yb - 0.02, cx + lc, yb - 0.02, _p(_BONE_S, 0.8, skia.Paint.kStroke_Style, 0.03))   # carneira
    c.restore()
    c.drawCircle(cx, top + 0.02, 0.028, _p(_BONE_L))  # botão
    if vista == "costas":
        c.drawLine(cx - 0.12, yb - 0.005, cx + 0.12, yb - 0.005, _p(_BONE_S, 1.0, skia.Paint.kStroke_Style, 0.03))
        c.drawRect(skia.Rect.MakeLTRB(cx + 0.02, yb - 0.025, cx + 0.07, yb + 0.015), _p(_rgb("#6b6e75")))   # fivela
        return
    aba = skia.Path()
    if vista == "perfil":
        aba.moveTo(rw * 0.55, yb - 0.01); aba.quadTo(rw * 1.25, yb - 0.03, rw * 1.55, yb + 0.04)
        aba.quadTo(rw * 1.25, yb + 0.07, rw * 0.55, yb + 0.04); aba.close()
    else:
        ax = cx + (sh * 1.6 if vista == "tres_quartos" else 0.0)
        la = rw * (0.95 if vista == "frente" else 0.85)
        aba.moveTo(ax - la, yb); aba.quadTo(ax, yb - 0.04, ax + la, yb)
        aba.cubicTo(ax + la * 0.95, yb + 0.12, ax - la * 0.95, yb + 0.12, ax - la, yb); aba.close()
    c.drawPath(aba, _p(_rgb("#1b1c20")))
    c.save(); c.clipPath(aba, doAntiAlias=True)
    bb = aba.getBounds()
    c.drawRect(skia.Rect.MakeLTRB(bb.left(), bb.top(), bb.right(), bb.top() + 0.03), _p(_BONE_L, 0.5, blur=0.01))   # brilho da borda
    c.drawRect(skia.Rect.MakeLTRB(bb.left(), bb.bottom() - 0.04, bb.right(), bb.bottom()), _p(_BONE_S, 0.9, blur=0.015))
    c.restore()
    p = skia.Path(aba); c.drawPath(p, _p(_rgb("#050507"), 0.6, skia.Paint.kStroke_Style, 0.01))
    # sombra da aba sobre a abertura dos olhos
    if vista != "costas":
        c.save()
        c.drawOval(skia.Rect.MakeLTRB(bb.left() + 0.03, yb + 0.05, bb.right() - 0.03, yb + 0.14), _p((0, 0, 0), 0.28, blur=0.03))
        c.restore()


def _instalar_cabeca(P):
    ap = P.esp.get("apetrechos", ())
    if not ({"balaclava", "bone"} & set(ap)):
        return
    H = P.H; _cab = H.desenhar_cabeca
    L = P.esp["larguras_H"]; pw = L.get("pescoco_largura", 0.12); pb = L.get("pescoco_baixo", 0.18)

    def desenhar_cabeca(c, vista, e, ll):
        _cab(c, vista, e, ll)
        hy = -0.58; rw = H.PROP["largura_cabeca"] / 2
        if "balaclava" in ap:
            _balaclava(c, vista, hy, rw, pw, pb, ll)
        if "bone" in ap:
            _bone(c, vista, hy, rw, ll)
    H.desenhar_cabeca = desenhar_cabeca


def _instalar_rosto_extra(P):
    """Óculos e barba no rosto do estilo das referências (o rosto v24 não desenha os do rig adulto; pedido do diretor de
    11/12/2026: variar os figurantes com barba e óculos). Fora do rig: embrulha desenhar_cabeca, como o bigode do EP08."""
    esp = P.esp; oc = esp.get("oculos"); bb = esp.get("barba_forma") == "curta" and esp.get("barba_base", 0) > 0.5
    rg = esp.get("rugas", 0.0)
    if not (oc or bb or rg):
        return
    import estilo_ref as ER
    H = P.H; _cab = H.desenhar_cabeca

    def desenhar_cabeca(c, vista, e, ll):
        _cab(c, vista, e, ll)
        if vista == "costas":
            return
        hy = -0.58; rw = H.PROP["largura_cabeca"] / 2; rh = 0.5; sh = ER._SH[vista]
        if vista == "perfil":
            cab = ER._uniao(H.oval(0, hy, rw * 1.03, rh), H.oval(rw * 0.22, hy + 0.14, rw * 0.82, 0.36))
        else:
            cab = ER._uniao(H.oval(0, hy, rw, rh), H.oval(sh * 0.25, hy + 0.13, rw * (0.97 - sh * 0.4), 0.37))
        if rg:                       # rugas (o Matheus do futuro): testa, pés de galinha e o sulco do nariz à boca
            tr = ER._traco(H.C.get("pele_s", 0xFF000000) if isinstance(H.C.get("pele_s"), int) else 0xFF6E4A33, 0.012, 0.55 * rg, 0.004)
            if vista == "perfil":
                x0 = rw * 0.55
                for dy in (-0.25, -0.2):
                    c.drawLine(x0 - 0.12, hy + dy, x0 + 0.06, hy + dy - 0.01, tr)
                c.drawLine(rw * 0.42, hy + 0.0, rw * 0.32, hy + 0.04, tr)
                c.drawLine(rw * 0.75, hy + 0.12, rw * 0.66, hy + 0.27, tr)
            else:
                cx = sh * 0.9
                for dy, w in ((-0.27, 0.22), (-0.215, 0.18)):
                    pt = skia.Path(); pt.moveTo(cx - w, hy + dy + 0.01); pt.quadTo(cx, hy + dy - 0.015, cx + w, hy + dy + 0.01); c.drawPath(pt, tr)
                for sx in (-1, 1):
                    ox = cx + sx * (0.27 - sh * (0.25 if sx < 0 else -0.1))
                    for dd in (-0.025, 0.012):
                        c.drawLine(ox, hy + 0.03 + dd, ox + sx * 0.05, hy + 0.03 + dd * 1.6, tr)
                    pt = skia.Path(); pt.moveTo(cx + sx * 0.1, hy + 0.14); pt.quadTo(cx + sx * 0.15, hy + 0.21, cx + sx * 0.13, hy + 0.27); c.drawPath(pt, tr)
        if bb:
            mx, my, mk = {"frente": (0.0, hy + 0.27, 1.0), "tres_quartos": (sh * 1.05, hy + 0.27, 0.85), "perfil": (rw * 0.7, hy + 0.28, 0.5)}[vista]
            regiao = skia.Path(); regiao.addRect(skia.Rect.MakeLTRB(-2, hy + 0.12, 2, 2))
            if vista == "perfil":
                fora = skia.Path(); fora.addRect(skia.Rect.MakeLTRB(-2, -2, 0.02, 2))
                bochecha = H.oval(rw * 0.32, hy + 0.1, rw * 0.58, 0.155)
            else:
                fora = skia.Path()
                bochecha = H.oval(sh * 0.9, hy + 0.1, rw * (0.68 - sh * 0.5), 0.152)
            ab = e.get("abertura", 0.0) if e.get("boca") in ("aberta", "o") else 0.0
            boca = H.oval(mx, my + 0.01 + 0.025 * ab, 0.085 * mk, 0.03 + 0.05 * ab)
            r = skia.Op(cab, regiao, skia.PathOp.kIntersect_PathOp)
            for sub in (bochecha, boca, fora):
                r = skia.Op(r, sub, skia.PathOp.kDifference_PathOp)
            cor = H.C.get("barba", H.C["cabelo"])
            c.drawPath(r, ER._pinta(cor, esp.get("barba_alpha", 0.85), 0.006))
            w = 0.1 * mk                                                                     # bigode sobre a boca
            b = skia.Path(); b.moveTo(mx - w, my + 0.005); b.quadTo(mx - w * 0.5, my - 0.05, mx, my - 0.035); b.quadTo(mx + w * 0.5, my - 0.05, mx + w, my + 0.005)
            b.quadTo(mx, my - 0.012, mx - w, my + 0.005); b.close()
            c.drawPath(b, ER._pinta(cor, min(1.0, esp.get("barba_alpha", 0.85) + 0.1), 0.004))
        if oc:
            aro = ER._traco(0xFF1C1C22, 0.02); vid = ER._pinta(0xFFDDEEFF, 0.12); y = hy + 0.035
            if vista == "frente":
                lentes = [(-0.155, 1.0), (0.155, 1.0)]
            elif vista == "tres_quartos":
                lentes = [(-0.15 + sh * 1.1, 1.0), (0.16 + sh * 0.9, 0.8)]
            else:
                lentes = [(rw * 0.6, 0.6)]
            for x, ex in lentes:
                q = H.rrect(x - 0.1 * ex, y - 0.075, x + 0.1 * ex, y + 0.07, 0.035)
                c.drawPath(q, vid); c.drawPath(q, aro)
            if vista == "perfil":
                c.drawLine(rw * 0.6 - 0.06, y - 0.02, -0.04, y - 0.04, aro)
            else:
                (xa, ea), (xb, eb) = lentes
                c.drawLine(xa + 0.1 * ea, y - 0.02, xb - 0.1 * eb, y - 0.02, aro)
    H.desenhar_cabeca = desenhar_cabeca


def _expressoes_ep03(P):
    """EP3 (PROPOSTA): o "sorriso estranho" do Rafael (meio sorriso torto, pálpebras baixas, uma sobrancelha erguida; sem
    olho branco) e o "perdeu tudo" do Matheus do futuro (cansado e triste, olhar baixo, olheira)."""
    X = P.H._expr if hasattr(P.H, "_expr") else None
    if X is None:
        return
    P.H.EXPRESSOES.update({
        "sorriso_estranho": X(palp_inf=0.25, palp_sup=0.4, olhar=(0.0, 0.05), sobr=(-0.03, 0.03, 0.07), boca="meio_sorriso", sorriso=0.95, assimetria=0.6, largura=1.1),
        "perdeu_tudo": X(palp_sup=0.5, olhar=(0.0, 0.25), sobr=(0.1, -0.05, 0.0), boca="linha", sorriso=-0.5, largura=0.8, olheira=1.0),
        "velho_fala": X(palp_sup=0.45, sobr=(0.08, -0.04, 0.0), boca="aberta", abertura=0.35, sorriso=-0.3, largura=0.9, olheira=1.0),
    })


_CACHE = {}


def carregar(nome, hd=True):
    if nome in _CACHE:
        return _CACHE[nome]
    P = EL.carregar(nome)
    E9._expressoes(P)
    _expressoes_ep03(P)
    if hd:
        HD.instalar(P)
    _instalar_apetrechos(P)
    _instalar_cabeca(P)
    _instalar_rosto_extra(P)
    _CACHE[nome] = P
    return P


if __name__ == "__main__":
    for n in ESPECS:
        P = carregar(n); print(n, P.nome, P.altura_H, P.altura_m)


# ---------------------------------------------------------------- figurantes do EP2 (11/12/2026)
# Pedido do diretor: "pode alterar os cabelos também para não ficar muito parecido, colocar barba e óculos em alguns".
# Cópias dos moradores do EP12 (mesmas paletas) com cabelo, barba e óculos variados; nenhum topete (é o do Matheus).
VAR_FIG = {1: dict(barba_base=1.0, barba_alpha=0.8, barba_forma="curta"), 3: dict(oculos=True), 5: dict(cabelo="heitor", barba_base=1.0, barba_alpha=0.85, barba_forma="curta"),
           6: dict(oculos=True), 7: dict(cabelo="chanel"), 8: dict(oculos=True), 10: dict(cabelo="chanel", oculos=True),
           11: dict(cabelo="social"), 12: dict(cabelo="calvo", barba_base=1.0, barba_alpha=0.9, barba_forma="curta")}


def figurantes():
    import elenco_ep12 as E12
    import elenco_ep11  # noqa: F401  (registra o cabelo "chanel")
    out = []
    for i, n in enumerate(E12.NOMES, start=1):
        nome = f"fig2_{i}"
        if nome not in RA.ESPECS:
            e = copy.deepcopy(RA.ESPECS[n]); e.update(VAR_FIG.get(i, {})); e["nome"] = f"Figurante {i}"
            e["versao"] = "MS EP2 figurante (morador do EP12 com cabelo/barba/óculos variados) — PROPOSTA"
            RA.ESPECS[nome] = e; EL.NOMES.setdefault(nome, nome)
        out.append(carregar(nome))
    return out


# ---------------------------------------------------------------------------------------------- EP3 (PROPOSTA, 12/12/2026)
# O Matheus do futuro: "uma versão muito mais velha, com o rosto cansado e uma expressão de quem tinha perdido tudo".
# Mesmo rosto, mesmo topete e mesma roupa do Matheus (para o público reconhecer na hora), só que ~55 anos: cabelo e barba
# grisalhos, rugas, olheira (expressão "exausto" do EP08), pele mais apagada, camiseta vinho desbotada, relógio rachado e
# apagado e a pulseira de cordão desbotada. Um pouco mais baixo (curvado: 1,68 m).
MATHEUS_VELHO_PAL = dict(MATHEUS_PAL, pele="#b98463", pele_s="#946546", cabelo="#8f8a85", cabelo_s="#6b6661", cabelo_b="#c2bdb6",
                         barba="#8a857f", boca="#6e3a30", camisa="#7f4448", camisa_s="#62343a", gola="#4d2a2e", jeans="#3d4659",
                         jeans_s="#2b3242", barra="#525d73", tenis="#2a2a2e", tenis_s="#1c1c1f", tenis_faixa="#a89a5e", sola="#bdb7aa")
ESPECS_EP3 = {
    "matheus_velho": _esp("Matheus do futuro", 6.1, 1.68, MATHEUS_VELHO_PAL, copy.deepcopy(L_MATHEUS), cabelo="topete", crianca=True, queixo=0.09,
                          barba_base=1.0, barba_alpha=0.36, barba_forma="curta", rugas=1.0,
                          manga_barra=dict(E8.MB_JOSE), apetrechos=("relogio_rachado", "pulseira_gasta"),
                          tenis_modelo=("cano_alto", "#2a2a2e", "#1c1c1f", "#a89a5e", "#bdb7aa", "raio"),
                          descricao="~55 anos, o Matheus do futuro: topete grisalho, barba grisalha, rugas e olheira, camiseta vinho desbotada, relógio rachado e apagado"),
}
ESPECS.update(ESPECS_EP3); RA.ESPECS.update(ESPECS_EP3)
for _k in ESPECS_EP3:
    EL.NOMES.setdefault(_k, _k)


# ---------------------------------------------------------------------------------------------- EP4 (PROPOSTA, 14/12/2026)
# O Matheus criança (~8 anos, o acidente misterioso): o mesmo rosto, o mesmo topete e a mesma cor de camiseta do Matheus,
# só que menor (1,28 m, cabeça maior em relação ao corpo), sem relógio e sem pulseira (o poder ainda não existe).
# A pessoa misteriosa (quem previu o futuro para o Rafael e quem salvou o Matheus criança): capuz escuro e roupa escura;
# o rosto NUNCA aparece (o capuz deixa só sombra). Aparece quase sempre em contraluz.
MATHEUS_CRIANCA_PAL = dict(MATHEUS_PAL, camisa="#a33f44", camisa_s="#7f2e34", gola="#5e1f24", jeans="#3b4a68", jeans_s="#29344d",
                           barra="#52648a", tenis="#d9d4ca", tenis_s="#b8b2a6", tenis_faixa="#a33f44", sola="#ece8df")
MISTERIO_PAL = {"pele": "#7a5a48", "pele_s": "#5c4334", "cabelo": "#111114", "cabelo_s": "#08080a", "cabelo_b": "#26262b",
                "olho": "#0a0a0c", "pupila": "#000000", "boca": "#3a2a24", "boca_interna": "#120a08", "barba": "#111114",
                "camisa": "#23262e", "camisa_s": "#16181e", "gola": "#101216", "jeans": "#1d1f26", "jeans_s": "#121419", "barra": "#1d1f26",
                "tenis": "#141518", "tenis_s": "#0b0b0d", "tenis_faixa": "#141518", "sola": "#202024"}
L_CRIANCA = dict(L_MATHEUS, ombro=0.66, cintura=0.56, barra=0.56, quadril=0.56, braco_x=0.62, pescoco_largura=0.14,
                 braco=[0.25, 0.22], antebraco=[0.225, 0.17], coxa=[0.46, 0.38], canela=[0.38, 0.3], escala_mao=1.15, escala_pe=1.05)
ESPECS_EP4 = {
    "matheus_crianca": _esp("Matheus criança", 4.7, 1.28, MATHEUS_CRIANCA_PAL, copy.deepcopy(L_CRIANCA), cabelo="topete", crianca=True,
                            queixo=0.05, manga_barra=dict(E8.MB_JOSE),
                            tenis_modelo=("corrida", "#d9d4ca", "#b8b2a6", "#a33f44", "#ece8df", "raio"),
                            descricao="~8 anos, o Matheus criança: o mesmo topete e o mesmo rosto, camiseta vinho, sem relógio"),
    "misterio": _esp("Pessoa misteriosa", 6.4, 1.82, MISTERIO_PAL, copy.deepcopy(L_CRIM), cabelo="calvo", crianca=True, queixo=0.12,
                     manga_barra=dict(E8.MB_JOSE), apetrechos=("capuz",),
                     tenis_modelo=("robusto", "#141518", "#0b0b0d", "#141518", "#202024", "hexagono"),
                     descricao="a pessoa misteriosa: capuz e roupa escuros, o rosto sempre na sombra (nunca aparece)"),
}
ESPECS.update(ESPECS_EP4); RA.ESPECS.update(ESPECS_EP4)
for _k in ESPECS_EP4:
    EL.NOMES.setdefault(_k, _k)


def _capuz(c, vista, hy, rw, pw, pb, lado_luz):
    """Capuz de moletom escuro: cobre a cabeça e cai sobre os ombros; a abertura do rosto fica em sombra total
    (nenhum traço do rosto aparece em nenhuma vista)."""
    sh = _SHV[vista]
    if vista == "perfil":
        cab = _un(_ov(-0.04, hy - 0.02, rw * 1.2, 0.6), _ov(-rw * 0.2, hy + 0.3, rw * 1.05, 0.42))
    else:
        cab = _un(_ov(sh * 0.2, hy - 0.02, rw * 1.22, 0.6), _ov(sh * 0.2, hy + 0.3, rw * 1.1, 0.42))
    drape = skia.Path()                                # o capuz cai sobre os ombros (trapézio arredondado)
    drape.moveTo(-rw * 0.95, hy + 0.3); drape.lineTo(rw * 0.95, hy + 0.3)
    drape.quadTo(rw * 1.2, pb, rw * 1.35, pb + 0.2); drape.lineTo(-rw * 1.35, pb + 0.2)
    drape.quadTo(-rw * 1.2, pb, -rw * 0.95, hy + 0.3); drape.close()
    forma = _un(cab, drape)
    _sombreia(c, forma, _PRETO, _PRETO_S, _PRETO_L, lado_luz)
    if vista == "costas":
        c.drawPath(forma, _p(_rgb("#050507"), 0.5, skia.Paint.kStroke_Style, 0.012)); return
    if vista == "perfil":
        abertura = _ov(rw * 0.72, hy + 0.08, rw * 0.5, 0.42)
    else:
        abertura = _ov(sh * 1.3, hy + 0.08, rw * (0.82 - sh * 0.6), 0.44)
    abertura = _inter(abertura, cab)
    c.drawPath(abertura, _p(_rgb("#030304")))                       # o rosto: só sombra
    b = abertura.getBounds()                                        # a borda do capuz faz a sombra descer em degradê
    c.save(); c.clipPath(abertura, doAntiAlias=True)
    c.drawPath(abertura, _p(_rgb("#1c1d22"), 0.9, skia.Paint.kStroke_Style, 0.09, blur=0.05))
    c.restore()
    c.drawPath(abertura, _p(_PRETO_L, 0.7, skia.Paint.kStroke_Style, 0.028))   # borda dobrada do capuz
    c.drawPath(forma, _p(_rgb("#050507"), 0.5, skia.Paint.kStroke_Style, 0.012))


_inst_cab_orig = _instalar_cabeca


def _instalar_cabeca(P):        # noqa: F811  (estende o do EP1 com o capuz do EP4)
    if "capuz" not in P.esp.get("apetrechos", ()):
        return _inst_cab_orig(P)
    H = P.H; _cab = H.desenhar_cabeca
    L = P.esp["larguras_H"]; pw = L.get("pescoco_largura", 0.12); pb = L.get("pescoco_baixo", 0.18)

    def desenhar_cabeca(c, vista, e, ll):
        _cab(c, vista, e, ll)
        _capuz(c, vista, -0.58, H.PROP["largura_cabeca"] / 2, pw, pb, ll)
    H.desenhar_cabeca = desenhar_cabeca
