#!/usr/bin/env python3
"""EP04 — "E se o Julius fosse presidente do Brasil?" — decupagem, animação e composição (padrão de animação dinâmica).

Mesma arquitetura do EP02 (aprovada): cada plano é uma função do tempo local que devolve o ESTADO do quadro; o mapa fala →
imagem fica em MAPA. Personagens pelo rig (Julius e elenco de apoio no rig adulto; crianças com o Heitor v2.2).
Uso: cenas_ep04.py [--png pasta --quadros 0,30,...] | [--seg arq --de N --ate M] | (sem argumentos: vídeo sem áudio)
"""
import copy, json, math, os, re, subprocess, sys, time
from pathlib import Path
from types import SimpleNamespace
import numpy as np, cv2, skia

AQUI = Path(__file__).resolve().parent; P_ = AQUI.parent; RAIZ = P_.parents[1]
for sub in ("", "cenografia/testes", "personagens/heitor/extensoes/x1_tom_de_luz", "producoes/ep02_presente_videogame/codigo"):
    sys.path.insert(0, str(RAIZ / sub))
sys.path.insert(0, str(AQUI))
import atores_ep02 as AE, graficos_ep02 as GF, graficos_ep04 as G4, placas_ep04 as PL   # noqa: E402
import e10_testes as ET, tom_de_luz as X1                                              # noqa: E402
from cenografia.nucleo.compositor import Placa                                         # noqa: E402

AT, PO, RA = AE.AT, AE.PO, AE.RA
JU = RA.carregar("presidente"); MA = RA.carregar("ministro_a"); MB = RA.carregar("ministra_b"); MC = RA.carregar("ministro_c")
MED = RA.carregar("medico"); MEDA = RA.carregar("medica"); JAN = AE.JAND
HE = SimpleNamespace(nome="Heitor", H=AT.HV, A=AT.AN, G=AT.GS, altura_H=4.0)
AE.ALTURA.update({"Julius": 1.90, "Ministro Rui": 1.76, "Ministra Lúcia": 1.66, "Ministro da Economia": 1.72, "Médico": 1.76, "Médica": 1.64, "Heitor": 1.40})
FPS = 30; OW, OH = 1080, 1920
NARR = RAIZ / "narracao" / "edicoes" / "ep04_narracao"
PAL = json.loads((NARR / "voz_palavras.json").read_text()); FIM_VOZ = PAL[-1]["fim"]
S = PL.specs(); _PL = {}
V = np.asarray; suave, saida, lerp = AE.suave, AE.saida, AE.lerp


def placa(nome):
    if nome not in _PL:
        if len(_PL) >= int(os.environ.get("MAX_PLACAS", "2")):
            _PL.pop(next(iter(_PL)))
        _PL[nome] = Placa(PL.pasta(nome, S))
    return _PL[nome]


def w(palavra, n=1):
    k = 0
    for p in PAL:
        if p["w"].lower().strip('.,!?…"') == palavra.lower():
            k += 1
            if k == n:
                return p["ini"]
    raise KeyError(palavra)


# ======================================================================= luz
def luz(est, Pc, t):
    h = est.get("hora", "dia"); pesos = dict(Pc.m["pesos_padrao"]); exp = est.get("exp", 0.35)
    if h == "noite_int":
        pesos = {"ceu": (0.05, "#2a3a7a"), "sol": 0.0, "artificial": 1.4, "efeito": 0.0}; exp = 0.2
    elif h == "escuro":
        pesos = {"ceu": (0.04, "#2a3a7a"), "sol": 0.0, "artificial": 0.1, "efeito": 0.0}; exp = -0.4
    elif h == "apagando":
        k = est.get("apaga", 0.0); fl = 1.0 if k < 0.05 else (0.15 if (int(t * 18) % 5 == 0) else 1.0)
        pesos = dict(pesos); pesos["artificial"] = max(0.02, (1 - k) * fl) * 1.0; exp = 0.0
    elif h == "noite":
        exp = 0.0
    elif "exp" not in est:   # dia: as salas internas pedem mais exposição (medido nos quadros de teste)
        exp += {"REU_a": 0.45, "REU_b": 0.4, "COL": 0.6}.get(est.get("placa"), 0.0)
    if est.get("piscar_luz"):   # lâmpada piscando (luz acesa demais!)
        pesos = dict(pesos); pesos["artificial"] = pesos.get("artificial", 1.0) * (1.6 if int(t * 10) % 2 else 0.8)
    grade = dict(ET.GRADE); grade["exposicao"] = grade.get("exposicao", 0.0) + exp
    return pesos, grade


# ======================================================================= atores
def tr(P, Pc, pos, vista, direcao=1, rosto="neutro", base=None):
    return AE.Trajeto(P, Pc, V(pos, float), vista, direcao, rosto=rosto, base=base)


def ator(trj, t, **props):
    """Estado do personagem + "vida" de atuação: a cabeça acompanha a fala (aceno) e o tronco balança — ninguém fica parado
    (diretriz de animação dinâmica). Fora do rig: só soma ângulos à pose do quadro."""
    st = trj.estado(t); st.update(props)
    ph = (sum(map(ord, st["P"].nome)) % 10) * 0.63; p0 = st["pose"]; G = st["P"].G
    dc = 5.0 * math.sin(2 * math.pi * 1.3 * t + ph) + 2.5 * math.sin(2 * math.pi * 0.55 * t + 2 * ph); dt = 2.0 * math.sin(2 * math.pi * 0.9 * t + ph)
    p = p0
    for fc, ft in ((1.0, 1.0), (1.0, 0.0), (0.5, 0.0)):   # a vida nunca pode inverter um cotovelo (mão presa em IK perto da cabeça)
        q = dict(p0); q["cabeca"] = p0.get("cabeca", 0.0) + fc * dc; q["tronco"] = p0.get("tronco", 0.0) + ft * dt
        if not any(G.cotovelo_invertido(q, st["vista"], l)[0] for l in "de"):
            p = q; break
    st["pose"] = p
    return st


def sentado_frente(P):
    return lambda v, t: AE.parado(P, v, t, base=PO.sentado(P, v))


def sentado_perfil(P, extra=None):
    def f(v, t):
        p = PO.sentado(P, v); p.update(extra or {}); return AE.parado(P, v, t, base=p)
    return f


def ik(P, v, t, alvos, mao="aberta", base=None, **extra):
    p = AE.parado(P, v, t, base=base); PO._ik_par(P, p, v, alvos, mao); p.update(extra); return p


def cam(Pc, alvo, tl, d, z0, z1, xf=0.5, yf=0.45, atraso=0.0, curva=None):
    k = (curva or suave)(min(1.0, max(0.0, tl / max(1e-3, d))))
    f = alvo if callable(alvo) else (lambda s: V(alvo, float))
    return AT.seguir(Pc, f, tl, xf, yf, lerp(z0, z1, k), atraso=atraso)


def topo(P):
    return P.H.PROP["topo_cabeca"]


# --- posições (mundo, m) por placa
GAB_SENTADO = (0.0, 1.38, 0.0)
REU_CAB = (0.0, 2.6, 0.0)
REU_LADO = {"MA": ((-1.05, 0.4, 0.0), 1), "MB": ((1.05, 0.4, 0.0), -1), "MC": ((1.05, 1.6, 0.0), -1), "MA2": ((-1.05, 1.6, 0.0), 1)}
COL_POD = (0.0, 2.55, 0.0)


def ministros_reu(Pc, tl, rosto="neutro", extra=None, abanar=0.0, mc_rosto=None):
    out = []
    for nome, P in (("MA", MA), ("MB", MB), ("MC", MC), ("MA2", MA)):
        if nome == "MA2" and P is MA:
            continue
        pos, d = REU_LADO[nome]
        def base(v, t, P=P, ph=hash(nome) % 7):
            p = PO.sentado(P, v)
            if abanar:
                p.update({"braco_d": -40 + 35 * math.sin(t * 9 + ph), "antebraco_d": -110, "dedos_d": P.G.mao("segurar")})
            p.update(extra or {}); return AE.parado(P, v, t, base=p)
        trj = tr(P, Pc, pos, "perfil", d, rosto=(mc_rosto if (nome == "MC" and mc_rosto) else rosto), base=base)
        out.append(ator(trj, tl, item=("papel", "d") if abanar else None, suor=abanar, prof_menos=1.4))
    return out


# ======================================================================= planos
def J01(tl, d):   # "E SE O JULIUS FOSSE PRESIDENTE DO BRASIL?": ele chega ao palácio
    Pc = placa("PAL"); ini, fim = V([-6.0, 32.0, 0.0]), V([-12.0, 14.0, 0.0]); dv = (fim - ini) / np.linalg.norm(fim - ini)
    trj = tr(JU, Pc, ini, "frente", 1, "convencido"); trj.faz(tipo="andar", t0=0.0, dur=d, vista="frente", eixo_vet=dv, sentido=1)
    st = ator(trj, tl)
    return dict(placa="PAL", cam=cam(Pc, lambda s: trj.estado(s)["pos"] + [0, 0, 1.4], tl, d, 1.6, 2.4, yf=0.45, atraso=0.2), atores=[st], hora="noite")


