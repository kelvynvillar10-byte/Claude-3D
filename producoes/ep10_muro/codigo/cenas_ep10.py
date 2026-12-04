#!/usr/bin/env python3
"""EP10 — "a cidade dividida por um muro": decupagem, animação e composição (motor do EP09, padrão do canal).

Padrão do diretor (03/12/2026), ligado aqui com setdefault: ELENCO=v2 (elenco v2.1), ATUACAO=natural, LUZ=ref.
Personagens em `personagens/elenco_v2/elenco_ep10.py` (PROPOSTA): o Dudu e o Sebastião. Os moradores reaproveitam o elenco do
EP08 e do EP09 (sem fala). Quem está no sofá da mansão NÃO tem rosto: é uma silhueta 2D (a narração deixa em aberto).
Regras permanentes: olho branco arregalado só nos planos da lista SUSTO; mão nunca dobrada por cima das costas; caminhada de
PERFIL; mão e braço nunca atravessam um apoio (pré-QA `mao_no_apoio`: aqui ninguém senta nem deita; o Dudu escala o muro com as
mãos NA FRENTE da parede, e na janela as mãos ficam acima do peitoril).
Uso: cenas_ep10.py [--png pasta --quadros ID,ID:s,N...] | [--seg arq --de N --ate M] | (sem argumentos: vídeo sem áudio)
"""
import os
os.environ.setdefault("ELENCO", "v2"); os.environ.setdefault("ATUACAO", "natural"); os.environ.setdefault("LUZ", "ref")
import copy, json, math, re, subprocess, sys, time
from pathlib import Path
import numpy as np, cv2, skia

AQUI = Path(__file__).resolve().parent; P_ = AQUI.parent; RAIZ = P_.parents[1]
for sub in ("", "cenografia/testes", "personagens/heitor/extensoes/x1_tom_de_luz", "producoes/ep02_presente_videogame/codigo",
            "personagens/criancas", "personagens/elenco_v2", "producoes/ep08_clone/codigo", "producoes/ep09_dias_de_vida/codigo"):
    sys.path.insert(0, str(RAIZ / sub))
sys.path.insert(0, str(AQUI))
import atores_ep02 as AE, graficos_ep02 as GF                                           # noqa: E402
import graficos_ep08 as G8, graficos_ep09 as G9, graficos_ep10 as G10, placas_ep10 as PL   # noqa: E402
import e10_testes as ET, tom_de_luz as X1                                                 # noqa: E402
import atuacao_natural as AN, elenco_ep08 as E8, elenco_ep09 as E9, elenco_ep10 as E10    # noqa: E402
from cenografia.nucleo.compositor import Placa                                            # noqa: E402

AT, PO = AE.AT, AE.PO
DU, SB = E10.carregar("dudu"), E10.carregar("sebastiao")
JC, ES = E8.carregar("jose_casa"), E8.carregar("esposa")                                 # moradores (sem fala)
MA, PA = E9.carregar("mae"), E9.carregar("pai")
TODOS = (DU, SB, JC, ES, MA, PA)
AE.ALTURA.update({P.nome: P.altura_m for P in TODOS})
for _P in TODOS:
    AN.instalar_curioso(_P)
    if not getattr(_P.A, "_loc_natural", False):     # caminhada natural (atuacao_natural.locomocao)
        _P.A._loc_orig = _P.A.pose_locomocao; _P.A._loc_natural = True
        _P.A.pose_locomocao = (lambda P_: (lambda t, vista="perfil", tipo="caminhada": AN.locomocao(P_, P_.A._loc_orig, t, vista, tipo)))(_P)
_parado = AE.parado


def _parado_natural(P, vista, t, extra=None, tremer=0.0, base=None):     # cabeça quase parada: só respiração e peso
    p = _parado(P, vista, t, extra=extra, tremer=0.0, base=base)
    p["cabeca"] = p.get("cabeca", 0.0) - 1.2 * math.sin(2 * math.pi * t / 2.7)
    return p


AE.parado = _parado_natural
NATURAL = True
PEITORIL = ("peitoril da janela", -0.12, 1.2)       # moldura da janela da mansão: face em y −0,12; base a 1,20 m

FPS = 30; OW, OH = 1080, 1920
NARR = RAIZ / "narracao" / "edicoes" / "ep10_narracao"
PAL = json.loads((NARR / "voz_palavras.json").read_text()); PAL = PAL["palavras"] if isinstance(PAL, dict) else PAL; FIM_VOZ = PAL[-1]["fim"]
PAL_INI = [p["ini"] for p in PAL]
S = PL.specs(); _PL = {}
V = np.asarray; suave, saida, lerp = AE.suave, AE.saida, AE.lerp
FIM_CARTELA = 2.0
TZ = PL.TOPO_Z; MY = PL.MURO_Y; ESC = PL.ESC; PX = PL.PORTA_X


def placa(nome):
    if nome not in _PL:
        if len(_PL) >= int(os.environ.get("MAX_PLACAS", "3")):
            _PL.pop(next(iter(_PL)))
        _PL[nome] = Placa(PL.pasta(nome, S))
    return _PL[nome]


def _limpa(w):
    return w.lower().strip('.,!?…":')


def wl(pid, palavra, perto=None):
    """Instante da palavra em tempo local do plano (a ocorrência mais perto do início do plano, ou de 'perto')."""
    ini = INI[pid]; alvo = ini if perto is None else perto
    cands = [p["ini"] for p in PAL if _limpa(p["w"]) == palavra.lower() and p["ini"] >= ini - 0.3]
    return min(cands, key=lambda x: abs(x - alvo)) - ini


def k_(tl, t0, dur=0.3):
    return suave((tl - t0) / dur)


def cl(x):
    return min(1.0, max(0.0, x))


# ======================================================================= luz
LUZ_REF = os.environ.get("LUZ") == "ref"
REF = {"bloom": 0.7, "bloom_limiar": 0.7, "saturacao_fator": 0.86, "exposicao_extra": 0.5, "abre_escuro": 0.3}


def luz(est, Pc, t):
    pesos = dict(Pc.m["pesos_padrao"]); exp = est.get("exp", 0.25); h = est.get("hora")
    grade = dict(ET.GRADE)
    if h == "manha":                      # o muro de concreto claro pega o sol da manhã de frente: 0,5 EV abaixo do EP09
        pesos["sol"] = 1.25; exp = -0.15
    elif h == "ceu":                      # a mansão sobre as nuvens: mármore e nuvens brancos (o sol de frente estoura) → expõe menos, mais quente
        pesos["sol"] = 1.15; exp = -0.75; grade["luz_quente"] = grade.get("luz_quente", 0.0) + 0.6
    elif h == "sala":
        exp = 0.1
    grade["exposicao"] = grade.get("exposicao", 0.0) + exp
    if LUZ_REF:
        grade["bloom"] = REF["bloom"]; grade["bloom_limiar"] = REF["bloom_limiar"]
        grade["saturacao"] = grade.get("saturacao", 1.0) * REF["saturacao_fator"]
        grade["exposicao"] = grade["exposicao"] + REF["exposicao_extra"]
    if h == "ceu":   # mármore claro + sol de frente: o bloom do LUZ=ref vira névoa branca → bloom baixo, grade fixa (testada em 04/12)
        grade.update(bloom=0.2, exposicao=-1.0, saturacao=1.25, luz_quente=ET.GRADE.get("luz_quente", 0.0))
    grade["exposicao"] = grade["exposicao"] + est.get("exp_extra", 0.0)
    return pesos, grade


# ======================================================================= atores
def tr(P, Pc, pos, vista, direcao=1, rosto="neutro", base=None):
    return AE.Trajeto(P, Pc, V(pos, float), vista, direcao, rosto=rosto, base=base)


def ator(trj, t, **props):
    """Estado do personagem, com a trava de cotovelo (nunca invertido)."""
    st = trj.estado(t); st.update(props)
    G = st["P"].G
    for l in "de":
        if G.cotovelo_invertido(st["pose"], st["vista"], l)[0]:
            st["pose"] = dict(st["pose"]); st["pose"][f"antebraco_{l}"] = 0.0
    return st


def pose(P, v, t, base=None, **k):
    p = AE.parado(P, v, t, base=base); p.update(AE.espelhar_bracos({a: b for a, b in k.items() if a in AE.BRACOS}, v))
    p.update({a: b for a, b in k.items() if a not in AE.BRACOS}); return p


def cam(Pc, alvo, tl, d, z0, z1, xf=0.5, yf=0.45, atraso=0.0, curva=None):
    k = (curva or saida)(min(1.0, max(0.0, tl / max(1e-3, d))))
    f = alvo if callable(alvo) else (lambda s: V(alvo, float))
    return AT.seguir(Pc, f, tl, xf, yf, lerp(z0, z1, k), atraso=atraso)


def fx(est, f):
    est.setdefault("fx", []).append(f); return est


def obj(est, f, frente=False):
    """Objeto do cenário desenhado na camada dos personagens (atrás deles, ou na frente com frente=True)."""
    est.setdefault("objs_frente" if frente else "objs", []).append(f); return est


def gesto_fala(P, v, t, tl, forca=1.0, lado="d", base=None):
    b = math.sin(2 * math.pi * 0.9 * tl); s = 1 if lado == "d" else -1
    k = {f"braco_{lado}": s * (22 + 10 * b) * forca, f"antebraco_{lado}": s * (55 + 20 * max(0.0, b)) * forca}
    p = pose(P, v, t, base=base, **k); p[f"dedos_{lado}"] = P.G.mao("aberta"); p[f"mao_vista_{lado}"] = "palma"
    return p


def bracos_abertos(P, v, t, k=1.0, ab=70, ante=35, base=None):
    p = pose(P, v, t, base=base, braco_d=ab * k, antebraco_d=ante * k, braco_e=-ab * k, antebraco_e=-ante * k)
    p["dedos_d"] = P.G.mao("aberta"); p["dedos_e"] = P.G.mao("aberta"); return p


def apontar(P, v, t, k=1.0, alto=0.0):
    p = pose(P, v, t)
    M = P.H.esqueleto(p, v); o = M["braco_d"].mapXY(0, 0); Lb = P.H.OSS["braco"] + P.H.OSS["antebraco"]
    sx = 1.0 if v == "perfil" else -1.0
    alvo = (o.x() + sx * Lb * 0.92 * k + sx * 0.05, o.y() + Lb * (1 - k) * 0.95 - alto * k)
    P.G.ik_braco(p, v, "d", alvo, cotovelo=None); p["dedos_d"] = P.G.mao("apontar")
    return p


