#!/usr/bin/env python3
"""EP08 — "O clone do José": decupagem, animação e composição (motor do EP07, padrão do canal).

Padrão do diretor (03/12/2026), já ligado aqui com setdefault:
- ELENCO=v2: elenco v2.1;
- ATUACAO=natural: pose a pose, sem tremor, nenhum braço cruzando;
- LUZ=ref: luz das referências.
Personagens em `personagens/elenco_v2/elenco_ep08.py`:
- José, de casa ou de uniforme;
- o clone, de casa, de uniforme ou de terno;
- a esposa e o chefe.
Regras permanentes que valem aqui:
- olho branco arregalado só nos planos da lista SUSTO;
- mão nunca dobrada por cima das costas;
- caminhada que precisa se ler como passo: de PERFIL.
Cada plano é uma função do tempo local que devolve o ESTADO do quadro. O mapa fala → imagem fica em MAPA.
Uso: cenas_ep08.py [--png pasta --quadros ID,ID,N...] | [--seg arq --de N --ate M] | (sem argumentos: vídeo sem áudio)
"""
import os
os.environ.setdefault("ELENCO", "v2"); os.environ.setdefault("ATUACAO", "natural"); os.environ.setdefault("LUZ", "ref")
import copy, json, math, re, subprocess, sys, time
from pathlib import Path
import numpy as np, cv2, skia

AQUI = Path(__file__).resolve().parent; P_ = AQUI.parent; RAIZ = P_.parents[1]
for sub in ("", "cenografia/testes", "personagens/heitor/extensoes/x1_tom_de_luz", "producoes/ep02_presente_videogame/codigo",
            "personagens/criancas", "personagens/elenco_v2"):
    sys.path.insert(0, str(RAIZ / sub))
sys.path.insert(0, str(AQUI))
import atores_ep02 as AE, graficos_ep02 as GF                                           # noqa: E402
import graficos_ep08 as G8, placas_ep08 as PL                                             # noqa: E402
import e10_testes as ET, tom_de_luz as X1                                                 # noqa: E402
import atuacao_natural as AN, elenco_ep08 as E8                                           # noqa: E402
from cenografia.nucleo.compositor import Placa                                            # noqa: E402

AT, PO = AE.AT, AE.PO
JC, JU = E8.carregar("jose_casa"), E8.carregar("jose_uniforme")
CC, CU, CG = E8.carregar("clone_casa"), E8.carregar("clone_uniforme"), E8.carregar("clone_gerente")
ES, CH = E8.carregar("esposa"), E8.carregar("chefe")
TODOS = (JC, JU, CC, CU, CG, ES, CH)
AE.ALTURA.update({P.nome: P.altura_m for P in TODOS})
NATURAL = True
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
_sentado_orig = PO.sentado
ASSENTO_M = 0.50     # altura da pelve (m) de quem está sentado no sofá da sala


def _sentado_alto(P, vista, dy=None):
    """Sentado de frente/3-4/costas para adultos altos: a pose do PO deixava a pelve ~15 cm acima do assento (lia como em pé).
    Aqui a pelve fica na altura do assento e a coxa, em escorço quase total (aponta para a câmera); a canela desce até o chão."""
    p = _sentado_orig(P, vista, dy)
    if vista == "perfil" or dy is not None or P.nome not in AE.ALTURA:
        return p
    u = AE.altura(P) / P.altura_H; pel = ASSENTO_M / u; pr = P.H.PROP; O = P.H.OSS
    esc = max(0.05, (pel - O["canela"] * 0.98 - pr["tornozelo"]) / (O["coxa"] * math.cos(math.radians(14))))
    p["raiz"] = [0.0, pr["barra_camisa"] - pel]
    for s_ in "de":
        p[f"esc_coxa_{s_}"] = esc
    return p


PO.sentado = _sentado_alto

FPS = 30; OW, OH = 1080, 1920
NARR = RAIZ / "narracao" / "edicoes" / "ep08_narracao"
PAL = json.loads((NARR / "voz_palavras.json").read_text()); FIM_VOZ = PAL[-1]["fim"]
PAL_INI = [p["ini"] for p in PAL]
S = PL.specs(); _PL = {}
V = np.asarray; suave, saida, lerp = AE.suave, AE.saida, AE.lerp
FIM_CARTELA = 2.0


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


# ======================================================================= luz
LUZ_REF = os.environ.get("LUZ") == "ref"
REF = {"bloom": 0.7, "bloom_limiar": 0.7, "saturacao_fator": 0.86, "exposicao_extra": 0.5, "abre_escuro": 0.3}


def luz(est, Pc, t):
    pesos = dict(Pc.m["pesos_padrao"]); exp = est.get("exp", 0.25); h = est.get("hora")
    grade = dict(ET.GRADE)
    if h == "noite":                      # à noite: os mesmos pesos da sala do EP02 (céu azul-escuro, só a luz artificial)
        pesos["ceu"] = (0.08, "#3a4f9a"); pesos["sol"] = 0.0; pesos["artificial"] = (0.55, "#ffd9a8"); exp = -0.55
    elif h == "manha":
        pesos["sol"] = 1.25; exp = 0.35
    elif h == "fim_tarde":                # o fim: tarde caindo, mais quente e mais escura (pesos do EP02)
        pesos["ceu"] = (0.45, "#ffb27a"); pesos["sol"] = (0.55, "#ff9a5a"); pesos["artificial"] = 0.55; exp = -0.05
    grade["exposicao"] = grade.get("exposicao", 0.0) + exp
    if est.get("dessatura"):
        grade["saturacao"] = grade.get("saturacao", 1.0) * (1 - 0.55 * est["dessatura"])
    if LUZ_REF:
        grade["bloom"] = REF["bloom"]; grade["bloom_limiar"] = REF["bloom_limiar"]
        grade["saturacao"] = grade.get("saturacao", 1.0) * REF["saturacao_fator"]
        grade["exposicao"] = grade["exposicao"] + REF["exposicao_extra"] + (REF["abre_escuro"] if h == "noite" else 0.0)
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


def sentado(P, extra=None):
    def f(v, t):
        p = PO.sentado(P, v); p.update(extra or {}); return p
    return f


def rz(P, v, dy=0.0):
    """raiz de quem está sentado (a do PO.sentado daquela vista) + dy."""
    return [0.0, PO.sentado(P, v)["raiz"][1] + dy]


JOGO_LENTO = 0.3    # o "jogando" do EP02 balança os braços a ~3 Hz (tremor no padrão novo): o corpo vai a 30 % disso; polegares no ritmo real


def jogando(P, intensidade=1.0):
    def f(v, t):
        p, _, _ = PO.jogando(P, v, t * JOGO_LENTO, intensidade=intensidade)
        if v == "costas":      # de costas a mão no controle seria desenhada por cima das costas: braços soltos, um pouco abertos
            for l, sg in (("d", -1), ("e", 1)):
                p[f"braco_{l}"] = sg * 14.0; p[f"antebraco_{l}"] = sg * 8.0; p[f"dedos_{l}"] = P.G.mao("relaxada")
            return p
        for l, fase in (("d", 0.0), ("e", 1.7)):
            p[f"dedos_{l}"]["polegar"] = [30 + 25 * max(0, math.sin(t * 11 + fase)), 25]
        return p
    return f


# sala do EP02: onde ficam os pés de quem está sentado no sofá (o sofá vai de x −1,0 a 1,0, assento em y ≈ −1,7)
def sofa(x, vista="frente"):
    return {"frente": (x, -1.12, 0.0), "perfil": (x, -1.55, 0.0), "costas": (x - 0.12, -1.2, 0.0), "tres_quartos": (x, -1.2, 0.0)}[vista]


GAB_SENTADO = (0.0, 1.38, 0.0)     # gabinete do EP04: cadeira atrás da mesa (câmera GAB_b)
TV_CANTOS = [(-0.613, 2.128, 1.393), (0.613, 2.128, 1.393), (0.613, 2.128, 0.707), (-0.613, 2.128, 0.707)]
RELOGIO = (1.55, -2.19, 1.95)
MESA = (0.0, -0.5, 0.4)
# casa (placas CASA_*): portão social no muro, malas na calçada, varanda do 2º andar
PORTAO = (-6.85, 8.15, 0.15); CALCADA_X = -5.6
MALAS = [(-6.25, 9.05, 0.15), (-6.15, 9.55, 0.15)]
VARANDA = {"x": -8.9, "y": (8.8, 10.4), "piso": 3.15, "grade": 4.15, "frente": -8.65}   # sobrado: casa em x −9,45, laje de 0,8 m, grade de 1,0 m


R_C1 = V((-0.70, 0.72, 0.0)) / np.linalg.norm((-0.70, 0.72))      # C1_geral: direção da direita da tela no chão
C_C1 = V((0.55, 0.2, 0.0))                                           # e o ponto que cai no meio da tela


def par_c1(s, z=0.0):
    """Ponto no C1_geral a s metros do centro, na direção da direita da tela (para dois personagens frente a frente de perfil)."""
    return C_C1 + R_C1 * s + [0, 0, z]


def gesto_fala(P, v, t, tl, forca=1.0, lado="d"):
    """Mão que acompanha a fala: o antebraço sobe e desce aberto, do próprio lado (nunca cruzando)."""
    b = math.sin(2 * math.pi * 0.9 * tl); s = 1 if lado == "d" else -1
    k = {f"braco_{lado}": s * (22 + 10 * b) * forca, f"antebraco_{lado}": s * (55 + 20 * max(0.0, b)) * forca}
    p = pose(P, v, t, **k); p[f"dedos_{lado}"] = P.G.mao("aberta"); p[f"mao_vista_{lado}"] = "palma"
    return p


def bracos_abertos(P, v, t, k=1.0, ab=70, ante=35):
    p = pose(P, v, t, braco_d=ab * k, antebraco_d=ante * k, braco_e=-ab * k, antebraco_e=-ante * k)
    p["dedos_d"] = P.G.mao("aberta"); p["dedos_e"] = P.G.mao("aberta"); return p


def apontar(P, v, t, k=1.0, alto=0.0):
    """Braço d esticado para o lado da tela onde o personagem olha (aponta a porta, o clone…)."""
    p = pose(P, v, t)
    M = P.H.esqueleto(p, v); o = M["braco_d"].mapXY(0, 0); Lb = P.H.OSS["braco"] + P.H.OSS["antebraco"]
    sx = 1.0 if v == "perfil" else -1.0      # no perfil (direção 1) o braço vai para +x; de frente/3-4, o d fica à esquerda da tela
    alvo = (o.x() + sx * Lb * 0.92 * k + sx * 0.05, o.y() + Lb * (1 - k) * 0.95 - alto * k)
    P.G.ik_braco(p, v, "d", alvo, cotovelo=None); p["dedos_d"] = P.G.mao("apontar")
    return p


def maos_cabeca(P, v, t, k=1.0):
    """As duas mãos na cabeça, cada uma do próprio lado (desespero)."""
    p = pose(P, v, t, cabeca=-4 * k)
    if k <= 0:
        return p
    # a pose final sai da IK; a subida interpola os ângulos (a IK nos alvos intermediários trocava de solução: cotovelo pulando)
    f = pose(P, v, t); hH = P.altura_H
    for l in "de":
        sx = -P.G.lado_tela(v, l)
        P.G.ik_braco(f, v, l, (sx * 0.70, -(hH - 0.2)), cotovelo=None)
        for j in (f"braco_{l}", f"antebraco_{l}"):
            p[j] = p.get(j, 0.0) + (f[j] - p.get(j, 0.0)) * k
        p[f"dedos_{l}"] = P.G.mao("aberta")
    return p


def mao_peito(P, v, t, k=1.0):
    """'EU sou o verdadeiro': a mão d bate no próprio peito (palma no peito, do próprio lado)."""
    p = pose(P, v, t)
    if k <= 0:
        return p
    hH = P.altura_H; sx = -P.G.lado_tela(v, "d")
    alvo = (sx * 0.22, -(P.H.PROP["ombro"] - 0.6))
    P.G.ik_braco(p, v, "d", (lerp(sx * 0.6, alvo[0], k), lerp(-hH * 0.45, alvo[1], k)), cotovelo=None)
    p["dedos_d"] = P.G.mao("aberta"); return p


_ABRE_MAO = {}


