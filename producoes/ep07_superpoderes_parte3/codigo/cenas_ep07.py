#!/usr/bin/env python3
"""EP07 — Parte 3: "A primeira missão" — decupagem, animação e composição (motor do EP06, padrão novo do canal).

Padrão aprovado pelo diretor em 03/12/2026 para a Parte 3 em diante: ELENCO=v2 (elenco v2.1), ATUACAO=natural (pose a
pose, sem tremor, nenhum braço cruzando) e LUZ=ref (luz das referências). Já ficam ligados aqui (setdefault).
Cada plano é uma função do tempo local que devolve o ESTADO do quadro; o mapa fala → imagem fica em MAPA.
Efeitos novos (criatura, pilares, tornado, esfera, dispositivo, inserts): graficos_ep07.py.
Uso: cenas_ep07.py [--png pasta --quadros ID,ID,N...] | [--seg arq --de N --ate M] | (sem argumentos: vídeo sem áudio)
"""
import os
os.environ.setdefault("ELENCO", "v2"); os.environ.setdefault("ATUACAO", "natural"); os.environ.setdefault("LUZ", "ref")
import copy, json, math, os, re, subprocess, sys, time
from pathlib import Path
from types import SimpleNamespace
import numpy as np, cv2, skia

AQUI = Path(__file__).resolve().parent; P_ = AQUI.parent; RAIZ = P_.parents[1]
for sub in ("", "cenografia/testes", "personagens/heitor/extensoes/x1_tom_de_luz", "personagens/heitor/extensoes/x2_voo",
            "producoes/ep02_presente_videogame/codigo", "personagens/criancas", "producoes/ep05_superpoderes/codigo",
            "producoes/ep06_superpoderes_parte2/codigo"):
    sys.path.insert(0, str(RAIZ / sub))
sys.path.insert(0, str(AQUI))
import atores_ep02 as AE, graficos_ep02 as GF, graficos_ep05 as G5, graficos_ep06 as G6, placas_ep06 as PL   # noqa: E402
import graficos_ep07 as G7                                                              # noqa: E402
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
for _P in (HE, JU, DA, VI):     # olho branco só no susto (diretor, 03/12/2026): "curioso" para descoberta e dúvida
    AN.instalar_curioso(_P)
if NATURAL:     # caminhada natural (03/12/2026): de frente/costas, braço oposto com cotovelo (atuacao_natural.locomocao); passo de verdade = perfil
    for _P in (HE, JU, DA, VI):
        if not getattr(_P.A, "_loc_natural", False):
            _P.A._loc_orig = _P.A.pose_locomocao; _P.A._loc_natural = True
            _P.A.pose_locomocao = (lambda P_: (lambda t, vista="perfil", tipo="caminhada": AN.locomocao(P_, P_.A._loc_orig, t, vista, tipo)))(_P)
if NATURAL:     # referências: cabeça quase parada (só respiração e peso), nunca tremendo
    _parado = AE.parado

    def _parado_natural(P, vista, t, extra=None, tremer=0.0, base=None):
        p = _parado(P, vista, t, extra=extra, tremer=0.0, base=base)
        p["cabeca"] -= 1.2 * math.sin(2 * math.pi * t / 2.7)
        return p
    AE.parado = _parado_natural
FPS = 30; OW, OH = 1080, 1920
NARR = RAIZ / "narracao" / "edicoes" / "ep07_narracao"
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
PORTAL_A = (0.6, 42.0, 18.5)                                                    # o mesmo portal, mais baixo, nos planos da rua (CEN_a) com a criatura


def _vil(Pc, tl, rosto="sorriso_mau", vista="frente", direcao=1, fn=None, pos=CEN_V):
    trj = tr(VI, Pc, pos, vista, direcao, rosto)
    if fn:
        trj.faz(tipo="funcao", t0=0.0, fn=fn, ease=0.3)
    return trj


def _kids(Pc, tl, posd=CEN_K, rostos=("preocupacao", "preocupacao", "preocupacao"), vista="costas", fns=None, direcoes=(1, 1, 1)):
    out = []
    for (P, k), r, dr in zip(((HE, "H"), (JU, "J"), (DA, "D")), rostos, direcoes):
        trj = tr(P, Pc, posd[k], vista, dr, r)
        if fns and fns.get(k):
            trj.faz(tipo="funcao", t0=0.0, fn=fns[k], ease=0.25)
        out.append(trj)
    return out




# ======================================================================= poses reaproveitadas do EP06
def lancar_frente(P, v, t, k, **extra):
    """Braço da frente estendido PARA ONDE O PERSONAGEM OLHA (no 3/4, para a esquerda da tela), palma aberta."""
    p = pose(P, v, t, **extra)
    M = P.H.esqueleto(p, v); o = M["braco_d"].mapXY(0, 0)
    alvo_m = (o.x() - 0.9 * P.H.OSS["braco"] * 1.9 * k - 0.05, o.y() + (1 - k) * 1.3 * P.H.OSS["braco"])
    P.G.ik_braco(p, v, "d", alvo_m, cotovelo=None); p["mao_vista_d"] = "palma"; p["dedos_d"] = P.G.mao("aberta")
    return p


_ABRE_MAO = {}


def mao_a_frente(P, p, v, k, ante=-100.0, esc=0.5):
    """Mão d diante da barriga/peito, palma para cima, com o antebraço vindo PARA A CÂMERA (escorço esc_antebraco_d):
    cotovelo baixo, junto do corpo, do próprio lado. De frente/3/4 a IK 2D deixava o braço aberto na horizontal com o
    antebraço dobrado para dentro (parecia mão dobrada). A abertura do braço é a menor (calculada uma vez por
    personagem/vista) em que a mão não chega ao meio do corpo (QA: nenhum braço cruzando)."""
    if k <= 0:
        return p
    ch = (P.nome, v, ante)
    if ch not in _ABRE_MAO:
        _ABRE_MAO[ch] = 40.0
        for b in range(12, 42, 2):
            q = P.H.pose_base(v); q.update(braco_d=float(b), antebraco_d=ante, esc_antebraco_d=esc)
            r = AN.corrigir_cruzamento(P, q, v)
            if abs(r["antebraco_d"] - q["antebraco_d"]) < 0.1 and not AN.braco_cruzando(P, q, v):
                _ABRE_MAO[ch] = float(b); break
    b0, a0 = p.get("braco_d", 0.0), p.get("antebraco_d", 0.0)
    p.update(braco_d=lerp(b0, _ABRE_MAO[ch], k), antebraco_d=lerp(a0, ante, k), esc_antebraco_d=lerp(1.0, esc, k))
    if k > 0.5:
        p["mao_vista_d"] = "palma"
    return p


def olhar_mao(P, v, t, k=1.0, **extra):
    """Ergue a mão diante do peito, palma para cima, e olha a palma (o poder falhou)."""
    p = pose(P, v, t, **extra)
    if NATURAL and v != "perfil":
        return mao_a_frente(P, p, v, k, ante=-112.0)
    M = P.H.esqueleto(p, v); o = M["braco_d"].mapXY(0, 0)
    P.G.ik_braco(p, v, "d", (o.x() - 0.35 * P.H.OSS["braco"], o.y() + 0.9 * P.H.OSS["braco"]), cotovelo=None); p["mao_vista_d"] = "palma"
    return p


def agachar_maos_chao(P, v, t, k):
    """Agacha com os joelhos para fora e leva cada mão ao chão do próprio lado."""
    sj = -1 if v == "costas" else 1
    p = pose(P, v, t, raiz=[0.0, 0.55 * k], coxa_d=22 * k * sj, canela_d=-44 * k * sj, coxa_e=-22 * k * sj, canela_e=44 * k * sj, tronco=0, cabeca=-8 * k)
    if k > 0:
        hH = P.altura_H
        for l in "de":
            sx = -P.G.lado_tela(v, l)
            alvo_m = (sx * (0.3 + 0.25 * k), -(hH * 0.55) * (1 - k) - 0.25 * k)
            P.G.ik_braco(p, v, l, alvo_m, cotovelo=None); p[f"dedos_{l}"] = P.G.mao("aberta")
    return p