def J02(tl, d):   # "Imagine acordar amanhã e descobrir que": ele entra no gabinete
    Pc = placa("GAB_a"); ini = V([1.6, -0.4, 0.0]); dv = V([-1.0, 0.55, 0.0]); dv /= np.linalg.norm(dv)
    trj = tr(JU, Pc, ini, "perfil", -1, "alegria"); trj.faz(tipo="andar", t0=0.0, dur=d, vista="perfil", eixo_vet=dv, sentido=1, direcao=-1)
    return dict(placa="GAB_a", cam=cam(Pc, lambda s: trj.estado(s)["pos"] + [0, 0, 1.2], tl, d, 1.05, 1.25, atraso=0.3), atores=[ator(trj, tl)])


def J03(tl, d):   # "Julius, o homem que": close, sorriso de quem economiza
    Pc = placa("GAB_b"); trj = tr(JU, Pc, GAB_SENTADO, "frente", 1, "convencido", base=sentado_frente(JU))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(AE.parado(JU, v, t, base=PO.sentado(JU, v)), cabeca=6 * math.sin(tl_ * 5), tronco=3 * math.sin(tl_ * 3)), ease=0.05)
    return dict(placa="GAB_b", cam=cam(Pc, (0.0, 1.4, 1.35), tl, d, 1.3, 1.6), atores=[ator(trj, tl)], rotulo_ator=("JULIUS", "O PRESIDENTE", (tl - 0.2) / 0.35))


def J04(tl, d):   # "economiza até no papel higiênico"
    return dict(insert=lambda t: G4.insert_papel_higienico(t, tl / d))


def J05(tl, d):   # "acabou de se tornar presidente do Brasil": a faixa e os braços para cima
    Pc = placa("PAL"); trj = tr(JU, Pc, (-12.0, 14.0, 0.0), "frente", 1, "alegria")
    trj.faz(tipo="funcao", t0=0.1, fn=lambda v, t, tl_: dict(AE.parado(JU, v, t), braco_d=150 + 8 * math.sin(tl_ * 6), antebraco_d=25, braco_e=-150 - 8 * math.sin(tl_ * 6), antebraco_e=-25,
                                                         dedos_d=JU.G.mao("punho"), dedos_e=JU.G.mao("punho"), raiz=[0.0, -0.06 * abs(math.sin(tl_ * 5))]), ease=0.2)
    trj.rosto(0.0, "alegria", None, {"abertura": 0.9})
    return dict(placa="PAL", cam=cam(Pc, (-12.0, 14.0, 1.3), tl, d, 2.2, 2.7), atores=[ator(trj, tl, faixa=suave(tl / 0.6))], hora="noite", confete=tl)


def J06(tl, d):   # "No primeiro dia de governo, ele reúne todos os ministros": ele entra na reunião
    Pc = placa("REU_a"); trj = tr(JU, Pc, (-1.6, 3.2, 0.0), "perfil", 1, "convencido")
    dv = V([1.0, -0.35, 0.0]); dv /= np.linalg.norm(dv)
    trj.faz(tipo="andar", t0=0.0, dur=min(d, 2.2), vista="perfil", eixo_vet=dv, sentido=1, direcao=1)
    trj.faz(tipo="virar", t0=min(d, 2.2), vistas=["tres_quartos", "frente"], direcao=1)
    return dict(placa="REU_a", cam=cam(Pc, (0.0, 1.2, 1.1), tl, d, 1.15, 1.35), atores=ministros_reu(Pc, tl, "neutro") + [ator(trj, tl)])


def J07(tl, d):   # "e anuncia: Acabou a farra!": soco na mesa, os ministros pulam
    Pc = placa("REU_a"); te = w("farra") - INI["J07"]
    trj = tr(JU, Pc, REU_CAB, "tres_quartos", -1, "bravo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: ik(JU, v, t, {"d": (0.55, -1.5 + 0.35 * (1 - suave((tl_ - te + 0.25) / 0.2)))}, "punho", tronco=-12), ease=0.15)
    mins = ministros_reu(Pc, tl, "surpresa" if tl > te else "neutro", extra={"raiz": [0.0, PO.altura_sentado(MA) - 0.25 * max(0, math.sin(math.pi * min(1, max(0, (tl - te) / 0.3))))]})
    return dict(placa="REU_a", cam=cam(Pc, (0.0, 1.5, 1.2), tl, d, 1.15, 1.35), atores=mins + [ator(trj, tl)], tremida=(te, te + 0.35))


def J08(tl, d):   # "A partir de hoje, ninguém gasta um centavo sem minha autorização!": dedo em riste
    Pc = placa("REU_a"); trj = tr(JU, Pc, REU_CAB, "frente", 1, "bravo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(AE.parado(JU, v, t), braco_d=68 + 8 * math.sin(tl_ * 9), antebraco_d=-50, dedos_d=JU.G.mao("apontar"), mao_vista_d="dorso"), ease=0.2)
    trj.rosto(0.0, "bravo", None, {"abertura": 0.5})
    k = (tl - (w("centavo") - INI["J08"])) / 0.3
    return dict(placa="REU_a", cam=cam(Pc, (0.0, 2.6, 1.6), tl, d, 1.9, 2.5), atores=[ator(trj, tl)], rotulo_tela=("R$ 0,01", "NEM UM CENTAVO", 0.68, 0.30, k))


def J09(tl, d):   # "Sua primeira medida foi cancelar": vai até o ar-condicionado
    Pc = placa("GAB_a"); trj = tr(JU, Pc, (0.6, 1.5, 0.0), "perfil", 1, "convencido")
    dv = V([0.75, 0.45, 0.0]); dv /= np.linalg.norm(dv)
    trj.faz(tipo="andar", t0=0.0, dur=1.0, vista="perfil", eixo_vet=dv, sentido=1, direcao=1)
    trj.faz(tipo="virar", t0=1.0, vistas=["tres_quartos", "costas"], direcao=1)
    trj.faz(tipo="funcao", t0=1.2, fn=lambda v, t, tl_: dict(AE.parado(JU, v, t), braco_d=-160, antebraco_d=-20), ease=0.25)
    return dict(placa="GAB_a", cam=cam(Pc, lambda s: trj.estado(s)["pos"] + [0, 0, 1.6], tl, d, 1.15, 1.5, atraso=0.3), atores=[ator(trj, tl)], ar=1.0 - suave((tl - 1.6) / 0.3))


def J10(tl, d):   # "o ar-condicionado dos prédios públicos": o ar para
    Pc = placa("GAB_a")
    return dict(insert=lambda t: G4.insert_ar(t, tl / d))


def J11(tl, d):   # "Segundo ele, se o brasileiro consegue trabalhar debaixo de": os ministros suando e se abanando
    Pc = placa("REU_a")
    return dict(placa="REU_a", cam=cam(Pc, (0.7, 1.0, 1.0), tl, d, 1.2, 1.35), atores=ministros_reu(Pc, tl, "preocupacao", abanar=1.0))


def J11b(tl, d):  # "…consegue trabalhar debaixo de 38 graus": o Ministro Rui se abanando, suor escorrendo
    Pc = placa("REU_a")
    return dict(placa="REU_a", cam=cam(Pc, (-1.05, 0.4, 1.15), tl, d, 1.55, 1.8), atores=ministros_reu(Pc, tl + 1.7, "triste", abanar=1.0))


def J12(tl, d):   # "38 graus": o termômetro sobe
    Pc = placa("REU_b"); k = suave(tl / (d * 0.7))
    return dict(placa="REU_b", cam=cam(Pc, (-0.6, -0.6, 1.0), tl, d, 1.4, 1.8), atores=ministros_reu(Pc, tl, "triste", abanar=1.0), termometro=(lerp(24, 38, k), min(1, tl / 0.25)))


def J13(tl, d):   # "ministro também consegue.": Julius de braços cruzados, satisfeito
    Pc = placa("REU_a"); trj = tr(JU, Pc, REU_CAB, "frente", 1, "convencido", base=lambda v, t: PO.bracos_cruzados(JU, "frente"))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(AE.parado(JU, v, t, base=PO.bracos_cruzados(JU, "frente")), cabeca=7 * math.sin(tl_ * 4)), ease=0.1)
    return dict(placa="REU_a", cam=cam(Pc, (0.0, 2.6, 1.6), tl, d, 2.1, 2.5), atores=[ator(trj, tl)])


def J14(tl, d):   # "Depois, descobriu que o governo gastava milhões com viagens oficiais.": lê o relatório e arregala os olhos
    Pc = placa("GAB_b"); tm = w("milhões") - INI["J14"]
    trj = tr(JU, Pc, GAB_SENTADO, "frente", 1, "pensativo", base=sentado_frente(JU))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: ik(JU, v, t, {"d": (-0.25, -2.75), "e": (0.25, -2.75)}, "segurar", base=PO.sentado(JU, v),
                                                         tronco=-10 * suave((tl_ - tm) / 0.2)), ease=0.15)
    trj.rosto(0.0, "pensativo", (0, 0.6)).rosto(tm, "surpresa", (0, 0.4))
    return dict(placa="GAB_b", cam=cam(Pc, (0.0, 1.4, 1.3), tl, d, 1.3, 1.75), atores=[ator(trj, tl, item=("papel", "d"))],
                avioes=max(0, tl - tm), tremida=(tm, tm + 0.25))