def mao_a_frente(P, p, v, k, ante=-100.0, esc=0.5, lado="d"):
    """Mão diante do corpo, palma para cima, antebraço em escorço (o mesmo do EP07): segura objeto sem cruzar o corpo."""
    if k <= 0:
        return p
    s = 1 if lado == "d" else -1
    ch = (P.nome, P.esp.get("versao"), v, ante, lado, id(P))
    if ch not in _ABRE_MAO:
        _ABRE_MAO[ch] = 40.0
        for b in range(12, 42, 2):
            q = P.H.pose_base(v); q.update({f"braco_{lado}": s * float(b), f"antebraco_{lado}": s * ante, f"esc_antebraco_{lado}": esc})
            r = AN.corrigir_cruzamento(P, q, v)
            if abs(r[f"antebraco_{lado}"] - q[f"antebraco_{lado}"]) < 0.1 and not AN.braco_cruzando(P, q, v):
                _ABRE_MAO[ch] = float(b); break
    b0, a0 = p.get(f"braco_{lado}", 0.0), p.get(f"antebraco_{lado}", 0.0)
    p.update({f"braco_{lado}": lerp(b0, s * _ABRE_MAO[ch], k), f"antebraco_{lado}": lerp(a0, s * ante, k), f"esc_antebraco_{lado}": lerp(1.0, esc, k)})
    if k > 0.5:
        p[f"mao_vista_{lado}"] = "palma"
    return p


def segura(P, v, t, k=1.0, lado="d", **extra):
    p = pose(P, v, t, **extra)
    if v == "perfil":
        M = P.H.esqueleto(p, v); o = M[f"braco_{lado}"].mapXY(0, 0); Lb = P.H.OSS["braco"]
        P.G.ik_braco(p, v, lado, (o.x() + 0.55 * Lb * k + 0.15, o.y() + Lb * (1.6 - 0.5 * k)), cotovelo=None)
        p[f"dedos_{lado}"] = P.G.mao("segurar"); return p
    p = mao_a_frente(P, p, v, k, ante=-96.0, lado=lado); p[f"dedos_{lado}"] = P.G.mao("segurar"); return p


def deitar(st, giro):
    """Deitado: o desenho gira em torno da pelve (giro em graus) e desce até o assento/chão."""
    P = st["P"]; u = AE.altura(P) / P.altura_H
    st["incl"] = giro; k = abs(math.sin(math.radians(giro)))
    st["pos"] = V(st["pos"], float) - [0, 0, (P.H.PROP["barra_camisa"] - st["pose"].get("raiz", [0, 0])[1] - 0.32) * u * k]
    st["deitado"] = k; return st


# ======================================================================= planos
# 1. a ideia
def A01(tl, d):   # "José estava cansado de trabalhar todos os dias": no trabalho, exausto; a pilha de papel cresce; o calendário vira
    Pc = placa("GAB_b"); pos = GAB_SENTADO; tt = wl("A01", "todos")
    trj = tr(JU, Pc, pos, "frente", 1, "exausto", base=sentado(JU))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(JU, v, t, base=PO.sentado(JU, v), tronco=6, cabeca=10), ease=0.3)
    trj.faz(tipo="funcao", t0=1.1, fn=lambda v, t, tl_: pose(JU, v, t, base=PO.sentado(JU, v), tronco=4, cabeca=-6), ease=0.35)   # boceja
    trj.rosto(0.0, "exausto").rosto(1.1, "sonolento", extra={"olheira": 1.0, "abertura": 0.6, "boca": "o"}).rosto(1.9, "exausto")
    est = dict(placa="GAB_b", cam=cam(Pc, (0.0, 1.4, 1.3), tl, d, 1.25, 1.6), atores=[ator(trj, tl)])

    def pilha(cv, X):
        x, y = X.tela((-0.45, 0.85, 0.76)); _, y2 = X.tela((-0.45, 0.85, 0.96)); u = (y - y2) * 2.6
        G8.papeis(cv, x, y, u, 14 + int(28 * suave(tl / d)))
        for i in range(3):
            f = (tl * 1.1 + i / 3) % 1.0
            G8.folha_voando(cv, (x + 0.9 * u, y - 1.8 * u), (x, y - (0.3 + 0.6 * suave(tl / d)) * u), f, u * 0.8, giro=i * 40)
    obj(est, pilha)

    def calendario(cv, X):
        if tl < tt - 0.1:
            return
        dias = ["SEG", "TER", "QUA", "QUI", "SEX", "SÁB", "DOM"]; i = min(len(dias) - 1, int((tl - tt) / 0.19))
        k = suave((tl - tt) / 0.2); x, y = OW * 0.76, OH * 0.3
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 150 * k, y - 120 * k, 300 * k, 260 * k), 24, 24), GF.pt(G8.PAPEL))
        cv.drawRect(skia.Rect.MakeXYWH(x - 150 * k, y - 120 * k, 300 * k, 80 * k), GF.pt(G8.VERMELHO))
        GF.centro(cv, dias[i], x, y + 90 * k, 120 * k, G8.ESCURO)
    return fx(est, calendario)


def B02(tl, d):   # "então teve uma ideia que parecia genial": no sofá, pensando; a lâmpada acende
    Pc = placa("C2_sofa"); ti = wl("B02", "ideia")
    trj = tr(JC, Pc, sofa(0.0), "frente", 1, "pensativo", base=sentado(JC))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(JC, v, t, base=PO.sentado(JC, v), cabeca=-5), ease=0.3)
    trj.faz(tipo="funcao", t0=ti, fn=lambda v, t, tl_: pose(JC, v, t, base=PO.sentado(JC, v), braco_d=60 * suave(tl_ / 0.25), antebraco_d=110 * suave(tl_ / 0.25),
                                                         dedos_d=JC.G.mao("apontar"), raiz=rz(JC, v, -0.08 * suave(tl_ / 0.2))), ease=0.15)
    trj.rosto(0.0, "pensativo").rosto(ti, "alegria").rosto(ti + 0.9, "convencido")
    st = ator(trj, tl)
    est = dict(placa="C2_sofa", cam=cam(Pc, (0.0, -1.25, 1.08), tl, d, 1.6, 1.9), atores=[st])
    return fx(est, lambda cv, X: G8.lampada(cv, *X.cabeca(0, 0.0, -0.9)[:2], 0.32 * X.cabeca(0)[2], (tl - ti) / 0.35, tl))


def B03(tl, d):   # "criar um clone para fazer tudo no seu lugar": uma cópia translúcida sai dele e vai trabalhar
    Pc = placa("C1_geral"); tc = wl("B03", "clone"); pos = V((0.55, 0.2, 0.0)); r = V((-0.70, 0.72, 0.0)); r /= np.linalg.norm(r)
    jo = tr(JC, Pc, pos, "frente", 1, "convencido")
    jo.faz(tipo="funcao", t0=tc + 0.5, fn=lambda v, t, tl_: apontar(JC, v, t, suave(tl_ / 0.3)), ease=0.2)
    jo.rosto(0.0, "convencido").rosto(tc + 0.5, "alegria")
    sts = [ator(jo, tl)]
    if tl > tc - 0.05:
        da = max(0.1, d - tc - 0.55); L = da * AE.vel(CC, "caminhada")
        cl = tr(CC, Pc, pos, "frente", 1, "neutro")
        cl.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(CC, v, t), ease=0.1)
        cl.faz(tipo="virar", t0=0.45, vistas=["tres_quartos", "perfil"], passo=0.08, direcao=1)
        cl.faz(tipo="andar", t0=0.6, dur=da, vista="perfil", eixo_vet=r, sentido=1)
        stc = ator(cl, tl - tc)
        sai = suave((tl - tc) / 0.45); stc["pos"] = V(stc["pos"], float) + r * 0.55 * sai * (1 if tl - tc < 0.6 else 1)
        stc["fantasma"] = 0.55
        sts.insert(0, stc)
    return dict(placa="C1_geral", cam=cam(Pc, (0.0, 0.5, 1.0), tl, d, 1.4, 1.6), atores=sts)


# 2. a compra
def C04(tl, d):   # "Ele encontrou uma empresa na internet": no sofá com o notebook, a luz da tela no rosto
    Pc = placa("C2_sofa")
    trj = tr(JC, Pc, sofa(0.0), "frente", 1, "curioso", base=sentado(JC))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: mao_a_frente(JC, mao_a_frente(JC, pose(JC, v, t, base=PO.sentado(JC, v), cabeca=8), v, 1.0, ante=-80.0, lado="d"), v, 1.0, ante=-80.0, lado="e"), ease=0.25)
    trj.rosto(0.0, "curioso", (0.0, 0.6)).rosto(1.0, "alegria", (0.0, 0.6))
    est = dict(placa="C2_sofa", cam=cam(Pc, (0.0, -1.25, 1.0), tl, d, 1.65, 1.85), atores=[ator(trj, tl, item=("notebook", "d"))])
    return est


def C04b(tl, d):  # "que prometia criar cópias humanas perfeitas": o anúncio
    return dict(insert=lambda t: G8.insert_site(t, tl / d))


def C05(tl, d):   # "Pagou uma fortuna": o valor sobe, PAGAR, notas voando
    return dict(insert=lambda t: G8.insert_pagar(t, tl / d))


def C06(tl, d):   # "e três dias depois": cartela
    return dict(insert=lambda t: G8.cartela_dias(t, tl / 0.5))


def C07(tl, d):   # "recebeu seu próprio clone": a caixa na porta se abre e o clone sai; o José leva o susto
    Pc = placa("C5_porta"); ta = 0.35; B = V((-2.05, 0.45, 0.0))
    jo = tr(JC, Pc, (-1.35, 1.5, 0.0), "tres_quartos", -1, "curioso")
    jo.faz(tipo="funcao", t0=ta + 0.2, fn=lambda v, t, tl_: pose(JC, v, t, braco_d=35, antebraco_d=40, braco_e=-35, antebraco_e=-40, raiz=[0.0, 0.06], tronco=-6), ease=0.12)
    jo.rosto(0.0, "curioso").rosto(ta + 0.2, "surpresa")
    cl = tr(CC, Pc, B + [-0.1, 0.0, 0.0], "frente", 1, "neutro")
    cl.faz(tipo="funcao", t0=ta + 0.3, fn=lambda v, t, tl_: pose(CC, v, t, braco_d=25 * suave(tl_ / 0.4), antebraco_d=90 * suave(tl_ / 0.4), dedos_d=CC.G.mao("acenar")), ease=0.2)
    cl.rosto(0.0, "neutro").rosto(ta + 0.5, "sorriso")
    st_c = ator(cl, tl); st_c["pos"] = V(st_c["pos"], float) + [0.45 * suave((tl - ta - 0.4) / 0.5), 0, 0]
    sts = ([st_c] if tl > ta + 0.12 else []) + [ator(jo, tl)]      # o clone só aparece com a tampa caindo
    est = dict(placa="C5_porta", cam=cam(Pc, (-1.75, 0.95, 1.1), tl, d, 1.0, 1.2), atores=sts)

    def caixa(cv, X):
        c = [X.tela(p) for p in ((-2.0, 0.0, 2.05), (-2.0, 0.9, 2.05), (-2.0, 0.9, 0.0), (-2.0, 0.0, 0.0))]
        G8.caixa_clone(cv, c, (-0.12 * (c[1][0] - c[0][0]), -0.05 * (c[2][1] - c[1][1])), suave((tl - ta) / 0.3), tl)
    return obj(est, caixa)


# 3. idênticos
def _par(Pc, tl, posj, posc, vista="perfil", rj="neutro", rc="neutro", fnj=None, fnc=None):
    jo = tr(JC, Pc, posj, vista, 1, rj); cl = tr(CC, Pc, posc, vista, -1, rc)
    if fnj:
        jo.faz(tipo="funcao", t0=0.0, fn=fnj, ease=0.25)
    if fnc:
        cl.faz(tipo="funcao", t0=0.0, fn=fnc, ease=0.25)
    return jo, cl


def D08(tl, d):   # "Os dois eram idênticos": frente a frente, de perfil; inclinam a cabeça juntos, como num espelho
    Pc = placa("C1_geral")
    inc = lambda P: (lambda v, t, tl_: pose(P, v, t, cabeca=10 * math.sin(math.pi * min(1.0, max(0.0, (tl_ - 0.6) / 1.0))), tronco=-2))
    jo, cl = _par(Pc, tl, par_c1(-0.4), par_c1(0.4), rj="curioso", rc="curioso", fnj=inc(JC), fnc=inc(CC))
    jo.rosto(1.2, "sorriso"); cl.rosto(1.2, "sorriso")
    return dict(placa="C1_geral", cam=cam(Pc, par_c1(0.0, 1.0), tl, d, 1.1, 1.25), atores=[ator(jo, tl), ator(cl, tl)])


