#!/usr/bin/env python3
"""EP05 — "E se Heitor, Jubileu e Davi acordassem com superpoderes?" — decupagem, animação e composição.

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
            "producoes/ep02_presente_videogame/codigo", "personagens/criancas"):
    sys.path.insert(0, str(RAIZ / sub))
sys.path.insert(0, str(AQUI))
import atores_ep02 as AE, graficos_ep02 as GF, graficos_ep05 as G5, placas_ep05 as PL   # noqa: E402
import e10_testes as ET, tom_de_luz as X1, voo as VO, rig_crianca as RC                 # noqa: E402
from cenografia.nucleo.compositor import Placa                                          # noqa: E402

AT, PO = AE.AT, AE.PO
HE = RC.heitor_forte(); JU = RC.carregar("jubileu"); DA = RC.carregar("davi"); VI = RC.carregar("vilao")
AE.ALTURA.update({"Heitor": 1.40, "Jubileu": 1.32, "Davi": 1.46, "Vilão": 1.95})
FPS = 30; OW, OH = 1080, 1920
NARR = RAIZ / "narracao" / "edicoes" / "ep05_narracao"
PAL = json.loads((NARR / "voz_palavras.json").read_text()); FIM_VOZ = PAL[-1]["fim"]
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
    elif h == "escuro":                      # centro da cidade no fim: noite, só a luz roxa
        pesos["artificial"] = 0.3; exp = -0.5
    grade = dict(ET.GRADE); grade["exposicao"] = grade.get("exposicao", 0.0) + exp
    return pesos, grade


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


# ======================================================================= posições (m) por placa
CAMA_FRENTE = (0.15, 0.55, 0.0)          # em pé ao lado da cama, de frente para a câmera
CELULAR = (0.0, 1.5, 0.58)
JANELA = (-0.9, 1.9, 1.75)
HB = (-0.05, 1.15, 0.0)                    # Heitor na frente do criado-mudo (placa QH_b)
QUI_J = (0.0, -2.6, 0.0)                   # Jubileu no quintal
RUA = {"H": (-1.6, 6.0, 0.0), "J": (0.9, 6.4, 0.0), "D": (-0.35, 7.4, 0.0)}
POSTE = (-3.95, 15.0, 7.2)                # transformador do poste (componente da E6)
CEN_V = (0.3, 15.0, 0.0)                  # vilão no centro
CEN_K = {"H": (-1.3, 9.0, 0.0), "J": (1.5, 9.2, 0.0), "D": (0.1, 8.4, 0.0)}


def fx(est, f):
    est.setdefault("fx", []).append(f); return est


def chao(est, f):
    est.setdefault("chao", []).append(f); return est


# ======================================================================= planos — abertura e quartos
def A01(tl, d):   # "Tudo começou em uma manhã aparentemente normal...": o bairro de manhã, câmera descendo
    Pc = placa("RUA_alta")
    return dict(placa="RUA_alta", cam=cam(Pc, (0.0, 22.0, 2.0), tl, d, 1.0, 1.35, yf=0.5, curva=suave), atores=[], passaros=tl)


def _acordar(Pc_nome, P, rosto_fim, tl, d, extra=None):
    Pc = placa(Pc_nome)
    trj = tr(P, Pc, CAMA_FRENTE, "frente", 1, "sonolento")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: espreguicar(P, v, t, tl_ + 0.2), ease=0.1)
    trj.rosto(0.0, "sonolento", None, {"abertura": 0.5, "boca": "o"}).rosto(min(d * 0.7, 1.3), rosto_fim)
    est = dict(placa=Pc_nome, cam=cam(Pc, (CAMA_FRENTE[0], CAMA_FRENTE[1], 1.0), tl, d, 1.5, 1.75), atores=[ator(trj, tl)])
    if extra:
        est.update(extra)
    return est


def A02(tl, d):   # "Heitor"
    return _acordar("QH_a", HE, "neutro", tl, d, dict(rotulo_ator=("HEITOR", None, (tl - 0.05) / 0.25)))


def A03(tl, d):   # "Jubileu"
    return _acordar("QJ", JU, "alegria", tl, d, dict(rotulo_ator=("JUBILEU", None, (tl - 0.05) / 0.25)))


def A04(tl, d):   # "e Davi"
    return _acordar("QD_a", DA, "neutro", tl, d, dict(rotulo_ator=("DAVI", None, (tl - 0.05) / 0.25)))


def _painel(Pc_nome, P, tl, d, fase, gesto):
    Pc = placa(Pc_nome)
    trj = tr(P, Pc, CAMA_FRENTE, "frente", 1, "sonolento")
    if gesto == "bocejo":
        trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(P, v, t, braco_d=-120, antebraco_d=-110, mao_vista_d="palma", cabeca=-6), ease=0.3)
        trj.rosto(0.0, "sonolento", None, {"boca": "o", "abertura": 0.9})
    elif gesto == "olhos":
        trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(P, v, t, braco_d=-95 - 10 * math.sin(tl_ * 9), antebraco_d=-125, braco_e=95 + 10 * math.sin(tl_ * 9),
                                                                antebraco_e=125, dedos_d=P.G.mao("punho"), dedos_e=P.G.mao("punho")), ease=0.25)
        trj.rosto(0.0, "dormindo")
    else:
        trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: espreguicar(P, v, t, tl_ + 0.6), ease=0.1)
        trj.rosto(0.0, "sonolento")
    trj.rosto(d * 0.75, "neutro")
    return dict(placa=Pc_nome, cam=cam(Pc, (CAMA_FRENTE[0], CAMA_FRENTE[1], 0.95), tl + fase, d + 1.0, 1.55, 1.8, yf=0.5), atores=[ator(trj, tl)],
                janela_roxa=max(0.0, (tl - 1.2) / 0.6))


def A05(tl, d):   # "acordaram sem imaginar que aquele seria": tela dividida, os três acordando (e um brilho roxo lá fora)
    return dict(divisao=[_painel("QH_a", HE, tl, d, 0.0, "bocejo"), _painel("QJ", JU, tl, d, 0.3, "olhos"), _painel("QD_a", DA, tl, d, 0.6, "espreguica")])


def A06(tl, d):   # "o dia mais estranho de suas vidas": crash-zoom na janela; o Heitor olha desconfiado
    Pc = placa("QH_a")
    trj = tr(HE, Pc, CAMA_FRENTE, "tres_quartos", -1, "pensativo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(HE, v, t, cabeca=8 * suave(tl_ / 0.4), braco_d=-60, antebraco_d=-120, mao_vista_d="palma"), ease=0.3)
    trj.rosto(0.0, "pensativo", (-0.6, -0.5)).rosto(1.0, "preocupacao", (-0.7, -0.4))
    k = suave((tl - 0.2) / 0.35)
    alvo = lerp(V([0.15, 0.55, 1.1]), V(JANELA), 0.3 * k)
    return dict(placa="QH_a", cam=cam(Pc, tuple(alvo), tl, d, 1.3, 1.75, curva=saida), atores=[ator(trj, tl)], janela_roxa=1.0)


def H07(tl, d):   # "Heitor foi o primeiro a perceber": vai até o criado-mudo; faíscas pequenas nos dedos
    Pc = placa("QH_b"); ini = V([-0.75, 0.55, 0.0]); fim = V(HB); dv = (fim - ini) / np.linalg.norm(fim - ini)
    trj = tr(HE, Pc, ini, "perfil", 1, "neutro")
    dur = float(np.linalg.norm(fim - ini) / AE.vel(HE, "caminhada"))
    trj.faz(tipo="andar", t0=0.0, dur=min(dur, d - 0.4), vista="perfil", eixo_vet=dv, sentido=1, direcao=1)
    trj.faz(tipo="parar", t0=min(dur, d - 0.4), dur=0.3)
    trj.rosto(0.0, "neutro").rosto(d - 0.5, "pensativo", (0.2, 0.5))
    est = dict(placa="QH_b", cam=cam(Pc, lambda s: trj.estado(s)["pos"] + [0, 0, 1.0], tl, d, 1.0, 1.1, atraso=0.3), atores=[ator(trj, tl)])
    return fx(est, lambda cv, X: X.arcos_mao(0, "d", 30, tl, 0.35 * suave((tl - d + 0.8) / 0.4)))


def _heitor_mao(Pc, tl, rosto_seq, forca, olhar_mao=True, pos=HB):
    trj = tr(HE, Pc, pos, "tres_quartos", -1, rosto_seq[0][1])
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(HE, v, t, braco_d=-70, antebraco_d=-95, mao_vista_d="palma",
                                                             dedos_d=HE.G.mao("aberta"), cabeca=6), ease=0.3)
    for t0, r, o in rosto_seq:
        trj.rosto(t0, r, o)
    return trj


def H07b(tl, d):  # "que algo estava diferente": olha a mão; os arcos crescem
    Pc = placa("QH_b"); trj = _heitor_mao(Pc, tl, [(0.0, "pensativo", (0.5, 0.6)), (0.6, "surpresa", (0.5, 0.6))], 0.5)
    est = dict(placa="QH_b", cam=cam(Pc, (HB[0], HB[1], 1.05), tl, d, 1.15, 1.35), atores=[ator(trj, tl)])
    return fx(est, lambda cv, X: X.arcos_mao(0, "d", 34, tl, 0.3 + 0.4 * suave(tl / d)))


def H08(tl, d):   # "Ao tocar no celular": a mão vai até o celular no criado-mudo
    Pc = placa("QH_b"); pos = V(HB); a = alvo_rig(Pc, HE, pos, CELULAR, -1)
    trj = tr(HE, Pc, pos, "tres_quartos", -1, "neutro")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: ik(HE, v, t, {"d": (lerp(0.45, a[0], suave(tl_ / 0.7)), lerp(-1.9, a[1], suave(tl_ / 0.7)))}, "apontar"), ease=0.2)
    trj.rosto(0.0, "neutro", (0.6, 0.6))
    return dict(placa="QH_b", cam=cam(Pc, (0.06, 1.3, 0.8), tl, d, 1.0, 1.15), atores=[ator(trj, tl)])


def H09(tl, d):   # "uma descarga elétrica saiu de suas mãos": o raio, o susto (pulo)
    Pc = placa("QH_b"); pos = V(HB); a = alvo_rig(Pc, HE, pos, CELULAR, -1); te = wl("H09", "descarga")
    trj = tr(HE, Pc, pos, "tres_quartos", -1, "neutro")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: ik(HE, v, t, {"d": (a[0] - 0.25 * suave((tl_ - te - 0.15) / 0.2), a[1] - 0.2 * suave((tl_ - te - 0.15) / 0.2))}, "aberta"), ease=0.05)
    trj.faz(tipo="pulo", t0=te + 0.12, dur=0.42, altura=0.22, bracos=30)
    trj.rosto(0.0, "neutro").rosto(te + 0.1, "medo")
    est = dict(placa="QH_b", cam=cam(Pc, (0.06, 1.3, 0.85), tl, d, 1.1, 1.3), atores=[ator(trj, tl)], tremida=(te, te + 0.4),
               luz_raio=max(0.0, 1 - abs(tl - te - 0.2) / 0.35))
    return fx(est, lambda cv, X: X.raio_mao_ponto(0, "d", CELULAR, tl, 1.0 if te <= tl < te + 0.55 else 0.0, larg=12))


def H09b(tl, d):  # "de suas mãos": close na mão estalando
    Pc = placa("QH_b"); trj = _heitor_mao(Pc, tl, [(0.0, "medo", (0.5, 0.6))], 1.0)
    est = dict(placa="QH_b", cam=cam(Pc, (HB[0], HB[1], 0.95), tl, d, 1.5, 1.7), atores=[ator(trj, tl)])
    return fx(est, lambda cv, X: X.arcos_mao(0, "d", 34, tl, 1.0, n=5))


def H10(tl, d):   # "e apagou toda a energia da casa": a luz do quarto pisca e apaga
    Pc = placa("QH_a"); trj = tr(HE, Pc, (0.0, 0.75, 0.0), "frente", 1, "surpresa")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(HE, v, t, braco_d=40, antebraco_d=20, braco_e=-40, antebraco_e=-20, cabeca=-10 * suave(tl_ / 0.4)), ease=0.3)
    trj.rosto(0.0, "surpresa", (0.0, -0.8)).rosto(1.2, "medo", (0.3, 0.0))
    k = suave((tl - 0.25) / 0.9)
    est = dict(placa="QH_a", cam=cam(Pc, (0.0, 0.75, 1.0), tl, d, 1.25, 1.05, curva=saida), atores=[ator(trj, tl)], hora="apagando", apaga=k)
    return fx(est, lambda cv, X: X.arcos_mao(0, "d", 26, tl, 0.6))


def H11(tl, d):   # "Ele tentou novamente...": no escuro, levanta a mão devagar e se concentra
    Pc = placa("QH_b"); pos = V(HB); k = suave(tl / d)
    trj = tr(HE, Pc, pos, "frente", 1, "pensativo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(HE, v, t, braco_d=-40 - 60 * suave(tl_ / 1.2), antebraco_d=-60 - 40 * suave(tl_ / 1.2), mao_vista_d="palma",
                                                             dedos_d=HE.G.mao("aberta")), ease=0.3)
    trj.rosto(0.0, "pensativo", (0.4, 0.4)).rosto(1.1, "bravo", (0.4, 0.4))
    est = dict(placa="QH_b", cam=cam(Pc, (HB[0], HB[1], 1.0), tl, d, 1.0, 1.3, curva=suave), atores=[ator(trj, tl)], hora="apagado")
    return fx(est, lambda cv, X: X.arcos_mao(0, "d", 20 + 20 * k, tl, 0.2 + 0.5 * k, n=2 + int(3 * k)))


def H12(tl, d):   # "e descobriu que conseguia controlar a eletricidade": arcos entre as mãos, bola de raio, sorriso
    Pc = placa("QH_a"); trj = tr(HE, Pc, (0.0, 0.75, 0.0), "frente", 1, "surpresa")
    te = wl("H12", "eletricidade")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: ik(HE, v, t, {"d": (-0.32 - 0.06 * math.sin(tl_ * 4), -2.05), "e": (0.32 + 0.06 * math.sin(tl_ * 4), -2.05)}, "aberta"), ease=0.3)
    trj.rosto(0.0, "surpresa", (0.0, 0.5)).rosto(1.0, "alegria")
    est = dict(placa="QH_a", cam=cam(Pc, (0.0, 0.75, 0.95), tl, d, 1.45, 1.9), atores=[ator(trj, tl)], hora="apagado", luz_raio=0.6,
               rotulo_tela=("30.000 °C", "A TEMPERATURA DE UM RAIO", 0.62, 0.22, (tl - te) / 0.3))
    return fx(est, lambda cv, X: X.raio_entre_maos(0, tl, 1.0))


# ----------------------------------------------------------------------- Jubileu
def J13(tl, d):   # "Enquanto isso, Jubileu levantou da cama": sentado na beira da cama, levanta
    Pc = placa("QJ"); pos = V([0.3, 0.6, 0.0]); tl0 = wl("J13", "levantou")
    trj = tr(JU, Pc, pos, "perfil", -1, "sonolento", base=lambda v, t: sentado_cama(JU, "perfil", t))
    trj.faz(tipo="funcao", t0=tl0, fn=lambda v, t, tl_: AE.parado(JU, v, t), ease=0.45)
    trj.rosto(0.0, "sonolento").rosto(tl0 + 0.4, "neutro")
    return dict(placa="QJ", cam=cam(Pc, (0.2, 0.6, 0.85), tl, d, 1.35, 1.6), atores=[ator(trj, tl)])


def J14(tl, d):   # "e percebeu que o chão estava tremendo": o quarto treme; ele se equilibra
    Pc = placa("QJ"); trj = tr(JU, Pc, (0.0, 0.5, 0.0), "frente", 1, "surpresa")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(pose(JU, v, t, braco_d=70 + 12 * math.sin(tl_ * 13), antebraco_d=20, braco_e=-70 - 12 * math.sin(tl_ * 11),
                                                                  antebraco_e=-20, tremer=1.0), tronco=6 * math.sin(tl_ * 9)), ease=0.2)
    trj.rosto(0.0, "surpresa", (0.0, 0.8)).rosto(0.9, "medo", (0.0, 0.8))
    return dict(placa="QJ", cam=cam(Pc, (0.0, 0.5, 0.75), tl, d, 1.4, 1.7), atores=[ator(trj, tl)], tremida=(0.0, d), tremida_forca=0.6)


def J15(tl, d):   # "Ao estender as mãos": no quintal, estende os braços para a frente
    Pc = placa("QUI_a"); trj = tr(JU, Pc, QUI_J, "frente", 1, "pensativo")
    trj.faz(tipo="funcao", t0=0.15, fn=lambda v, t, tl_: pose(JU, v, t, braco_d=-38 * suave(tl_ / 0.5) + 20, antebraco_d=-12, braco_e=38 * suave(tl_ / 0.5) - 20,
                                                              antebraco_e=12, mao_vista_d="palma", mao_vista_e="palma"), ease=0.3)
    trj.rosto(0.0, "pensativo", (0.0, 0.5)).rosto(0.7, "bravo", (0.0, 0.6))
    return dict(placa="QUI_a", cam=cam(Pc, (0.0, -2.6, 0.95), tl, d, 1.35, 1.6), atores=[ator(trj, tl)])


ROCHAS = [((-1.1, -1.7), 0.7, 0.0), ((1.2, -1.5), 0.85, 0.15), ((-0.3, -0.6), 1.2, 0.3), ((2.0, -0.4), 0.7, 0.45), ((-2.0, -0.5), 0.8, 0.25)]


def _rochas(cv, X, tl, t0, k_max=1.0, flutuar=0.0):
    for i, ((x, y), h, atraso) in enumerate(ROCHAS):
        k = saida((tl - t0 - atraso) / 0.45) * k_max
        if k <= 0:
            continue
        z = flutuar * (0.3 + 0.2 * math.sin(tl * 3 + i))
        b = X.tela((x, y, z)); top = X.tela((x, y, z + h * k))
        hp = b[1] - top[1]; X.pedra(b[0], b[1], hp * 1.15, hp, semente=20 + i)
        X.poeira(b[0], b[1], hp * 1.1, tl, max(0.0, 1 - (tl - t0 - atraso) / 1.2))


def J16(tl, d):   # "enormes pedras começaram a sair da terra"
    Pc = placa("QUI_a"); te = wl("J16", "pedras")
    trj = tr(JU, Pc, QUI_J, "frente", 1, "bravo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(JU, v, t, braco_d=38 + 25 * suave((tl_ - te) / 0.3), antebraco_d=-12, braco_e=-38 - 25 * suave((tl_ - te) / 0.3),
                                                             antebraco_e=12, mao_vista_d="palma", mao_vista_e="palma", tronco=-4), ease=0.1)
    trj.rosto(0.0, "bravo").rosto(te + 0.5, "surpresa")
    est = dict(placa="QUI_a", cam=cam(Pc, (0.0, -1.8, 0.9), tl, d, 1.3, 1.15, curva=saida), atores=[ator(trj, tl)], tremida=(te, te + 0.9),
               rotulo_tela=("2.700 kg", "1 m³ DE ROCHA", 0.64, 0.26, (tl - te - 0.7) / 0.3))
    chao(est, lambda cv, X: _rochas(cv, X, tl, te))
    return fx(est, lambda cv, X: (setattr(X, "so_poeira", True), _rochas(cv, X, tl, te)))


def J17(tl, d):   # "Ele descobriu que podia controlar o solo": as pedras flutuam no ritmo das mãos; sorriso
    Pc = placa("QUI_a"); trj = tr(JU, Pc, QUI_J, "frente", 1, "surpresa")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(JU, v, t, braco_d=40 + 40 * math.sin(tl_ * 3.4), antebraco_d=-25, braco_e=-40 - 40 * math.sin(tl_ * 3.4 + 0.6),
                                                             antebraco_e=25, mao_vista_d="palma", mao_vista_e="palma"), ease=0.3)
    trj.rosto(0.0, "surpresa").rosto(0.7, "alegria")
    est = dict(placa="QUI_a", cam=cam(Pc, (0.2, -1.8, 1.0), tl, d, 1.2, 1.45), atores=[ator(trj, tl)])
    chao(est, lambda cv, X: _rochas(cv, X, tl + 3, 0.0, 1.0, flutuar=suave(tl / 0.8)))
    return fx(est, lambda cv, X: (setattr(X, "so_poeira", True), _rochas(cv, X, tl + 3, 0.0, 1.0, flutuar=suave(tl / 0.8))))


def J18(tl, d):   # "criar montanhas": vista alta, um morro de pedra subindo
    Pc = placa("QUI_b"); trj = tr(JU, Pc, (-1.3, -3.2, 0.0), "tres_quartos", 1, "alegria")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(JU, v, t, braco_d=100 + 50 * suave(tl_ / 0.6), antebraco_d=20, braco_e=-100 - 50 * suave(tl_ / 0.6), antebraco_e=-20,
                                                             dedos_d=JU.G.mao("punho"), dedos_e=JU.G.mao("punho")), ease=0.2)
    est = dict(placa="QUI_b", cam=cam(Pc, (-0.2, -2.2, 0.9), tl, d, 1.6, 1.8), atores=[ator(trj, tl)], tremida=(0.0, d), tremida_forca=0.5)

    def morro(cv, X):
        k = saida(tl / (d * 0.9)); b = X.tela((0.2, -1.6, 0.0)); top = X.tela((0.2, -1.6, 1.6 * k))
        hp = b[1] - top[1]
        for j, (dx, s) in enumerate(((-0.55, 0.7), (0.5, 0.75), (0.0, 1.0))):
            X.pedra(b[0] + dx * hp, b[1], hp * 1.6 * s, hp * s, semente=60 + j)
        X.poeira(b[0], b[1], hp * 0.9, tl, 0.6)
    chao(est, morro)
    return fx(est, lambda cv, X: (setattr(X, "so_poeira", True), morro(cv, X)))


def J19(tl, d):   # "e até abrir crateras": o chão afunda; ele pula para trás
    Pc = placa("QUI_b"); te = wl("J19", "crateras")
    trj = tr(JU, Pc, (-1.3, -3.2, 0.0), "tres_quartos", 1, "alegria")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(JU, v, t, braco_d=-60, antebraco_d=-20, braco_e=60, antebraco_e=20, mao_vista_d="palma"), ease=0.2)
    trj.faz(tipo="pulo", t0=te + 0.05, dur=0.45, altura=0.3, bracos=60)
    trj.rosto(0.0, "bravo").rosto(te + 0.05, "medo").rosto(te + 0.8, "alegria")
    est = dict(placa="QUI_b", cam=cam(Pc, (-0.3, -2.2, 0.4), tl, d, 1.8, 1.55, curva=saida), atores=[ator(trj, tl)], tremida=(te, te + 0.7))
    chao(est, lambda cv, X: X.cratera((0.6, -0.8, 0.0), 1.0, saida((tl - te) / 0.5)))
    chao(est, lambda cv, X: X.rachaduras((0.6, -0.8, 0.0), 1.9, suave((tl - te + 0.3) / 0.5), 9))
    return fx(est, lambda cv, X: X.detritos_mundo((0.6, -0.8, 0.0), tl, te, 5))


# ----------------------------------------------------------------------- Davi
def D20(tl, d):   # "Mas Davi teve a descoberta mais impressionante": sentado na beira da cama, bocejando
    Pc = placa("QD_a"); pos = V([0.3, 0.55, 0.0])
    trj = tr(DA, Pc, pos, "perfil", -1, "sonolento", base=lambda v, t: sentado_cama(DA, "perfil", t))
    trj.faz(tipo="funcao", t0=0.4, fn=lambda v, t, tl_: dict(sentado_cama(DA, "perfil", t), braco_d=-140 * math.sin(math.pi * min(1, tl_ / 1.6)), antebraco_d=-20,
                                                             cabeca=-10 * math.sin(math.pi * min(1, tl_ / 1.6))), ease=0.2)
    trj.rosto(0.0, "sonolento", None, {"boca": "o", "abertura": 0.8}).rosto(1.8, "neutro")
    return dict(placa="QD_a", cam=cam(Pc, (0.3, 0.55, 0.85), tl, d, 1.3, 1.7, curva=suave), atores=[ator(trj, tl)], rotulo_ator=("DAVI", None, (tl - 0.3) / 0.3))


def D21(tl, d):   # "Ao tentar sair da cama,": levanta
    Pc = placa("QD_a"); pos = V([0.3, 0.55, 0.0])
    trj = tr(DA, Pc, pos, "perfil", -1, "neutro", base=lambda v, t: sentado_cama(DA, "perfil", t))
    trj.faz(tipo="funcao", t0=0.15, fn=lambda v, t, tl_: AE.parado(DA, v, t), ease=0.5)
    return dict(placa="QD_a", cam=cam(Pc, (0.3, 0.55, 0.8), tl, d, 1.55, 1.75), atores=[ator(trj, tl)])


def _davi_sobe(tl, t0, h_max, vel=0.35):
    return min(h_max, max(0.0, (tl - t0) * vel) ** 1.0)


def D22(tl, d):   # "seus pés simplesmente deixaram o chão": câmera baixa, os pés saem do chão (a sombra fica)
    Pc = placa("QD_b"); pos = V([0.1, 0.4, 0.0]); te = wl("D22", "deixaram")
    trj = tr(DA, Pc, pos, "frente", 1, "neutro")
    trj.faz(tipo="funcao", t0=te - 0.3, fn=lambda v, t, tl_: dict(voo("pairar", v, t), braco_d=30, braco_e=-30), ease=0.6)
    trj.rosto(0.0, "neutro", (0.0, 0.8)).rosto(te + 0.2, "surpresa", (0.0, 0.9))
    st = ator(trj, tl); st["pos"] = st["pos"] + [0, 0, _davi_sobe(tl, te - 0.1, 0.5, 0.45)]
    return dict(placa="QD_b", cam=cam(Pc, (0.1, 0.4, 0.55), tl, d, 1.3, 1.5), atores=[st])


def D23(tl, d):   # "Ele estava voando!": sobe até o teto, bate a cabeça, e ri
    Pc = placa("QD_b"); pos = V([0.1, 0.4, 0.0]); tb = 0.8
    trj = tr(DA, Pc, pos, "frente", 1, "surpresa")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(voo("pairar", v, t), braco_d=40 + 30 * suave((tl_ - tb) / 0.2), braco_e=-40 - 30 * suave((tl_ - tb) / 0.2)), ease=0.2)
    trj.rosto(0.0, "surpresa").rosto(tb + 0.05, "dormindo").rosto(tb + 0.3, "alegria")
    h = 0.5 + 0.6 * suave(tl / tb) - 0.08 * max(0.0, math.sin(math.pi * min(1, max(0, tl - tb) / 0.3)))
    st = ator(trj, tl); st["pos"] = st["pos"] + [0, 0, h]
    return dict(placa="QD_b", cam=cam(Pc, (0.1, 0.4, 1.3), tl, d, 1.35, 1.6), atores=[st], tremida=(tb, tb + 0.25), estrelas=(tb, tl))


# ----------------------------------------------------------------------- os três na rua
def R24(tl, d):   # "Em poucos minutos, os três perceberam": Heitor e Jubileu chegam correndo; Davi pousa
    Pc = placa("RUA_a")
    h = tr(HE, Pc, (-3.6, 6.0, 0.0), "perfil", 1, "alegria"); dh = (V(RUA["H"]) - V([-3.6, 6.0, 0])); Lh = float(np.linalg.norm(dh))
    h.faz(tipo="correr", t0=0.0, dur=Lh / AE.vel(HE, "corrida"), vista="perfil", eixo_vet=dh / Lh, sentido=1, direcao=1)
    h.faz(tipo="virar", t0=Lh / AE.vel(HE, "corrida"), vistas=["tres_quartos", "frente"], direcao=1)
    j = tr(JU, Pc, (3.0, 6.4, 0.0), "perfil", -1, "alegria"); dj = (V(RUA["J"]) - V([3.0, 6.4, 0])); Lj = float(np.linalg.norm(dj))
    j.faz(tipo="correr", t0=0.15, dur=Lj / AE.vel(JU, "corrida"), vista="perfil", eixo_vet=dj / Lj, sentido=1, direcao=-1)
    j.faz(tipo="virar", t0=0.15 + Lj / AE.vel(JU, "corrida"), vistas=["tres_quartos", "frente"], direcao=-1)
    dv = tr(DA, Pc, RUA["D"], "frente", 1, "alegria")
    dv.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: voo("pairar", v, t) if tl_ < 1.2 else AE.parado(DA, v, t), ease=0.3)
    sd = ator(dv, tl); sd["pos"] = sd["pos"] + [0, 0, 2.2 * (1 - saida(tl / 1.2))]
    return dict(placa="RUA_a", cam=cam(Pc, (-0.3, 6.6, 1.0), tl, d, 1.25, 1.45), atores=[ator(h, tl), ator(j, tl), sd],
                poeira_pouso=(1.2, tl))


def _tres_rua(Pc, tl, rostos=("alegria", "alegria", "alegria"), extra=None):
    out = []
    for (P, k), r in zip(((HE, "H"), (JU, "J"), (DA, "D")), rostos):
        trj = tr(P, Pc, RUA[k], "frente", 1, r)
        fn = (extra or {}).get(k)
        if fn:
            trj.faz(tipo="funcao", t0=0.0, fn=fn, ease=0.25)
        out.append(trj)
    return out


def R24b(tl, d):  # "que haviam ganhado superpoderes": os três comemoram (pulo com os punhos)
    Pc = placa("RUA_a"); trs = _tres_rua(Pc, tl)
    for i, t0 in enumerate((0.1, 0.25, 0.4)):
        trs[i].faz(tipo="pulo", t0=t0, dur=0.5, altura=0.35, punhos=True)
    est = dict(placa="RUA_a", cam=cam(Pc, (-0.3, 6.6, 1.0), tl, d, 1.55, 1.75), atores=[ator(x, tl) for x in trs],
               rotulo_tela=("3", "SUPERPODERES", 0.5, 0.16, (tl - 0.5) / 0.3))
    return est


def R25(tl, d):   # "Heitor controlava a eletricidade": câmera baixa, mãos estalando
    Pc = placa("RUA_a"); trj = tr(HE, Pc, RUA["H"], "frente", 1, "convencido")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(HE, v, t, braco_d=-55, antebraco_d=-80, braco_e=55, antebraco_e=80, mao_vista_d="palma", mao_vista_e="palma",
                                                             dedos_d=HE.G.mao("aberta"), dedos_e=HE.G.mao("aberta")), ease=0.25)
    est = dict(placa="RUA_a", cam=cam(Pc, (RUA["H"][0], RUA["H"][1], 1.0), tl, d, 2.0, 2.35), atores=[ator(trj, tl)], luz_raio=0.4)
    return fx(est, lambda cv, X: (X.arcos_mao(0, "d", 45, tl, 1.0), X.arcos_mao(0, "e", 45, tl + 0.3, 1.0)))


def R26(tl, d):   # "Jubileu dominava a terra": pisa forte, uma pedra salta do chão
    Pc = placa("RUA_a"); te = 0.35
    trj = tr(JU, Pc, RUA["J"], "frente", 1, "bravo")
    trj.faz(tipo="pulo", t0=0.0, dur=0.35, altura=0.25, bracos=40)
    trj.faz(tipo="funcao", t0=0.35, fn=lambda v, t, tl_: pose(JU, v, t, braco_d=110, antebraco_d=30, braco_e=-110, antebraco_e=-30, dedos_d=JU.G.mao("punho"),
                                                              dedos_e=JU.G.mao("punho"), raiz=[0.0, 0.1]), ease=0.1)
    trj.rosto(0.0, "bravo").rosto(0.6, "convencido")
    est = dict(placa="RUA_a", cam=cam(Pc, (RUA["J"][0], RUA["J"][1], 0.8), tl, d, 2.0, 2.3), atores=[ator(trj, tl)], tremida=(te, te + 0.5))
    chao(est, lambda cv, X: X.rachaduras((RUA["J"][0], RUA["J"][1] - 0.3, 0.0), 1.4, suave((tl - te) / 0.3), 3))

    def pedra_salta(cv, X):
        k = saida((tl - te) / 0.35); b = X.tela((RUA["J"][0] + 0.9, RUA["J"][1] - 0.6, 0.0)); top = X.tela((RUA["J"][0] + 0.9, RUA["J"][1] - 0.6, 0.9 * k))
        if k > 0:
            hp = b[1] - top[1]; X.pedra(b[0], b[1], hp * 1.0, hp, semente=71); X.poeira(b[0], b[1], hp, tl, 1 - k * 0.5)
    return fx(est, pedra_salta)


def R27(tl, d):   # "E Davi podia voar!": passa voando pela câmera (cruzeiro)
    Pc = placa("RUA_a"); ini = V([-4.5, 7.5, 2.4]); fim = V([4.5, 6.0, 3.2])
    k = suave(tl / d); posv = lerp(ini, fim, k)
    trj = tr(DA, Pc, posv, "perfil", 1, "alegria")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: voo("cruzeiro", v, t), ease=0.01)
    st = ator(trj, tl); st["incl"] = VOO_INCL["cruzeiro"]
    est = dict(placa="RUA_a", cam=cam(Pc, lambda s: lerp(ini, fim, suave(s / d)), tl, d, 1.5, 1.6, yf=0.42, atraso=0.25), atores=[st])
    return fx(est, lambda cv, X: X.vento_ator(0, tl, (-1, 0.15)))


def R28(tl, d):   # "Animados, decidiram testar suas habilidades": fim de tarde; batem as mãos (high five) e saem
    Pc = placa("RUA_c"); trs = _tres_rua(Pc, tl, ("alegria", "alegria", "alegria"), {
        "H": lambda v, t, tl_: pose(HE, v, t, braco_e=-150 * math.sin(math.pi * min(1, tl_ / 1.0)), antebraco_e=-15, dedos_e=HE.G.mao("aberta")),
        "J": lambda v, t, tl_: pose(JU, v, t, braco_d=150 * math.sin(math.pi * min(1, tl_ / 1.0)), antebraco_d=15, dedos_d=JU.G.mao("aberta")),
        "D": lambda v, t, tl_: pose(DA, v, t, braco_d=150 * math.sin(math.pi * min(1, tl_ / 1.0)), antebraco_d=15, braco_e=-150 * math.sin(math.pi * min(1, tl_ / 1.0)), antebraco_e=-15,
                                    dedos_d=DA.G.mao("aberta"), dedos_e=DA.G.mao("aberta"))})
    for i, x in enumerate(trs):
        x.faz(tipo="pulo", t0=1.3 + 0.1 * i, dur=0.45, altura=0.25, bracos=50)
    return dict(placa="RUA_c", cam=cam(Pc, (-0.3, 6.6, 1.0), tl, d, 1.35, 1.6), atores=[ator(x, tl) for x in trs], palmas=(0.5, tl))


def R29(tl, d):   # "Mas Heitor acabou provocando um apagão": o raio acerta o transformador do poste
    Pc = placa("RUA_c"); te = wl("R29", "provocando")
    trj = tr(HE, Pc, RUA["H"], "tres_quartos", -1, "alegria")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(HE, v, t, braco_d=-120 - 30 * suave((tl_ - te + 0.3) / 0.3), antebraco_d=-10, dedos_d=HE.G.mao("aberta"),
                                                             mao_vista_d="palma", tronco=-6), ease=0.2)
    trj.rosto(0.0, "alegria").rosto(te + 0.5, "medo", (-0.5, -0.8))
    est = dict(placa="RUA_c", cam=cam(Pc, (-2.4, 8.5, 2.8), tl, d, 1.15, 1.3), atores=[ator(trj, tl)], tremida=(te + 0.2, te + 0.6), luz_raio=max(0, 1 - abs(tl - te) / 0.6))
    fx(est, lambda cv, X: X.raio_mao_ponto(0, "d", POSTE, tl, 1.0 if te <= tl < te + 0.6 else 0.0, larg=14))
    return fx(est, lambda cv, X: X.faiscas_mundo(POSTE, tl, 1.0 if tl > te + 0.1 else 0.0, 40))


def R29b(tl, d):  # "no bairro inteiro": vista alta, todas as luzes apagam
    Pc = placa("RUA_calta"); k = suave((tl - 0.2) / 0.9)
    est = dict(placa="RUA_calta", cam=cam(Pc, (0.0, 22.0, 2.0), tl, d, 1.05, 0.95, curva=saida), atores=[], hora="apagando", apaga=k, cena_anima=True,
               rotulo_tela=("1 BILHÃO", "DE JOULES EM UM RAIO", 0.5, 0.24, (tl - 0.5) / 0.3))
    return fx(est, lambda cv, X: X.faiscas_mundo(POSTE, tl + 2, max(0.0, 1 - tl / 1.0), 30))


def Q30(tl, d):   # "Jubileu abriu um buraco gigantesco no quintal": recuo revelando a cratera enorme; ele sem graça
    Pc = placa("QUI_b"); trj = tr(JU, Pc, (-1.6, -3.6, 0.0), "frente", 1, "preocupacao")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(JU, v, t, braco_d=-120, antebraco_d=-120, mao_vista_d="palma", cabeca=-6 + 4 * math.sin(tl_ * 2)), ease=0.3)
    trj.rosto(0.0, "preocupacao").rosto(1.0, "convencido", None, {"sorriso": 0.2})
    est = dict(placa="QUI_b", cam=cam(Pc, (-1.0, -2.6, 0.6), tl, d, 1.9, 1.2, curva=saida), atores=[ator(trj, tl)],
               rotulo_tela=("6 m", "DE DIÂMETRO", 0.66, 0.30, (tl - 0.7) / 0.3))
    chao(est, lambda cv, X: X.cratera((0.7, 0.6, 0.0), 2.4, 1.0))
    return est


def R31(tl, d):   # "E Davi subiu tão alto": decola da rua; a câmera inclina para cima seguindo
    Pc = placa("RUA_c"); te = 0.25
    trj = tr(DA, Pc, RUA["D"], "frente", 1, "alegria")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: voo("impulso", v, t), ease=0.15)
    trj.rosto(0.0, "alegria").rosto(1.0, "surpresa")
    h = max(0.0, tl - te) ** 1.6 * 4.0
    st = ator(trj, tl); st["pos"] = st["pos"] + [0, 0, h]
    est = dict(placa="RUA_c", cam=cam(Pc, lambda s: V(RUA["D"]) + [0, 0, 1.0 + max(0.0, s - te) ** 1.6 * 4.0 * 0.85], tl, d, 1.3, 1.1, yf=0.4, atraso=0.15),
               atores=[st], contador_altura=min(12, h))
    chao(est, lambda cv, X: X.anel((RUA["D"][0], RUA["D"][1], 0.0), 1.2, (tl - te) / 0.6))
    return fx(est, lambda cv, X: X.vento_ator(0, tl, (0, 1)))


def R32(tl, d):   # "que precisou ser resgatado pelos próprios amigos": pilar de pedra leva o Heitor até o Davi
    Pc = placa("RUA_calta"); base = V([0.0, 14.0, 0.0]); topo_max = 11.0
    kp = saida((tl - 0.3) / 1.4); hp = topo_max * kp
    dv = tr(DA, Pc, (0.25, 14.0, 0.0), "frente", 1, "medo")
    dv.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(voo("pairar", v, t), braco_d=80 + 25 * math.sin(tl_ * 12), antebraco_d=30, braco_e=-80 - 25 * math.sin(tl_ * 11), antebraco_e=-30), ease=0.2)
    agarra = 1.9
    if tl > agarra:
        dv.faz(tipo="funcao", t0=agarra, fn=lambda v, t, tl_: dict(voo("pairar", v, t), braco_d=-25, antebraco_d=-10), ease=0.2)
    dv.rosto(0.0, "medo").rosto(agarra + 0.2, "alegria")
    sd = ator(dv, tl); sd["pos"] = sd["pos"] + [0, 0, 12.2 + 0.15 * math.sin(tl * 3)]
    he = tr(HE, Pc, base, "frente", 1, "bravo")
    he.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(HE, v, t, braco_e=-160, antebraco_e=-10, dedos_e=HE.G.mao("aberta")), ease=0.4)
    he.rosto(0.0, "bravo", (0.0, -1.0)).rosto(agarra + 0.2, "alegria")
    sh = ator(he, tl); sh["pos"] = sh["pos"] + [0, 0, hp]
    ju = tr(JU, Pc, (-1.4, 12.5, 0.0), "frente", 1, "bravo")
    ju.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: bracos_cima(JU, v, t, 155, 15), ease=0.25)
    est = dict(placa="RUA_calta", cam=cam(Pc, lambda s: V([0.0, 14.0, 1.0 + 10.0 * saida((s - 0.3) / 1.4)]), tl, d, 1.6, 1.85, yf=0.6, atraso=0.2),
               atores=[ator(ju, tl), sh, sd], rotulo_tela=("12 m", "≈ UM PRÉDIO DE 4 ANDARES", 0.66, 0.2, (tl - 1.0) / 0.3))

    def pilar(cv, X):
        if hp <= 0.05:
            return
        b = X.tela(tuple(base)); t_ = X.tela((base[0], base[1], hp)); larg = (b[1] - t_[1]) / max(hp, 0.1) * 1.0
        for i in range(int(hp / 0.9) + 1):
            z0 = i * 0.9; z1 = min(hp, z0 + 0.95)
            p0 = X.tela((base[0], base[1], z0)); p1 = X.tela((base[0], base[1], z1))
            X.pedra(p0[0] + (6 if i % 2 else -6), p0[1], larg * 1.05, p0[1] - p1[1] + 6, semente=90 + i)

    chao(est, pilar)
    return est


# ----------------------------------------------------------------------- a mensagem e a explosão
def _celulares(trs, tl, vib):
    out = []
    for trj in trs:
        P = trj.P
        trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_, P=P: ik(P, v, t, {"d": (-0.15, -2.2), "e": (0.2, -2.25)}, "segurar"), ease=0.4)
        out.append(ator(trj, tl, item=("celular", "d"), vibra=vib))
    return out


def M33(tl, d):   # "Até que, de repente,": os três param; o celular vibra no bolso
    Pc = placa("RUA_c"); trs = _tres_rua(Pc, tl, ("neutro", "neutro", "neutro"))
    te = wl("M33", "repente")
    for x in trs:
        x.rosto(0.0, "neutro").rosto(te, "surpresa", (0.0, 0.8))
    est = dict(placa="RUA_c", cam=cam(Pc, (-0.3, 6.6, 1.0), tl, d, 1.4, 1.75, curva=saida), atores=[ator(x, tl) for x in trs], zzz=(te, tl))
    return est


def M33b(tl, d):  # "todos os celulares começaram a receber a mesma mensagem": os três olhando a tela roxa
    Pc = placa("RUA_c"); trs = _tres_rua(Pc, tl, ("surpresa", "surpresa", "surpresa"))
    for x in trs:
        x.rosto(0.0, "surpresa", (0.0, 0.7)).rosto(1.4, "preocupacao", (0.0, 0.7))
    return dict(placa="RUA_c", cam=cam(Pc, (-0.3, 6.6, 1.05), tl, d, 1.6, 1.95), atores=_celulares(trs, tl, max(0.0, 1 - tl / 1.2)))


def M34(tl, d):   # "VOCÊS FORAM ESCOLHIDOS. MAS NÃO SÃO OS ÚNICOS."
    t2 = wl("M34", "mas")
    k = min(1.0, tl / max(0.1, t2 - 0.1)) * 0.55 + 0.45 * min(1.0, max(0.0, (tl - t2) / 0.9))
    return dict(insert=lambda t: G5.insert_mensagem(t, k, ["VOCÊS FORAM", "ESCOLHIDOS.", "MAS NÃO SÃO", "OS ÚNICOS."], tl), sem_legenda=True)


def M35(tl, d):   # "Antes que pudessem entender,": se olham, confusos
    Pc = placa("RUA_c"); trs = _tres_rua(Pc, tl, ("preocupacao", "pensativo", "preocupacao"))
    trs[0].faz(tipo="virar", t0=0.1, vistas=["tres_quartos"], direcao=1)
    trs[2].faz(tipo="virar", t0=0.2, vistas=["tres_quartos"], direcao=-1)
    return dict(placa="RUA_c", cam=cam(Pc, (-0.3, 6.6, 1.1), tl, d, 1.75, 1.95), atores=[ator(x, tl) for x in trs])


def M36(tl, d):   # "uma enorme explosão": de costas, os três; a explosão ao longe, por cima dos telhados
    Pc = placa("RUA_c"); te = wl("M36", "explosão")
    out = []
    for P, k in ((HE, "H"), (JU, "J"), (DA, "D")):
        trj = tr(P, Pc, RUA[k], "costas", 1, None)
        trj.faz(tipo="pulo", t0=te + 0.05, dur=0.35, altura=0.12, bracos=70)
        out.append(ator(trj, tl))
    est = dict(placa="RUA_c", cam=cam(Pc, (-0.3, 9.0, 2.5), tl, d, 1.25, 1.1, curva=saida), atores=out, tremida=(te, te + 0.8), tremida_forca=1.6,
               explosao=(OW * 0.6, OH * 0.22, 230, tl - te + 0.1))
    return est


def M37(tl, d):   # "aconteceu no centro da cidade": a fumaça subindo entre os prédios altos
    Pc = placa("CEN_longe")
    est = dict(placa="CEN_longe", cam=cam(Pc, (2.0, 70.0, 16.0), tl, d, 1.15, 1.4), atores=[], hora="escuro", cena_anima=True)
    return fx(est, lambda cv, X: X.explosao_mundo((6.0, 80.0, 6.0), 16.0, tl + 1.3, t_abs=tl))


def C38(tl, d):   # "Os três correram até o local": correndo de costas para a câmera, rumo à fumaça
    Pc = placa("CEN_a"); out = []
    for P, k, x0, f0 in ((HE, "H", -0.9, 0.0), (JU, "J", 0.9, 0.2), (DA, "D", 0.0, 0.1)):
        trj = tr(P, Pc, (x0, 3.6 + abs(x0) * 0.4, 0.0), "costas", 1, None)
        trj.faz(tipo="correr", t0=0.0, dur=d + 1, vista="costas", eixo="fundo", sentido=1, fase0=f0)
        out.append(ator(trj, tl))
    est = dict(placa="CEN_a", cam=cam(Pc, lambda s: V([0.0, 3.8 + 3.2 * s, 1.1]), tl, d, 1.05, 1.15, atraso=0.3), atores=out, hora="escuro")
    return fx(est, lambda cv, X: X.explosao_mundo((4.0, 60.0, 8.0), 14.0, tl + 4.0, t_abs=tl))


def _vilao_silhueta(Pc, tl, rosto="neutro", vista="frente", direcao=1, fn=None):
    trj = tr(VI, Pc, CEN_V, vista, direcao, rosto)
    if fn:
        trj.faz(tipo="funcao", t0=0.0, fn=fn, ease=0.3)
    return trj


def _criancas_cen(Pc, tl, rostos=("medo", "medo", "medo"), vista="costas", fns=None):
    out = []
    for (P, k), r in zip(((HE, "H"), (JU, "J"), (DA, "D")), rostos):
        trj = tr(P, Pc, CEN_K[k], vista, 1, r)
        if fns and fns.get(k):
            trj.faz(tipo="funcao", t0=0.0, fn=fns[k], ease=0.25)
        out.append(trj)
    return out


def C39(tl, d):   # "e encontraram uma figura misteriosa": a fumaça abre e mostra a silhueta com o núcleo roxo
    Pc = placa("CEN_a"); k = suave(tl / (d * 0.8))
    kids = _criancas_cen(Pc, tl)
    for x in kids:
        x.faz(tipo="parar", t0=0.0, dur=0.3)
    v = ator(_vilao_silhueta(Pc, tl), tl, silhueta=1.0 - 0.6 * k)
    est = dict(placa="CEN_a", cam=cam(Pc, (0.3, 13.0, 1.4), tl, d, 1.35, 1.75, curva=suave), atores=[v] + [ator(x, tl) for x in kids], hora="escuro",
               fumaca_frente=1.0 - k)
    return est


def C40(tl, d):   # "usando uma armadura escura": câmera baixa, sobe das botas ao capacete (tilt)
    Pc = placa("CEN_b"); te = wl("C40", "armadura")
    trj = _vilao_silhueta(Pc, tl, "neutro", fn=lambda v, t, tl_: pose(VI, v, t, braco_d=10, braco_e=-10, dedos_d=VI.G.mao("punho"), dedos_e=VI.G.mao("punho")))
    k = suave(tl / d)
    est = dict(placa="CEN_b", cam=cam(Pc, (CEN_V[0], CEN_V[1], 0.4 + 1.5 * k), tl, d, 2.1, 1.75, curva=suave), atores=[ator(trj, tl)], hora="escuro",
               rotulo_tela=("1,95 m", "DE ARMADURA", 0.7, 0.3, (tl - te - 0.2) / 0.3), brilho_armadura=1.0)
    return est


def C41(tl, d):   # "O desconhecido olhou diretamente para eles e disse:": vira a cabeça; o olhar aperta
    Pc = placa("CEN_b"); tv = wl("C41", "olhou")
    trj = _vilao_silhueta(Pc, tl, "neutro", vista="tres_quartos", direcao=-1)
    trj.faz(tipo="virar", t0=tv + 0.1, vistas=["tres_quartos", "frente"], direcao=1)
    trj.rosto(0.0, "neutro", (-0.8, 0.0)).rosto(tv + 0.25, "bravo", (0.0, 0.2)).rosto(tv + 1.3, "convencido")
    return dict(placa="CEN_b", cam=cam(Pc, (CEN_V[0], CEN_V[1], 1.75), tl, d, 2.0, 2.4), atores=[ator(trj, tl)], hora="escuro", brilho_armadura=1.0)


def C42(tl, d):   # "Finalmente encontrei vocês três!": aponta para eles
    Pc = placa("CEN_b"); te = wl("C42", "três")
    trj = _vilao_silhueta(Pc, tl, "sorriso_mau", fn=lambda v, t, tl_: pose(VI, v, t, braco_d=-80 * suave(tl_ / 0.4), antebraco_d=-10, dedos_d=VI.G.mao("apontar"),
                                                                             mao_vista_d="dorso"))
    trj.rosto(0.0, "sorriso_mau", None, {"abertura": 0.3}).rosto(te, "ameaca")
    return dict(placa="CEN_b", cam=cam(Pc, (CEN_V[0], CEN_V[1], 1.6), tl, d, 1.7, 2.1), atores=[ator(trj, tl)], hora="escuro", brilho_armadura=1.0,
                rotulo_ator=("???", "O DESCONHECIDO", (tl - 0.3) / 0.3))


def C43(tl, d):   # "Heitor preparou uma descarga elétrica.": de frente, câmera baixa, as mãos acendem
    Pc = placa("CEN_b"); pos = (-0.9, 11.2, 0.0)
    trj = tr(HE, Pc, pos, "tres_quartos", 1, "bravo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(HE, v, t, braco_d=-60, antebraco_d=-90, braco_e=40, antebraco_e=60, mao_vista_d="palma", dedos_d=HE.G.mao("aberta"),
                                                             raiz=[0.0, 0.12 * suave(tl_ / 0.3)], tronco=8), ease=0.2)
    est = dict(placa="CEN_b", cam=cam(Pc, (pos[0], pos[1], 0.9), tl, d, 1.9, 2.3), atores=[ator(trj, tl)], hora="escuro", luz_raio=0.7)
    return fx(est, lambda cv, X: (X.arcos_mao(0, "d", 40 + 30 * suave(tl / d), tl, 1.0, n=6), X.arcos_mao(0, "e", 30, tl + 0.4, 0.7)))


def C44(tl, d):   # "Jubileu fez o chão começar a tremer.": pisa; rachaduras correm pela rua
    Pc = placa("CEN_b"); pos = (-0.4, 11.8, 0.0); te = 0.4
    trj = tr(JU, Pc, pos, "tres_quartos", -1, "bravo")
    trj.faz(tipo="pulo", t0=0.05, dur=0.35, altura=0.2, bracos=30)
    trj.faz(tipo="funcao", t0=te, fn=lambda v, t, tl_: pose(JU, v, t, braco_d=-40, antebraco_d=-20, braco_e=40, antebraco_e=20, raiz=[0.0, 0.14], dedos_d=JU.G.mao("punho"),
                                                            dedos_e=JU.G.mao("punho")), ease=0.1)
    est = dict(placa="CEN_b", cam=cam(Pc, (pos[0], pos[1], 0.6), tl, d, 1.8, 2.1), atores=[ator(trj, tl)], hora="escuro", tremida=(te, d), tremida_forca=0.8)
    return chao(est, lambda cv, X: X.rachaduras((pos[0] - 0.3, pos[1] + 1.2, 0.0), 2.4, suave((tl - te) / 0.8), 13))


def C45(tl, d):   # "E Davi começou a levantar voo.": decola; anel de poeira
    Pc = placa("CEN_b"); pos = (-0.1, 10.8, 0.0)
    trj = tr(DA, Pc, pos, "frente", 1, "bravo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: voo("pairar", v, t), ease=0.4)
    st = ator(trj, tl); st["pos"] = st["pos"] + [0, 0, 0.9 * suave(tl / d)]
    est = dict(placa="CEN_b", cam=cam(Pc, (pos[0], pos[1], 1.0 + 0.6 * suave(tl / d)), tl, d, 1.8, 2.05), atores=[st], hora="escuro")
    chao(est, lambda cv, X: X.anel(pos, 1.0, tl / 0.8))
    return fx(est, lambda cv, X: X.vento_ator(0, tl, (0, 1), 0.5))


def C46(tl, d):   # "Mas o homem apenas sorriu": close do sorriso
    Pc = placa("CEN_b"); trj = _vilao_silhueta(Pc, tl, "neutro")
    trj.rosto(0.0, "convencido").rosto(0.5, "sorriso_mau")
    return dict(placa="CEN_b", cam=cam(Pc, (CEN_V[0], CEN_V[1], 1.75), tl, d, 2.6, 2.9), atores=[ator(trj, tl)], hora="escuro", brilho_armadura=1.0)


def C46b(tl, d):  # "e revelou algo assustador:": os três em posição de luta, apreensivos; ele ao fundo
    Pc = placa("CEN_a"); kids = _criancas_cen(Pc, tl, vista="costas")
    v = ator(_vilao_silhueta(Pc, tl, "sorriso_mau"), tl)
    est = dict(placa="CEN_a", cam=cam(Pc, (0.2, 12.0, 1.3), tl, d, 1.6, 1.8), atores=[v] + [ator(x, tl) for x in kids], hora="escuro", brilho_armadura=1.0)
    return fx(est, lambda cv, X: X.arcos_mao(1, "d", 22, tl, 0.7))


def C47(tl, d):   # "Vocês acham que ganharam esses poderes por acaso?": ele anda na direção deles, mão aberta
    Pc = placa("CEN_b"); ini = V(CEN_V); fim = V([CEN_V[0], CEN_V[1] - 1.2, 0.0])
    trj = tr(VI, Pc, ini, "frente", 1, "convencido")
    trj.faz(tipo="andar", t0=0.0, dur=min(d, 1.2 / AE.vel(VI, "caminhada")), vista="frente", eixo_vet=(fim - ini) / 1.2, sentido=1)
    trj.faz(tipo="funcao", t0=min(d, 1.2 / AE.vel(VI, "caminhada")), fn=lambda v, t, tl_: pose(VI, v, t, braco_d=-60, antebraco_d=-60, mao_vista_d="palma", dedos_d=VI.G.mao("aberta")), ease=0.3)
    trj.rosto(0.0, "convencido").rosto(1.2, "sorriso_mau")
    return dict(placa="CEN_b", cam=cam(Pc, lambda s: trj.estado(s)["pos"] + [0, 0, 1.6], tl, d, 1.6, 1.9, atraso=0.3), atores=[ator(trj, tl)], hora="escuro", brilho_armadura=1.0)


def C48(tl, d):   # "Fui eu quem deu esses poderes a vocês!": mão no peito; o núcleo da armadura explode em luz
    Pc = placa("CEN_b"); te = wl("C48", "eu")
    trj = _vilao_silhueta(Pc, tl, "ameaca", fn=lambda v, t, tl_: pose(VI, v, t, braco_d=-50, antebraco_d=-125, mao_vista_d="palma", dedos_d=VI.G.mao("aberta"),
                                                                        braco_e=60, antebraco_e=40))
    trj.rosto(0.0, "ameaca", None, {"abertura": 0.5})
    return dict(placa="CEN_b", cam=cam(Pc, (CEN_V[0], CEN_V[1], 1.6), tl, d, 1.6, 2.2, curva=saida), atores=[ator(trj, tl)], hora="escuro",
                brilho_armadura=1.0 + 2.0 * suave((tl - te) / 0.3), tremida=(te, te + 0.4))


def C48b(tl, d):  # "a vocês": os três com medo
    Pc = placa("CEN_a")
    kids = _criancas_cen(Pc, tl, rostos=("medo", "medo", "medo"), vista="frente")
    return dict(placa="CEN_a", cam=cam(Pc, (0.1, 9.0, 1.0), tl, d, 1.7, 2.0), atores=[ator(x, tl) for x in kids], hora="escuro", inverte=True)


def C49(tl, d):   # "Antes que pudessem reagir,": recuam um passo
    Pc = placa("CEN_a"); kids = _criancas_cen(Pc, tl, rostos=("medo", "medo", "medo"), vista="costas")
    for x in kids:
        x.faz(tipo="andar", t0=0.0, dur=0.6, vista="costas", eixo="fundo", sentido=1, para_tras=True)
        x.faz(tipo="parar", t0=0.6, dur=0.3)
    v = ator(_vilao_silhueta(Pc, tl, "sorriso_mau"), tl)
    return dict(placa="CEN_a", cam=cam(Pc, (0.2, 12.0, 1.3), tl, d, 1.5, 1.4), atores=[v] + [ator(x, tl) for x in kids], hora="escuro", brilho_armadura=1.0)


def C50(tl, d):   # "ele levantou a mão": antecipação, mão para o alto, orbe roxo
    Pc = placa("CEN_b")
    trj = _vilao_silhueta(Pc, tl, "ameaca", fn=lambda v, t, tl_: pose(VI, v, t, braco_d=-20 + 25 * suave(tl_ / 0.15) - 175 * suave((tl_ - 0.15) / 0.35),
                                                                        antebraco_d=-15, mao_vista_d="palma", dedos_d=VI.G.mao("aberta")))
    est = dict(placa="CEN_b", cam=cam(Pc, (CEN_V[0], CEN_V[1], 2.0), tl, d, 1.5, 1.7), atores=[ator(trj, tl)], hora="escuro", brilho_armadura=2.0)
    return fx(est, lambda cv, X: X.orbe_mao(0, "d", 60, tl, suave((tl - 0.35) / 0.4)))


def C51(tl, d):   # "e uma energia misteriosa envolveu os três.": espiral roxa; eles sobem um pouco, se debatendo
    Pc = placa("CEN_a"); te = wl("C51", "envolveu")
    kids = _criancas_cen(Pc, tl, rostos=("medo", "medo", "medo"), vista="frente", fns={
        k: (lambda v, t, tl_, P=P: pose(P, v, t, braco_d=70 + 30 * math.sin(tl_ * 10 + i), antebraco_d=40, braco_e=-70 - 30 * math.sin(tl_ * 9 + i), antebraco_e=-40, tremer=1.0))
        for i, (k, P) in enumerate((("H", HE), ("J", JU), ("D", DA)))})
    sts = []
    for x in kids:
        st = ator(x, tl); st["pos"] = st["pos"] + [0, 0, 0.35 * suave((tl - te) / 0.8)]; sts.append(st)
    est = dict(placa="CEN_a", cam=cam(Pc, (0.1, 9.0, 1.0), tl, d, 1.4, 1.65), atores=sts, hora="escuro", luz_roxa=suave(tl / 0.5))
    return fx(est, lambda cv, X: [X.espiral_ator(i, tl, suave((tl - 0.2 * i) / 0.6)) for i in range(3)])


def C52(tl, d):   # "A tela escureceu.": a íris fecha sobre os três presos na energia
    est = C51(tl + INI["C52"] - INI["C51"], d)
    est["iris"] = suave(tl / (d * 0.85)); return est


def F53(tl, d):   # "E uma última frase apareceu:": preto, partículas roxas
    return dict(insert=lambda t: G5.insert_frase_final(t, [], 0.0), particulas_roxas=True)


def F54(tl, d):   # "SE VOCÊS ACHAM QUE ISSO É UM JOGO... ESPEREM ATÉ CONHECER O VERDADEIRO DONO DESSES PODERES."
    t2 = wl("F54", "esperem"); td = wl("F54", "dono")
    ls = [("SE VOCÊS ACHAM QUE", tl / 0.5), ("ISSO É UM JOGO...", (tl - 0.7) / 0.5), ("ESPEREM ATÉ CONHECER", (tl - t2) / 0.4),
          ("O VERDADEIRO DONO", (tl - t2 - 0.6) / 0.4), ("DESSES PODERES.", (tl - t2 - 1.4) / 0.4)]
    return dict(insert=lambda t: G5.insert_frase_final(t, ls, (tl - td) / 0.6), sem_legenda=True, tremida=(td, td + 0.4))


def F55(tl, d):   # "Mas essa história ainda não acabou...": os três na bolha roxa; o Heitor abre os olhos e a mão faísca
    Pc = placa("CEN_a")
    kids = _criancas_cen(Pc, tl, rostos=("dormindo", "dormindo", "dormindo"), vista="frente", fns={
        k: (lambda v, t, tl_, P=P: pose(P, v, t, braco_d=25, antebraco_d=20, braco_e=-25, antebraco_e=-20, cabeca=-8)) for k, P in (("H", HE), ("J", JU), ("D", DA))})
    ta = wl("F55", "acabou")
    kids[0].rosto(0.0, "dormindo").rosto(ta, "bravo")
    sts = []
    for x in kids:
        st = ator(x, tl); st["pos"] = st["pos"] + [0, 0, 0.35 + 0.05 * math.sin(tl * 2)]; sts.append(st)
    est = dict(placa="CEN_a", cam=cam(Pc, (-1.3, 9.0, 1.4), tl, d, 1.6, 2.3, curva=suave), atores=sts, hora="escuro", luz_roxa=1.0)
    fx(est, lambda cv, X: [X.espiral_ator(i, tl + 2, 0.8) for i in range(3)])
    return fx(est, lambda cv, X: X.arcos_mao(0, "d", 30, tl, 1.0 if tl > ta + 0.2 else 0.0))


def F56(tl, d):   # "Segue aí para não perder a Parte 2, porque a verdadeira batalha está apenas começando!"
    return dict(insert=lambda t: G5.cartela_final(t, tl / 1.6))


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
    L = [("A01", 0.0, A01, None), ("A01b", _c("aparentemente", 1.6), corte("A01", A01, "A01b", 1.35, (0.0, 40.0)), "corte"), ("A02", _c("Heitor", 3.5), A02, "chicote"), ("A03", _c("Jubileu", 3.9), A03, "corte"), ("A04", _c("e", 4.4), A04, "corte"),
         ("A05", _c("acordaram", 5.1), A05, "flash"), ("A06", _c("o", 7.3), A06, "corte"),
         ("H07", _c("Heitor", 9.7), H07, "chicote"), ("H07b", _c("que", 11.5), H07b, "corte"), ("H08", _c("Ao", 13.2), H08, "corte"), ("H09", _c("uma", 14.4), H09, "corte"),
         ("H09b", _c("de", 15.8), H09b, "corte"), ("H10", _c("e", 16.7), H10, "corte"), ("H11", _c("Ele", 19.2), H11, "corte"), ("H11b", _c("novamente", 21.2), corte("H11", H11, "H11b", 1.3), "corte"),
         ("H12", _c("e", 22.1), H12, "flash"), ("H12b", _c("controlar", 23.8), corte("H12", H12, "H12b", 1.35), "corte"), ("J13", _c("Enquanto", 26.1), J13, "chicote"), ("J14", _c("e", 28.3), J14, "corte"),
         ("J15", _c("Ao", 30.8), J15, "chicote"), ("J16", _c("enormes", 32.4), J16, "corte"), ("J16b", _c("sair", 33.9), corte("J16", J16, "J16b", 1.3), "corte"),
         ("J17", _c("Ele", 35.2), J17, "corte"), ("J17b", _c("solo", 37.2, 0.25), corte("J17", J17, "J17b", 1.3), "corte"), ("J18", _c("criar", 37.9), J18, "corte"), ("J19", _c("e", 38.9), J19, "corte"),
         ("D20", _c("Mas", 40.9), D20, "chicote"), ("D20b", _c("descoberta", 41.9), corte("D20", D20, "D20b", 1.3), "corte"), ("D21", _c("Ao", 43.8), D21, "corte"), ("D22", _c("seus", 45.3), D22, "corte"), ("D23", _c("Ele", 47.7), D23, "corte"),
         ("R24", _c("Em", 49.4), R24, "chicote"), ("R24b", _c("que", 51.5), R24b, "corte"), ("R25", _c("Heitor", 53.6), R25, "corte"), ("R26", _c("Jubileu", 56.0), R26, "corte"),
         ("R27", _c("E", 57.8), R27, "chicote"), ("R28", _c("Animados", 59.2), R28, "corte"), ("R28b", _c("testar", 60.6), corte("R28", R28, "R28b", 1.3), "corte"), ("R29", _c("Mas", 62.3), R29, "corte"), ("R29b", _c("no", 64.1), R29b, "corte"),
         ("Q30", _c("Jubileu", 65.2), Q30, "chicote"), ("R31", _c("E", 67.6), R31, "chicote"), ("R32", _c("que", 69.0), R32, "corte"), ("R32b", _c("pelos", 70.4), corte("R32", R32, "R32b", 1.3), "corte"),
         ("M33", _c("Até", 72.1), M33, "corte"), ("M33b", _c("todos", 73.3), M33b, "corte"), ("M33c", _c("receber", 75.0), corte("M33b", M33b, "M33c", 1.3), "corte"), ("M34", _c("VOCÊS", 76.3), M34, "flash"), ("M35", _c("Antes", 79.9), M35, "corte"),
         ("M36", _c("uma", 81.4), M36, "flash"), ("M37", _c("no", 82.8), M37, "corte"), ("C38", _c("Os", 84.0), C38, "chicote"), ("C39", _c("e", 85.5), C39, "corte"),
         ("C40", _c("usando", 87.5), C40, "corte"), ("C41", _c("O", 89.2), C41, "corte"), ("C41b", _c("disse", 91.5, 0.3), corte("C41", C41, "C41b", 1.3), "corte"), ("C42", _c("Finalmente", 92.1), C42, "corte"),
         ("C43", _c("Heitor", 94.1), C43, "chicote"), ("C44", _c("Jubileu", 96.2), C44, "chicote"), ("C45", _c("E", 98.1), C45, "chicote"),
         ("C46", _c("Mas", 100.3), C46, "corte"), ("C46b", _c("e", 101.8), C46b, "corte"), ("C47", _c("Vocês", 103.7), C47, "corte"), ("C47b", _c("por", 105.4), corte("C47", C47, "C47b", 1.35), "corte"), ("C48", _c("Fui", 106.4), C48, "corte"),
         ("C48b", _c("a", 107.8), C48b, "corte"), ("C49", _c("Antes", 108.8), C49, "corte"), ("C50", _c("ele", 110.2), C50, "corte"), ("C51", _c("e", 111.1), C51, "flash"), ("C51b", _c("envolveu", 112.4), corte("C51", C51, "C51b", 0.8), "corte"),
         ("C52", _c("A", 113.8), C52, "corte"), ("F53", _c("E", 115.3), F53, "corte"), ("F54", _c("SE", 117.0), F54, "corte"), ("F55", _c("Mas", 122.6), F55, "flash"),
         ("F56", _c("Segue", 124.8), F56, "flash")]
    out = []
    for i, (pid, ini, fn, ent) in enumerate(L):
        fim = L[i + 1][1] if i + 1 < len(L) else round(FIM_VOZ + 2.3, 3)
        out.append((pid, ini, fim, fn, ent))
    return out


PLANOS = _planos(); INI = {p[0]: p[1] for p in PLANOS}; DUR = PLANOS[-1][2]

MAPA = [("manhã", "A01", "o bairro de manhã"), ("Heitor", "A02", "o Heitor se espreguiçando no quarto"), ("Jubileu", "A03", "o Jubileu acordando"),
        ("Davi", "A04", "o Davi acordando"), ("acordaram", "A05", "tela dividida: os três acordando; brilho roxo nas janelas"),
        ("estranho", "A06", "crash-zoom na janela: o brilho roxo lá fora"), ("perceber", "H07", "faíscas nos dedos"), ("diferente", "H07b", "olha a mão estalando"),
        ("celular", "H08", "a mão vai até o celular"), ("descarga", "H09", "raio da mão ao celular; susto"), ("mãos", "H09b", "close na mão elétrica"),
        ("apagou", "H10", "a luz do quarto pisca e apaga"), ("tentou", "H11", "no escuro, levanta a mão"), ("eletricidade", "H12", "arcos entre as mãos; rótulo 30.000 °C"),
        ("levantou", "J13", "o Jubileu levanta da cama"), ("tremendo", "J14", "o quarto treme"), ("estender", "J15", "estende as mãos no quintal"),
        ("pedras", "J16", "pedras saem do chão; rótulo 2.700 kg"), ("solo", "J17", "as pedras flutuam com as mãos"), ("montanhas", "J18", "um morro de pedra sobe"),
        ("crateras", "J19", "a cratera abre"), ("Davi", "D20", "o Davi sentado na cama", 2), ("sair", "D21", "levanta da cama"), ("chão", "D22", "os pés saem do chão", 3),
        ("voando", "D23", "sobe até o teto e bate a cabeça"), ("três", "R24", "os três se encontram na rua"), ("superpoderes", "R24b", "comemoram; rótulo 3 superpoderes"),
        ("eletricidade", "R25", "o Heitor com as mãos elétricas", 2), ("terra", "R26", "o Jubileu pisa e a pedra salta", 2), ("voar", "R27", "o Davi passa voando"),
        ("testar", "R28", "high five ao entardecer"), ("apagão", "R29", "o raio acerta o transformador"), ("bairro", "R29b", "o bairro inteiro apaga"),
        ("buraco", "Q30", "a cratera gigante; rótulo 6 m"), ("alto", "R31", "o Davi decola"), ("resgatado", "R32", "pilar de pedra; o Heitor pega a mão do Davi; 12 m"),
        ("repente", "M33", "o celular vibra"), ("celulares", "M33b", "os três olhando a tela roxa"), ("ESCOLHIDOS", "M34", "a mensagem na tela"),
        ("explosão", "M36", "a explosão ao longe"), ("centro", "M37", "a fumaça entre os prédios"), ("correram", "C38", "os três correndo"),
        ("figura", "C39", "a silhueta na fumaça"), ("armadura", "C40", "tilt das botas ao capacete; 1,95 m"), ("olhou", "C41", "vira a cabeça e encara"),
        ("encontrei", "C42", "aponta para eles"), ("descarga", "C43", "as mãos do Heitor acendem", 2), ("tremer", "C44", "rachaduras na rua"), ("voo", "C45", "o Davi decola"),
        ("sorriu", "C46", "close do sorriso"), ("assustador", "C46b", "os três apreensivos"), ("acaso", "C47", "anda na direção deles"), ("deu", "C48", "mão no peito; o núcleo brilha"),
        ("reagir", "C49", "recuam"), ("mão", "C50", "levanta a mão; orbe roxo", 2), ("envolveu", "C51", "espiral roxa envolve os três"), ("escureceu", "C52", "a íris fecha"),
        ("JOGO", "F54", "a frase na tela"), ("DONO", "F54", "a silhueta gigante de olhos roxos"), ("acabou", "F55", "o Heitor abre os olhos; a mão faísca"), ("Parte", "F56", "cartela PARTE 2 / SEGUE AÍ")]


# ======================================================================= legendas
DESTAQUES = {"HEITOR", "JUBILEU", "DAVI", "ESTRANHO", "CELULAR", "DESCARGA", "ELÉTRICA", "APAGOU", "ELETRICIDADE", "TREMENDO", "PEDRAS", "TERRA", "SOLO",
             "MONTANHAS", "CRATERAS", "VOANDO", "SUPERPODERES", "VOAR", "APAGÃO", "BURACO", "GIGANTESCO", "ALTO", "RESGATADO", "MENSAGEM", "EXPLOSÃO",
             "ARMADURA", "ESCURA", "TRÊS", "SORRIU", "ASSUSTADOR", "PODERES", "ENERGIA", "ESCURECEU", "2", "PARTE", "BATALHA"}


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
        X = Ctx(Pc, None, est, proj=proj)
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
    X = Ctx(Pc, camr, est).em(cv)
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
    if est.get("rotulo_ator") and est.get("atores"):
        txt, sub, k = est["rotulo_ator"]; st = est["atores"][0]; x, y, u = cabeca_tela(Pc, camr, st)
        GF.rotulo(cv, txt, sub, x + 0.7 * u, y + 0.2 * u, 1, k=k)
    if est.get("rotulo_tela"):
        txt, sub, fx_, fy, k = est["rotulo_tela"]; GF.rotulo(cv, txt, sub, OW * fx_, OH * fy + 160, -1 if fx_ > 0.6 else 1, k=k)


# Movimento com intenção nos planos de diálogo/reação (pedido do diretor: dinâmico, mas sem a cabeça balançando o tempo
# todo). Cada tipo é uma ação reconhecível, somada à pose do plano: guarda de luta (saltita), medo (treme e encolhe),
# fala (o braço acompanha as batidas da fala), poder (mãos tremendo de energia, o corpo se firma), inquieto (troca o peso).
MOV = {"C39": "medo", "C46": "fala", "C46b": "guarda", "C41": "fala", "C41b": "fala", "C48b": "medo", "J16b": "poder", "M33": "inquieto",
       "M33b": "inquieto", "M33c": "inquieto", "H11b": "poder", "M35": "inquieto", "C43": "poder", "R25": "poder", "A06": "inquieto", "H10": "medo",
       "Q30": "inquieto", "C40": "poder", "C42": "fala", "H07b": "inquieto", "J13": "inquieto", "C48": "fala", "C44": "guarda", "R26": "guarda",
       "M36": "medo", "R29": "poder", "J15": "poder", "C47b": "fala", "R28b": "guarda", "J19": "inquieto", "H09": "inquieto", "H08": "inquieto",
       "C49": "medo", "J16": "poder", "R24b": "guarda", "J17": "poder", "D21": "inquieto", "J14": "medo", "C47": "fala", "H12b": "poder", "H09b": "poder", "D20": "inquieto", "D20b": "inquieto", "H11": "poder",
       "C50": "fala", "J18": "poder", "H12": "poder"}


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
    elif tipo == "inquieto":
        r[0] += 0.03 * math.sin(2 * math.pi * 0.7 * t + ph); soma("tronco", 3 * math.sin(2 * math.pi * 0.7 * t + ph))
        soma("braco_d", sg * 7 * math.sin(2 * math.pi * 0.9 * t + ph)); soma("braco_e", -sg * 7 * math.sin(2 * math.pi * 0.9 * t + ph + 2.0))
    p["raiz"] = r
    G = st["P"].G
    if not any(G.cotovelo_invertido(p, st["vista"], l)[0] for l in "de"):
        st["pose"] = p


def estado(n):
    t = n / FPS; pid, ini, fim, fn, ent = plano_em(t); tl = t - ini
    est = fn(tl, fim - ini); est.update(id=pid, tl=tl, entrada=ent, t=t, dur=fim - ini)
    if pid in MOV:
        for i, st in enumerate(est.get("atores", [])):
            if st.get("incl") is None and st["pos"][2] < 0.05:
                st["_tl"] = tl; mover(st, MOV[pid], t, i)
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
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.drawImage(GF.skimg(img), 0, 0)
    if t < FIM_VOZ + 0.1 and est["id"] != "F56" and not est.get("sem_legenda"):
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
