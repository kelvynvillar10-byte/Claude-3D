#!/usr/bin/env python3
"""EP09 — "E se você acordasse sabendo quantos dias ainda tem de vida?": decupagem, animação e composição (motor do EP08, padrão do canal).

Padrão do diretor (03/12/2026), ligado aqui com setdefault: ELENCO=v2 (elenco v2.1), ATUACAO=natural (pose a pose, sem tremor,
nenhum braço cruzando), LUZ=ref (luz das referências).
Personagens em `personagens/elenco_v2/elenco_ep09.py` (PROPOSTA): o Lucas (de pijama ou de roupa da rua), o senhor, a mãe e o pai.
As pessoas na rua reaproveitam o elenco do EP08 (sem fala, só como passantes).
Regras permanentes: olho branco arregalado só nos planos da lista SUSTO; mão nunca dobrada por cima das costas; caminhada de PERFIL.
O NÚMERO vermelho sobre a cabeça é grafismo 2D (graficos_ep09.numero), desenhado depois da composição; no banheiro ele aparece
no REFLEXO (o espelho recebe o reflexo projetado pela câmera, ver reflexo()).
Uso: cenas_ep09.py [--png pasta --quadros ID,ID:s,N...] | [--seg arq --de N --ate M] | (sem argumentos: vídeo sem áudio)
"""
import os
os.environ.setdefault("ELENCO", "v2"); os.environ.setdefault("ATUACAO", "natural"); os.environ.setdefault("LUZ", "ref")
import copy, json, math, re, subprocess, sys, time
from pathlib import Path
import numpy as np, cv2, skia

AQUI = Path(__file__).resolve().parent; P_ = AQUI.parent; RAIZ = P_.parents[1]
for sub in ("", "cenografia/testes", "personagens/heitor/extensoes/x1_tom_de_luz", "producoes/ep02_presente_videogame/codigo",
            "personagens/criancas", "personagens/elenco_v2", "producoes/ep08_clone/codigo"):
    sys.path.insert(0, str(RAIZ / sub))
sys.path.insert(0, str(AQUI))
import atores_ep02 as AE, graficos_ep02 as GF                                           # noqa: E402
import graficos_ep08 as G8, graficos_ep09 as G9, placas_ep09 as PL                         # noqa: E402
import e10_testes as ET, tom_de_luz as X1                                                 # noqa: E402
import atuacao_natural as AN, elenco_ep08 as E8, elenco_ep09 as E9                        # noqa: E402
from cenografia.nucleo.compositor import Placa                                            # noqa: E402

AT, PO = AE.AT, AE.PO
LU, LP = E9.carregar("lucas"), E9.carregar("lucas_pijama")
SE, MA, PA = E9.carregar("senhor"), E9.carregar("mae"), E9.carregar("pai")
JC, ES, CH = E8.carregar("jose_casa"), E8.carregar("esposa"), E8.carregar("chefe")      # passantes na rua
TODOS = (LU, LP, SE, MA, PA, JC, ES, CH)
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
NARR = RAIZ / "narracao" / "edicoes" / "ep09_narracao_eleven"
PAL = json.loads((NARR / "voz_palavras.json").read_text()); PAL = PAL["palavras"] if isinstance(PAL, dict) else PAL; FIM_VOZ = PAL[-1]["fim"]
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
    if est.get("artificial") is not None:     # sala de jantar: a luminária pendente fica perto da mesa e estoura o amarelo
        pesos["artificial"] = est["artificial"]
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


def sentado(P, extra=None):
    def f(v, t):
        p = PO.sentado(P, v); p.update(extra or {}); return p
    return f


def beira(P, v="perfil", assento_m=0.52):
    """Sentado na beira da cama (como no EP05): de PERFIL, a pelve na altura do colchão e os pés no chão."""
    p = PO.sentado(P, v); u = AE.altura(P) / P.altura_H
    if v == "perfil":
        p["raiz"] = [0.0, P.H.PROP["barra_camisa"] - assento_m / u]
    return p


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



# ======================================================================= EP09: lugares e auxiliares
GAB_SENTADO = (0.0, 1.38, 0.0)
TV_CANTOS = [(-0.613, 2.128, 1.393), (0.613, 2.128, 1.393), (0.613, 2.128, 0.707), (-0.613, 2.128, 0.707)]
CALCADA_X = -5.6
R_C1 = V((-0.70, 0.72, 0.0)) / np.linalg.norm((-0.70, 0.72))
C_C1 = V((0.55, 0.2, 0.0))
ESPELHO = [(-0.32, 1.386, 2.0), (0.32, 1.386, 2.0), (0.32, 1.386, 1.2), (-0.32, 1.386, 1.2)]; Y_ESP = 1.386
PIA = (-0.1, 0.6, 0.0)                 # Lucas diante da pia (BAN_a, de costas para a câmera)
CAMA = (1.0, 0.85, 0.43)               # Lucas deitado (pelve), cabeça para a cabeceira (y 1,85)
BEIRA = (0.5, 0.65, 0.0)              # Lucas sentado na beira da cama (pés no chão)
# Banco virado para +x: na BANCO_a ele fica DE FRENTE para a câmera; na BANCO_b, de frente para a diagonal direita da tela.
# Sentar só se lê de PERFIL no rig (de frente a coxa não aparece): na BANCO_b os dois sentam de perfil OLHANDO PARA A FRENTE DO
# BANCO (direita da tela), o senhor à direita e o Lucas à esquerda (olhando para ele); na BANCO_a só closes do senhor de frente,
# da cintura para cima (o encosto atrás das costas).
SE_BANCO = (-5.34, 13.72, 0.15); LU_BANCO = (-5.5, 13.07, 0.15)     # lado a lado (0,65 m), quase à mesma distância da câmera       # sentados de perfil sobre o assento (BANCO_b)
BANCO_SE = (-5.36, 13.85, 0.15)                                        # o senhor de frente no assento (closes na BANCO_a)
# banco_praca (ambientacao.py) girado 180° em (-5.5, 13.3, 0.15): assento x -5.26…-5.62, y 12.35…14.25, tampo a 0,47 m da calçada
ASSENTO_BANCO = 0.47
MESA = {"mae": (-0.55, 0.80, 0.0), "lucas": (0.0, 0.80, 0.0), "pai": (0.55, 0.80, 0.0)}
R_JC = V((0.605, 0.796, 0.0)); F_JC = V((-0.796, 0.605, 0.0)); C_JC = V((-0.3, -0.42, 0.0))   # JAN_c: direita da tela e frente
N0 = 27394


def par_c1(s, z=0.0):
    return C_C1 + R_C1 * s + [0, 0, z]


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


def maos_cabeca(P, v, t, k=1.0, base=None):
    p = pose(P, v, t, base=base, cabeca=-4 * k)
    if k <= 0:
        return p
    f = pose(P, v, t, base=base); hH = P.altura_H
    for l in "de":
        sx = -P.G.lado_tela(v, l)
        P.G.ik_braco(f, v, l, (sx * 0.70, -(hH - 0.2) + (base["raiz"][1] if base else 0.0)), cotovelo=None)
        for j in (f"braco_{l}", f"antebraco_{l}"):
            p[j] = p.get(j, 0.0) + (f[j] - p.get(j, 0.0)) * k
        p[f"dedos_{l}"] = P.G.mao("aberta")
    return p


def mao_peito(P, v, t, k=1.0):
    p = pose(P, v, t)
    if k <= 0:
        return p
    hH = P.altura_H; sx = -P.G.lado_tela(v, "d")
    alvo = (sx * 0.22, -(P.H.PROP["ombro"] - 0.6))
    P.G.ik_braco(p, v, "d", (lerp(sx * 0.6, alvo[0], k), lerp(-hH * 0.45, alvo[1], k)), cotovelo=None)
    p["dedos_d"] = P.G.mao("aberta"); return p


_ABRE_MAO = {}


def mao_a_frente(P, p, v, k, ante=-100.0, esc=0.5, lado="d"):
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


def deitar(st, giro):
    P = st["P"]; u = AE.altura(P) / P.altura_H
    st["incl"] = giro; k = abs(math.sin(math.radians(giro)))
    st["pos"] = V(st["pos"], float) - [0, 0, (P.H.PROP["barra_camisa"] - st["pose"].get("raiz", [0, 0])[1] - 0.32) * u * k]
    st["deitado"] = k; return st


def acena(P, alto=1.0, base=None):
    return lambda v, t, tl_: pose(P, v, t, base=base, braco_d=135 * alto + 15 * math.sin(tl_ * 9), antebraco_d=25, dedos_d=P.G.mao("aberta"))


