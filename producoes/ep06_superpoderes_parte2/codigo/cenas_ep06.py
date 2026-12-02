#!/usr/bin/env python3
"""EP06 — Parte 2: "O verdadeiro dono dos poderes" — decupagem, animação e composição (derivado do EP05, mais cinematográfico).

Mesma arquitetura do EP02/EP04 (aprovada): cada plano é uma função do tempo local que devolve o ESTADO do quadro; o mapa
fala → imagem fica em MAPA. Elenco: Heitor forte, Jubileu, Davi e o vilão (personagens/criancas/rig_crianca.py).
Pedidos do diretor para este episódio:
  - nada de cabeça balançando o tempo todo: a "vida" contínua do EP04 saiu; a cabeça mexe nas batidas da ação/fala;
  - sem erro de camada (EP04: ministros por cima da mesa): ninguém fica atrás de móvel nesta decupagem; cada personagem
    tem uma única profundidade e todos ficam na frente dos objetos que poderiam cobri-los (verificado nos quadros de teste);
  - boas expressões (troca dentro do plano nas batidas da fala) e membros mais fortes.
Uso: cenas_ep05.py [--png pasta --quadros 0,30,...] | [--seg arq --de N --ate M] | (sem argumentos: vídeo sem áudio)
"""
import copy, json, math, os, re, subprocess, sys, time
from pathlib import Path
from types import SimpleNamespace
import numpy as np, cv2, skia

AQUI = Path(__file__).resolve().parent; P_ = AQUI.parent; RAIZ = P_.parents[1]
for sub in ("", "cenografia/testes", "personagens/heitor/extensoes/x1_tom_de_luz", "personagens/heitor/extensoes/x2_voo",
            "producoes/ep02_presente_videogame/codigo", "personagens/criancas", "producoes/ep05_superpoderes/codigo"):
    sys.path.insert(0, str(RAIZ / sub))
sys.path.insert(0, str(AQUI))
import atores_ep02 as AE, graficos_ep02 as GF, graficos_ep05 as G5, graficos_ep06 as G6, placas_ep06 as PL   # noqa: E402
import e10_testes as ET, tom_de_luz as X1, voo as VO, rig_crianca as RC                 # noqa: E402
from cenografia.nucleo.compositor import Placa                                          # noqa: E402

AT, PO = AE.AT, AE.PO
HE = RC.heitor_forte(); JU = RC.carregar("jubileu"); DA = RC.carregar("davi"); VI = RC.carregar("vilao")
# PROPOSTA (02/12/2026): ELENCO=v2 troca o elenco pelo v2 (mais alto, músculos discretos); ATUACAO=natural troca a MOV pela
# atuação pose a pose das referências (personagens/elenco_v2/atuacao_natural.py). Sem as variáveis, nada muda.
ELENCO_V2 = os.environ.get("ELENCO") == "v2"; NATURAL = os.environ.get("ATUACAO") == "natural"
if ELENCO_V2 or NATURAL:
    sys.path.insert(0, str(RAIZ / "personagens" / "elenco_v2"))
    import atuacao_natural as AN   # noqa: E402
if ELENCO_V2:
    import elenco as EL   # noqa: E402
    HE, JU, DA, VI = (EL.carregar(n) for n in ("heitor", "jubileu", "davi", "vilao"))
AE.ALTURA.update({"Heitor": 1.40, "Jubileu": 1.32, "Davi": 1.46, "Vilão": 1.95})
if ELENCO_V2:
    AE.ALTURA.update({P.nome: P.altura_m for P in (HE, JU, DA, VI)})
if NATURAL:     # referências: cabeça quase parada (só respiração e peso), nunca tremendo
    _parado = AE.parado

    def _parado_natural(P, vista, t, extra=None, tremer=0.0, base=None):
        p = _parado(P, vista, t, extra=extra, tremer=0.0, base=base)
        p["cabeca"] -= 1.2 * math.sin(2 * math.pi * t / 2.7)
        return p
    AE.parado = _parado_natural
FPS = 30; OW, OH = 1080, 1920
NARR = RAIZ / "narracao" / "edicoes" / "ep06_narracao"
PAL = json.loads((NARR / "voz_palavras.json").read_text()); FIM_VOZ = PAL[-1]["fim"]
PAL_INI = [p["ini"] for p in PAL]
S = PL.specs(); _PL = {}
V = np.asarray; suave, saida, lerp = AE.suave, AE.saida, AE.lerp


def placa(nome):
    if nome not in _PL:
        if len(_PL) >= int(os.environ.get("MAX_PLACAS", "3")):
            _PL.pop(next(iter(_PL)))
        _PL[nome] = Placa(PL.pasta(nome, S))
    return _PL[nome]


def _limpa(w):
    return w.lower().strip('.,!?…":')


def w(palavra, n=1):
    k = 0
    for p in PAL:
        if _limpa(p["w"]) == palavra.lower():
            k += 1
            if k == n:
                return p["ini"]
    raise KeyError(palavra)


def wl(pid, palavra, perto=None):
    """Instante da palavra em tempo local do plano (a ocorrência mais perto do início do plano, ou de 'perto')."""
    ini = INI[pid]; alvo = ini if perto is None else perto
    cands = [p["ini"] for p in PAL if _limpa(p["w"]) == palavra.lower() and p["ini"] >= ini - 0.3]
    return min(cands, key=lambda x: abs(x - alvo)) - ini


# ======================================================================= luz
def luz(est, Pc, t):
    pesos = dict(Pc.m["pesos_padrao"]); exp = est.get("exp", 0.25); h = est.get("hora")
    if h == "apagado":                       # quarto sem energia: só a luz da janela, mais fraca
        pesos["artificial"] = 0.0; exp = -0.55
    elif h == "apagando":                    # as luzes artificiais piscam e apagam (k 0 → 1)
        k = est.get("apaga", 0.0); fl = 1.0 if k < 0.05 else (0.2 if (int(t * 18) % 4 == 0) else 1.0)
        pesos["artificial"] = pesos.get("artificial", 1.0) * max(0.0, (1 - k) * fl); exp = exp - 0.6 * k
    elif h == "escuro":                      # centro da cidade: noite, só a luz roxa; o céu escurece com "ceu_escuro"
        pesos["artificial"] = 0.3; exp = -0.5
        ce = est.get("ceu_escuro", 0.0)
        if ce:
            pesos["ceu"] = (max(0.03, 1.0 - 0.95 * ce), "#3a1a5a"); pesos["sol"] = pesos.get("sol", 1.0) * (1 - ce) if not isinstance(pesos.get("sol"), tuple) else pesos["sol"]
    grade = dict(ET.GRADE); grade["exposicao"] = grade.get("exposicao", 0.0) + exp
    if LUZ_REF:
        grade = luz_ref(grade, h)
    return pesos, grade


# LUZ=ref (PROPOSTA, 02/12/2026): luz e brilho medidos nas referências (luma 0,43, saturação 0,36, halo do bloom 0,086;
# EP06 entregue: 0,24 / 0,45 / 0,043). Mais bloom (halo maior em volta das luzes), um pouco menos de saturação e as
# cenas escuras menos fechadas. Sem a variável, o EP06 fica como foi entregue.
LUZ_REF = os.environ.get("LUZ") == "ref"
REF = {"bloom": 0.7, "bloom_limiar": 0.7, "saturacao_fator": 0.86, "exposicao_extra": 0.5, "abre_escuro": 0.3}


def luz_ref(grade, hora):
    g = dict(grade)
    g["bloom"] = REF["bloom"]; g["bloom_limiar"] = REF["bloom_limiar"]
    g["saturacao"] = g.get("saturacao", 1.0) * REF["saturacao_fator"]
    g["exposicao"] = g["exposicao"] + REF["exposicao_extra"] + (REF["abre_escuro"] if hora in ("escuro", "apagado", "apagando") else 0.0)
    return g


# ======================================================================= atores
def tr(P, Pc, pos, vista, direcao=1, rosto="neutro", base=None):
    return AE.Trajeto(P, Pc, V(pos, float), vista, direcao, rosto=rosto, base=base)


def ator(trj, t, **props):
    """Estado do personagem. Diferente do EP04: SEM aceno contínuo de cabeça (pedido do diretor); só a respiração e o
    peso do 'parado' do rig e os movimentos de cada ação. A trava de cotovelo continua."""
    st = trj.estado(t); st.update(props)
    G = st["P"].G
    for l in "de":
        if G.cotovelo_invertido(st["pose"], st["vista"], l)[0]:
            st["pose"] = dict(st["pose"]); st["pose"][f"antebraco_{l}"] = 0.0
    return st


def ik(P, v, t, alvos, mao="aberta", base=None, **extra):
    p = AE.parado(P, v, t, base=base); PO._ik_par(P, p, v, alvos, mao); p.update(extra); return p


def pose(P, v, t, base=None, **k):
    p = AE.parado(P, v, t, base=base); p.update(AE.espelhar_bracos({a: b for a, b in k.items() if a in AE.BRACOS}, v))
    p.update({a: b for a, b in k.items() if a not in AE.BRACOS}); return p


def cam(Pc, alvo, tl, d, z0, z1, xf=0.5, yf=0.45, atraso=0.0, curva=None):
    k = (curva or saida)(min(1.0, max(0.0, tl / max(1e-3, d))))
    f = alvo if callable(alvo) else (lambda s: V(alvo, float))
    return AT.seguir(Pc, f, tl, xf, yf, lerp(z0, z1, k), atraso=atraso)


def alvo_rig(Pc, P, pos, ponto, direcao=1):
    """Ponto do mundo → coordenadas do rig (H) relativas aos pés: para a IK alcançar um objeto do cenário."""
    pf = ET.projetar(Pc, tuple(pos)); ptp = ET.projetar(Pc, (pos[0], pos[1], pos[2] + AE.altura(P)))
    u = (pf[1] - ptp[1]) / P.altura_H; pp = ET.projetar(Pc, tuple(ponto))
    return ((pp[0] - pf[0]) / u * direcao, (pp[1] - pf[1]) / u)


def bracos_cima(P, v, t, ab=150, ante=25):
    return pose(P, v, t, braco_d=ab, antebraco_d=ante, braco_e=-ab, antebraco_e=-ante)


def espreguicar(P, v, t, tl):
    """Espreguiçar: os dois braços sobem, o tronco estica e volta (bocejo)."""
    k = math.sin(math.pi * min(1.0, tl / 1.6)); ab = 40 + 120 * k
    return pose(P, v, t, braco_d=ab, antebraco_d=30 * k, braco_e=-ab, antebraco_e=-30 * k, tronco=-4 * k, cabeca=-8 * k,
                raiz=[0.0, -0.03 * k])


def sentado_cama(P, v, t, assento_m=0.5):
    p = PO.sentado(P, "perfil" if v == "perfil" else v)
    u = AE.altura(P) / P.altura_H
    if v == "perfil":
        p["raiz"] = [0.0, P.H.PROP["barra_camisa"] - assento_m / u]
    return AE.parado(P, v, t, base=p)


def voo(nome, v, t):
    return VO.pose_voo(nome, v, t)


VOO_INCL = VO.INCLINACAO



def fx(est, f):
    est.setdefault("fx", []).append(f); return est


def chao(est, f):
    est.setdefault("chao", []).append(f); return est


# ======================================================================= ajudantes da Parte 2
def deitar(st, giro, Pc=None):
    """Personagem caído: o desenho gira em torno da pelve (giro em graus, + = cai para trás) e desce até o chão."""
    P = st["P"]; u = AE.altura(P) / P.altura_H
    st["incl"] = giro; k = abs(math.sin(math.radians(giro)))
    st["pos"] = V(st["pos"], float) - [0, 0, (P.H.PROP["barra_camisa"] - st["pose"].get("raiz", [0, 0])[1] - 0.32) * u * k]
    st["deitado"] = k; return st


def arremesso(P, Pc, ini, fim, t0, dur, tl, giro_fim=-90, altura=0.9, vista="perfil", direcao=1, rosto="medo"):
    """Arremessado: voo balístico de ini até fim, girando, e cai deitado (com quique)."""
    u = min(1.0, max(0.0, (tl - t0) / dur)); pos = lerp(V(ini, float), V(fim, float), saida(u))
    pos = pos + [0, 0, altura * 4 * u * (1 - u)]
    trj = tr(P, Pc, pos, vista, direcao, rosto)
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(P, v, t, braco_d=-120, antebraco_d=-30, braco_e=110, antebraco_e=30, coxa_d=-30, canela_d=40, coxa_e=10, canela_e=30), ease=0.05)
    st = ator(trj, tl)
    if tl >= t0:
        g = giro_fim * min(1.0, u * 1.1) + (8 * math.sin(math.pi * min(1.0, (tl - t0 - dur) / 0.25)) if tl > t0 + dur else 0.0)
        deitar(st, g)
    return st


def caido(P, Pc, pos, tl, giro=-90, rosto="dormindo", levanta=None, vista="perfil", direcao=1):
    """Deitado no chão; com 'levanta' (instante), apoia e se levanta em 0,6 s."""
    trj = tr(P, Pc, pos, vista, direcao, rosto)
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(P, v, t, braco_d=-150, antebraco_d=-20, braco_e=160, antebraco_e=10, coxa_d=-15, canela_d=20), ease=0.05)
    st = ator(trj, tl)
    k = 1.0 if levanta is None else 1.0 - suave((tl - levanta) / 0.6)
    if k > 0.01:
        deitar(st, giro * k)
    return st


def peito(X, i, r, k, t):
    """Luz vermelha no peito do ator i."""
    st, x, y, tam = X.ator_px(i); P = st["P"]; u = tam / P.altura_H
    yc = y - (P.H.PROP["ombro"] - 0.45) * u
    G6.luz_peito(X.cv, x + (0.05 * u if st["vista"] == "tres_quartos" else 0.0) * st["direcao"], yc, r * u / 60, k, t)