def segurar_aparelho(P, v, t, k=1.0, **extra):
    """De 3/4: o braço à frente, cotovelo dobrado, palma para cima, segurando o aparelho diante do corpo (antes, de
    frente, a mão ficava na cintura com o cotovelo para fora e parecia dobrada para trás)."""
    if not NATURAL or v == "perfil":
        p = lancar_frente(P, v, t, 0.1 + 0.3 * k, **extra); p["dedos_d"] = P.G.mao("aberta"); return p
    p = pose(P, v, t, **extra); p["dedos_d"] = P.G.mao("aberta")
    return mao_a_frente(P, p, v, k, ante=-96.0)


def segurar_frente(P, v, t, k=1.0, **extra):
    """Mão direita à frente do peito, do próprio lado, palma para cima (segura o dispositivo)."""
    p = pose(P, v, t, **extra)
    M = P.H.esqueleto(p, v); o = M["braco_d"].mapXY(0, 0); Lb = P.H.OSS["braco"]
    P.G.ik_braco(p, v, "d", (o.x() + 0.15 * Lb * (1 if o.x() >= 0 else -1), o.y() + (1.75 - 0.6 * k) * Lb), cotovelo=None)
    p["mao_vista_d"] = "palma"; p["dedos_d"] = P.G.mao("aberta")
    return p


# ======================================================================= 1. os poderes somem
def A01(tl, d):   # "A energia roxa envolveu os três amigos": os três na espiral, flutuando (gancho no 1º segundo)
    Pc = placa("CEN_a")
    kids = _kids(Pc, tl, rostos=("preocupacao", "preocupacao", "preocupacao"), vista="frente", fns={      # tensão, não susto
        k: (lambda v, t, tl_, P=P, i=i: pose(P, v, t, braco_d=70 + 15 * math.sin(tl_ * 2.2 + i), antebraco_d=35, braco_e=-70 - 15 * math.sin(tl_ * 2.0 + i), antebraco_e=-35))
        for i, (k, P) in enumerate((("H", HE), ("J", JU), ("D", DA)))})
    sts = []
    for x in kids:
        st = ator(x, tl); st["pos"] = st["pos"] + [0, 0, 0.35 + 0.05 * math.sin(tl * 2)]; sts.append(st)
    est = dict(placa="CEN_a", cam=cam(Pc, (0.1, 9.0, 1.1), tl, d, 1.3, 1.6, curva=suave), atores=sts, hora="escuro", luz_roxa=1.0)
    return fx(est, lambda cv, X: [X.espiral_ator(i, tl + 3, 1.0) for i in range(3)])


def _close_some(idx, cor_fx):
    """Close de um dos três na espiral: o brilho do próprio poder se apaga ("em segundos, seus poderes desapareceram")."""
    def f(tl, d):
        est = A01(tl + 2.5 + 0.4 * idx, d)
        pos = CEN_K["HJD"[idx]]
        est["cam"] = cam(placa("CEN_a"), (pos[0], pos[1], 1.3), tl, d, 2.3, 2.7)
        k = max(0.0, 1.0 - tl / max(0.3, d * 0.9))
        if cor_fx == "raio":
            return fx(est, lambda cv, X: (X.arcos_mao(idx, "d", 26, tl, k), X.arcos_mao(idx, "e", 26, tl + 0.3, k)))
        return fx(est, lambda cv, X: X.aura_ator(idx, tl, 0.8 * k, cor_fx))
    return f


A02h = _close_some(0, "raio"); A02j = _close_some(1, 0xFFC08A4A)


def A03(tl, d):   # "desapareceram!": a espiral se desfaz num clarão e os três caem no chão (vista alta)
    Pc = placa("CEN_alto")
    sts = []
    for i, (P, k, dr) in enumerate(((HE, "H", -1), (JU, "J", 1), (DA, "D", 1))):
        ini = V(CEN_K[k]) + [0, 0, 0.4]
        sts.append(arremesso(P, Pc, ini, CHAO_K[k], 0.15 + 0.05 * i, 0.45, tl, giro_fim=-90 * dr, altura=0.5, direcao=dr))
    est = dict(placa="CEN_alto", cam=cam(Pc, (0.0, 8.0, 0.0), tl, d, 1.3, 1.45, curva=saida), atores=sts, hora="escuro",
               tremida=(0.6, 1.1), tremida_forca=1.2, impacto=(0.6, tl), luz_roxa=max(0.0, 1.0 - tl / 0.5))
    fx(est, lambda cv, X: G6.onda_roxa(cv, *X.tela((0.0, 8.6, 0.8)), 160, tl / 0.8))
    for k in "HJD":
        fx(est, lambda cv, X, k=k: X.poeira_mundo(CHAO_K[k], tl, max(0.0, 1 - (tl - 0.6) / 1.0) if tl > 0.6 else 0.0))
    return est


def P03(tl, d):   # "Heitor tentou soltar eletricidade,": a mão estende; só estala e solta fumacinha
    Pc = placa("CEN_b"); pos = (-0.6, 12.6, 0.0); tn = wl("P03", "eletricidade") + 0.5
    trj = tr(HE, Pc, pos, "tres_quartos", 1, "bravo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: lancar_frente(HE, v, t, 0.45 + 0.55 * suave(tl_ / 0.4), raiz=[0.0, 0.25 * (1 - suave(tl_ / 0.5))], tronco=10), ease=0.2)
    trj.faz(tipo="funcao", t0=tn + 0.2, fn=lambda v, t, tl_: lancar_frente(HE, v, t, 0.45, cabeca=10), ease=0.35)   # baixa o braço olhando a mão (sem cruzar)
    trj.rosto(0.0, "bravo").rosto(tn, "curioso", (0.6, 0.4)).rosto(tn + 0.6, "preocupacao", (0.6, 0.4))
    est = dict(placa="CEN_b", cam=cam(Pc, (pos[0], pos[1], 0.95), tl, d, 1.2, 1.45), atores=[ator(trj, tl)], hora="escuro")
    fx(est, lambda cv, X: X.arcos_mao(0, "d", 30, tl, max(0.0, 0.6 - abs(tl - tn + 0.5) / 0.4)))
    return fx(est, lambda cv, X: X.falha_mao(0, "d", tl, 1.0 if tl > tn - 0.1 else 0.0))


def P04(tl, d):   # "Jubileu tentou controlar a terra": força, a pedra treme e afunda
    Pc = placa("CEN_b"); pos = (-0.3, 12.4, 0.0); tn = wl("P04", "terra") + 0.2
    trj = tr(JU, Pc, pos, "frente", 1, "bravo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(JU, v, t, braco_d=40 + 90 * suave(tl_ / 0.8), antebraco_d=30, braco_e=-40 - 90 * suave(tl_ / 0.8), antebraco_e=-30,
                                                             dedos_d=JU.G.mao("punho"), dedos_e=JU.G.mao("punho"), raiz=[0.0, 0.12]), ease=0.2)
    trj.faz(tipo="funcao", t0=tn, fn=lambda v, t, tl_: pose(JU, v, t, braco_d=15, braco_e=-15, cabeca=12, tronco=6), ease=0.4)
    trj.rosto(0.0, "bravo").rosto(tn - 0.2, "curioso").rosto(tn + 0.4, "triste")
    est = dict(placa="CEN_b", cam=cam(Pc, (pos[0], pos[1], 0.7), tl, d, 1.3, 1.55), atores=[ator(trj, tl)], hora="escuro")

    def pedra(cv, X):
        k = 0.25 * suave(tl / 0.9) * (1 - suave((tl - tn) / 0.4)); b = X.tela((pos[0] + 0.6, pos[1] - 0.5, 0.0))
        top = X.tela((pos[0] + 0.6, pos[1] - 0.5, 0.15 + k))
        hp = b[1] - top[1]; X.pedra(b[0] + 3 * math.sin(tl * 40) * (tl < tn), b[1], hp * 2.4, hp, semente=77)
    return chao(est, pedra)