def num_na_tela(cv, x, y, u, valor, caixa=None):
    """O número sempre inteiro na tela (ou na caixa x0, y0, x1, y1), abaixo da marca d'água: encolhe se for largo demais e
    desce/desliza se sair pela borda."""
    W, H = OW, OH      # coordenadas de TELA (no espelho, reflexo() converte a camada para a tela antes)
    x0, y0, x1, y1 = 0.06 * W, 0.085 * H, 0.94 * W, H
    if caixa is not None:
        x0, y0, x1, y1 = max(x0, caixa[0] + 0.03 * W), max(y0, caixa[1] + 0.02 * H), min(x1, caixa[2] - 0.03 * W), min(y1, caixa[3])
    txt = valor if isinstance(valor, str) else G9.fmt(valor); larg = skia.Font(G9.ROBOTO, 62).measureText(txt) / 100.0   # largura por u
    u = min(u, 0.95 * (x1 - x0) / max(0.01, larg), 0.16 * H)
    y = max(y, y0 + 0.4 * u); x = min(max(x, x0 + larg * u / 2), x1 - larg * u / 2)
    return x, y, u


def NUM(est, i, valor, tl, k=1.0, sub=None, apaga=0.0, glitch=0.0, rotulo=False, dy=-1.15, alfa=1.0):
    """O número vermelho sobre a cabeça do ator i."""
    def f(cv, X):
        if alfa < 1.0:
            cv.saveLayerAlpha(None, int(255 * alfa))
        x, y, u = X.cabeca(i, 0.0, dy)
        x, y, u = num_na_tela(cv, x, y, u, valor)
        G9.numero(cv, x, y, u, valor, k, tl, sub=sub, apaga=apaga, glitch=glitch, rotulo=rotulo)
        if alfa < 1.0:
            cv.restore()
    return fx(est, f)


def contagem_lucas(t):
    return G9.contagem(86399 - (t - INI.get("C08", 0.0)))


def reflexo(est, st=None, rosto=None, num=None, tl=0.0, sub=None, apaga=0.0, glitch=0.0, msg=None, num_k=1.0):
    """O espelho do banheiro: o reflexo do Lucas (posição espelhada no plano do espelho, projetada pela câmera), o número
    sobre a cabeça do reflexo e a mensagem escrita — tudo recortado no vidro, atrás do Lucas de verdade."""
    def f(cv, X):
        cantos = [X.tela(c) for c in ESPELHO]
        clip = skia.Path(); clip.moveTo(*cantos[0])
        for c in cantos[1:]:
            clip.lineTo(*c)
        clip.close()
        cv.save(); cv.clipPath(clip, doAntiAlias=True)
        # a camada dos personagens está em pixels da PLACA (a projeção já inclui zoom e pan); a tela é o recorte central
        # OW×OH dela. Número e mensagem são compostos em pixels da TELA (inteiros no quadro, longe da marca d'água).
        ox, oy = (X.Pc.W - OW) / 2, (X.Pc.H - OH) / 2; ex = ey = 1.0
        M = skia.Matrix.Translate(ox, oy)                                             # tela → camada
        a_tela = lambda px, py: (px - ox, py - oy)
        ct = [a_tela(*c) for c in cantos]
        xs = [c[0] for c in ct]; ys = [c[1] for c in ct]; caixa = (min(xs), min(ys), max(xs), max(ys))
        if st is not None:
            P = st["P"]; pos = V(st["pos"], float); p2 = (pos[0], 2 * Y_ESP - pos[1], pos[2])
            s2 = dict(st); s2["pos"] = p2
            s2["vista"] = {"costas": "frente", "frente": "costas"}.get(st["vista"], st["vista"])
            s2["direcao"] = -st["direcao"] if st["vista"] in ("perfil", "tres_quartos") else st["direcao"]
            if rosto is not None:
                s2["rosto"] = rosto
            if s2["vista"] == "frente":      # os braços do de-costas valem para o de-frente com o sinal trocado (pose() espelha)
                s2["pose"] = dict(st["pose"])
                for l in "de":
                    for j in ("braco", "antebraco"):
                        if f"{j}_{l}" in s2["pose"]:
                            s2["pose"][f"{j}_{l}"] = -s2["pose"][f"{j}_{l}"]
            alt = AE.altura(P); x, y = X.tela(p2); _, yt = X.tela((p2[0], p2[1], p2[2] + alt)); tam = y - yt
            desenhar_ator(cv, s2, x, y, tam, 0.0)
            u = tam / P.altura_H; hy = y - (P.altura_H - 0.5 - s2["pose"].get("raiz", [0, 0])[1]) * u
            topo_cabeca = hy - 0.62 * u
            if num is not None:
                xt, yt_ = a_tela(x, hy - 1.15 * u); nx, ny, nu = num_na_tela(cv, xt, yt_, u / ey, num, caixa=caixa)
                cv.save(); cv.concat(M); G9.numero(cv, nx, ny, nu, num, num_k, tl, sub=sub, apaga=apaga, glitch=glitch); cv.restore()
        cv.drawPath(clip, G9.pt(0xFFDDEEF2, 0.10))
        if msg is not None:   # a mensagem no vapor, na parte visível do vidro acima da cabeça do reflexo
            cv.save(); cv.concat(M)
            G9.mensagem_espelho(cv, caixa, msg, tl, base=a_tela(0, topo_cabeca)[1] if st is not None else None)
            cv.restore()
        cv.restore()
    return obj(est, f)


# ======================================================================= planos
# 1. o gancho
def A01(tl, d):   # "E se amanhã, ao acordar,": o Lucas dormindo; amanhece; abre os olhos em "acordar"
    Pc = placa("QUA_a"); ta = wl("A01", "acordar")
    trj = tr(LP, Pc, CAMA, "perfil", 1, "dormindo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(LP, v, t, braco_d=10, antebraco_d=-20, braco_e=-6, antebraco_e=15, coxa_d=-8, canela_d=12,
                                                             tronco=1.5 * math.sin(tl_ * 2.2)), ease=0.05)
    trj.rosto(0.0, "dormindo").rosto(ta + 0.1, "sonolento").rosto(ta + 0.7, "curioso", (0.0, -0.6))
    st = deitar(ator(trj, tl), -90)
    est = dict(placa="QUA_a", cam=cam(Pc, (1.0, 1.32, 0.7), tl, d, 1.15, 1.4, curva=suave), atores=[st], hora="manha")
    if tl < ta:
        fx(est, lambda cv, X: G8.zzz(cv, *X.cabeca(0, 0.3, -0.4), tl))
    return est


def A02(tl, d):   # "você descobrisse exatamente quantos dias ainda tem de vida?": o rosto no espelho; o número aparece tremendo
    Pc = placa("BAN_b"); te = wl("A02", "exatamente"); td = wl("A02", "dias")
    trj = tr(LP, Pc, (0.0, 0.55, 0.0), "frente", 1, "curioso")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(LP, v, t, cabeca=-6 * suave(min(1.0, max(0.0, (tl_ - te) / 0.4)))), ease=0.2)
    trj.rosto(0.0, "sonolento").rosto(te - 0.2, "curioso", (0.0, -0.8))
    est = dict(placa="BAN_b", cam=cam(Pc, (0.0, 0.55, 1.72), tl, d, 1.0, 1.15, curva=suave), atores=[ator(trj, tl)], hora="manha")
    return NUM(est, 0, N0, tl, k=min(1.0, max(0.0, (tl - te) / 0.3)), glitch=max(0.0, 1 - (tl - te) / 0.8), rotulo=tl > td)


def B03(tl, d):   # "Parece uma vantagem, né?": de roupa da rua, joinha convencido; o número brilha
    Pc = placa("C1_geral")
    trj = tr(LU, Pc, C_C1, "frente", 1, "convencido")
    trj.faz(tipo="funcao", t0=0.15, fn=lambda v, t, tl_: pose(LU, v, t, braco_d=55 * suave(tl_ / 0.3), antebraco_d=100 * suave(tl_ / 0.3), dedos_d=LU.G.mao("joinha")), ease=0.2)
    trj.rosto(0.0, "convencido").rosto(0.6, "sorriso")
    est = dict(placa="C1_geral", cam=cam(Pc, C_C1 + [0, 0, 1.25], tl, d, 1.7, 1.9), atores=[ator(trj, tl)])
    fx(est, lambda cv, X: GF.brilhos(cv, *X.cabeca(0, 0.0, 0.8)[:2], 360, tl, n=12))
    return NUM(est, 0, N0, tl)


def B04(tl, d):   # "Mas talvez fosse a pior coisa que poderia acontecer com você.": olha para cima; o sorriso some; a cor vai embora
    Pc = placa("C1_geral"); tp = wl("B04", "pior")
    trj = tr(LU, Pc, C_C1, "frente", 1, "sorriso")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(LU, v, t, cabeca=-10 * suave(min(1.0, tl_ / 0.6)), braco_d=8, braco_e=-8), ease=0.3)
    trj.rosto(0.0, "sorriso", (0.0, -0.8)).rosto(0.5, "curioso", (0.0, -0.9)).rosto(tp, "preocupado", (0.0, -0.9))
    est = dict(placa="C1_geral", cam=cam(Pc, C_C1 + [0, 0, 1.45], tl, d, 2.1, 2.6, curva=suave), atores=[ator(trj, tl)], dessatura=0.6 * suave(min(1.0, tl / d)))
    return NUM(est, 0, N0, tl)