def D09(tl, d):   # "Mesma aparência": os dois rostos lado a lado, um "=" entre eles
    est = D08(tl + 2.0, d + 2.0); est["cam"] = cam(placa("C1_geral"), par_c1(0.0, 1.55), tl, d, 1.9, 2.1, yf=0.45)
    return fx(est, lambda cv, X: G8.igual(cv, OW / 2, OH * 0.38, 150, tl / 0.3))


def D10(tl, d):   # "mesma voz": falam juntos (a mesma onda de voz saindo dos dois)
    Pc = placa("C1_geral")
    jo, cl = _par(Pc, tl, par_c1(-0.4), par_c1(0.4), rj="falando", rc="falando",
                  fnj=lambda v, t, tl_: gesto_fala(JC, v, t, tl_), fnc=lambda v, t, tl_: gesto_fala(CC, v, t, tl_))
    est = dict(placa="C1_geral", cam=cam(Pc, par_c1(0.0, 1.4), tl, d, 1.55, 1.7, yf=0.45), atores=[ator(jo, tl), ator(cl, tl)])

    def ondas(cv, X):
        for i, lado in ((0, 1), (1, -1)):
            x, y, u = X.cabeca(i, 0.45 * lado, 0.25); G8.ondas_voz(cv, x, y, u, tl, 1.0, lado)
    return fx(est, ondas)


def D11(tl, d):   # "e até o mesmo jeito de andar": os dois andam lado a lado, de perfil, passo igual
    Pc = placa("C1_geral"); r = V((-0.70, 0.72, 0.0)); r /= np.linalg.norm(r); f = V((-0.72, -0.70, 0.0)); f /= np.linalg.norm(f)
    p0 = V((1.25, -0.15, 0.0)); sts = []
    for P, off, frente_ in ((CC, 0.75, 0.75), (JC, 0.0, 0.0)):     # o clone um passo à frente e mais ao fundo: os dois se leem
        trj = tr(P, Pc, p0 + f * off + r * frente_, "perfil", 1, "sorriso")
        trj.faz(tipo="andar", t0=0.0, dur=d, vista="perfil", eixo_vet=r, sentido=1)
        sts.append(ator(trj, tl))
    return dict(placa="C1_geral", cam=cam(Pc, lambda s: p0 + r * AE.vel(JC, "caminhada") * s + [0, 0, 1.0], tl, d, 1.3, 1.4, atraso=0.2), atores=sts)


# 4. o combinado
def E12(tl, d):   # "José explicou sua rotina": explica gesticulando; a lista da rotina vai sendo marcada
    Pc = placa("C1_geral")
    jo = tr(JC, Pc, par_c1(-0.42), "perfil", 1, "falando")
    jo.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: gesto_fala(JC, v, t, tl_), ease=0.2)
    cl = tr(CC, Pc, par_c1(0.42), "perfil", -1, "neutro")
    est = dict(placa="C1_geral", cam=cam(Pc, par_c1(0.0, 1.0), tl, d, 1.15, 1.3), atores=[ator(cl, tl), ator(jo, tl)])
    return fx(est, lambda cv, X: G8.lista(cv, OW * 0.5, OH * 0.43, ["7h  ACORDAR", "8h  TRABALHAR", "18h  VOLTAR"], tl / d, "ROTINA"))


def E13(tl, d):   # "entregou seu uniforme": o uniforme dobrado passa da mão do José para a do clone
    Pc = placa("C1_geral"); tu = wl("E13", "uniforme") + 0.1
    jo = tr(JC, Pc, par_c1(-0.32), "perfil", 1, "sorriso")
    jo.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: segura(JC, v, t, 1.0), ease=0.25)
    jo.faz(tipo="funcao", t0=tu + 0.15, fn=lambda v, t, tl_: pose(JC, v, t), ease=0.3)
    cl = tr(CC, Pc, par_c1(0.32), "perfil", -1, "neutro")
    cl.faz(tipo="funcao", t0=tu - 0.15, fn=lambda v, t, tl_: segura(CC, v, t, 1.0), ease=0.2)
    cl.rosto(tu, "sorriso")
    item_j = ("uniforme", "d") if tl < tu else None; item_c = ("uniforme", "d") if tl >= tu else None
    return dict(placa="C1_geral", cam=cam(Pc, par_c1(0.0, 0.95), tl, d, 1.45, 1.6), atores=[ator(cl, tl, item=item_c), ator(jo, tl, item=item_j)])


def E14(tl, d):   # "e mandou o clone trabalhar": aponta a porta; o clone (de uniforme) sai por ela
    Pc = placa("C5_porta"); porta = V((-2.45, 0.75, 0.0)); ini = V((-1.1, 0.1, 0.0))
    jo = tr(JC, Pc, (-0.95, 1.12, 0.0), "tres_quartos", 1, "convencido")
    jo.faz(tipo="funcao", t0=0.1, fn=lambda v, t, tl_: apontar(JC, v, t, 0.75 * suave(tl_ / 0.3), alto=0.5), ease=0.2)
    dv = porta - ini; L = float(np.linalg.norm(dv)); dv /= L; da = L / AE.vel(CU, "caminhada")
    cl = tr(CU, Pc, ini, "costas", 1, "sorriso")
    cl.faz(tipo="andar", t0=0.4, dur=da, vista="costas", eixo_vet=dv, sentido=1)
    st = ator(cl, tl); dist = float(np.linalg.norm(V(st["pos"]) - porta))
    st["alfa"] = min(1.0, dist / 0.45)
    sts = ([st] if st["alfa"] > 0.02 else []) + [ator(jo, tl)]
    return dict(placa="C5_porta", cam=cam(Pc, (-1.5, 0.55, 1.1), tl, d, 0.95, 1.05), atores=sts)


# 5. a vida boa
def F15(tl, d):   # "Enquanto isso, ele ficou em casa": se joga no sofá e se espreguiça
    Pc = placa("C2_sofa")
    trj = tr(JC, Pc, sofa(0.0), "frente", 1, "alegria", base=sentado(JC))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(JC, v, t, base=PO.sentado(JC, v), raiz=rz(JC, v, -0.5 * (1 - suave(tl_ / 0.35)))), ease=0.05)
    trj.faz(tipo="funcao", t0=0.5, fn=lambda v, t, tl_: (lambda kk: pose(JC, v, t, base=PO.sentado(JC, v), braco_d=40 + 110 * kk, antebraco_d=30 * kk, braco_e=-40 - 110 * kk, antebraco_e=-30 * kk,
                                                                           tronco=-4 * kk, cabeca=-8 * kk))(math.sin(math.pi * min(1.0, tl_ / 1.2))), ease=0.2)
    trj.rosto(0.0, "alegria").rosto(0.6, "sonolento").rosto(1.5, "sorriso")
    return dict(placa="C2_sofa", cam=cam(Pc, (0.0, -1.25, 1.12), tl, d, 1.45, 1.6), atores=[ator(trj, tl)], tremida=(0.3, 0.45), tremida_forca=0.5)


def F16(tl, d):   # "dormindo até tarde": deitado no sofá, roncando; o relógio marca 13:00
    Pc = placa("C2_sofa")
    trj = tr(JC, Pc, (-0.35, -1.6, 0.45), "perfil", 1, "dormindo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(JC, v, t, braco_d=12, antebraco_d=-25, braco_e=-8, antebraco_e=20, coxa_d=-15, canela_d=25,
                                                             tronco=2 * math.sin(tl_ * 2.4)), ease=0.05)
    st = deitar(ator(trj, tl), -90)
    est = dict(placa="C2_sofa", cam=cam(Pc, (-0.1, -1.55, 0.7), tl, d, 1.0, 1.06), atores=[st])
    fx(est, lambda cv, X: G8.zzz(cv, *X.cabeca(0, 0.3, -0.4), tl))
    return fx(est, lambda cv, X: GF.relogio_digital(cv, "13:00", OW * 0.74, OH * 0.2, k=tl / 0.3, tam=110))


def F17(tl, d):   # "jogando videogame": de costas, no sofá, a TV com o jogo
    Pc = placa("C4_ombro")
    trj = tr(JC, Pc, sofa(0.09, "costas"), "costas", 1, None, base=jogando(JC, 1.3))
    # o corpo inclina nas curvas do jogo (pose a pose: vai, segura, volta)
    curva = lambda tl_: 10.0 * (suave(min(1.0, max(0.0, (tl_ - 0.1) / 0.35))) - 2.0 * suave(min(1.0, max(0.0, (tl_ - 0.6) / 0.35))))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(jogando(JC, 1.3)(v, t), tronco=curva(tl_), cabeca=0.6 * curva(tl_)), ease=0.05)
    est = dict(placa="C4_ombro", cam=cam(Pc, (0.0, 1.0, 1.0), tl, d, 0.95, 1.08), atores=[ator(trj, tl)], tv=("jogo", tl))
    return est


def F18(tl, d):   # "e aproveitando a vida": esparramado, pé para cima, comendo e rindo
    Pc = placa("C2_sofa")
    trj = tr(JC, Pc, sofa(0.0), "frente", 1, "alegria", base=sentado(JC))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: mao_a_frente(JC, pose(JC, v, t, base=PO.sentado(JC, v), braco_e=-55, antebraco_e=-70, tronco=-6, cabeca=-4,
                                                                         raiz=rz(JC, v, 0.05)), v, 0.6 + 0.4 * suave(min(1.0, tl_ / 0.6)), ante=-120.0), ease=0.25)
    st = ator(trj, tl, item=("pizza", "d"))
    est = dict(placa="C2_sofa", cam=cam(Pc, (0.0, -1.25, 1.05), tl, d, 1.65, 1.8), atores=[st])
    return fx(est, lambda cv, X: GF.brilhos(cv, *X.cabeca(0)[:2], 260, tl, n=10))


def F19(tl, d):   # "No começo, tudo parecia perfeito": joinha para a câmera
    Pc = placa("C2_sofa")
    trj = tr(JC, Pc, sofa(0.0), "frente", 1, "alegria", base=sentado(JC))
    trj.faz(tipo="funcao", t0=0.2, fn=lambda v, t, tl_: pose(JC, v, t, base=PO.sentado(JC, v), braco_d=55 * suave(tl_ / 0.3), antebraco_d=100 * suave(tl_ / 0.3),
                                                             dedos_d=JC.G.mao("joinha")), ease=0.2)
    est = dict(placa="C2_sofa", cam=cam(Pc, (0.0, -1.25, 1.05), tl, d, 1.6, 1.9), atores=[ator(trj, tl)])
    return fx(est, lambda cv, X: GF.brilhos(cv, OW / 2, OH * 0.4, 420, tl, n=16))


# 6. o clone no trabalho
def G20(tl, d):   # "O clone trabalhava": a pilha de papel some, uma folha atrás da outra, para a pilha de "feito"
    Pc = placa("GAB_b")
    trj = tr(CU, Pc, GAB_SENTADO, "frente", 1, "sorriso", base=sentado(CU))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: segura(CU, v, t, 0.7 + 0.3 * abs(math.sin(tl_ * 3)), base=PO.sentado(CU, v)), ease=0.15)
    est = dict(placa="GAB_b", cam=cam(Pc, (0.0, 1.4, 1.3), tl, d, 1.3, 1.5), atores=[ator(trj, tl)])

    def pilhas(cv, X):
        x, y = X.tela((-0.45, 0.85, 0.76)); _, y2 = X.tela((-0.45, 0.85, 0.96)); u = (y - y2) * 2.6
        x2, yb = X.tela((0.55, 0.85, 0.76))
        n = 40 - int(36 * min(1.0, tl / d)); G8.papeis(cv, x, y, u, n); G8.papeis(cv, x2, yb, u, 40 - n, cor=0xFFE8F6EC)
        for i in range(3):
            f = (tl * 2.4 + i / 3) % 1.0; G8.folha_voando(cv, (x, y - n * 0.022 * u), (x2, yb - (40 - n) * 0.022 * u), f, u * 0.8, giro=i * 50)
        GF.texto_contorno(cv, "FEITO", x2 - 0.35 * u, yb + 0.25 * u, skia.Font(GF.ROBOTO, 0.22 * u), G8.VERDE, w=0.04 * u)
    return obj(est, pilhas)


QUADRO_GAB = [(-0.15, 2.58, 2.05), (0.75, 2.58, 2.05), (0.75, 2.58, 1.45), (-0.15, 2.58, 1.45)]