def P05(tl, d):   # "e Davi tentou voar...": pula, tenta decolar e cai sentado
    Pc = placa("CEN_b"); pos = (0.0, 12.4, 0.0); tv = wl("P05", "voar")
    trj = tr(DA, Pc, pos, "frente", 1, "bravo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: voo("impulso", v, t), ease=0.2)
    trj.faz(tipo="pulo", t0=0.35, dur=0.55, altura=0.45, bracos=20)
    trj.faz(tipo="funcao", t0=0.95, fn=lambda v, t, tl_: dict(PO.sentado(DA, v), braco_d=40, antebraco_d=20, braco_e=-40, antebraco_e=-20), ease=0.12)
    trj.rosto(0.0, "bravo").rosto(0.8, "curioso").rosto(tv + 0.4, "triste")
    est = dict(placa="CEN_b", cam=cam(Pc, (pos[0], pos[1], 0.9), tl, d, 1.15, 1.35), atores=[ator(trj, tl)], hora="escuro", tremida=(0.95, 1.2))
    return fx(est, lambda cv, X: X.poeira_mundo(pos, tl, max(0.0, 1 - (tl - 0.95) / 0.8) if tl > 0.95 else 0.0))


def N06(tl, d):   # "mas nada funcionava!": os três olham as próprias mãos, sem poder nenhum
    Pc = placa("CEN_a")
    kids = _kids(Pc, tl, posd=CHAO_K, rostos=("triste", "triste", "triste"), vista="frente", fns={
        k: (lambda v, t, tl_, P=P: olhar_mao(P, v, t, k=suave(tl_ / 0.5), cabeca=10 * suave(tl_ / 0.4))) for k, P in (("H", HE), ("J", JU), ("D", DA))})
    for x in kids:
        x.rosto(0.0, "curioso", (0.4, 0.8)).rosto(0.5, "triste", (0.4, 0.8))
    return dict(placa="CEN_a", cam=cam(Pc, (0.1, 6.9, 1.0), tl, d, 1.25, 1.6, curva=saida), atores=[ator(x, tl) for x in kids], hora="escuro", luz_roxa=0.4)


# ======================================================================= 2. o plano do vilão
def V07(tl, d):   # "O vilão revelou que precisava": anda até eles, imponente; os três recuam um passo
    # entra andando de PERFIL (passo de verdade, pé plantado; de frente o ciclo do rig quase não mexe as pernas), para
    # diante deles e se vira de frente
    # (entra pela direita e para no vão entre o Davi e o Jubileu, sem passar atrás de ninguém)
    Pc = placa("CEN_a"); fim = V([0.75, 10.2, 0.0]); dur_a = min(0.95, d - 0.45); L = dur_a * AE.vel(VI, "caminhada")
    ini = fim + V([L, 0.0, 0.0])
    trj = tr(VI, Pc, ini, "perfil", -1, "sorriso_mau")
    trj.faz(tipo="andar", t0=0.0, dur=dur_a, vista="perfil", eixo_vet=V([-1.0, 0.0, 0.0]), sentido=1)
    trj.faz(tipo="parar", t0=dur_a, dur=0.15, vista="perfil")
    trj.faz(tipo="virar", t0=dur_a + 0.15, vistas=["perfil", "tres_quartos", "frente"], passo=0.1, direcao=1)
    kids = _kids(Pc, tl, posd=CHAO_K, rostos=("preocupacao", "preocupacao", "preocupacao"), vista="costas")
    return dict(placa="CEN_a", cam=cam(Pc, lambda s: trj.estado(s)["pos"] + [0, 0, 1.5], tl, d, 1.2, 1.45, atraso=0.4), atores=[ator(trj, tl)] + [ator(x, tl) for x in kids],
                hora="escuro", brilho_armadura=1.5)


def L21(tl, d):   # "dos poderes dos três para abrir um portal": ergue a mão e suga a energia que sobrou nos três
    Pc = placa("CEN_alto"); k = suave(tl / d)
    vil = _vil(Pc, tl, "ameaca", pos=(0.3, 10.2, 0.0), fn=lambda v, t, tl_: pose(VI, v, t, braco_d=150, antebraco_d=10, mao_vista_d="palma", dedos_d=VI.G.mao("aberta")))
    kids = _kids(Pc, tl, posd=CHAO_K, rostos=("preocupacao", "preocupacao", "preocupacao"), vista="frente")   # sendo drenados: tensão
    est = dict(placa="CEN_alto", cam=cam(Pc, (0.2, 8.4, 0.4), tl, d, 1.1, 1.3), atores=[ator(vil, tl)] + [ator(x, tl) for x in kids], hora="escuro", brilho_armadura=2.0)
    return fx(est, lambda cv, X: X.drenar(0, [1, 2, 3], tl, k))


def L22(tl, d):   # "e libertar uma criatura monstruosa!": o plano em holograma; as correntes se partem
    return dict(insert=lambda t: G7.insert_libertar(t, tl / d))


def L22b(tl, d):  # corte em "monstruosa": os olhos, de perto
    return dict(insert=lambda t: G7.insert_libertar(t, 1.0, zoom=suave(tl / 0.5)))


def L23(tl, d):   # "De repente, o céu ficou completamente escuro": câmera baixa olhando o céu, que fica preto
    Pc = placa("CEN_ceu"); k = suave(tl / (d * 0.7))
    return dict(placa="CEN_ceu", cam=cam(Pc, (0.6, 40.0, 24.0), tl, d, 1.0, 1.2, yf=0.35), atores=[], hora="escuro", ceu_escuro=k, cena_anima=True,
                relampago=(tl * 1.7) % 1.0)


def L24(tl, d):   # "e uma enorme rachadura roxa surgiu entre as nuvens!": a fenda abre
    Pc = placa("CEN_ceu"); k = saida(tl / (d * 0.7))
    est = dict(placa="CEN_ceu", cam=cam(Pc, (0.6, 40.0, 24.0), tl, d, 1.2, 1.45, yf=0.35), atores=[], hora="escuro", ceu_escuro=1.0, cena_anima=True,
               tremida=(0.0, 0.6), tremida_forca=0.6)
    return fx(est, lambda cv, X: X.portal(k, tl))


def L26(tl, d):   # "Mas, quando o portal se abriu,": o vilão ri de braços abertos contra a luz do portal
    Pc = placa("CEN_b")
    trj = _vil(Pc, tl, "ameaca", fn=lambda v, t, tl_: pose(VI, v, t, braco_d=110, antebraco_d=10, braco_e=-110, antebraco_e=-10, dedos_d=VI.G.mao("aberta"),
                                                            dedos_e=VI.G.mao("aberta"), cabeca=-10, raiz=[0.0, 0.03 * abs(math.sin(tl_ * 6))]), pos=(0.3, 12.5, 0.0))
    trj.rosto(0.0, "ameaca", None, {"abertura": 0.9})
    est = dict(placa="CEN_b", cam=cam(Pc, (0.3, 12.5, 1.6), tl, d, 1.35, 1.6, curva=suave), atores=[ator(trj, tl)], hora="escuro", brilho_armadura=2.0, luz_roxa=0.8,
               ceu_escuro=1.0, rolo=4.0)
    return fx(est, lambda cv, X: X.portal_mundo((0.6, 70.0, 15.0), 1.0, tl, sombra=1.0, escala=0.7))


def L27(tl, d):   # "algo inesperado aconteceu...": crash-zoom: os olhos vermelhos acendem na fenda
    Pc = placa("CEN_ceu")
    est = dict(placa="CEN_ceu", cam=cam(Pc, (0.6, 40.0, 25.0), tl, d, 1.6, 2.6, yf=0.35, curva=saida), atores=[], hora="escuro", ceu_escuro=1.0, cena_anima=True,
               tremida=(0.3, 0.8), tremida_forca=0.8)
    return fx(est, lambda cv, X: X.portal(1.0, tl, sombra=1.0, olhos=suave((tl - 0.3) / 0.3)))


# ======================================================================= 3. a criatura
def C28(tl, d):   # "Uma criatura gigantesca saiu de dentro dele": ela sobe pela fenda e ruge
    Pc = placa("CEN_ceu"); k = suave(tl / 1.5); tr_ = wl("C28", "saiu")
    est = dict(placa="CEN_ceu", cam=cam(Pc, (0.6, 40.0, 24.0), tl, d, 1.15, 1.0, yf=0.4, curva=saida), atores=[], hora="escuro", ceu_escuro=1.0, cena_anima=True,
               tremida=(0.2, d), tremida_forca=0.5 + 0.6 * k)
    boca = suave((tl - tr_) / 0.3) * (1 - suave((tl - tr_ - 1.0) / 0.4))
    return fx(est, lambda cv, X: X.criatura_mundo(tl, k=k, boca=boca, bracos=(25 + 30 * boca, 25 + 30 * boca)))


def G28(tl, d):   # "e agarrou o próprio vilão,": a mão gigante desce e o agarra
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


def G29(tl, d):   # "absorvendo toda a energia de sua armadura!": a energia sobe do núcleo; a armadura racha e apaga
    Pc = placa("CEN_b"); k = suave(tl / d)
    trj = _vil(Pc, tl, "medo", pos=(0.3, 12.5, 0.0), fn=lambda v, t, tl_: pose(VI, v, t, braco_d=80, antebraco_d=40, braco_e=-80, antebraco_e=-40))
    sv = ator(trj, tl); sv["pos"] = sv["pos"] + [0, 0, 0.5 + 0.3 * k]
    est = dict(placa="CEN_b", cam=cam(Pc, (0.3, 12.5, 1.9), tl, d, 1.25, 1.45), atores=[sv], hora="escuro", ceu_escuro=1.0, luz_roxa=0.6,
               brilho_armadura=1.6 * (1 - k), tremida=(0.0, d), tremida_forca=0.5)
    return fx(est, lambda cv, X: (X.mao_sobre(0, 1.0, 1.0, tl), X.rachar(0, k), X.absorver_armadura(0, tl, 1.0 - 0.3 * k)))


def C29c(tl, d):  # "armadura!": a energia acende no peito da criatura
    Pc = placa("CEN_ceu"); k = suave(tl / (d * 0.7))
    est = dict(placa="CEN_ceu", cam=cam(Pc, (0.6, 40.0, 22.0), tl, d, 1.35, 1.6, yf=0.42), atores=[], hora="escuro", ceu_escuro=1.0, cena_anima=True, luz_roxa=0.5 * k)
    return fx(est, lambda cv, X: X.criatura_mundo(tl, k=1.0, energia=k, bracos=(30, 30)))


def C30(tl, d):   # "Agora, o verdadeiro inimigo estava livre!": os três, de costas, olham para o céu: a criatura enorme
    Pc = placa("CEN_a")
    posd = {kk: tuple(V(LONGE_K[kk]) + [0, 2.0, 0]) for kk in "HJD"}
    kids = _kids(Pc, tl, posd=posd, rostos=(None, None, None), vista="costas")
    est = dict(placa="CEN_a", cam=cam(Pc, (0.0, 12.0, 4.0), tl, d, 1.0, 1.2, yf=0.5, curva=suave), atores=[ator(x, tl) for x in kids], hora="escuro", luz_roxa=0.8,
               ceu_escuro=1.0, portal_p=PORTAL_A, leg_fixo=0.56)
    return fx(est, lambda cv, X: X.criatura_mundo(tl, k=1.0, energia=1.0, escala=0.9))


def C30b(tl, d):  # "livre!": ela ruge (crash-zoom)
    Pc = placa("CEN_ceu"); boca = suave(tl / 0.25)
    est = dict(placa="CEN_ceu", cam=cam(Pc, (0.6, 40.0, 29.0), tl, d, 1.8, 2.3, yf=0.42, curva=saida), atores=[], hora="escuro", ceu_escuro=1.0, cena_anima=True,
               tremida=(0.1, d), tremida_forca=1.0)
    return fx(est, lambda cv, X: X.criatura_mundo(tl, k=1.0, energia=1.0, boca=boca, bracos=(55, 55)))


# ======================================================================= 4. juntos
def H31(tl, d):   # "Heitor percebeu que a única chance de vencer": close; o medo vira decisão
    Pc = placa("CEN_a"); p = V(LONGE_K["H"]) + [0, 2.0, 0]; tp = wl("H31", "percebeu"); tu = wl("H31", "única")
    trj = tr(HE, Pc, p, "frente", 1, "medo")
    trj.rosto(0.0, "medo", (0.0, -0.8)).rosto(tp + 0.1, "pensativo", (0.6, -0.3)).rosto(tu, "bravo", (0.0, 0.0))
    est = dict(placa="CEN_a", cam=cam(Pc, (p[0], p[1], 1.25), tl, d, 3.4, 3.9, curva=suave), atores=[ator(trj, tl)], hora="escuro", luz_roxa=0.5)
    return est


def H31b(tl, d):  # "era unir os poderes dos três.": olham um para o outro; o brilho de cada poder volta e se liga
    Pc = placa("CEN_a"); k = suave((tl - 0.4) / 0.8)
    posd = {kk: tuple(V(LONGE_K[kk]) + [0, 2.0, 0]) for kk in "HJD"}
    kids = _kids(Pc, tl, posd=posd, rostos=("bravo", "bravo", "bravo"), vista="frente", fns={
        "H": lambda v, t, tl_: pose(HE, v, t, braco_e=-55, antebraco_e=-50, dedos_e=HE.G.mao("punho")),
        "J": lambda v, t, tl_: pose(JU, v, t, braco_d=55, antebraco_d=50, dedos_d=JU.G.mao("punho")),
        "D": lambda v, t, tl_: pose(DA, v, t, braco_d=40, antebraco_d=35, braco_e=-40, antebraco_e=-35, dedos_d=DA.G.mao("punho"), dedos_e=DA.G.mao("punho"))})
    kids[0].rosto(0.0, "bravo", (0.9, 0.0)).rosto(0.9, "bravo", (0.0, 0.0)); kids[1].rosto(0.0, "bravo", (-0.9, 0.0)).rosto(0.9, "bravo", (0.0, 0.0))
    kids[2].rosto(0.0, "bravo", (-0.9, 0.0)).rosto(0.9, "bravo", (0.0, 0.0))
    est = dict(placa="CEN_a", cam=cam(Pc, (0.0, 7.6, 1.0), tl, d, 1.35, 1.6), atores=[ator(x, tl) for x in kids], hora="escuro", luz_roxa=0.4 * (1 - k))
    return fx(est, lambda cv, X: (X.arcos_mao(0, "e", 22, tl, k), X.aura_ator(1, tl, 0.6 * k, 0xFFC08A4A), X.aura_ator(2, tl, 0.6 * k, 0xFFF4F7FF), X.elos(tl, k)))


def B32(tl, d):   # "Ele lançou uma descarga elétrica gigantesca,": de costas, braços para o céu; o raio acerta a criatura
    Pc = placa("CEN_a"); p = V(LONGE_K["H"]) + [0.6, 2.0, 0]; k = suave((tl - 0.3) / 0.4)
    trj = tr(HE, Pc, p, "costas", 1, None)
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(HE, v, t, braco_d=140 * suave(tl_ / 0.35), antebraco_d=15, braco_e=-140 * suave(tl_ / 0.35), antebraco_e=-15,
                                                             raiz=[0.0, 0.06]), ease=0.2)
    est = dict(placa="CEN_a", cam=cam(Pc, (p[0], p[1] + 3.0, 3.0), tl, d, 1.15, 1.3, yf=0.55), atores=[ator(trj, tl)], hora="escuro", ceu_escuro=1.0,
               luz_raio=0.8 * k, tremida=(0.3, d), tremida_forca=0.6 * k, portal_p=PORTAL_A, leg_fixo=0.56)
    return fx(est, lambda cv, X: (X.criatura_mundo(tl, k=1.0, energia=1.0, escala=0.9, bracos=(40, 40)), X.raio_criatura(0, "d", tl, k), X.raio_criatura(0, "e", tl + 0.2, k)))


