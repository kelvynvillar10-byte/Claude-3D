#!/usr/bin/env python3
"""Elenco v2 — PROPOSTA para o diretor (02/12/2026).

Pedido: "personagens mais altos, até o Heitor e os outros", "bem parecido com a referência" e "mostrar os músculos de
cada personagem, sem ser muito extravagante".

- Proporção medida nas referências (pela régua da imagem, personagem em pé e de frente): 5,5 a 6 cabeças de altura,
  pescoço aparente, braços e pernas longos, mãos grandes. Aqui: Heitor 5,6 H, Jubileu 5,4 H (o mais forte), Davi 5,8 H
  (o mais comprido) e o vilão adulto 6,6 H.
- Músculos discretos: o contorno do braço, do antebraço, da coxa e da canela ganha volume suave (deltoide/bíceps,
  musculatura do antebraço perto do cotovelo, quadríceps, panturrilha), e uma linha fina e clara de definição no bíceps
  e no antebraço, só na pele à mostra. Nada de contorno de fisiculturista.
- Rosto, cabelo, cores e estampa "Modo Curioso" continuam os do canal. O Heitor usa a cabeça do rig oficial v2.2.

NENHUM rig aprovado é alterado: cada personagem carrega uma cópia própria (rig adulto v1.1 → derivado do Heitor v2.2),
com esqueleto, IK, ciclos e a regra do cotovelo iguais.

Uso:
    import elenco as EL
    HE = EL.carregar("heitor")      # .H (rig), .A (animação), .G (gestos), .altura_H, .altura_m
    HE.H.desenhar(canvas, x_pe, y_pe, altura_px, vista="frente", direcao=1, pose=None, rosto="alegria")
"""
import json, os, sys
from pathlib import Path
import skia

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path.insert(0, str(RAIZ / "personagens" / "criancas"))
sys.path.insert(0, str(RAIZ / "personagens" / "adultos"))
import rig_adulto as RA    # noqa: E402
import rig_crianca as RC   # noqa: E402

ESPECS = json.loads((AQUI / "modelos.json").read_text())
RA.ESPECS.update({k: v for k, v in ESPECS.items() if not k.startswith("_")})
NOMES = {"heitor": "heitor_v2e", "jubileu": "jubileu_v2e", "davi": "davi_v2e", "vilao": "vilao_v2e"}

# intensidade dos músculos (0 = sem): volume do contorno (fração da largura) e opacidade da linha de definição
MUSCULO = {"volume": 0.16, "linha": 0.55}


# ====================================================================== formas com volume muscular suave
def _forma(L, w0, w1, picos, topo=0.0, base=0.0):
    """Contorno de membro (osso ao longo de +y, de 'topo' a L): largura interpolada w0→w1 com 'picos' de volume
    [(posição 0–1, ganho, lado: -1 só atrás, +1 só na frente, 0 os dois)]. Pontas arredondadas como a cápsula do rig."""
    n = 14
    def largura(s, lado):
        w = w0 + (w1 - w0) * s
        for pos, ganho, ld in picos:
            if ld == 0 or ld == lado:
                d = (s - pos) / 0.32
                w += w0 * ganho * max(0.0, 1 - d * d) ** 2
        return w / 2
    ys = [topo + (L - topo) * i / n for i in range(n + 1)]
    dir_ = [(largura(i / n, 1), y) for i, y in zip(range(n + 1), ys)]
    esq = [(-largura(i / n, -1), y) for i, y in zip(range(n + 1), ys)]
    p = skia.Path()
    r0, r1 = (dir_[0][0] - esq[0][0]) / 2, (dir_[-1][0] - esq[-1][0]) / 2
    p.moveTo(esq[0][0], ys[0])
    p.quadTo(esq[0][0], ys[0] - r0 * 0.9, 0.0, ys[0] - r0 * 0.9); p.quadTo(dir_[0][0], ys[0] - r0 * 0.9, dir_[0][0], ys[0])
    for (x0, y0), (x1, y1) in zip(dir_[:-1], dir_[1:]):
        p.quadTo(x0, y0, (x0 + x1) / 2, (y0 + y1) / 2)
    p.lineTo(*dir_[-1])
    p.quadTo(dir_[-1][0], ys[-1] + r1 * 0.9 + base, 0.0, ys[-1] + r1 * 0.9 + base); p.quadTo(esq[-1][0], ys[-1] + r1 * 0.9 + base, esq[-1][0], ys[-1])
    for (x0, y0), (x1, y1) in zip(esq[::-1][:-1], esq[::-1][1:]):
        p.quadTo(x0, y0, (x0 + x1) / 2, (y0 + y1) / 2)
    p.lineTo(*esq[0]); p.close()
    return p