def G21(tl, d):   # "resolvia os problemas da empresa": aponta o gráfico no quadro, que sobe
    Pc = placa("GAB_a")
    trj = tr(CU, Pc, (-0.3, 1.95, 0.0), "tres_quartos", -1, "convencido")
    trj.faz(tipo="funcao", t0=0.2, fn=lambda v, t, tl_: apontar(CU, v, t, 0.85 * suave(tl_ / 0.3), alto=0.45), ease=0.2)
    est = dict(placa="GAB_a", cam=cam(Pc, (-0.2, 2.0, 1.4), tl, d, 1.35, 1.5), atores=[ator(trj, tl)])
    return obj(est, lambda cv, X: G8.grafico_subindo(cv, [X.tela(p) for p in QUADRO_GAB], suave(tl / (d * 0.8)), tl))


def G22(tl, d):   # "e ainda recebia elogios do chefe": o chefe aplaude e faz joinha; estrelas
    Pc = placa("GAB_a")
    cl = tr(CU, Pc, (-0.9, 1.7, 0.0), "tres_quartos", 1, "convencido")
    ch = tr(CH, Pc, (0.6, 1.2, 0.0), "tres_quartos", -1, "alegria")
    ch.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(CH, v, t, braco_d=50, antebraco_d=100 + 22 * math.sin(tl_ * 7), braco_e=-50, antebraco_e=-100 - 22 * math.sin(tl_ * 7)), ease=0.2)
    ch.faz(tipo="funcao", t0=1.0, fn=lambda v, t, tl_: pose(CH, v, t, braco_d=55, antebraco_d=100, dedos_d=CH.G.mao("joinha")), ease=0.2)
    est = dict(placa="GAB_a", cam=cam(Pc, (-0.15, 1.5, 1.35), tl, d, 1.25, 1.4), atores=[ator(cl, tl), ator(ch, tl)])
    obj(est, lambda cv, X: G8.grafico_subindo(cv, [X.tela(p) for p in QUADRO_GAB], 1.0, tl))
    return fx(est, lambda cv, X: G8.estrelas(cv, *X.cabeca(0, 0.0, -0.6), tl, min(1.0, tl / 0.3)))


# 7. as coisas ficam estranhas
def H23(tl, d):   # "Mas, depois de alguns dias": a sala passa por vários dias (a luz muda); o José sempre no sofá, jogando
    Pc = placa("C2_sofa"); ciclo = (tl / d) * 3.0; dia = math.sin(math.pi * (ciclo % 1.0))
    trj = tr(JC, Pc, sofa(0.0), "frente", 1, "alegria", base=jogando(JC))
    est = dict(placa="C2_sofa", cam=cam(Pc, (0.0, -1.25, 1.0), tl, d, 1.6, 1.7), atores=[ator(trj, tl, controle=True)], hora="noite" if dia < 0.35 else None,
               exp=0.25 - 0.4 * (1 - dia))
    return fx(est, lambda cv, X: GF.cartela_tempo(cv, str(min(9, 2 + int(ciclo * 2.5))), "DIAS", min(1.0, tl / 0.3), y=0.6))


def H24(tl, d):   # "as coisas começaram a ficar estranhas": câmera entra devagar; ele estranha
    Pc = placa("C2_sofa")
    trj = tr(JC, Pc, sofa(0.0), "frente", 1, "neutro", base=jogando(JC, 0.5))
    trj.faz(tipo="funcao", t0=0.5, fn=lambda v, t, tl_: pose(JC, v, t, base=jogando(JC, 0.2)(v, t), cabeca=6), ease=0.4)
    trj.rosto(0.0, "neutro").rosto(0.6, "curioso", (0.5, 0.0)).rosto(1.3, "curioso")
    return dict(placa="C2_sofa", cam=cam(Pc, (0.0, -1.25, 1.1), tl, d, 1.6, 2.2, curva=suave), atores=[ator(trj, tl, controle=True)], dessatura=0.6 * suave(tl / d))


def I25(tl, d):   # "A esposa de José começou a comentar que o clone era muito mais organizado": ela compara; ele dá de ombros
    Pc = placa("C3_lado"); to = wl("I25", "organizado")
    es = tr(ES, Pc, (-0.3, -0.95, 0.0), "perfil", -1, "falando")
    es.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: gesto_fala(ES, v, t, tl_), ease=0.2)
    es.rosto(to - 0.2, "apaixonada")
    jo = tr(JC, Pc, sofa(0.0, "perfil"), "perfil", 1, "neutro", base=jogando(JC, 0.8))
    est = dict(placa="C3_lado", cam=cam(Pc, (0.0, -1.25, 1.0), tl, d, 0.9, 0.98), atores=[ator(es, tl), ator(jo, tl, controle=True)])

    def icones(cv, X):
        x, y, u = X.cabeca(1, 0.0, -0.9); G8.icone(cv, x, y, 0.38 * u, "x", (tl - 0.6) / 0.3)
        x, y, u = X.cabeca(0, 0.0, -0.9); G8.icone(cv, x, y, 0.38 * u, "ok", (tl - to) / 0.3)
        if tl > to:
            GF.rotulo(cv, "ORGANIZADO", "O CLONE", x, y - 0.5 * u, -1, k=(tl - to) / 0.35)
    return fx(est, icones)


def I26(tl, d):   # "Ele lavava a louça": a pia, de cima
    return dict(insert=lambda t: G8.insert_louca(t, tl / d))


def I27(tl, d):   # "arrumava a casa": varrendo; a poeira sobe
    Pc = placa("C1_geral"); pos = V((0.3, 0.6, 0.0))
    trj = tr(CU, Pc, pos, "perfil", 1, "sorriso")

    def varre(v, t, tl_):
        s = math.sin(tl_ * 7.0); p = pose(CU, v, t, tronco=10)
        M = CU.H.esqueleto(p, v); o = M["braco_d"].mapXY(0, 0); Lb = CU.H.OSS["braco"]
        CU.G.ik_braco(p, v, "d", (o.x() + 0.35 * Lb + 0.25 * Lb * s, o.y() + 1.3 * Lb), cotovelo=None)
        CU.G.ik_braco(p, v, "e", (o.x() + 0.65 * Lb + 0.45 * Lb * s, o.y() + 1.75 * Lb), cotovelo=None)
        p["dedos_d"] = CU.G.mao("segurar"); p["dedos_e"] = CU.G.mao("segurar"); return p
    trj.faz(tipo="funcao", t0=0.0, fn=varre, ease=0.15)
    est = dict(placa="C1_geral", cam=cam(Pc, (0.3, 0.6, 0.9), tl, d, 1.4, 1.55), atores=[ator(trj, tl, item=("vassoura", "d"))])
    return fx(est, lambda cv, X: AT.poeira(cv, *X.tela((0.95, 0.6, 0.0)), tl, 0.8) if hasattr(AT, "poeira") else None)


def I28(tl, d):   # "fazia compras": entra pela porta com a sacola cheia
    Pc = placa("C5_porta"); ini = V((-2.2, 0.6, 0.0)); r = V((0.40, 0.92, 0.0)); r /= np.linalg.norm(r); r = V((0.0, -1.0, 0.0))
    trj = tr(CU, Pc, ini, "perfil", -1, "sorriso")
    trj.faz(tipo="andar", t0=0.0, dur=d, vista="perfil", eixo_vet=r, sentido=1)
    return dict(placa="C5_porta", cam=cam(Pc, lambda s: ini + r * AE.vel(CU, "caminhada") * s + [0, 0, 1.0], tl, d, 1.3, 1.4, atraso=0.2),
                atores=[ator(trj, tl, item=("sacola", "d"))])


def I29(tl, d):   # "e nunca esquecia uma data especial": entrega as flores; ela se derrete; corações
    Pc = placa("C1_geral"); te = wl("I29", "data")
    es = tr(ES, Pc, par_c1(0.34), "perfil", -1, "sorriso")
    es.rosto(0.0, "sorriso").rosto(te, "apaixonada")
    es.faz(tipo="funcao", t0=te, fn=lambda v, t, tl_: segura(ES, v, t, 1.0), ease=0.25)
    cl = tr(CU, Pc, par_c1(-0.34), "perfil", 1, "sorriso")
    cl.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: segura(CU, v, t, suave(tl_ / 0.3)), ease=0.2)
    cl.faz(tipo="funcao", t0=te + 0.1, fn=lambda v, t, tl_: pose(CU, v, t), ease=0.3)
    est = dict(placa="C1_geral", cam=cam(Pc, par_c1(0.0, 1.15), tl, d, 1.35, 1.55),
               atores=[ator(es, tl, item=("flores", "d") if tl >= te + 0.1 else None), ator(cl, tl, item=("flores", "d") if tl < te + 0.1 else None)])
    return fx(est, lambda cv, X: G8.coracoes(cv, *X.cabeca(0, 0.0, -0.4), tl, min(1.0, max(0.0, (tl - te) / 0.3))))


def J30(tl, d):   # "José não deu importância": jogando, dá de ombros sem tirar o olho da TV
    Pc = placa("C2_sofa")
    trj = tr(JC, Pc, sofa(0.0), "frente", 1, "convencido", base=jogando(JC))
    trj.faz(tipo="funcao", t0=0.3, fn=lambda v, t, tl_: (lambda p: dict(p, raiz=[p["raiz"][0], p["raiz"][1] - 0.08 * math.sin(math.pi * min(1.0, tl_ / 0.7))],
                                                                    cabeca=6 * math.sin(math.pi * min(1.0, tl_ / 0.7))))(jogando(JC)(v, t)), ease=0.1)
    return dict(placa="C2_sofa", cam=cam(Pc, (0.0, -1.25, 1.0), tl, d, 1.65, 1.75), atores=[ator(trj, tl, controle=True)])


# 8. o flagra
def K31(tl, d):   # "Até que um dia chegou em casa": entra pela porta com um saquinho de salgadinho, de bom humor
    Pc = placa("C5_porta"); ini = V((-2.25, 0.75, 0.0)); r = V((0.0, -1.0, 0.0))
    trj = tr(JC, Pc, ini, "perfil", -1, "alegria")
    trj.faz(tipo="andar", t0=0.1, dur=d - 0.5, vista="perfil", eixo_vet=r, sentido=1)
    trj.faz(tipo="parar", t0=d - 0.4, dur=0.2, vista="perfil")
    return dict(placa="C5_porta", cam=cam(Pc, lambda s: ini + r * AE.vel(JC, "caminhada") * min(s, d - 0.5) + [0, 0, 1.0], tl, d, 1.3, 1.4, atraso=0.2),
                atores=[ator(trj, tl, item=("salgadinho", "d"))])


def _abracados(Pc, tl, rc="apaixonada", re_="apaixonada", cl_P=None):
    """Esposa e clone sentados juntinhos no sofá: ela encosta a cabeça no ombro dele; ele com o braço apoiado no encosto."""
    cl_P = cl_P or CU
    es = tr(ES, Pc, sofa(-0.17), "frente", 1, re_, base=sentado(ES, {"tronco": -8, "cabeca": -12}))
    cl = tr(cl_P, Pc, sofa(0.27), "frente", 1, rc, base=sentado(cl_P, {"tronco": 4, "cabeca": 5}))
    cl.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(cl_P, v, t, base=PO.sentado(cl_P, v), braco_e=-14, antebraco_e=-25, tronco=4, cabeca=5), ease=0.2)
    return es, cl


def K32(tl, d):   # "e encontrou sua esposa abraçada com o clone no sofá": ele de costas, em primeiro plano; o saquinho cai
    Pc = placa("C2_sofa"); tc = wl("K32", "abraçada")
    es, cl = _abracados(Pc, tl)
    jo = tr(JC, Pc, (-0.75, -0.15, 0.0), "costas", 1, None)
    jo.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(JC, v, t, braco_d=8, antebraco_d=4, braco_e=-12, antebraco_e=-6), ease=0.1)
    jo.faz(tipo="funcao", t0=tc, fn=lambda v, t, tl_: pose(JC, v, t, braco_d=20, antebraco_d=8, braco_e=-20, antebraco_e=-8, raiz=[0.0, 0.05]), ease=0.15)
    est = dict(placa="C2_sofa", cam=cam(Pc, (0.05, -1.2, 1.05), tl, d, 1.5, 1.6, curva=suave), atores=[ator(es, tl), ator(cl, tl), ator(jo, tl, item=("salgadinho", "e") if tl < tc else None)])
    if tl >= tc:
        def cai(cv, X):
            st, x, y, tam = X.ator_px(2); f = min(1.0, (tl - tc) / 0.35)
            G8.sacola(cv, x + 0.25 * tam, y - 0.45 * tam + 0.4 * tam * f * f, 0.22 * tam / 1.0 * 0.9) if f < 1 else G8.sacola(cv, x + 0.25 * tam, y - 0.05 * tam, 0.2 * tam)
        obj(est, cai, frente=True)
    return fx(est, lambda cv, X: G8.coracoes(cv, *X.cabeca(0, 0.4, -0.3), tl, 1.0, n=4))


