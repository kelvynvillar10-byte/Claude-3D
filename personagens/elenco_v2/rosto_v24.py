#!/usr/bin/env python3
"""Rosto v24 (PROPOSTA, 09/12/2026, aguardando aprovação do diretor): olhos e expressões no estilo da referência v24.

Pedido do diretor: "usar mais esse vídeo como referência também … as expressões, os olhos … tudo".
O que foi visto na v24 (snaptik_7716399568790818055, folhas 1 qps e tiras a 12 qps em 1,5 s, 7,5 s, 34,5 s, 63,5 s, 121,5 s):
- olho com BRANCO visível sempre (esclera oval pequena + pupila escura + brilho), não o "pontinho" escuro;
  no susto, o olho cresce e a pupila diminui; a pálpebra corta o branco (tédio, desconfiança, cansaço);
- choro: lágrimas escorrendo, bochechas e nariz corados, pálpebra caída, boca tremendo;
- esforço: olhos espremidos em "> <", dentes cerrados, gota de suor;
- fala: a boca muda de forma a cada 2–3 quadros (abre/fecha com as sílabas), piscadas, a cabeça acompanha a ênfase.

Só ESTILO: os personagens continuam os do canal (proporção, cabelo, roupa, estampa "Modo Curioso"). Nada aqui altera o rig
aprovado: este módulo troca a função de olho do acabamento v2.1 (estilo_ref._olho) quando ATIVADO, e acrescenta chaves novas
ao dicionário de expressões da cópia de cada personagem (lagrima, rubor, esforco, suor; 0 = desligado).
Uso: import rosto_v24 as R24; R24.instalar(P); R24.ativar(True)  →  desenha com o rosto v24; R24.ativar(False) volta ao v2.1.
"""
import math
import skia
import estilo_ref as ER

_ORIGINAL = ER._olho
EXTRAS = {"lagrima": 0.0, "rubor": 0.0, "esforco": 0.0, "suor": 0.0, "t": 0.0}
ATIVO = False
OLHO_CHAMATIVO = False     # 09/12/2026 (pedido do diretor: "os olhos da referência parecem ser mais chamativos"), PROPOSTA


def ativar(on=True, chamativo=None):
    global ATIVO, OLHO_CHAMATIVO
    ATIVO = bool(on)
    if chamativo is not None:
        OLHO_CHAMATIVO = bool(chamativo)
    ER._olho = (_olho_chamativo if OLHO_CHAMATIVO else _olho_v24) if on else _ORIGINAL


def instalar(P):
    """Acrescenta as chaves extras (zeradas) a todas as expressões da cópia do personagem e as expressões novas."""
    E = P.H.EXPRESSOES
    for k, e in E.items():
        for a, b in EXTRAS.items():
            e.setdefault(a, b)
    base = dict(E["triste"]); base.update(lagrima=1.0, rubor=0.8, palp_sup=0.42, sobr=(0.09, -0.05, 0.0), boca="ondulada", sorriso=-0.6)
    E.setdefault("choro", base)
    b = dict(E["bravo"]); b.update(esforco=1.0, suor=1.0, boca="dentes_cerrados", abertura=0.35, dentes=True, sobr=(-0.09, 0.04, 0.0))
    E.setdefault("esforco", b)
    return P