def _musculos(P):
    H = P.H; L = P.esp["larguras_H"]; v = MUSCULO["volume"]
    lb, la, lc, lk = L["braco"], L["antebraco"], L["coxa"], L["canela"]
    tipo = {}

    def reg(p, k):
        tipo[id(p)] = (k, p); return p

    H.forma_braco = lambda: reg(_forma(H.OSS["braco"], lb[0], lb[1], [(0.18, v * 1.1, 0), (0.55, v * 1.2, 1), (0.5, v * 0.6, -1)], topo=0.13), "braco")
    H.forma_antebraco = lambda: reg(_forma(H.OSS["antebraco"] + 0.02, la[0], la[1], [(0.22, v * 1.5, 0)]), "antebraco")
    H.forma_coxa = lambda: reg(_forma(H.OSS["coxa"] + 0.04, lc[0], lc[1], [(0.35, v * 0.5, 1), (0.45, v * 0.3, -1)]), "coxa")
    H.forma_canela = lambda: reg(_forma(H.OSS["canela"] - 0.02, lk[0], lk[1], [(0.28, v * 0.5, -1)], topo=-0.04), "canela")
    _membro = H.membro

    def membro(c, segs, cor, cor_s, distante=False):
        if cor in (H.C["jeans"], H.C["jeans_s"]) and not distante:
            # perna de calça: a coxa e a canela formam UMA forma, com uma sombra só (sem marca no joelho)
            uni = None
            for m, forma, ll in segs:
                w = skia.Path(forma); w.transform(m)
                uni = w if uni is None else (skia.Op(uni, w, skia.PathOp.kUnion_PathOp) or uni)
            pl = skia.Paint(); pl.setPathEffect(skia.CornerPathEffect.Make(0.35))   # arredonda a quina da emenda coxa/canela
            liso = skia.Path()
            if pl.getFillPath(uni, liso):
                uni = liso
            c.drawPath(uni, H.tinta(cor)); H.sombra(c, uni, cor_s, segs[-1][2], 0.25); c.drawPath(uni, H.contorno())
            tipo.clear(); return
        _membro(c, segs, cor, cor_s, distante)
        if distante or cor != H.C["pele"]:
            tipo.clear(); return      # só na pele à mostra (jeans e manga longa: só o volume do contorno)
        for m, forma, ll in segs:
            k = tipo.get(id(forma), (None,))[0]
            if k not in ("braco", "antebraco"):
                continue
            c.save(); c.concat(m); c.clipPath(forma, doAntiAlias=True)
            if k == "braco":           # separação bíceps/tríceps na parte de baixo do braço (a manga cobre o alto)
                Lb = H.OSS["braco"]; w = lb[1] / 2
                q = skia.Path(); q.moveTo(w * 0.15, Lb * 0.52); q.quadTo(w * 0.55, Lb * 0.72, w * 0.35, Lb * 0.92)
            else:                      # musculatura do antebraço saindo do cotovelo
                La = H.OSS["antebraco"]; w = la[0] / 2
                q = skia.Path(); q.moveTo(-w * 0.45, La * 0.06); q.quadTo(-w * 0.05, La * 0.22, -w * 0.25, La * 0.48)
            c.drawPath(q, H.traco(_mistura(H.C["pele_s"], H.C["pele"], 0.35) & 0x00FFFFFF | (int(255 * MUSCULO["linha"]) << 24), 0.022))
            c.restore()
        tipo.clear()
    H.membro = membro


def _mistura(a, b, k):
    ca = [(a >> s) & 255 for s in (16, 8, 0)]; cb = [(b >> s) & 255 for s in (16, 8, 0)]
    r, g, bl = [int(x + (y - x) * k) for x, y in zip(ca, cb)]
    return 0xFF000000 | (r << 16) | (g << 8) | bl