CEN_V = (0.3, 15.0, 0.0)
CEN_K = {"H": (-1.3, 9.0, 0.0), "J": (1.5, 9.2, 0.0), "D": (0.1, 8.4, 0.0)}
CHAO_K = {"H": (-1.0, 7.0, 0.0), "J": (1.1, 7.3, 0.0), "D": (0.1, 6.4, 0.0)}   # onde caem depois do 1º arremesso
LONGE_K = {"H": (-1.4, 5.6, 0.0), "J": (1.4, 6.1, 0.0), "D": (0.0, 5.0, 0.0)}  # depois da explosão roxa
PORTAL_T = (0.6, 42.0, 24.0)                                                    # o portal no céu (mundo)


def _vil(Pc, tl, rosto="sorriso_mau", vista="frente", direcao=1, fn=None, pos=CEN_V):
    trj = tr(VI, Pc, pos, vista, direcao, rosto)
    if fn:
        trj.faz(tipo="funcao", t0=0.0, fn=fn, ease=0.3)
    return trj


def _kids(Pc, tl, posd=CEN_K, rostos=("medo", "medo", "medo"), vista="costas", fns=None, direcoes=(1, 1, 1)):
    out = []
    for (P, k), r, dr in zip(((HE, "H"), (JU, "J"), (DA, "D")), rostos, direcoes):
        trj = tr(P, Pc, posd[k], vista, dr, r)
        if fns and fns.get(k):
            trj.faz(tipo="funcao", t0=0.0, fn=fns[k], ease=0.25)
        out.append(trj)
    return out


# ======================================================================= 1. presos e derrubados
def P00(tl, d):   # título "PARTE 2 — O VERDADEIRO DONO DOS PODERES" (cartela sobre a silhueta)
    return dict(insert=lambda t: G6.cartela_titulo(t, tl / d), sem_legenda=True)


def P00b(tl, d):   # corte em "DONO": os olhos da silhueta, de perto
    return dict(insert=lambda t: G6.cartela_olhos(t, tl / d), sem_legenda=True)


def P01(tl, d):   # "A energia misteriosa envolveu Heitor, Jubileu e Davi.": os três na espiral, flutuando
    Pc = placa("CEN_a")
    kids = _kids(Pc, tl, rostos=("medo", "medo", "medo"), vista="frente", fns={
        k: (lambda v, t, tl_, P=P, i=i: pose(P, v, t, braco_d=75 + 25 * math.sin(tl_ * 9 + i), antebraco_d=40, braco_e=-75 - 25 * math.sin(tl_ * 8 + i), antebraco_e=-40))
        for i, (k, P) in enumerate((("H", HE), ("J", JU), ("D", DA)))})
    sts = []
    for x in kids:
        st = ator(x, tl); st["pos"] = st["pos"] + [0, 0, 0.35 + 0.05 * math.sin(tl * 2)]; sts.append(st)
    est = dict(placa="CEN_a", cam=cam(Pc, (0.1, 9.0, 1.1), tl, d, 1.3, 1.6, curva=suave), atores=sts, hora="escuro", luz_roxa=1.0)
    return fx(est, lambda cv, X: [X.espiral_ator(i, tl + 3, 1.0) for i in range(3)])


def _close_espiral(P, idx, nome):
    def f(tl, d):
        est = P01(tl + 0.5 * idx, d)
        pos = CEN_K["HJD"[idx]]
        est["cam"] = cam(placa("CEN_a"), (pos[0], pos[1], 1.3), tl, d, 2.4, 2.7)
        est["rotulo_ator_i"] = (idx, nome, (tl - 0.05) / 0.25)
        return est
    return f


P01h = _close_espiral(HE, 0, "HEITOR"); P01j = _close_espiral(JU, 1, "JUBILEU"); P01d = _close_espiral(DA, 2, "DAVI")


def P02(tl, d):   # "Em segundos, os três foram arremessados contra o chão!": caem com impacto (vista alta)
    Pc = placa("CEN_alto"); te = wl("P02", "arremessados")
    sts = []
    for i, (P, k, dr) in enumerate(((HE, "H", -1), (JU, "J", 1), (DA, "D", 1))):
        ini = V(CEN_K[k]) + [0, 0, 0.35]
        sts.append(arremesso(P, Pc, ini, CHAO_K[k], te + 0.05 * i, 0.45, tl, giro_fim=-90 * dr, altura=0.6, direcao=dr))
    est = dict(placa="CEN_alto", cam=cam(Pc, (0.0, 8.0, 0.0), tl, d, 1.25, 1.45, curva=saida), atores=sts, hora="escuro",
               tremida=(te + 0.45, te + 1.0), tremida_forca=1.6, impacto=(te + 0.45, tl))
    for k in "HJD":
        fx(est, lambda cv, X, k=k: X.poeira_mundo(CHAO_K[k], tl, max(0.0, 1 - (tl - te - 0.45) / 1.0) if tl > te + 0.45 else 0.0))
    return est


def lancar_frente(P, v, t, k, **extra):
    """Braço da frente estendido PARA ONDE O PERSONAGEM OLHA (no 3/4, para a esquerda da tela), palma aberta: antes o braço
    atravessava o corpo para o outro lado."""
    p = pose(P, v, t, **extra); hH = P.altura_H
    M = P.H.esqueleto(p, v); o = M["braco_d"].mapXY(0, 0)
    alvo_m = (o.x() - 0.9 * P.H.OSS["braco"] * 1.9 * k - 0.05, o.y() + (1 - k) * 1.3 * P.H.OSS["braco"])
    P.G.ik_braco(p, v, "d", alvo_m, cotovelo=None); p["mao_vista_d"] = "palma"; p["dedos_d"] = P.G.mao("aberta")
    return p


def olhar_mao(P, v, t, **extra):
    """Traz a mão para perto do rosto, do próprio lado, para olhar a palma (o poder falhou)."""
    p = pose(P, v, t, **extra)
    M = P.H.esqueleto(p, v); o = M["braco_d"].mapXY(0, 0)
    P.G.ik_braco(p, v, "d", (o.x() - 0.35 * P.H.OSS["braco"], o.y() - 0.15 * P.H.OSS["braco"]), cotovelo=None); p["mao_vista_d"] = "palma"
    return p


def P03(tl, d):   # "Heitor tentou lançar uma descarga elétrica, mas nada aconteceu.": a mão estende; só fumacinha
    Pc = placa("CEN_b"); pos = (-0.6, 12.6, 0.0); tn = wl("P03", "nada")
    trj = tr(HE, Pc, pos, "tres_quartos", 1, "bravo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: lancar_frente(HE, v, t, suave(tl_ / 0.4), raiz=[0.0, 0.25 * (1 - suave(tl_ / 0.5))], tronco=10), ease=0.2)
    trj.faz(tipo="funcao", t0=tn + 0.2, fn=lambda v, t, tl_: olhar_mao(HE, v, t, cabeca=10), ease=0.35)
    trj.rosto(0.0, "bravo").rosto(tn, "surpresa", (0.6, 0.4)).rosto(tn + 0.7, "preocupacao", (0.6, 0.4))
    est = dict(placa="CEN_b", cam=cam(Pc, (pos[0], pos[1], 0.95), tl, d, 1.2, 1.45), atores=[ator(trj, tl)], hora="escuro")
    fx(est, lambda cv, X: X.arcos_mao(0, "d", 30, tl, max(0.0, 0.6 - abs(tl - tn + 0.5) / 0.4)))
    return fx(est, lambda cv, X: X.falha_mao(0, "d", tl, 1.0 if tl > tn - 0.1 else 0.0))


def P04(tl, d):   # "Jubileu tentou levantar uma enorme rocha, mas a terra não respondeu.": força, a pedra treme e afunda
    Pc = placa("CEN_b"); pos = (-0.3, 12.4, 0.0); tn = wl("P04", "respondeu")
    trj = tr(JU, Pc, pos, "frente", 1, "bravo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(JU, v, t, braco_d=40 + 100 * suave(tl_ / 0.8), antebraco_d=30, braco_e=-40 - 100 * suave(tl_ / 0.8), antebraco_e=-30,
                                                             dedos_d=JU.G.mao("punho"), dedos_e=JU.G.mao("punho"), raiz=[0.0, 0.12], tremer=1.0), ease=0.2)
    trj.faz(tipo="funcao", t0=tn, fn=lambda v, t, tl_: pose(JU, v, t, braco_d=15, braco_e=-15, cabeca=12, tronco=6), ease=0.4)
    trj.rosto(0.0, "bravo").rosto(tn - 0.2, "surpresa").rosto(tn + 0.5, "triste")
    est = dict(placa="CEN_b", cam=cam(Pc, (pos[0], pos[1], 0.7), tl, d, 1.3, 1.55), atores=[ator(trj, tl)], hora="escuro")

    def pedra(cv, X):
        k = 0.25 * suave(tl / 0.9) * (1 - suave((tl - tn) / 0.4)); b = X.tela((pos[0] + 0.9, pos[1] - 0.4, 0.0))
        top = X.tela((pos[0] + 0.9, pos[1] - 0.4, 0.15 + k))
        hp = b[1] - top[1]; X.pedra(b[0] + 3 * math.sin(tl * 40), b[1], hp * 2.4, hp, semente=77)
    return chao(est, pedra)


def P05(tl, d):   # "E Davi tentou voar, mas perdeu completamente seus poderes!": pula, cai sentado
    Pc = placa("CEN_b"); pos = (0.0, 12.4, 0.0); tp = wl("P05", "perdeu")
    trj = tr(DA, Pc, pos, "frente", 1, "bravo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: voo("impulso", v, t), ease=0.2)
    trj.faz(tipo="pulo", t0=0.35, dur=0.55, altura=0.45, bracos=20)
    trj.faz(tipo="funcao", t0=0.95, fn=lambda v, t, tl_: dict(PO.sentado(DA, v), braco_d=40, antebraco_d=20, braco_e=-40, antebraco_e=-20), ease=0.12)
    trj.rosto(0.0, "bravo").rosto(0.8, "surpresa").rosto(tp, "triste")
    est = dict(placa="CEN_b", cam=cam(Pc, (pos[0], pos[1], 0.9), tl, d, 1.15, 1.35), atores=[ator(trj, tl)], hora="escuro", tremida=(0.95, 1.2))
    return fx(est, lambda cv, X: X.poeira_mundo(pos, tl, max(0.0, 1 - (tl - 0.95) / 0.8) if tl > 0.95 else 0.0))


# ======================================================================= 2. o vilão e o segredo
def V06(tl, d):   # "O homem da armadura começou a liberar uma energia roxa cada vez mais intensa."
    Pc = placa("CEN_b"); k = suave(tl / d)
    trj = _vil(Pc, tl, "ameaca", fn=lambda v, t, tl_: pose(VI, v, t, braco_d=35 + 20 * suave(tl_ / 1.5), antebraco_d=40, braco_e=-35 - 20 * suave(tl_ / 1.5), antebraco_e=-40,
                                                            dedos_d=VI.G.mao("aberta"), dedos_e=VI.G.mao("aberta")))
    est = dict(placa="CEN_b", cam=cam(Pc, (CEN_V[0], CEN_V[1], 1.4), tl, d, 1.35, 1.85, curva=suave), atores=[ator(trj, tl)], hora="escuro",
               brilho_armadura=1.0 + 2.0 * k, luz_roxa=0.4 + 0.8 * k, tremida=(d * 0.6, d), tremida_forca=0.4 * k)
    return fx(est, lambda cv, X: (X.aura_ator(0, tl, 0.4 + 0.8 * k), X.orbe_mao(0, "d", 30 + 30 * k, tl, k), X.orbe_mao(0, "e", 30 + 30 * k, tl + 0.3, k)))


def V07(tl, d):   # "Ele revelou que havia criado os poderes dos três": fala andando entre eles
    Pc = placa("CEN_alto"); ini = V(CEN_V); fim = V([0.1, 11.0, 0.0]); L = float(np.linalg.norm(fim - ini))
    trj = tr(VI, Pc, ini, "frente", 1, "sorriso_mau")
    trj.faz(tipo="andar", t0=0.0, dur=min(d, L / AE.vel(VI, "caminhada")), vista="frente", eixo_vet=(fim - ini) / L, sentido=1)
    kids = [caido(P, Pc, CHAO_K[k], tl, giro=-90 * dr, rosto="medo", levanta=0.2, vista="frente") for P, k, dr in ((HE, "H", -1), (JU, "J", 1), (DA, "D", 1))]
    return dict(placa="CEN_alto", cam=cam(Pc, lambda s: trj.estado(s)["pos"] + [0, 0, 1.0], tl, d, 1.35, 1.6, atraso=0.3), atores=[ator(trj, tl)] + kids, hora="escuro",
                brilho_armadura=1.5)


def V07b(tl, d):  # "como parte de um experimento": o holograma
    cab = [lambda cv, x, y, tam, P=P: P.H.desenhar(cv, x, y + tam * 3.0, tam * 4.0, vista="frente", rosto="surpresa") for P in (HE, JU, DA)]
    return dict(insert=lambda t: G6.insert_experimento(t, tl / (d * 0.7), cab))


def V08(tl, d):   # "Mas existia um segredo que eles ainda não conheciam...": os três se olham; câmera lenta aproximando
    Pc = placa("CEN_a")
    kids = _kids(Pc, tl, posd=CHAO_K, rostos=("preocupacao", "pensativo", "preocupacao"), vista="tres_quartos", direcoes=(1, -1, -1))
    for x, o in zip(kids, ((0.8, 0.0), (-0.8, 0.0), (-0.6, 0.0))):
        x.rosto(0.0, x.rostos[0][1], o)
    return dict(placa="CEN_a", cam=cam(Pc, (0.1, 6.9, 1.0), tl, d, 1.15, 1.45, curva=suave), atores=[ator(x, tl) for x in kids], hora="escuro", luz_roxa=0.4)


def V09(tl, d):   # "Os poderes estavam conectados!": as três esferas ligadas
    return dict(insert=lambda t: G6.insert_conexao(t, tl / d))


def V10(tl, d):   # "E quanto mais os três permanecessem juntos, mais fortes ficariam.": se aproximam; as mãos acendem
    Pc = placa("CEN_a"); k = suave(tl / d)
    posd = {kk: tuple(lerp(V(CHAO_K[kk]), V([0.0, 6.9, 0.0]) + V([{"H": -0.8, "J": 0.8, "D": 0.0}[kk], 0, 0]), 0.6 * k)) for kk in "HJD"}
    kids = _kids(Pc, tl, posd=posd, rostos=("bravo", "bravo", "bravo"), vista="frente", fns={
        "H": lambda v, t, tl_: pose(HE, v, t, braco_e=-60, antebraco_e=-60, dedos_e=HE.G.mao("punho")),
        "J": lambda v, t, tl_: pose(JU, v, t, braco_d=60, antebraco_d=60, dedos_d=JU.G.mao("punho")),
        "D": lambda v, t, tl_: pose(DA, v, t, braco_d=50, antebraco_d=40, braco_e=-50, antebraco_e=-40, dedos_d=DA.G.mao("punho"), dedos_e=DA.G.mao("punho"))})
    est = dict(placa="CEN_a", cam=cam(Pc, (0.0, 6.9, 0.95), tl, d, 1.3, 1.65), atores=[ator(x, tl) for x in kids], hora="escuro")
    return fx(est, lambda cv, X: (X.arcos_mao(0, "e", 24, tl, k), X.aura_ator(1, tl, 0.6 * k, 0xFFC08A4A), X.aura_ator(2, tl, 0.6 * k, 0xFFF4F7FF)))


# ======================================================================= 3. o contra-ataque
def K11(tl, d):   # "Heitor, determinado a não desistir, começou a liberar pequenas faíscas pelas mãos."
    Pc = placa("CEN_b"); pos = (-0.5, 12.4, 0.0); k = suave(tl / d)
    trj = tr(HE, Pc, pos, "frente", 1, "bravo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: ik(HE, v, t, {"d": (-0.5, -2.6 + 0.04 * math.sin(tl_ * 7)), "e": (0.5, -2.6 + 0.04 * math.sin(tl_ * 7 + 1))}, "aberta",
                                                           raiz=[0.0, 0.1 * k]), ease=0.3)
    trj.rosto(0.0, "triste").rosto(0.6, "bravo")
    est = dict(placa="CEN_b", cam=cam(Pc, (pos[0], pos[1], 1.05), tl, d, 1.35, 1.8, curva=suave), atores=[ator(trj, tl)], hora="escuro", luz_raio=0.5 * k)
    return fx(est, lambda cv, X: (X.arcos_mao(0, "d", 18 + 28 * k, tl, 0.3 + 0.7 * k, n=2 + int(4 * k)), X.arcos_mao(0, "e", 18 + 28 * k, tl + 0.4, 0.3 + 0.7 * k, n=2 + int(4 * k))))