def mao_cabeca(P, v, t, k=1.0, lado="d", base=None):
    """Coça a cabeça com uma mão (a outra solta): a dúvida."""
    p = pose(P, v, t, base=base, cabeca=5 * k)
    if k <= 0:
        return p
    f = pose(P, v, t, base=base); hH = P.altura_H; sx = -P.G.lado_tela(v, lado)
    P.G.ik_braco(f, v, lado, (sx * 0.72, -(hH - 0.12) + (base["raiz"][1] if base else 0.0)), cotovelo=None)
    for j in (f"braco_{lado}", f"antebraco_{lado}"):
        p[j] = p.get(j, 0.0) + (f[j] - p.get(j, 0.0)) * k
    p[f"dedos_{lado}"] = P.G.mao("aberta")
    return p


def punho(P, v, t, k=1.0):
    """Decidido: punho direito fechado diante do peito."""
    p = pose(P, v, t, braco_d=28 * k, antebraco_d=118 * k)
    p["dedos_d"] = P.G.mao("punho"); return p


def segurar_cenouras(P, v, t, k=1.0):
    """As duas mãos à frente do peito, antebraços para cima (as cenouras de pé nas mãos)."""
    p = pose(P, v, t, braco_d=22 * k, antebraco_d=112 * k, braco_e=-22 * k, antebraco_e=-112 * k)
    p["dedos_d"] = P.G.mao("punho"); p["dedos_e"] = P.G.mao("punho"); return p


def escalar(P, freq=1.1, forca=1.0):
    """De costas, colado no muro: braços alternando no alto (as cenouras cravadas na parede) e um joelho subindo de cada vez."""
    def f(v, t, tl_):
        s = math.sin(2 * math.pi * freq * tl_)
        p = pose(P, v, t, braco_d=(150 + 22 * s) * forca, antebraco_d=18, braco_e=-(150 - 22 * s) * forca, antebraco_e=-18)
        p["coxa_d"] = -14 * max(0.0, s) * forca; p["canela_d"] = 24 * max(0.0, s) * forca      # o joelho abre para FORA (nunca cruza)
        p["coxa_e"] = 14 * max(0.0, -s) * forca; p["canela_e"] = -24 * max(0.0, -s) * forca
        p["dedos_d"] = P.G.mao("punho"); p["dedos_e"] = P.G.mao("punho"); return p
    return f


class Escalada:
    """Escalada com as cenouras cravadas (EP10 v2, pedido do diretor: "cavando as cenouras na parede, dando impressão
    de escalada mesmo"). Pose a pose: uma cenoura CRAVA no alto (a mão fica presa onde ela entrou), o corpo sobe
    puxando (a mão presa desce em relação ao corpo), a outra mão arranca a sua cenoura, sobe e crava mais alto.
    t0 = 1ª cravada (mão d); h = intervalo entre cravadas; passo = quanto o corpo sobe por cravada (m).
    Mãos em H no referencial do corpo (y para baixo, origem nos pés); o corpo sobe dz(t) metros."""

    def __init__(self, P, vista, t0, h, passo=0.27, alto=0.62, frente=0.8, lat=0.42):
        self.P, self.v, self.t0, self.h, self.passo = P, vista, t0, h, passo
        self.u = AE.altura(P) / P.altura_H
        self.R = P.altura_H + alto; self.frente = frente; self.lat = lat

    def _kf(self, t):
        x = (t - self.t0) / self.h; k = math.floor(x); return k, x - k

    def dz_bruto(self, t):
        k, f = self._kf(t); return self.passo * (k + suave((f - 0.05) / 0.55))

    def dz(self, t):
        return max(0.0, self.dz_bruto(t))

    @staticmethod
    def lado(k):
        return "d" if k % 2 == 0 else "e"

    def mao(self, t, lado):
        """(altura local da mão em H, cravada?, evento j, progresso da subida da mão 0..1)."""
        k, f = self._kf(t); j = k if self.lado(k) == lado else k - 1
        tj = self.t0 + j * self.h; rel = 0.1 * self.h; zj = self.dz_bruto(tj)
        if t < tj + self.h + rel:
            return self.R - (self.dz_bruto(t) - zj) / self.u, True, j, 1.0
        t1, t2 = tj + self.h + rel, tj + 2 * self.h; p = cl((t - t1) / (t2 - t1))
        y1 = self.R - (self.dz_bruto(t1) - zj) / self.u
        return y1 + (self.R - y1) * suave(p), False, j, p

    def cravadas(self, t, desde=0):
        """Eventos já acontecidos: (j, tj, lado, dz do corpo no instante)."""
        k, _ = self._kf(t)
        return [(j, self.t0 + j * self.h, self.lado(j), self.dz(self.t0 + j * self.h)) for j in range(desde, k + 1)]

    def pose(self, t, rosto_base=None):
        P, v = self.P, self.v; p = pose(P, v, t); G = P.G
        info = {}
        for l in "de":
            y, crav, j, pr = self.mao(t, l)
            if v == "perfil":
                x = self.frente - (0.0 if crav else 0.38 * math.sin(math.pi * pr))
            else:
                x = -G.lado_tela(v, l) * (self.lat + (0.0 if crav else 0.12 * math.sin(math.pi * pr)))
            G.ik_braco(p, v, l, (x, -y), cotovelo=None)
            p[f"dedos_{l}"] = G.mao("punho"); info[l] = (crav, pr)
        k, f = self._kf(t); lk = self.lado(k) if t >= self.t0 - 0.05 else "e"
        sob = math.sin(math.pi * cl(f / 0.75)) if t >= self.t0 else 0.0      # o joelho do lado que cravou sobe e empurra
        for l in "de":
            a = sob if l == lk else 0.0
            if v == "perfil":
                p[f"coxa_{l}"] = -58 * a - 4; p[f"canela_{l}"] = 78 * a + 6
            else:
                s_ = 1 if l == "d" else -1
                p[f"coxa_{l}"] = -s_ * 16 * a; p[f"canela_{l}"] = s_ * 26 * a
        p["_cenouras"] = info
        return p


def acena(P, alto=1.0, base=None):
    return lambda v, t, tl_: pose(P, v, t, base=base, braco_d=135 * alto + 15 * math.sin(tl_ * 9), antebraco_d=25, dedos_d=P.G.mao("aberta"))


def z_escada(y):
    """Altura do pé na escada de ouro em y (contínua, meio do espelho: o enquadramento corta abaixo da cintura)."""
    return ESC["z"] + max(0.0, (y - ESC["y"]) / ESC["piso"] + 0.5) * ESC["espelho"]


INC = V((0.0, ESC["piso"], ESC["espelho"])); INC = INC / np.linalg.norm(INC)


def subir_escada(P, Pc, y0, tl, mult=1.0, vista="perfil", direcao=1, rosto="curioso"):
    """Subindo a escada: ciclo de caminhada; a posição sobe pela inclinação dos degraus (mult > 1 = tempo acelerado)."""
    trj = tr(P, Pc, (ESC["x"], y0, z_escada(y0)), vista, direcao, rosto)
    st = ator(trj, tl)
    st["pose"], _ = P.A.pose_locomocao(tl * mult, vista=vista, tipo="caminhada")
    dy = AE.vel(P, "caminhada") * tl * mult * INC[1]; y = y0 + dy
    st["pos"] = V((ESC["x"], y, z_escada(y)))
    st["sem_sombra"] = True
    return st


# ======================================================================= planos
# 1. a cidade dividida
def A01(tl, d):   # "Existia uma cidade muito estranha,": o bairro do alto, o muro cortando a rua
    Pc = placa("MUR_geral")
    return dict(placa="MUR_geral", cam=cam(Pc, (-0.5, MY, 7.0), tl, d, 1.0, 1.12, curva=suave), hora="manha")


def A02(tl, d):   # "dividida por um muro gigantesco.": da rua, a câmera sobe pelo muro até o topo
    Pc = placa("MUR_rua"); tg = wl("A02", "gigantesco")
    return dict(placa="MUR_rua", cam=cam(Pc, lambda s: V((-0.8, MY, 3.0 + 8.0 * suave((s - tg + 0.5) / 1.6))), tl, d, 1.05, 1.0), hora="manha")


def B03(tl, d):   # "De um lado viviam os pobres,": moradores andando na calçada
    Pc = placa("MUR_calcada"); sts = []
    for P, y0, sen, ros in ((ES, 12.9, 1, "neutro"), (JC, 15.7, -1, "pensativo")):
        trj = tr(P, Pc, (-5.0 if sen > 0 else -5.35, y0, 0.15), "perfil", sen, ros)
        trj.faz(tipo="andar", t0=0.0, dur=d + 0.5, vista="perfil", eixo_vet=V((0.0, 1.0, 0.0)), sentido=sen)
        sts.append(ator(trj, tl))
    return dict(placa="MUR_calcada", cam=cam(Pc, (-5.2, 14.0, 1.3), tl, d, 1.0, 1.08), atores=sts, hora="manha")


def B04(tl, d):   # "em casas simples,": as casas de reboco e tijolo; uma moradora passa
    Pc = placa("POB_casas")
    trj = tr(MA, Pc, (-5.1, 9.6, 0.15), "perfil", -1, "neutro")
    trj.faz(tipo="andar", t0=0.0, dur=d + 0.5, vista="perfil", eixo_vet=V((0.0, 1.0, 0.0)), sentido=-1)
    return dict(placa="POB_casas", cam=cam(Pc, lambda s: V((-6.0, 7.4 + 0.5 * s, 2.0)), tl, d, 1.0, 1.06), atores=[ator(trj, tl)], hora="manha")


def B05(tl, d):   # "ruas esburacadas": rente ao asfalto, os buracos e as poças; alguém desvia lá atrás
    Pc = placa("POB_buraco")
    trj = tr(PA, Pc, (2.6, 13.0, 0.0), "perfil", -1, "preocupado")
    trj.faz(tipo="andar", t0=0.0, dur=d + 0.5, vista="perfil", eixo_vet=V((1.0, 0.0, 0.0)), sentido=-1)
    return dict(placa="POB_buraco", cam=cam(Pc, lambda s: V((0.9, 8.0 + 0.6 * s, 0.1)), tl, d, 1.0, 1.1), atores=[ator(trj, tl)], hora="manha")