def J15(tl, d):   # "Julius ficou indignado!": vapor saindo das orelhas
    Pc = placa("GAB_b"); trj = tr(JU, Pc, GAB_SENTADO, "frente", 1, "bravo", base=sentado_frente(JU))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(AE.parado(JU, v, t, base=PO.sentado(JU, v), tremer=1.0), cabeca=4 * math.sin(tl_ * 25)), ease=0.05)
    return dict(placa="GAB_b", cam=cam(Pc, (0.0, 1.4, 1.65), tl, d, 2.2, 2.7), atores=[ator(trj, tl, vapor=1.0)], tremida=(0.0, d))


def J16(tl, d):   # "Cancelou todas as passagens de avião"
    return dict(insert=lambda t: G4.insert_passagens(t, tl / d), tremida=(0.0, 0.2))


def _fila_onibus(Pc, tl, d):
    porta = V([3.2, 46.2, 0.0]); out = []
    for i, (P, t0) in enumerate(((MA, 0.0), (MB, 0.45), (MC, 0.9))):
        ini = V([4.0, 44.0 - i * 1.0, 0.0]); dv = (porta - ini) / np.linalg.norm(porta - ini)
        trj = tr(P, Pc, ini, "tres_quartos", -1, "triste")
        trj.faz(tipo="andar", t0=t0, dur=99, vista="tres_quartos", eixo_vet=dv, sentido=1, direcao=-1)
        st = ator(trj, tl, item=("marmita", "d"))
        dist = float(np.linalg.norm(st["pos"] - porta))
        st["fantasma"] = None if dist > 0.6 else max(0.0, dist / 0.6)
        if dist < 0.05:
            continue
        out.append(st)
    return out


def J17(tl, d):   # "e determinou que os ministros viajassem de ônibus...": a fila de ternos entrando no ônibus
    Pc = placa("RUA")
    return dict(placa="RUA", cam=cam(Pc, (3.6, 44.4, 1.3), tl, d, 1.1, 1.3), atores=_fila_onibus(Pc, tl, d), hora="dia", exp=0.1)


def J18(tl, d):   # "e levando marmita de casa.": close na marmita, cara triste
    Pc = placa("RUA"); trj = tr(MC, Pc, (4.6, 43.4, 0.0), "frente", 1, "triste")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: ik(MC, v, t, {"d": (-0.1, -2.35 + 0.05 * math.sin(tl_ * 3))}, "segurar", cabeca=-6 + 4 * math.sin(tl_ * 2)), ease=0.1)
    return dict(placa="RUA", cam=cam(Pc, (4.6, 43.4, 1.25), tl, d, 2.0, 2.5), atores=[ator(trj, tl, item=("marmita", "d"))], hora="dia", exp=0.1)


def J19(tl, d):   # "Mas a economia não parou por aí.": ele vai até o interruptor
    Pc = placa("GAB_a"); trj = tr(JU, Pc, (1.3, 0.2, 0.0), "perfil", 1, "convencido")
    trj.faz(tipo="andar", t0=0.0, dur=d, vista="perfil", eixo_vet=V([1.0, -0.2, 0.0]) / np.linalg.norm([1.0, -0.2]), sentido=1, direcao=1)
    return dict(placa="GAB_a", cam=cam(Pc, lambda s: trj.estado(s)["pos"] + [0, 0, 1.3], tl, d, 1.2, 1.4, atraso=0.3), atores=[ator(trj, tl)])


def J20(tl, d):   # "Ele mandou desligar todas as luzes do Palácio do Planalto": as janelas apagam
    Pc = placa("PAL"); k = suave((tl - 0.4) / (d - 0.8))
    return dict(placa="PAL", cam=cam(Pc, (0.0, 60.0, 6.0), tl, d, 1.25, 1.05), atores=[], hora="apagando", apaga=k, cena_anima=0.0 < k < 1.0)


def J21(tl, d):   # "e proibiu os funcionários de imprimir documentos."
    return dict(insert=lambda t: G4.insert_impressora(t, tl / d))


def J22(tl, d):   # "Quem precisasse de alguma informação teria que decorar!": letras voando para a cabeça
    Pc = placa("REU_a")
    mins = ministros_reu(Pc, tl, "preocupacao", extra={"cabeca": 8 * math.sin(tl * 6)})
    return dict(placa="REU_a", cam=cam(Pc, (-1.05, 0.4, 1.2), tl, d, 1.5, 1.85), atores=mins, letras=tl)


def J23(tl, d):   # "Na economia, Julius teve uma ideia revolucionária:": a lâmpada acende
    Pc = placa("GAB_b"); ti = w("ideia") - INI["J23"]
    trj = tr(JU, Pc, GAB_SENTADO, "frente", 1, "pensativo", base=sentado_frente(JU))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: ik(JU, v, t, {"d": (-0.15, -3.95)}, "relaxada", base=PO.sentado(JU, v), cabeca=-6), ease=0.2)
    trj.faz(tipo="funcao", t0=ti, fn=lambda v, t, tl_: dict(AE.parado(JU, v, t, base=PO.sentado(JU, v)), braco_d=150, antebraco_d=25, dedos_d=JU.G.mao("apontar"), mao_vista_d="palma"), ease=0.15)
    trj.rosto(0.0, "pensativo", (0.5, -0.6)).rosto(ti, "alegria", (0, -0.3))
    return dict(placa="GAB_b", cam=cam(Pc, (0.0, 1.4, 1.5), tl, d, 1.5, 1.9), atores=[ator(trj, tl, lampada=(tl - ti) / 0.3)])


def J24(tl, d):   # "criou o programa Bolsa Economia."
    return dict(insert=lambda t: G4.insert_bolsa_economia(t, tl / d))


def J25(tl, d):   # "A cada real que o brasileiro deixasse de gastar, o governo prometia devolver cinquenta centavos."
    return dict(insert=lambda t: G4.insert_moedas(t, tl / d))


def J27(tl, d):   # "O país inteiro começou a economizar"
    return dict(insert=lambda t: G4.insert_mapa_economia(t, tl / d))


def J28(tl, d):   # "até na descarga!"
    return dict(insert=lambda t: G4.insert_descarga(t, tl / d), tremida=(0.3, 0.5))


def J29(tl, d):   # "Na educação, Julius decidiu acabar com os gastos escolares.": ele na frente do quadro
    Pc = placa("ESC"); trj = tr(JU, Pc, (-1.4, 3.0, 0.0), "perfil", 1, "convencido")
    trj.faz(tipo="andar", t0=0.0, dur=1.2, vista="perfil", eixo_vet=V([1.0, 0.0, 0.0]), sentido=1, direcao=1)
    trj.faz(tipo="virar", t0=1.2, vistas=["tres_quartos", "frente"], direcao=1)
    trj.faz(tipo="funcao", t0=1.4, fn=lambda v, t, tl_: dict(AE.parado(JU, v, t), braco_d=75, antebraco_d=-30, dedos_d=JU.G.mao("apontar")), ease=0.2)
    return dict(placa="ESC", cam=cam(Pc, lambda s: trj.estado(s)["pos"] + [0, 0, 1.3], tl, d, 1.3, 1.6, atraso=0.3), atores=[ator(trj, tl)])


def _heitor_andando(Pc, tl, d, item, rosto="preocupacao", ini=(0.0, 2.7, 0.0)):
    trj = tr(HE, Pc, ini, "frente", 1, rosto)
    trj.faz(tipo="andar", t0=0.0, dur=d, vista="frente", eixo_vet=V([0.0, -1.0, 0.0]), sentido=1)
    if item == "cadeira":   # cadeira na cabeça, braços para cima segurando
        def bracos(v, tt):
            return {"braco_d": 165, "antebraco_d": 20, "braco_e": -165, "antebraco_e": -20, "dedos_d": HE.G.mao("segurar"), "dedos_e": HE.G.mao("segurar")}
        trj.acoes[0]["bracos"] = bracos
    return trj


def J30(tl, d):   # "As crianças teriam que levar o próprio giz,"
    Pc = placa("ESC"); trj = _heitor_andando(Pc, tl, d, "giz", "preocupacao")
    return dict(placa="ESC", cam=cam(Pc, lambda s: trj.estado(s)["pos"] + [0, 0, 0.9], tl, d, 1.6, 1.9, atraso=0.2), atores=[ator(trj, tl, item=("giz", "d"))])


def J31(tl, d):   # "a própria cadeira": o Heitor com a cadeira na cabeça
    Pc = placa("ESC"); trj = _heitor_andando(Pc, tl, d, "cadeira", "triste", ini=(1.0, 2.2, 0.0))
    return dict(placa="ESC", cam=cam(Pc, lambda s: trj.estado(s)["pos"] + [0, 0, 1.0], tl, d, 1.4, 1.7, atraso=0.2), atores=[ator(trj, tl, cadeira_cabeca=True)])


def J32(tl, d):   # "e, se possível, construir a escola no fim de semana.": capacete e tijolos
    Pc = placa("ESC"); trj = tr(HE, Pc, (-0.5, 0.3, 0.0), "frente", 1, "triste")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: ik(HE, v, t, {"d": (-0.25, -1.9 + 0.15 * math.sin(tl_ * 6)), "e": (0.25, -1.9 + 0.15 * math.sin(tl_ * 6))}, "segurar"), ease=0.1)
    return dict(placa="ESC", cam=cam(Pc, (-0.5, 0.3, 0.9), tl, d, 1.8, 2.2), atores=[ator(trj, tl, item=("tijolo", "d"), capacete=True)],
                rotulo_tela=("SÁBADO", "E DOMINGO", 0.68, 0.30, (tl - 0.6) / 0.35))