def agachar_maos_chao(P, v, t, k):
    """Agacha com os joelhos PARA FORA (antes ficavam para dentro) e leva cada mão para o chão do PRÓPRIO lado (antes as
    mãos se cruzavam na frente do corpo)."""
    sj = -1 if v == "costas" else 1      # de costas o lado das pernas inverte: sem isso os joelhos se cruzavam
    p = pose(P, v, t, raiz=[0.0, 0.55 * k], coxa_d=22 * k * sj, canela_d=-44 * k * sj, coxa_e=-22 * k * sj, canela_e=44 * k * sj, tronco=0, cabeca=-8 * k)
    if k > 0:
        hH = P.altura_H
        for l in "de":
            sx = -P.G.lado_tela(v, l)
            alvo_m = (sx * (0.3 + 0.25 * k), -(hH * 0.55) * (1 - k) - 0.25 * k)
            P.G.ik_braco(p, v, l, alvo_m, cotovelo=None); p[f"dedos_{l}"] = P.G.mao("aberta")
    return p


def K12(tl, d):   # "Jubileu percebeu e colocou as mãos no chão,": ajoelha, mãos no asfalto
    Pc = placa("CEN_b"); pos = (-0.3, 12.2, 0.0); tc = wl("K12", "colocou")
    trj = tr(JU, Pc, pos, "frente", 1, "pensativo")
    trj.faz(tipo="funcao", t0=tc, fn=lambda v, t, tl_: agachar_maos_chao(JU, v, t, suave(tl_ / 0.4)), ease=0.15)
    trj.rosto(0.0, "pensativo", (-0.6, 0.0)).rosto(tc, "bravo", (0.0, 0.8))
    est = dict(placa="CEN_b", cam=cam(Pc, (pos[0], pos[1], 0.6), tl, d, 1.3, 1.55), atores=[ator(trj, tl)], hora="escuro", tremida=(tc + 0.4, d), tremida_forca=0.5)
    return chao(est, lambda cv, X: X.rachaduras((pos[0], pos[1] + 0.3, 0.0), 1.2, suave((tl - tc - 0.3) / 0.5), 21))


def K13(tl, d):   # "fazendo uma enorme rachadura surgir debaixo dos pés do vilão.": a rachadura corre até ele; ele tropeça
    Pc = placa("CEN_alto"); te = wl("K13", "rachadura")
    vil = _vil(Pc, tl, "convencido")
    vil.faz(tipo="funcao", t0=te + 0.4, fn=lambda v, t, tl_: pose(VI, v, t, braco_d=70 + 50 * math.sin(tl_ * 9), antebraco_d=20, braco_e=-70 - 50 * math.sin(tl_ * 8),
                                                                  antebraco_e=-20, tronco=12 * math.sin(tl_ * 6), raiz=[0.05 * math.sin(tl_ * 7), 0.08]), ease=0.1)
    vil.rosto(0.0, "convencido").rosto(te + 0.45, "surpresa")
    ju = tr(JU, Pc, (-0.3, 11.4, 0.0), "costas", 1, None)
    ju.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: agachar_maos_chao(JU, v, t, 1.0), ease=0.05)
    est = dict(placa="CEN_alto", cam=cam(Pc, (0.0, 13.2, 0.3), tl, d, 1.45, 1.7), atores=[ator(vil, tl), ator(ju, tl)], hora="escuro", tremida=(te + 0.3, d), tremida_forca=0.7)
    k = suave((tl - te + 0.2) / 0.7)
    chao(est, lambda cv, X: X.rachadura_linha((-0.3, 11.8, 0.0), CEN_V, k, 31))
    return chao(est, lambda cv, X: X.rachaduras(CEN_V, 1.4, suave((tl - te - 0.3) / 0.4), 33))


def K14(tl, d):   # "Davi aproveitou a distração, recuperou sua capacidade de voar": decola; anel de vento
    Pc = placa("CEN_b"); pos = (0.1, 12.2, 0.0); tv = wl("K14", "voar")
    trj = tr(DA, Pc, pos, "frente", 1, "bravo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: voo("impulso", v, t) if tl_ > tv - 0.4 else AE.parado(DA, v, t), ease=0.2)
    trj.rosto(0.0, "pensativo").rosto(tv - 0.5, "bravo")
    h = max(0.0, tl - (tv - 0.3)) ** 1.5 * 2.2
    st = ator(trj, tl); st["pos"] = st["pos"] + [0, 0, h]
    est = dict(placa="CEN_b", cam=cam(Pc, lambda s: V(pos) + [0, 0, 1.0 + 0.7 * max(0.0, s - (tv - 0.3)) ** 1.5 * 2.2], tl, d, 1.2, 1.05, yf=0.42, atraso=0.15), atores=[st], hora="escuro")
    chao(est, lambda cv, X: X.anel(pos, 1.1, (tl - tv + 0.3) / 0.7))
    return fx(est, lambda cv, X: X.vento_ator(0, tl, (0, 1), min(1.0, h)))


def K15(tl, d):   # "e atacou por cima!": mergulha e acerta o vilão (quadro de impacto)
    Pc = placa("CEN_alto"); ti = min(d - 0.3, 0.9)
    ini = V([-3.5, 11.0, 6.0]); alvo = V([CEN_V[0] - 0.3, CEN_V[1], 1.4]); k = suave(min(1.0, tl / ti))
    posd = lerp(ini, alvo, k)
    dv = tr(DA, Pc, posd, "perfil", 1, "bravo")
    dv.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: voo("cruzeiro", v, t), ease=0.01)
    sd = ator(dv, tl); sd["incl"] = 40 + 30 * k
    if tl > ti:
        sd["pos"] = alvo + [-0.6 * suave((tl - ti) / 0.4), 0, 0.4 * math.sin(math.pi * min(1, (tl - ti) / 0.4))]
    vil = _vil(Pc, tl, "convencido")
    vil.rosto(0.0, "convencido", (-0.8, -0.6)).rosto(ti, "medo")
    sv = ator(vil, tl)
    if tl > ti:
        sv["pos"] = V(CEN_V) + [0.0, 0.5 * saida((tl - ti) / 0.5), 0.0]
    est = dict(placa="CEN_alto", cam=cam(Pc, (CEN_V[0] - 0.4, CEN_V[1], 1.4), tl, d, 1.5, 1.8, curva=saida), atores=[sv, sd], hora="escuro",
               tremida=(ti, ti + 0.5), tremida_forca=1.4, impacto=(ti, tl))
    return fx(est, lambda cv, X: X.vento_ator(1, tl, (-0.7, -0.7), 1.0 if tl < ti else 0.0))


def K16(tl, d):   # "Pela primeira vez, o homem da armadura foi obrigado a recuar.": cambaleia para trás
    Pc = placa("CEN_b"); ini = V(CEN_V) + [0, 0.5, 0]
    trj = tr(VI, Pc, ini, "frente", 1, "bravo")
    trj.faz(tipo="andar", t0=0.0, dur=min(d, 1.4), vista="frente", eixo="fundo", sentido=1, para_tras=False)
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(VI, v, t, braco_d=-60, antebraco_d=-90, mao_vista_d="palma", braco_e=40, antebraco_e=30, tronco=-8), ease=0.3)
    trj.rosto(0.0, "surpresa").rosto(0.8, "bravo")
    est = dict(placa="CEN_b", cam=cam(Pc, lambda s: trj.estado(s)["pos"] + [0, 0, 1.6], tl, d, 1.55, 1.8, atraso=0.3), atores=[ator(trj, tl)], hora="escuro",
               brilho_armadura=0.8)
    return fx(est, lambda cv, X: X.faiscas_ator(0, tl, 1.0))


def K17(tl, d):   # "Mas a vitória durou pouco.": comemoram... e a luz roxa sobe atrás deles
    Pc = placa("CEN_a")
    posd = {kk: tuple(V(CHAO_K[kk]) + [0, 0.5, 0]) for kk in "HJD"}
    kids = _kids(Pc, tl, posd=posd, rostos=("alegria", "alegria", "alegria"), vista="frente")
    for i, x in enumerate(kids):
        x.faz(tipo="pulo", t0=0.05 + 0.08 * i, dur=0.45, altura=0.3, punhos=True)
        x.rosto(0.0, "alegria").rosto(d * 0.65, "surpresa", (0.0, -0.4))
    k = suave((tl - d * 0.55) / (d * 0.4))
    return dict(placa="CEN_a", cam=cam(Pc, (0.0, 7.4, 1.0), tl, d, 1.15, 1.35), atores=[ator(x, tl) for x in kids], hora="escuro", luz_roxa=0.3 + 1.0 * k)


def K18(tl, d):   # "Ele levantou os braços e liberou uma gigantesca explosão de energia roxa": braços para o alto
    Pc = placa("CEN_b"); te = wl("K18", "explosão")
    trj = _vil(Pc, tl, "ameaca", fn=lambda v, t, tl_: pose(VI, v, t, braco_d=40 + 125 * suave((tl_ - 0.1) / 0.5), antebraco_d=20, braco_e=-40 - 125 * suave((tl_ - 0.1) / 0.5),
                                                            antebraco_e=-20, dedos_d=VI.G.mao("punho"), dedos_e=VI.G.mao("punho")))
    trj.rosto(0.0, "bravo").rosto(0.6, "ameaca", None, {"abertura": 0.8})
    est = dict(placa="CEN_b", cam=cam(Pc, (CEN_V[0], CEN_V[1] + 0.5, 1.8), tl, d, 1.4, 1.25, curva=saida), atores=[ator(trj, tl)], hora="escuro",
               brilho_armadura=3.0, luz_roxa=1.2, tremida=(te, d), tremida_forca=1.5)
    return fx(est, lambda cv, X: (X.orbe_mao(0, "d", 60, tl, suave(tl / 0.6)), X.orbe_mao(0, "e", 60, tl + 0.2, suave(tl / 0.6)),
                                  X.onda_ator(0, (tl - te) / 0.9)))


def K19(tl, d):   # "lançando os três amigos para longe.": voam para trás e caem (vista alta)
    Pc = placa("CEN_alto")
    sts = []
    for i, (P, k, dr) in enumerate(((HE, "H", -1), (JU, "J", 1), (DA, "D", 1))):
        ini = V(CHAO_K[k]) + [0, 0.5, 0]
        sts.append(arremesso(P, Pc, ini, V(LONGE_K[k]) + [0, 1.4, 0], 0.0 + 0.06 * i, 0.7, tl, giro_fim=-90 * dr, altura=1.4, direcao=dr))
    est = dict(placa="CEN_alto", cam=cam(Pc, (0.0, 6.0, 0.0), tl, d, 1.15, 1.0, curva=saida), atores=sts, hora="escuro", luz_roxa=max(0.0, 1.0 - tl),
               tremida=(0.7, 1.2), tremida_forca=1.4, impacto=(0.0, tl))
    fx(est, lambda cv, X: G6.onda_roxa(cv, *X.tela((CEN_V[0], CEN_V[1], 1.2)), 140, 0.4 + tl / 1.2))
    for k in "HJD":
        fx(est, lambda cv, X, k=k: X.poeira_mundo(tuple(V(LONGE_K[k]) + [0, 1.4, 0]), tl, max(0.0, 1 - (tl - 0.75) / 1.0) if tl > 0.75 else 0.0))
    return est