def B32b(tl, d):  # "gigantesca": o raio na criatura, de perto; ela recua
    Pc = placa("CEN_ceu")
    est = dict(placa="CEN_ceu", cam=cam(Pc, (0.6, 40.0, 24.0), tl, d, 1.3, 1.5, yf=0.42), atores=[], hora="escuro", ceu_escuro=1.0, cena_anima=True, luz_raio=0.8,
               tremida=(0.0, d), tremida_forca=0.8)
    return fx(est, lambda cv, X: X.criatura_atingida(tl, "raio", 1.0))


def B33(tl, d):   # "Jubileu levantou": bate as mãos no chão; o chão racha
    Pc = placa("CEN_b"); pos = (-0.3, 12.2, 0.0); tc = 0.35
    trj = tr(JU, Pc, pos, "frente", 1, "bravo")
    trj.faz(tipo="funcao", t0=tc, fn=lambda v, t, tl_: agachar_maos_chao(JU, v, t, suave(tl_ / 0.35)), ease=0.15)
    trj.rosto(0.0, "bravo", (0.0, 0.6))
    est = dict(placa="CEN_b", cam=cam(Pc, (pos[0], pos[1], 0.6), tl, d, 1.3, 1.6), atores=[ator(trj, tl)], hora="escuro", tremida=(tc + 0.35, d), tremida_forca=0.8)
    chao(est, lambda cv, X: X.rachaduras((pos[0], pos[1] + 0.3, 0.0), 1.4, suave((tl - tc - 0.3) / 0.5), 21))
    return fx(est, lambda cv, X: X.aura_ator(0, tl, 0.7 * suave((tl - tc) / 0.5), 0xFFC08A4A))