def B06(tl, d):   # "e sem nenhuma oportunidade.": um morador desanimado na calçada; a nuvenzinha de chuva
    Pc = placa("MUR_calcada")
    trj = tr(JC, Pc, (-5.05, 14.4, 0.15), "frente", 1, "triste")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(JC, v, t, tronco=6, cabeca=-8 * suave(tl_ / 0.6), braco_d=4, braco_e=-4), ease=0.3)
    trj.rosto(0.0, "triste", (0.0, 0.5))
    est = dict(placa="MUR_calcada", cam=cam(Pc, (-5.05, 14.4, 1.3), tl, d, 1.3, 1.45), atores=[ator(trj, tl)], hora="manha")
    return fx(est, lambda cv, X: G8.nuvem_chuva(cv, *X.cabeca(0, 0.0, -1.3), tl, k_(tl, 0.15, 0.35)))


def C07(tl, d):   # "Do outro lado, todos acreditavam": dois moradores, de costas, olham o alto do muro; a câmera sobe
    Pc = placa("MUR_rua"); ta = wl("C07", "acreditavam")
    sts = []
    for P, pos in ((MA, (-1.35, 6.9, 0.0)), (PA, (-0.15, 7.2, 0.0))):
        trj = tr(P, Pc, pos, "costas", 1, "neutro")
        trj.faz(tipo="funcao", t0=0.0, fn=(lambda P_: lambda v, t, tl_: pose(P_, v, t, cabeca=-14 * suave(tl_ / 0.8)))(P), ease=0.3)
        sts.append(ator(trj, tl))
    est = dict(placa="MUR_rua", cam=cam(Pc, lambda s: V((-0.8, 9.0 + 15.0 * suave((s - ta + 0.3) / 1.2), 1.4 + 6.0 * suave((s - ta + 0.3) / 1.2))), tl, d, 1.15, 1.05),
               atores=sts, hora="manha")
    return fx(est, lambda cv, X: G9.interrogacoes(cv, OW * 0.5, OH * 0.3, 160, tl, k_(tl, ta, 0.4)))


def C08(tl, d):   # "que existia uma cidade cheia de milionários, mansões e carros de luxo.": a cidade imaginada no balão
    tm, tma, tc = wl("C08", "milionários"), wl("C08", "mansões"), wl("C08", "carros")
    return dict(insert=lambda t: G10.insert_sonho(t, cl((tl - tm) / 0.4), cl((tl - tma) / 0.5), cl((tl - tc) / 0.8), cl(tl / 0.35)))


def D09(tl, d):   # "Mas havia uma regra: ninguém podia atravessar o muro.": o paredão visto de baixo; a placa de proibido carimba
    Pc = placa("MUR_base"); tn = wl("D09", "ninguém")
    est = dict(placa="MUR_base", cam=cam(Pc, (-3.2, MY, 6.0), tl, d, 1.0, 1.1, curva=suave), hora="manha", tremida=(tn, tn + 0.25), tremida_forca=0.5)
    return fx(est, lambda cv, X: G10.proibido(cv, *X.tela((-3.0, MY - 0.05, 6.5)), 230, k_(tl, tn - 0.05, 0.22), tl))


# 2. o Sebastião
def E10(tl, d):   # "A única pessoa que tinha autorização": o Sebastião caminha pela calçada até o muro; o crachá
    Pc = placa("MUR_calcada"); ta = wl("E10", "autorização")
    trj = tr(SB, Pc, (-5.0, 12.7, 0.15), "perfil", 1, "sereno")
    trj.faz(tipo="andar", t0=0.0, dur=d + 0.5, vista="perfil", eixo_vet=V((0.0, 1.0, 0.0)), sentido=1)
    est = dict(placa="MUR_calcada", cam=cam(Pc, lambda s: V((-5.0, 12.7 + AE.vel(SB, "caminhada") * s, 1.25)), tl, d, 1.25, 1.35, atraso=0.2),
               atores=[ator(trj, tl)], hora="manha")
    return fx(est, lambda cv, X: G10.cracha(cv, *X.cabeca(0, 0.0, -1.5), k_(tl, ta, 0.3), tl))


def E11(tl, d):   # "era um senhor chamado Sebastião.": diante da porta, ele vira para nós e sorri; o nome
    Pc = placa("MUR_porta"); tn = wl("E11", "sebastião")
    trj = tr(SB, Pc, (-4.75, 22.55, 0.15), "tres_quartos", 1, "sorriso")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(SB, v, t, cabeca=4 * suave(tl_ / 0.5)), ease=0.3)
    trj.faz(tipo="funcao", t0=tn - 0.1, fn=lambda v, t, tl_: pose(SB, v, t, braco_d=55 * suave(tl_ / 0.25), antebraco_d=95 * suave(tl_ / 0.25),
                                                                         dedos_d=SB.G.mao("aberta"), mao_vista_d="palma"), ease=0.2)
    trj.rosto(0.0, "sereno", (-0.4, 0.0)).rosto(tn - 0.2, "sorriso", (-0.6, 0.0))
    est = dict(placa="MUR_porta", cam=cam(Pc, (-4.75, 22.55, 1.4), tl, d, 1.55, 1.7), atores=[ator(trj, tl)], hora="manha")
    return fx(est, lambda cv, X: GF.rotulo(cv, "SEBASTIÃO", "o único autorizado", *X.cabeca(0, 0.75, -0.3)[:2], lado=1, k=k_(tl, tn - 0.05, 0.4)))


PORTA = [(PX - 0.5, MY - 0.01, 0.15), (PX + 0.5, MY - 0.01, 0.15), (PX + 0.5, MY - 0.01, 2.2), (PX - 0.5, MY - 0.01, 2.2)]


def porta_aberta(est, ab):
    """A porta de chapa do muro abrindo para dentro (dobradiça à esquerda): o vão escuro do túnel, a luz do dia no fim
    e a folha girando. ab = 0 (fechada) … 1 (aberta). Desenhada na camada dos personagens, atrás do Sebastião."""
    def f(cv, X):
        if ab <= 0.01:
            return
        c = [X.tela(p) for p in PORTA]
        pth = skia.Path(); pth.moveTo(*c[0]); [pth.lineTo(*q) for q in c[1:]]; pth.close()
        cv.drawPath(pth, G8.pt(0xFF15161A))
        luz_ = [X.tela((PX + dx, MY + 1.4, z)) for dx, z in ((-0.42, 0.15), (0.42, 0.15), (0.42, 2.05), (-0.42, 2.05))]
        q = skia.Path(); q.moveTo(*luz_[0]); [q.lineTo(*p) for p in luz_[1:]]; q.close()
        cv.save(); cv.clipPath(pth, doAntiAlias=True)
        cv.drawPath(q, G8.pt(0xFFFFF2D8, 0.85 * ab)); cv.drawPath(q, G8.pt(0xFFFFE6B0, 0.5 * ab, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 30)))
        a = math.radians(95 * ab); hx = PX - 0.5
        fl = [(hx, MY + 0.04, 0.15), (hx + math.cos(a) * 1.0, MY + 0.04 + math.sin(a) * 1.0, 0.15),
              (hx + math.cos(a) * 1.0, MY + 0.04 + math.sin(a) * 1.0, 2.2), (hx, MY + 0.04, 2.2)]
        cf = [X.tela(p) for p in fl]; r = skia.Path(); r.moveTo(*cf[0]); [r.lineTo(*p) for p in cf[1:]]; r.close()
        cv.drawPath(r, G8.pt(0xFF34493F)); cv.drawPath(r, G8.borda(0xFF1E2A24, 3))
        cv.restore()
    return obj(est, f)


def F12(tl, d):   # "Todos os dias ele atravessava uma pequena porta e desaparecia por horas.": abre a porta, entra, some; o relógio gira
    Pc = placa("MUR_porta"); tp, te, th = wl("F12", "porta"), wl("F12", "desaparecia"), wl("F12", "horas")
    trj = tr(SB, Pc, (-5.15, 22.3, 0.15), "costas", 1, "sereno")
    trj.faz(tipo="andar", t0=0.0, dur=te + 0.45, vista="costas", eixo_vet=V((0.0, 1.0, 0.0)), sentido=1)
    st = ator(trj, tl)
    pos = V(st["pos"], float); pos[1] = min(pos[1], MY - 0.12); st["pos"] = pos
    st["alfa"] = 1.0 - cl((tl - te) / 0.4)
    ab = cl((tl - (tp - 0.25)) / 0.45) * (1.0 - cl((tl - (te + 0.6)) / 0.35))
    est = dict(placa="MUR_porta", cam=cam(Pc, (PX, MY, 1.3), tl, d, 1.1, 1.22), atores=[st] if st["alfa"] > 0.01 else [], hora="manha")
    porta_aberta(est, ab)
    if not est["atores"]:
        est["prof_objs"] = 4.6
    return fx(est, lambda cv, X: G10.relogio_rapido(cv, OW * 0.5, OH * 0.27, 130, tl, k_(tl, th - 0.1, 0.3)))


# 3. o Dudu e as cenouras
def G13(tl, d):   # "Até que Dudu, cansado de viver naquela situação, decidiu descobrir o que existia do outro lado."
    Pc = placa("MUR_rua"); tdu, tde, tou = wl("G13", "dudu"), wl("G13", "decidiu"), wl("G13", "outro")
    trj = tr(DU, Pc, (-0.6, 5.5, 0.0), "frente", 1, "exausto")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(DU, v, t, tronco=5, cabeca=-6, braco_d=3, braco_e=-3), ease=0.3)
    trj.faz(tipo="funcao", t0=tde - 0.1, fn=lambda v, t, tl_: punho(DU, v, t, suave(tl_ / 0.25)), ease=0.15)
    trj.faz(tipo="funcao", t0=tou - 0.3, fn=lambda v, t, tl_: pose(DU, v, t, cabeca=-10 * suave(tl_ / 0.4)), ease=0.3)
    trj.rosto(0.0, "exausto", (0.0, 0.4)).rosto(tdu + 0.9, "triste", (0.5, 0.3)).rosto(tde - 0.05, "determinado", (0.0, 0.0)).rosto(tou - 0.25, "determinado", (-0.2, -1.0))
    est = dict(placa="MUR_rua", cam=cam(Pc, (-0.6, 5.5, 1.3), tl, d, 1.3, 1.42), atores=[ator(trj, tl)], hora="manha")
    return fx(est, lambda cv, X: GF.rotulo(cv, "DUDU", None, *X.cabeca(0, 0.75, -0.35)[:2], lado=1, k=k_(tl, tdu, 0.4) * (1 - k_(tl, tdu + 1.9, 0.3))))