# ======================================================================= 4. o plano e o portal
def L20(tl, d):   # "Foi então que revelou seu verdadeiro plano.": anda até eles, imponente (câmera baixa)
    Pc = placa("CEN_a"); ini = V([0.3, 12.0, 0.0]); fim = V([0.3, 9.6, 0.0])
    trj = tr(VI, Pc, ini, "frente", 1, "sorriso_mau")
    trj.faz(tipo="andar", t0=0.0, dur=min(d, 2.4 / AE.vel(VI, "caminhada")), vista="frente", eixo_vet=(fim - ini) / 2.4, sentido=1)
    kids = [caido(P, Pc, LONGE_K[k], tl, giro=-90 * dr, rosto="medo", levanta=None, vista="perfil", direcao=dr) for P, k, dr in ((HE, "H", -1), (JU, "J", 1), (DA, "D", 1))]
    return dict(placa="CEN_a", cam=cam(Pc, lambda s: trj.estado(s)["pos"] + [0, 0, 1.5], tl, d, 1.25, 1.5, atraso=0.4), atores=[ator(trj, tl)] + kids, hora="escuro",
                brilho_armadura=1.5)


def L21(tl, d):   # "Ele precisava dos poderes de Heitor, Jubileu e Davi para abrir um portal": suga a energia dos três
    Pc = placa("CEN_alto"); k = suave(tl / d)
    vil = _vil(Pc, tl, "ameaca", pos=(0.3, 9.6, 0.0), fn=lambda v, t, tl_: pose(VI, v, t, braco_d=-150, antebraco_d=-10, mao_vista_d="palma", dedos_d=VI.G.mao("aberta")))
    kids = [caido(P, Pc, LONGE_K[kk], tl, giro=-90 * dr, rosto="medo", vista="perfil", direcao=dr) for P, kk, dr in ((HE, "H", -1), (JU, "J", 1), (DA, "D", 1))]
    est = dict(placa="CEN_alto", cam=cam(Pc, (0.2, 6.6, 0.2), tl, d, 1.0, 1.15), atores=[ator(vil, tl)] + kids, hora="escuro", brilho_armadura=2.0)
    return fx(est, lambda cv, X: X.drenar(0, [1, 2, 3], tl, k))


def L22(tl, d):   # "e libertar uma criatura que estava presa há milhares de anos.": o insert da criatura presa
    return dict(insert=lambda t: G6.insert_prisao(t, tl / d))


def L23(tl, d):   # "De repente, o céu começou a escurecer.": câmera baixa olhando o céu, que fica preto
    Pc = placa("CEN_ceu"); k = suave(tl / (d * 0.8))
    return dict(placa="CEN_ceu", cam=cam(Pc, (0.6, 40.0, 24.0), tl, d, 1.0, 1.2, yf=0.35), atores=[], hora="escuro", ceu_escuro=k, cena_anima=True,
                relampago=(tl * 1.7) % 1.0)


def L24(tl, d):   # "Uma enorme rachadura roxa surgiu entre as nuvens,": a fenda abre
    Pc = placa("CEN_ceu"); k = saida(tl / (d * 0.7))
    est = dict(placa="CEN_ceu", cam=cam(Pc, (0.6, 40.0, 24.0), tl, d, 1.2, 1.45, yf=0.35), atores=[], hora="escuro", ceu_escuro=1.0, cena_anima=True,
               tremida=(0.0, 0.6), tremida_forca=0.6)
    return fx(est, lambda cv, X: X.portal(k, tl))


def L24b(tl, d):  # "iluminando toda a cidade.": a cidade inteira tingida de roxo
    Pc = placa("CEN_longe")
    est = dict(placa="CEN_longe", cam=cam(Pc, (2.0, 70.0, 16.0), tl, d, 1.0, 1.2, curva=suave), atores=[], hora="escuro", cena_anima=True, ceu_escuro=1.0,
               luz_roxa=1.4)
    return fx(est, lambda cv, X: X.portal_mundo((2.0, 85.0, 34.0), 0.8, tl, escala=0.9))


def L25(tl, d):   # "E uma sombra gigantesca começou a aparecer do outro lado do portal.": a silhueta surge na fenda
    Pc = placa("CEN_ceu"); k = suave(tl / (d * 0.8))
    est = dict(placa="CEN_ceu", cam=cam(Pc, (0.6, 40.0, 26.0), tl, d, 1.5, 2.0, yf=0.35, curva=suave), atores=[], hora="escuro", ceu_escuro=1.0, cena_anima=True)
    return fx(est, lambda cv, X: X.portal(1.0, tl, sombra=k))


def L26(tl, d):   # "O vilão parecia finalmente ter conseguido o que queria.": braços abertos, rindo, contra a luz do portal
    Pc = placa("CEN_b")
    trj = _vil(Pc, tl, "ameaca", fn=lambda v, t, tl_: pose(VI, v, t, braco_d=110, antebraco_d=10, braco_e=-110, antebraco_e=-10, dedos_d=VI.G.mao("aberta"),
                                                            dedos_e=VI.G.mao("aberta"), cabeca=-10 + 4 * math.sin(tl_ * 10), raiz=[0.0, 0.03 * abs(math.sin(tl_ * 10))]), pos=(0.3, 12.5, 0.0))
    trj.rosto(0.0, "ameaca", None, {"abertura": 0.9})
    est = dict(placa="CEN_b", cam=cam(Pc, (0.3, 12.5, 1.6), tl, d, 1.35, 1.6, curva=suave), atores=[ator(trj, tl)], hora="escuro", brilho_armadura=2.0, luz_roxa=0.8,
               ceu_escuro=1.0, rolo=4.0)
    return fx(est, lambda cv, X: X.portal_mundo((0.6, 70.0, 15.0), 1.0, tl, sombra=1.0, escala=0.7))


def L27(tl, d):   # "Mas algo deu terrivelmente errado.": crash-zoom: os olhos vermelhos acendem na fenda
    Pc = placa("CEN_ceu"); k = saida(tl / 0.35)
    est = dict(placa="CEN_ceu", cam=cam(Pc, (0.6, 40.0, 25.0), tl, d, 1.6, 2.6, yf=0.35, curva=saida), atores=[], hora="escuro", ceu_escuro=1.0, cena_anima=True,
               tremida=(0.3, 0.8), tremida_forca=0.8)
    return fx(est, lambda cv, X: X.portal(1.0, tl, sombra=1.0, olhos=suave((tl - 0.3) / 0.3)))


# ======================================================================= 5. a mão gigante
def G28(tl, d):   # "Uma mão gigantesca atravessou o portal e agarrou o próprio homem da armadura!"
    Pc = placa("CEN_b"); ta = wl("G28", "agarrou")
    trj = _vil(Pc, tl, "ameaca", pos=(0.3, 12.5, 0.0), fn=lambda v, t, tl_: pose(VI, v, t, braco_d=110, antebraco_d=10, braco_e=-110, antebraco_e=-10))
    trj.rosto(0.0, "ameaca").rosto(ta - 0.4, "surpresa", (0.0, -1.0)).rosto(ta, "medo", (0.0, -1.0))
    sv = ator(trj, tl)
    if tl > ta:
        sv["pos"] = sv["pos"] + [0, 0, 0.5 * suave((tl - ta) / 0.6)]
    est = dict(placa="CEN_b", cam=cam(Pc, (0.3, 12.5, 2.0), tl, d, 1.2, 1.45, curva=saida), atores=[sv], hora="escuro", ceu_escuro=1.0, luz_roxa=0.8,
               tremida=(ta, ta + 0.6), tremida_forca=1.3, impacto=(ta, tl))
    k = saida(tl / max(0.1, ta))
    return fx(est, lambda cv, X: X.mao_sobre(0, k, suave((tl - ta + 0.15) / 0.3), tl))


def G29(tl, d):   # "Sua armadura começou a rachar": close, rachaduras brilhando, o núcleo falhando
    Pc = placa("CEN_b"); k = suave(tl / d)
    trj = _vil(Pc, tl, "medo", pos=(0.3, 12.5, 0.0), fn=lambda v, t, tl_: pose(VI, v, t, braco_d=80 + 30 * math.sin(tl_ * 11), antebraco_d=40, braco_e=-80 - 30 * math.sin(tl_ * 10),
                                                                                antebraco_e=-40, tremer=1.0))
    sv = ator(trj, tl); sv["pos"] = sv["pos"] + [0, 0, 0.5 + 0.3 * k]
    est = dict(placa="CEN_b", cam=cam(Pc, (0.3, 12.5, 1.9), tl, d, 1.25, 1.45), atores=[sv], hora="escuro", ceu_escuro=1.0, luz_roxa=0.6,
               brilho_armadura=1.0 - 0.8 * k + 0.6 * (int(tl * 12) % 2), tremida=(0.0, d), tremida_forca=0.5)
    return fx(est, lambda cv, X: (X.mao_sobre(0, 1.0, 1.0, tl), X.rachar(0, k)))


def G29b(tl, d):  # "enquanto ele era arrastado para dentro da abertura.": puxado para o céu, some na fenda
    Pc = placa("CEN_ceu"); k = suave(tl / (d * 0.85))
    est = dict(placa="CEN_ceu", cam=cam(Pc, (0.6, 40.0, 22.0), tl, d, 1.1, 1.35, yf=0.35), atores=[], hora="escuro", ceu_escuro=1.0, cena_anima=True)
    return fx(est, lambda cv, X: X.arrastado(k, tl))


# ======================================================================= 6. a criatura e a luz vermelha
def Z30(tl, d):   # "Heitor, Jubileu e Davi ficaram completamente paralisados diante daquela criatura."
    Pc = placa("CEN_a")
    posd = {kk: tuple(V(LONGE_K[kk]) + [0, 2.0, 0]) for kk in "HJD"}
    kids = _kids(Pc, tl, posd=posd, rostos=("medo", "medo", "medo"), vista="frente")
    for x in kids:
        x.rosto(0.0, "medo", (0.0, -1.0))
    est = dict(placa="CEN_a", cam=cam(Pc, (0.0, 6.0, 1.0), tl, d, 1.35, 1.75, curva=suave), atores=[ator(x, tl) for x in kids], hora="escuro", luz_roxa=0.7)
    return est


def Z30x(idx, nome):
    def f(tl, d):
        est = Z30(tl + 0.3 * idx, d); k = "HJD"[idx]; p = V(LONGE_K[k]) + [0, 2.0, 0]
        est["cam"] = cam(placa("CEN_a"), (p[0], p[1], 1.25), tl, d, 2.5, 2.8)
        return est
    return f


Z30h = Z30x(0, "HEITOR"); Z30j = Z30x(1, "JUBILEU"); Z30d = Z30x(2, "DAVI")


def Z31(tl, d):   # "Então, ela olhou diretamente para os três": os olhos descem o olhar (crash zoom)
    Pc = placa("CEN_ceu")
    est = dict(placa="CEN_ceu", cam=cam(Pc, (0.6, 40.0, 25.0), tl, d, 2.2, 2.9, yf=0.38, curva=saida), atores=[], hora="escuro", ceu_escuro=1.0, cena_anima=True)
    return fx(est, lambda cv, X: X.portal(1.0, tl, sombra=1.0, olhos=1.0, olhar_baixo=suave(tl / 0.6)))


def Z31b(tl, d):  # "e revelou que estava procurando por eles há muito tempo.": os três de costas, o portal enorme no alto
    Pc = placa("CEN_a")
    posd = {kk: tuple(V(LONGE_K[kk]) + [0, 2.0, 0]) for kk in "HJD"}
    kids = _kids(Pc, tl, posd=posd, rostos=(None, None, None), vista="costas")
    est = dict(placa="CEN_a", cam=cam(Pc, (0.0, 12.0, 4.0), tl, d, 1.0, 1.2, yf=0.5, curva=suave), atores=[ator(x, tl) for x in kids], hora="escuro", luz_roxa=0.8,
               ceu_escuro=1.0)
    return fx(est, lambda cv, X: X.portal_mundo(PORTAL_T, 1.0, tl, sombra=1.0, olhos=1.0, escala=0.9))


def _luz(idx, rosto_seq, olhar_peito=True):
    def f(tl, d):
        Pc = placa("CEN_a"); k = "HJD"[idx]; P = (HE, JU, DA)[idx]; p = V(LONGE_K[k]) + [0, 2.0, 0]
        trj = tr(P, Pc, p, "frente", 1, rosto_seq[0][1])
        trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(P, v, t, braco_d=-60 * suave(tl_ / 0.6), antebraco_d=-70 * suave(tl_ / 0.6), mao_vista_d="palma",
                                                                 cabeca=14 * suave(tl_ / 0.5)), ease=0.3)
        for t0, r, o in rosto_seq:
            trj.rosto(t0, r, o)
        kk = suave((tl - 0.15) / 0.8)
        est = dict(placa="CEN_a", cam=cam(Pc, (p[0], p[1], 0.95), tl, d, 2.3, 2.8, curva=suave), atores=[ator(trj, tl)], hora="escuro", luz_vermelha=0.5 * kk)
        return fx(est, lambda cv, X: peito(X, 0, 34, kk, tl))
    return f


Z32 = _luz(0, [(0.0, "surpresa", (0.0, 0.9)), (1.2, "medo", (0.0, 0.9))])          # "uma misteriosa luz vermelha começou a surgir no peito de Heitor"