PILARES = [(-2.6, 17.0), (2.8, 18.5), (-1.0, 21.0), (1.6, 22.5), (-3.4, 24.0), (3.6, 25.5)]


def B33b(tl, d):  # "enormes pilares de pedra": os pilares sobem até a criatura (câmera baixa)
    Pc = placa("CEN_a"); te = 0.1
    est = dict(placa="CEN_a", cam=cam(Pc, (0.0, 14.0, 5.0), tl, d, 1.0, 1.15, yf=0.55, curva=saida), atores=[], hora="escuro", ceu_escuro=1.0,
               tremida=(0.0, d), tremida_forca=1.0, portal_p=PORTAL_A)
    fx(est, lambda cv, X: X.criatura_mundo(tl, k=1.0, energia=1.0, escala=0.9, bracos=(45, 45)))
    return fx(est, lambda cv, X: X.pilares(PILARES, tl - te))


def B34(tl, d):   # "e Davi criou um tornado": ele voa em volta da criatura; o vento começa a girar
    Pc = placa("CEN_ceu"); k = suave(tl / d)
    est = dict(placa="CEN_ceu", cam=cam(Pc, (0.6, 40.0, 22.0), tl, d, 1.0, 1.15, yf=0.42), atores=[], hora="escuro", ceu_escuro=1.0, cena_anima=True)
    return fx(est, lambda cv, X: (X.criatura_mundo(tl, k=1.0, energia=1.0, bracos=(35, 60)), X.tornado_criatura(tl, 0.5 * k), X.davi_voando(tl, frente=True)))


def B34b(tl, d):  # "ao redor da criatura!": o tornado prende a criatura
    Pc = placa("CEN_ceu")
    est = dict(placa="CEN_ceu", cam=cam(Pc, (0.6, 40.0, 22.0), tl, d, 0.95, 1.05, yf=0.42), atores=[], hora="escuro", ceu_escuro=1.0, cena_anima=True,
               tremida=(0.0, d), tremida_forca=0.5)
    return fx(est, lambda cv, X: (X.criatura_mundo(tl, k=1.0, energia=1.0, bracos=(15, 15), garra=1.0, boca=0.5), X.tornado_criatura(tl, 0.5 + 0.5 * suave(tl / 0.5)),
                                  X.davi_voando(tl + 1.0, frente=False)))


ESFERA_P = (0.0, 9.6, 3.4)


def E35(tl, d):   # "Os três poderes se combinaram e formaram uma esfera de energia!": braços para o alto; os três feixes viram uma esfera
    Pc = placa("CEN_a"); k = suave((tl - 0.3) / 0.5); ke = suave((tl - 0.7) / (d - 0.7))
    posd = {kk: tuple(V(LONGE_K[kk]) + [0, 2.0, 0]) for kk in "HJD"}
    kids = _kids(Pc, tl, posd=posd, rostos=("bravo", "bravo", "bravo"), vista="frente", fns={
        kk: (lambda v, t, tl_, P=P: pose(P, v, t, braco_d=150 * suave(tl_ / 0.35), antebraco_d=20, braco_e=-150 * suave(tl_ / 0.35), antebraco_e=-20,
                                          dedos_d=P.G.mao("aberta"), dedos_e=P.G.mao("aberta"), raiz=[0.0, 0.05])) for kk, P in (("H", HE), ("J", JU), ("D", DA))})
    for x in kids:
        x.rosto(0.0, "bravo", (0.0, -0.9))
    est = dict(placa="CEN_a", cam=cam(Pc, (0.0, 7.6, 1.6), tl, d, 1.2, 1.4, yf=0.55, curva=suave), atores=[ator(x, tl) for x in kids], hora="escuro", luz_raio=0.6 * ke,
               tremida=(0.6, d), tremida_forca=0.3 + 0.5 * ke)
    return fx(est, lambda cv, X: X.combinar(tl, k, ke))


def E36(tl, d):   # "Com um último ataque, conseguiram derrotar o monstro": a esfera sobe e acerta; ela se desfaz em luz
    Pc = placa("CEN_ceu"); ti = wl("E36", "derrotar"); k = suave(tl / ti)
    est = dict(placa="CEN_ceu", cam=cam(Pc, (0.6, 40.0, 22.0), tl, d, 1.0, 1.2, yf=0.42, curva=saida), atores=[], hora="escuro", ceu_escuro=1.0, cena_anima=True,
               tremida=(ti, d), tremida_forca=1.6, impacto=(ti, tl), luz_raio=0.6 * suave((tl - ti) / 0.2) * (1 - suave((tl - ti - 0.6) / 0.6)))
    return fx(est, lambda cv, X: X.ataque_final(tl, k, (tl - ti) / 1.1))


def E36b(tl, d):  # "e fechar o portal!": a fenda se fecha num clarão
    Pc = placa("CEN_ceu"); k = 1.0 - suave(tl / (d * 0.75))
    est = dict(placa="CEN_ceu", cam=cam(Pc, (0.6, 40.0, 24.0), tl, d, 1.25, 1.1, yf=0.38), atores=[], hora="escuro", ceu_escuro=0.6 + 0.4 * k, cena_anima=True,
               tremida=(0.0, d * 0.8), tremida_forca=0.6)
    return fx(est, lambda cv, X: X.portal_fechando(k, tl))


# ======================================================================= 5. a cidade salva e o dispositivo
def E37(tl, d):   # "A cidade estava salva!": amanhece; os três pulam comemorando
    Pc = placa("CEN_a")
    posd = {kk: tuple(V(CHAO_K[kk]) + [0, 0.5, 0]) for kk in "HJD"}
    kids = _kids(Pc, tl, posd=posd, rostos=("alegria", "alegria", "alegria"), vista="frente")
    for i, x in enumerate(kids):
        x.faz(tipo="pulo", t0=0.05 + 0.08 * i, dur=0.45, altura=0.3, punhos=True)
    return dict(placa="CEN_a", cam=cam(Pc, (0.0, 7.4, 1.0), tl, d, 1.15, 1.35), atores=[ator(x, tl) for x in kids], amanhecer=max(0.0, 1.0 - tl / 0.6))


ACHADO = (0.5, 12.9, 0.0)       # onde está o dispositivo, entre os destroços
DESTROCOS = [(-1.8, 12.6, 0.5), (1.6, 13.6, 0.7), (-0.4, 14.4, 0.6), (2.0, 12.3, 0.4), (-2.4, 14.0, 0.8), (1.1, 12.5, 0.35), (-1.0, 13.5, 0.45)]


def D38(tl, d):   # "Mas, entre os destroços, Heitor encontrou um dispositivo misterioso.": anda entre as pedras e para diante do brilho
    Pc = placa("CEN_b"); ini = V([-1.7, 12.3, 0.0]); fim = V([ACHADO[0] - 0.55, ACHADO[1] - 0.2, 0.0]); L = float(np.linalg.norm(fim - ini))
    te = wl("D38", "encontrou")
    trj = tr(HE, Pc, ini, "perfil", 1, "pensativo")
    dur_a = min(te, L / AE.vel(HE, "caminhada"))
    trj.faz(tipo="andar", t0=0.0, dur=dur_a, vista="perfil", eixo_vet=(fim - ini) / L, sentido=1)      # de perfil: passo de verdade
    trj.faz(tipo="parar", t0=dur_a, dur=0.25, vista="perfil")                                           # assenta o passo
    trj.faz(tipo="virar", t0=dur_a + 0.25, vistas=["perfil", "tres_quartos"], passo=0.12, direcao=-1)    # e se vira para o brilho
    trj.rosto(0.0, "pensativo", (0.5, 0.6)).rosto(te, "curioso", (0.6, 0.9))
    est = dict(placa="CEN_b", cam=cam(Pc, lambda s: trj.estado(s)["pos"] + [0.6, 0, 0.9], tl, d, 1.15, 1.35, atraso=0.3), atores=[ator(trj, tl)])
    chao(est, lambda cv, X: X.destrocos(DESTROCOS))
    return chao(est, lambda cv, X: X.dispositivo_chao(ACHADO, tl, 0.4))


def D38b(tl, d):  # "dispositivo misterioso.": o dispositivo, de perto
    return dict(insert=lambda t: G7.insert_dispositivo(t, tl / d))