def H15(tl, d):   # "Ele pegou duas cenouras,": na calçada de casa, mostra as duas cenouras
    Pc = placa("POB_casas"); tc = wl("H15", "cenouras")
    trj = tr(DU, Pc, (-4.95, 7.2, 0.15), "tres_quartos", 1, "determinado")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: segurar_cenouras(DU, v, t, 0.35), ease=0.2)
    trj.faz(tipo="funcao", t0=tc - 0.25, fn=lambda v, t, tl_: segurar_cenouras(DU, v, t, 0.35 + 0.65 * suave(tl_ / 0.3)), ease=0.1)
    trj.rosto(0.0, "determinado", (0.4, 0.4)).rosto(tc, "convencido", (0.3, 0.5))
    return dict(placa="POB_casas", cam=cam(Pc, (-4.95, 7.2, 1.2), tl, d, 1.75, 1.9), atores=[ator(trj, tl, item=("cenouras", 0.0))], hora="manha")


def H16(tl, d):   # "afiou as pontas": as cenouras sendo apontadas na tábua
    return dict(insert=lambda t: G10.insert_afiar(t, cl(tl / max(0.5, d - 0.15))))


def _escalada_cena(est, E, st, x0, z0, tl, desde, pelo_menos=-99):
    """Furos (os que ficaram para trás e os novos), lascas e tremida a cada cravada; st = estado do ator na parede."""
    P = E.P; u = E.u; v = E.v; dr = st["direcao"]; y_at = float(st["pos"][1])
    c = S[est["placa"]]["receita"]["camera"]; f_ = V(c["alvo"], float) - V(c["pos"], float)
    dir_ = V((f_[1], -f_[0], 0.0)); dir_ = dir_ / np.linalg.norm(dir_)      # direita da câmera no chão (o boneco é desenhado de frente para ela)

    def ponto(j, lado):
        """Onde a ponta da cenoura entrou (no plano do personagem: coincide com a ponta desenhada; a câmera da placa é fixa)."""
        tj = E.t0 + j * E.h; zf = z0 + E.dz_bruto(tj); p = E.pose(tj)
        hx, hy = P.G.encaixe_mundo(p, v, lado); hx *= dr
        if v == "perfil":
            ang, comp = 62 * dr, 0.56
        else:
            ang, comp = 8 * (1 if hx > 0 else -1), 0.5
        tx = hx + math.sin(math.radians(ang)) * 0.68 * comp; ty = hy - math.cos(math.radians(ang)) * 0.68 * comp
        return V((x0, y_at, zf)) + dir_ * (tx * u) + V((0.0, 0.0, -ty * u))
    evs = [(j, E.t0 + j * E.h, E.lado(j)) for j in range(min(desde, pelo_menos), E._kf(tl)[0] + 1)]
    evs = [e for e in evs if z0 + E.dz_bruto(e[1]) >= z0 - 6.0 and (z0 + E.dz_bruto(e[1]) + E.R * u) > 0.6]

    def furos(cv, X):
        for j, tj, l in evs:
            x, y = X.tela(ponto(j, l)); _, y2 = X.tela(ponto(j, l) + V((0, 0, 0.1)))
            r = max(1.5, abs(y - y2) * 0.45)
            G10.furo(cv, x, y, r, achata=0.45 if v == "perfil" else 0.9, semente=j + 50, k=1.0)
    obj(est, furos)

    def poeira(cv, X):
        for j, tj, l in evs:
            if 0.0 <= tl - tj <= 0.5:
                x, y = X.tela(ponto(j, l)); _, y2 = X.tela(ponto(j, l) + V((0, 0, 1.0)))
                G10.lascas(cv, x, y, abs(y - y2), tl - tj, semente=j + 7, dirx=-0.8 if v == "perfil" else (-1 if l == "e" else 1) * 0.5)
    fx(est, poeira)
    ult = [tj for j, tj, l in evs if j >= desde and tj <= tl]
    if ult and tl - ult[-1] <= 0.11:
        est["tremida"] = (ult[-1], ult[-1] + 0.11); est["tremida_forca"] = 0.22
    est["cravadas"] = [round(tj, 3) for j, tj, l in evs if j >= desde]
    return est


def H17(tl, d):   # "e começou a escalar o muro.": de perto, de costas: crava uma cenoura, puxa o corpo, crava a outra
    Pc = placa("MUR_esc_baixo"); x0, z0 = -3.2, 0.15
    E = Escalada(DU, "costas", t0=wl("H17", "começou") + 0.02, h=0.56)
    trj = tr(DU, Pc, (x0, MY - 0.30, z0), "costas", 1, "determinado")
    st = ator(trj, tl, item=("cenouras", 1.0)); st["pose"] = E.pose(tl); st["sem_sombra"] = E.dz(tl) > 0.05
    st["pos"] = V((x0, MY - 0.30, z0 + E.dz(tl)))
    est = dict(placa="MUR_esc_baixo", cam=cam(Pc, lambda s_: V((x0, MY - 0.3, z0 + 1.45 + 0.8 * E.dz(s_))), tl, d, 1.12, 1.22, atraso=0.15),
               atores=[st], hora="manha", apoios=[("muro", MY, 0.0, False)])
    return _escalada_cena(est, E, st, x0, z0, tl, desde=0, pelo_menos=-1)


def H18(tl, d):   # "Depois de muito esforço, finalmente": de lado, lá no alto (a rua embaixo); suado, crava e puxa sem parar
    Pc = placa("MUR_esc_lado"); x0, z0 = -3.2, 5.2      # a subida inteira cabe no pan da placa (overscan)
    E = Escalada(DU, "perfil", t0=0.12, h=0.46, passo=0.2)
    trj = tr(DU, Pc, (x0, MY - 0.33, z0), "perfil", 1, "exausto")
    trj.rosto(0.0, "exausto", (0.3, -0.6)).rosto(wl("H18", "esforço"), "determinado", (0.4, -0.8))
    st = ator(trj, tl, item=("cenouras", 1.0)); st["pose"] = E.pose(tl); st["sem_sombra"] = True
    st["pos"] = V((x0, MY - 0.33, z0 + E.dz(tl)))
    est = dict(placa="MUR_esc_lado", cam=cam(Pc, lambda s_: V((x0, MY - 0.3, z0 + 1.55 + E.dz(s_))), tl, d, 1.12, 1.2, atraso=0.12),
               atores=[st], hora="manha", apoios=[("muro", MY, 0.0, False)], prof_fator=0.8)   # câmera de cima: a parede atrás da cabeça fica mais perto que os pés
    _escalada_cena(est, E, st, x0, z0, tl, desde=0, pelo_menos=-14)
    return fx(est, lambda cv, X: G10.suor(cv, *X.cabeca(0), tl))


def H19(tl, d):   # "chegou ao topo.": do outro lado, ele aparece por cima da borda e sobe no muro
    Pc = placa("MUR_frente"); tp = 0.55
    if tl < tp:
        trj = tr(DU, Pc, (-3.0, MY - 0.1, TZ - 1.25 + 0.6 * suave(tl / tp)), "frente", 1, "exausto")
        trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(DU, v, t, braco_d=105, antebraco_d=30, braco_e=-105, antebraco_e=-30), ease=1e-4)   # já entra com as mãos em cima da capa
        st = ator(trj, tl, item=("cenouras", 1.0)); st["sem_sombra"] = True
    else:
        trj = tr(DU, Pc, (-3.0, MY + 0.7, TZ), "frente", 1, "alegria")
        trj.faz(tipo="pulo", t0=0.0, dur=0.3, altura=0.2)
        trj.faz(tipo="funcao", t0=0.32, fn=lambda v, t, tl_: pose(DU, v, t, braco_d=125 * suave(tl_ / 0.25), antebraco_d=35, braco_e=-125 * suave(tl_ / 0.25), antebraco_e=-35), ease=0.1)
        trj.rosto(0.0, "exausto").rosto(0.3, "grito_feliz")
        st = ator(trj, tl - tp, item=("cenouras", 1.0))
    est = dict(placa="MUR_frente", cam=cam(Pc, (-3.0, MY + 0.7, TZ + 1.1), tl, d, 1.25, 1.35), atores=[st], hora="manha")
    if tl < tp:     # as mãos apoiadas EM CIMA da capa do muro (nunca abaixo da borda)
        est["apoios"] = [("capa do muro", MY, TZ, True)]
    return est


# 4. o outro lado
def I20(tl, d):   # "Mas, quando olhou para o outro lado,": de costas no alto do muro, olhando o outro lado
    Pc = placa("MUR_topo")
    trj = tr(DU, Pc, (-3.0, MY + 0.7, TZ), "costas", 1, "curioso")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(DU, v, t, cabeca=6 * suave(tl_ / 0.6), braco_d=8, braco_e=-8), ease=0.3)
    return dict(placa="MUR_topo", cam=cam(Pc, lambda s: V((-3.0, 40.0 - 4 * s, 6.0)), tl, d, 1.0, 1.08), atores=[ator(trj, tl, item=("cenouras", 1.0))], hora="manha")


def I21(tl, d):   # "ficou sem entender absolutamente nada.": de frente, coça a cabeça; as interrogações
    Pc = placa("MUR_frente"); ta = wl("I21", "absolutamente")
    trj = tr(DU, Pc, (-3.0, MY + 0.7, TZ), "frente", 1, "curioso")
    trj.faz(tipo="funcao", t0=0.25, fn=lambda v, t, tl_: mao_cabeca(DU, v, t, suave(tl_ / 0.35)), ease=0.15)
    trj.rosto(0.0, "curioso", (0.0, 0.0)).rosto(ta, "pensativo", (0.6, -0.3))
    est = dict(placa="MUR_frente", cam=cam(Pc, (-3.0, MY + 0.7, TZ + 1.4), tl, d, 1.45, 1.6), atores=[ator(trj, tl)], hora="manha")
    return fx(est, lambda cv, X: G9.interrogacoes_lados(cv, *X.cabeca(0), tl, k_(tl, 0.3, 0.4)))