def J33(tl, d):   # "Na saúde, ele anunciou uma medida polêmica:": no púlpito
    Pc = placa("COL"); trj = tr(JU, Pc, COL_POD, "frente", 1, "convencido")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: ik(JU, v, t, {"d": (-0.3, -2.25), "e": (0.3, -2.25)}, "aberta", cabeca=4 * math.sin(tl_ * 3)), ease=0.2)
    return dict(placa="COL", cam=cam(Pc, (0.0, 2.4, 1.6), tl, d, 1.15, 1.4), atores=[ator(trj, tl)], flashes=tl)


def J34(tl, d):   # "Remédio é caro?": ombros e mãos para cima
    Pc = placa("COL"); trj = tr(JU, Pc, COL_POD, "frente", 1, "convencido")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(AE.parado(JU, v, t), braco_d=55, antebraco_d=60, braco_e=-55, antebraco_e=-60, mao_vista_d="palma", mao_vista_e="palma",
                                                         dedos_d=JU.G.mao("aberta"), dedos_e=JU.G.mao("aberta"), cabeca=-8), ease=0.2)
    return dict(placa="COL", cam=cam(Pc, (0.0, 2.5, 1.85), tl, d, 1.9, 2.3), atores=[ator(trj, tl)])


def J35(tl, d):   # "Então vamos beber mais água e dormir cedo!": bebe água
    Pc = placa("COL"); trj = tr(JU, Pc, COL_POD, "frente", 1, "alegria")
    tb = w("água") - INI["J35"]
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: ik(JU, v, t, {"d": (-0.1, -(topo(JU) - 0.75) + 0.6 * (1 - suave((tl_ - tb + 0.4) / 0.3)))}, "segurar", cabeca=-10 * suave((tl_ - tb) / 0.3)), ease=0.15)
    return dict(placa="COL", cam=cam(Pc, (0.0, 2.5, 1.75), tl, d, 1.8, 2.2), atores=[ator(trj, tl, item=("copo", "d"))], rotulo_tela=("22:00", "HORA DE DORMIR", 0.7, 0.28, (tl - 1.3) / 0.35))


def J36(tl, d):   # "Os médicos ficaram desesperados.": mãos na cabeça, um sai correndo
    Pc = placa("HOS")
    t1 = tr(MED, Pc, (0.95, 0.1, 0.0), "frente", 1, "medo")
    t1.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: ik(MED, v, t, {"d": (-0.3, -(topo(MED) - 0.35)), "e": (0.3, -(topo(MED) - 0.35))}, "aberta", tremer=1.0, cabeca=8 * math.sin(tl_ * 12)), ease=0.15)
    t2 = tr(MEDA, Pc, (-1.1, 0.6, 0.0), "perfil", 1, "medo")
    t2.faz(tipo="correr", t0=0.2, dur=d, vista="perfil", eixo_vet=V([1.0, -0.6, 0.0]) / np.linalg.norm([1.0, -0.6]), sentido=1, direcao=1)
    return dict(placa="HOS", cam=cam(Pc, (0.0, 0.4, 1.2), tl, d, 1.1, 1.3), atores=[ator(t2, tl), ator(t1, tl, suor=1.0)], tremida=(0.0, 0.4))


def J37(tl, d):   # "Mas o pior ainda estava por vir.": gabinete escurece, relâmpago
    Pc = placa("GAB_a"); trj = tr(JU, Pc, GAB_SENTADO, "frente", 1, "preocupacao", base=sentado_frente(JU))
    return dict(placa="GAB_a", cam=cam(Pc, (0.0, 1.4, 1.3), tl, d, 1.1, 1.7, curva=saida), atores=[ator(trj, tl)], hora="escuro", relampago=tl)


def J38(tl, d):   # "Um jornalista perguntou:": a Jandira com o microfone
    Pc = placa("COL"); jj = tr(JAN, Pc, (0.75, -0.2, 0.0), "perfil", -1, "desconfiada")
    jj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(AE.parado(JAN, v, t), braco_d=-75 - 6 * math.sin(tl_ * 3), antebraco_d=-15, dedos_d=JAN.G.mao("segurar")), ease=0.2)
    jt = tr(JU, Pc, COL_POD, "frente", 1, "neutro")
    return dict(placa="COL", cam=cam(Pc, (0.5, 0.4, 1.4), tl, d, 1.1, 1.35), atores=[ator(jt, tl), ator(jj, tl, item=("microfone", "d"))])


def J39(tl, d):   # "Presidente Julius, o senhor acredita…": close na jornalista
    Pc = placa("COL"); jj = tr(JAN, Pc, (0.55, 0.7, 0.0), "perfil", -1, "desconfiada")
    jj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(AE.parado(JAN, v, t), braco_d=-80, antebraco_d=-10, dedos_d=JAN.G.mao("segurar"), cabeca=5 * math.sin(tl_ * 4)), ease=0.2)
    jj.rosto(0.0, "desconfiada", None, {"abertura": 0.4})
    return dict(placa="COL", cam=cam(Pc, (0.45, 0.9, 1.4), tl, d, 1.5, 1.75), atores=[ator(jj, tl, item=("microfone", "d"))])


def J39b(tl, d):  # "…vão resolver os problemas do Brasil?": Julius ouve, pensativo
    Pc = placa("COL"); trj = tr(JU, Pc, COL_POD, "frente", 1, "pensativo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: ik(JU, v, t, {"d": (-0.15, -(topo(JU) - 0.9))}, "relaxada", cabeca=-5 + 3 * math.sin(tl_ * 2)), ease=0.3)
    return dict(placa="COL", cam=cam(Pc, (0.0, 2.5, 1.8), tl, d, 1.7, 2.1), atores=[ator(trj, tl)])


def J40(tl, d):   # "Julius ajeitou a gravata,": mão no nó da gravata
    Pc = placa("COL"); trj = tr(JU, Pc, COL_POD, "frente", 1, "convencido")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: ik(JU, v, t, {"d": (0.02 + 0.03 * math.sin(tl_ * 10), -(JU.H.PROP["ombro"] - 0.05))}, "segurar", cabeca=-6), ease=0.2)
    return dict(placa="COL", cam=cam(Pc, (0.0, 2.5, 1.75), tl, d, 2.4, 2.8), atores=[ator(trj, tl)])


def J41(tl, d):   # "olhou seriamente para a câmera e respondeu:": olhar fixo, aproximação lenta
    Pc = placa("COL"); trj = tr(JU, Pc, COL_POD, "frente", 1, "bravo")
    trj.rosto(0.0, "bravo", (0, 0), {"sorriso": 0.0, "boca": "linha"})
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(AE.parado(JU, v, t), cabeca=2 * math.sin(tl_ * 2), tronco=-3 * suave(tl_ / 1.0)), ease=0.2)
    return dict(placa="COL", cam=cam(Pc, (0.0, 2.5, 1.8), tl, d, 2.1, 3.0, curva=lambda x: x), atores=[ator(trj, tl)])


def J42(tl, d):   # "Claro! Eu já consegui criar três filhos com pouco dinheiro.": três dedos
    Pc = placa("COL"); trj = tr(JU, Pc, COL_POD, "frente", 1, "alegria")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(AE.parado(JU, v, t), braco_d=140, antebraco_d=30, dedos_d=JU.G.mao("conta_3"), mao_vista_d="palma", cabeca=5 * math.sin(tl_ * 5)), ease=0.2)
    k = (tl - (w("três") - INI["J42"])) / 0.3
    return dict(placa="COL", cam=cam(Pc, (0.0, 2.5, 1.7), tl, d, 1.6, 1.9), atores=[ator(trj, tl)], rotulo_tela=("3", "FILHOS", 0.72, 0.28, k))


def J43(tl, d):   # "Governar duzentos milhões de brasileiros não deve ser tão diferente!": o mapa com a população
    k = (tl - (w("duzentos") - INI["J43"])) / 0.35
    return dict(insert=lambda t: G4.insert_mapa_economia(t, 0.0, pop_k=k))


def J44(tl, d):   # "Só que, depois de alguns dias,"
    return dict(insert=lambda t: G4.insert_calendario(t, tl / d))


def J45(tl, d):   # "Julius recebeu a conta de manutenção do Palácio da Alvorada.": o ministro entrega o envelope
    Pc = placa("GAB_a"); trj = tr(JU, Pc, GAB_SENTADO, "frente", 1, "convencido", base=sentado_frente(JU))
    trj.faz(tipo="funcao", t0=0.6, fn=lambda v, t, tl_: ik(JU, v, t, {"d": (-0.25, -2.7), "e": (0.25, -2.7)}, "segurar", base=PO.sentado(JU, v)), ease=0.2)
    mi = tr(MC, Pc, (1.6, 0.0, 0.0), "perfil", -1, "preocupacao")
    mi.faz(tipo="andar", t0=0.0, dur=0.6, vista="perfil", eixo_vet=V([-1.0, 0.3, 0.0]) / np.linalg.norm([-1.0, 0.3]), sentido=1, direcao=-1)
    mi.faz(tipo="funcao", t0=0.6, fn=lambda v, t, tl_: dict(AE.parado(MC, v, t), braco_d=-60, antebraco_d=-30), ease=0.2)
    return dict(placa="GAB_a", cam=cam(Pc, (0.5, 1.0, 1.2), tl, d, 1.2, 1.45), atores=[ator(trj, tl, item=("conta", "d") if tl > 0.7 else None),
                                                                                   ator(mi, tl, item=("conta", "d") if tl <= 0.7 else None)])