def Z33(tl, d):   # "E o mais assustador...": Jubileu e Davi olham para o Heitor; a câmera gira devagar
    Pc = placa("CEN_a")
    posd = {kk: tuple(V(LONGE_K[kk]) + [0, 2.0, 0]) for kk in "HJD"}
    kids = _kids(Pc, tl, posd=posd, rostos=("medo", "surpresa", "surpresa"), vista="tres_quartos", direcoes=(1, -1, -1))
    kids[1].rosto(0.0, "surpresa", (-0.9, 0.2)); kids[2].rosto(0.0, "surpresa", (-0.9, 0.2))
    est = dict(placa="CEN_a", cam=cam(Pc, (0.0, 6.0, 1.0), tl, d, 1.6, 1.85, curva=suave), atores=[ator(x, tl) for x in kids], hora="escuro", rolo=-5 * suave(tl / d))
    return fx(est, lambda cv, X: peito(X, 0, 26, 1.0, tl))


Z34j = _luz(1, [(0.0, "surpresa", (0.0, 0.9)), (0.9, "medo", (0.0, 0.9))])
Z34d = _luz(2, [(0.0, "surpresa", (0.0, 0.9)), (0.9, "medo", (0.0, 0.9))])


def Z35(tl, d):   # "Parece que os três amigos tinham um segredo muito maior do que imaginavam.": recuo, o portal no alto
    Pc = placa("CEN_a")
    posd = {kk: tuple(V(LONGE_K[kk]) + [0, 2.0, 0]) for kk in "HJD"}
    kids = _kids(Pc, tl, posd=posd, rostos=("bravo", "bravo", "bravo"), vista="frente", fns={
        "H": lambda v, t, tl_: pose(HE, v, t, braco_e=-30, antebraco_e=-20), "J": lambda v, t, tl_: pose(JU, v, t, braco_d=30, antebraco_d=20, braco_e=-30, antebraco_e=-20),
        "D": lambda v, t, tl_: pose(DA, v, t, braco_d=30, antebraco_d=20)})
    for x in kids:
        x.rosto(0.0, "medo", (0.0, -0.6)).rosto(1.2, "bravo", (0.0, -0.8))
    est = dict(placa="CEN_a", cam=cam(Pc, (0.0, 6.0, 1.4), tl, d, 1.9, 1.15, curva=saida), atores=[ator(x, tl) for x in kids], hora="escuro", luz_vermelha=0.4,
               ceu_escuro=1.0)
    fx(est, lambda cv, X: X.portal_mundo(PORTAL_T, 1.0, tl, sombra=1.0, olhos=1.0, escala=0.9))
    return fx(est, lambda cv, X: [peito(X, i, 30, 1.0, tl + i * 0.2) for i in range(3)])


def Z36(tl, d):   # "CONTINUA NA PARTE 3! Segue o Modo Curioso…"
    def tres(cv, k):
        for i, P in enumerate((HE, JU, DA)):
            x = OW * (0.25 + 0.25 * i); y = OH * 0.66
            P.H.desenhar(cv, x, y, 420 if P is not DA else 440, vista="frente", rosto="bravo")
            G6.luz_peito(cv, x, y - 420 * (P.H.PROP["ombro"] - 0.45) / 4.0, 18, 1.0, tl + i)
    return dict(insert=lambda t: G6.cartela_continua(t, tl / 1.6, tres))


# ======================================================================= lista de planos
SUBS = {}


def corte(pai_id, pai_fn, filho_id, fator, desloc=(0.0, 0.0)):
    SUBS[filho_id] = pai_id

    def f(tl, d):
        off = INI[filho_id] - INI[pai_id]; est = pai_fn(tl + off, d + off)
        if est.get("cam"):
            c = dict(est["cam"]); c["zoom"] = c["zoom"] * fator; px, py = c.get("pan", (0.0, 0.0)); c["pan"] = (px + desloc[0], py + desloc[1]); est["cam"] = c
        if est.get("tremida"):
            est["tremida"] = (est["tremida"][0] - off, est["tremida"][1] - off)
        return est
    return f


def _c(pal, t_aprox, ant=0.08):
    cands = [p["ini"] for p in PAL if _limpa(p["w"]) == pal.lower()]
    return round(min(cands, key=lambda x: abs(x - t_aprox)) - ant, 3)



def _planos():
    L = [("P00", 0.0, P00, None), ("P00b", _c("DONO", 1.94), P00b, "flash"), ("P01", _c("A", 3.1), P01, "flash"), ("P01b", _c("misteriosa", 3.8), corte("P01", P01, "P01b", 1.3), "corte"), ("P01h", _c("Heitor", 5.0), P01h, "corte"), ("P01j", _c("Jubileu", 5.7), P01j, "corte"),
         ("P01d", _c("e", 6.5), P01d, "corte"), ("P02", _c("Em", 7.5), P02, "chicote"), ("P02b", _c("contra", 10.2), corte("P02", P02, "P02b", 1.3), "corte"), ("P03", _c("Heitor", 11.0), P03, "corte"), ("P03b", _c("mas", 13.7), corte("P03", P03, "P03b", 1.3), "corte"),
         ("P04", _c("Jubileu", 15.0), P04, "chicote"), ("P04b", _c("mas", 17.4), corte("P04", P04, "P04b", 1.3), "corte"), ("P05", _c("E", 18.9), P05, "chicote"),
         ("P05b", _c("perdeu", 20.7, 0.3), corte("P05", P05, "P05b", 1.25), "corte"), ("V06", _c("O", 22.9), V06, "corte"), ("V06c", _c("liberar", 24.9), corte("V06", V06, "V06c", 1.25), "corte"), ("V06b", _c("roxa", 25.8, 0.3), corte("V06", V06, "V06b", 1.4), "corte"),
         ("V07", _c("Ele", 28.2), V07, "chicote"), ("V07b", _c("como", 30.4), V07b, "flash"), ("V08", _c("Mas", 32.4), V08, "corte"), ("V08b", _c("eles", 34.0), corte("V08", V08, "V08b", 1.3), "corte"), ("V09", _c("Os", 35.9), V09, "flash"),
         ("V10", _c("E", 38.1), V10, "corte"), ("V10c", _c("permanecessem", 39.4), corte("V10", V10, "V10c", 1.25), "corte"), ("V10b", _c("mais", 41.0), corte("V10", V10, "V10b", 1.35), "corte"), ("K11", _c("Heitor", 42.7), K11, "chicote"),
         ("K11b", _c("começou", 45.5), corte("K11", K11, "K11b", 1.3), "corte"), ("K11c", _c("faíscas", 46.7), corte("K11", K11, "K11c", 1.2), "corte"), ("K12", _c("Jubileu", 48.0), K12, "chicote"), ("K13", _c("fazendo", 50.8), K13, "corte"),
         ("K13b", _c("debaixo", 53.0), corte("K13", K13, "K13b", 1.3), "corte"), ("K14", _c("Davi", 54.4), K14, "chicote"), ("K14b", _c("recuperou", 56.4), corte("K14", K14, "K14b", 1.25), "corte"), ("K15", _c("e", 58.3), K15, "corte"), ("K16", _c("Pela", 59.6), K16, "corte"), ("K16b", _c("foi", 61.6), corte("K16", K16, "K16b", 1.3), "corte"), ("K17", _c("Mas", 63.0), K17, "corte"),
         ("K18", _c("Ele", 64.7), K18, "corte"), ("K18b", _c("liberou", 66.4), corte("K18", K18, "K18b", 1.25), "corte"), ("K19", _c("lançando", 69.2), K19, "flash"), ("L20", _c("Foi", 72.0), L20, "corte"), ("L21", _c("Ele", 74.5), L21, "corte"),
         ("L21b", _c("Heitor", 76.2), corte("L21", L21, "L21b", 1.35), "corte"), ("L22", _c("e", 79.1), L22, "flash"), ("L23", _c("De", 82.6), L23, "chicote"), ("L23b", _c("começou", 84.0), corte("L23", L23, "L23b", 1.25), "corte"), ("L24", _c("Uma", 85.7), L24, "corte"), ("L24b2", _c("surgiu", 87.6), corte("L24", L24, "L24b2", 1.25), "corte"), ("L24b", _c("iluminando", 89.3), L24b, "corte"),
         ("L25", _c("E", 90.8), L25, "corte"), ("L25b", _c("começou", 92.4), corte("L25", L25, "L25b", 1.3), "corte"), ("L26", _c("O", 95.0), L26, "chicote"), ("L26b", _c("conseguido", 96.8), corte("L26", L26, "L26b", 1.3), "corte"), ("L27", _c("Mas", 98.2), L27, "corte"), ("G28", _c("Uma", 100.9), G28, "corte"),
         ("G28c", _c("atravessou", 102.1), corte("G28", G28, "G28c", 1.25), "corte"), ("G28b", _c("agarrou", 103.7, 0.3), corte("G28", G28, "G28b", 1.3), "corte"), ("G29", _c("Sua", 105.7), G29, "corte"), ("G29b", _c("enquanto", 107.9), G29b, "corte"),
         ("G29c", _c("dentro", 109.8), corte("G29b", G29b, "G29c", 1.2), "corte"), ("Z30h", _c("Heitor", 111.0), Z30h, "chicote"), ("Z30j", _c("Jubileu", 111.7), Z30j, "corte"), ("Z30d", _c("e", 112.4), Z30d, "corte"), ("Z30", _c("ficaram", 113.0), Z30, "corte"),
         ("Z30c", _c("completamente", 113.6), corte("Z30", Z30, "Z30c", 1.2), "corte"), ("Z30b", _c("diante", 115.3), corte("Z30", Z30, "Z30b", 1.25), "corte"), ("Z31", _c("Então", 117.2), Z31, "corte"), ("Z31b", _c("e", 119.9), Z31b, "corte"),
         ("Z31c", _c("procurando", 121.0), corte("Z31b", Z31b, "Z31c", 1.3), "corte"), ("Z32", _c("Naquele", 123.3), Z32, "corte"), ("Z32b", _c("vermelha", 125.8, 0.3), corte("Z32", Z32, "Z32b", 1.2), "corte"), ("Z33", _c("E", 128.7), Z33, "corte"),
         ("Z34j", _c("A", 130.6), Z34j, "corte"), ("Z34jb", _c("peito", 132.8), corte("Z34j", Z34j, "Z34jb", 1.25), "corte"), ("Z34d", _c("e", 133.9), Z34d, "corte"), ("Z35", _c("Parece", 134.7), Z35, "corte"), ("Z35b", _c("maior", 137.2), corte("Z35", Z35, "Z35b", 1.3), "corte"), ("Z36", _c("CONTINUA", 139.1), Z36, "flash"), ("Z37", _c("Segue", 141.3), corte("Z35", Z35, "Z37", 0.85), "corte"), ("Z38", _c("criatura", 144.0), corte("Z31", Z31, "Z38", 1.1), "flash"), ("Z39", _c("segredo", 146.2), Z36, "flash")]
    out = []
    for i, (pid, ini, fn, ent) in enumerate(L):
        fim = L[i + 1][1] if i + 1 < len(L) else round(FIM_VOZ + 2.3, 3)
        out.append((pid, ini, fim, fn, ent))
    return out


PLANOS = _planos(); INI = {p[0]: p[1] for p in PLANOS}; DUR = PLANOS[-1][2]

MAPA = [("PARTE", "P00", "cartela PARTE 2 com a fenda roxa"), ("energia", "P01", "a espiral roxa em volta dos três"), ("Heitor", "P01h", "close do Heitor na espiral"),
        ("Jubileu", "P01j", "close do Jubileu"), ("Davi", "P01d", "close do Davi"), ("arremessados", "P02", "os três são arremessados e caem; quadro de impacto"),
        ("nada", "P03", "a mão do Heitor só solta fumaça", 1), ("respondeu", "P04", "a pedra treme e afunda"), ("perdeu", "P05b", "o Davi pula e cai sentado"),
        ("intensa", "V06", "a aura roxa do vilão cresce", 1), ("experimento", "V07b", "o holograma do experimento"), ("segredo", "V08", "os três se olham", 1),
        ("conectados", "V09", "as três esferas ligadas"), ("juntos", "V10", "os três se aproximam; as mãos acendem"), ("faíscas", "K11", "as faíscas crescem nas mãos do Heitor"),
        ("chão", "K12", "o Jubileu põe as mãos no chão", 2), ("rachadura", "K13", "a rachadura corre até os pés do vilão", 1), ("voar", "K14", "o Davi decola", 2),
        ("atacou", "K15", "o mergulho e o golpe; quadro de impacto"), ("recuar", "K16", "o vilão recua"), ("pouco", "K17", "a comemoração; a luz roxa sobe"),
        ("explosão", "K18", "braços para o alto; a explosão roxa"), ("longe", "K19", "os três voam para longe"), ("plano", "L20", "o vilão caminha até eles"),
        ("portal", "L21", "ele suga a energia dos três", 1), ("milhares", "L22", "a criatura presa; MILHARES DE ANOS"), ("escurecer", "L23", "o céu escurece"),
        ("rachadura", "L24", "a fenda roxa abre entre as nuvens", 2), ("cidade", "L24b", "a cidade tingida de roxo"), ("sombra", "L25", "a silhueta surge na fenda"),
        ("queria", "L26", "o vilão ri de braços abertos"), ("errado", "L27", "os olhos vermelhos acendem"), ("mão", "G28", "a mão gigante desce", 2),
        ("agarrou", "G28b", "a mão agarra o vilão"), ("rachar", "G29", "a armadura racha"), ("arrastado", "G29b", "ele é puxado para dentro da fenda"),
        ("paralisados", "Z30", "os três paralisados"), ("diretamente", "Z31", "a criatura olha para eles"), ("vermelha", "Z32b", "a luz vermelha no peito do Heitor"),
        ("assustador", "Z33", "o Jubileu e o Davi olham para o Heitor"), ("Jubileu", "Z34j", "a luz no peito do Jubileu", 5), ("Davi", "Z34d", "a luz no peito do Davi", 5),
        ("segredo", "Z35", "os três com a luz no peito; o portal no alto", 2), ("CONTINUA", "Z36", "cartela CONTINUA NA PARTE 3 / SEGUE O MODO CURIOSO")]