def D39(tl, d):   # "Ao ativá-lo, apareceu uma mensagem": ele segura o aparelho; o holograma se abre; os amigos se aproximam
    Pc = placa("CEN_b"); ta = wl("D39", "ativá-lo")
    pos = {"H": (0.35, 12.5, 0.0), "J": (-0.3, 13.6, 0.0), "D": (-0.85, 12.8, 0.0)}
    he = tr(HE, Pc, pos["H"], "tres_quartos", 1, "pensativo")
    he.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: segurar_aparelho(HE, v, t, suave(tl_ / 0.4)), ease=0.2)
    he.rosto(0.0, "pensativo", (0.3, 0.9)).rosto(ta + 0.2, "curioso", (0.0, -0.6))
    ju = tr(JU, Pc, pos["J"], "tres_quartos", -1, "curioso"); da = tr(DA, Pc, pos["D"], "tres_quartos", -1, "curioso")
    ju.rosto(0.0, "curioso", (0.7, -0.5)); da.rosto(0.0, "curioso", (0.7, -0.5))
    kh = suave((tl - ta) / 0.5)
    est = dict(placa="CEN_b", cam=cam(Pc, (0.25, 12.9, 1.3), tl, d, 1.0, 1.15, curva=suave), atores=[ator(he, tl), ator(ju, tl), ator(da, tl)], luz_holo=0.5 * kh)
    return fx(est, lambda cv, X: X.dispositivo_mao(0, tl, 0.3 + 0.7 * kh, kh))


def D40(tl, d):   # "revelando que existiam outros jovens com superpoderes": o globo com os pontos acendendo
    return dict(insert=lambda t: G7.insert_mundo(t, tl / (d * 0.8)))


def D40b(tl, d):  # "espalhados pelo mundo!": o globo girando, de perto
    return dict(insert=lambda t: G7.insert_mundo(t, 1.0, zoom=suave(tl / 0.6)))


def D41(tl, d):   # "E o pior: alguém estava procurando por todos eles!": a silhueta diante da tela; as miras travam
    return dict(insert=lambda t: G7.insert_procurando(t, tl / d))


def D41b(tl, d):  # "procurando por todos eles!": as miras, de perto
    return dict(insert=lambda t: G7.insert_procurando(t, 1.0, zoom=suave(tl / 0.5)))


# ======================================================================= 6. a primeira missão
def F42x(idx):
    def f(tl, d):
        Pc = placa("CEN_a"); k = "HJD"[idx]; P = (HE, JU, DA)[idx]; p = V(CHAO_K[k]) + [0, 0.5, 0]
        trj = tr(P, Pc, p, "frente", 1, "alegria"); trj.rosto(0.0, "alegria", (0.0, -0.3))
        return dict(placa="CEN_a", cam=cam(Pc, (p[0], p[1], 1.25), tl, d, 3.4, 3.8, curva=suave), atores=[ator(trj, tl)])
    return f


F42h, F42j, F42d = F42x(0), F42x(1), F42x(2)


def F42(tl, d):   # "achavam que tinham vencido a batalha...": os três, aliviados, olhando a cidade; câmera recua devagar
    Pc = placa("CEN_a")
    posd = {kk: tuple(V(CHAO_K[kk]) + [0, 0.5, 0]) for kk in "HJD"}
    kids = _kids(Pc, tl, posd=posd, rostos=("alegria", "alegria", "alegria"), vista="frente", fns={
        "H": lambda v, t, tl_: segurar_aparelho(HE, v, t, 1.0)})
    kids[0].vista0 = "tres_quartos"; kids[0].dir0 = -1        # o Heitor de 3/4, virado para os amigos, com o aparelho à frente
    kids[1].rosto(0.0, "alegria", (-0.5, 0.0)); kids[2].rosto(0.0, "alegria", (-0.5, 0.0))
    est = dict(placa="CEN_a", cam=cam(Pc, (0.0, 7.4, 1.1), tl, d, 1.5, 1.2, curva=suave), atores=[ator(x, tl) for x in kids])
    return fx(est, lambda cv, X: X.dispositivo_mao(0, tl, 0.3, 0.0))


def F43(tl, d):   # "Mas aquela era apenas a primeira missão!": o aparelho pisca vermelho; os três ficam sérios (crash-zoom)
    Pc = placa("CEN_a"); tp = wl("F43", "primeira")
    posd = {kk: tuple(V(CHAO_K[kk]) + [0, 0.5, 0]) for kk in "HJD"}
    kids = _kids(Pc, tl, posd=posd, rostos=("curioso", "curioso", "curioso"), vista="frente", fns={
        "H": lambda v, t, tl_: segurar_aparelho(HE, v, t, 1.0)})
    kids[0].vista0 = "tres_quartos"; kids[0].dir0 = -1        # o Heitor de 3/4, virado para os amigos, com o aparelho à frente
    for x in kids:
        x.rosto(0.0, "curioso", (0.0, 0.6)).rosto(tp - 0.3, "bravo", (0.0, 0.0))
    est = dict(placa="CEN_a", cam=cam(Pc, (0.0, 7.4, 1.1), tl, d, 1.25, 1.75, curva=saida), atores=[ator(x, tl) for x in kids],
               rotulo_tela=("1ª MISSÃO", None, 0.5, 0.18, (tl - tp) / 0.3))
    return fx(est, lambda cv, X: X.dispositivo_mao(0, tl, 1.0, 0.0, alerta=True))


def F44(tl, d):   # "Segue o Modo Curioso": cartela final com os três
    def tres(cv, k):
        for i, P in enumerate((HE, JU, DA)):
            x = OW * (0.25 + 0.25 * i); y = OH * 0.70
            P.H.desenhar(cv, x, y, 520 if P is not DA else 545, vista="frente", rosto="bravo")
    return dict(insert=lambda t: G7.cartela_final(t, tl / 1.6, tres), sem_legenda=True)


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
    L = [("A01", 0.0, A01, None), ("A01b", _c("amigos", 2.0), corte("A01", A01, "A01b", 1.3), "corte"), ("A02h", _c("em", 3.11), A02h, "corte"),
         ("A02j", _c("seus", 4.18), A02j, "corte"), ("A03", _c("desapareceram", 4.88), A03, "flash"),
         ("P03", _c("Heitor", 6.15), P03, "chicote"), ("P04", _c("Jubileu", 8.38), P04, "chicote"), ("P05", _c("Davi", 10.37), P05, "chicote"),
         ("N06", _c("mas", 12.02), N06, "corte"), ("V07", _c("O", 13.82), V07, "chicote"), ("L21", _c("precisava", 15.28), L21, "corte"),
         ("L21b", _c("três", 16.77), corte("L21", L21, "L21b", 1.3), "corte"), ("L22", _c("portal", 18.0), L22, "flash"), ("L22b", _c("monstruosa", 19.87), L22b, "corte"),
         ("L23", _c("De", 21.24), L23, "chicote"), ("L23b", _c("completamente", 22.72), corte("L23", L23, "L23b", 1.25), "corte"), ("L24", _c("uma", 24.36), L24, "corte"),
         ("L24b", _c("surgiu", 26.10), corte("L24", L24, "L24b", 1.25), "corte"), ("L26", _c("Mas", 27.85), L26, "chicote"),
         ("L26b", _c("abriu", 29.97), corte("L26", L26, "L26b", 1.3), "corte"), ("L27", _c("inesperado", 31.03), L27, "corte"),
         ("C28", _c("Uma", 33.10), C28, "flash"), ("C28b", _c("dentro", 35.13), corte("C28", C28, "C28b", 1.25), "corte"), ("G28", _c("e", 35.73), G28, "corte"),
         ("G29", _c("absorvendo", 38.16), G29, "corte"), ("C29c", _c("sua", 39.70), C29c, "corte"), ("C30", _c("Agora", 41.0), C30, "chicote"),
         ("C30b", _c("estava", 43.05), C30b, "corte"), ("H31", _c("Heitor", 44.49), H31, "corte"), ("H31b", _c("era", 47.29), H31b, "corte"),
         ("B32", _c("Ele", 49.43), B32, "chicote"), ("B32b", _c("gigantesca", 51.29), B32b, "corte"), ("B33", _c("Jubileu", 52.19), B33, "chicote"),
         ("B33b", _c("pilares", 53.96), B33b, "corte"), ("B34", _c("Davi", 55.50), B34, "chicote"), ("B34b", _c("ao", 56.64), B34b, "corte"),
         ("E35", _c("Os", 58.04), E35, "corte"), ("E35b", _c("esfera", 60.81), corte("E35", E35, "E35b", 1.25), "corte"), ("E36", _c("Com", 61.96), E36, "chicote"),
         ("E36b", _c("fechar", 65.03), E36b, "corte"), ("E37", _c("A", 66.17), E37, "flash"), ("D38", _c("Mas", 68.0), D38, "corte"),
         ("D38b", _c("dispositivo", 70.96), D38b, "corte"), ("D39", _c("Ao", 72.82), D39, "corte"), ("D39b", _c("mensagem", 74.92), corte("D39", D39, "D39b", 1.15), "corte"),
         ("D40", _c("existiam", 76.22), D40, "flash"), ("D40b", _c("espalhados", 78.64), D40b, "corte"), ("D41", _c("E", 80.45), D41, "chicote"),
         ("D41b", _c("procurando", 82.07), D41b, "corte"), ("F42h", _c("Heitor", 84.34), F42h, "flash"), ("F42j", _c("Jubileu", 85.35), F42j, "corte"),
         ("F42d", _c("e", 85.99), F42d, "corte"), ("F42", _c("achavam", 86.70), F42, "corte"), ("F43", _c("Mas", 89.54), F43, "corte"),
         ("F44", _c("Segue", 92.04), F44, "flash")]
    out = []
    for i, (pid, ini, fn, ent) in enumerate(L):
        fim = L[i + 1][1] if i + 1 < len(L) else round(FIM_VOZ + 2.3, 3)
        out.append((pid, ini, fim, fn, ent))
    return out