def J46(tl, d):   # "Quando viu o valor, ficou branco.": a conta e o rosto empalidecendo
    if tl < 0.9:
        return dict(insert=lambda t: G4.insert_conta(t, tl / 0.9), tremida=(0.6, 0.9))
    Pc = placa("GAB_b"); trj = tr(JU, Pc, GAB_SENTADO, "frente", 1, "surpresa", base=sentado_frente(JU))
    trj.rosto(0.0, "surpresa", (0, 0), {"palido": suave((tl - 0.9) / 0.5)})
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(AE.parado(JU, v, t, base=PO.sentado(JU, v), tremer=1.0)), ease=0.05)
    return dict(placa="GAB_b", cam=cam(Pc, (0.0, 1.4, 1.65), tl - 0.9, d - 0.9, 2.2, 2.8), atores=[ator(trj, tl)])


def J47(tl, d):   # "Olhou para o ministro da Economia e perguntou:": vira devagar
    Pc = placa("REU_b"); trj = tr(JU, Pc, REU_CAB, "costas", 1, "bravo")
    trj.faz(tipo="virar", t0=0.6, vistas=["tres_quartos"], direcao=-1)
    mins = ministros_reu(Pc, tl, "preocupacao", mc_rosto="medo")
    return dict(placa="REU_b", cam=cam(Pc, (0.6, 1.2, 1.2), tl, d, 1.2, 1.5), atores=mins + [ator(trj, tl)])


def J48(tl, d):   # "QUEM FOI O IDIOTA QUE DEIXOU ESSA LUZ ACESA?": grito, a lâmpada pisca
    Pc = placa("REU_a"); trj = tr(JU, Pc, REU_CAB, "frente", 1, "bravo")
    trj.rosto(0.0, "bravo", None, {"boca": "aberta", "abertura": 1.0, "dentes": True})
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(AE.parado(JU, v, t, tremer=1.0), braco_d=45 + 15 * math.sin(tl_ * 14), antebraco_d=-70, braco_e=-45 - 15 * math.sin(tl_ * 14),
                                                         antebraco_e=70, dedos_d=JU.G.mao("punho"), dedos_e=JU.G.mao("punho"), tronco=-8), ease=0.1)
    return dict(placa="REU_a", cam=cam(Pc, (0.0, 2.6, 1.7), tl, d, 1.9, 2.7, curva=saida), atores=[ator(trj, tl, vapor=1.0)], tremida=(0.0, d), piscar_luz=True)


def J49(tl, d):   # "Naquela mesma noite, Julius convocou uma reunião de emergência": à noite, os ministros chegam
    Pc = placa("REU_a"); trj = tr(JU, Pc, REU_CAB, "frente", 1, "preocupacao")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(AE.parado(JU, v, t), braco_d=20 + 10 * math.sin(tl_ * 2), braco_e=-20), ease=0.2)
    return dict(placa="REU_a", cam=cam(Pc, (0.0, 1.0, 1.1), tl, d, 1.1, 1.35), atores=ministros_reu(Pc, tl, "preocupacao") + [ator(trj, tl)], hora="noite_int", sirene=tl)


def J50(tl, d):   # "e anunciou sua última decisão:"
    Pc = placa("REU_a"); trj = tr(JU, Pc, REU_CAB, "frente", 1, "triste")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: ik(JU, v, t, {"d": (-0.35, -1.55), "e": (0.35, -1.55)}, "aberta", tronco=8), ease=0.3)
    return dict(placa="REU_a", cam=cam(Pc, (0.0, 2.6, 1.6), tl, d, 1.7, 2.2), atores=[ator(trj, tl, faixa=1.0)], hora="noite_int")


def J51(tl, d):   # "Estava renunciando à Presidência!": tira a faixa; os ministros em choque
    Pc = placa("REU_b"); trj = tr(JU, Pc, REU_CAB, "tres_quartos", -1, "triste")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: ik(JU, v, t, {"d": (0.4, -(topo(JU) - 0.6) - 0.6 * suave(tl_ / 0.8))}, "segurar"), ease=0.2)
    return dict(placa="REU_b", cam=cam(Pc, (0.0, 0.8, 1.1), tl, d, 1.1, 1.4), atores=ministros_reu(Pc, tl, "surpresa") + [ator(trj, tl, faixa=1.0 - suave(tl / 0.8))],
                hora="noite_int", tremida=(0.0, 0.3))


def J52(tl, d):   # "E quando perguntaram o motivo, ele respondeu:": no púlpito de novo, a jornalista em primeiro plano
    Pc = placa("COL"); jj = tr(JAN, Pc, (0.75, -0.2, 0.0), "perfil", -1, "desconfiada")
    jj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(AE.parado(JAN, v, t), braco_d=-75, antebraco_d=-15, dedos_d=JAN.G.mao("segurar")), ease=0.2)
    jt = tr(JU, Pc, COL_POD, "frente", 1, "triste")
    jt.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(AE.parado(JU, v, t), cabeca=-8 + 3 * math.sin(tl_ * 2)), ease=0.2)
    return dict(placa="COL", cam=cam(Pc, (0.3, 1.2, 1.5), tl, d, 1.1, 1.4), atores=[ator(jt, tl), ator(jj, tl, item=("microfone", "d"))], flashes=tl)


def J53(tl, d):   # "Eu achei que ia economizar dinheiro...": cabisbaixo
    Pc = placa("COL"); trj = tr(JU, Pc, COL_POD, "frente", 1, "triste")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: ik(JU, v, t, {"d": (-0.3, -2.25), "e": (0.3, -2.25)}, "aberta", cabeca=-10 + 3 * math.sin(tl_ * 3), tronco=6), ease=0.3)
    return dict(placa="COL", cam=cam(Pc, (0.0, 2.5, 1.75), tl, d, 2.0, 2.5), atores=[ator(trj, tl)])


def J54(tl, d):   # "mas esse país gasta mais que o Chris quando vai ao shopping!"
    return dict(insert=lambda t: G4.insert_shopping(t, tl / d))


def J55(tl, d):   # "E assim terminou o governo mais econômico da história do Brasil.": ele vai embora com a caixa, apaga a última luz
    Pc = placa("PAL"); ini = V([-12.0, 14.0, 0.0]); dv = V([0.3, 1.0, 0.0]); dv /= np.linalg.norm(dv)
    trj = tr(JU, Pc, ini, "costas", 1, None, base=AE.maos_caixa(JU))
    trj.faz(tipo="andar", t0=0.0, dur=d, vista="costas", eixo_vet=dv, sentido=1, bracos=AE.maos_caixa(JU))
    return dict(placa="PAL", cam=cam(Pc, lambda s: trj.estado(s)["pos"] + [0, 0, 1.3], tl, d, 1.9, 1.3, atraso=0.3), atores=[ator(trj, tl, caixa=True)],
                hora="apagando", apaga=suave((tl - d * 0.6) / 0.4))


def J56(tl, d):   # cartela final
    return dict(insert=lambda t: G4.cartela_final(t, tl / d))


# ---------------------------------------------------------------- planos extras (divisões para o ritmo de 1,5–2 s)
def J08b(tl, d):  # "ninguém gasta um centavo sem minha autorização!": os ministros engolem seco
    Pc = placa("REU_a"); k = (tl - (w("centavo") - INI["J08b"])) / 0.3
    mins = ministros_reu(Pc, tl, "medo", extra={"cabeca": -6 + 4 * math.sin(tl * 7)})
    trj = tr(JU, Pc, REU_CAB, "frente", 1, "bravo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(AE.parado(JU, v, t), braco_d=70 + 8 * math.sin(tl_ * 8), antebraco_d=-50, dedos_d=JU.G.mao("apontar")), ease=0.2)
    return dict(placa="REU_a", cam=cam(Pc, (0.0, 1.2, 1.15), tl, d, 1.15, 1.3), atores=mins + [ator(trj, tl)], rotulo_tela=("R$ 0,01", "NEM UM CENTAVO", 0.7, 0.2, k))


def J14b(tl, d):  # "…gastava milhões com viagens oficiais.": aviões cheios de dinheiro passando
    Pc = placa("GAB_a"); trj = tr(JU, Pc, GAB_SENTADO, "frente", 1, "surpresa", base=sentado_frente(JU))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: ik(JU, v, t, {"d": (-0.25, -2.75), "e": (0.25, -2.75)}, "segurar", base=PO.sentado(JU, v), tronco=-8), ease=0.1)
    return dict(placa="GAB_a", cam=cam(Pc, (0.0, 1.3, 1.3), tl, d, 1.15, 1.4), atores=[ator(trj, tl, item=("papel", "d"))], avioes=tl + 0.2, tremida=(0.0, 0.25))


def J25b(tl, d):  # "…o governo prometia devolver cinquenta centavos."
    return dict(insert=lambda t: G4.insert_moedas(t, 0.45 + 0.55 * tl / d))