def K32b(tl, d):  # "clone no sofá": close do José — o susto
    Pc = placa("C5_porta")
    trj = tr(JC, Pc, (-1.0, 0.1, 0.0), "tres_quartos", -1, "surpresa")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(JC, v, t, raiz=[0.0, 0.05], tronco=-5, cabeca=-6), ease=0.1)
    return dict(placa="C5_porta", cam=cam(Pc, (-1.0, 0.1, 1.55), tl, d, 2.6, 3.0, curva=saida), atores=[ator(trj, tl)], tremida=(0.0, 0.2))


def _jose_bravo(tl, d, fn, rosto, z0, z1, tremida=None):
    Pc = placa("C5_porta")
    trj = tr(JC, Pc, (-1.0, 0.1, 0.0), "tres_quartos", -1, rosto)
    trj.faz(tipo="funcao", t0=0.0, fn=fn, ease=0.12)
    est = dict(placa="C5_porta", cam=cam(Pc, (-1.0, 0.1, 1.35), tl, d, z0, z1), atores=[ator(trj, tl)], luz_vermelha=1.0)
    if tremida:
        est.update(tremida=tremida, tremida_forca=1.0)
    return est


def L33(tl, d):   # "Furioso, gritou:": a raiva sobe; vapor saindo da cabeça
    est = _jose_bravo(tl, d, lambda v, t, tl_: pose(JC, v, t, braco_d=20, braco_e=-20, dedos_d=JC.G.mao("punho"), dedos_e=JC.G.mao("punho"), raiz=[0.0, 0.03]),
                      "bravo", 1.8, 2.1)
    return fx(est, lambda cv, X: G8.vapor_raiva(cv, *X.cabeca(0, 0.0, -0.25), tl, min(1.0, tl / 0.3)))


def L34(tl, d):   # "QUE PALHAÇADA É ESSA?": grita de braços abertos; a câmera treme
    est = _jose_bravo(tl, d, lambda v, t, tl_: bracos_abertos(JC, v, t, suave(tl_ / 0.2), ab=75, ante=40), "furioso", 1.35, 1.55, tremida=(0.0, d))
    return fx(est, lambda cv, X: G8.vapor_raiva(cv, *X.cabeca(0, 0.0, -0.25), tl, 1.0))


def L34b(tl, d):  # "EU SOU O VERDADEIRO!": bate a mão no peito
    est = _jose_bravo(tl, d, lambda v, t, tl_: mao_peito(JC, v, t, suave(tl_ / 0.2)), "furioso", 1.7, 1.95, tremida=(0.0, d))
    return fx(est, lambda cv, X: G8.vapor_raiva(cv, *X.cabeca(0, 0.0, -0.25), tl, 1.0))


# 9. a resposta dela
def M35(tl, d):   # "Mas ela respondeu:": ela se levanta do sofá; o clone continua sentado, tranquilo
    Pc = placa("C2_sofa")
    es, cl = _abracados(Pc, tl, rc="sorriso", re_="neutro")
    es = tr(ES, Pc, sofa(-0.17), "frente", 1, "neutro", base=sentado(ES))
    es.faz(tipo="funcao", t0=0.1, fn=lambda v, t, tl_: (lambda kk: pose(ES, v, t, base=PO.sentado(ES, v) if kk < 0.5 else None,
                                                                         raiz=[0.0, PO.sentado(ES, v)["raiz"][1] * (1 - kk)], tronco=8 * math.sin(math.pi * kk)))(suave(tl_ / 0.7)), ease=0.05)
    return dict(placa="C2_sofa", cam=cam(Pc, (0.0, -1.25, 1.15), tl, d, 1.3, 1.4), atores=[ator(es, tl), ator(cl, tl)])


def _esposa_fala(tl, d, z0, z1, gesto="fala", alvo=(-0.22, -1.12, 1.35)):
    Pc = placa("C2_sofa")
    es = tr(ES, Pc, (-0.3, -1.0, 0.0), "tres_quartos", 1, "falando")
    if gesto == "fala":
        es.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: gesto_fala(ES, v, t, tl_, lado="e"), ease=0.2)
    else:
        es.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: apontar(ES, v, t, 0.72 * suave(tl_ / 0.3), alto=-0.3), ease=0.2)
    cl = tr(CU, Pc, sofa(0.42), "frente", 1, "sorriso", base=sentado(CU, {"tronco": 3}))
    return Pc, es, cl, dict(placa="C2_sofa", cam=cam(Pc, alvo, tl, d, z0, z1), atores=[ator(es, tl), ator(cl, tl)])


def M36(tl, d):   # "Amor, não fica assim.": fala com carinho, a mão aberta
    Pc, es, cl, est = _esposa_fala(tl, d, 1.45, 1.6, alvo=(-0.3, -1.0, 1.4))
    es.rosto(0.0, "falando").rosto(1.0, "sorriso")
    est["atores"][0] = ator(es, tl)
    return est


def M36b(tl, d):  # "Pelo menos ele trabalha, me ajuda em casa e ainda presta atenção em mim!": aponta o clone; os ícones saltam
    Pc, es, cl, est = _esposa_fala(tl, d, 1.0, 1.1, gesto="aponta", alvo=(0.05, -1.12, 1.15))
    es.rosto(0.0, "falando").rosto(wl("M36b", "atenção"), "apaixonada"); est["atores"][0] = ator(es, tl)
    tts = [(wl("M36b", "trabalha"), "pasta"), (wl("M36b", "ajuda"), "vassoura"), (wl("M36b", "atenção"), "coracao")]

    def icones(cv, X):
        x, y, u = X.cabeca(1, 0.0, -0.8)
        x = max(x, 0.95 * u + 30)            # a fileira de ícones fica inteira na tela
        for i, (t0, tp) in enumerate(tts):
            G8.icone(cv, x + (i - 1) * 0.8 * u, y - 0.2 * u * (i == 1), 0.34 * u, tp, (tl - t0) / 0.3)
    return fx(est, icones)


def N37(tl, d):   # "José ficou completamente destruído": ombros caem; nuvem de chuva; a câmera se afasta
    Pc = placa("C1_geral")
    trj = tr(JC, Pc, (-0.6, 0.35, 0.0), "tres_quartos", 1, "destruido")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(JC, v, t, tronco=12 * suave(tl_ / 0.8), cabeca=14 * suave(tl_ / 0.8), braco_d=-4, braco_e=4,
                                                             raiz=[0.0, 0.06 * suave(tl_ / 0.8)]), ease=0.3)
    est = dict(placa="C1_geral", cam=cam(Pc, (-0.6, 0.35, 1.2), tl, d, 1.9, 1.35, curva=suave), atores=[ator(trj, tl)], dessatura=0.7)
    return fx(est, lambda cv, X: G8.nuvem_chuva(cv, *X.cabeca(0, 0.0, -1.1), tl, min(1.0, tl / 0.4)))


def N38(tl, d):   # "Então decidiu que no dia seguinte expulsaria o clone de casa": à noite, no sofá; decide; soco na palma
    Pc = placa("C2_sofa"); te = wl("N38", "expulsaria")
    trj = tr(JC, Pc, sofa(0.0), "frente", 1, "determinado", base=sentado(JC))
    trj.faz(tipo="funcao", t0=te, fn=lambda v, t, tl_: pose(JC, v, t, base=PO.sentado(JC, v), braco_d=35, antebraco_d=95, dedos_d=JC.G.mao("punho"), tronco=3), ease=0.15)
    st = ator(trj, tl)
    est = dict(placa="C2_sofa", cam=cam(Pc, (0.0, -1.25, 1.0), tl, d, 1.35, 1.55), atores=[st], hora="noite")

    def balao(cv, X):
        x, y, u = X.cabeca(0, 0.3, -0.75); w_, h_ = 0.46 * OW, 0.15 * OH
        x = min(x, OW - 0.75 * w_ - 20); y = max(y, 0.55 * h_ + h_ / 2 + 110)    # o balão inteiro dentro da tela

        def dentro(c, cx, cy, w, h):    # o clone sendo posto para fora: silhueta saindo pela porta, com a seta
            c.drawRect(skia.Rect.MakeXYWH(cx - w * 0.3, cy - h * 0.38, w * 0.22, h * 0.76), G8.pt(0xFF8A5A2B))
            f = min(1.0, max(0.0, (tl - te) / 0.8)); G8.silhueta_pessoa(c, cx + w * (0.1 - 0.35 * f), cy + h * 0.36, h * 0.68, 0xFF2F6DB0)
            c.drawLine(cx + w * 0.3, cy, cx + w * 0.05, cy, G8.borda(G8.VERMELHO, 10)); c.drawLine(cx + w * 0.05, cy, cx + w * 0.13, cy - 16, G8.borda(G8.VERMELHO, 10))
            c.drawLine(cx + w * 0.05, cy, cx + w * 0.13, cy + 16, G8.borda(G8.VERMELHO, 10))
        G8.balao_pensamento(cv, x, y, w_, h_, (tl - 0.4) / 0.35, dentro)
    return fx(est, balao)


# 10. o bilhete
def O39(tl, d):   # "Mas, quando acordou,": de manhã, deitado no sofá, abre os olhos e se senta
    Pc = placa("C2_sofa"); ts = 0.9
    if tl < ts:
        trj = tr(JC, Pc, (-0.35, -1.6, 0.45), "perfil", 1, "dormindo")
        trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(JC, v, t, braco_d=12, antebraco_d=-25, braco_e=-8, antebraco_e=20, coxa_d=-15, canela_d=25), ease=0.05)
        trj.rosto(0.0, "dormindo").rosto(0.5, "sonolento")
        st = deitar(ator(trj, tl), -90 * (1 - suave((tl - 0.6) / 0.3)))
    else:
        trj = tr(JC, Pc, sofa(0.0), "frente", 1, "sonolento", base=sentado(JC))
        trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(JC, v, t, base=PO.sentado(JC, v), braco_d=60, antebraco_d=120, dedos_d=JC.G.mao("punho")), ease=0.2)
        st = ator(trj, tl - ts)
    return dict(placa="C2_sofa", cam=cam(Pc, (-0.1, -1.45, 0.9), tl, d, 1.2, 1.3), atores=[st], hora="manha")


BILHETE_W = [(0.44, -0.64, 0.405), (0.22, -0.64, 0.405), (0.22, -0.45, 0.405), (0.44, -0.45, 0.405)]   # ao lado do prato


def O40(tl, d):   # "encontrou um bilhete na mesa": o bilhete na mesinha, de perto; um brilho chama o olho
    Pc = placa("C6_mesa")
    est = dict(placa="C6_mesa", cam=cam(Pc, (0.42, -0.55, 0.42), tl, d, 1.05, 1.3, curva=suave), hora="manha")
    obj(est, lambda cv, X: G8.bilhete(cv, [X.tela(p) for p in BILHETE_W]))
    return fx(est, lambda cv, X: GF.brilhos(cv, *X.tela((0.38, -0.55, 0.42)), 120, tl, n=6))


def O41(tl, d):   # "José, obrigado por tudo. A partir de hoje, vou ficar com seu emprego, sua casa e sua esposa.": o bilhete, lido linha a linha
    marcas = [("josé", "tudo"), ("a", "hoje"), ("vou", "com"), ("seu", "emprego"), ("sua", "casa"), ("e", "esposa")]
    ks = []
    for a, b in marcas:
        ta = wl("O41", a, INI["O41"] + (len(ks) * 1.0)); tb = wl("O41", b, INI["O41"] + ta + 0.5)
        ks.append(min(1.0, max(0.0, (tl - ta + 0.05) / max(0.2, tb - ta + 0.3))))
    return dict(insert=lambda t: G8.insert_bilhete(t, ks))


def O41b(tl, d):  # "esposa": o José, lendo, empalidece (susto)
    Pc = placa("C2_sofa")
    trj = tr(JC, Pc, sofa(0.0), "frente", 1, "surpresa", base=sentado(JC))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: segura(JC, v, t, 1.0, base=PO.sentado(JC, v)), ease=0.1)
    trj.rosto(0.0, "surpresa")
    return dict(placa="C2_sofa", cam=cam(Pc, (0.0, -1.3, 1.2), tl, d, 1.9, 2.2, curva=saida), atores=[ator(trj, tl, item=("bilhete", "d"))], hora="manha", tremida=(0.0, 0.15))