def J22(tl, d):   # "Não havia cidade rica, nem mansões, nem carros de luxo.": o que ele vê: o mesmo bairro; os ícones riscados
    Pc = placa("MUR_alem"); tr_, tm, tc = wl("J22", "rica"), wl("J22", "mansões"), wl("J22", "carros")
    est = dict(placa="MUR_alem", cam=cam(Pc, lambda s: V((-1.0, 58.0, 1.5)), tl, d, 1.0, 1.08), hora="manha")

    def ic(cv, X):
        for i, (tp, t0) in enumerate((("cidade", tr_), ("mansao", tm), ("carro", tc))):
            G10.icone_riscado(cv, OW * (0.22 + 0.28 * i), OH * 0.3, 105, tp, k_(tl, t0 - 0.2, 0.3), cl((tl - t0) / 0.35))
    return fx(est, ic)


def _ladob(tl, d, Pc):
    """O outro lado: gente trabalhando (varre a calçada, carrega caixa, passa com a sacola)."""
    trj = tr(PA, Pc, (-2.9, 43.0, 0.0), "perfil", 1, "neutro")

    def varre(v, t, tl_):
        s = math.sin(tl_ * 6.0); p = pose(PA, v, t, tronco=10)
        M = PA.H.esqueleto(p, v); o = M["braco_d"].mapXY(0, 0); Lb = PA.H.OSS["braco"]
        PA.G.ik_braco(p, v, "d", (o.x() + 0.35 * Lb + 0.25 * Lb * s, o.y() + 1.3 * Lb), cotovelo=None)
        PA.G.ik_braco(p, v, "e", (o.x() + 0.65 * Lb + 0.45 * Lb * s, o.y() + 1.75 * Lb), cotovelo=None)
        p["dedos_d"] = PA.G.mao("segurar"); p["dedos_e"] = PA.G.mao("segurar"); return p
    trj.faz(tipo="funcao", t0=0.0, fn=varre, ease=0.15)
    t2 = tr(ES, Pc, (-1.6, 41.0, 0.0), "perfil", 1, "neutro")
    t2.faz(tipo="andar", t0=0.0, dur=d + 0.5, vista="perfil", eixo_vet=V((1.0, 0.0, 0.0)), sentido=1)
    t3 = tr(JC, Pc, (2.7, 46.5, 0.0), "perfil", -1, "exausto")
    t3.faz(tipo="andar", t0=0.0, dur=d + 0.5, vista="perfil", eixo_vet=V((1.0, 0.0, 0.0)), sentido=-1)
    return [ator(trj, tl, item=("vassoura", "d")), ator(t2, tl, item=("caixa", "d")), ator(t3, tl)]


def J23(tl, d):   # "Era tudo exatamente igual ao lado pobre!": tela dividida: o lado de cá em cima, o lado de lá embaixo; o "="
    ti = wl("J23", "igual")
    Pa = placa("MUR_rua"); Pb = placa("MUR_ladob")
    ea = dict(placa="MUR_rua", cam=cam(Pa, (-0.5, 11.0, 0.9), tl, d, 1.0, 1.06), hora="manha")
    eb = dict(placa="MUR_ladob", cam=cam(Pb, (-0.5, 42.0, 1.8), tl, d, 1.0, 1.06), atores=_ladob(tl, d, Pb), hora="manha")
    return dict(split=[ea, eb], split_k=k_(tl, ti - 0.15, 0.3), leg_fixo=0.9)


def J24(tl, d):   # "Casas simples, ruas esburacadas e pessoas trabalhando o dia inteiro.": a rua do outro lado, gente trabalhando
    Pc = placa("MUR_ladob")
    return dict(placa="MUR_ladob", cam=cam(Pc, (-0.5, 42.0, 1.6), tl, d, 1.08, 1.16), atores=_ladob(tl, d, Pc), hora="manha")


# 5. a escada de ouro
def K25(tl, d):   # "Mas, quando Dudu estava prestes a descer, percebeu algo muito estranho.": vai descer, para e olha para cima
    Pc = placa("MUR_frente"); tde, tpe = wl("K25", "descer"), wl("K25", "percebeu")
    trj = tr(DU, Pc, (-3.0, MY + 0.7, TZ), "frente", 1, "triste")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(DU, v, t, tronco=4, cabeca=-8 * suave(tl_ / 0.5), braco_d=6, braco_e=-6), ease=0.3)
    trj.faz(tipo="funcao", t0=tde - 0.1, fn=lambda v, t, tl_: pose(DU, v, t, tronco=14 * suave(tl_ / 0.4), cabeca=-14, braco_d=18, braco_e=-18), ease=0.2)
    trj.faz(tipo="funcao", t0=tpe - 0.1, fn=lambda v, t, tl_: pose(DU, v, t, tronco=0, cabeca=-16 * suave(tl_ / 0.3), braco_d=10, braco_e=-10), ease=0.2)
    trj.rosto(0.0, "triste", (0.0, 0.6)).rosto(tpe, "curioso", (-0.5, -1.0))
    est = dict(placa="MUR_frente", cam=cam(Pc, (-3.0, MY + 0.7, TZ + 1.3), tl, d, 1.35, 1.45), atores=[ator(trj, tl, item=("cenouras", 1.0))], hora="manha")
    return fx(est, lambda cv, X: G10.brilhos_ouro(cv, OW * 0.25, OH * 0.12, 160, tl, k_(tl, tpe + 0.2, 0.4), n=6))


def K26(tl, d):   # "Atrás de algumas nuvens, existia uma escada gigantesca feita de ouro que subia até o céu.": a revelação
    Pc = placa("ESC_revela"); te, to, ts = wl("K26", "escada"), wl("K26", "ouro"), wl("K26", "subia")
    alvo = lambda s: V((-3.2, 44.0, TZ + 9.0 + 9.0 * suave((s - ts + 0.2) / 1.6)))
    est = dict(placa="ESC_revela", cam=cam(Pc, alvo, tl, d, 1.15, 1.0, curva=suave), hora="manha", exp_extra=-0.45)   # nuvens + raios estouravam

    def luzes(cv, X):
        x, y = X.tela((ESC["x"], ESC["y"] + 40.0, z_escada(ESC["y"] + 40.0) + 1.0))
        G10.raios_ouro(cv, x, y, tl, k_(tl, te - 0.2, 0.8))
        G10.brilhos_ouro(cv, *X.tela((ESC["x"], ESC["y"] + 10.0, z_escada(ESC["y"] + 10.0))), 260, tl, k_(tl, to - 0.1, 0.4), n=14)
    return fx(est, luzes)


def K27(tl, d):   # "Curioso,": na base da escada, ele olha para cima e dá os primeiros passos
    Pc = placa("ESC_base"); y0 = ESC["y"] + 1.0   # nos primeiros degraus, na linha da câmera (em x -3 ele sai do quadro)
    trj = tr(DU, Pc, (-2.15, y0, z_escada(y0)), "costas", 1, "curioso")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(DU, v, t, cabeca=-16, braco_d=10, braco_e=-10), ease=0.3)
    st = ator(trj, tl, item=("cenouras", 1.0))
    est = dict(placa="ESC_base", cam=cam(Pc, (-2.25, ESC["y"] + 1.5, TZ + 1.4), tl, d, 1.1, 1.22), atores=[st], hora="manha")
    return fx(est, lambda cv, X: G10.brilhos_ouro(cv, *X.tela((ESC["x"], ESC["y"] + 3.0, TZ + 1.8)), 220, tl, 1.0, n=8))


def K28(tl, d):   # "ele começou a subir.": de perfil, subindo os degraus de ouro
    Pc = placa("ESC_subida"); y0 = 48.6
    st = subir_escada(DU, Pc, y0, tl, 1.0, "perfil", 1, "curioso")
    st["item"] = ("cenouras_cinto", 1.0)
    p = st["pos"]
    return dict(placa="ESC_subida", cam=cam(Pc, lambda s: V((ESC["x"], y0 + 0.5 * s, z_escada(y0 + 0.5 * s) + 1.1)), tl, d, 1.6, 1.7, atraso=0.2),
                atores=[st], hora="manha", exp_extra=-0.25)


def L29(tl, d):   # "Depois de caminhar por muito tempo,": de longe, ele sobe sem parar; o tempo acelera
    Pc = placa("ESC_lado"); y0 = 43.2
    st = subir_escada(DU, Pc, y0, tl, 1.7, "perfil", 1, "exausto")   # ×2 ou mais lia como tremor no QA; o relógio acelera o tempo
    est = dict(placa="ESC_lado", cam=cam(Pc, lambda s: V((ESC["x"], 45.0 + 1.75 * s, z_escada(45.0 + 1.75 * s) + 1.0)), tl, d, 1.0, 1.1), atores=[st], hora="manha", exp_extra=-0.3)
    return fx(est, lambda cv, X: G10.relogio_rapido(cv, OW * 0.78, OH * 0.2, 95, tl * 2, k_(tl, 0.2, 0.3)))


# 6. a mansão
def L30(tl, d):   # "chegou ao topo e encontrou uma mansão gigantesca.": de costas, pequeno diante da mansão; os braços abrem
    Pc = placa("MAN_revela"); te = wl("L30", "encontrou")
    trj = tr(DU, Pc, (1.0, -31.2, 0.0), "costas", 1, "curioso")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(DU, v, t, cabeca=-8), ease=0.3)
    trj.faz(tipo="funcao", t0=te, fn=lambda v, t, tl_: bracos_abertos(DU, v, t, suave(tl_ / 0.4), ab=35, ante=15), ease=0.2)
    est = dict(placa="MAN_revela", cam=cam(Pc, lambda s: V((0.4, -20.0, 3.0 + 1.0 * s)), tl, d, 1.05, 1.15, curva=suave), atores=[ator(trj, tl, item=("cenouras", 1.0))], hora="ceu")
    return fx(est, lambda cv, X: G10.brilhos_ouro(cv, *X.tela((0.0, 0.0, 9.0)), 320, tl, k_(tl, te, 0.5), n=10))