# 2. a descoberta
def C05(tl, d):   # "Era uma manhã normal quando Lucas acordou": manhã, o sol entra; em "acordou" abre os olhos e se espreguiça deitado
    Pc = placa("QUA_a"); ta = wl("C05", "acordou")
    trj = tr(LP, Pc, CAMA, "perfil", 1, "dormindo")
    esp = lambda tl_: math.sin(math.pi * min(1.0, max(0.0, (tl_ - ta - 0.1) / 0.9)))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(LP, v, t, braco_d=10 + 140 * esp(tl_), antebraco_d=-20 + 20 * esp(tl_), braco_e=-6, antebraco_e=15,
                                                             coxa_d=-8, canela_d=12, tronco=1.5 * math.sin(tl_ * 2.2)), ease=0.05)
    trj.rosto(0.0, "dormindo").rosto(ta, "sonolento").rosto(ta + 0.5, "neutro")
    st = deitar(ator(trj, tl), -90)
    est = dict(placa="QUA_a", cam=cam(Pc, (1.0, 1.25, 0.72), tl, d, 1.0, 1.1), atores=[st], hora="manha")
    fx(est, lambda cv, X: GF.relogio_digital(cv, "07:00", OW * 0.74, OH * 0.2, k=tl / 0.3, tam=100))
    if tl < ta:
        fx(est, lambda cv, X: G8.zzz(cv, *X.cabeca(0, 0.3, -0.4), tl))
    return est


def C06(tl, d):   # "foi até o banheiro": entra pela porta e anda de perfil até a pia
    Pc = placa("BAN_c"); ini = V((-0.95, -0.75, 0.0)); r = V((0.0, 1.0, 0.0))
    trj = tr(LP, Pc, ini, "perfil", 1, "sonolento")
    trj.faz(tipo="andar", t0=0.0, dur=d + 0.3, vista="perfil", eixo_vet=r, sentido=1)
    return dict(placa="BAN_c", cam=cam(Pc, lambda s: ini + r * AE.vel(LP, "caminhada") * s + [0, 0, 1.2], tl, d, 1.15, 1.25, atraso=0.2),
                atores=[ator(trj, tl)], hora="manha")


def _pia(tl, rosto_refl, molha=None):
    trj = tr(LP, placa("BAN_a"), PIA, "costas", 1, None)
    if molha is not None:      # lava o rosto: debruça na pia e volta
        trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(LP, v, t, tronco=-18 * (1 - suave(min(1.0, max(0.0, (tl_ - molha) / 0.4)))),
                                                                 cabeca=-10 * (1 - suave(min(1.0, max(0.0, (tl_ - molha) / 0.4)))),
                                                                 braco_d=10, antebraco_d=22, braco_e=-10, antebraco_e=-22), ease=0.2)   # de costas o sinal dos braços inverte
    return trj


def C07(tl, d):   # "e percebeu algo estranho.": lava o rosto; levanta a cabeça devagar e estranha o que vê no espelho
    Pc = placa("BAN_a"); te = wl("C07", "estranho")
    trj = _pia(tl, None, molha=te - 0.35)
    st = ator(trj, tl)
    est = dict(placa="BAN_a", cam=cam(Pc, (0.0, 1.2, 1.55), tl, d, 1.25, 1.4), atores=[st], hora="manha")
    ros = "neutro" if tl < te else "curioso"
    reflexo(est, st, rosto=ros, tl=tl)
    if tl > te:      # um brilho vermelho começa a aparecer no alto do espelho
        fx(est, lambda cv, X: cv.drawCircle(*X.tela((-0.02, Y_ESP, 1.95)), 90, G9.pt(G9.VERMELHO, 0.22 * suave(min(1.0, (tl - te) / 0.5)), MaskFilter=G9._blur(40))))
    return est


def C08(tl, d):   # "Um número vermelho flutuava sobre sua cabeça.": no espelho, o número aparece sobre a cabeça do reflexo; o susto
    Pc = placa("BAN_a"); tn = wl("C08", "número"); tv = wl("C08", "vermelho")
    trj = tr(LP, Pc, PIA, "costas", 1, None)
    trj.faz(tipo="funcao", t0=tv, fn=lambda v, t, tl_: pose(LP, v, t, braco_d=25, antebraco_d=25, braco_e=-25, antebraco_e=-25, raiz=[0.0, 0.04], tronco=4), ease=0.12)
    st = ator(trj, tl)
    est = dict(placa="BAN_a", cam=cam(Pc, (-0.05, 1.3, 1.75), tl, d, 1.6, 1.85, curva=saida), atores=[st], hora="manha", tremida=(tv, tv + 0.2), tremida_forca=0.4)
    return reflexo(est, st, rosto="curioso" if tl < tv else "surpresa", num=N0, tl=tl, num_k=min(1.0, max(0.0, (tl - tn) / 0.35)),
                   glitch=max(0.0, 1 - (tl - tn) / 0.9))


def C09(tl, d):   # (pausa) "27. 394.": de frente, olhando para cima, sem acreditar; o número entra em duas partes
    Pc = placa("BAN_b"); t27 = wl("C09", "27"); t394 = wl("C09", "394")
    trj = tr(LP, Pc, (0.0, 0.55, 0.0), "frente", 1, "surpresa")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(LP, v, t, cabeca=-8, raiz=[0.0, 0.03]), ease=0.2)
    trj.rosto(0.0, "surpresa", (0.0, -0.9))
    est = dict(placa="BAN_b", cam=cam(Pc, (0.0, 0.55, 1.8), tl, d, 1.0, 1.2, curva=suave), atores=[ator(trj, tl)], hora="manha")
    txt = "" if tl < t27 else ("27." if tl < t394 else "27.394")
    if txt:
        NUM(est, 0, txt, tl, k=min(1.0, (tl - t27) / 0.25), rotulo=tl > t394 + 0.3)
    return est


def D10(tl, d):   # "No começo, achou que estava ficando maluco.": as mãos na cabeça, balança a cabeça; interrogações
    Pc = placa("BAN_b"); tm = wl("D10", "maluco")
    trj = tr(LP, Pc, (0.0, 0.55, 0.0), "frente", 1, "aflito")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(maos_cabeca(LP, v, t, suave(tl_ / 0.3)), cabeca=8 * math.sin(tl_ * 5.5) * suave(min(1.0, tl_ / 0.5))), ease=0.1)
    est = dict(placa="BAN_b", cam=cam(Pc, (0.0, 0.55, 1.62), tl, d, 0.95, 1.05), atores=[ator(trj, tl)], hora="manha")
    fx(est, lambda cv, X: G9.interrogacoes_lados(cv, *X.cabeca(0, 0.0, 0.0)[:2], X.cabeca(0)[2], tl, min(1.0, max(0.0, (tl - tm + 0.3) / 0.3))))
    return NUM(est, 0, N0, tl)


def D11(tl, d):   # "Mas então percebeu que o número diminuía toda vez que um segundo passava.": no espelho, a contagem de segundos descendo
    Pc = placa("BAN_a"); td = wl("D11", "diminuía")
    trj = tr(LP, Pc, PIA, "costas", 1, None)
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(LP, v, t, tronco=-8 * suave(min(1.0, tl_ / 0.6)), cabeca=-6, braco_d=8, braco_e=-8), ease=0.3)
    st = ator(trj, tl); t = INI["D11"] + tl
    est = dict(placa="BAN_a", cam=cam(Pc, (-0.05, 1.3, 1.9), tl, d, 1.75, 2.1, curva=suave), atores=[st], hora="manha")
    reflexo(est, st, rosto="curioso", num=N0, tl=tl, sub=contagem_lucas(t) if tl > td - 0.3 else None)
    if tl > td:
        def m1(cv, X):
            x, y = X.tela((-0.05, Y_ESP, 2.0)); G9.menos_um(cv, x + 120, y + 40, 260, (t % 1.0) / 0.8)
        fx(est, m1)
    return est


def D11b(tl, d):  # "segundo passava": o número de perto e o relógio dos segundos ao lado
    Pc = placa("BAN_b"); t = INI["D11b"] + tl
    trj = tr(LP, Pc, (0.0, 0.55, 0.0), "frente", 1, "curioso")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t_, tl_: pose(LP, v, t_, cabeca=-8), ease=0.2)
    trj.rosto(0.0, "curioso", (0.0, -0.9))
    est = dict(placa="BAN_b", cam=cam(Pc, (0.0, 0.55, 1.82), tl, d, 1.2, 1.35), atores=[ator(trj, tl)], hora="manha")
    NUM(est, 0, N0, tl, sub=contagem_lucas(t))
    return fx(est, lambda cv, X: G9.relogio_seg(cv, OW * 0.83, OH * 0.37, 95, t, min(1.0, tl / 0.25)))