def P42(tl, d):   # "Desesperado,": as mãos na cabeça
    Pc = placa("C1_geral")
    trj = tr(JC, Pc, (-0.6, 0.35, 0.0), "frente", 1, "desespero")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: maos_cabeca(JC, v, t, suave(tl_ / 0.25)), ease=0.1)
    return dict(placa="C1_geral", cam=cam(Pc, (-0.6, 0.35, 1.3), tl, d, 1.9, 2.2), atores=[ator(trj, tl)], hora="manha")


def P43(tl, d):   # "ele correu até a empresa para provar que era o verdadeiro": correndo na calçada, de perfil
    Pc = placa("CORRE"); r = V((0.0, 1.0, 0.0)); ini = V((-4.5, 17.9 - AE.vel(JC, "corrida") * d * 0.42, 0.15))   # passa pelo centro da placa, à frente do vaso
    trj = tr(JC, Pc, ini, "perfil", 1, "desespero")
    trj.faz(tipo="correr", t0=0.0, dur=d, vista="perfil", eixo_vet=r, sentido=1)
    return dict(placa="CORRE", cam=cam(Pc, lambda s: ini + r * AE.vel(JC, "corrida") * s + [0, 0, 1.0], tl, d, 1.25, 1.35, atraso=0.15),
                atores=[ator(trj, tl)], hora="manha")


# 11. o gerente
def Q44(tl, d):   # "Mas descobriu que o clone tinha sido promovido a gerente": o chefe aperta a mão do clone de terno; confete
    Pc = placa("GAB_a"); tp = wl("Q44", "promovido")
    cl = tr(CG, Pc, (-0.3, 1.5, 0.0), "tres_quartos", -1, "convencido")
    ch = tr(CH, Pc, (0.42, 1.35, 0.0), "tres_quartos", 1, "alegria")
    aperto = lambda P: (lambda v, t, tl_: (lambda p: dict(p, dedos_d=P.G.mao("aberta")))(apontar(P, v, t, 0.55, alto=-0.55 + 0.06 * math.sin(tl_ * 9))))
    cl.faz(tipo="funcao", t0=0.0, fn=aperto(CG), ease=0.2)
    ch.faz(tipo="funcao", t0=0.0, fn=aperto(CH), ease=0.2)
    est = dict(placa="GAB_a", cam=cam(Pc, (0.1, 0.8, 1.2), tl, d, 1.15, 1.3), atores=[ator(cl, tl), ator(ch, tl)])
    obj(est, lambda cv, X: G8.placa_mesa(cv, *X.tela((0.0, 0.55, 0.78)), abs(X.tela((0.35, 0.55, 0.78))[0] - X.tela((-0.35, 0.55, 0.78))[0])), frente=True)
    return fx(est, lambda cv, X: G8.confete(cv, tl, min(1.0, max(0.0, (tl - tp) / 0.3))))


def Q44b(tl, d):  # "gerente": close do José, de boca aberta (susto)
    Pc = placa("GAB_a")
    trj = tr(JC, Pc, (0.9, -0.6, 0.0), "tres_quartos", -1, "surpresa")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(JC, v, t, raiz=[0.0, 0.04], tronco=-4), ease=0.1)
    est = dict(placa="GAB_a", cam=cam(Pc, (0.9, -0.6, 1.55), tl, d, 2.4, 2.8, curva=saida), atores=[ator(trj, tl)], tremida=(0.0, 0.15))
    return fx(est, lambda cv, X: G8.confete(cv, tl + 1.0, 0.6))


# 12. as malas
def R45(tl, d):   # "E quando voltou para casa": volta andando, cabisbaixo, de perfil
    Pc = placa("CASA_a"); fim = V((CALCADA_X, 7.1, 0.15)); L = d * AE.vel(JC, "caminhada"); ini = fim - [0, L, 0]; r = V((0.0, 1.0, 0.0))
    trj = tr(JC, Pc, ini, "perfil", 1, "triste")
    trj.faz(tipo="andar", t0=0.0, dur=d, vista="perfil", eixo_vet=r, sentido=1)
    est = dict(placa="CASA_a", cam=cam(Pc, lambda s: ini + r * AE.vel(JC, "caminhada") * s + [0, 0, 1.3], tl, d, 1.05, 1.1, atraso=0.3), atores=[ator(trj, tl)])
    return malas(est)


def malas(est):
    def f(cv, X):
        for (p, cor) in zip(MALAS, (0xFF8A3A3A, 0xFF2F5D8A)):
            x, y = X.tela(p); _, yt = X.tela((p[0], p[1], p[2] + 0.7)); h = y - yt
            G8.mala(cv, x, y, h * 0.62, h, cor)
    return obj(est, f)


def R46(tl, d):   # "encontrou suas malas na calçada": para; as malas, de perto; susto
    Pc = placa("CASA_a"); pos = V((CALCADA_X, 8.15, 0.15))     # parou ao lado das malas
    trj = tr(JC, Pc, pos, "perfil", 1, "surpresa")
    # o tranco do susto; depois olha para as malas e a mão sobe, sem acreditar
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(apontar(JC, v, t, 0.15 + 0.5 * suave(min(1.0, max(0.0, (tl_ - 0.7) / 0.45))), alto=-0.35),
                                                              dedos_d=JC.G.mao("aberta"), raiz=[0.0, 0.05], tronco=-5,
                                                              cabeca=14 * suave(min(1.0, max(0.0, (tl_ - 0.3) / 0.4)))), ease=0.12)
    est = dict(placa="CASA_a", cam=cam(Pc, (-5.9, 8.75, 1.0), tl, d, 1.35, 1.55, curva=saida), atores=[ator(trj, tl)], tremida=(0.0, 0.15))
    return malas(est)


def S47(tl, d):   # "Sua esposa apareceu na porta e disse": ela sai pelo portão e para, firme
    Pc = placa("CASA_a"); ini = V(PORTAO) + [0.05, 0, 0]; fim = V((-6.1, 8.15, 0.15))
    es = tr(ES, Pc, ini, "frente", 1, "determinado")
    dv = fim - ini; L = float(np.linalg.norm(dv)); dv /= L
    es.faz(tipo="andar", t0=0.0, dur=L / AE.vel(ES, "caminhada"), vista="frente", eixo_vet=dv, sentido=1)
    es.faz(tipo="virar", t0=L / AE.vel(ES, "caminhada"), vistas=["frente", "tres_quartos"], passo=0.1, direcao=-1)
    jo = tr(JC, Pc, (CALCADA_X, 7.1, 0.15), "perfil", 1, "triste")
    est = dict(placa="CASA_a", cam=cam(Pc, (-5.9, 7.7, 1.2), tl, d, 1.25, 1.35), atores=[ator(es, tl), ator(jo, tl)])
    return malas(est)


def S48(tl, d):   # "Não precisa mais voltar. Eu escolhi ele.": fala firme; em "escolhi" vira as costas e entra
    Pc = placa("CASA_a"); pos = V((-6.1, 8.15, 0.15)); te = wl("S48", "escolhi")
    es = tr(ES, Pc, pos, "tres_quartos", -1, "determinado")
    es.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: gesto_fala(ES, v, t, tl_, forca=0.7, lado="e"), ease=0.2)
    es.faz(tipo="virar", t0=te + 0.35, vistas=["tres_quartos", "perfil", "costas"], passo=0.1, direcao=1)
    dv = V(PORTAO) - pos; dv /= np.linalg.norm(dv)
    es.faz(tipo="andar", t0=te + 0.65, dur=1.5, vista="costas", eixo_vet=dv, sentido=1)
    es.rosto(0.0, "determinado").rosto(1.0, "determinado")
    st = ator(es, tl); dist = float(np.linalg.norm(V(st["pos"]) - V(PORTAO)))
    if tl > te + 0.65:
        st["alfa"] = min(1.0, dist / 0.35)
    sts = [st] if st.get("alfa", 1.0) > 0.02 else []
    return dict(placa="CASA_a", cam=cam(Pc, (-6.0, 8.15, 1.45), tl, d, 1.8, 1.95), atores=sts)


def T49(tl, d):   # "José ficou sem acreditar": close, olhar perdido; o vento leva uma folha
    Pc = placa("CASA_a")
    trj = tr(JC, Pc, (CALCADA_X, 7.1, 0.15), "tres_quartos", 1, "destruido")
    est = dict(placa="CASA_a", cam=cam(Pc, (CALCADA_X, 7.1, 1.6), tl, d, 2.3, 2.5), atores=[ator(trj, tl)], dessatura=0.5)

    def folha(cv, X):
        f = (tl / d); x = OW * (1.1 - 1.3 * f); y = OH * 0.35 + 120 * math.sin(f * 7)
        cv.save(); cv.translate(x, y); cv.rotate(f * 500)
        p = skia.Path(); p.moveTo(-30, 0); p.quadTo(0, -22, 30, 0); p.quadTo(0, 22, -30, 0); cv.drawPath(p, G8.pt(0xFFB5702A)); cv.restore()
    return fx(est, folha)


def _varanda(Pc, tl, quem, rostos, fns):
    sts = []
    for (P, y), r, fn in zip(quem, rostos, fns):
        trj = tr(P, Pc, (VARANDA["x"], y, VARANDA["piso"]), "frente", 1, r)
        if fn:
            trj.faz(tipo="funcao", t0=0.0, fn=fn, ease=0.2)
        st = ator(trj, tl); st["clip_z"] = VARANDA["grade"]; st["clip_x"] = VARANDA["frente"]; sts.append(st)
    return sts


def acena(P, alto=1.0):
    return lambda v, t, tl_: pose(P, v, t, braco_d=135 * alto + 15 * math.sin(tl_ * 9), antebraco_d=25, dedos_d=P.G.mao("aberta"))


def T50(tl, d):   # "Mas o pior aconteceu quando o clone apareceu na janela": ele sai na varanda (de terno) e olha para baixo
    Pc = placa("CASA_b"); y0 = 9.75; y1 = 9.25; k = suave(tl / 0.8)      # sai pela porta-janela (centro da varanda)
    sts = _varanda(Pc, tl, [(CG, lerp(y0, y1, k))], ["convencido"], [None]); sts[0]["alfa"] = min(1.0, tl / 0.3)
    return dict(placa="CASA_b", cam=cam(Pc, (VARANDA["x"], 9.5, 4.6), tl, d, 1.2, 1.4), atores=sts)


def T51(tl, d):   # "abraçado com sua esposa": ela aparece e encosta nele; corações
    Pc = placa("CASA_b"); k = suave(tl / 0.6)
    sts = _varanda(Pc, tl, [(CG, 9.25), (ES, lerp(9.6, 9.85, k))], ["convencido", "apaixonada"], [None, None]); sts[1]["alfa"] = min(1.0, tl / 0.3)
    est = dict(placa="CASA_b", cam=cam(Pc, (VARANDA["x"], 9.55, 4.7), tl, d, 1.4, 1.6), atores=sts)
    return fx(est, lambda cv, X: G8.coracoes(cv, *X.cabeca(1, 0.0, -0.3), tl, min(1.0, tl / 0.4)))


def T52(tl, d):   # "e gritou: IRMÃO, PODE FICAR TRANQUILO!": acena lá de cima, gritando feliz
    Pc = placa("CASA_b")
    sts = _varanda(Pc, tl, [(CG, 9.25), (ES, 9.85)], ["grito_feliz", "sorriso"], [acena(CG), None])
    return dict(placa="CASA_b", cam=cam(Pc, (VARANDA["x"], 9.5, 4.8), tl, d, 1.6, 1.85), atores=sts, tremida=(0.0, 0.3), tremida_forca=0.5)


def T52b(tl, d):  # "EU VOU CUIDAR DA SUA VIDA!": o José lá embaixo, ouvindo, arrasado
    Pc = placa("CASA_a")
    trj = tr(JC, Pc, (CALCADA_X, 7.1, 0.15), "tres_quartos", 1, "destruido")
    # ouve olhando para cima; em "vida" a cabeça cai
    tv = wl("T52b", "vida")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(JC, v, t, cabeca=-14 + 30 * suave(min(1.0, max(0.0, (tl_ - tv + 0.2) / 0.6))),
                                                              tronco=-3 + 9 * suave(min(1.0, max(0.0, (tl_ - tv + 0.2) / 0.6)))), ease=0.3)
    trj.rosto(0.0, "destruido", (0.5, -0.7))
    est = dict(placa="CASA_a", cam=cam(Pc, (CALCADA_X, 7.1, 1.55), tl, d, 2.0, 2.3), atores=[ator(trj, tl)], dessatura=0.5)
    return malas(est)