def M31(tl, d):   # "As paredes eram de mármore,": a fachada de mármore; o brilho corre pela pedra
    Pc = placa("MAN_fachada"); tm = wl("M31", "mármore")
    est = dict(placa="MAN_fachada", cam=cam(Pc, lambda s: V((-5.0, 0.0, 3.5 + 0.8 * s)), tl, d, 1.0, 1.1), hora="ceu")
    return fx(est, lambda cv, X: G10.brilhos_ouro(cv, *X.tela((-5.5, -0.2, 4.0)), 280, tl, k_(tl, tm - 0.1, 0.4), n=9, semente=3))


def M32(tl, d):   # "os portões de ouro": o portão de ouro reluzindo; o Dudu de costas olhando
    Pc = placa("MAN_portao"); to = wl("M32", "ouro")
    trj = tr(DU, Pc, (0.9, -17.3, 0.0), "costas", 1, "curioso")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(DU, v, t, cabeca=-10 * suave(tl_ / 0.5)), ease=0.3)
    est = dict(placa="MAN_portao", cam=cam(Pc, (0.0, -14.0, 2.1), tl, d, 1.0, 1.1), atores=[ator(trj, tl, item=("cenouras", 1.0))], hora="ceu")
    return fx(est, lambda cv, X: G10.brilhos_ouro(cv, *X.tela((0.0, -14.0, 1.8)), 300, tl, k_(tl, to - 0.15, 0.4), n=14, semente=5))


def M33(tl, d):   # "e havia carros de luxo por todos os lados.": de perfil, passa encantado entre os carros
    Pc = placa("MAN_carros"); ini = V((5.4, -7.4, 0.0))   # na linha da câmera, à esquerda do esportivo dourado
    trj = tr(DU, Pc, ini, "perfil", 1, "alegria")
    trj.faz(tipo="andar", t0=0.0, dur=d + 0.5, vista="perfil", eixo_vet=V((0.0, -1.0, 0.0)), sentido=1)
    trj.rosto(0.0, "alegria", (0.0, 0.0))
    est = dict(placa="MAN_carros", cam=cam(Pc, lambda s: ini + V((0.0, -1.0, 0.0)) * AE.vel(DU, "caminhada") * s + [0, 0, 1.0], tl, d, 1.15, 1.25, atraso=0.2),
               atores=[ator(trj, tl, item=("cenouras_cinto", 1.0))], hora="ceu")
    return fx(est, lambda cv, X: G10.brilhos_ouro(cv, *X.tela((9.0, -8.0, 1.0)), 260, tl, 0.8, n=8, semente=9))


JANELA_X = -6.67
DU_JANELA = (JANELA_X + 0.05, -0.42, 0.45)       # de pé na plataforma de mármore, diante da janela (peitoril a 0,9 m dos pés)


def N34(tl, d):   # "Dudu se aproximou de uma janela,": anda até a janela e espia (as mãos acima do peitoril)
    Pc = placa("MAN_janela"); tvira = 1.15; ini = V((JANELA_X - 1.15 - AE.vel(DU, "caminhada") * 0.0, -0.42, 0.45))
    trj = tr(DU, Pc, ini, "perfil", 1, "curioso")
    trj.faz(tipo="andar", t0=0.0, dur=tvira, vista="perfil", eixo_vet=V((1.0, 0.0, 0.0)), sentido=1)
    trj.faz(tipo="virar", t0=tvira, vistas=["tres_quartos", "costas"], passo=0.1)
    # espia sem apoiar as mãos (de costas, mão no peitoril ficaria escondida ou abriria os braços para os lados): só inclina a cabeça
    trj.faz(tipo="funcao", t0=tvira + 0.2, fn=lambda v, t, tl_: pose(DU, v, t, tronco=6 * suave(tl_ / 0.4), cabeca=6 * suave(tl_ / 0.4), braco_d=8, braco_e=-8), ease=0.2)
    st = ator(trj, tl)
    return dict(placa="MAN_janela", cam=cam(Pc, (JANELA_X - 0.4, -0.42, 1.55), tl, d, 1.2, 1.3), atores=[st], hora="ceu",
                apoios=[PEITORIL + (False,)])


SOFA_NUCA = (0.0, 0.52, 1.14)


def silhueta(est, tl, k=1.0, giro=0.0, aro=0.6, prof=5.25):
    """A pessoa no sofá (silhueta 2D, sem rosto), na camada dos personagens: o encosto do sofá e a moldura da janela a cobrem."""
    def f(cv, X):
        x, y = X.tela(SOFA_NUCA); x2, _ = X.tela((SOFA_NUCA[0] + 1.0, SOFA_NUCA[1], SOFA_NUCA[2]))
        G10.silhueta_sofa(cv, x, y, abs(x2 - x), k, giro=giro, aro=aro + 0.1 * math.sin(tl * 3))
    est["prof_objs"] = prof
    return obj(est, f)


def N35(tl, d):   # "olhou para dentro": o que ele vê pela janela: a sala, o sofá de costas, alguém sentado
    Pc = placa("SAL_janela")
    est = dict(placa="SAL_janela", cam=cam(Pc, (0.0, 0.6, 1.2), tl, d, 1.0, 1.08), hora="sala")
    return silhueta(est, tl)


def N36(tl, d):   # "e ficou completamente perplexo.": vira para nós, de olho arregalado (SUSTO)
    Pc = placa("MAN_janela"); tp = wl("N36", "perplexo")
    trj = tr(DU, Pc, DU_JANELA, "costas", 1, "surpresa")
    trj.faz(tipo="virar", t0=0.1, vistas=["costas", "tres_quartos", "frente"], passo=0.09)
    trj.faz(tipo="funcao", t0=0.35, fn=lambda v, t, tl_: pose(DU, v, t, braco_d=20 * suave(tl_ / 0.2), antebraco_d=40 * suave(tl_ / 0.2),
                                                                braco_e=-20 * suave(tl_ / 0.2), antebraco_e=-40 * suave(tl_ / 0.2), cabeca=-4), ease=0.1)
    trj.rosto(0.0, "surpresa", (0.0, 0.0))
    est = dict(placa="MAN_janela", cam=cam(Pc, (JANELA_X + 0.05, -0.42, 2.0), tl, d, 1.9, 2.05), atores=[ator(trj, tl)], hora="ceu",
               tremida=(tp, tp + 0.3), tremida_forca=0.35, apoios=[PEITORIL + (False,)])
    return fx(est, lambda cv, X: G9.interrogacoes_lados(cv, *X.cabeca(0), tl, k_(tl, tp, 0.3)))


def O37(tl, d):   # "Porque a pessoa que estava sentada no sofá": a câmera entra pela janela, devagar
    Pc = placa("SAL_janela")
    est = dict(placa="SAL_janela", cam=cam(Pc, (0.0, 0.55, 1.2), tl, d, 1.1, 1.45, curva=suave), hora="sala")
    return silhueta(est, tl)


def O38(tl, d):   # "era justamente...": bem perto da nuca; a cabeça começa a virar… e escurece na pausa
    Pc = placa("SAL_perto"); tj = wl("O38", "justamente")
    est = dict(placa="SAL_perto", cam=cam(Pc, (0.0, 0.52, 1.25), tl, d, 1.0, 1.35, curva=suave), hora="sala")
    silhueta(est, tl, giro=cl((tl - tj) / 1.0), aro=0.8, prof=2.15)
    return fx(est, lambda cv, X: cv.drawRect(skia.Rect.MakeWH(OW, OH), G8.pt(0xFF000000, 0.85 * cl((tl - tj - 1.05) / 0.35))))


def P39(tl, d):   # "Mas essa parte eu quero deixar contigo!": a sala no escuro e a interrogação gigante
    Pc = placa("SAL_perto")
    est = dict(placa="SAL_perto", cam=cam(Pc, (0.0, 0.52, 1.25), tl, d, 1.35, 1.4), hora="sala")
    silhueta(est, tl, giro=1.0, aro=0.3, prof=2.15)

    def f(cv, X):
        cv.drawRect(skia.Rect.MakeWH(OW, OH), G8.pt(0xFF05050A, 0.72))
        G10.interrogacao_grande(cv, OW / 2, OH * 0.56, 700, tl, cl(tl / 0.35))
    return fx(est, f)


def P40(tl, d):   # "Comenta aí: quem tu acha que estava dentro daquela mansão?": o Dudu aponta a janela e acena; o balão e o SEGUIR
    Pc = placa("MAN_janela"); tq = wl("P40", "quem")
    trj = tr(DU, Pc, DU_JANELA, "frente", 1, "convencido")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: gesto_fala(DU, v, t, tl_, 1.0, "e"), ease=0.2)
    trj.faz(tipo="funcao", t0=tq, fn=acena(DU, 1.0), ease=0.2)
    trj.rosto(0.0, "falando", (0.0, 0.0)).rosto(tq + 0.4, "sorriso", (0.0, 0.0))
    est = dict(placa="MAN_janela", cam=cam(Pc, (JANELA_X + 0.05, -0.42, 1.55), tl, d, 1.3, 1.4), atores=[ator(trj, tl)], hora="ceu", apoios=[PEITORIL + (False,)])
    return fx(est, lambda cv, X: G9.cta(cv, cl((tl - 0.2) / 0.5), tl))


def FIM(tl, d):
    return dict(insert=lambda t: G10.cartela_final(t, tl / 1.6), sem_legenda=True)


# ======================================================================= lista de planos
SUBS = {}


def corte(pai_id, pai_fn, filho_id, fator, desloc=(0.0, 0.0)):
    SUBS[filho_id] = pai_id

    def f(tl, d):
        off = INI[filho_id] - INI[pai_id]; gi, gf = grupo(filho_id); est = pai_fn(tl + off, gf - gi)
        if est.get("cam"):
            c = dict(est["cam"]); c["zoom"] = c["zoom"] * fator; px, py = c.get("pan", (0.0, 0.0)); c["pan"] = (px + desloc[0], py + desloc[1]); est["cam"] = c
        return est
    return f


def _c(pal, t_aprox, ant=0.08):
    cands = [p["ini"] for p in PAL if _limpa(p["w"]) == pal.lower()]
    return round(min(cands, key=lambda x: abs(x - t_aprox)) - ant, 3)