# 3. não era o único
def E12(tl, d):   # "Ele pesquisou na internet": sentado na beira da cama, o celular na mão
    Pc = placa("QUA_b")
    trj = tr(LP, Pc, BEIRA, "perfil", -1, "curioso", base=lambda v, t: beira(LP, v))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: mao_a_frente(LP, pose(LP, v, t, base=beira(LP, v), cabeca=10), v, 1.0, ante=-95.0), ease=0.25)
    trj.rosto(0.0, "curioso", (0.2, 0.6))
    est = dict(placa="QUA_b", cam=cam(Pc, (0.45, 0.65, 1.12), tl, d, 1.5, 1.62), atores=[ator(trj, tl, item=("celular", "d"))], hora="manha", leg_fixo=0.87)   # a legenda abaixo do celular
    return NUM(est, 0, N0 - 1, tl)


def E12b(tl, d):  # "e descobriu que não era o único.": a busca e as manchetes
    return dict(insert=lambda t: G9.insert_busca(t, tl / d))


PASSANTES = None


def _passantes(Pc, tl, d, parar=None, z=0.15):
    """Três pessoas na calçada, de perfil, cada uma com seu número; olham para cima."""
    sts = []
    for P, y0, vel, num in ((JC, 5.6, 1.0, 15110), (ES, 6.9, 0.95, 22480), (CH, 8.6, -1.0, 8902)):
        sen = 1 if vel > 0 else -1; ini = V((CALCADA_X + (0.25 if sen < 0 else -0.1), y0, z))
        trj = tr(P, Pc, ini, "perfil", sen, "curioso")
        if parar is None:
            trj.faz(tipo="andar", t0=0.0, dur=d + 0.5, vista="perfil", eixo_vet=V((0.0, 1.0, 0.0)), sentido=sen)
        else:
            trj.faz(tipo="funcao", t0=0.0, fn=(lambda P_: (lambda v, t, tl_: pose(P_, v, t, cabeca=-10)))(P), ease=0.2)
        trj.rosto(0.0, "curioso", (0.0, -0.8))
        sts.append((ator(trj, tl), num))
    return sts


def E13(tl, d):   # "Todas as pessoas": na rua, cada pessoa com o seu número
    Pc = placa("CASA_a")
    sts = _passantes(Pc, tl, d)
    est = dict(placa="CASA_a", cam=cam(Pc, (CALCADA_X, 7.2, 1.3), tl, d, 0.95, 1.05), atores=[s for s, _ in sts], hora="manha")
    for i, (_, num) in enumerate(sts):
        NUM(est, i, num, tl, k=min(1.0, max(0.0, (tl - 0.15 - i * 0.2) / 0.3)))
    return est


def E13b(tl, d):  # "do mundo estavam vendo a mesma coisa.": o globo, números pipocando
    return dict(insert=lambda t: G9.insert_mundo(t, tl / d))


def E14(tl, d):   # "O número mostrava exatamente quantos dias": as pessoas param e olham para cima; DIAS sob cada número
    Pc = placa("CASA_a")
    sts = _passantes(Pc, tl, d, parar=True)
    est = dict(placa="CASA_a", cam=cam(Pc, (CALCADA_X, 7.2, 1.55), tl, d, 1.15, 1.35, curva=suave), atores=[s for s, _ in sts], hora="manha")
    for i, (_, num) in enumerate(sts):
        NUM(est, i, num, tl, rotulo=True)
    return est


def E14b(tl, d):  # "cada pessoa ainda tinha de vida.": a ampulheta, DIAS DE VIDA
    return dict(insert=lambda t: G9.insert_dias(t, tl / d))


# 4. o desespero e a lista
def F15(tl, d):   # "Lucas ficou desesperado.": levanta da cama de frente, as mãos na cabeça; o número pulsa
    Pc = placa("QUA_b")
    trj = tr(LP, Pc, (0.3, 0.55, 0.0), "frente", 1, "desespero")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(maos_cabeca(LP, v, t, suave(tl_ / 0.3)), cabeca=7 * math.sin(tl_ * 5.0) * suave(min(1.0, tl_ / 0.5))), ease=0.1)
    est = dict(placa="QUA_b", cam=cam(Pc, (0.3, 0.55, 1.5), tl, d, 1.5, 1.8, curva=saida), atores=[ator(trj, tl)], hora="manha", tremida=(0.0, 0.25), tremida_forca=0.4)
    return NUM(est, 0, N0 - 1, tl, k=1.0 + 0.12 * math.sin(tl * 9))

def F16(tl, d):   # "Começou a evitar trânsito,": na beira da calçada, o ônibus passa; ele recua com as mãos para trás e o alerta
    Pc = placa("RUA"); tt = wl("F16", "trânsito")
    trj = tr(LU, Pc, (4.25, 43.6, 0.0), "tres_quartos", 1, "preocupado")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(LU, v, t, cabeca=12 * math.sin(tl_ * 3.0) * (1 - suave(min(1.0, max(0.0, (tl_ - tt) / 0.3))))), ease=0.2)
    trj.faz(tipo="funcao", t0=tt, fn=lambda v, t, tl_: bracos_abertos(LU, v, t, suave(tl_ / 0.2), ab=35, ante=60), ease=0.1)
    trj.rosto(0.0, "preocupado", (0.6, 0.0)).rosto(tt, "aflito", (0.8, 0.0))
    st = ator(trj, tl); st["pos"] = V(st["pos"], float) + [0.45 * suave(min(1.0, max(0.0, (tl - tt) / 0.35))), 0, 0]
    est = dict(placa="RUA", cam=cam(Pc, (4.4, 43.6, 1.25), tl, d, 1.4, 1.55), atores=[st], hora="dia", exp=0.1)
    fx(est, lambda cv, X: G9.alerta(cv, OW * 0.22, OH * 0.27, 85, min(1.0, max(0.0, (tl - tt) / 0.25)), tl))
    return NUM(est, 0, N0 - 3, tl)


def F17(tl, d):   # "parou de comer besteiras,": besteira riscada, salada aprovada
    return dict(insert=lambda t: G9.insert_comida(t, tl / d))


def F18(tl, d):   # "fez exercícios": correndo na calçada, de perfil
    Pc = placa("CORRE"); r = V((0.0, 1.0, 0.0)); ini = V((-4.5, 17.9 - AE.vel(LU, "corrida") * d * 0.45, 0.15))
    trj = tr(LU, Pc, ini, "perfil", 1, "determinado")
    trj.faz(tipo="correr", t0=0.0, dur=d + 0.3, vista="perfil", eixo_vet=r, sentido=1)
    est = dict(placa="CORRE", cam=cam(Pc, lambda s: ini + r * AE.vel(LU, "corrida") * s + [0, 0, 1.0], tl, d, 1.2, 1.3, atraso=0.15),
               atores=[ator(trj, tl)], hora="manha")
    return NUM(est, 0, N0 - 4, tl)


def F19(tl, d):   # "e até abandonou o emprego": sai do escritório carregando a caixa com as coisas
    Pc = placa("GAB_a"); ini = V((-0.5, 0.95, 0.0)); r = V((1.0, -0.25, 0.0)); r /= np.linalg.norm(r)
    trj = tr(LU, Pc, ini, "perfil", 1, "determinado")
    trj.faz(tipo="andar", t0=0.0, dur=d + 0.3, vista="perfil", eixo_vet=r, sentido=1)
    est = dict(placa="GAB_a", cam=cam(Pc, lambda s: ini + r * AE.vel(LU, "caminhada") * s + [0, 0, 1.25], tl, d, 1.2, 1.3, atraso=0.25),
               atores=[ator(trj, tl, item=("caixa", "d"))])
    return NUM(est, 0, N0 - 5, tl)


def F20(tl, d):   # "para aproveitar cada segundo.": na rua, braços abertos, respira fundo; o relógio dos segundos
    Pc = placa("CORRE"); ts = wl("F20", "segundo")
    trj = tr(LU, Pc, (-4.6, 17.9, 0.15), "frente", 1, "sorriso")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: bracos_abertos(LU, v, t, suave(tl_ / 0.4), ab=95, ante=20), ease=0.2)
    trj.rosto(0.0, "sorriso").rosto(0.5, "sereno")
    est = dict(placa="CORRE", cam=cam(Pc, (-4.6, 17.9, 1.2), tl, d, 1.35, 1.5), atores=[ator(trj, tl)], hora="manha")
    fx(est, lambda cv, X: G9.raios_sol(cv, *X.cabeca(0)[:2], X.cabeca(0)[2], tl, 1.0))
    fx(est, lambda cv, X: G9.relogio_seg(cv, OW * 0.8, OH * 0.2, 90, INI["F20"] + tl, min(1.0, max(0.0, (tl - ts + 0.3) / 0.25))))
    return NUM(est, 0, N0 - 5, tl)


# 5. o problema
def G21(tl, d):   # "Mas havia um problema.": no sofá, olhando o número; a cor vai embora
    Pc = placa("C2_sofa")
    trj = tr(LU, Pc, sofa(0.0), "frente", 1, "preocupado", base=sentado(LU))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(LU, v, t, base=PO.sentado(LU, v), cabeca=-9), ease=0.3)
    trj.rosto(0.0, "preocupado", (0.0, -0.9))
    est = dict(placa="C2_sofa", cam=cam(Pc, (0.0, -1.25, 1.3), tl, d, 1.7, 2.1, curva=suave), atores=[ator(trj, tl)], dessatura=0.55)
    return NUM(est, 0, N0 - 23, tl)