def _olho_v24(H, c, x, y, e, ex, pele_lid, cor_ponto):
    C = H.C; ox, oy = e["olhar"]; ps, pi = e["palp_sup"], e.get("palp_inf", 0.0)
    escuro = ER.mistura(C["pupila"], 0xFF000000, 0.35)
    lado = -1 if x < 0 else 1
    k_esf = e.get("esforco", 0.0)
    c.save(); c.translate(x, y); c.scale(ex, 1.0)
    if k_esf > 0.5:                                   # esforço: "> <" espremido
        p = skia.Path(); s = -lado
        p.moveTo(-0.045 * s, -0.035); p.lineTo(0.035 * s, 0.0); p.lineTo(-0.045 * s, 0.035)
        c.drawPath(p, ER._traco(escuro, 0.022))
        c.restore(); _extras(H, c, x, y, e, ex, lado); return
    if ps >= 0.99:                                    # fechado: arco
        p = skia.Path(); p.moveTo(-0.05, -0.004); p.quadTo(0, 0.032, 0.05, -0.004)
        c.drawPath(p, ER._traco(escuro, 0.018)); c.restore(); _extras(H, c, x, y, e, ex, lado); return
    if e["branco"]:
        rx, ry, rp = 0.074, 0.08, 0.016 + 0.014 * e["pupila"]
    else:
        rx, ry, rp = 0.05, 0.06, 0.03
    olho = skia.Path(); olho.addOval(skia.Rect.MakeLTRB(-rx, -ry, rx, ry))
    clip = skia.Path(olho)
    if ps > 0:                                       # pálpebra de cima corta o branco
        cut = skia.Path(); cut.addRect(skia.Rect.MakeLTRB(-rx - 0.02, -ry - 0.02, rx + 0.02, -ry + 2 * ry * ps))
        clip = ER._op(clip, cut, skia.PathOp.kDifference_PathOp)
    if pi > 0:                                       # sorriso nos olhos: a bochecha sobe
        cut = skia.Path(); cut.moveTo(-rx - 0.02, ry + 0.02); cut.lineTo(-rx - 0.02, ry - 2 * ry * pi * 0.5)
        cut.quadTo(0, ry - 2 * ry * pi * 1.3, rx + 0.02, ry - 2 * ry * pi * 0.5); cut.lineTo(rx + 0.02, ry + 0.02); cut.close()
        clip = ER._op(clip, cut, skia.PathOp.kDifference_PathOp)
    c.save(); c.clipPath(clip, doAntiAlias=True)
    c.drawPath(olho, ER._pinta(C["branco_olho"]))
    c.drawOval(skia.Rect.MakeLTRB(-rx, -ry, rx, -ry * 0.2), ER._pinta(0xFF8A90A8, 0.18, 0.012))          # sombra suave da pálpebra
    gx, gy = ox * rx * 0.42, oy * ry * 0.35
    c.drawCircle(gx, gy, rp, ER._pinta(cor_ponto))
    c.drawCircle(gx, gy, rp * 0.6, ER._pinta(escuro))
    c.drawCircle(gx - rp * 0.35, gy - rp * 0.4, max(0.008, rp * 0.33), ER._pinta(0xFFFFFFFF, 0.95))
    if e.get("lagrima", 0) > 0.3:                    # olho marejado: brilho embaixo
        c.drawOval(skia.Rect.MakeLTRB(-rx * 0.8, ry * 0.35, rx * 0.8, ry * 0.95), ER._pinta(0xFFE8F4FF, 0.55 * e["lagrima"], 0.006))
    c.restore()
    c.drawPath(olho, ER._traco(ER.mistura(H.C["pele_s"], 0xFF000000, 0.25), 0.008, 0.55))
    if ps > 0.12:                                    # linha da pálpebra
        yl = -ry + 2 * ry * ps; dx = rx * math.sqrt(max(0.0, 1 - (yl / ry) ** 2))
        p = skia.Path(); p.moveTo(-dx * 1.1, yl + 0.004); p.quadTo(0, yl - 0.008, dx * 1.1, yl + 0.004)
        c.drawPath(p, ER._traco(escuro, 0.016))
    else:                                            # cílio superior fino
        p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(-rx, -ry, rx, ry), 200, 140)
        c.drawPath(p, ER._traco(escuro, 0.012, 0.85))
    c.restore()
    _extras(H, c, x, y, e, ex, lado)