def _planos():
    L = [("A01", 0.0, A01, None), ("A02", _c("dividida", 2.42), A02, "chicote"),
         ("B03", _c("de", 4.88), B03, "corte"), ("B04", _c("casas", 6.80), B04, "corte"), ("B05", _c("ruas", 7.70), B05, "corte"),
         ("B06", _c("sem", 9.02), B06, "corte"), ("C07", _c("do", 10.86), C07, "chicote"), ("C08", _c("existia", 13.22), C08, "flash"),
         ("D09", _c("mas", 17.45), D09, "chicote"), ("E10", _c("a", 21.58), E10, "corte"), ("E11", _c("era", 23.65), E11, "corte"),
         ("F12", _c("todos", 26.15), F12, "corte"), ("G13", _c("até", 30.62), G13, "chicote"), ("H15", _c("ele", 36.65), H15, "corte"),
         ("H16", _c("afiou", 38.36), H16, "corte"), ("H17", _c("e", 39.36), H17, "corte"), ("H18", _c("depois", 41.05), H18, "corte"),
         ("H19", _c("chegou", 43.42), H19, "corte"), ("I20", _c("mas", 44.65), I20, "chicote"), ("I21", _c("ficou", 47.04), I21, "corte"),
         ("J22", _c("não", 50.13), J22, "corte"), ("J23", _c("era", 53.65), J23, "corte"), ("J24", _c("casas", 57.02), J24, "corte"),
         ("K25", _c("mas", 61.63), K25, "chicote"), ("K26", _c("atrás", 66.29), K26, "flash"), ("K27", _c("curioso", 72.46), K27, "corte"),
         ("K28", _c("começou", 73.48), K28, "corte"), ("L29", _c("depois", 74.80), L29, "corte"), ("L30", _c("chegou", 76.98), L30, "flash"),
         ("M31", _c("as", 80.48), M31, "corte"), ("M32", _c("os", 82.14), M32, "corte"), ("M33", _c("e", 83.24), M33, "corte"),
         ("N34", _c("dudu", 86.38), N34, "chicote"), ("N35", _c("olhou", 88.34), N35, "corte"), ("N36", _c("e", 89.37), N36, "corte"),
         ("O37", _c("porque", 92.00), O37, "corte"), ("O38", _c("era", 94.70), O38, "corte"), ("P39", _c("mas", 96.48), P39, "flash"),
         ("P40", _c("comenta", 98.74), P40, "chicote"), ("FIM", round(FIM_VOZ + 0.15, 3), FIM, "flash")]
    # Subcortes de câmera (mesma ação, outro enquadramento) na palavra: o ritmo das referências (mediana ~1,7 s).
    SUB = [("A01", "estranha", 1.68, 1.3, (0.0, 0.0)), ("A02", "gigantesco", 3.60, 0.9, (0.0, 0.0)),
           ("C07", "acreditavam", 12.36, 1.15, (0.0, 0.0)), ("D09", "ninguém", 19.61, 1.18, (0.0, 0.0)),
           ("F12", "e", 28.64, 1.15, (0.0, 0.0)), ("G13", "situação", 33.00, 1.3, (0.0, 0.0)), ("G13", "decidiu", 34.00, 1.4, (0.0, 0.0)),
           ("G13", "outro", 35.74, 1.15, (0.0, 0.0)), ("H18", "finalmente", 42.66, 1.12, (0.0, 0.0)), ("I20", "ficou", 46.0, 1.0, (0.0, 0.0)),
           ("I21", "absolutamente", 48.00, 1.3, (0.0, 0.0)), ("J24", "ruas", 58.18, 1.35, (0.0, 0.06)), ("J24", "pessoas", 59.52, 0.92, (0.0, 0.0)),
           ("K25", "percebeu", 64.50, 1.35, (0.0, 0.0)), ("K26", "ouro", 70.36, 1.12, (0.0, 0.0)), ("L30", "gigantesca", 79.10, 0.86, (0.0, 0.0)),
           ("M33", "todos", 84.89, 1.25, (0.0, 0.0)), ("N36", "perplexo", 90.98, 1.25, (0.0, 0.0)), ("O37", "sofá", 93.98, 1.2, (0.0, 0.0)),
           ("P40", "quem", 99.61, 0.9, (0.0, 0.0))]
    SUB = [s for s in SUB if s[0] != "I20"]
    fns = {pid: fn for pid, _, fn, _ in L}; L = list(L); conta = {}
    for pai, w, ta, fat, dl in SUB:
        conta[pai] = conta.get(pai, 0) + 1; fid = pai + "s" + str(conta[pai])
        L.append((fid, _c(w, ta), corte(pai, fns[pai], fid, fat, dl), "corte"))
    L.sort(key=lambda e: e[1])
    for pai in conta:   # o plano-pai também enxerga a duração do grupo inteiro (as batidas foram escritas para ela)
        i = next(k for k, e in enumerate(L) if e[0] == pai); pid, ini, fn, ent = L[i]
        L[i] = (pid, ini, (lambda fn, pid: lambda tl, d: fn(tl, grupo(pid)[1] - grupo(pid)[0]))(fn, pid), ent)
    out = []
    for i, (pid, ini, fn, ent) in enumerate(L):
        fim = L[i + 1][1] if i + 1 < len(L) else FIM_VOZ + 0.15 + FIM_CARTELA
        out.append((pid, ini, fim, fn, ent))
    return out


PLANOS = _planos(); INI = {p[0]: p[1] for p in PLANOS}; DUR = PLANOS[-1][2]

MAPA = [("cidade", "A01", "o bairro visto do alto"), ("muro", "A02", "a câmera sobe pelo muro"), ("pobres", "B03", "moradores na calçada"),
        ("casas", "B04", "as casas simples"), ("esburacadas", "B05", "os buracos e as poças"), ("oportunidade", "B06", "morador desanimado; nuvem de chuva"),
        ("acreditavam", "C07", "moradores olham o alto do muro"), ("milionários", "C08", "chuva de dinheiro no balão de sonho"),
        ("mansões", "C08", "a mansão sobe no sonho"), ("carros", "C08", "o carro esportivo entra no sonho"), ("regra", "D09", "o paredão visto de baixo"),
        ("ninguém", "D09", "a placa de proibido carimba o muro"), ("autorização", "E10", "o crachá AUTORIZADO sobre o Sebastião"),
        ("sebastião", "E11", "o Sebastião acena; o nome"), ("porta", "F12", "a porta do muro abre"), ("desaparecia", "F12", "ele some no vão"),
        ("horas", "F12", "o relógio gira depressa"), ("dudu", "G13", "o Dudu cansado; o nome"), ("decidiu", "G13", "punho fechado, decidido"),
        ("cenouras", "H15", "mostra as duas cenouras"), ("afiou", "H16", "as cenouras sendo apontadas"), ("escalar", "H17", "de perto: crava as cenouras no muro e sobe"),
        ("esforço", "H18", "de lado, lá no alto: crava e puxa, suado"), ("topo", "H19", "sobe no alto do muro e comemora"), ("olhou", "I20", "de costas, olha o outro lado"),
        ("entender", "I21", "coça a cabeça; interrogações"), ("rica", "J22", "ícone da cidade riscado"), ("mansões", "J22", "ícone da mansão riscado"),
        ("carros", "J22", "ícone do carro riscado"), ("igual", "J23", "tela dividida com o sinal de igual"), ("trabalhando", "J24", "gente varrendo e carregando caixa"),
        ("descer", "K25", "ele se inclina para descer"), ("estranho", "K25", "olha para cima, curioso"), ("escada", "K26", "a escada de ouro e os raios de luz"),
        ("céu", "K26", "a câmera sobe pela escada"), ("curioso", "K27", "na base da escada, olhando para cima"), ("subir", "K28", "sobe os degraus de perfil"),
        ("tempo", "L29", "de longe, subindo; o relógio"), ("mansão", "L30", "pequeno diante da mansão"), ("mármore", "M31", "a fachada de mármore brilhando"),
        ("portões", "M32", "o portão de ouro reluzindo"), ("luxo", "M33", "passa entre os carros de luxo"), ("janela", "N34", "anda até a janela"),
        ("dentro", "N35", "a sala vista pela janela"), ("perplexo", "N36", "vira para nós, perplexo"), ("sofá", "O37", "a silhueta no sofá"),
        ("justamente", "O38", "a nuca começa a virar"), ("contigo", "P39", "a interrogação gigante"), ("comenta", "P40", "o Dudu acena; balão e SEGUIR")]


# ======================================================================= legendas
DESTAQUES = {"MURO", "GIGANTESCO", "POBRES", "ESBURACADAS", "OPORTUNIDADE", "MILIONÁRIOS", "MANSÕES", "LUXO", "REGRA", "NINGUÉM", "ATRAVESSAR",
             "AUTORIZAÇÃO", "SEBASTIÃO", "PORTA", "DESAPARECIA", "HORAS", "DUDU", "CENOURAS", "AFIOU", "ESCALAR", "ESFORÇO", "TOPO", "NADA",
             "RICA", "IGUAL", "TRABALHANDO", "ESTRANHO", "NUVENS", "ESCADA", "OURO", "CÉU", "CURIOSO", "MANSÃO", "MÁRMORE", "PORTÕES", "JANELA",
             "PERPLEXO", "SOFÁ", "JUSTAMENTE", "CONTIGO", "COMENTA"}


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
        palavras = [x[0]["w"].upper().strip('"') + ("?" if "?" in x[1] else "") + ("!" if "!" in x[1] else "") + ("..." if "…" in x[1] else "") for x in b]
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