def G22(tl, d):   # "Ele começou a contar os dias em vez de viver.": o calendário riscado, X por X
    return dict(insert=lambda t: G9.insert_calendario(t, tl / d))


def G23(tl, d):   # "Não conseguia mais dormir tranquilo.": à noite, deitado de olhos abertos; a luz vermelha do número no quarto
    Pc = placa("QUA_a")
    trj = tr(LP, Pc, CAMA, "perfil", 1, "preocupado")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(LP, v, t, braco_d=10, antebraco_d=-20, braco_e=-6, antebraco_e=15, coxa_d=-8, canela_d=12,
                                                             cabeca=6 * math.sin(tl_ * 1.6)), ease=0.05)
    trj.rosto(0.0, "preocupado", (0.3, -0.5)).rosto(1.0, "aflito", (-0.3, -0.5))
    st = deitar(ator(trj, tl), -90)
    est = dict(placa="QUA_a", cam=cam(Pc, (1.0, 1.4, 0.75), tl, d, 1.35, 1.5), atores=[st], hora="noite", luz_vermelha=0.8)
    fx(est, lambda cv, X: GF.relogio_digital(cv, "03:17", OW * 0.74, OH * 0.2, k=tl / 0.3, tam=100))
    return NUM(est, 0, N0 - 30, tl, dy=-0.9)


def G24(tl, d):   # "Não conseguia assistir a um filme": de costas, no sofá, a TV com o filme; a cabeça sobe para o número
    Pc = placa("C4_ombro")
    trj = tr(LU, Pc, sofa(0.09, "costas"), "costas", 1, None, base=sentado(LU))
    sobe = lambda tl_: 14.0 * math.sin(math.pi * min(1.0, max(0.0, (tl_ - 0.5) / 0.9)))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(LU, v, t, base=PO.sentado(LU, v), cabeca=-sobe(tl_), braco_d=14, antebraco_d=8, braco_e=-14, antebraco_e=-8), ease=0.05)
    est = dict(placa="C4_ombro", cam=cam(Pc, (0.0, 1.0, 1.0), tl, d, 0.95, 1.08), atores=[ator(trj, tl)], tv=("filme", tl), hora="noite")
    return NUM(est, 0, N0 - 31, tl)


def G24b(tl, d):  # "sem olhar para o número.": de frente, a pipoca na mão, os olhos sobem para o número
    Pc = placa("C2_sofa")
    trj = tr(LU, Pc, sofa(0.0), "frente", 1, "preocupado", base=sentado(LU))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: mao_a_frente(LU, pose(LU, v, t, base=PO.sentado(LU, v), cabeca=-6), v, 1.0, ante=-100.0), ease=0.2)
    trj.rosto(0.0, "preocupado", (0.0, 0.3)).rosto(0.25, "preocupado", (0.0, -0.95))
    est = dict(placa="C2_sofa", cam=cam(Pc, (0.0, -1.25, 1.2), tl, d, 1.8, 2.0), atores=[ator(trj, tl, item=("pipoca", "d"))], hora="noite")
    return NUM(est, 0, N0 - 31, tl)


# 6. o senhor
def _senhor_perfil(Pc, rosto="sereno"):
    se = tr(SE, Pc, SE_BANCO, "perfil", 1, rosto, base=lambda v, t: beira(SE, v, ASSENTO_BANCO))
    se.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(SE, v, t, base=beira(SE, v, ASSENTO_BANCO), cabeca=-2), ease=0.3)
    return se


def H25(tl, d):   # "Até que um dia encontrou": vem andando pela calçada, de perfil, cabisbaixo; o senhor sentado no banco
    Pc = placa("BANCO_b"); r = V((0.0, 1.0, 0.0)); ini = V((-4.85, 11.75, 0.15))
    trj = tr(LU, Pc, ini, "perfil", 1, "preocupado")
    trj.faz(tipo="andar", t0=0.0, dur=d + 0.1, vista="perfil", eixo_vet=r, sentido=1)
    trj.rosto(0.0, "preocupado", (0.0, -0.6)).rosto(d - 0.5, "curioso", (0.5, 0.0))
    se = _senhor_perfil(Pc)
    est = dict(placa="BANCO_b", cam=cam(Pc, (-5.15, 12.9, 1.05), tl, d, 1.0, 1.06), atores=[ator(trj, tl), ator(se, tl)])
    return NUM(est, 0, N0 - 50, tl)


def H26(tl, d):   # "um senhor com apenas 3 dias restantes.": close do senhor sentado no banco, de frente; o número 3
    Pc = placa("BANCO_a"); t3 = wl("H26", "3")
    trj = tr(SE, Pc, BANCO_SE, "frente", 1, "sereno", base=sentado(SE))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(SE, v, t, base=PO.sentado(SE, v), braco_d=8, antebraco_d=20, braco_e=-8, antebraco_e=-20, cabeca=-3), ease=0.3)
    est = dict(placa="BANCO_a", cam=cam(Pc, (BANCO_SE[0], BANCO_SE[1], 1.3), tl, d, 2.2, 2.5, curva=suave), atores=[ator(trj, tl)])
    return NUM(est, 0, 3, tl, k=min(1.0, max(0.0, (tl - t3 + 0.1) / 0.3)), rotulo=tl > t3 + 0.4)


def H27(tl, d):   # "Mas, ao contrário de Lucas, ele estava sorrindo.": o Lucas de pé ao lado do banco olhando; o senhor sorri; o sol
    Pc = placa("BANCO_b")
    se = _senhor_perfil(Pc)
    lu = tr(LU, Pc, (-4.95, 12.95, 0.15), "perfil", 1, "preocupado")
    lu.rosto(0.0, "preocupado", (0.3, 0.2)).rosto(1.0, "curioso", (0.3, 0.2))
    se.rosto(0.0, "sereno").rosto(wl("H27", "sorrindo"), "sorriso")
    est = dict(placa="BANCO_b", cam=cam(Pc, (-5.2, 13.4, 1.1), tl, d, 1.08, 1.2), atores=[ator(se, tl), ator(lu, tl)])
    fx(est, lambda cv, X: G9.raios_sol(cv, *X.cabeca(0)[:2], X.cabeca(0)[2], tl, 0.8))
    NUM(est, 0, 3, tl); return NUM(est, 1, N0 - 50, tl)


def H28(tl, d):   # "Lucas perguntou: Como você consegue ficar tão tranquilo sabendo que vai morrer?!": sentado ao lado dele, pergunta, aflito
    Pc = placa("BANCO_b"); tm = wl("H28", "morrer")
    se = _senhor_perfil(Pc)
    lu = tr(LU, Pc, LU_BANCO, "perfil", 1, "aflito", base=lambda v, t: beira(LU, v, ASSENTO_BANCO))
    lu.faz(tipo="funcao", t0=0.4, fn=lambda v, t, tl_: gesto_fala(LU, v, t, tl_, forca=0.8 + 0.4 * (tl_ > tm - 0.4), base=beira(LU, v, ASSENTO_BANCO)), ease=0.25)
    lu.rosto(0.0, "preocupado").rosto(1.0, "falando").rosto(tm - 0.3, "aflito")
    est = dict(placa="BANCO_b", cam=cam(Pc, (-5.42, 13.4, 1.0), tl, d, 1.15, 1.32, curva=suave), atores=[ator(se, tl), ator(lu, tl)])
    NUM(est, 0, 3, tl); return NUM(est, 1, N0 - 50, tl)


def I29(tl, d):   # "O senhor respondeu: Porque eu passei a vida inteira esperando o momento certo para ser feliz.": close, fala sereno; "DEPOIS", "AMANHÃ" voam
    Pc = placa("BANCO_a"); te = wl("I29", "esperando")
    trj = tr(SE, Pc, BANCO_SE, "frente", 1, "sereno", base=sentado(SE))
    trj.faz(tipo="funcao", t0=0.5, fn=lambda v, t, tl_: gesto_fala(SE, v, t, tl_, forca=0.6, base=PO.sentado(SE, v)), ease=0.3)
    trj.rosto(0.0, "sereno").rosto(1.4, "falando").rosto(te + 1.3, "emocionado")
    est = dict(placa="BANCO_a", cam=cam(Pc, (BANCO_SE[0], BANCO_SE[1], 1.3), tl, d, 2.2, 2.45), atores=[ator(trj, tl)], hora="fim_tarde")

    def palavras(cv, X):
        x, y, u = X.cabeca(0)
        for i, w in enumerate(("DEPOIS", "AMANHÃ", "UM DIA")):
            f = min(1.0, max(0.0, (tl - te - i * 0.45) / 1.6))
            if 0 < f < 1:
                ft = skia.Font(GF.ROBOTO, 0.32 * u); xx = x + (0.9 + 1.2 * f) * u * (1 if i % 2 == 0 else -1); yy = y - (0.6 + 1.6 * f) * u
                lw = ft.measureText(w); xx = min(max(xx, 0.05 * OW + lw / 2), 0.95 * OW - lw / 2)   # a palavra inteira no quadro
                GF.texto_contorno(cv, w, xx - lw / 2, max(yy, 0.1 * OH), ft, GF.BRANCO, w=0.03 * u)
    fx(est, palavras)
    return NUM(est, 0, 3, tl)