def _extras(H, c, x, y, e, ex, lado):
    """Rubor, lágrimas escorrendo e gota de suor (desenhados por cima do olho, no espaço da cabeça)."""
    t = e.get("t", 0.0)
    ru = e.get("rubor", 0.0)
    if ru > 0:
        c.drawOval(skia.Rect.MakeXYWH(x + lado * 0.03 * ex - 0.065, y + 0.085, 0.13, 0.065), ER._pinta(0xFFFF6F7A, 0.42 * ru, 0.03))
    la = e.get("lagrima", 0.0)
    if la > 0.05:
        x0 = x + lado * 0.02 * ex; y0 = y + 0.05
        comp = 0.06 + 0.22 * min(1.0, la)
        p = skia.Path(); p.moveTo(x0, y0)
        p.cubicTo(x0 + lado * 0.012, y0 + comp * 0.35, x0 - lado * 0.006, y0 + comp * 0.7, x0 + lado * 0.004, y0 + comp)
        c.drawPath(p, ER._traco(0xFFCFE9FF, 0.024, 0.75 * min(1.0, la)))
        c.drawPath(p, ER._traco(0xFFFFFFFF, 0.009, 0.6 * min(1.0, la)))
        f = (t * 0.9 + (0.5 if lado > 0 else 0.0)) % 1.0             # gota descendo
        gy = y0 + comp * f
        c.drawOval(skia.Rect.MakeXYWH(x0 - 0.014, gy - 0.012, 0.028, 0.034), ER._pinta(0xFFDFF1FF, 0.85 * min(1.0, la) * (1 - f * 0.4)))
    su = e.get("suor", 0.0)
    if su > 0.05 and lado > 0:
        gx, gy = x + 0.16 * ex, y - 0.17 + 0.03 * math.sin(t * 2.0)
        p = skia.Path(); p.moveTo(gx, gy - 0.05); p.cubicTo(gx + 0.035, gy + 0.0, gx + 0.03, gy + 0.035, gx, gy + 0.035)
        p.cubicTo(gx - 0.03, gy + 0.035, gx - 0.035, gy + 0.0, gx, gy - 0.05); p.close()
        c.drawPath(p, ER._pinta(0xFFBFE4FF, 0.9 * su)); c.drawPath(p, ER._traco(0xFF6FA8D8, 0.008, 0.8 * su))
        c.drawCircle(gx - 0.008, gy + 0.005, 0.008, ER._pinta(0xFFFFFFFF, 0.9 * su))


# ====================================================================== olho "chamativo" (PROPOSTA, 09/12/2026)
IRIS_PADRAO = 0xFF7A4A28