# ======================================================================= legendas
DESTAQUES = {"PARTE", "2", "DONO", "PODERES", "ARREMESSADOS", "NADA", "RESPONDEU", "PERDEU", "ROXA", "INTENSA", "EXPERIMENTO", "SEGREDO", "CONECTADOS",
             "JUNTOS", "FORTES", "FAÍSCAS", "RACHADURA", "VOAR", "ATACOU", "RECUAR", "POUCO", "EXPLOSÃO", "PLANO", "PORTAL", "CRIATURA", "MILHARES", "ESCURECER",
             "SOMBRA", "ERRADO", "MÃO", "AGARROU", "RACHAR", "ARRASTADO", "PARALISADOS", "DIRETAMENTE", "VERMELHA", "ASSUSTADOR", "3", "CONTINUA", "HEITOR", "JUBILEU", "DAVI"}


def legendas():
    det = json.loads((NARR / "palavras_final_detalhe.json").read_text()); texto = (NARR / "texto.txt").read_text()
    blocos, cur = [], []
    for k, (p, dd) in enumerate(zip(PAL, det)):
        pont = texto[dd["c1"]:dd["c1"] + 2]; cur.append((p, pont))
        prox = PAL[k + 1] if k + 1 < len(PAL) else None
        quebra = bool(re.match(r'\s*["]?[.?!…,:]', pont)) or (prox is not None and prox["ini"] - p["fim"] >= 0.25)
        if len(cur) >= 3 or quebra or prox is None or (len(cur) == 2 and len("".join(x[0]["w"] for x in cur)) > 15):
            blocos.append(cur); cur = []
    out = []
    for i, b in enumerate(blocos):
        ini = b[0][0]["ini"]; fim = blocos[i + 1][0][0]["ini"] if i + 1 < len(blocos) else b[-1][0]["fim"] + 0.35
        fim = min(fim, b[-1][0]["fim"] + 0.6)
        palavras = [x[0]["w"].upper().strip('"') + ("?" if "?" in x[1] else "") + ("!" if "!" in x[1] else "") for x in b]
        dest = [x[0]["w"].upper().strip('"') for x in b if x[0]["w"].upper().strip('"') in DESTAQUES]
        out.append({"ini": round(ini, 3), "fim": round(fim, 3), "txt": " ".join(palavras), "dest": dest})
    return out


LEG = GF.Legendas(legendas())


# ======================================================================= composição
def plano_em(t):
    for p in PLANOS:
        if p[1] <= t < p[2]:
            return p
    return PLANOS[-1]


def proj_ator(Pc, st):
    alt = AE.altura(st["P"]); pos = V(st["pos"], float)
    return ET.projetar(Pc, tuple(pos)), ET.projetar(Pc, (pos[0], pos[1], pos[2] + alt))


def _rig(cv, st, x, y, tam, pose_):
    H = st["P"].H
    for tent in range(4):
        try:
            cv.save(); M = H.desenhar(cv, x, y, tam, vista=st["vista"], direcao=st["direcao"], pose=pose_, rosto=st["rosto"]); cv.restore(); return M
        except RuntimeError:
            cv.restore(); pose_ = dict(pose_)
            for k in AE.BRACOS:
                pose_[k] = pose_.get(k, 0.0) + 0.3 * (tent + 1)
    return None


def pelve_px(st, x, y, tam):
    P = st["P"]; u = tam / P.altura_H
    return x, y - (P.H.PROP["barra_camisa"] - st["pose"].get("raiz", [0, 0])[1]) * u


def desenhar_ator(cv, st, x, y, tam, t):
    P = st["P"]; Hh = P.altura_H; u = tam / Hh; pose_ = dict(st["pose"]); dr = st["direcao"]; vista = st["vista"]
    cv.save()
    if st.get("incl"):
        px, py = pelve_px(st, x, y, tam); cv.translate(px, py); cv.rotate(st["incl"] * dr); cv.translate(-px, -py)
    camada = st.get("silhueta") is not None and st["silhueta"] > 0
    if camada:
        cv.saveLayer(None, skia.Paint())
    _rig(cv, dict(st), x, y, tam, pose_)
    item = st.get("item")
    if item:
        tipo, lado = item
        try:
            hx, hy = P.G.encaixe_mundo(pose_, vista, lado)
            if tipo == "celular":
                G5.celular(cv, x + hx * u * dr, y + hy * u - 0.05 * u, u * 0.55, 0.0, tela=0xFF7A4BD6, vibra=st.get("vibra", 0.0), t=t)
        except Exception:
            pass
    if camada:   # silhueta: o personagem escurece por inteiro (contraluz na fumaça), sobrando o núcleo roxo
        p = skia.Paint(BlendMode=skia.BlendMode.kSrcATop, Color=0xFF0C0A12); p.setAlphaf(min(1.0, st["silhueta"])); cv.drawRect(skia.Rect.MakeWH(99999, 99999), p)
        cv.restore()
    cv.restore()


def cena_canvas(Pc, est, t):
    atores = [(st, *proj_ator(Pc, st)) for st in est.get("atores", [])]
    ordem = sorted(atores, key=lambda r: -r[1][2])

    def desenhar(cv, proj):
        X = CtxP2(Pc, None, est, proj=proj)
        for f in est.get("chao", []):
            f(cv, X.em(cv))
        for st, pe, tp in ordem:
            x, y, _ = proj(*pe); _, yt, _ = proj(*tp)
            desenhar_ator(cv, st, x, y, y - yt, t)
    perto = min((r[1][2] for r in atores), default=None)
    return desenhar, perto, atores


class Ctx:
    """Ajudante dos efeitos: converte mundo → tela (ou → placa, dentro do desenho do personagem) e acha mãos e cabeças."""

    def __init__(self, Pc, camr, est, proj=None):
        self.Pc, self.camr, self.est, self.proj, self.cv = Pc, camr, est, proj, None

    def em(self, cv):
        self.cv = cv; return self

    def tela(self, p):
        q = ET.projetar(self.Pc, tuple(p))
        if self.proj is not None:
            x, y, _ = self.proj(*q); return x, y
        return AT.tela(self.Pc, self.camr, q, OW, OH)

    def ator_px(self, i):
        st = self.est["atores"][i]; pos = V(st["pos"], float); alt = AE.altura(st["P"])
        x, y = self.tela(pos); _, yt = self.tela((pos[0], pos[1], pos[2] + alt)); return st, x, y, y - yt

    def mao(self, i, lado):
        st, x, y, tam = self.ator_px(i); P = st["P"]; u = tam / P.altura_H
        hx, hy = P.G.encaixe_mundo(st["pose"], st["vista"], lado); mx, my = x + hx * u * st["direcao"], y + hy * u
        if st.get("incl"):
            px, py = pelve_px(st, x, y, tam); a = math.radians(st["incl"] * st["direcao"])
            dx, dy = mx - px, my - py; mx, my = px + dx * math.cos(a) - dy * math.sin(a), py + dx * math.sin(a) + dy * math.cos(a)
        return mx, my, u

    def centro(self, i):
        st, x, y, tam = self.ator_px(i); return x, y - tam * 0.5, tam

    # --- efeitos
    def arcos_mao(self, i, lado, r, tl, forca, n=4):
        if forca > 0:
            x, y, u = self.mao(i, lado); G5.arcos(self.cv, x, y, r * u / 60, tl, semente=i * 7 + (1 if lado == "d" else 2), n=n, forca=forca)

    def raio_mao_ponto(self, i, lado, p, tl, forca, larg=10):
        if forca > 0:
            x, y, u = self.mao(i, lado); b = self.tela(p); G5.raio(self.cv, (x, y), b, tl, semente=i + 3, larg=larg * u / 60, forca=forca)
            G5.arcos(self.cv, x, y, 30 * u / 60, tl, 5, n=3, forca=forca)

    def raio_entre_maos(self, i, tl, forca):
        a = self.mao(i, "d"); b = self.mao(i, "e"); u = a[2]
        G5.raio(self.cv, a[:2], b[:2], tl, semente=11, larg=7 * u / 60, forca=forca, ramos=2)
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); G5.brilho(self.cv, m[0], m[1], 40 * u / 60, G5.HALO, forca)
        G5.arcos(self.cv, a[0], a[1], 25 * u / 60, tl, 12, n=2, forca=forca); G5.arcos(self.cv, b[0], b[1], 25 * u / 60, tl + 0.2, 13, n=2, forca=forca)

    def orbe_mao(self, i, lado, r, tl, k):
        x, y, u = self.mao(i, lado); G5.orbe_roxo(self.cv, x, y - 0.3 * u, r * u / 60, tl, k)

    def espiral_ator(self, i, tl, k):
        x, y, tam = self.centro(i); G5.espiral_roxa(self.cv, x, y, tam * 0.42, tam * 0.55, tl + i * 0.7, k, semente=30 + i)

    def vento_ator(self, i, tl, dirc, forca=1.0):
        x, y, tam = self.centro(i); G5.linhas_vento(self.cv, x, y, tam, tl, forca, dirc)

    so_poeira = False

    def pedra(self, x, y, w, h, semente=1):
        if not self.so_poeira:
            G5.pedra(self.cv, x, y, w, h, semente)

    def poeira(self, x, y, r, tl, k):
        if self.proj is None:          # poeira só por cima da composição (dentro da camada do personagem ela brilhava)
            G5.poeira(self.cv, x, y, r, tl, k)

    def _raio_chao(self, p, raio_m):
        c = self.tela(p); a = self.tela((p[0] + raio_m, p[1], p[2])); b = self.tela((p[0], p[1] + raio_m, p[2]))
        return c, max(4.0, math.hypot(a[0] - c[0], a[1] - c[1])), max(2.0, abs(b[1] - c[1]) + 0.25 * abs(b[0] - c[0]))

    def cratera(self, p, raio_m, k):
        c, rx, ry = self._raio_chao(p, raio_m); G5.cratera(self.cv, c[0], c[1], rx, ry, k)

    def rachaduras(self, p, raio_m, k, semente):
        c, rx, ry = self._raio_chao(p, raio_m); G5.rachaduras(self.cv, c[0], c[1], rx, ry, k, semente)

    def anel(self, p, raio_m, k):
        c, rx, ry = self._raio_chao(p, raio_m); G5.anel_vento(self.cv, c[0], c[1], rx, k)

    def detritos_mundo(self, p, tl, t0, semente):
        c, rx, _ = self._raio_chao(p, 1.0); G5.detritos(self.cv, c[0], c[1], tl, t0, semente, escala=rx * 0.25, alcance=rx * 1.6)

    def faiscas_mundo(self, p, tl, forca, n):
        if forca > 0:
            c = self.tela(p); G5.brilho(self.cv, c[0], c[1], 90, G5.HALO, forca); G5.faiscas(self.cv, c[0], c[1], tl, 9, n=n, alcance=260, cor=0xFFFFE6A0)

    def explosao_mundo(self, p, tam_m, k, t_abs=0.0):
        c, rx, _ = self._raio_chao(p, tam_m); G5.explosao(self.cv, c[0], c[1], rx, k, t_abs)