PLANOS = _planos(); INI = {p[0]: p[1] for p in PLANOS}; DUR = PLANOS[-1][2]

MAPA = [("energia", "A01", "a espiral roxa em volta dos três; etiqueta PARTE 3"), ("segundos", "A02h", "close do Heitor: os raios da mão se apagam"),
        ("poderes", "A02j", "close do Jubileu: a aura de terra se apaga", 1), ("desapareceram", "A03", "a espiral explode e os três caem"),
        ("eletricidade", "P03", "a mão do Heitor só estala e solta fumaça"), ("terra", "P04", "a pedra treme e afunda"), ("voar", "P05", "o Davi pula e cai sentado"),
        ("nada", "N06", "os três olham as próprias mãos"), ("revelou", "V07", "o vilão anda até eles"), ("precisava", "L21", "ele suga a energia que sobrou nos três"),
        ("portal", "L22", "holograma: a criatura acorrentada atrás da fenda", 1), ("libertar", "L22", "as correntes se partem"), ("monstruosa", "L22b", "os olhos, de perto"),
        ("escuro", "L23b", "o céu fica preto"), ("rachadura", "L24", "a fenda roxa abre entre as nuvens"), ("abriu", "L26b", "o vilão ri de braços abertos diante do portal"),
        ("inesperado", "L27", "os olhos vermelhos acendem na fenda"), ("saiu", "C28", "a criatura sobe pela fenda e ruge"), ("agarrou", "G28", "a mão gigante agarra o vilão"),
        ("absorvendo", "G29", "a energia sai da armadura, que racha e apaga"), ("armadura", "C29c", "a energia acende no peito da criatura"),
        ("livre", "C30b", "a criatura ruge; os três olham do chão"), ("percebeu", "H31", "close do Heitor: medo → pensativo → decidido"),
        ("unir", "H31b", "os poderes voltam e se ligam entre os três"), ("descarga", "B32", "o raio do Heitor acerta a criatura"), ("pilares", "B33b", "os pilares de pedra sobem"),
        ("tornado", "B34", "o Davi voa em volta e o tornado se forma"), ("redor", "B34b", "o tornado prende a criatura"), ("esfera", "E35b", "os três feixes viram a esfera"),
        ("derrotar", "E36", "a esfera acerta e a criatura se desfaz em luz"), ("fechar", "E36b", "a fenda se fecha"), ("salva", "E37", "amanhece; os três pulam"),
        ("destroços", "D38", "o Heitor anda entre os destroços"), ("dispositivo", "D38b", "o dispositivo, de perto"), ("ativá-lo", "D39", "o holograma abre"),
        ("jovens", "D40", "o globo com os pontos acendendo"), ("mundo", "D40b", "PELO MUNDO"), ("procurando", "D41b", "a silhueta e as miras travando"),
        ("Heitor", "F42h", "close do Heitor aliviado", 2), ("Jubileu", "F42j", "close do Jubileu", 2), ("Davi", "F42d", "close do Davi", 2),
        ("batalha", "F42", "os três aliviados"), ("missão", "F43", "o aparelho pisca vermelho; 1ª MISSÃO"), ("Segue", "F44", "cartela A PRIMEIRA MISSÃO / CONTINUA... / SEGUE O MODO CURIOSO")]


# ======================================================================= legendas
DESTAQUES = {"ROXA", "DESAPARECERAM", "ELETRICIDADE", "TERRA", "VOAR", "NADA", "PORTAL", "LIBERTAR", "MONSTRUOSA", "ESCURO", "RACHADURA",
             "INESPERADO", "GIGANTESCA", "AGARROU", "ABSORVENDO", "LIVRE", "UNIR", "ELÉTRICA", "PILARES", "TORNADO", "ESFERA", "DERROTAR", "PORTAL", "SALVA",
             "DISPOSITIVO", "MENSAGEM", "SUPERPODERES", "MUNDO", "PROCURANDO", "BATALHA", "PRIMEIRA", "MISSÃO", "HEITOR", "JUBILEU", "DAVI"}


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
        X = CtxP3(Pc, None, est, proj=proj)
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