def J25a(tl, d):  # "A cada real que o brasileiro deixasse de gastar,"
    return dict(insert=lambda t: G4.insert_moedas(t, 0.3 * tl / d))


def J29b(tl, d):  # "…decidiu acabar com os gastos escolares.": carimbo CORTADO
    Pc = placa("ESC"); trj = tr(JU, Pc, (-0.2, 3.0, 0.0), "frente", 1, "convencido")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(AE.parado(JU, v, t), braco_d=80, antebraco_d=-40 + 20 * math.sin(tl_ * 8), dedos_d=JU.G.mao("apontar")), ease=0.2)
    k = (tl - (w("gastos") - INI["J29b"])) / 0.3
    return dict(placa="ESC", cam=cam(Pc, (-0.2, 3.0, 1.5), tl, d, 1.7, 2.1), atores=[ator(trj, tl)], rotulo_tela=("CORTADO", "GASTO ESCOLAR", 0.7, 0.3, k), tremida=(max(0, k * 0.3), max(0, k * 0.3) + 0.25))


def J43b(tl, d):  # "…não deve ser tão diferente!": joinha confiante
    Pc = placa("COL"); trj = tr(JU, Pc, COL_POD, "frente", 1, "convencido")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(AE.parado(JU, v, t), braco_d=70, antebraco_d=-80, dedos_d=JU.G.mao("joinha"), mao_vista_d="lado", cabeca=6 * math.sin(tl_ * 4)), ease=0.2)
    return dict(placa="COL", cam=cam(Pc, (0.0, 2.5, 1.75), tl, d, 1.9, 2.3), atores=[ator(trj, tl)], flashes=tl)


def J45b(tl, d):  # "…a conta de manutenção do Palácio da Alvorada.": abre o envelope
    Pc = placa("GAB_b"); trj = tr(JU, Pc, GAB_SENTADO, "frente", 1, "convencido", base=sentado_frente(JU))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: ik(JU, v, t, {"d": (-0.22, -2.85 + 0.15 * math.sin(tl_ * 3)), "e": (0.22, -2.85)}, "segurar", base=PO.sentado(JU, v)), ease=0.15)
    trj.rosto(0.0, "convencido").rosto(d * 0.7, "pensativo", (0, 0.5))
    return dict(placa="GAB_b", cam=cam(Pc, (0.0, 1.4, 1.4), tl, d, 1.5, 1.9), atores=[ator(trj, tl, item=("conta", "d"))])


def J55b(tl, d):  # "…o governo mais econômico da história do Brasil.": a última janela apaga
    Pc = placa("PAL")
    return dict(placa="PAL", cam=cam(Pc, (0.0, 60.0, 6.0), tl, d, 1.0, 0.9, curva=saida), atores=[], hora="apagando", apaga=0.75 + 0.25 * suave(tl / (d * 0.8)), cena_anima=tl < d * 0.8)


SUBS = {}   # plano filho → plano pai (corte para outro enquadramento DENTRO da mesma ação)


def corte(pai_id, pai_fn, filho_id, fator, desloc=(0.0, 0.0)):
    """Plano que continua a ação do plano pai (mesmo tempo da cena) com outro enquadramento: aproximação (fator > 1)
    ou recuo (fator < 1) e um leve deslocamento — o corte de câmera dentro da cena, como numa edição multicâmera."""
    SUBS[filho_id] = pai_id

    def f(tl, d):
        off = INI[filho_id] - INI[pai_id]; est = pai_fn(tl + off, d + off)
        if est.get("cam"):
            c = dict(est["cam"]); c["zoom"] = c["zoom"] * fator; px, py = c.get("pan", (0.0, 0.0)); c["pan"] = (px + desloc[0], py + desloc[1]); est["cam"] = c
        for k in ("tremida",):
            if est.get(k):
                est[k] = (est[k][0] - off, est[k][1] - off)
        return est
    return f


def _c(pal, t_aprox, ant=0.1):
    """Início do plano: a ocorrência da palavra mais perto do instante aproximado, menos uma folga."""
    cands = [p["ini"] for p in PAL if p["w"].lower().strip('.,!?…"') == pal.lower()]
    return round(min(cands, key=lambda x: abs(x - t_aprox)) - ant, 3)


def _planos():
    L = [("J01", 0.0, J01, None), ("J01b", _c("PRESIDENTE", 1.06), corte("J01", J01, "J01b", 1.4), "corte"), ("J02", _c("Imagine", 2.6), J02, "chicote"), ("J03", _c("Julius", 4.7), J03, "corte"), ("J04", _c("economiza", 6.0), J04, "flash"),
         ("J05", _c("acabou", 7.7), J05, "corte"), ("J05b", _c("presidente", 8.9), corte("J05", J05, "J05b", 1.3), "corte"), ("J06", _c("No", 10.4), J06, "chicote"), ("J06b", _c("reúne", 12.1), corte("J06", J06, "J06b", 1.35), "corte"), ("J07", _c("anuncia", 13.6), J07, "corte"), ("J08", _c("A", 15.4), J08, "corte"), ("J08b", _c("ninguém", 16.7), J08b, "corte"),
         ("J09", _c("Sua", 19.2), J09, "chicote"), ("J10", _c("ar-condicionado", 21.6), J10, "corte"), ("J11", _c("Segundo", 23.3), J11, "corte"), ("J11b", _c("consegue", 25.1), J11b, "corte"), ("J12", _c("38", 26.4), J12, "corte"),
         ("J13", _c("ministro", 27.7), J13, "corte"), ("J14", _c("Depois", 29.8), J14, "chicote"), ("J14b", _c("milhões", 32.1, 0.25), J14b, "corte"), ("J15", _c("Julius", 34.6), J15, "corte"), ("J16", _c("Cancelou", 36.3), J16, "flash"),
         ("J17", _c("e", 38.2), J17, "chicote"), ("J17b", _c("viajassem", 39.6), corte("J17", J17, "J17b", 1.3), "corte"), ("J18", _c("levando", 41.6), J18, "corte"), ("J19", _c("Mas", 43.1), J19, "corte"), ("J20", _c("Ele", 45.1), J20, "chicote"), ("J20b", _c("Palácio", 47.1), corte("J20", J20, "J20b", 1.5), "corte"),
         ("J21", _c("proibiu", 48.4), J21, "flash"), ("J22", _c("Quem", 50.7), J22, "corte"), ("J22b", _c("teria", 52.4), corte("J22", J22, "J22b", 1.3), "corte"), ("J23", _c("Na", 54.1), J23, "chicote"), ("J23b", _c("revolucionária", 56.2), corte("J23", J23, "J23b", 1.3), "corte"), ("J24", _c("criou", 57.2), J24, "flash"),
         ("J25a", _c("A", 59.1), J25a, "corte"), ("J25b", _c("o", 61.6), J25b, "corte"), ("J27", _c("O", 64.3), J27, "chicote"), ("J28", _c("até", 66.4), J28, "flash"), ("J29", _c("Na", 67.7), J29, "chicote"), ("J29b", _c("decidiu", 69.0), J29b, "corte"),
         ("J30", _c("As", 71.2), J30, "corte"), ("J31", _c("a", 73.8), J31, "corte"), ("J32", _c("se", 75.0), J32, "corte"), ("J32b", _c("construir", 76.1), corte("J32", J32, "J32b", 0.8), "corte"), ("J33", _c("Na", 78.0), J33, "chicote"), ("J33b", _c("anunciou", 79.2), corte("J33", J33, "J33b", 1.4), "corte"),
         ("J34", _c("Remédio", 80.8), J34, "corte"), ("J35", _c("Então", 81.9), J35, "corte"), ("J36", _c("Os", 84.3), J36, "chicote"), ("J37", _c("Mas", 86.3), J37, "corte"),
         ("J38", _c("Um", 87.9), J38, "chicote"), ("J39", _c("Presidente", 89.5), J39, "corte"), ("J39b", _c("suas", 91.4), J39b, "corte"), ("J40", _c("Julius", 94.0), J40, "corte"),
         ("J41", _c("olhou", 95.5), J41, "corte"), ("J42", _c("Claro", 98.1), J42, "corte"), ("J42b", _c("com", 100.2), corte("J42", J42, "J42b", 1.3), "corte"), ("J43", _c("Governar", 101.3), J43, "flash"), ("J43b", _c("não", 103.3), J43b, "corte"), ("J44", _c("Só", 105.0), J44, "chicote"),
         ("J45", _c("Julius", 106.9), J45, "corte"), ("J45b", _c("conta", 108.0), J45b, "corte"), ("J46", _c("Quando", 110.7), J46, "corte"), ("J47", _c("Olhou", 112.8), J47, "corte"), ("J48", _c("QUEM", 115.2), J48, "flash"),
         ("J49", _c("Naquela", 117.8), J49, "chicote"), ("J49b", _c("convocou", 119.5), corte("J49", J49, "J49b", 1.35), "corte"), ("J50", _c("e", 121.1), J50, "corte"), ("J51", _c("Estava", 123.1), J51, "flash"), ("J52", _c("E", 125.3), J52, "chicote"), ("J52b", _c("ele", 127.1), corte("J52", J52, "J52b", 1.4), "corte"),
         ("J53", _c("Eu", 128.1), J53, "corte"), ("J54", _c("mas", 130.3), J54, "flash"), ("J55", _c("E", 133.5), J55, "chicote"), ("J55b", _c("governo", 134.3), J55b, "corte"), ("J56", round(FIM_VOZ + 0.35, 3), J56, "flash")]
    out = []
    for i, (pid, ini, fn, ent) in enumerate(L):
        fim = L[i + 1][1] if i + 1 < len(L) else round(FIM_VOZ + 3.35, 3)
        out.append((pid, ini, fim, fn, ent))
    return out