def I30(tl, d):   # "E só agora percebi que estava desperdiçando tudo.": close, olha as próprias mãos; a ampulheta escorrendo
    Pc = placa("BANCO_a")
    trj = tr(SE, Pc, BANCO_SE, "frente", 1, "emocionado", base=sentado(SE))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: mao_a_frente(SE, mao_a_frente(SE, pose(SE, v, t, base=PO.sentado(SE, v), cabeca=10), v, suave(min(1.0, tl_ / 0.5)), ante=-90.0, lado="d"),
                                                                     v, suave(min(1.0, tl_ / 0.5)), ante=-90.0, lado="e"), ease=0.2)
    trj.rosto(0.0, "emocionado", (0.0, 0.7))
    est = dict(placa="BANCO_a", cam=cam(Pc, (BANCO_SE[0], BANCO_SE[1], 1.25), tl, d, 2.2, 2.45), atores=[ator(trj, tl)], hora="fim_tarde")
    fx(est, lambda cv, X: G9.ampulheta(cv, OW * 0.8, OH * 0.24, 230, 0.6 + 0.3 * tl / d, tl, min(1.0, tl / 0.3)))
    return NUM(est, 0, 3, tl)


def I31(tl, d):   # "Aquelas palavras fizeram Lucas pensar.": o Lucas sentado no banco, pensativo, no fim da tarde; a câmera entra
    Pc = placa("BANCO_b")
    lu = tr(LU, Pc, LU_BANCO, "perfil", 1, "pensativo2", base=lambda v, t: beira(LU, v, ASSENTO_BANCO))
    lu.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(LU, v, t, base=beira(LU, v, ASSENTO_BANCO), cabeca=6), ease=0.3)
    est = dict(placa="BANCO_b", cam=cam(Pc, (LU_BANCO[0], LU_BANCO[1], 1.12), tl, d, 1.45, 1.75, curva=suave), atores=[ator(lu, tl)], hora="fim_tarde")
    return NUM(est, 0, N0 - 50, tl)


# 7. aquela noite
def J32(tl, d):   # "Naquela noite, ele desligou o celular,": na beira da cama, à noite; a tela apaga e ele larga o celular
    Pc = placa("QUA_b"); tdl = wl("J32", "desligou") + 0.25
    trj = tr(LP, Pc, BEIRA, "perfil", -1, "pensativo", base=lambda v, t: beira(LP, v))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: mao_a_frente(LP, pose(LP, v, t, base=beira(LP, v), cabeca=8), v, 1.0, ante=-95.0), ease=0.25)
    trj.faz(tipo="funcao", t0=tdl + 0.4, fn=lambda v, t, tl_: pose(LP, v, t, base=beira(LP, v), cabeca=-2), ease=0.35)
    trj.rosto(0.0, "pensativo", (0.2, 0.6)).rosto(tdl + 0.4, "sereno")
    item = ("celular", "d") if tl < tdl else (("celular_off", "d") if tl < tdl + 0.4 else None)
    est = dict(placa="QUA_b", cam=cam(Pc, (0.45, 0.65, 1.12), tl, d, 1.45, 1.58), atores=[ator(trj, tl, item=item)], hora="noite", leg_fixo=0.87)
    return NUM(est, 0, N0 - 50, tl)


def _abraco(tl, d, rostos=("emocionado", "emocionado", "emocionado"), fala=None):
    """Abraço lateral: o Lucas no meio, um pouco à frente (−F_JC é para a câmera), com os braços por cima dos ombros dos pais
    (antebraço caindo sobre o ombro, abaixo do rosto). Os pais encostam a cabeça nele, braços soltos (nenhuma mão no rosto)."""
    Pc = placa("JAN_c")
    ma = tr(MA, Pc, C_JC - R_JC * 0.3 + F_JC * 0.1, "frente", 1, rostos[0])
    pa = tr(PA, Pc, C_JC + R_JC * 0.31 + F_JC * 0.1, "frente", 1, rostos[2])
    lu = tr(LU, Pc, C_JC - F_JC * 0.1, "frente", 1, rostos[1])
    k = lambda tl_: suave(min(1.0, tl_ / 0.45))
    ma.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(MA, v, t, cabeca=7 * k(tl_), tronco=3 * k(tl_)), ease=0.15)
    pa.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(PA, v, t, cabeca=-6 * k(tl_), tronco=-3 * k(tl_)), ease=0.15)
    if fala is None:
        lu.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(LU, v, t, braco_d=50 * k(tl_), antebraco_d=-28 * k(tl_), braco_e=-40 * k(tl_), antebraco_e=28 * k(tl_)), ease=0.15)
    else:
        lu.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: mao_peito(LU, v, t, suave(min(1.0, tl_ / 0.35))), ease=0.15)
    return Pc, [ator(ma, tl), ator(pa, tl), ator(lu, tl)]

def J33(tl, d):   # "abraçou sua família,": abraça a mãe e o pai; corações
    Pc, sts = _abraco(tl, d)
    est = dict(placa="JAN_c", cam=cam(Pc, C_JC + [0, 0, 1.35], tl, d, 1.25, 1.45), atores=sts, hora="noite", artificial=(0.32, "#fff0de"), exp_extra=-0.85, dessatura=0.35)
    fx(est, lambda cv, X: G9.coracoes(cv, *X.cabeca(2, 0.0, -0.5), tl, min(1.0, tl / 0.4)))
    return NUM(est, 2, N0 - 50, tl)


def J34(tl, d):   # "pediu desculpas por erros antigos": a mão no peito, falando; a mãe se emociona, o pai concorda
    Pc, sts = _abraco(tl, d, rostos=("emocionado", "falando", "sereno"), fala=True)
    est = dict(placa="JAN_c", cam=cam(Pc, C_JC + [0, 0, 1.5], tl, d, 1.7, 1.9), atores=sts, hora="noite", artificial=(0.32, "#fff0de"), exp_extra=-0.85, dessatura=0.35)
    return NUM(est, 2, N0 - 50, tl)


def J35(tl, d):   # "e finalmente aproveitou um jantar sem olhar para o relógio.": a família à mesa, rindo; o número esmaece
    Pc = placa("JAN_a"); tr_ = wl("J35", "relógio")
    sts = []
    for P, chave, ros in ((MA, "mae", "sorriso"), (LU, "lucas", "alegria"), (PA, "pai", "alegria")):
        trj = tr(P, Pc, MESA[chave], "frente", 1, ros, base=sentado(P))
        fase = {"mae": 0.0, "lucas": 0.7, "pai": 1.4}[chave]
        trj.faz(tipo="funcao", t0=0.0, fn=(lambda P_, f_: (lambda v, t, tl_: mao_a_frente(P_, pose(P_, v, t, base=PO.sentado(P_, v), tronco=3 * math.sin(tl_ * 2.5 + f_),
                                                                                                      cabeca=-4 * max(0.0, math.sin(tl_ * 2.5 + f_))), v, 0.8, ante=-105.0)))(P, fase), ease=0.25)
        trj.rosto(0.0, ros).rosto(0.9 + fase * 0.3, "grito_feliz").rosto(1.6 + fase * 0.3, "sorriso")
        sts.append(ator(trj, tl))
    est = dict(placa="JAN_a", cam=cam(Pc, (0.0, 0.8, 1.15), tl, d, 1.05, 1.2), atores=sts, hora="noite", artificial=(0.32, "#fff0de"), exp_extra=-0.85, dessatura=0.35)
    fx(est, lambda cv, X: GF.brilhos(cv, OW / 2, OH * 0.4, 420, tl, n=14))
    return NUM(est, 1, N0 - 50, tl, alfa=max(0.25, 1 - 0.75 * suave(min(1.0, tl / d))))


# 8. a manhã seguinte
def K36(tl, d):   # "Na manhã seguinte, acordou diferente.": manhã; acorda sorrindo e se espreguiça
    Pc = placa("QUA_a"); ta = wl("K36", "acordou")
    trj = tr(LP, Pc, CAMA, "perfil", 1, "dormindo")
    esp = lambda tl_: math.sin(math.pi * min(1.0, max(0.0, (tl_ - ta) / 1.0)))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(LP, v, t, braco_d=10 + 140 * esp(tl_), antebraco_d=-20 + 20 * esp(tl_), braco_e=-6 - 120 * esp(tl_), antebraco_e=15,
                                                             coxa_d=-8, canela_d=12), ease=0.05)
    trj.rosto(0.0, "dormindo").rosto(ta, "sereno").rosto(ta + 0.6, "sorriso")
    st = deitar(ator(trj, tl), -90)
    est = dict(placa="QUA_a", cam=cam(Pc, (1.0, 1.25, 0.72), tl, d, 1.0, 1.2, curva=suave), atores=[st], hora="manha")
    fx(est, lambda cv, X: G9.raios_sol(cv, *X.cabeca(0)[:2], X.cabeca(0)[2], tl, 0.7))
    return est