class CtxP2(Ctx):
    """Efeitos da Parte 2."""

    def falha_mao(self, i, lado, tl, k):
        if k > 0:
            x, y, u = self.mao(i, lado); G6.falha(self.cv, x, y, tl, k)

    def aura_ator(self, i, tl, k, cor=G5.ROXO):
        if k > 0:
            x, y, tam = self.centro(i); G5.aura(self.cv, x, y, tam * 0.5, tam * 0.62, cor, k, tl)
            G5.faiscas(self.cv, x, y, tl, 7 + i, n=int(12 * k), alcance=tam * 0.6, cor=G5.ROXO_C if cor == G5.ROXO else cor, gravidade=-0.5)

    def onda_ator(self, i, k):
        st, x, y, tam = self.ator_px(i); G6.onda_roxa(self.cv, x, y - tam * 0.45, tam * 0.45, k)

    def poeira_mundo(self, p, tl, k):
        if k > 0:
            c, rx, _ = self._raio_chao(p, 0.9); G5.poeira(self.cv, c[0], c[1], rx, tl, k)

    def rachadura_linha(self, a, b, k, semente):
        if k <= 0:
            return
        rng = np.random.default_rng(semente); a, b = V(a, float), V(b, float); n = 24; pts = []
        for j in range(int(n * k) + 1):
            u = j / n; p = lerp(a, b, u) + [rng.normal(0, 0.12), rng.normal(0, 0.05), 0.0]; pts.append(self.tela(tuple(p)))
        if len(pts) < 2:
            return
        pth = skia.Path(); pth.moveTo(*pts[0])
        for q in pts[1:]:
            pth.lineTo(*q)
        self.cv.drawPath(pth, GF.borda(0xFF120A08, 14)); self.cv.drawPath(pth, GF.borda(0xFFFF9A4A, 4, 0.7)); self.cv.drawPath(pth, GF.borda(0xFFFFB066, 22, 0.15))
        G5.poeira(self.cv, pts[-1][0], pts[-1][1], 60, k * 3, 0.8)

    def faiscas_ator(self, i, tl, k):
        x, y, tam = self.centro(i); G5.faiscas(self.cv, x, y - tam * 0.1, tl, 13, n=int(16 * k), alcance=tam * 0.5, cor=G5.ROXO_C)

    def drenar(self, iv, kids, tl, k):
        """Fios de energia saindo dos três (ciano, terra, branco) até a mão erguida do vilão."""
        if k <= 0:
            return
        hx, hy, u = self.mao(iv, "d")
        for j, i in enumerate(kids):
            x, y, tam = self.centro(i); cor = [G5.HALO, 0xFFC08A4A, 0xFFF4F7FF][j]
            G5.raio(self.cv, (x, y), (hx, hy), tl, 60 + j, larg=4, forca=0.7 * k, ramos=1, cor=cor, nucleo=0xFFFFFFFF)
            for m in range(10):
                f = (tl * 1.3 + m / 10) % 1.0; px, py = lerp(x, hx, f), lerp(y, hy, f) - 60 * math.sin(math.pi * f)
                self.cv.drawCircle(px, py, 6, GF.pt(cor, k * (1 - f * 0.5)))
        G5.orbe_roxo(self.cv, hx, hy - 0.3 * u, 40 * u / 60, tl, k)

    def portal_mundo(self, p, k, tl, sombra=0.0, olhos=0.0, escala=1.0, **_):
        c = self.tela(p); e = self.tela((p[0] + 8.0, p[1], p[2])); w = max(60.0, abs(e[0] - c[0]) * escala)
        G6.portal(self.cv, c[0], c[1], w, w * 2.0, k, tl, sombra=sombra, olhos=olhos)

    def portal(self, k, tl, sombra=0.0, olhos=0.0, **_):
        self.portal_mundo(PORTAL_T, k, tl, sombra, olhos, 1.0)

    def mao_sobre(self, i, k, fechar, tl):
        if k <= 0:
            return
        x, y, tam = self.centro(i); ox, oy = x + tam * 1.3, -tam * 0.9
        G6.mao_gigante(self.cv, ox, oy, lerp(ox, x + tam * 0.05, k), lerp(oy, y + tam * 0.12, k), tam * 0.42, fechar, tl)

    def rachar(self, i, k):
        st, x, y, tam = self.ator_px(i); G6.rachaduras_corpo(self.cv, x, y - tam, y, k)

    def arrastado(self, k, tl):
        """O vilão (pequeno) sendo puxado pela mão para dentro da fenda, girando e encolhendo."""
        c = self.tela(PORTAL_T); e = self.tela((PORTAL_T[0] + 8.0, PORTAL_T[1], PORTAL_T[2])); w = abs(e[0] - c[0])
        G6.portal(self.cv, c[0], c[1], w, w * 2.0, 1.0, tl, sombra=1.0, olhos=1.0)
        x = lerp(OW * 0.55, c[0], k); y = lerp(OH * 0.95, c[1] + w * 0.4, k); tam = lerp(OH * 0.42, w * 0.25, k)
        if k < 0.97:
            self.cv.save(); self.cv.translate(x, y - tam * 0.5); self.cv.rotate(25 * math.sin(tl * 5) + 180 * k); self.cv.translate(-x, -(y - tam * 0.5))
            p = AE.parado(VI, "frente", tl); p.update(braco_d=80 + 40 * math.sin(tl * 12), antebraco_d=40, braco_e=-80 - 40 * math.sin(tl * 11), antebraco_e=-40,
                                                    coxa_d=20 * math.sin(tl * 9), coxa_e=-20 * math.sin(tl * 9))
            VI.H.desenhar(self.cv, x, y, tam, vista="frente", direcao=1, pose=p, rosto="medo")
            G6.rachaduras_corpo(self.cv, x, y - tam, y, 1.0)
            self.cv.restore()
            G6.mao_gigante(self.cv, c[0], c[1] - w * 0.2, x, y - tam * 0.55, tam * 0.5, 1.0, tl)


def sombras(cv, Pc, camr, est):
    for st in est.get("atores", []):
        alt = AE.altura(st["P"]); pos = V(st["pos"], float); h = max(0.0, pos[2])
        chao_ = (pos[0], pos[1], 0.0)
        if st.get("apoio_z") is not None:
            chao_ = (pos[0], pos[1], st["apoio_z"])
        x, y = AT.tela(Pc, camr, ET.projetar(Pc, chao_)); _, yt = AT.tela(Pc, camr, ET.projetar(Pc, (pos[0], pos[1], alt))); tam = y - yt
        a = int(110 * max(0.15, 1 - h / 3.0)); esc = 1.0 / (1 + h * 0.4)
        cv.drawOval(skia.Rect.MakeXYWH(x - 0.16 * tam * esc, y - 0.012 * tam, 0.32 * tam * esc, 0.03 * tam),
                    skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(a, 28, 20, 18), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 0.012 * tam + h * 3)))


def cabeca_tela(Pc, camr, st):
    alt = AE.altura(st["P"]); pos = V(st["pos"], float); Hh = st["P"].altura_H
    dy = -st["pose"].get("raiz", [0, 0])[1] * alt / Hh
    _, yt = AT.tela(Pc, camr, ET.projetar(Pc, (pos[0], pos[1], pos[2] + alt + dy - 0.5 / Hh * alt)))
    x, yp = AT.tela(Pc, camr, ET.projetar(Pc, tuple(pos))); _, ytopo = AT.tela(Pc, camr, ET.projetar(Pc, (pos[0], pos[1], pos[2] + alt)))
    return x, yt, (yp - ytopo) / Hh


def extras(cv, Pc, camr, est, tl, t):
    X = CtxP2(Pc, camr, est).em(cv)
    for f in est.get("fx", []):
        f(cv, X)
    if est.get("brilho_armadura"):   # o núcleo do peito do vilão brilha no escuro
        for i, st in enumerate(est["atores"]):
            if st["P"] is VI:
                x, y, u = cabeca_tela(Pc, camr, st); k = est["brilho_armadura"]
                cy = y + 1.55 * u if st["vista"] != "costas" else None
                if cy is not None:
                    G5.brilho(cv, x, cy, 0.5 * u * k, G5.ROXO, min(1.0, 0.5 * k))
    if est.get("luz_roxa"):
        cv.drawRect(skia.Rect.MakeWH(OW, OH), GF.pt(G5.ROXO, 0.12 * est["luz_roxa"]))
    if est.get("luz_raio"):
        cv.drawRect(skia.Rect.MakeWH(OW, OH), GF.pt(G5.HALO, 0.10 * est["luz_raio"]))
    if est.get("janela_roxa"):
        x, y = X.tela(JANELA); G5.brilho_roxo_janela(cv, x + 40, y, t, min(1.0, est["janela_roxa"]))
    if est.get("explosao"):
        x, y, s, k = est["explosao"]; G5.explosao(cv, x, y, s, k, t); G5.onda_choque(cv, x, y, s, k / 0.8)
    if est.get("fumaca_frente") is not None and est["fumaca_frente"] > 0:
        rng = np.random.default_rng(3)
        for i in range(18):
            xx = rng.uniform(-100, OW + 100) + 40 * math.sin(t * 0.5 + i); yy = rng.uniform(OH * 0.25, OH * 0.75); r = rng.uniform(120, 260)
            cv.drawCircle(xx, yy, r, GF.pt(0xFF4A4452, 0.55 * est["fumaca_frente"], MaskFilter=G5.blur(r * 0.4)))
    if est.get("estrelas"):   # estrelinhas girando depois da batida na cabeça
        t0, tl_ = est["estrelas"]
        if tl_ > t0:
            st = est["atores"][0]; x, y, u = cabeca_tela(Pc, camr, st)
            for i in range(4):
                a = (tl_ - t0) * 6 + i * math.pi / 2; px, py = x + math.cos(a) * 0.6 * u, y - 0.55 * u + math.sin(a) * 0.15 * u
                GF.centro(cv, "★", px, py, 0.32 * u, GF.AMARELO)
    if est.get("palmas"):
        t0, tl_ = est["palmas"]
        if 0 < tl_ - t0 < 0.35:
            xs = [cabeca_tela(Pc, camr, st)[0] for st in est["atores"]]; x = sum(xs) / len(xs); y = cabeca_tela(Pc, camr, est["atores"][0])[1] - 120
            GF.raios(cv, x, y, tl_, cor=0xFFFFF1C2, n=12, r0=20, r1=160, a=0.6 * (1 - (tl_ - t0) / 0.35))
    if est.get("zzz"):
        t0, tl_ = est["zzz"]
        if tl_ > t0:
            for st in est["atores"]:
                x, y, u = cabeca_tela(Pc, camr, st); G5.celular(cv, x + 0.5 * u, y + 2.1 * u, u * 0.45, 0.2, vibra=1.0, t=t)
    if est.get("contador_altura") is not None:
        h = est["contador_altura"]
        if h > 0.3:
            GF.rotulo(cv, f"{h:.0f} m".replace(".", ","), "ALTITUDE", OW * 0.72, OH * 0.42, -1, k=min(1, h / 1.5))
    if est.get("poeira_pouso"):
        t0, tl_ = est["poeira_pouso"]
        if tl_ > t0 - 0.1:
            st = est["atores"][2]; x, y = X.tela((st["pos"][0], st["pos"][1], 0)); G5.poeira(cv, x, y, 110, tl_, max(0, 1 - (tl_ - t0) / 1.0))
    if est.get("passaros") is not None:
        k = est["passaros"]
        for i in range(5):
            xx = (k * 120 + i * 210) % (OW + 200) - 100; yy = OH * 0.14 + 40 * math.sin(i * 1.7) + 6 * math.sin(k * 9 + i)
            asa = 14 * math.sin(k * 11 + i)
            pth = skia.Path(); pth.moveTo(xx - 22, yy - asa); pth.quadTo(xx - 8, yy - 6, xx, yy); pth.quadTo(xx + 8, yy - 6, xx + 22, yy - asa)
            cv.drawPath(pth, GF.borda(0xFF2A2430, 4))
    if est.get("ceu_escuro") and est.get("placa") in ("CEN_ceu", "CEN_longe"):
        G6.ceu_escuro(cv, est["ceu_escuro"], t, 0.45)
    if est.get("luz_vermelha"):
        cv.drawRect(skia.Rect.MakeWH(OW, OH), GF.pt(0xFFFF2E3A, 0.10 * est["luz_vermelha"]))
    if est.get("relampago") is not None and 0.5 < est["relampago"] < 0.55:
        cv.drawRect(skia.Rect.MakeWH(OW, OH), GF.pt(0xFFE6DAFF, 0.35))
    if est.get("rotulo_ator_i") and est.get("atores"):
        i, txt, k = est["rotulo_ator_i"]; st = est["atores"][i]; x, y, u = cabeca_tela(Pc, camr, st)
        GF.rotulo(cv, txt, None, x + 0.7 * u, y + 0.2 * u, 1, k=k)
    if est.get("rotulo_ator") and est.get("atores"):
        txt, sub, k = est["rotulo_ator"]; st = est["atores"][0]; x, y, u = cabeca_tela(Pc, camr, st)
        GF.rotulo(cv, txt, sub, x + 0.7 * u, y + 0.2 * u, 1, k=k)
    if est.get("rotulo_tela"):
        txt, sub, fx_, fy, k = est["rotulo_tela"]; GF.rotulo(cv, txt, sub, OW * fx_, OH * fy + 160, -1 if fx_ > 0.6 else 1, k=k)


# Movimento com intenção nos planos de diálogo/reação (pedido do diretor: dinâmico, mas sem a cabeça balançando o tempo
# todo). Cada tipo é uma ação reconhecível, somada à pose do plano: guarda de luta (saltita), medo (treme e encolhe),
# fala (o braço acompanha as batidas da fala), poder (mãos tremendo de energia, o corpo se firma), inquieto (troca o peso).
MOV = {"P03": "poder", "P03b": "inquieto", "P04b": "medo", "V06": "fala", "V06b": "fala", "V07": "fala", "V08": "inquieto", "V10": "guarda", "V10b": "guarda",
       "K11": "poder", "K11b": "poder", "K16": "medo", "K18": "poder", "L20": "fala", "L26": "fala", "Z30": "medo", "Z30b": "medo", "Z30h": "medo", "Z30j": "medo",
       "Z30d": "medo", "Z31b": "medo", "Z32": "medo", "Z32b": "medo", "Z33": "medo", "Z34j": "medo", "Z34d": "medo", "Z35": "guarda", "G29": "medo",
       # planos que seguravam pose (caídos, ajoelhado, sentado, no ar, agarrado): movimento com intenção também
       "P02": "debate", "P04": "inquieto", "P05": "inquieto", "K12": "poder", "K13": "poder", "K14": "voo", "K17": "guarda", "K19": "debate",
       "L21": ("fala", "debate", "debate", "debate"), "G28": "debate"}
MOV_TODOS = {"debate", "voo"}
# atuação natural: planos em que a ação do próprio plano já é o gesto (mão no peito com a luz, braço erguido sugando a
# energia) não recebem pose de reação por cima (as duas brigavam e o braço tremia)
MOV_NATURAL = {"Z32": None, "Z32b": None, "Z34j": None, "Z34jb": None, "Z34d": None, "L21": (None, "debate", "debate", "debate")}   # valem também para quem está deitado (incl) ou fora do chão