def _olho_chamativo(H, c, x, y, e, ex, pele_lid, cor_ponto):
    """Olho no estilo da v24 em close (visto em 35,4 s e 30,3 s, resolução cheia): branco oval grande SEMPRE; íris grande e
    colorida (anel escuro por fora, tom claro perto da pupila), pupila escura, brilho branco grande em cima e um pequeno embaixo;
    pálpebra superior em arco escuro e grosso, um pouco acima do branco, com as pontas arredondadas. No susto o branco cresce e a
    íris encolhe. Fechado, esforço "> <", pálpebra pesada, lágrima: como no rosto v24."""
    C = H.C; ox, oy = e["olhar"]; ps, pi = e["palp_sup"], e.get("palp_inf", 0.0)
    escuro = ER.mistura(C["pupila"], 0xFF000000, 0.45)
    lado = -1 if x < 0 else 1
    if e.get("esforco", 0.0) > 0.5 or ps >= 0.99:
        return _olho_v24(H, c, x, y, e, ex, pele_lid, cor_ponto)
    susto = bool(e.get("branco"))
    rx, ry = (0.088, 0.098) if susto else (0.078, 0.088)
    ri = (0.028 + 0.013 * e.get("pupila", 0.5)) if susto else 0.051
    c.save(); c.translate(x, y); c.scale(ex, 1.0)
    olho = skia.Path(); olho.addOval(skia.Rect.MakeLTRB(-rx, -ry, rx, ry))
    clip = skia.Path(olho)
    if ps > 0.02:
        cut = skia.Path(); cut.addRect(skia.Rect.MakeLTRB(-rx - 0.02, -ry - 0.03, rx + 0.02, -ry + 2 * ry * ps))
        clip = ER._op(clip, cut, skia.PathOp.kDifference_PathOp)
    if pi > 0:
        cut = skia.Path(); cut.moveTo(-rx - 0.02, ry + 0.02); cut.lineTo(-rx - 0.02, ry - 2 * ry * pi * 0.5)
        cut.quadTo(0, ry - 2 * ry * pi * 1.3, rx + 0.02, ry - 2 * ry * pi * 0.5); cut.lineTo(rx + 0.02, ry + 0.02); cut.close()
        clip = ER._op(clip, cut, skia.PathOp.kDifference_PathOp)
    c.save(); c.clipPath(clip, doAntiAlias=True)
    c.drawPath(olho, ER._pinta(0xFFF7F6F2))
    c.drawOval(skia.Rect.MakeLTRB(-rx * 1.1, ry * 0.25, rx * 1.1, ry * 1.25), ER._pinta(0xFFB9BCCB, 0.35, 0.02))   # sombra embaixo
    c.drawOval(skia.Rect.MakeLTRB(-rx, -ry, rx, -ry * 0.25), ER._pinta(0xFF9A98AE, 0.22, 0.014))                # sombra da pálpebra
    gx, gy = ox * rx * 0.36, oy * ry * 0.3 + (0.006 if not susto else 0.0)
    iris = C.get("iris", ER.mistura(C.get("olho", IRIS_PADRAO), 0xFF8C5A2C, 0.7))    # a cor escura do "pontinho" vira íris castanha
    anel = ER.mistura(iris, 0xFF000000, 0.5); claro = ER.mistura(iris, 0xFFE09A48, 0.45)
    c.drawCircle(gx, gy, ri, ER._pinta(anel))
    c.drawCircle(gx, gy, ri * 0.86, ER._pinta(iris))
    c.drawCircle(gx, gy, ri * 0.62, ER._pinta(claro, 0.85, ri * 0.12))
    c.drawCircle(gx, gy, ri * 0.46, ER._pinta(ER.mistura(C["pupila"], 0xFF000000, 0.6)))
    c.drawCircle(gx - ri * 0.38, gy - ri * 0.42, ri * 0.34, ER._pinta(0xFFFFFFFF, 0.96))       # brilho grande
    c.drawCircle(gx + ri * 0.42, gy + ri * 0.38, ri * 0.13, ER._pinta(0xFFFFFFFF, 0.8))        # brilho pequeno
    if e.get("lagrima", 0) > 0.3:
        c.drawOval(skia.Rect.MakeLTRB(-rx * 0.85, ry * 0.4, rx * 0.85, ry * 0.98), ER._pinta(0xFFE8F4FF, 0.55 * e["lagrima"], 0.006))
    c.restore()
    c.drawPath(olho, ER._traco(ER.mistura(H.C["pele_s"], 0xFF000000, 0.2), 0.006, 0.45))
    if ps > 0.12:                                    # pálpebra baixada: a linha grossa desce com ela
        yl = -ry + 2 * ry * ps; dx = rx * math.sqrt(max(0.0, 1 - (yl / ry) ** 2))
        p = skia.Path(); p.moveTo(-dx * 1.12, yl + 0.004); p.quadTo(0, yl - 0.01, dx * 1.12, yl + 0.004)
        c.drawPath(p, ER._traco(escuro, 0.022))
    else:                                            # arco escuro e grosso acima do branco
        p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(-rx * 1.14, -ry * 1.16, rx * 1.14, ry * 1.06), 192, 156)
        c.drawPath(p, ER._traco(escuro, 0.024))
    q = skia.Path(); q.addArc(skia.Rect.MakeLTRB(-rx * 0.9, -ry * 0.95, rx * 0.9, ry * 1.04), 35, 110)   # linha fina de baixo
    c.drawPath(q, ER._traco(ER.mistura(H.C["pele_s"], 0xFFD06A6A, 0.3), 0.006, 0.35))
    c.restore()
    _extras(H, c, x, y, e, ex, lado)