def K37(tl, d):   # "Olhou para o número sobre sua cabeça...": no espelho, olha para cima devagar; o número ainda lá, fraco
    Pc = placa("BAN_a")
    trj = tr(LP, Pc, PIA, "costas", 1, None)
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(LP, v, t, cabeca=-6 * suave(min(1.0, tl_ / 1.0))), ease=0.3)
    st = ator(trj, tl)
    est = dict(placa="BAN_a", cam=cam(Pc, (-0.05, 1.3, 1.75), tl, d, 1.45, 1.75, curva=suave), atores=[st], hora="manha")
    return reflexo(est, st, rosto="curioso", num=N0 - 51, tl=tl, num_k=0.9)


def K38(tl, d):   # "E percebeu que ele havia desaparecido.": de frente, o número se desfaz em partículas; espanto e depois sorriso
    Pc = placa("BAN_b"); td = wl("K38", "desaparecido")
    trj = tr(LP, Pc, (0.0, 0.55, 0.0), "frente", 1, "curioso")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(LP, v, t, cabeca=-8), ease=0.2)
    trj.rosto(0.0, "curioso", (0.0, -0.9)).rosto(td - 0.2, "surpresa", (0.0, -0.9)).rosto(td + 0.9, "emocionado", (0.0, -0.6))
    est = dict(placa="BAN_b", cam=cam(Pc, (0.0, 0.55, 1.8), tl, d, 1.0, 1.2, curva=suave), atores=[ator(trj, tl)], hora="manha")
    return NUM(est, 0, N0 - 51, tl, apaga=min(1.0, max(0.0, (tl - 0.25) / (td + 0.3))))


def K39(tl, d):   # "Mas havia uma mensagem escrita no espelho: Você nunca soube quantos dias tinha.": o espelho embaça e as letras aparecem
    Pc = placa("BAN_a"); tv = wl("K39", "você"); tq = wl("K39", "quantos")
    trj = tr(LP, Pc, PIA, "costas", 1, None)
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(LP, v, t, cabeca=-3, tronco=-3), ease=0.3)
    st = ator(trj, tl)
    est = dict(placa="BAN_a", cam=cam(Pc, (-0.02, 1.3, 1.62), tl, d, 1.5, 1.9, curva=suave), atores=[st], hora="manha")
    ks = [min(1.0, max(0.0, (tl - tv + 0.1) / 0.9)), min(1.0, max(0.0, (tl - tq + 0.1) / 0.9)), 0.0, 0.0]
    if tl < tv - 0.6:
        ks[0] = 0.001 + 0.0 * tl
    return reflexo(est, st, rosto="curioso", tl=tl, msg=ks)


def K40(tl, d):   # "Só precisava aprender a viver cada um deles.": as duas últimas linhas; o reflexo emocionado; a câmera recua
    Pc = placa("BAN_a"); ts = wl("K40", "só"); ta = wl("K40", "a")
    trj = tr(LP, Pc, PIA, "costas", 1, None)
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(LP, v, t, cabeca=-3), ease=0.3)
    st = ator(trj, tl)
    est = dict(placa="BAN_a", cam=cam(Pc, (-0.02, 1.3, 1.6), tl, d, 1.9, 1.5, curva=suave), atores=[st], hora="manha")
    ks = [1.0, 1.0, min(1.0, max(0.0, (tl - ts + 0.1) / 0.9)), min(1.0, max(0.0, (tl - ta + 0.1) / 0.9))]
    return reflexo(est, st, rosto="emocionado", tl=tl, msg=ks)


# 9. a pergunta
def L41(tl, d):   # "E você?": de frente, olha para a câmera e estende a mão aberta para quem assiste
    Pc = placa("BAN_b")
    trj = tr(LP, Pc, (0.0, 0.55, 0.0), "frente", 1, "sereno")
    trj.faz(tipo="funcao", t0=0.05, fn=lambda v, t, tl_: (lambda p: dict(p, dedos_d=LP.G.mao("aberta"), mao_vista_d="palma"))(mao_a_frente(LP, pose(LP, v, t), v, suave(tl_ / 0.25), ante=-80.0)), ease=0.1)
    est = dict(placa="BAN_b", cam=cam(Pc, (0.0, 0.55, 1.58), tl, d, 0.95, 1.05), atores=[ator(trj, tl)], hora="manha")
    return est


def L42(tl, d):   # "Se pudesse descobrir quantos dias ainda tem de vida, gostaria de saber?": o seu número (?????) e SIM / NÃO
    return dict(insert=lambda t: G9.insert_pergunta(t, tl / d))


def L43(tl, d):   # "Comenta aqui e segue o Modo Curioso para mais histórias!": acenando na sala; o balão do comentário e SEGUIR
    Pc = placa("C1_geral")
    trj = tr(LU, Pc, C_C1, "frente", 1, "alegria")
    trj.faz(tipo="funcao", t0=0.1, fn=acena(LU), ease=0.2)
    trj.rosto(0.0, "alegria").rosto(1.0, "sorriso")
    est = dict(placa="C1_geral", cam=cam(Pc, C_C1 + [0, 0, 1.1], tl, d, 1.35, 1.5), atores=[ator(trj, tl)])
    return fx(est, lambda cv, X: G9.cta(cv, min(1.0, tl / 0.4), tl))


def FIM(tl, d):
    return dict(insert=lambda t: G9.cartela_final(t, tl / 1.6), sem_legenda=True)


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
    L = [("A01", 0.0, A01, None), ("A02", _c("você", 2.13), A02, "chicote"), ("B03", _c("parece", 6.09), B03, "chicote"), ("B04", _c("mas", 7.75), B04, "corte"),
         ("C05", _c("era", 11.76), C05, "flash"), ("C06", _c("foi", 14.08), C06, "corte"), ("C07", _c("e", 15.07), C07, "corte"),
         ("C08", _c("um", 17.13), C08, "corte"), ("C09", 19.90, C09, "corte"), ("D10", _c("no", 23.66), D10, "corte"),
         ("D11", _c("mas", 26.19), D11, "chicote"), ("D11b", _c("segundo", 29.20), D11b, "corte"),
         ("E12", _c("ele", 30.61), E12, "chicote"), ("E12b", _c("descobriu", 32.24), E12b, "corte"), ("E13", _c("todas", 34.15), E13, "chicote"),
         ("E13b", _c("mundo", 35.28), E13b, "corte"), ("E14", _c("o", 37.62), E14, "corte"), ("E14b", _c("cada", 40.42), E14b, "corte"),
         ("F15", _c("lucas", 42.75), F15, "flash"), ("F16", _c("começou", 44.40), F16, "chicote"), ("F17", _c("parou", 46.20), F17, "corte"),
         ("F18", _c("fez", 47.59), F18, "corte"), ("F19", _c("e", 48.70), F19, "corte"), ("F20", _c("para", 50.16), F20, "corte"),
         ("G21", _c("mas", 52.30), G21, "chicote"), ("G22", _c("ele", 53.77), G22, "corte"), ("G23", _c("não", 56.97), G23, "corte"),
         ("G24", _c("não", 59.00), G24, "corte"), ("G24b", _c("olhar", 60.56), G24b, "corte"),
         ("H25", _c("até", 62.02), H25, "chicote"), ("H26", _c("senhor", 63.52), H26, "corte"), ("H27", _c("mas", 66.37), H27, "corte"),
         ("H28", _c("lucas", 69.42), H28, "corte"), ("I29", _c("o", 74.24), I29, "corte"), ("I30", _c("e", 79.94), I30, "corte"),
         ("I31", _c("aquelas", 83.47), I31, "corte"), ("J32", _c("naquela", 85.93), J32, "chicote"), ("J33", _c("abraçou", 88.42), J33, "corte"),
         ("J34", _c("pediu", 89.86), J34, "corte"), ("J35", _c("e", 91.68), J35, "corte"), ("K36", _c("na", 95.67), K36, "flash"),
         ("K37", _c("olhou", 98.25), K37, "corte"), ("K38", _c("e", 100.77), K38, "corte"), ("K39", _c("mas", 103.73), K39, "corte"),
         ("K40", _c("só", 109.21), K40, "corte"), ("L41", _c("e", 112.58), L41, "chicote"), ("L42", _c("se", 113.48), L42, "corte"),
         ("L43", _c("comenta", 117.60), L43, "chicote"), ("FIM", round(FIM_VOZ + 0.15, 3), FIM, "flash")]
    # Subcortes de câmera (mesma ação, outro enquadramento) na palavra: o ritmo das referências (mediana ~1,7 s).
    # (pai, palavra, tempo aprox., zoom relativo, deslocamento do quadro)
    SUB = [("A02", "quantos", 3.83, 1.25, (0.0, 0.0)), ("B04", "coisa", 9.25, 1.1, (0.0, 0.0)),
           ("C08", "flutuava", 18.22, 1.18, (0.0, 0.02)), ("C09", "394", 21.45, 1.2, (0.0, 0.0)),
           ("D10", "estava", 24.82, 1.2, (0.0, 0.0)), ("D11", "número", 27.38, 1.18, (0.0, 0.0)),
           ("E14", "exatamente", 38.66, 1.2, (0.0, 0.0)), ("H26", "3", 64.59, 1.25, (0.0, 0.03)),
           ("H27", "ele", 67.87, 1.2, (0.0, 0.0)), ("H28", "como", 70.71, 0.86, (0.0, 0.0)), ("H28", "sabendo", 72.72, 0.95, (0.0, 0.0)),
           ("I29", "porque", 75.72, 1.18, (0.0, 0.0)), ("I29", "esperando", 77.30, 0.88, (0.0, 0.0)), ("I29", "para", 78.60, 1.25, (0.0, 0.0)),
           ("I30", "desperdiçando", 81.82, 1.2, (0.0, 0.0)), ("I31", "lucas", 84.72, 1.18, (0.0, 0.0)), ("J32", "desligou", 87.08, 1.2, (0.0, 0.0)),
           ("J35", "jantar", 93.36, 1.25, (0.0, 0.0)), ("K36", "acordou", 96.90, 1.2, (0.0, 0.0)), ("K37", "sobre", 99.14, 1.15, (0.0, 0.0)),
           ("K38", "desaparecido", 102.07, 1.15, (0.0, 0.0)), ("K39", "escrita", 104.93, 1.12, (0.0, 0.0)),
           ("K39", "você", 106.39, 1.0, (0.0, 0.0)), ("K39", "quantos", 107.70, 1.12, (0.0, 0.0)),
           ("K40", "viver", 110.49, 1.12, (0.0, 0.0)), ("L43", "modo", 118.90, 0.88, (0.0, 0.0))]
    fns = {pid: fn for pid, _, fn, _ in L}; L = list(L); conta = {}
    for pai, w, ta, fat, dl in SUB:
        conta[pai] = conta.get(pai, 0) + 1; fid = pai + "s" + str(conta[pai])   # cada subcorte parte do enquadramento do pai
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