class CtxP3(CtxP2):
    """Efeitos da Parte 3: a criatura no portal, os ataques dos três, a esfera, o dispositivo."""

    def _geo(self, escala=1.0, p=PORTAL_T):
        """Portal na tela: centro e largura (px); a criatura tem a cintura 0,55 w abaixo do centro e cabeça de 0,3 w."""
        p = self.est.get("portal_p", p)
        c = self.tela(p); e = self.tela((p[0] + 8.0, p[1], p[2])); w = max(60.0, abs(e[0] - c[0]) * escala)
        return c[0], c[1], w, (c[0], c[1] + 0.55 * w, 0.3 * w)

    def peito_criatura(self, escala=1.0):
        _, _, _, (cx, cy, s) = self._geo(escala); return cx, cy - s * 1.9, s

    def criatura_mundo(self, tl, k=1.0, escala=1.0, portal_k=1.0, **kw):
        x, y, w, (cx, cy, s) = self._geo(escala)
        G6.portal(self.cv, x, y, w, w * 2.0, portal_k, tl)
        G7.criatura(self.cv, cx, cy, s, tl, k=k, **kw)

    def absorver_armadura(self, i, tl, k):
        """A energia sai do núcleo do peito do vilão e sobe para fora do quadro (para a criatura)."""
        if k <= 0:
            return
        st, x, y, tam = self.ator_px(i); a = (x, y - tam * 0.66); b = (x + tam * 0.9, -tam * 0.6)
        G7.absorver(self.cv, a, b, tl, k)

    def raio_criatura(self, i, lado, tl, k, escala=0.9):
        if k <= 0:
            return
        x, y, u = self.mao(i, lado); px, py, s = self.peito_criatura(escala)
        G5.raio(self.cv, (x, y), (px + (s * 0.4 if lado == "d" else -s * 0.4), py), tl, semente=40 + (lado == "d"), larg=12 * u / 60, forca=k, ramos=3)
        G5.arcos(self.cv, x, y, 34 * u / 60, tl, 5, n=3, forca=k); G5.arcos(self.cv, px, py, s * 0.8, tl, 6, n=4, forca=k)

    def criatura_atingida(self, tl, tipo, k):
        px, py, s = self.peito_criatura()
        self.criatura_mundo(tl, k=1.0, energia=1.0, boca=0.8, bracos=(70, 70))
        G5.raio(self.cv, (OW * 0.5, OH * 1.05), (px, py), tl, semente=44, larg=16, forca=k, ramos=4)
        G5.arcos(self.cv, px, py, s * 1.2, tl, 9, n=6, forca=k); G5.brilho(self.cv, px, py, s * 1.6, G5.HALO, 0.6 * k)

    def pilares(self, lista, tl):
        _, _, w, (cx, cy, s) = self._geo(0.9)
        for j, (xm, ym) in enumerate(lista):
            b = self.tela((xm, ym, 0.0)); e = self.tela((xm + 1.3, ym, 0.0)); pw = max(30.0, abs(e[0] - b[0]))
            k = suave((tl - 0.14 * j) / 0.7)
            G7.pilar(self.cv, b[0], b[1], pw, max(80.0, b[1] - (cy - s * (1.2 + 0.25 * (j % 3)))), k, semente=j + 1)
            if 0 < k < 1:
                G5.poeira(self.cv, b[0], b[1], pw * 1.2, tl * 2, 1 - k)

    def tornado_criatura(self, tl, k):
        _, _, _, (cx, cy, s) = self._geo()
        G7.tornado(self.cv, cx, cy - s * 5.0, cy + s * 0.6, s * 6.0, s * 2.6, tl, k)

    def davi_voando(self, tl, frente=True):
        """O Davi dando voltas em volta da criatura (desenho na tela, de frente, inclinado na curva)."""
        _, _, _, (cx, cy, s) = self._geo()
        ang = tl * 2.4 + (0.0 if frente else math.pi)
        x = cx + math.cos(ang) * s * 4.2; y = cy - s * 1.6 + math.sin(ang) * s * 1.0; tam = s * 2.7
        if (math.sin(ang) > 0) != frente:          # na frente da criatura só na metade de baixo da volta
            return
        dr = -1 if math.sin(ang) > 0 else 1
        cv = self.cv; G5.brilho(cv, x, y - tam * 0.5, tam * 0.7, G7.VENTO, 0.5)
        cv.save(); cv.translate(x, y - tam * 0.5); cv.rotate(22 * dr); cv.translate(-x, -(y - tam * 0.5))
        DA.H.desenhar(cv, x, y, tam, vista="frente", direcao=dr, pose=voo("curva", "frente", tl), rosto="bravo")
        cv.restore()
        G5.linhas_vento(cv, x, y - tam * 0.5, tam, tl, 0.8, (-dr, 0.2))

    def elos(self, tl, k):
        """Os três poderes se ligando: um fio de cada cor entre os três."""
        if k <= 0:
            return
        cs = [self.centro(i) for i in range(3)]
        for a, b, cor in ((0, 1, G7.TERRA_C), (1, 2, G7.VENTO), (2, 0, G7.CIANO)):
            G5.raio(self.cv, cs[a][:2], cs[b][:2], tl, semente=70 + a, larg=4, forca=0.6 * k, ramos=1, cor=cor, nucleo=0xFFFFFFFF)

    def combinar(self, tl, k, ke):
        """Os três feixes saem das mãos erguidas e se juntam na esfera."""
        e = self.tela(ESFERA_P); r = abs(self.tela((ESFERA_P[0] + 0.7, ESFERA_P[1], ESFERA_P[2]))[0] - e[0])
        for i, cor in enumerate((G7.CIANO, G7.TERRA_C, G7.VENTO)):
            a = self.mao(i, "d"); b = self.mao(i, "e"); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            G7.feixe(self.cv, m, e, tl, cor, k, semente=80 + i, larg=10 * a[2] / 60)
            G5.brilho(self.cv, m[0], m[1], 40 * a[2] / 60, cor, 0.8 * k)
        G7.esfera(self.cv, e[0], e[1], r * (0.35 + 0.65 * ke), tl, ke)

    def ataque_final(self, tl, k, kd):
        """A esfera sobe e acerta o peito; a criatura se desfaz em luz (kd 0 → 1 depois do impacto)."""
        px, py, s = self.peito_criatura(); kd = min(1.0, max(0.0, kd))
        self.criatura_mundo(tl, k=1.0, energia=1.0, boca=0.6 if kd <= 0 else 1.0, bracos=(40 + 40 * kd, 40 + 40 * kd), dissolve=kd)
        if kd <= 0:
            x = lerp(OW * 0.5, px, saida(k)); y = lerp(OH * 1.02, py, saida(k))
            G7.esfera(self.cv, x, y, s * (1.6 - 0.6 * k), tl, 1.0)
            G5.linhas_vento(self.cv, x, y + s, s * 2, tl, 0.7, (0, 1))
        else:
            G7.impacto_luz(self.cv, px, py, s * 6, kd)

    def portal_fechando(self, k, tl):
        x, y, w, _ = self._geo()
        G6.portal(self.cv, x, y, w, w * 2.0, max(0.0, k), tl)
        if k < 0.2:
            G5.brilho(self.cv, x, y, w * (1.4 - 4 * k), 0xFFFFFFFF, 1 - k / 0.2)

    def destrocos(self, lista):
        if self.so_poeira:
            return
        for j, (xm, ym, tm) in enumerate(lista):
            b = self.tela((xm, ym, 0.0)); e = self.tela((xm + tm, ym, 0.0)); pw = max(10.0, abs(e[0] - b[0]))
            G5.pedra(self.cv, b[0], b[1], pw, pw * 0.6, semente=50 + j)

    def dispositivo_chao(self, p, tl, ligado):
        b = self.tela(p); e = self.tela((p[0] + 0.2, p[1], p[2])); s = max(14.0, abs(e[0] - b[0]))
        G5.brilho(self.cv, b[0], b[1] - s * 0.1, s * 0.7, G7.HOLO, 0.2 + 0.08 * math.sin(tl * 3))
        G7.dispositivo(self.cv, b[0], b[1] - s * 0.15, s, tl, ligado=ligado + 0.2 * math.sin(tl * 3), ang=-8)

    def dispositivo_mao(self, i, tl, ligado, kh, alerta=False, dx=-0.7, dy=2.3):
        x, y, u = self.mao(i, "d"); y = y - 0.12 * u
        G7.dispositivo(self.cv, x, y, 0.62 * u, tl, ligado=ligado, ang=-6)
        if alerta:
            pisca = 0.5 + 0.5 * math.sin(tl * 14)
            G5.brilho(self.cv, x, y, 1.1 * u, G7.VERM, 0.8 * pisca); self.cv.drawCircle(x, y, 0.12 * u, GF.pt(G7.VERM_C, pisca))
        if kh > 0:
            G7.holograma(self.cv, x, y - 0.1 * u, 2.2 * u, 1.6 * u, tl, kh, conteudo=lambda cv, r, k: G7.mapa_pontos(cv, r, tl, k), dx=dx * u, dy=dy * u)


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
    X = CtxP3(Pc, camr, est).em(cv)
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
    if est.get("luz_holo"):
        cv.drawRect(skia.Rect.MakeWH(OW, OH), GF.pt(G7.HOLO, 0.10 * est["luz_holo"]))
    if est.get("amanhecer"):
        cv.drawRect(skia.Rect.MakeWH(OW, OH), GF.pt(0xFFFFF4DC, 0.6 * est["amanhecer"]))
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


# Intenção de atuação por plano (ATUACAO=natural: pose a pose, nas batidas da fala). Tupla = um tipo por ator; None = o gesto
# do próprio plano já é a atuação (segurar o aparelho, olhar a mão, braços erguidos), sem pose de reação por cima.
# Olho branco arregalado ("surpresa", "medo") SÓ em susto ou espanto (diretor, 03/12/2026); o QA reprova fora destes planos
SUSTO = {"A03": "a espiral explode e os três são arremessados", "G28": "a mão gigante agarra o vilão",
         "G29": "o vilão preso na mão, perdendo a energia", "H31": "o Heitor vê a criatura livre (medo, depois decide)"}

MOV = {"V07": (None, "medo", "medo", "medo"), "L21": (None, "medo", "medo", "medo"), "H31": "inquieto", "C30": "medo",
       "D39": (None, "inquieto", "inquieto"), "F42": (None, "inquieto", "inquieto"), "F43": (None, "guarda", "guarda"), "F42j": "inquieto", "F42d": "inquieto"}
MOV_TODOS = {"debate", "voo"}
MOV_NATURAL = {}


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
    if t < FIM_VOZ + 0.1 and not est.get("sem_legenda"):
        LEG.desenhar(cv, t, rosto_y, fixo=est.get("leg_fixo"))
    if t < 2.0:     # etiqueta "PARTE 3" nos primeiros segundos (situa a série; não é falada)
        G7.tag_parte(cv, min(1.0, t / 0.25) if t < 1.7 else max(0.0, 1 - (t - 1.7) / 0.3))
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