# 13. a moral
def U53(tl, d):   # "E foi assim que José descobriu… a pior decisão da sua vida.": sentado na mala, na calçada; a câmera se afasta; fim de tarde
    Pc = placa("CASA_a"); tp = wl("U53", "pior")
    trj = tr(JC, Pc, (MALAS[0][0] + 0.45, MALAS[0][1] - 0.05, 0.15), "frente", 1, "destruido", base=sentado(JC))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(JC, v, t, base=PO.sentado(JC, v), tronco=10, cabeca=12, braco_d=-5, braco_e=5), ease=0.3)
    est = dict(placa="CASA_a", cam=cam(Pc, (-5.9, 8.6, 1.2), tl, d, 1.9, 1.1, curva=suave), atores=[ator(trj, tl)], hora="fim_tarde", dessatura=0.35)
    malas(est)
    return fx(est, lambda cv, X: G8.nuvem_chuva(cv, *X.cabeca(0, 0.0, -0.9), tl, min(1.0, max(0.0, (tl - tp) / 0.4))))


def U54(tl, d):   # "Porque ele não perdeu apenas o emprego...": o crachá riscado
    est = U53(tl + INI["U54"] - INI["U53"], d)
    te = wl("U54", "emprego")

    def icones(cv, X):
        x, y = OW * 0.5, OH * 0.3; G8.icone(cv, x, y, 120, "cracha", (tl - te + 0.3) / 0.3); G8.risco(cv, x, y, 120, (tl - te) / 0.35)
    return fx(est, icones)


def U55(tl, d):   # "Perdeu até a própria família para uma versão melhorada de si mesmo!": a varanda; o clone pisca; brilho; casa e família riscadas
    Pc = placa("CASA_b"); tf = wl("U55", "família"); tm = wl("U55", "melhorada")
    sts = _varanda(Pc, tl, [(CG, 9.25), (ES, 9.85)], ["convencido", "apaixonada"], [acena(CG, 0.8), None])
    if tl > tm:
        sts[0]["rosto"] = dict(sts[0]["rosto"]); sts[0]["rosto"]["sobr_e"] = (0.0, 0.0, 0.0)
    est = dict(placa="CASA_b", cam=cam(Pc, (VARANDA["x"], 9.55, 4.7), tl, d, 1.35, 1.65, curva=suave), atores=sts, hora="fim_tarde")
    fx(est, lambda cv, X: G8.coracoes(cv, *X.cabeca(1, 0.0, -0.3), tl, 1.0, n=3))

    def sinais(cv, X):
        x, y, u = X.cabeca(0, 0.0, -0.2)
        if tl > tm:
            GF.brilhos(cv, x, y, 1.2 * u, tl, n=12, forca=min(1.0, (tl - tm) / 0.3))
            GF.rotulo(cv, "VERSÃO", "MELHORADA", x, y + 0.6 * u, 1, k=(tl - tm) / 0.35)
        for i, tp in enumerate(("casa", "coracao")):
            xx = OW * (0.3 + 0.4 * i); yy = OH * 0.8
            G8.icone(cv, xx, yy, 95, tp, (tl - tf + 0.6) / 0.3); G8.risco(cv, xx, yy, 95, (tl - tf - 0.1 * i) / 0.35)
    return fx(est, sinais)


def FIM(tl, d):
    return dict(insert=lambda t: G8.cartela_final(t, tl / 1.6), sem_legenda=True)


# ======================================================================= lista de planos
SUBS = {}


def corte(pai_id, pai_fn, filho_id, fator, desloc=(0.0, 0.0)):
    SUBS[filho_id] = pai_id

    def f(tl, d):
        off = INI[filho_id] - INI[pai_id]; est = pai_fn(tl + off, d + off)
        if est.get("cam"):
            c = dict(est["cam"]); c["zoom"] = c["zoom"] * fator; px, py = c.get("pan", (0.0, 0.0)); c["pan"] = (px + desloc[0], py + desloc[1]); est["cam"] = c
        return est
    return f


def _c(pal, t_aprox, ant=0.08):
    cands = [p["ini"] for p in PAL if _limpa(p["w"]) == pal.lower()]
    return round(min(cands, key=lambda x: abs(x - t_aprox)) - ant, 3)


def _planos():
    L = [("A01", 0.0, A01, None), ("A01b", _c("trabalhar", 1.85), corte("A01", A01, "A01b", 1.45), "corte"), ("B02", _c("então", 3.63), B02, "chicote"), ("B03", _c("criar", 6.63), B03, "corte"),
         ("C04", _c("ele", 9.40), C04, "chicote"), ("C04b", _c("que", 11.15), C04b, "corte"), ("C05", _c("pagou", 14.03), C05, "corte"),
         ("C06", _c("e", 15.59), C06, "flash"), ("C07", _c("recebeu", 17.31), C07, "chicote"),
         ("D08", _c("os", 18.97), D08, "corte"), ("D09", _c("mesma", 21.29), D09, "corte"), ("D10", _c("mesma", 22.49), D10, "corte"),
         ("D11", _c("e", 23.19), D11, "chicote"), ("E12", _c("josé", 25.24), E12, "corte"), ("E13", _c("entregou", 27.07), E13, "corte"),
         ("E14", _c("e", 28.09), E14, "corte"), ("F15", _c("enquanto", 30.07), F15, "chicote"), ("F16", _c("dormindo", 31.91), F16, "corte"),
         ("F17", _c("jogando", 33.09), F17, "corte"), ("F18", _c("e", 34.07), F18, "corte"), ("F19", _c("no", 35.73), F19, "corte"),
         ("G20", _c("o", 38.43), G20, "chicote"), ("G21", _c("resolvia", 39.79), G21, "corte"), ("G22", _c("e", 41.11), G22, "corte"),
         ("H23", _c("mas", 43.70), H23, "chicote"), ("H24", _c("as", 45.97), H24, "corte"), ("I25", _c("a", 48.55), I25, "chicote"),
         ("I26", _c("ele", 52.92), I26, "corte"), ("I27", _c("arrumava", 54.25), I27, "corte"), ("I28", _c("fazia", 55.31), I28, "corte"),
         ("I29", _c("e", 56.09), I29, "corte"), ("J30", _c("josé", 58.73), J30, "corte"), ("K31", _c("até", 60.29), K31, "chicote"),
         ("K32", _c("e", 62.07), K32, "corte"), ("K32b", _c("clone", 64.31), K32b, "corte"), ("L33", _c("furioso", 65.28), L33, "chicote"),
         ("L34", _c("que", 66.72), L34, "flash"), ("L34b", _c("eu", 68.39), L34b, "corte"), ("M35", _c("mas", 70.17), M35, "corte"),
         ("M36", _c("amor", 71.43), M36, "corte"), ("M36b", _c("pelo", 72.87), M36b, "corte"), ("N37", _c("josé", 77.28), N37, "chicote"),
         ("N38", _c("então", 79.83), N38, "corte"), ("O39", _c("mas", 83.77), O39, "chicote"), ("O40", _c("encontrou", 85.63), O40, "corte"),
         ("O41", _c("josé", 87.30), O41, "corte"), ("O41b", _c("esposa", 93.03), O41b, "corte"), ("P42", _c("desesperado", 93.80), P42, "corte"),
         ("P43", _c("correu", 95.01), P43, "chicote"), ("Q44", _c("mas", 98.12), Q44, "chicote"), ("Q44b", _c("gerente", 100.59), Q44b, "corte"),
         ("R45", _c("e", 101.35), R45, "chicote"), ("R46", _c("malas", 103.71), R46, "corte"), ("S47", _c("sua", 105.03), S47, "corte"),
         ("S48", _c("não", 107.47), S48, "corte"), ("T49", _c("josé", 110.41), T49, "corte"), ("T50", _c("mas", 112.37), T50, "chicote"),
         ("T51", _c("abraçado", 115.53), T51, "corte"), ("T52", _c("gritou", 117.13), T52, "corte"), ("T52b", _c("eu", 119.83), T52b, "corte"),
         ("U53", _c("e", 121.84), U53, "chicote"), ("U54", _c("porque", 128.95), U54, "corte"), ("U55", _c("perdeu", 131.25), U55, "corte"),
         ("FIM", round(FIM_VOZ + 0.15, 3), FIM, "flash")]
    out = []
    for i, (pid, ini, fn, ent) in enumerate(L):
        fim = L[i + 1][1] if i + 1 < len(L) else FIM_VOZ + 0.15 + FIM_CARTELA
        out.append((pid, ini, fim, fn, ent))
    return out


PLANOS = _planos(); INI = {p[0]: p[1] for p in PLANOS}; DUR = PLANOS[-1][2]

MAPA = [("cansado", "A01", "o José exausto no trabalho, a pilha de papel crescendo"), ("todos", "A01b", "o calendário virando SEG…DOM; a câmera fecha no rosto"),
        ("ideia", "B02", "a lâmpada acende sobre a cabeça dele"), ("clone", "B03", "uma cópia translúcida sai dele e vai embora"),
        ("internet", "C04", "o notebook no colo, a luz da tela"), ("cópias", "C04b", "o anúncio CÓPIAS HUMANAS PERFEITAS"),
        ("fortuna", "C05", "R$ 500.000,00, PAGAR, notas voando"), ("três", "C06", "cartela 3 DIAS DEPOIS"),
        ("clone", "C07", "a caixa abre e o clone sai acenando", 2), ("idênticos", "D08", "frente a frente, como no espelho"),
        ("aparência", "D09", "os dois rostos e o sinal de igual"), ("voz", "D10", "falam juntos, a mesma onda de voz"),
        ("andar", "D11", "andam lado a lado no mesmo passo"), ("rotina", "E12", "a lista ROTINA sendo marcada"),
        ("uniforme", "E13", "o uniforme passa para a mão do clone"), ("trabalhar", "E14", "o clone sai pela porta", 2),
        ("casa", "F15", "o José se joga no sofá"), ("dormindo", "F16", "dormindo no sofá; relógio 13:00"), ("videogame", "F17", "jogando, a TV com o jogo"),
        ("aproveitando", "F18", "esparramado, comendo e rindo"), ("perfeito", "F19", "joinha"), ("trabalhava", "G20", "o clone zera a pilha de papel"),
        ("problemas", "G21", "o gráfico sobe no quadro"), ("elogios", "G22", "o chefe aplaude; estrelas"), ("dias", "H23", "os dias passando na sala", 2),
        ("estranhas", "H24", "a câmera entra; ele estranha"), ("organizado", "I25", "✗ para o José, ✓ ORGANIZADO para o clone"),
        ("louça", "I26", "a pia: a louça brilhando"), ("arrumava", "I27", "o clone varrendo"), ("compras", "I28", "entra com a sacola"),
        ("especial", "I29", "as flores; corações"), ("importância", "J30", "o José jogando, dá de ombros"), ("chegou", "K31", "entra com o salgadinho"),
        ("abraçada", "K32", "os dois juntinhos no sofá; o saquinho cai"), ("sofá", "K32b", "o susto do José"), ("furioso", "L33", "vapor de raiva"),
        ("palhaçada", "L34", "grita de braços abertos, a câmera treme"), ("verdadeiro", "L34b", "a mão no peito"), ("respondeu", "M35", "ela se levanta"),
        ("amor", "M36", "fala com carinho"), ("trabalha", "M36b", "aponta o clone; ícone da pasta"), ("ajuda", "M36b", "ícone da vassoura"),
        ("atenção", "M36b", "ícone do coração"), ("destruído", "N37", "ombros caídos, nuvem de chuva"), ("expulsaria", "N38", "o balão: o clone sendo posto para fora"),
        ("acordou", "O39", "de manhã, acorda no sofá"), ("bilhete", "O40", "o bilhete na mesinha"), ("obrigado", "O41", "o bilhete lido linha a linha"),
        ("esposa", "O41b", "o susto lendo", 3), ("desesperado", "P42", "mãos na cabeça"), ("correu", "P43", "correndo na calçada"),
        ("promovido", "Q44", "o chefe aperta a mão do clone de terno; GERENTE; confete"), ("gerente", "Q44b", "o susto do José"),
        ("voltou", "R45", "volta andando, cabisbaixo"), ("malas", "R46", "as malas na calçada; o susto"), ("porta", "S47", "ela sai pelo portão"),
        ("escolhi", "S48", "vira as costas e entra"), ("acreditar", "T49", "olhar perdido, a folha voando"), ("janela", "T50", "o clone na varanda"),
        ("abraçado", "T51", "a esposa encosta nele; corações"), ("irmão", "T52", "acena lá de cima, gritando"), ("vida", "T52b", "o José arrasado lá embaixo", 2),
        ("pior", "U53", "sentado na mala; nuvem de chuva; a câmera se afasta"), ("emprego", "U54", "o crachá riscado", 2),
        ("família", "U55", "a casa e o coração riscados"), ("melhorada", "U55", "o clone brilha: VERSÃO MELHORADA")]