MAPA = [("acordar", "A01", "o Lucas dormindo abre os olhos"), ("dias", "A02", "o número vermelho aparece sobre a cabeça"),
        ("vantagem", "B03", "joinha convencido, o número brilhando"), ("pior", "B04", "o sorriso some, a cor vai embora"),
        ("acordou", "C05", "acorda e se espreguiça; 07:00"), ("banheiro", "C06", "entra no banheiro"), ("estranho", "C07", "levanta a cabeça e estranha o espelho"),
        ("número", "C08", "no espelho, o número sobre a cabeça; o susto"), ("vermelho", "C08", "o número vermelho no reflexo"),
        ("27", "C09", "27. entra"), ("394", "C09", ".394 completa o número"), ("maluco", "D10", "mãos na cabeça, interrogações"),
        ("diminuía", "D11", "a contagem de segundos descendo, −1"), ("segundo", "D11b", "o relógio dos segundos ao lado do número"),
        ("internet", "E12", "o celular na mão"), ("único", "E12b", "as manchetes: VOCÊ NÃO É O ÚNICO"), ("pessoas", "E13", "na rua, cada pessoa com seu número"),
        ("mundo", "E13b", "o globo com os números"), ("número", "E14", "as pessoas olham os números; DIAS"), ("vida", "E14b", "a ampulheta: DIAS DE VIDA"),
        ("desesperado", "F15", "mãos na cabeça, o número pulsando"), ("trânsito", "F16", "recua da calçada; alerta"), ("besteiras", "F17", "hambúrguer riscado, salada"),
        ("exercícios", "F18", "correndo na calçada"), ("emprego", "F19", "sai do escritório com a caixa"), ("segundo", "F20", "braços abertos; o relógio dos segundos"),
        ("problema", "G21", "olhando o número no sofá; sem cor"), ("dias", "G22", "o calendário riscado"), ("dormir", "G23", "acordado à noite; 03:17"),
        ("filme", "G24", "a TV com o filme; a cabeça sobe para o número"), ("número", "G24b", "os olhos sobem para o número"),
        ("senhor", "H26", "o senhor no banco"), ("3", "H26", "o número 3"), ("sorrindo", "H27", "o senhor sorri; o sol"),
        ("morrer", "H28", "o Lucas pergunta, aflito"), ("esperando", "I29", "DEPOIS, AMANHÃ, UM DIA voando"), ("desperdiçando", "I30", "olha as mãos; a ampulheta"),
        ("pensar", "I31", "o Lucas pensativo"), ("celular", "J32", "a tela do celular apaga"), ("família", "J33", "o abraço na mãe e no pai"),
        ("desculpas", "J34", "a mão no peito, falando"), ("jantar", "J35", "a família rindo à mesa"), ("relógio", "J35", "o número quase sumindo"),
        ("diferente", "K36", "acorda sorrindo, com sol"), ("cabeça", "K37", "olha para cima no espelho"), ("desaparecido", "K38", "o número se desfaz em partículas"),
        ("espelho", "K39", "o espelho embaça"), ("soube", "K39", "VOCÊ NUNCA SOUBE"), ("viver", "K40", "A VIVER CADA UM DELES"),
        ("você", "L41", "a mão aberta para quem assiste", 2), ("saber", "L42", "o seu número ????? e SIM / NÃO"), ("comenta", "L43", "acenando; balão e SEGUIR")]


# ======================================================================= legendas
DESTAQUES = {"DIAS", "VIDA", "VANTAGEM", "PIOR", "BANHEIRO", "ESTRANHO", "NÚMERO", "VERMELHO", "27", "394", "MALUCO", "DIMINUÍA", "SEGUNDO",
             "INTERNET", "ÚNICO", "MUNDO", "DESESPERADO", "TRÂNSITO", "BESTEIRAS", "EXERCÍCIOS", "EMPREGO", "PROBLEMA", "VIVER", "DORMIR", "FILME",
             "SENHOR", "3", "SORRINDO", "MORRER", "FELIZ", "DESPERDIÇANDO", "PENSAR", "CELULAR", "FAMÍLIA", "DESCULPAS", "JANTAR", "RELÓGIO",
             "DIFERENTE", "DESAPARECIDO", "MENSAGEM", "ESPELHO", "SOUBE", "VOCÊ?", "SABER", "CURIOSO"}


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
_LEG_POS = {}
_leg_orig = LEG.desenhar


def _leg_ep09(cv, t, rosto_y=None, fixo=None):
    """EP09: o alto do quadro é do NÚMERO sobre a cabeça. Com o rosto baixo, a legenda desce para baixo do queixo (0,875)
    em vez de subir para o topo; a posição é decidida uma vez por bloco (não pula no meio da frase)."""
    for i, lg in enumerate(LEG.b):
        if lg["ini"] <= t < lg["fim"]:
            if i not in _LEG_POS:
                _LEG_POS[i] = 0.875 if (rosto_y is not None and 0.6 * OH < rosto_y < 0.86 * OH) else None
            return _leg_orig(cv, t, None, fixo or _LEG_POS[i])
    return None


LEG.desenhar = _leg_ep09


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
    elif tipo in ("celular", "celular_off"):
        G9.celular(cv, mx, my - 0.25 * u, u, luz=1.0, apagado=(tipo == "celular_off"), giro=-12 * dr)
    elif tipo == "caixa":
        hx2, hy2 = P.G.encaixe_mundo(st["pose"], st["vista"], "e")
        G9.caixa_pertences(cv, (mx + x + hx2 * u * dr) / 2, max(my, y + hy2 * u) + 0.1 * u, u)
    elif tipo == "pipoca":
        G9.pipoca(cv, mx, my + 0.1 * u, u)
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
            img = (G9.tv_filme if est["tv"][0] == "filme" else G8.tv_jogo)(est["tv"][1]); cantos = []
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
SUSTO = {"C08": "vê o número vermelho sobre a própria cabeça no espelho", "C09": "olha o número sem acreditar (27.394)",
         "K38": "espanto: o número desapareceu"}
SUSTO.update({k + "s1": v for k, v in list(SUSTO.items())})   # os subcortes de câmera do mesmo susto
# Atuação por plano (ATUACAO=natural: pose a pose, nas batidas da fala). Tupla = um tipo por ator; None = o gesto do plano já é a atuação
MOV = {"E14": ("inquieto", None, None), "H27": (None, "inquieto")}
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
    sombra_marca(cv); GF.marca_dagua(cv)
    return GF.snap(s)


def sombra_marca(cv):
    """Sombra escura e difusa sob a marca d'água: legível também sobre o espelho embaçado (fundo quase branco)."""
    alt = 30; tam = alt / 0.711; f = skia.Font(GF.ROBOTO, tam)
    w = f.measureText("MODO CURIOSO"); x = OW - 46 - w; base = 64 + alt
    cv.drawString("MODO CURIOSO", x + 2, base + 2, f, GF.pt(0xFF101418, 0.85, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 3.5)))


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