PLANOS = _planos(); INI = {p[0]: p[1] for p in PLANOS}; DUR = PLANOS[-1][2]

MAPA = [("JULIUS", "J01", "ele chega ao palácio à noite"), ("Imagine", "J02", "entra no gabinete"), ("higiênico", "J04", "1 folha de papel higiênico por vez"),
        ("presidente", "J05", "a faixa presidencial e os punhos para cima", 2), ("ministros", "J06", "entra na reunião com os ministros"),
        ("farra", "J07", "soco na mesa; os ministros pulam"), ("centavo", "J08b", "dedo em riste; rótulo R$ 0,01; os ministros engolem seco"), ("cancelar", "J09", "vai até o ar-condicionado e desliga"),
        ("ar-condicionado", "J10", "o ar para"), ("trabalhar", "J11b", "o Ministro Rui suando e se abanando"), ("38", "J12", "termômetro sobe a 38 °C"),
        ("consegue", "J13", "Julius de braços cruzados, satisfeito", 2), ("milhões", "J14b", "arregala os olhos; aviões cheios de dinheiro"),
        ("indignado", "J15", "vapor saindo das orelhas"), ("passagens", "J16", "as passagens rasgadas"), ("ônibus", "J17", "a fila de ternos entra no ônibus"),
        ("marmita", "J18", "close na marmita"), ("luzes", "J20", "as janelas do palácio apagam"), ("imprimir", "J21", "impressora proibida"),
        ("decorar", "J22", "letras voando para a cabeça dos ministros"), ("ideia", "J23", "a lâmpada da ideia acende"), ("Bolsa", "J24", "o programa Bolsa Economia"),
        ("cinquenta", "J25b", "R$ 1 não gasto → R$ 0,50 de volta"), ("país", "J27", "o Brasil inteiro cheio de moedas"), ("descarga", "J28", "cadeado na descarga"),
        ("educação", "J29", "Julius na sala de aula"), ("giz", "J30", "o Heitor chega com o giz"), ("cadeira", "J31", "o Heitor com a cadeira na cabeça"),
        ("escola", "J32", "capacete e tijolos; SÁBADO"), ("polêmica", "J33", "no púlpito, flashes"), ("Remédio", "J34", "mãos para cima"),
        ("água", "J35", "bebe água; 22:00 hora de dormir"), ("médicos", "J36", "os médicos desesperados"), ("pior", "J37", "o gabinete escurece, relâmpago"),
        ("jornalista", "J38", "a jornalista com o microfone"), ("gravata", "J40", "ajeita a gravata"), ("câmera", "J41", "olha fixo para a câmera"),
        ("três", "J42", "três dedos; rótulo 3 filhos"), ("duzentos", "J43", "mapa com 203 milhões (Censo 2022)"), ("dias", "J44", "o calendário vira"),
        ("conta", "J45b", "abre o envelope da conta"), ("branco", "J46", "o rosto empalidece"), ("IDIOTA", "J48", "o grito; a luz pisca"),
        ("emergência", "J49", "reunião de emergência à noite"), ("renunciando", "J51", "tira a faixa; os ministros em choque"),
        ("shopping", "J54", "sacolas de compras voando"), ("econômico", "J55b", "a última janela do palácio apaga")]


# ======================================================================= legendas
DESTAQUES = {"JULIUS", "PRESIDENTE", "HIGIÊNICO", "FARRA", "CENTAVO", "38", "GRAUS", "MILHÕES", "INDIGNADO", "ÔNIBUS", "MARMITA", "LUZES", "DECORAR",
             "BOLSA", "ECONOMIA", "CINQUENTA", "DESCARGA", "GIZ", "CADEIRA", "ESCOLA", "ÁGUA", "DESESPERADOS", "GRAVATA", "TRÊS", "DUZENTOS", "CONTA",
             "BRANCO", "IDIOTA", "LUZ", "RENUNCIANDO", "SHOPPING", "ECONÔMICO", "CLARO"}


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


def _rig(cv, st, x, y, tam, pose):
    H = st["P"].H
    for tent in range(4):
        try:
            cv.save(); M = H.desenhar(cv, x, y, tam, vista=st["vista"], direcao=st["direcao"], pose=pose, rosto=st["rosto"]); cv.restore(); return M
        except RuntimeError:
            cv.restore(); pose = dict(pose)
            for k in AE.BRACOS:
                pose[k] = pose.get(k, 0.0) + 0.3 * (tent + 1)
    return None


ITENS = {"marmita": G4.marmita, "papel": G4.papel, "microfone": G4.microfone, "giz": G4.giz, "tijolo": G4.tijolo,
         "copo": G4.copo, "conta": lambda cv, x, y, u: G4.papel(cv, x, y, u * 1.2, -8, "R$")}


def desenhar_ator(cv, st, x, y, tam, t):
    P = st["P"]; Hh = getattr(P, "altura_H", 5.0); u = tam / Hh; pose = dict(st["pose"]); dr = st["direcao"]; vista = st["vista"]
    def mundo(hx, hy):
        return x + hx * u * dr, y + hy * u
    camada = st.get("fantasma") is not None
    if camada:
        p = skia.Paint(); p.setAlphaf(max(0.0, st["fantasma"])); cv.saveLayer(None, p)
    if st.get("caixa") and vista in ("frente", "tres_quartos", "costas"):
        if vista != "costas":
            pass
    M = _rig(cv, dict(st), x, y, tam, pose)
    if M is not None and st.get("faixa") and vista in ("frente", "tres_quartos"):
        o = M["braco_e"].mapXY(0, 0); q = M["coxa_d"].mapXY(0, 0)
        G4.faixa_presidencial(cv, mundo(o.x(), o.y() + 0.1), mundo(q.x(), q.y() - 0.05), u, st["faixa"])
    item = st.get("item")
    if item:
        tipo, lado = item
        try:
            hx, hy = P.G.encaixe_mundo(pose, vista, lado)
            ITENS[tipo](cv, *mundo(hx, hy), u)
        except Exception:
            pass
    if st.get("caixa"):
        bx, by = AE.caixa_centro(P, "frente", pose.get("raiz", [0, 0])[1])
        PO.caixa_presente(cv, *mundo(bx, by), u, larg=1.1, alt=0.85)
    if st.get("cadeira_cabeca"):
        G4.cadeira_2d(cv, *mundo(0.0, -(Hh + 0.55)), u * 0.9, 180)
    if st.get("capacete") and M is not None:
        c = M["cabeca"].mapXY(0, -1.0); G4.capacete(cv, *mundo(c.x(), c.y()), u)
    if camada:
        cv.restore()


def cena_canvas(Pc, est, t):
    atores = [(st, *proj_ator(Pc, st)) for st in est.get("atores", [])]
    atores.sort(key=lambda r: -r[1][2])
    # ministros sentados (prof_menos) junto com quem está em pé atrás da mesa: os sentados vão numa camada por cima
    # (desenhar_sobre) e o teste de profundidade fica só com os outros — a mesa volta a cobrir as pernas do Julius
    sobre = [r for r in atores if r[0].get("prof_menos")] if any(not r[0].get("prof_menos") for r in atores) else []
    est["_sobre"] = sobre
    base = [r for r in atores if r not in sobre]

    def desenhar(cv, proj):
        for st, pe, tp in base:
            x, y, _ = proj(*pe); _, yt, _ = proj(*tp)
            desenhar_ator(cv, st, x, y, y - yt, t)
    perto = min((r[1][2] - r[0].get("prof_menos", 0.0) for r in base), default=None)   # sentado na cadeira: o encosto não cobre o corpo
    return desenhar, perto, atores


def tela(Pc, camr, p):
    return AT.tela(Pc, camr, p, OW, OH)


def cabeca_tela(Pc, camr, st):
    alt = AE.altura(st["P"]); pos = V(st["pos"], float); Hh = getattr(st["P"], "altura_H", 5.0)
    dy = -st["pose"].get("raiz", [0, 0])[1] * alt / Hh
    _, yt = tela(Pc, camr, ET.projetar(Pc, (pos[0], pos[1], pos[2] + alt + dy - 0.5 / Hh * alt)))
    x, yp = tela(Pc, camr, ET.projetar(Pc, tuple(pos))); _, ytopo = tela(Pc, camr, ET.projetar(Pc, (pos[0], pos[1], pos[2] + alt)))
    return x, yt, (yp - ytopo) / Hh


def sombras(cv, Pc, camr, est):
    for st in est.get("atores", []):
        alt = AE.altura(st["P"]); pos = V(st["pos"], float)
        x, y = tela(Pc, camr, ET.projetar(Pc, tuple(pos))); _, yt = tela(Pc, camr, ET.projetar(Pc, (pos[0], pos[1], pos[2] + alt))); tam = y - yt
        a = int(110 * (st.get("fantasma") if st.get("fantasma") is not None else 1.0))
        cv.drawOval(skia.Rect.MakeXYWH(x - 0.16 * tam, y - 0.012 * tam, 0.32 * tam, 0.03 * tam),
                    skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(a, 28, 20, 18), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 0.012 * tam)))