# ======================================================================= legendas
DESTAQUES = {"CANSADO", "IDEIA", "GENIAL", "CLONE", "INTERNET", "PERFEITAS", "FORTUNA", "TRÊS", "IDÊNTICOS", "APARÊNCIA", "VOZ", "ANDAR",
             "UNIFORME", "DORMINDO", "VIDEOGAME", "PERFEITO", "ELOGIOS", "ESTRANHAS", "ORGANIZADO", "LOUÇA", "COMPRAS", "ESPECIAL",
             "ABRAÇADA", "SOFÁ", "FURIOSO", "PALHAÇADA", "VERDADEIRO", "DESTRUÍDO", "EXPULSARIA", "BILHETE", "EMPREGO", "CASA", "ESPOSA",
             "DESESPERADO", "GERENTE", "MALAS", "CALÇADA", "ESCOLHI", "JANELA", "IRMÃO", "VIDA", "PIOR", "DECISÃO", "FAMÍLIA", "MELHORADA"}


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


def _item(cv, st, x, y, u, t):
    P = st["P"]; tipo, lado = st["item"]; dr = st["direcao"]
    try:
        hx, hy = P.G.encaixe_mundo(st["pose"], st["vista"], lado)
    except Exception:
        return
    mx, my = x + hx * u * dr, y + hy * u
    if tipo == "uniforme":
        G8.uniforme_dobrado(cv, mx, my + 0.05 * u, u)
    elif tipo in ("sacola", "salgadinho"):
        if tipo == "sacola":
            G8.sacola(cv, mx, my, u)
        else:
            cv.save(); cv.translate(mx, my); cv.rotate(-10 * dr)
            cv.drawRoundRect(skia.Rect.MakeXYWH(-0.2 * u, -0.05 * u, 0.4 * u, 0.5 * u), 0.05 * u, 0.05 * u, G8.pt(0xFFE8A020))
            cv.drawRoundRect(skia.Rect.MakeXYWH(-0.2 * u, -0.05 * u, 0.4 * u, 0.5 * u), 0.05 * u, 0.05 * u, G8.borda(0xFF8A5A10, 0.02 * u))
            cv.drawCircle(0, 0.2 * u, 0.1 * u, G8.pt(0xFFFFE680)); cv.restore()
    elif tipo == "flores":
        G8.flores(cv, mx, my, u, t)
    elif tipo == "bilhete":
        G8.bilhete(cv, [(mx - 0.3 * u, my - 0.45 * u), (mx + 0.25 * u, my - 0.5 * u), (mx + 0.3 * u, my + 0.05 * u), (mx - 0.25 * u, my + 0.1 * u)])
    elif tipo == "pizza":
        p = skia.Path(); p.moveTo(mx, my - 0.05 * u); p.lineTo(mx - 0.22 * u, my - 0.45 * u); p.quadTo(mx, my - 0.55 * u, mx + 0.22 * u, my - 0.45 * u); p.close()
        cv.drawPath(p, G8.pt(0xFFF2C14E)); cv.drawPath(p, G8.borda(0xFFC2782A, 0.02 * u))
        for a, b in ((-0.08, -0.35), (0.07, -0.4), (0.0, -0.25)):
            cv.drawCircle(mx + a * u, my + b * u, 0.035 * u, G8.pt(0xFFC23A2A))
    elif tipo == "vassoura":
        hx2, hy2 = P.G.encaixe_mundo(st["pose"], st["vista"], "e")
        G8.vassoura(cv, (mx, my), (x + hx2 * u * dr, y + hy2 * u), u, t)
    elif tipo == "notebook":
        pv = pelve_px(st, x, y, u * P.altura_H)
        G8.notebook(cv, pv[0], pv[1] - 0.12 * u, u)


def desenhar_ator(cv, st, x, y, tam, t):
    P = st["P"]; u = tam / P.altura_H; pose_ = dict(st["pose"]); dr = st["direcao"]
    cv.save()
    if st.get("clip_linha") is not None:
        (ax, ay), (bx, by) = st["clip_linha"]; m = (by - ay) / (bx - ax) if abs(bx - ax) > 1e-6 else 0.0
        pth = skia.Path(); pth.moveTo(-9999, -99999); pth.lineTo(9999, -99999)
        pth.lineTo(9999, ay + m * (9999 - ax)); pth.lineTo(-9999, ay + m * (-9999 - ax)); pth.close()
        cv.clipPath(pth, doAntiAlias=True)
    elif st.get("clip_y") is not None:
        cv.clipRect(skia.Rect.MakeLTRB(-9999, -9999, 9999, st["clip_y"]))
    if st.get("incl"):
        px, py = pelve_px(st, x, y, tam); cv.translate(px, py); cv.rotate(st["incl"] * dr); cv.translate(-px, -py)
    alfa = st.get("alfa", 1.0); fant = st.get("fantasma")
    camada = alfa < 0.999 or fant
    if camada:
        cv.saveLayerAlpha(None, int(255 * (fant if fant else alfa)))
    _rig(cv, dict(st), x, y, tam, pose_)
    if fant:     # cópia translúcida: azulada, como um holograma
        p = skia.Paint(BlendMode=skia.BlendMode.kSrcATop, Color=G8.CIANO); p.setAlphaf(0.45); cv.drawRect(skia.Rect.MakeXYWH(-9999, -9999, 99999, 99999), p)
    if st.get("item"):
        _item(cv, st, x, y, u, t)
    if st.get("controle") and st["vista"] in ("frente", "tres_quartos"):
        # o controle vai entre as mãos de verdade (o corpo do elenco v2 é mais largo que o do EP02): centro e largura do vão
        (ax, ay), (bx, by) = (P.G.encaixe_mundo(st["pose"], st["vista"], l) for l in "de")
        esc = max(0.8, min(1.6, abs(bx - ax) / 0.40))
        ang = math.degrees(math.atan2((by - ay), (bx - ax) * dr)) if abs(bx - ax) > 1e-3 else 0.0
        PO.controle(cv, x + (ax + bx) / 2 * u * dr, y + (ay + by) / 2 * u, u * esc, ang)
    if camada:
        cv.restore()
    cv.restore()


def cena_canvas(Pc, est, t):
    atores = [(st, *proj_ator(Pc, st)) for st in est.get("atores", [])]
    ordem = sorted(atores, key=lambda r: -r[1][2])

    def desenhar(cv, proj):
        X = Ctx(Pc, None, est, proj=proj).em(cv)
        if est.get("tv"):
            img = G8.tv_jogo(est["tv"][1]); cantos = []
            for c in TV_CANTOS:
                a, b, _ = proj(*ET.projetar(Pc, c)); cantos.append((a, b))
            GF.warp_tela(cv, img, cantos, brilho=1.0)
        for f in est.get("objs", []):
            f(cv, X)
        for st, pe, tp in ordem:
            x, y, _ = proj(*pe); _, yt, _ = proj(*tp)
            if st.get("clip_z") is not None:
                # o corpo some abaixo do CORRIMÃO DA FRENTE (a grade fica entre a câmera e o personagem)
                pos = V(st["pos"], float); xc = st.get("clip_x", pos[0])
                _, yc, _ = proj(*ET.projetar(Pc, (xc, pos[1], st["clip_z"]))); st["clip_y"] = yc
                if st.get("clip_x") is not None:      # o corrimão aparece inclinado na perspectiva: o corte segue a linha dele
                    a = proj(*ET.projetar(Pc, (xc, pos[1] - 0.5, st["clip_z"]))); b = proj(*ET.projetar(Pc, (xc, pos[1] + 0.5, st["clip_z"])))
                    st["clip_linha"] = ((a[0], a[1]), (b[0], b[1]))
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
        if st.get("incl"):
            px, py = pelve_px(st, x, y, tam); a = math.radians(st["incl"] * st["direcao"])
            hx, hy = x, y - (P.altura_H - 0.5 - st["pose"].get("raiz", [0, 0])[1]) * u
            ddx, ddy = hx - px, hy - py; hx, hy = px + ddx * math.cos(a) - ddy * math.sin(a), py + ddx * math.sin(a) + ddy * math.cos(a)
        else:
            hx, hy = x, y - (P.altura_H - 0.5 - st["pose"].get("raiz", [0, 0])[1]) * u
        return hx + dx * u, hy + dy * u, u


def sombras(cv, Pc, camr, est):
    for st in est.get("atores", []):
        if st.get("clip_z") is not None or st.get("deitado"):
            continue
        alt = AE.altura(st["P"]); pos = V(st["pos"], float)
        x, y = AT.tela(Pc, camr, ET.projetar(Pc, (pos[0], pos[1], pos[2]))); _, yt = AT.tela(Pc, camr, ET.projetar(Pc, (pos[0], pos[1], pos[2] + alt))); tam = y - yt
        a = int(110 * st.get("alfa", 1.0) * (0.5 if st.get("fantasma") else 1.0))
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
    if est.get("luz_vermelha"):
        cv.drawRect(skia.Rect.MakeWH(OW, OH), GF.pt(0xFFFF2E3A, 0.10 * est["luz_vermelha"]))
    for f in est.get("fx", []):
        f(cv, X)


# Olho branco arregalado ("surpresa", "medo") SÓ em susto ou espanto (diretor, 03/12/2026); o QA reprova fora destes planos
SUSTO = {"C07": "a caixa se abre e sai um clone dele", "K32b": "encontra a esposa abraçada com o clone",
         "O41b": "lê no bilhete que o clone vai ficar com a esposa", "Q44b": "descobre que o clone virou gerente",
         "R46": "encontra as malas na calçada"}
# Atuação por plano (ATUACAO=natural: pose a pose, nas batidas da fala). Tupla = um tipo por ator; None = o gesto do plano já é a atuação
MOV = {"E12": ("inquieto", None), "D08": None, "I25": (None, None), "M35": (None, "inquieto"), "S47": (None, "inquieto"),
       "G22": ("inquieto", None), "T51": ("inquieto", None)}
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


def estado(n):
    t = n / FPS; pid, ini, fim, fn, ent = plano_em(t); tl = t - ini
    est = fn(tl, fim - ini); est.update(id=pid, tl=tl, entrada=ent, t=t, dur=fim - ini)
    tipos = MOV.get(pid, MOV.get(SUBS.get(pid)))
    if tipos:
        for i, st in enumerate(est.get("atores", [])):
            tipo = tipos[i] if isinstance(tipos, tuple) else tipos
            if tipo is None or i >= len(est["atores"]):
                continue
            if st.get("incl") is None and st["pos"][2] < 0.2:
                gi, gf = grupo(pid)
                st["pose"] = AN.atuar(st["P"], st["pose"], st["vista"], tipo, t, gi, gf, PAL_INI, i)
    for st in est.get("atores", []):     # nenhum braço cruzando: a mão que passa do meio do corpo volta para o próprio lado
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
    if est.get("hora") == "noite":
        kw["ceu_extra"] = lambda L: L * np.array([0.10, 0.13, 0.24], np.float32)
    rosto_y = None
    if perto is not None or est.get("objs") or est.get("tv"):
        kw.update(personagem=des, profundidade_personagem=(perto if perto is not None else 0.05))
    if perto is not None:
        st0 = min(atores, key=lambda r: r[1][2])[0]
        kw["tom_personagem"] = X1.fazer_tom({"pe_mundo": list(map(float, st0["pos"])), "altura_m": AE.altura(st0["P"])})
        _, rosto_y, _ = cabeca_tela(Pc, camr, st0)
    img = np.ascontiguousarray(AT.compor(Pc, camr, **kw))
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.drawImage(GF.skimg(img), 0, 0)
    sombras(cv, Pc, camr, est)
    extras(cv, Pc, camr, est, tl, t)
    return GF.snap(s), rosto_y


def quadro(n):
    est = estado(n); tl, t = est["tl"], est["t"]; rosto_y = None
    if est.get("insert"):
        img = est["insert"](t)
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