def mover(st, tipo, t, i):
    p = dict(st["pose"]); sg = -1 if st["vista"] == "costas" else 1; ph = i * 1.7
    def soma(k, v):
        p[k] = p.get(k, 0.0) + v
    r = list(p.get("raiz", [0.0, 0.0]))
    if tipo == "guarda":
        r[1] += 0.05 * abs(math.sin(2 * math.pi * 1.6 * t + ph)); soma("tronco", 2.5 * math.sin(2 * math.pi * 0.8 * t + ph))
        soma("braco_d", sg * 8 * math.sin(2 * math.pi * 1.6 * t + ph)); soma("braco_e", -sg * 8 * math.sin(2 * math.pi * 1.6 * t + ph + 1.0))
    elif tipo == "medo":
        r[0] += 0.012 * math.sin(2 * math.pi * 7 * t + ph); r[1] += 0.03 + 0.01 * math.sin(2 * math.pi * 3 * t)
        soma("braco_d", sg * (10 + 6 * math.sin(2 * math.pi * 4 * t + ph))); soma("braco_e", -sg * (10 + 6 * math.sin(2 * math.pi * 4.3 * t + ph)))
        soma("tronco", 3 * math.sin(2 * math.pi * 2.5 * t + ph))
    elif tipo == "fala":
        b = math.sin(2 * math.pi * 0.9 * t + ph); soma("braco_d", sg * 14 * b); soma("antebraco_d", sg * 18 * max(0.0, b))
        soma("tronco", 3 * math.sin(2 * math.pi * 0.45 * t + ph))
    elif tipo == "poder":
        r[1] += 0.04 * min(1.0, st.get("_tl", 1.0)); soma("tronco", 2 * math.sin(2 * math.pi * 1.1 * t + ph))
        soma("braco_d", sg * 5 * math.sin(2 * math.pi * 6 * t + ph)); soma("braco_e", -sg * 5 * math.sin(2 * math.pi * 6.4 * t + ph))
    elif tipo == "debate":     # caído ou agarrado: tenta se soltar / levantar
        soma("braco_d", sg * 14 * math.sin(2 * math.pi * 2.2 * t + ph)); soma("braco_e", -sg * 14 * math.sin(2 * math.pi * 2.5 * t + ph + 1.3))
        soma("coxa_d", 10 * math.sin(2 * math.pi * 1.8 * t + ph)); soma("coxa_e", -10 * math.sin(2 * math.pi * 1.9 * t + ph + 0.7))
        soma("tronco", 3 * math.sin(2 * math.pi * 1.1 * t + ph)); soma("cabeca", 5 * math.sin(2 * math.pi * 0.9 * t + ph))
    elif tipo == "voo":        # no ar: corpo balança, braços equilibram, pernas soltas
        soma("tronco", 3 * math.sin(2 * math.pi * 0.9 * t + ph)); soma("braco_d", sg * 9 * math.sin(2 * math.pi * 1.3 * t + ph))
        soma("braco_e", -sg * 9 * math.sin(2 * math.pi * 1.3 * t + ph + 1.5)); soma("coxa_d", 7 * math.sin(2 * math.pi * 1.0 * t + ph))
        soma("coxa_e", -7 * math.sin(2 * math.pi * 1.0 * t + ph + 0.9))
    elif tipo == "inquieto":
        r[0] += 0.03 * math.sin(2 * math.pi * 0.7 * t + ph); soma("tronco", 3 * math.sin(2 * math.pi * 0.7 * t + ph))
        soma("braco_d", sg * 7 * math.sin(2 * math.pi * 0.9 * t + ph)); soma("braco_e", -sg * 7 * math.sin(2 * math.pi * 0.9 * t + ph + 2.0))
    p["raiz"] = r
    G = st["P"].G
    if not any(G.cotovelo_invertido(p, st["vista"], l)[0] for l in "de"):
        st["pose"] = p


_GRUPO = {}


def grupo(pid):
    """Faixa de tempo da cena: o plano-pai e os cortes dele em sequência (a atuação continua através dos cortes)."""
    if pid not in _GRUPO:
        ids = [p[0] for p in PLANOS]; i = ids.index(pid); r = SUBS.get(pid, pid)
        a = i
        while a > 0 and SUBS.get(ids[a - 1], ids[a - 1]) == r:
            a -= 1
        b = i
        while b + 1 < len(ids) and SUBS.get(ids[b + 1], ids[b + 1]) == r:
            b += 1
        _GRUPO[pid] = (PLANOS[a][1], PLANOS[b][2])
    return _GRUPO[pid]


def estado(n):
    t = n / FPS; pid, ini, fim, fn, ent = plano_em(t); tl = t - ini
    est = fn(tl, fim - ini); est.update(id=pid, tl=tl, entrada=ent, t=t, dur=fim - ini)
    tipos = MOV.get(pid, MOV.get(SUBS.get(pid)))          # os cortes herdam o movimento do plano-pai
    if tipos:
        andando = None
        for i, st in enumerate(est.get("atores", [])):
            tipo = tipos[i] if isinstance(tipos, tuple) else tipos
            if NATURAL:
                ov = MOV_NATURAL.get(pid, MOV_NATURAL.get(SUBS.get(pid), "x"))
                if ov != "x":
                    tipo = ov[i] if isinstance(ov, tuple) else ov
                if tipo is None:
                    continue
            if NATURAL:
                if andando is None:      # quem está andando/correndo já está em ação: o ciclo não recebe pose de reação
                    fut = fn(min(fim - ini, tl + 0.1), fim - ini).get("atores", [])
                    andando = [k < len(fut) and float(np.linalg.norm(np.asarray(fut[k]["pos"]) - np.asarray(a["pos"]))) > 0.02
                               for k, a in enumerate(est.get("atores", []))]
                if andando[i]:
                    continue
                if tipo == "voo" or tipo == "debate" or (st.get("incl") is None and st["pos"][2] < 0.05):
                    gi, gf = grupo(pid)
                    st["pose"] = AN.atuar(st["P"], st["pose"], st["vista"], tipo, t, gi, gf, PAL_INI, i)
            elif tipo in MOV_TODOS or (st.get("incl") is None and st["pos"][2] < 0.05):
                st["_tl"] = tl; mover(st, tipo, t, i)
    if NATURAL:     # nenhum braço cruzando: a mão que passa do meio do corpo volta para o próprio lado
        for st in est.get("atores", []):
            if st.get("incl") is None:
                st["pose"] = AN.corrigir_cruzamento(st["P"], st["pose"], st["vista"])
    if est.get("cam"):
        est["cam"] = dict(est["cam"], zoom=est["cam"]["zoom"] * (1 + 0.03 * tl / (fim - ini)))
    return est


def render_cena(est, n, t, tl):
    Pc = placa(est["placa"]); camr = est["cam"]
    pesos, grade = luz(est, Pc, t)
    des, perto, atores = cena_canvas(Pc, est, t)
    kw = dict(pesos=pesos, grade=grade, semente_grao=n)
    rosto_y = None
    if perto is not None or est.get("chao"):
        kw.update(personagem=des, profundidade_personagem=(perto if perto is not None else 0.05))
    if perto is not None:
        st0 = min(atores, key=lambda r: r[1][2])[0]
        kw["tom_personagem"] = X1.fazer_tom({"pe_mundo": list(map(float, st0["pos"])), "altura_m": AE.altura(st0["P"])})
        _, rosto_y, _ = cabeca_tela(Pc, camr, st0)
    img = np.ascontiguousarray(AT.compor(Pc, camr, **kw))
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.drawImage(GF.skimg(img), 0, 0)
    sombras(cv, Pc, camr, est)
    extras(cv, Pc, camr, est, tl, t)
    if est.get("iris") is not None:
        k = est["iris"]; r = (1 - k) * OH * 0.9
        pth = skia.Path(); pth.addRect(skia.Rect.MakeWH(OW, OH)); pth.addCircle(OW / 2, OH * 0.48, max(0.0, r)); pth.setFillType(skia.PathFillType.kEvenOdd)
        cv.drawPath(pth, GF.pt(0xFF000000))
    return GF.snap(s), rosto_y


def quadro(n):
    est = estado(n); tl, t = est["tl"], est["t"]; rosto_y = None
    if est.get("insert"):
        img = est["insert"](t)
        if est.get("particulas_roxas"):
            s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.drawImage(GF.skimg(img), 0, 0)
            G5.faiscas(cv, OW / 2, OH * 0.55, t, 4, n=40, alcance=700, cor=G5.ROXO_C, gravidade=-0.3); img = GF.snap(s)
    elif est.get("divisao"):
        paineis = []
        for i, sub in enumerate(est["divisao"]):
            sub.update(t=t, tl=tl); im, ry = render_cena(sub, n, t, tl); paineis.append(im)
        img = G5.tela_dividida(paineis, t)
    else:
        img, rosto_y = render_cena(est, n, t, tl)
    ent = est["entrada"]
    if ent == "chicote" and tl < 0.13:
        kx = int(140 * (1 - tl / 0.13)) * 2 + 1; img = cv2.blur(img, (max(3, kx), 1))
    elif ent == "flash" and tl < 0.12:
        a = 0.85 * (1 - tl / 0.12); img = (img * (1 - a) + 255 * a).astype(np.uint8)
    trm = est.get("tremida")
    if trm and trm[0] <= tl <= trm[1]:
        rng = np.random.default_rng(n); f = est.get("tremida_forca", 1.0)
        amp = 0.014 * OW * f * (1 - 0.7 * (tl - trm[0]) / max(1e-3, trm[1] - trm[0]))
        Mt = np.float32([[1.03, 0, rng.uniform(-amp, amp) - 0.015 * OW], [0, 1.03, rng.uniform(-amp, amp) - 0.015 * OH]])
        img = cv2.warpAffine(img, Mt, (OW, OH), borderMode=cv2.BORDER_REFLECT)
    if est.get("rolo"):
        Mr = cv2.getRotationMatrix2D((OW / 2, OH / 2), est["rolo"], 1.0 + abs(est["rolo"]) * 0.012)
        img = cv2.warpAffine(img, Mr, (OW, OH), borderMode=cv2.BORDER_REFLECT)
    imp = est.get("impacto")
    if imp and 0.0 <= imp[1] - imp[0] < 2.0 / FPS:
        img = G6.quadro_impacto(img, 1.0)
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.drawImage(GF.skimg(img), 0, 0)
    if t < FIM_VOZ + 0.1 and est["id"] not in ("Z36", "Z39") and not est.get("sem_legenda"):
        LEG.desenhar(cv, t, rosto_y)
    GF.marca_dagua(cv)
    return GF.snap(s)


def segmento(n0, n1, saida_):
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "pipe:0",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", str(saida_)], stdin=subprocess.PIPE)
    for n in range(n0, n1):
        ff.stdin.write(np.ascontiguousarray(quadro(n)).tobytes())
        if (n - n0) % 60 == 0:
            print(f"{saida_.name}: {n - n0}/{n1 - n0}", flush=True)
    ff.stdin.close(); ff.wait()


def gravar_saidas():
    sd = P_ / "saida"; sd.mkdir(exist_ok=True); mapa = []
    for item in MAPA:
        pal, pid, acao = item[:3]; ini = INI[pid]
        cands = [p["ini"] for p in PAL if _limpa(p["w"]) == pal.lower() and p["ini"] >= ini - 0.05]
        tt = min(cands) if cands else w(pal); real = plano_em(tt)[0]
        if SUBS.get(real) == pid:
            pid = real
        mapa.append(dict(palavra=pal, t=round(tt, 3), plano=pid, plano_no_instante=real, acao=acao))
    (sd / "mapa_fala_imagem.json").write_text(json.dumps(mapa, ensure_ascii=False, indent=1) + "\n")
    (sd / "legendas.json").write_text(json.dumps(LEG.b, ensure_ascii=False, indent=1) + "\n")
    (sd / "planos.json").write_text(json.dumps([dict(id=p[0], ini=p[1], fim=round(p[2], 3), entrada=p[4]) for p in PLANOS], ensure_ascii=False, indent=1) + "\n")


def main():
    a = sys.argv; N = int(round(DUR * FPS))
    gravar_saidas()
    if "--png" in a:
        pasta = Path(a[a.index("--png") + 1]); pasta.mkdir(parents=True, exist_ok=True)
        qs = a[a.index("--quadros") + 1]
        lista = [int(round(INI[x] * FPS + 15)) if x in INI else int(x) for x in qs.split(",")]
        for n in lista:
            cv2.imwrite(str(pasta / f"q{n:04d}_{plano_em(n / FPS)[0]}.png"), cv2.cvtColor(quadro(n), cv2.COLOR_RGB2BGR))
        return
    if "--seg" in a:
        segmento(int(a[a.index("--de") + 1]), int(a[a.index("--ate") + 1]), Path(a[a.index("--seg") + 1])); return
    simult = int(os.environ.get("TRABALHADORES", "3")); trab = int(os.environ.get("SEGMENTOS", "12"))
    tmp = P_ / "_cache" / "segmentos"; tmp.mkdir(parents=True, exist_ok=True)
    for f in tmp.glob("seg_*.mp4"):
        f.unlink()
    cortes = [round(N * i / trab) for i in range(trab + 1)]
    fila = list(range(trab)); rodando = []
    while fila or rodando:
        rodando = [p for p in rodando if p.poll() is None]
        while fila and len(rodando) < simult:
            i = fila.pop(0)
            rodando.append(subprocess.Popen([sys.executable, __file__, "--seg", str(tmp / f"seg_{i}.mp4"), "--de", str(cortes[i]), "--ate", str(cortes[i + 1])],
                                            env=dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")))
        time.sleep(2)
    faltas = []
    for i in range(trab):
        nq = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=nb_read_frames",
                                 "-of", "csv=p=0", str(tmp / f"seg_{i}.mp4")], capture_output=True, text=True).stdout.strip() or 0)
        if nq != cortes[i + 1] - cortes[i]:
            faltas.append((i, cortes[i] + nq, cortes[i + 1]))
    for i, de, ate in faltas:
        subprocess.run([sys.executable, __file__, "--seg", str(tmp / f"seg_{i}b.mp4"), "--de", str(de), "--ate", str(ate)],
                       env=dict(os.environ, OMP_NUM_THREADS="1"), check=True)
    ordem = []
    for i in range(trab):
        ordem.append(tmp / f"seg_{i}.mp4")
        if (tmp / f"seg_{i}b.mp4").exists() and any(f[0] == i for f in faltas):
            ordem.append(tmp / f"seg_{i}b.mp4")
    (tmp / "lista.txt").write_text("".join(f"file '{p}'\n" for p in ordem))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "lista.txt"), "-c", "copy",
                    str(P_ / "_cache" / "video_sem_audio.mp4")], check=True)
    nq = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=nb_read_frames",
                             "-of", "csv=p=0", str(P_ / "_cache" / "video_sem_audio.mp4")], capture_output=True, text=True).stdout.strip() or 0)
    print("ok:", P_ / "_cache" / "video_sem_audio.mp4", nq, "quadros (esperado", N, ")")


if __name__ == "__main__":
    main()