def extras(cv, Pc, camr, est, tl, t):
    for st in est.get("atores", []):
        x, y, u = cabeca_tela(Pc, camr, st)
        if st.get("suor"):
            G4.suor(cv, x, y - 0.3 * u, u, t)
        if st.get("vapor"):
            G4.vapor_orelhas(cv, x, y, u, t)
        if st.get("lampada") is not None:
            G4.lampada(cv, x, y - 1.0 * u, u, st["lampada"], t)
    if est.get("letras") is not None:
        for st in est.get("atores", []):
            x, y, u = cabeca_tela(Pc, camr, st); G4.letras(cv, x, y, u, t)
    if est.get("termometro"):
        temp, k = est["termometro"]; GF.termometro(cv, OW * 0.16, OH * 0.47, temp, k, tmin=20, tmax=40)
    if est.get("rotulo_ator") and est.get("atores"):
        txt, sub, k = est["rotulo_ator"]; st = est["atores"][0]; x, y, u = cabeca_tela(Pc, camr, st)
        GF.rotulo(cv, txt, sub, x + 0.8 * u, y + 0.3 * u, 1, k=k)
    if est.get("rotulo_tela"):
        txt, sub, fx, fy, k = est["rotulo_tela"]; GF.rotulo(cv, txt, sub, OW * fx, OH * fy + 160, -1 if fx > 0.6 else 1, k=k)
    if est.get("confete") is not None:
        rng = np.random.default_rng(3); cores = [0xFF1F8A3A, 0xFFFFC21F, 0xFF3D80D8, 0xFFF4F1EA]
        for i in range(70):
            x0 = rng.uniform(0, OW); v = rng.uniform(500, 900); yy = -60 + est["confete"] * v - rng.uniform(0, 400)
            if -60 < yy < OH:
                xx = x0 + 60 * math.sin(est["confete"] * 4 + i); a = est["confete"] * 8 + i
                cv.save(); cv.translate(xx, yy); cv.rotate(math.degrees(a)); cv.scale(abs(math.cos(a)) + 0.2, 1)
                cv.drawRect(skia.Rect.MakeXYWH(-10, -6, 20, 12), GF.pt(cores[i % 4])); cv.restore()
    if est.get("avioes"):
        k = est["avioes"]
        for i in range(3):
            xx = -300 + (k * 900 + i * 380) % (OW + 600); G4.aviao(cv, xx, OH * (0.18 + 0.07 * i), 90, -6)
            G4.moeda(cv, xx - 180, OH * (0.18 + 0.07 * i) + 20, 30)
    if est.get("ar") is not None and est["ar"] > 0:   # vento frio saindo do ar-condicionado
        x, y = tela(Pc, camr, ET.projetar(Pc, (1.7, 2.38, 2.2)))
        for i in range(6):
            f = (t * 1.2 + i / 6) % 1.0
            cv.drawLine(x - 120 + i * 45, y + f * 260, x - 140 + i * 45, y + f * 260 + 60, GF.borda(0xFF9FD3FF, 6, 0.6 * (1 - f) * est["ar"]))
    if est.get("ar_desliga") is not None:
        GF.rotulo(cv, "DESLIGADO", "ECONOMIA!", OW * 0.5, OH * 0.45, -1, k=(est["ar_desliga"] - 0.3) / 0.3)
    if est.get("flashes") is not None:
        rng = np.random.default_rng(int(t * 7))
        if rng.random() < 0.35:
            cv.drawCircle(rng.uniform(0, OW), rng.uniform(OH * 0.55, OH), 160, GF.pt(0xFFFFFFFF, 0.35, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 60)))
    if est.get("sirene") is not None:
        a = 0.18 * (0.5 + 0.5 * math.sin(t * 12)); cv.drawRect(skia.Rect.MakeWH(OW, OH), GF.pt(0xFFE53B2B, a))


def estado(n):
    t = n / FPS; pid, ini, fim, fn, ent = plano_em(t); tl = t - ini
    est = fn(tl, fim - ini); est.update(id=pid, tl=tl, entrada=ent, t=t, dur=fim - ini)
    if est.get("cam"):
        est["cam"] = dict(est["cam"], zoom=est["cam"]["zoom"] * (1 + 0.03 * tl / (fim - ini)))
    return est


def quadro(n):
    est = estado(n); tl, t = est["tl"], est["t"]; rosto_y = None
    if est.get("insert"):
        img = est["insert"](t)
    else:
        Pc = placa(est["placa"]); camr = est["cam"]
        pesos, grade = luz(est, Pc, t)
        des, perto, atores = cena_canvas(Pc, est, t)
        kw = dict(pesos=pesos, grade=grade, semente_grao=n)
        if perto is not None:
            kw.update(personagem=des, profundidade_personagem=perto)
            st0 = min(atores, key=lambda r: r[1][2])[0]
            kw["tom_personagem"] = X1.fazer_tom({"pe_mundo": list(map(float, st0["pos"])), "altura_m": AE.altura(st0["P"])})
            _, rosto_y, _ = cabeca_tela(Pc, camr, st0)
        img = np.ascontiguousarray(AT.compor(Pc, camr, **kw))
        s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.drawImage(GF.skimg(img), 0, 0)
        sombras(cv, Pc, camr, est)
        for st, pe, tp in est.get("_sobre", []):
            x, y = AT.tela(Pc, camr, pe); _, yt = AT.tela(Pc, camr, tp); desenhar_ator(cv, st, x, y, y - yt, t)
        extras(cv, Pc, camr, est, tl, t)
        if est.get("relampago") is not None and 0.5 < est["relampago"] < 0.62:
            cv.drawRect(skia.Rect.MakeWH(OW, OH), GF.pt(0xFFFFFFFF, 0.7))
        img = GF.snap(s)
    ent = est["entrada"]
    if ent == "chicote" and tl < 0.13:
        kx = int(140 * (1 - tl / 0.13)) * 2 + 1; img = cv2.blur(img, (max(3, kx), 1))
    elif ent == "flash" and tl < 0.12:
        a = 0.85 * (1 - tl / 0.12); img = (img * (1 - a) + 255 * a).astype(np.uint8)
    trm = est.get("tremida")
    if trm and trm[0] <= tl <= trm[1]:
        rng = np.random.default_rng(n); amp = 0.014 * OW * (1 - (tl - trm[0]) / max(1e-3, trm[1] - trm[0]))
        Mt = np.float32([[1.03, 0, rng.uniform(-amp, amp) - 0.015 * OW], [0, 1.03, rng.uniform(-amp, amp) - 0.015 * OH]])
        img = cv2.warpAffine(img, Mt, (OW, OH), borderMode=cv2.BORDER_REFLECT)
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.drawImage(GF.skimg(img), 0, 0)
    if t < FIM_VOZ + 0.1 and est["id"] != "J56":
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


def main():
    a = sys.argv; N = int(round(DUR * FPS))
    sd = P_ / "saida"; sd.mkdir(exist_ok=True)
    mapa = []
    for item in MAPA:
        pal, pid, acao = item[:3]; ini = INI[pid]
        cands = [p["ini"] for p in PAL if p["w"].lower().strip('.,!?…"') == pal.lower() and p["ini"] >= ini - 0.05]
        tt = min(cands) if cands else w(pal); real = plano_em(tt)[0]
        if SUBS.get(real) == pid:   # a palavra caiu no corte de câmera da mesma cena
            pid = real
        mapa.append(dict(palavra=pal, t=round(tt, 3), plano=pid, plano_no_instante=real, acao=acao))
    (sd / "mapa_fala_imagem.json").write_text(json.dumps(mapa, ensure_ascii=False, indent=1) + "\n")
    (sd / "legendas.json").write_text(json.dumps(LEG.b, ensure_ascii=False, indent=1) + "\n")
    (sd / "planos.json").write_text(json.dumps([dict(id=p[0], ini=p[1], fim=round(p[2], 3), entrada=p[4]) for p in PLANOS], ensure_ascii=False, indent=1) + "\n")
    if "--png" in a:
        pasta = Path(a[a.index("--png") + 1]); pasta.mkdir(parents=True, exist_ok=True)
        for n in [int(x) for x in a[a.index("--quadros") + 1].split(",")]:
            cv2.imwrite(str(pasta / f"q{n:04d}.png"), cv2.cvtColor(quadro(n), cv2.COLOR_RGB2BGR))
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
                                            env=dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MAX_PLACAS=os.environ.get("MAX_PLACAS", "2"))))
        time.sleep(2)
    faltas = []
    for i in range(trab):
        nq = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=nb_read_frames",
                                 "-of", "csv=p=0", str(tmp / f"seg_{i}.mp4")], capture_output=True, text=True).stdout.strip() or 0)
        if nq != cortes[i + 1] - cortes[i]:
            faltas.append((i, cortes[i] + nq, cortes[i + 1]))
    for i, de, ate in faltas:   # trechos que caíram (memória): refaz só o que faltou, um por vez
        subprocess.run([sys.executable, __file__, "--seg", str(tmp / f"seg_{i}b.mp4"), "--de", str(de), "--ate", str(ate)],
                       env=dict(os.environ, OMP_NUM_THREADS="1", MAX_PLACAS="2"), check=True)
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