# ====================================================================== Heitor: cabeça do rig oficial + pescoço longo
def _cabeca_heitor(P):
    H = P.H
    oficial = RA._carregar_modulo("rig_heitor_cabeca_v2e", RA.RIG / "heitor_v2.py")   # cópia intacta só para a cabeça
    pb = P.esp["larguras_H"]["pescoco_baixo"]; pw = P.esp["larguras_H"].get("pescoco_largura", 0.105)

    def desenhar_cabeca(c, vista, e, lado_luz):
        c.drawPath(H.rrect(-pw, -0.12, pw, pb, 0.04), H.tinta(H.C["pele_s"]))
        oficial.desenhar_cabeca(c, vista, e, lado_luz)
    H.desenhar_cabeca = desenhar_cabeca
    H.EXPRESSOES = oficial.EXPRESSOES


def _postura(P):
    """Postura em leve "A" (pedido do diretor, 03/12/2026: "abrir um pouco mais natural na parte do joelho, para dar mais
    sensação de homem"): a coxa sai do quadril inclinada `perna_ang` graus para fora; o pé é desvirado do mesmo ângulo,
    então continua reto no chão em qualquer pose ou ciclo."""
    H = P.H; a = P.esp["larguras_H"].get("perna_ang", 0.0)
    if not a:
        return
    fator = {"frente": 1.0, "costas": 1.0, "tres_quartos": 0.7, "perfil": 0.0}
    sinal = {"frente": {"d": 1, "e": -1}, "costas": {"d": -1, "e": 1}, "tres_quartos": {"d": 1, "e": -1}, "perfil": {"d": 0, "e": 0}}
    ang = {v: {s: a * fator[v] * sinal[v][s] for s in "de"} for v in fator}
    for v in H.LAYOUT:
        for s in "de":
            x, ca = H.LAYOUT[v][f"coxa_{s}"]; H.LAYOUT[v][f"coxa_{s}"] = (x, ca + ang[v][s])
    _esq = H.esqueleto

    def esqueleto(pose, vista):
        M = _esq(pose, vista)
        for s in "de":
            if ang[vista][s]:
                M[f"pe_{s}"] = skia.Matrix.Concat(M[f"pe_{s}"], skia.Matrix.RotateDeg(-ang[vista][s]))
        return M
    H.esqueleto = esqueleto


def _escalas(P):
    """Pés maiores (como nas referências) e estampa a 56 % da largura do peito (ID-002: 50–60 %)."""
    H = P.H; ep = P.esp["larguras_H"].get("escala_pe", 1.0); _pe = H.desenhar_pe

    def desenhar_pe(c, vista, lado_luz, distante=False):
        c.save(); c.scale(ep, ep); _pe(c, vista, lado_luz, distante); c.restore()
    H.desenhar_pe = desenhar_pe
    _est = H._estampa

    def estampa(c, cx, cy, larg, *a, **k):
        return _est(c, cx, cy, larg * 1.12, *a, **k)
    H._estampa = estampa


_CACHE = {}
# v2.1: rosto e acabamento no estilo das referências (estilo_ref.py). ROSTO=rig volta ao rosto do rig.
ROSTO_REF = os.environ.get("ROSTO", "ref") != "rig"


def carregar(nome):
    chave = NOMES.get(nome, nome)
    if chave in _CACHE:
        return _CACHE[chave]
    esp = RA.ESPECS[chave]
    if esp.get("cabelo") == "heitor":
        P = _carregar_heitor(chave)
    else:
        P = RC.carregar(chave)
    _musculos(P)
    _escalas(P)
    _postura(P)
    if ROSTO_REF:
        import estilo_ref
        estilo_ref.aplicar(P, esp.get("cabelo"))
    P.altura_m = esp.get("altura_m", 1.5)
    _CACHE[chave] = P
    return P


def _carregar_heitor(chave):
    esp = RA.ESPECS[chave]
    esp_tmp = dict(esp, cabelo="curto")                 # o rig adulto precisa de um estilo conhecido para montar; a cabeça é trocada a seguir
    RA.ESPECS[chave] = esp_tmp
    try:
        P = RC.carregar(chave)
    finally:
        RA.ESPECS[chave] = esp
    P.esp = esp
    _cabeca_heitor(P)
    return P


if __name__ == "__main__":
    for n in NOMES:
        P = carregar(n); print(n, P.altura_H, P.altura_m)