def _item(cv, st, x, y, u, t):
    P = st["P"]; tipo = st["item"][0]; dr = st["direcao"]
    if tipo in ("cenouras", "cenouras_cinto"):
        ponta = st["item"][1]
        if tipo == "cenouras_cinto":      # andando: as cenouras presas no cós, uma de cada lado do quadril
            px, py = pelve_px(st, x, y, u * P.altura_H)
            for dx, a in ((-0.28, -12), (0.28, 12)) if st["vista"] != "perfil" else ((-0.1 * dr, -8 * dr),):
                G10.cenoura(cv, px + dx * u, py + 0.15 * u, u, a, ponta, comp=0.42)
            return
        info = st["pose"].get("_cenouras")
        for lado in "de":
            try:
                hx, hy = P.G.encaixe_mundo(st["pose"], st["vista"], lado)
            except Exception:
                continue
            if info is None:
                G10.cenoura(cv, x + hx * u * dr, y + hy * u, u, 0.0, ponta); continue
            crav, pr = info[lado]
            if st["vista"] == "perfil":       # cravada: a ponta entra na parede à frente (só aparece o pedaço de fora)
                ang, comp = (62 * dr, 0.56) if crav else ((20 + 25 * (1 - pr)) * dr, 0.8)
            else:                             # de costas: a ponta entra na parede (escorço: curta); solta, aponta para cima
                sx_ = 1 if hx * dr > 0 else -1
                ang, comp = (8 * sx_, 0.5) if crav else (-6 * sx_, 0.8)
            G10.cenoura(cv, x + hx * u * dr, y + hy * u, u, ang, ponta, comp=comp)
        return
    try:
        hx, hy = P.G.encaixe_mundo(st["pose"], st["vista"], st["item"][1])
    except Exception:
        return
    mx, my = x + hx * u * dr, y + hy * u
    if tipo == "vassoura":
        hx2, hy2 = P.G.encaixe_mundo(st["pose"], st["vista"], "e")
        G8.vassoura(cv, (mx, my), (x + hx2 * u * dr, y + hy2 * u), u, t)
    elif tipo == "caixa":
        hx2, hy2 = P.G.encaixe_mundo(st["pose"], st["vista"], "e")
        G9.caixa_pertences(cv, (mx + x + hx2 * u * dr) / 2, max(my, y + hy2 * u) + 0.1 * u, u)


def desenhar_ator(cv, st, x, y, tam, t):
    P = st["P"]; u = tam / P.altura_H; pose_ = dict(st["pose"]); dr = st["direcao"]
    cv.save()
    if st.get("clip_y") is not None:
        cv.clipRect(skia.Rect.MakeLTRB(-9999, -9999, 9999, st["clip_y"]))
    alfa = st.get("alfa", 1.0)
    camada = alfa < 0.999
    if camada:
        cv.saveLayerAlpha(None, int(255 * alfa))
    _rig(cv, dict(st), x, y, tam, pose_)
    if st.get("item"):
        _item(cv, st, x, y, u, t)
    if camada:
        cv.restore()
    cv.restore()


def cena_canvas(Pc, est, t):
    atores = [(st, *proj_ator(Pc, st)) for st in est.get("atores", [])]
    ordem = sorted(atores, key=lambda r: -r[1][2])

    def desenhar(cv, proj):
        X = Ctx(Pc, None, est, proj=proj).em(cv)
        for f in est.get("objs", []):
            f(cv, X)
        for st, pe, tp in ordem:
            x, y, _ = proj(*pe); _, yt, _ = proj(*tp)
            desenhar_ator(cv, st, x, y, y - yt, t)
        for f in est.get("objs_frente", []):
            f(cv, X)
    perto = min((r[1][2] for r in atores), default=None)
    return desenhar, perto, atores


class Ctx:
    """Mundo → tela (ou → placa, dentro da camada dos personagens); mãos e cabeças dos atores."""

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

    def cabeca(self, i, dx=0.0, dy=0.0):
        """Centro da cabeça do ator i (px), deslocado de (dx, dy) em cabeças; devolve (x, y, u = px por cabeça)."""
        st, x, y, tam = self.ator_px(i); P = st["P"]; u = tam / P.altura_H
        hx, hy = x, y - (P.altura_H - 0.5 - st["pose"].get("raiz", [0, 0])[1]) * u
        return hx + dx * u, hy + dy * u, u


def sombras(cv, Pc, camr, est):
    for st in est.get("atores", []):
        if st.get("sem_sombra"):
            continue
        alt = AE.altura(st["P"]); pos = V(st["pos"], float)
        x, y = AT.tela(Pc, camr, ET.projetar(Pc, (pos[0], pos[1], pos[2]))); _, yt = AT.tela(Pc, camr, ET.projetar(Pc, (pos[0], pos[1], pos[2] + alt))); tam = y - yt
        a = int(110 * st.get("alfa", 1.0))
        cv.drawOval(skia.Rect.MakeXYWH(x - 0.16 * tam, y - 0.012 * tam, 0.32 * tam, 0.03 * tam),
                    skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(a, 28, 20, 18), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 0.012 * tam)))


def cabeca_tela(Pc, camr, st):
    alt = AE.altura(st["P"]); pos = V(st["pos"], float); Hh = st["P"].altura_H
    dy = -st["pose"].get("raiz", [0, 0])[1] * alt / Hh
    _, yt = AT.tela(Pc, camr, ET.projetar(Pc, (pos[0], pos[1], pos[2] + alt + dy - 0.5 / Hh * alt)))
    x, yp = AT.tela(Pc, camr, ET.projetar(Pc, tuple(pos))); _, ytopo = AT.tela(Pc, camr, ET.projetar(Pc, (pos[0], pos[1], pos[2] + alt)))
    return x, yt, (yp - ytopo) / Hh


def extras(cv, Pc, camr, est, tl, t):
    X = Ctx(Pc, camr, est).em(cv)
    for f in est.get("fx", []):
        f(cv, X)


# Olho branco arregalado ("surpresa", "medo") SÓ em susto ou espanto (diretor, 03/12/2026); o QA reprova fora destes planos
SUSTO = {"N36": "olha pela janela e fica perplexo com quem está no sofá"}
SUSTO.update({k + "s1": v for k, v in list(SUSTO.items())})
# Atuação por plano (ATUACAO=natural: pose a pose, nas batidas da fala). Tupla = um tipo por ator; None = o gesto do plano já é a atuação
MOV = {}
_GRUPO = {}


def grupo(pid):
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


def _pos_estado(est, tl, d):
    for st in est.get("atores", []):     # nenhum braço cruzando: a mão que passa do meio do corpo volta para o próprio lado
        st["pose"] = AN.corrigir_cruzamento(st["P"], st["pose"], st["vista"])
    if est.get("cam"):
        est["cam"] = dict(est["cam"], zoom=est["cam"]["zoom"] * (1 + 0.03 * tl / d))
    return est


def estado(n):
    t = n / FPS; pid, ini, fim, fn, ent = plano_em(t); tl = t - ini
    est = fn(tl, fim - ini); est.update(id=pid, tl=tl, entrada=ent, t=t, dur=fim - ini)
    _pos_estado(est, tl, fim - ini)
    for sub in est.get("split", []):
        _pos_estado(sub, tl, fim - ini)
    return est


def render_cena(est, n, t, tl):
    Pc = placa(est["placa"]); camr = est["cam"]
    pesos, grade = luz(est, Pc, t)
    des, perto, atores = cena_canvas(Pc, est, t)
    kw = dict(pesos=pesos, grade=grade, semente_grao=n)
    rosto_y = None
    if perto is not None or est.get("objs"):
        kw.update(personagem=des, profundidade_personagem=(perto * est.get("prof_fator", 1.0) if perto is not None else est.get("prof_objs", 0.05)))
    if perto is not None:
        st0 = min(atores, key=lambda r: r[1][2])[0]
        kw["tom_personagem"] = X1.fazer_tom({"pe_mundo": list(map(float, st0["pos"])), "altura_m": AE.altura(st0["P"])})
        _, rosto_y, _ = cabeca_tela(Pc, camr, st0)
    img = np.ascontiguousarray(AT.compor(Pc, camr, **kw))
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.drawImage(GF.skimg(img), 0, 0)
    sombras(cv, Pc, camr, est)
    extras(cv, Pc, camr, est, tl, t)
    return GF.snap(s), rosto_y


def render_split(est, n, t, tl):
    """Tela dividida: a faixa do meio de cada cena (metade da altura), uma em cima da outra, e o sinal de igual na emenda."""
    a, _ = render_cena(est["split"][0], n, t, tl); b, _ = render_cena(est["split"][1], n, t, tl)
    h = OH // 2; y0 = OH // 4
    img = np.concatenate([a[y0:y0 + h], b[y0:y0 + h]], axis=0)
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.drawImage(GF.skimg(img), 0, 0)
    cv.drawRect(skia.Rect.MakeXYWH(0, h - 5, OW, 10), G8.pt(0xFFFFFFFF))
    G8.igual(cv, OW / 2, h, 150, est.get("split_k", 0.0))
    return GF.snap(s)


def quadro(n):
    est = estado(n); tl, t = est["tl"], est["t"]; rosto_y = None
    if est.get("insert"):
        img = est["insert"](t)
    elif est.get("split"):
        img = render_split(est, n, t, tl)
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
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.drawImage(GF.skimg(img), 0, 0)
    if t < FIM_VOZ + 0.1 and not est.get("sem_legenda"):
        LEG.desenhar(cv, t, rosto_y, fixo=est.get("leg_fixo"))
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
        pal, pid, acao = item[:3]; nth = item[3] if len(item) > 3 else 1; ini = INI[pid]
        cands = sorted(p["ini"] for p in PAL if _limpa(p["w"]) == pal.lower() and p["ini"] >= ini - 0.05)
        tt = cands[0] if cands else None
        real = plano_em(tt)[0] if tt is not None else None
        mapa.append(dict(palavra=pal, t=round(tt, 3) if tt is not None else None, plano=pid, plano_no_instante=real, acao=acao))
    (sd / "mapa_fala_imagem.json").write_text(json.dumps(mapa, ensure_ascii=False, indent=1) + "\n")
    (sd / "legendas.json").write_text(json.dumps(LEG.b, ensure_ascii=False, indent=1) + "\n")
    (sd / "planos.json").write_text(json.dumps([dict(id=p[0], ini=p[1], fim=round(p[2], 3), entrada=p[4]) for p in PLANOS], ensure_ascii=False, indent=1) + "\n")


def main():
    a = sys.argv; N = int(round(DUR * FPS))
    gravar_saidas()
    if "--png" in a:
        pasta = Path(a[a.index("--png") + 1]); pasta.mkdir(parents=True, exist_ok=True)
        qs = a[a.index("--quadros") + 1]
        lista = []
        for x in qs.split(","):
            if x in INI:
                lista.append(int(round(INI[x] * FPS + 15)))
            elif ":" in x:                       # ID:segundos dentro do plano
                pid, s_ = x.split(":"); lista.append(int(round((INI[pid] + float(s_)) * FPS)))
            else:
                lista.append(int(x))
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
