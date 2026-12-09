#!/usr/bin/env python3
"""EP12 — "a cidade dividida por um muro, Parte 2": decupagem, animação e composição (motor do EP10, padrão do canal + v22).

Padrão do diretor (03/12/2026), ligado aqui com setdefault: ELENCO=v2 (elenco v2.1), ATUACAO=natural.
LUZ=v22 (PROPOSTA, 05/12/2026, pedido do diretor: "os movimentos, os focos da câmera" e a imagem "mais viva" da referência v22):
  - luz: fundo mais escuro e mais cheio de cor, vinheta forte, contorno de luz e volume no personagem (estilo_v22.py);
  - foco: profundidade de campo pela profundidade de cada pixel (fundo suave atrás do personagem em foco);
  - movimento: corpo vivo o tempo todo (balanço lento do tronco, peso trocando, braços pendulares), cabeça estável;
  - câmera: aproximação contínua + flutuação leve, crash-zoom e chicote com giro nas entradas, closes e "por cima do ombro".
  LUZ=ref volta à luz aprovada do EP07–EP11 (sem o acabamento v22).
Personagens: o Dudu e o Sebastião (`elenco_ep10.py`, PROPOSTA) e os moradores (`elenco_ep12.py`, PROPOSTA: paletas novas sobre
o elenco v2.1). Regras permanentes: olho branco arregalado só nos planos da lista SUSTO; mão nunca dobrada por cima das costas;
caminhada/corrida de PERFIL; sentado de corpo inteiro só de PERFIL (de frente, só da cintura para cima); mão e braço nunca
atravessam um apoio (pré-QA `mao_no_apoio`: o Seu Sebastião no sofá, o Dudu na janela).
Uso: cenas_ep12.py [--png pasta --quadros ID,ID:s,N...] | [--seg arq --de N --ate M] | (sem argumentos: vídeo sem áudio)
PREVIA_PLACAS=1 usa as placas de prévia (270×480) para testes rápidos.
"""
import os
os.environ.setdefault("ELENCO", "v2"); os.environ.setdefault("ATUACAO", "natural"); os.environ.setdefault("LUZ", "v22")
import copy, json, math, re, subprocess, sys, time, zlib
from pathlib import Path
import numpy as np, cv2, skia

AQUI = Path(__file__).resolve().parent; P_ = AQUI.parent; RAIZ = P_.parents[1]
for sub in ("", "cenografia/testes", "personagens/heitor/extensoes/x1_tom_de_luz", "producoes/ep02_presente_videogame/codigo",
            "personagens/criancas", "personagens/elenco_v2", "producoes/ep08_clone/codigo", "producoes/ep09_dias_de_vida/codigo",
            "producoes/ep10_muro/codigo"):
    sys.path.insert(0, str(RAIZ / sub))
sys.path.insert(0, str(AQUI))
import atores_ep02 as AE, graficos_ep02 as GF                                           # noqa: E402
import graficos_ep08 as G8, graficos_ep09 as G9, graficos_ep10 as G10                     # noqa: E402
import placas_ep12 as PL, graficos_ep12 as GX, estilo_v22 as V22                          # noqa: E402
import e10_testes as ET, tom_de_luz as X1                                                 # noqa: E402
import atuacao_natural as AN, elenco_ep08 as E8, elenco_ep09 as E9, elenco_ep10 as E10    # noqa: E402
import elenco_ep12 as E12
import estilo_cine as CI                                                                 # noqa: E402
from cenografia.nucleo.compositor import Placa                                            # noqa: E402

AT, PO = AE.AT, AE.PO
DU, SB = E10.carregar("dudu"), E10.carregar("sebastiao")
JC, ES = E8.carregar("jose_casa"), E8.carregar("esposa")                                 # moradores (sem fala)
MA, PA = E9.carregar("mae"), E9.carregar("pai")
MORADORES = E12.moradores()
TODOS = (DU, SB, JC, ES, MA, PA, *MORADORES)
AE.ALTURA.update({P.nome: P.altura_m for P in TODOS})
for _P in TODOS:
    AN.instalar_curioso(_P)
    if not getattr(_P.A, "_loc_natural", False):     # caminhada natural (atuacao_natural.locomocao)
        _P.A._loc_orig = _P.A.pose_locomocao; _P.A._loc_natural = True
        _P.A.pose_locomocao = (lambda P_: (lambda t, vista="perfil", tipo="caminhada": AN.locomocao(P_, P_.A._loc_orig, t, vista, tipo)))(_P)
_parado = AE.parado
FLUIDO = os.environ.get("LUZ", "v22") in ("v22", "cine")


def _fase(P):
    return (zlib.crc32(P.nome.encode()) % 1000) / 1000.0 * 2 * math.pi


def _parado_natural(P, vista, t, extra=None, tremer=0.0, base=None):
    """Corpo vivo (v22): o tronco balança devagar (±2°), o peso passa de um pé ao outro e os braços acompanham com atraso
    (pêndulo); a cabeça compensa parte do balanço e fica quase parada (pedido do EP05: cabeça sem balanço contínuo)."""
    p = _parado(P, vista, t, extra=extra, tremer=0.0, base=base)
    ph = _fase(P); w = 2 * math.pi / 3.6
    if FLUIDO:
        sw = math.sin(w * t + ph)
        p["tronco"] = p.get("tronco", 0.0) + 2.0 * sw
        p["cabeca"] = p.get("cabeca", 0.0) - 1.3 * sw - 0.8 * math.sin(2 * math.pi * t / 2.9 + ph)
        lag = math.sin(w * (t - 0.32) + ph)
        for l in "de":
            p[f"braco_{l}"] = p.get(f"braco_{l}", 0.0) + 2.4 * lag
            p[f"antebraco_{l}"] = p.get(f"antebraco_{l}", 0.0) + (3.0 if l == "d" else -3.0) * (0.5 + 0.5 * math.sin(w * (t - 0.5) + ph))
        if base is None:
            r = list(p.get("raiz", [0.0, 0.0])); r[0] = r[0] + 0.018 * math.sin(w * 0.5 * t + ph); p["raiz"] = r
    else:
        p["cabeca"] = p.get("cabeca", 0.0) - 1.2 * math.sin(2 * math.pi * t / 2.7)
    return p


AE.parado = _parado_natural
NATURAL = True

FPS = 30; OW, OH = 1080, 1920
NARR = RAIZ / "narracao" / "edicoes" / "ep12_narracao"
PAL = json.loads((NARR / "voz_palavras.json").read_text()); PAL = PAL["palavras"] if isinstance(PAL, dict) else PAL; FIM_VOZ = PAL[-1]["fim"]
PAL_INI = [p["ini"] for p in PAL]
S = PL.specs(); _PL = {}
S_PREVIA = PL.specs(previa=True) if os.environ.get("PREVIA_PLACAS") == "1" else None
V = np.asarray; suave, saida, lerp = AE.suave, AE.saida, AE.lerp
FIM_CARTELA = 2.2
TZ = PL.TZ; MY = PL.MURO_Y; ESC = PL.ESC; PX = PL.PORTA_X


def placa(nome):
    if nome not in _PL:
        if len(_PL) >= int(os.environ.get("MAX_PLACAS", "2")):
            _PL.pop(next(iter(_PL)))
        pasta = PL.pasta(nome, S)
        if S_PREVIA is not None and not (pasta / "manifest.json").exists():   # pré-QA de atuação: a prévia serve (poses e tempos; a imagem não é usada)
            pasta = PL.pasta(nome, S_PREVIA)
        _PL[nome] = Placa(pasta)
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
LUZ_MODO = os.environ.get("LUZ", "v22")
REF = {"bloom": 0.7, "bloom_limiar": 0.7, "saturacao_fator": 0.86, "exposicao_extra": 0.5}
TARDE = {"exp": float(os.environ.get("T_EXP", -0.25)), "sol": float(os.environ.get("T_SOL", 1.5)), "ceu": float(os.environ.get("T_CEU", 0.6))}
CINE_CORES = {   # cores das três luzes por hora (principal, preenchimento do ambiente, contraluz, rebatida do chão)
    "tarde": dict(key_cor=(1.0, 0.88, 0.7), fill_cor=(0.6, 0.6, 1.0), back_cor=(1.0, 0.8, 0.52), bounce_cor=(0.7, 0.68, 0.9)),
    "crep": dict(key_cor=(1.0, 0.8, 0.6), fill_cor=(0.62, 0.55, 0.95), back_cor=(1.0, 0.72, 0.45), bounce_cor=(0.75, 0.6, 0.8)),
    "ceu": dict(key_cor=(1.0, 0.95, 0.85), fill_cor=(0.7, 0.8, 1.0), back_cor=(1.0, 0.93, 0.78), bounce_cor=(0.95, 0.95, 1.0)),
    "sala": dict(key_cor=(1.0, 0.9, 0.72), fill_cor=(0.75, 0.65, 0.9), back_cor=(1.0, 0.86, 0.62), bounce_cor=(0.95, 0.75, 0.6)),
}
LUZ_DIR = {"tarde": (-0.75, -0.35), "ceu": (0.2, -0.9), "sala": (-0.3, -0.9), "crep": (0.75, -0.3)}   # de onde vem a luz (tela)


def luz(est, Pc, t):
    pesos = dict(Pc.m["pesos_padrao"]); h = est.get("hora", "tarde")
    grade = dict(ET.GRADE); exp = 0.0
    if h == "tarde":     # tarde dourada: mais sol (quente), menos céu (azul) — a referência tem personagem quente sobre fundo frio
        exp = TARDE["exp"]; pesos["sol"] = TARDE["sol"]; pesos["ceu"] = TARDE["ceu"]
    elif h == "ceu":
        pesos["sol"] = 1.15; exp = -0.75
    elif h == "sala":
        exp = 0.1
    elif h == "crep":
        exp = 0.25
    grade["exposicao"] = grade.get("exposicao", 0.0) + exp
    if LUZ_MODO in ("ref", "v22", "cine"):
        grade["bloom"] = REF["bloom"]; grade["bloom_limiar"] = REF["bloom_limiar"]
        grade["saturacao"] = grade.get("saturacao", 1.0) * REF["saturacao_fator"]
        grade["exposicao"] = grade["exposicao"] + REF["exposicao_extra"]
    if h == "ceu":   # mármore claro + sol de frente: bloom alto vira névoa branca (lição do EP10)
        grade.update(bloom=0.2, exposicao=-1.0, saturacao=1.25, luz_quente=ET.GRADE.get("luz_quente", 0.0))
    if LUZ_MODO in ("v22", "cine"):
        b = grade.get("bloom"); grade = V22.grade(grade)
        if h == "ceu":
            grade["bloom"] = min(b, 0.2)
        if h in ("tarde", "crep"):   # a rua fica na sombra do muro: menos roxo nas sombras, luz mais quente
            grade["sombra_tinta"] = 0.09; grade["luz_quente"] = grade.get("luz_quente", 0.0) + 0.8
    grade["exposicao"] = grade["exposicao"] + est.get("exp_extra", 0.0)
    return pesos, grade


# ======================================================================= atores
_ROSTO_PARECIDO = {"preocupado": "triste", "aflito": "triste", "sereno": "neutro", "emocionado": "alegria", "pensativo2": "pensativo"}


def rosto_de(P, r):
    """Expressão que o rig do personagem tem (o José e a Esposa do EP08 não têm 5 das expressões do elenco v2.1)."""
    return r if r in P.A.H.EXPRESSOES else _ROSTO_PARECIDO.get(r, "neutro")


def tr(P, Pc, pos, vista, direcao=1, rosto="neutro", base=None):
    return AE.Trajeto(P, Pc, V(pos, float), vista, direcao, rosto=rosto_de(P, rosto), base=base)


def ator(trj, t, **props):
    """Estado do personagem, com a trava de cotovelo (nunca invertido)."""
    st = trj.estado(t); st.update(props)
    if getattr(trj, "clip", None) is not None:
        st.setdefault("clip_mundo", trj.clip)
    G = st["P"].G
    for l in "de":
        if G.cotovelo_invertido(st["pose"], st["vista"], l)[0]:
            st["pose"] = dict(st["pose"]); st["pose"][f"antebraco_{l}"] = 0.0
    return st


def com_rastro(st, estado_em, tl, n=3, dt=0.045, alfa=0.32):
    """Rastro de movimento (v23): cópias semitransparentes do corpo nos instantes anteriores, atrás dele (corrida, salto, queda)."""
    st["rastro"] = [(dict(estado_em(tl - k * dt), sem_sombra=True), alfa * (1 - (k - 1) / n)) for k in range(n, 0, -1) if tl - k * dt >= 0]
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
PORTA = [(PX - 0.5, MY - 0.01, 0.15), (PX + 0.5, MY - 0.01, 0.15), (PX + 0.5, MY - 0.01, 2.2), (PX - 0.5, MY - 0.01, 2.2)]
JANELA_X = -6.67
DU_JANELA = (JANELA_X + 0.05, -0.42, 0.45)       # mansão: de pé na plataforma, diante da janela
DU_SALA = (0.5, -3.15, -0.1)                    # sala: o Dudu do lado de fora da janela (peitoril 0,8 m acima dos pés)
SEB_SOFA = (-0.3, 0.62, 0.0)                     # sala: o Seu Sebastião sentado no sofá (de frente para a lareira, +y)
ASSENTO = 0.45
ENCOSTO = (SEB_SOFA[0], 0.2, 0.98)                # topo do encosto do sofá (visto de trás, da janela, o corpo some abaixo dele)


def porta_aberta(est, ab):
    """A porta de chapa do muro abrindo (dobradiça à esquerda): o vão escuro, a luz do outro lado e a folha girando."""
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


def sentado_sofa(P, v, t, gole=0.0, xic=True, k=1.0):
    """Sentado no sofá: pelve na altura do assento, pés no chão. De PERFIL, uma mão na coxa e a outra com a xícara diante do
    peito (gole 0→1 leva a xícara à boca). De frente/costas só aparece da cintura para cima (o encosto cobre o resto)."""
    p = PO.sentado(P, v); u = AE.altura(P) / P.altura_H
    p["raiz"] = [0.0, P.H.PROP["barra_camisa"] - ASSENTO / u]
    p["cabeca"] = p.get("cabeca", 0.0) - 1.0 * math.sin(2 * math.pi * t / 3.1)
    p["tronco"] = p.get("tronco", 0.0) + 1.2 * math.sin(2 * math.pi * t / 4.3)
    p["respira"] = math.sin(2 * math.pi * t / 3.3)
    y_coxa = -(ASSENTO / u) - 0.18
    if v == "perfil":
        P.G.ik_braco(p, v, "e", (0.5, y_coxa), cotovelo=None); p["dedos_e"] = P.G.mao("relaxada")
        if xic:
            hH = P.altura_H - p["raiz"][1]
            alvo = (lerp(0.42, 0.34, gole), -(lerp(hH * 0.52, hH * 0.86, gole)))
            P.G.ik_braco(p, v, "d", alvo, cotovelo=None); p["dedos_d"] = P.G.mao("punho")
            p["cabeca"] += -6 * gole
        else:
            P.G.ik_braco(p, v, "d", (0.62, y_coxa), cotovelo=None); p["dedos_d"] = P.G.mao("relaxada")
    else:          # de frente/costas: as duas mãos pousadas no colo (acima do assento; o close corta na cintura)
        for l in "de":
            sx = -P.G.lado_tela(v, l)
            P.G.ik_braco(p, v, l, (sx * 0.42, y_coxa - 0.05), cotovelo=None); p[f"dedos_{l}"] = P.G.mao("relaxada")
    return p


def seb_sentado(Pc, tl, vista="perfil", direcao=1, rosto="sereno", gole=None, item=True, giro=None):
    """Trajeto do Seu Sebastião no sofá; gole(tl) → 0..1; giro = (t0, vistas) para virar a cabeça/corpo para a janela."""
    trj = tr(SB, Pc, SEB_SOFA, vista, direcao, rosto, base=lambda v, t: sentado_sofa(SB, v, t, 0.0, item))
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: sentado_sofa(SB, v, t, gole(tl_) if gole else 0.0, item), ease=1e-4)
    if giro:
        trj.faz(tipo="virar", t0=giro[0], vistas=giro[1], passo=0.11, base=lambda v, t: sentado_sofa(SB, v, t, 0.0, False))
    st = ator(trj, tl)
    if item and st["vista"] == "perfil":
        st["item"] = ("xicara", "d")
    st["sem_sombra"] = True; st["apoio"] = ("sofá", 0.85, ASSENTO, True)
    return trj, st


def du_sala(Pc, tl, rosto="curioso", fn=None, vista="frente"):
    trj = tr(DU, Pc, DU_SALA, vista, 1, rosto)
    trj.clip = (DU_SALA[0], -2.8, 0.7)
    if fn:
        trj.faz(tipo="funcao", t0=0.0, fn=fn, ease=0.35)
    return trj


def multidao(Pc, tl, n=34, y0=7.0, y1=20.5, x0=-6.4, x1=6.2, vista="frente", direcao=1, rosto="neutro", semente=12, evitar=None, fn=None,
             reacao=None):
    """Moradores espalhados (ruas e calçadas), virados para a câmera; reacao = (t, rosto) troca a expressão de todos."""
    rng = np.random.default_rng(semente); elenco = MORADORES + [JC, ES, MA, PA]; sts = []; tent = 0; pts = []
    while len(pts) < n and tent < 2000:
        tent += 1; x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if evitar and any(a <= x <= b and c <= y <= d for a, c, b, d in evitar):
            continue
        if any((x - a) ** 2 + (y - b) ** 2 < 0.55 ** 2 for a, b in pts):
            continue
        pts.append((x, y))
    for i, (x, y) in enumerate(pts):
        P = elenco[i % len(elenco)]; z = 0.15 if abs(x) > 3.7 else 0.0
        trj = tr(P, Pc, (x, y, z), vista, direcao, rosto)
        fase = rng.uniform(0, 3)
        if fn:
            trj.faz(tipo="funcao", t0=0.0, fn=(lambda P_, f_: lambda v, t, tl_: fn(P_, v, t + f_, tl_))(P, fase), ease=0.4)
        if reacao:
            trj.rosto(reacao[0] + rng.uniform(0, 0.25), rosto_de(P, reacao[1]), (0.0, 0.0))
        st = ator(trj, tl)
        sts.append(st)
    return sts


def fundo_multidao(est, y0=-6.0, y1=6.0, n=90, semente=5, cor=0xFF3A3346):
    """Mais gente ao fundo ("centenas"): silhuetas pequenas e sem detalhe, atrás dos moradores desenhados."""
    rng = np.random.default_rng(semente); pts = [(rng.uniform(-6.3, 6.3), rng.uniform(y0, y1)) for _ in range(n)]
    pts.sort(key=lambda p: -p[1])

    def f(cv, X):
        for x, y in pts:
            z = 0.15 if abs(x) > 3.7 else 0.0
            px, py = X.tela((x, y, z)); _, pt_ = X.tela((x, y, z + 1.7)); h = py - pt_
            if h > 2:
                G8.silhueta_pessoa(cv, px, py, h, cor)
    return obj(est, f)


def vivo_falando(P, v, t, tl_, forca=0.8, lado="d"):
    return gesto_fala(P, v, t, tl_, forca, lado)


def bracos_cima(P, v, t, k=1.0):
    p = pose(P, v, t, braco_d=150 * k, antebraco_d=20 * k, braco_e=-150 * k, antebraco_e=-20 * k)
    p["dedos_d"] = P.G.mao("aberta"); p["dedos_e"] = P.G.mao("aberta"); return p


def punhos_lado(P, v, t, k=1.0):
    p = pose(P, v, t, braco_d=14 * k, antebraco_d=24 * k, braco_e=-14 * k, antebraco_e=-24 * k)
    p["dedos_d"] = P.G.mao("punho"); p["dedos_e"] = P.G.mao("punho"); return p


def correr_perfil(P, Pc, p0, eixo, sentido, tl, mult=1.0, rosto="determinado"):
    trj = tr(P, Pc, p0, "perfil", sentido, rosto)
    trj.faz(tipo="correr", t0=0.0, dur=99.0, vista="perfil", eixo_vet=V(eixo, float), sentido=sentido)
    return trj


# 1. a janela
def A01(tl, d):   # "Dudu estava olhando pela janela daquela mansão gigantesca,": de dentro, o rosto do Dudu na janela; a câmera chega perto
    Pc = placa("SAL_dudu")
    trj = du_sala(Pc, tl, "curioso", lambda v, t, tl_: pose(DU, v, t, tronco=-3 * suave(tl_ / 1.2), cabeca=-4))
    trj.rosto(0.0, "curioso", (0.1, 0.2)).rosto(1.4, "curioso", (0.15, 0.3))
    return dict(placa="SAL_dudu", cam=cam(Pc, (DU_SALA[0], DU_SALA[1], 1.42), tl, d, 1.0, 1.3, curva=suave), atores=[ator(trj, tl)], hora="sala", ceu_janela=True,
                apoios=[("parede da janela", -3.0, 0.7, False)])


def A02(tl, d):   # "sem acreditar no que seus olhos estavam vendo...": por cima do ombro do Dudu, a sala: alguém no sofá
    Pc = placa("SAL_janela")
    du = tr(DU, Pc, (0.55, -3.3, -0.1), "costas", 1, "curioso")
    du.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(DU, v, t, tronco=4, cabeca=3), ease=0.3)
    trj, sb = seb_sentado(Pc, tl, "costas", 1, "sereno", item=False); sb["clip_mundo"] = ENCOSTO
    est = dict(placa="SAL_janela", cam=cam(Pc, (0.1, 0.0, 1.25), tl, d, 1.3, 1.6, xf=0.46, curva=suave), atores=[ator(du, tl, desfoque=9), sb], hora="sala")
    return est


# 2. Seu Sebastião
def B03(tl, d):   # "Sentado no sofá, tomando tranquilamente uma xícara de café,": de lado, sentado de perfil, o gole
    Pc = placa("SAL_lado"); tt = wl("B03", "tranquilamente")
    g = lambda s: suave((s - tt + 0.2) / 0.6) * (1 - suave((s - tt - 1.1) / 0.6))
    trj, st = seb_sentado(Pc, tl, "perfil", 1, "sereno", gole=g)
    trj.rosto(0.0, "sereno", (0.4, 0.0)).rosto(tt + 0.3, "dormindo").rosto(tt + 1.0, "sereno", (0.4, 0.0))
    return dict(placa="SAL_lado", cam=cam(Pc, (SEB_SOFA[0], SEB_SOFA[1] + 0.15, 0.9), tl, d, 1.35, 1.65, curva=suave), atores=[st], hora="sala", prof_fator=0.42,
                apoios=[("sofá", 0.85, ASSENTO, True)])


def B04(tl, d):   # "estava Seu Sebastião!": de frente, da cintura para cima; o nome
    Pc = placa("SAL_frente"); ts = wl("B04", "sebastião")
    trj, st = seb_sentado(Pc, tl, "frente", 1, "convencido", item=False)
    trj.rosto(0.0, "sereno", (0.0, 0.0)).rosto(ts, "convencido", (0.0, 0.0))
    est = dict(placa="SAL_frente", cam=cam(Pc, (SEB_SOFA[0], SEB_SOFA[1], 1.05), tl, d, 2.25, 2.55, curva=suave), atores=[st], hora="sala")
    return fx(est, lambda cv, X: GF.rotulo(cv, "SEU SEBASTIÃO", None, *X.cabeca(0, 0.9, -0.2)[:2], lado=1, k=k_(tl, ts - 0.1, 0.35)))


# 3. a lembrança: a portinha do muro (flashback em moldura oval)
def C05(tl, d):   # "O mesmo senhor que todos os dias atravessava": ele caminha até a porta do muro
    Pc = placa("MUR_porta")
    trj = tr(SB, Pc, (-4.45, 21.95, 0.0), "costas", 1, "sereno")      # anda na diagonal até a porta (dentro do quadro desde o início)
    trj.faz(tipo="andar", t0=0.0, dur=99, vista="costas", eixo_vet=V((-0.45, 0.89, 0.0)), sentido=1)
    st = ator(trj, tl); pos = V(st["pos"], float); pos[1] = min(pos[1], MY - 0.12); st["pos"] = pos
    return dict(placa="MUR_porta", cam=cam(Pc, (PX, MY - 1.0, 1.3), tl, d, 1.1, 1.3, curva=suave), atores=[st], hora="tarde", flashback=True)


def C06(tl, d):   # "aquela pequena porta no muro.": de perto, a porta abre e ele some no vão
    Pc = placa("MUR_porta_perto"); tp = wl("C06", "porta")
    trj = tr(SB, Pc, (PX + 0.1, MY - 0.55, 0.15), "costas", 1, "sereno")
    trj.faz(tipo="andar", t0=tp + 0.2, dur=99, vista="costas", eixo_vet=V((0.0, 1.0, 0.0)), sentido=1)
    st = ator(trj, tl); pos = V(st["pos"], float); pos[1] = min(pos[1], MY - 0.12); st["pos"] = pos
    st["alfa"] = 1.0 - cl((tl - tp - 0.6) / 0.35)
    est = dict(placa="MUR_porta_perto", cam=cam(Pc, (PX, MY, 1.5), tl, d, 1.0, 1.1, curva=suave), atores=[st] if st["alfa"] > 0.01 else [],
               hora="tarde", flashback=True)
    porta_aberta(est, cl((tl - tp + 0.15) / 0.4))
    if not est["atores"]:
        est["prof_objs"] = 2.5
    return est


# 4. paralisado, e o olhar
def D07(tl, d):   # "Dudu ficou paralisado.": o susto; a câmera entra e o fundo gira (efeito vertigem)
    Pc = placa("SAL_dudu"); tp = wl("D07", "paralisado")
    trj = du_sala(Pc, tl, "surpresa", lambda v, t, tl_: pose(DU, v, t, tronco=-5 * suave(tl_ / 0.2), braco_d=6, braco_e=-6))
    trj.rosto(0.0, "surpresa", (0.0, 0.0))
    est = dict(placa="SAL_dudu", cam=cam(Pc, (DU_SALA[0], DU_SALA[1], 1.5), tl, d, 2.3, 2.75, curva=suave), atores=[ator(trj, tl)], hora="sala", ceu_janela=True,
               tremida=(tp, tp + 0.35), tremida_forca=0.3, apoios=[("parede da janela", -3.0, 0.7, False)])
    return est


def E08(tl, d):   # "Mas, antes que pudesse perguntar qualquer coisa,": da lareira, o Seu Sebastião em primeiro plano, o Dudu na janela lá atrás
    Pc = placa("SAL_frente")
    g = lambda s: suave((s - 0.4) / 0.6) * (1 - suave((s - 1.6) / 0.5))
    trj, st = seb_sentado(Pc, tl, "frente", 1, "sereno", item=False)
    du = du_sala(Pc, tl, "aflito", lambda v, t, tl_: pose(DU, v, t, braco_d=10, braco_e=-10))
    est = dict(placa="SAL_frente", cam=cam(Pc, (-0.1, -0.4, 1.2), tl, d, 1.12, 1.28, xf=0.5, curva=suave), atores=[st, ator(du, tl, desfoque=11)], hora="sala")
    return est


def E09(tl, d):   # "Seu Sebastião olhou diretamente para ele e disse:": por cima do ombro do Dudu: ele vira a cabeça para a janela
    Pc = placa("SAL_janela"); to = wl("E09", "olhou")
    du = tr(DU, Pc, (0.6, -3.3, -0.1), "costas", 1, "aflito")
    trj, sb = seb_sentado(Pc, tl, "costas", 1, "sereno", item=False, giro=(to + 0.05, ["costas", "tres_quartos"]))
    trj.rosto(0.0, "sereno").rosto(to + 0.3, "convencido", (0.0, 0.0)); sb["clip_mundo"] = ENCOSTO
    return dict(placa="SAL_janela", cam=cam(Pc, (SEB_SOFA[0], SEB_SOFA[1], 1.15), tl, d, 1.9, 2.25, xf=0.48, curva=suave), atores=[ator(du, tl, desfoque=9), sb],
                hora="sala")


def F10(tl, d):   # '"Então você finalmente descobriu..."': bem perto do rosto dele por cima do sofá
    Pc = placa("SAL_perto")
    trj, sb = seb_sentado(Pc, tl, "frente", 1, "falando", item=False)
    trj.rosto(0.0, "falando", (0.0, 0.0)).rosto(1.6, "convencido", (0.0, 0.0))
    return dict(placa="SAL_perto", cam=cam(Pc, (SEB_SOFA[0], SEB_SOFA[1], 1.05), tl, d, 1.05, 1.25, curva=suave), atores=[sb], hora="sala")


def G11(tl, d):   # "Dudu perguntou, assustado:": o Dudu na janela, de frente
    Pc = placa("SAL_dudu")
    trj = du_sala(Pc, tl, "aflito", lambda v, t, tl_: pose(DU, v, t, braco_d=18, antebraco_d=40, braco_e=-18, antebraco_e=-40))
    return dict(placa="SAL_dudu", cam=cam(Pc, (DU_SALA[0], DU_SALA[1], 1.5), tl, d, 2.1, 2.35, curva=suave), atores=[ator(trj, tl)], hora="sala", ceu_janela=True,
                apoios=[("parede da janela", -3.0, 0.7, False)])


def G12(tl, d):   # '"Foi você que criou esse muro? Você sabia que os dois lados eram praticamente iguais?"': falando, a mão aberta
    Pc = placa("SAL_dudu"); tv = wl("G12", "você", perto=INI["G12"] + 1.9)
    trj = du_sala(Pc, tl, "falando", lambda v, t, tl_: gesto_fala(DU, v, t, tl_, 0.9, "d"))
    trj.rosto(0.0, "falando", (0.0, 0.0)).rosto(tv + 1.2, "preocupado", (0.0, 0.0))
    return dict(placa="SAL_dudu", cam=cam(Pc, (DU_SALA[0], DU_SALA[1], 1.45), tl, d, 1.75, 2.05, curva=suave), atores=[ator(trj, tl)], hora="sala", ceu_janela=True,
                apoios=[("parede da janela", -3.0, 0.7, False)])


def H13(tl, d):   # "Seu Sebastião deu uma risada e respondeu:": a risada (HA HA)
    Pc = placa("SAL_perto"); tr_ = wl("H13", "risada")
    trj, sb = seb_sentado(Pc, tl, "frente", 1, "alegria", item=False)
    trj.faz(tipo="funcao", t0=tr_ - 0.2, fn=lambda v, t, tl_: dict(sentado_sofa(SB, v, t, 0, False), tronco=-6 * abs(math.sin(tl_ * 9)), cabeca=-5), ease=0.15)
    trj.rosto(0.0, "convencido").rosto(tr_ - 0.1, "grito_feliz", (0.0, -0.3))
    est = dict(placa="SAL_perto", cam=cam(Pc, (SEB_SOFA[0], SEB_SOFA[1], 1.05), tl, d, 1.0, 1.2, curva=suave), atores=[sb], hora="sala")
    return fx(est, lambda cv, X: GX.risada(cv, *X.cabeca(0), tl - tr_ + 0.2, k_(tl, tr_, 0.3)))


def H14(tl, d):   # '"Claro que sabia!"': mais perto, falando
    Pc = placa("SAL_perto")
    trj, sb = seb_sentado(Pc, tl, "frente", 1, "falando", item=False)
    return dict(placa="SAL_perto", cam=cam(Pc, (SEB_SOFA[0], SEB_SOFA[1], 1.07), tl, d, 1.3, 1.45, curva=suave), atores=[sb], hora="sala")


# 5. a mentira
def I15(tl, d):   # "Durante todos esses anos, fiz os moradores acreditarem que existia um lado rico e um lado pobre.": a cidade do alto
    Pc = placa("MUR_cidade"); tri, tpo = wl("I15", "rico"), wl("I15", "pobre")
    est = dict(placa="MUR_cidade", cam=cam(Pc, (-1.0, 24.0, 10.0), tl, d, 1.0, 1.2, curva=suave), hora="tarde")

    def f(cv, X):      # o lado rico fica no alto, sobre as nuvens, atrás do muro; o pobre é a rua embaixo
        x, y = X.tela((-1.0, 48.0, TZ + 0.5)); GF.rotulo(cv, "LADO RICO", None, x, max(150.0, y), lado=1, k=k_(tl, tri - 0.1, 0.3), cor=GX.OURO)
        x, y = X.tela((-2.5, 21.0, 0.0)); GF.rotulo(cv, "LADO POBRE", None, x, min(OH * 0.64, y), lado=-1, k=k_(tl, tpo - 0.1, 0.3), cor=0xFFB0B8C4)
    return fx(est, f)


def J16(tl, d):   # "Enquanto eles brigavam e se odiavam,": dois moradores discutindo diante do muro
    Pc = placa("MUR_rua"); sts = []
    for P, x, dr, l in ((PA, -0.95, 1, "d"), (JC, -0.05, -1, "e")):
        trj = tr(P, Pc, (x, 7.0, 0.0), "perfil", dr, "furioso")
        trj.faz(tipo="funcao", t0=0.0, fn=(lambda P_, l_: lambda v, t, tl_: gesto_fala(P_, v, t, tl_ + (0.5 if l_ == "e" else 0), 1.1, "d"))(P, l), ease=0.3)
        sts.append(ator(trj, tl))
    est = dict(placa="MUR_rua", cam=cam(Pc, (-0.5, 7.0, 1.3), tl, d, 1.3, 1.5, curva=suave), atores=sts, hora="tarde")
    return fx(est, lambda cv, X: [G8.vapor_raiva(cv, *X.cabeca(i), tl + i, 1.0) for i in range(2)])


def J17(tl, d):   # "eu controlava tudo daqui de cima!": a câmera abre: fios de marionete descem sobre os dois
    est = J16(tl + 1.9, d); Pc = placa("MUR_rua")
    est["cam"] = cam(Pc, (-0.5, 7.0, 1.7), tl, d, 1.15, 1.02, curva=suave)

    def f(cv, X):
        alvos = []
        for i in range(2):
            x, y, u = X.cabeca(i, 0.0, -0.5); alvos.append((x, y))
            for dx in (-0.9, 0.9):
                a, b, _ = X.cabeca(i, dx, 2.2); alvos.append((a, b))
        GX.fios_marionete(cv, (OW * 0.5, OH * 0.08), alvos, tl, k_(tl, 0.0, 0.5))
    return fx(est, f)


def J18(tl, d):   # "daqui de cima!": o sorriso dele, a mão aberta
    Pc = placa("SAL_perto")
    trj, sb = seb_sentado(Pc, tl, "frente", 1, "convencido", item=False)
    return dict(placa="SAL_perto", cam=cam(Pc, (SEB_SOFA[0], SEB_SOFA[1], 1.05), tl, d, 1.2, 1.38, curva=suave), atores=[sb], hora="sala")


def K19(tl, d):   # "Dudu não conseguia acreditar.": balança a cabeça devagar
    Pc = placa("SAL_dudu")
    trj = du_sala(Pc, tl, "triste", lambda v, t, tl_: pose(DU, v, t, cabeca=7 * math.sin(tl_ * 4.2) * (1 - suave(tl_ / 1.4)), tronco=2))
    return dict(placa="SAL_dudu", cam=cam(Pc, (DU_SALA[0], DU_SALA[1], 1.5), tl, d, 2.2, 2.45, curva=suave), atores=[ator(trj, tl)], hora="sala", ceu_janela=True,
                apoios=[("parede da janela", -3.0, 0.7, False)])


# 6. de onde vem o luxo
def L20(tl, d):   # "Seu Sebastião explicou que": ele explica, gesticulando
    Pc = placa("SAL_lado")
    trj, st = seb_sentado(Pc, tl, "perfil", 1, "falando", item=True)
    return dict(placa="SAL_lado", cam=cam(Pc, (SEB_SOFA[0], SEB_SOFA[1] + 0.1, 0.95), tl, d, 1.6, 1.85, curva=suave), atores=[st], hora="sala", prof_fator=0.42,
                apoios=[("sofá", 0.85, ASSENTO, True)])


def L21(tl, d):   # "a mansão,": a fachada de mármore
    Pc = placa("MAN_fachada")
    return dict(placa="MAN_fachada", cam=cam(Pc, (-5.0, 0.0, 4.5), tl, d, 1.0, 1.15, curva=suave), hora="ceu")


def ceu_escada(cv, X):
    """Céu da escada de ouro (placa ESC_lado): gradiente por cima do céu estourado, horizonte no mar de nuvens lá longe."""
    _, yh = X.tela((-3.0, 400.0, 0.0))
    GX.ceu_gradiente(cv, OW, max(OH * 0.2, min(OH * 0.6, yh)), 0.85)


def L22(tl, d):   # "a escada dourada e todo aquele luxo": a escada de ouro subindo
    Pc = placa("ESC_lado")
    est = dict(placa="ESC_lado", cam=cam(Pc, (-3.0, 44.0, TZ + 9.5), tl, d, 1.0, 1.15, curva=suave), hora="ceu", exp_extra=-0.9)
    fx(est, ceu_escada)
    return fx(est, lambda cv, X: G10.brilhos_ouro(cv, *X.tela((-3.0, 46.0, TZ + 10.0)), 220, tl, 1.0))


def L23(tl, d):   # "eram sustentados pelo trabalho e pelo dinheiro": moedas sobem pela escada
    Pc = placa("ESC_lado")
    est = dict(placa="ESC_lado", cam=cam(Pc, (-3.0, 46.0, TZ + 11.0), tl, d, 1.2, 1.4, curva=suave), hora="ceu", exp_extra=-0.9)
    fx(est, ceu_escada)
    return fx(est, lambda cv, X: GX.moedas_subindo(cv, (-0.05 * OW, 0.66 * OH), (1.05 * OW, 0.1 * OH), tl, k_(tl, 0.0, 0.4), n=34, r=26))   # ao longo da escada na tela


def L24(tl, d):   # "que ele tirava dos próprios moradores.": moradores trabalhando; as moedas saem deles e sobem
    Pc = placa("POB_casas"); sts = []
    for i, (P, x, y) in enumerate(((MA, -5.2, 6.6), (PA, -4.6, 9.0))):     # cansados: enxuga o suor da testa / os ombros caem
        trj = tr(P, Pc, (x, y, 0.15), "tres_quartos", 1, "exausto")
        if i == 0:
            trj.faz(tipo="funcao", t0=0.2, fn=(lambda P_: lambda v, t, tl_: dict(mao_cabeca(P_, v, t, suave(tl_ / 0.5)), tronco=4))(P), ease=0.3)
        else:
            trj.faz(tipo="funcao", t0=0.0, fn=(lambda P_: lambda v, t, tl_: pose(P_, v, t, braco_d=4, antebraco_d=8, braco_e=-4, antebraco_e=-8,
                                                                                  tronco=7 + 2 * math.sin(tl_ * 2.2), cabeca=8))(P), ease=0.3)
        sts.append(ator(trj, tl))
    est = dict(placa="POB_casas", cam=cam(Pc, (-4.9, 7.8, 1.0), tl, d, 1.5, 1.65, curva=suave), atores=sts, hora="tarde")

    def f(cv, X):
        for i in range(2):
            x, y, u = X.cabeca(i)
            GX.moedas_subindo(cv, (x, y + u), (OW * 0.5 + (i - 0.5) * 200, -80), tl + i * 0.3, k_(tl, 0.2 + 0.3 * i, 0.4), n=12, r=16, curva=0.15, semente=i + 4)
    return fx(est, f)


# 7. a volta
def M25(tl, d):   # "Revoltado,": o rosto do Dudu muda; o vapor da raiva
    Pc = placa("SAL_dudu")
    trj = du_sala(Pc, tl, "furioso", lambda v, t, tl_: punhos_lado(DU, v, t, suave(tl_ / 0.3)))
    est = dict(placa="SAL_dudu", cam=cam(Pc, (DU_SALA[0], DU_SALA[1], 1.5), tl, d, 2.3, 2.6, curva=suave), atores=[ator(trj, tl)], hora="sala", ceu_janela=True,
               apoios=[("parede da janela", -3.0, 0.7, False)])
    return fx(est, lambda cv, X: G8.vapor_raiva(cv, *X.cabeca(0), tl, k_(tl, 0.2, 0.3)))


def M26(tl, d):   # "Dudu deu meia-volta e saiu correndo.": do lado de fora, ele vira e dispara de perfil
    Pc = placa("MAN_janela"); tv = 0.2
    trj = tr(DU, Pc, DU_JANELA, "costas", -1, "furioso")
    trj.faz(tipo="virar", t0=tv, vistas=["costas", "tres_quartos", "perfil"], passo=0.08, direcao=-1)
    trj.faz(tipo="correr", t0=tv + 0.3, dur=99, vista="perfil", eixo_vet=V((1.0, 0.0, 0.0)), sentido=-1)
    return dict(placa="MAN_janela", cam=cam(Pc, lambda s: V(ator(trj, s)["pos"]) + V((0, 0, 1.0)), tl, d, 1.1, 1.0, atraso=0.25),
                atores=[com_rastro(ator(trj, tl), lambda s: ator(trj, s), tl) if tl > tv + 0.45 else ator(trj, tl)], hora="ceu")


def N27(tl, d):   # "Desceu aquela escadaria dourada o mais rápido que conseguiu,": descendo a escada correndo, de perfil
    Pc = placa("ESC_lado"); y0 = 48.0; vel_ = AE.vel(DU, "corrida") * 1.0      # ×1,25 reprovou no QA de tremor

    def du(s):
        y = y0 - vel_ * s * INC[1]; st = ator(tr(DU, Pc, (ESC["x"], y, z_escada(y)), "perfil", -1, "determinado"), s)
        st["pose"], _ = DU.A.pose_locomocao(s, vista="perfil", tipo="corrida"); st["pos"] = V((ESC["x"], y, z_escada(y))); st["sem_sombra"] = True
        return st
    st = com_rastro(du(tl), du, tl)
    alvo = lambda s: V((ESC["x"], y0 - vel_ * s * INC[1], z_escada(y0 - vel_ * s * INC[1]) + 1.0))
    est = dict(placa="ESC_lado", cam=cam(Pc, alvo, tl, d, 1.75, 1.9, atraso=0.2), atores=[st], hora="ceu", exp_extra=-0.9)
    fx(est, ceu_escada)
    return fx(est, lambda cv, X: GF.linhas_velocidade(cv, tl, OW, OH, 0.6))


def N28(tl, d):   # "atravessou o caminho entre as nuvens": correndo sobre as nuvens
    Pc = placa("MAN_nuvens")
    trj = correr_perfil(DU, Pc, (6.0, -23.0, 0.0), (0.0, -1.0, 0.0), 1, tl)
    est = dict(placa="MAN_nuvens", cam=cam(Pc, lambda s: V(ator(trj, s)["pos"]) + V((0, 0, 0.9)), tl, d, 2.0, 2.2, atraso=0.25), atores=[com_rastro(ator(trj, tl), lambda s: ator(trj, s), tl)], hora="ceu",
               exp_extra=-0.9)

    def f(cv, X):
        _, yh = X.tela(V(ator(trj, tl)["pos"]) + V((0.0, -60.0, 0.0)))     # o horizonte lá atrás
        GX.ceu_gradiente(cv, OW, max(OH * 0.25, min(OH * 0.6, yh)), 0.85)
        GX.nuvens_passando(cv, tl, OW, OH, 1.0, sentido=1)                  # paralaxe de velocidade no primeiro plano
    return fx(est, f)


def _escalada_cena(est, E, st, x0, z0, tl, desde, pelo_menos=-99):
    """(copiado do EP10 v2) Furos (os que ficaram para trás e os novos), lascas e tremida a cada cravada; st = estado do ator na parede."""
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


def N29(tl, d):   # "e escalou novamente o muro usando suas duas cenouras.": a escalada rápida, de lado
    Pc = placa("MUR_esc_lado"); x0, z0 = -3.2, 5.0
    E = Escalada(DU, "perfil", t0=0.1, h=0.52, passo=0.2)     # h 0,34 e 0,46 reprovaram no QA de tremor (antebraço 5 trocas/s); 0,52 = 4
    trj = tr(DU, Pc, (x0, MY - 0.33, z0), "perfil", 1, "determinado")
    st = ator(trj, tl, item=("cenouras", 1.0)); st["pose"] = E.pose(tl); st["sem_sombra"] = True
    st["pos"] = V((x0, MY - 0.33, z0 + E.dz(tl)))
    est = dict(placa="MUR_esc_lado", cam=cam(Pc, lambda s_: V((x0, MY - 0.3, z0 + 1.5 + E.dz(s_))), tl, d, 1.55, 1.7, atraso=0.1),
               atores=[st], hora="tarde", apoios=[("muro", MY, 0.0, False)], prof_fator=0.8)
    return _escalada_cena(est, E, st, x0, z0, tl, desde=0, pelo_menos=-14)


def O30(tl, d):   # "Quando chegou ao outro lado, correu pelas ruas gritando:": correndo pela calçada, a câmera acompanha
    Pc = placa("MUR_corrida")
    trj = correr_perfil(DU, Pc, (-5.0, 11.6, 0.15), (0.0, -1.0, 0.0), -1, tl, rosto="furioso")
    est = dict(placa="MUR_corrida", cam=cam(Pc, lambda s: V(ator(trj, s)["pos"]) + V((0, 0, 1.0)), tl, d, 1.25, 1.3, atraso=0.2), atores=[com_rastro(ator(trj, tl), lambda s: ator(trj, s), tl)], hora="tarde")
    return fx(est, lambda cv, X: GF.linhas_velocidade(cv, tl, OW, OH, 0.4))


def O31(tl, d):   # '"ACORDEM! EU DESCOBRI QUEM ESTÁ POR TRÁS DE TUDO!"': de frente, gritando com as mãos em concha; a onda do grito
    Pc = placa("MUR_rua")
    trj = tr(DU, Pc, (-0.6, 5.0, 0.0), "frente", 1, "furioso")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: dict(bracos_abertos(DU, v, t, 1.0, ab=118, ante=28), cabeca=-5, tronco=-3), ease=0.18)
    trj.rosto(0.0, "furioso", (0.0, -0.1))
    est = dict(placa="MUR_rua", cam=cam(Pc, (-0.6, 5.0, 1.45), tl, d, 1.9, 2.25, curva=suave), atores=[ator(trj, tl)], hora="tarde",
               tremida=(0.0, 0.45), tremida_forca=0.35)
    return fx(est, lambda cv, X: GX.onda_grito(cv, *X.cabeca(0, 0.0, 0.25)[:2], X.cabeca(0)[2], tl, 1.0))


def P32(tl, d):   # "Os moradores saíram de suas casas, sem entender nada.": as portas, os moradores saindo para a calçada
    Pc = placa("POB_casas"); te = wl("P32", "entender"); sts = []
    for i, (P, x, y) in enumerate(((MA, -6.4, 6.0), (MORADORES[1], -6.4, 8.8), (PA, -6.3, 11.0), (MORADORES[4], -6.4, 4.4))):
        trj = tr(P, Pc, (x, y, 0.15), "perfil", 1, "curioso")
        trj.faz(tipo="andar", t0=0.15 * i, dur=1.1, vista="perfil", eixo_vet=V((1.0, 0.0, 0.0)), sentido=1)
        trj.faz(tipo="virar", t0=0.15 * i + 1.1, vistas=["perfil", "tres_quartos", "frente"], passo=0.1)
        trj.faz(tipo="funcao", t0=max(te - 0.2, 0.15 * i + 1.1 + 0.4), fn=(lambda P_: lambda v, t, tl_: mao_cabeca(P_, v, t, suave(tl_ / 0.35)))(P), ease=0.2)   # só depois de virar (sem tremor)
        sts.append(ator(trj, tl))
    est = dict(placa="POB_casas", cam=cam(Pc, (-5.8, 7.6, 1.0), tl, d, 1.3, 1.45, curva=suave), atores=sts, hora="tarde")
    return fx(est, lambda cv, X: [G9.interrogacoes(cv, *X.cabeca(i), tl, k_(tl, te + 0.1 * i, 0.3), n=2) for i in range(4)])


def Q33(tl, d):   # "Dudu apontou para a pequena porta no muro e revelou:": de trás dele, a rua; ele aponta a porta lá no fundo; lupa na porta (v23)
    Pc = placa("MUR_rua"); ta = wl("Q33", "apontou"); tp = wl("Q33", "porta")
    trj = tr(DU, Pc, (0.9, 5.2, 0.0), "perfil", -1, "determinado")
    trj.faz(tipo="funcao", t0=ta - 0.1, fn=lambda v, t, tl_: apontar(DU, v, t, suave(tl_ / 0.3), alto=0.45), ease=0.15)
    sts = [ator(trj, tl)] + multidao(Pc, tl, n=12, y0=9.0, y1=15.0, x0=-4.2, x1=2.0, vista="tres_quartos", direcao=1, rosto="curioso", semente=3,
                                    evitar=[(-3.7, 8.5, -0.8, 15.5)])   # corredor até a porta
    est = dict(placa="MUR_rua", cam=cam(Pc, (-1.2, 13.0, 1.7), tl, d, 1.0, 1.12, curva=suave), atores=sts, hora="tarde", foco_forca=6.0)

    def f(cv, X):   # lupa na pequena porta, no alto do quadro, com a etiqueta
        x, y = X.tela((PX, MY - 0.75, 0.95)); k = k_(tl, tp - 0.1, 0.25)
        if k > 0 and not str(est.get("id", "")).endswith("s1"):     # só no plano principal (o subcorte reenquadra depois)
            ox, oy, r = OW * 0.36, OH * 0.2, OW * 0.17
            est["_lupa"] = (x, y, r, 2.4, k, ox, oy)
            GX.etiqueta(cv, "a porta", ox, oy + r + 58, k, tam=44)
    return fx(est, f)


def Q34(tl, d):   # '"É O SEU SEBASTIÃO!"': close, gritando e apontando
    Pc = placa("MUR_porta")      # (a câmera da porta de perto fica rente à porta: o Dudu ficaria atrás dela)
    trj = tr(DU, Pc, (-3.7, 22.5, 0.0), "tres_quartos", -1, "furioso")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: apontar(DU, v, t, 1.0, alto=0.3), ease=0.1)
    trj.rosto(0.0, "furioso", (-0.3, 0.0))
    est = dict(placa="MUR_porta", cam=cam(Pc, (-3.7, 22.5, 1.42), tl, d, 1.55, 1.8, curva=suave), atores=[ator(trj, tl)], hora="tarde",
               tremida=(0.0, 0.3), tremida_forca=0.3)
    return fx(est, lambda cv, X: GX.onda_grito(cv, *X.cabeca(0, -0.2, 0.25)[:2], X.cabeca(0)[2], tl, 1.0, lado=-1))


def Q35(tl, d):   # '"ELE MENTIU PRA TODO MUNDO!"': de cima: a multidão vira para ele
    Pc = placa("MUR_alto_mult")
    sts = multidao(Pc, tl, n=36, y0=12.0, y1=20.0, rosto="curioso", semente=8, evitar=[(-4.4, 19.6, -3.0, 22.0)])
    du = tr(DU, Pc, (-3.7, 20.8, 0.0), "frente", 1, "furioso")
    du.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: bracos_abertos(DU, v, t, 0.8), ease=0.2)
    est = dict(placa="MUR_alto_mult", cam=cam(Pc, (-3.0, 17.0, 0.5), tl, d, 1.1, 1.25, curva=suave), atores=sts + [ator(du, tl)], hora="tarde")
    return est     # (de cima, as silhuetas do fundo cairiam perto da câmera)


def Q36(tl, d):   # '"OS DOIS LADOS SÃO IGUAIS!"': tela dividida (o lado de cá e o de lá) e o sinal de igual
    a = dict(placa="POB_casas", cam=cam(placa("POB_casas"), (-6.0, 8.0, 2.4), tl, d, 1.0, 1.1), hora="tarde")
    b = dict(placa="MUR_calcada", cam=cam(placa("MUR_calcada"), (-6.0, 14.5, 2.2), tl, d, 1.0, 1.1), hora="tarde")
    return dict(split=[a, b], split_k=k_(tl, 0.15, 0.3))


def Q37(tl, d):   # '"ELE FEZ A GENTE ACREDITAR QUE ÉRAMOS DIFERENTES PARA CONTROLAR NOSSA VIDA!"': a multidão; os fios aparecem… e arrebentam
    Pc = placa("MUR_multidao"); tv = wl("Q37", "vida")
    sts = multidao(Pc, tl, n=26, y0=9.0, y1=19.5, rosto="preocupado", semente=21, reacao=(tv, "bravo"))
    est = dict(placa="MUR_multidao", cam=cam(Pc, (-2.6, 14.0, 1.4), tl, d, 1.15, 1.35, curva=suave), atores=sts, hora="tarde")
    fundo_multidao(est, y0=-6.0, y1=9.0, n=110)

    def f(cv, X):
        k = k_(tl, 0.3, 0.6) * (1 - cl((tl - tv) / 0.12))
        if k > 0:
            GX.fios_marionete(cv, (OW * 0.5, OH * 0.04), [X.cabeca(i, 0, -0.5)[:2] for i in range(0, len(sts), 3)], tl, k)
        if tl >= tv:
            GF.brilhos(cv, OW * 0.5, OH * 0.12, 260, tl - tv, n=18, forca=1.0 - cl((tl - tv) / 0.6))
    return fx(est, f)


# 8. o silêncio
def R38(tl, d):   # "Naquele momento, todos ficaram em silêncio.": de cima, todos parados; a câmera desce devagar
    Pc = placa("MUR_alto_mult")
    sts = multidao(Pc, tl, n=40, y0=10.5, y1=20.5, rosto="triste", semente=8)
    est = dict(placa="MUR_alto_mult", cam=cam(Pc, (-3.0, 17.0, 0.5), tl, d, 1.0, 1.18, curva=suave), atores=sts, hora="tarde")
    return est


def R39(tl, d):   # "Alguns começaram a chorar.": uma moradora chora
    Pc = placa("MUR_calcada")
    trj = tr(ES, Pc, (-5.05, 14.4, 0.15), "frente", 1, "triste")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(ES, v, t, cabeca=-6, tronco=4, braco_d=6, braco_e=-6), ease=0.4)
    est = dict(placa="MUR_calcada", cam=cam(Pc, (-5.05, 14.4, 1.45), tl, d, 2.2, 2.45, curva=suave), atores=[ator(trj, tl)], hora="tarde")
    return fx(est, lambda cv, X: GX.lagrimas(cv, *X.cabeca(0), tl, k_(tl, 0.2, 0.6)))


def R40(tl, d):   # "Outros ficaram furiosos.": outro morador, punhos fechados e o vapor
    Pc = placa("MUR_calcada")
    trj = tr(MORADORES[3], Pc, (-5.1, 13.4, 0.15), "frente", 1, "furioso")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: punhos_lado(MORADORES[3], v, t, suave(tl_ / 0.3)), ease=0.2)
    est = dict(placa="MUR_calcada", cam=cam(Pc, (-5.1, 13.4, 1.45), tl, d, 2.1, 2.4, curva=suave), atores=[ator(trj, tl)], hora="tarde")
    return fx(est, lambda cv, X: G8.vapor_raiva(cv, *X.cabeca(0), tl, k_(tl, 0.15, 0.3)))


# 9. sem saída
def S41(tl, d):   # "E quando Seu Sebastião apareceu na pequena porta,": a porta abre; ele sai, tranquilo
    Pc = placa("MUR_porta_perto"); ta = wl("S41", "apareceu")
    trj = tr(SB, Pc, (PX + 0.05, MY - 0.15, 0.15), "frente", 1, "sereno")
    trj.faz(tipo="andar", t0=ta + 0.3, dur=0.8, vista="frente", eixo_vet=V((0.0, -1.0, 0.0)), sentido=1)
    st = ator(trj, tl); st["alfa"] = cl((tl - ta - 0.1) / 0.3)
    est = dict(placa="MUR_porta_perto", cam=cam(Pc, (PX, MY - 0.5, 1.4), tl, d, 1.25, 1.45, curva=suave), atores=[st] if st["alfa"] > 0.01 else [], hora="tarde")
    porta_aberta(est, cl((tl - ta + 0.2) / 0.4))
    if not est["atores"]:
        est["prof_objs"] = 2.5
    return est


def S42(tl, d):   # "encontrou centenas de moradores esperando por ele.": da porta: a rua tomada de gente
    Pc = placa("MUR_multidao")
    sts = multidao(Pc, tl, n=30, y0=9.0, y1=20.0, rosto="bravo", semente=33, fn=lambda P, v, t, tl_: punhos_lado(P, v, t, 1.0))
    est = dict(placa="MUR_multidao", cam=cam(Pc, (-2.6, 13.0, 1.3), tl, d, 1.0, 1.15, curva=suave), atores=sts, hora="tarde")
    return fundo_multidao(est, y0=-6.0, y1=9.0, n=130)


def T43(tl, d):   # "Pela primeira vez, ele não tinha para onde fugir.": o medo; olha para um lado e para o outro; o fundo estica (vertigem)
    Pc = placa("MUR_porta_perto"); tf = wl("T43", "fugir")
    trj = tr(SB, Pc, (PX + 0.05, MY - 0.7, 0.15), "frente", 1, "medo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(SB, v, t, braco_d=14, antebraco_d=40, braco_e=-14, antebraco_e=-40, tronco=-3), ease=0.3)
    trj.rosto(0.0, "medo", (-0.6, 0.0)).rosto(0.9, "medo", (0.6, 0.0)).rosto(tf, "medo", (0.0, 0.0))
    est = dict(placa="MUR_porta_perto", cam=cam(Pc, (PX + 0.05, MY - 0.7, 1.45), tl, d, 1.05, 1.3, curva=suave), atores=[ator(trj, tl)], hora="tarde",
               vertigem=True)

    def f(cv, X):   # anéis de mira em volta dele (v23): cercado
        x, y, u = X.cabeca(0); GX.aneis(cv, x, y + 0.9 * u, 2.6 * u, tl, k_(tl, tf - 0.2, 0.3))
    return fx(est, f)


# 10. o muro cai
def U44(tl, d):   # "Os moradores decidiram derrubar o muro,": de baixo, o muro racha com luz; tudo treme (a placa de baixo não mostra gente: testado)
    Pc = placa("MUR_base"); td = wl("U44", "derrubar")
    est = dict(placa="MUR_base", cam=cam(Pc, (-3.2, MY, 7.5), tl, d, 1.0, 1.2, curva=suave), hora="tarde",
               tremida=(td, d), tremida_forca=0.55)

    def f(cv, X):
        # só sobre a face do muro: recorta abaixo da aresta de cima (z = 16 m)
        a = X.tela((-16.0, MY - 0.75, 16.0)); b = X.tela((9.0, MY - 0.75, 16.0))
        clip = skia.Path(); clip.moveTo(a[0] - (b[0] - a[0]), a[1] - (b[1] - a[1])); clip.lineTo(b[0] + (b[0] - a[0]), b[1] + (b[1] - a[1]))
        clip.lineTo(OW * 3, OH * 3); clip.lineTo(-OW * 2, OH * 3); clip.close()
        cv.save(); cv.clipPath(clip, doAntiAlias=True)
        x, y = X.tela((-3.2, MY - 0.75, 6.0))
        GX.rachaduras(cv, x, y, OW * 0.9, cl((tl - td + 0.3) / 1.0))
        cv.restore()
        # cota da altura do muro (v23): linha ao longo da quina, do topo até a base, com o número ao lado
        k = k_(tl, 0.1, 0.3)
        if k > 0:
            xt, yt = X.tela((-6.0, MY - 0.75, 16.0)); xb, yb = X.tela((-6.0, MY - 0.75, 0.0))
            if yb > OH:
                fr = (OH - yt) / max(1.0, yb - yt); xb, yb = xt + (xb - xt) * fr, OH
            yb2 = yt + (yb - yt) * k; xb2 = xt + (xb - xt) * k
            p_ = G8.pt(0xFFFFFFFF, 0.9 * k); p_.setStyle(skia.Paint.kStroke_Style); p_.setStrokeWidth(4)
            cv.drawLine(xt, yt, xb2, yb2, p_); cv.drawLine(xt - 18, yt, xt + 18, yt, p_)
            ym = yt + (yb - yt) * 0.42; xm = xt + (xb - xt) * 0.42
            GX.etiqueta(cv, "16 m", xm + 95, ym, k)
    return fx(est, f)


def U45(tl, d):   # "e as duas partes da cidade": o muro desaba numa nuvem de poeira (clarão)
    Pc = placa("MUR_rua")
    est = dict(placa="MUR_rua", cam=cam(Pc, (-0.8, MY, 4.0), tl, d, 1.25, 1.03, curva=suave), hora="tarde", tremida=(0.0, 0.6), tremida_forca=0.7)

    def f(cv, X):
        _, yb = X.tela((-0.8, MY, 0.0))
        cv.drawRect(skia.Rect.MakeWH(OW, OH), G8.pt(0xFFFFF6E6, 0.9 * (1 - cl(tl / 0.25))))
        GX.poeira_queda(cv, OW, OH, yb, tl, cl(tl / 0.4))
    return fx(est, f)


def U46(tl, d):   # "finalmente se uniram.": sem o muro, no fim da tarde: os moradores dos dois lados vêm um ao encontro do outro
    Pc = placa("UNI_rua"); sts = []
    grupo_ = ((MORADORES[0], -2.7, 22.2, 1), (MA, -3.3, 22.9, 1), (PA, -2.4, 23.4, 1),
              (MORADORES[6], 1.9, 22.3, -1), (MORADORES[2], 2.5, 22.9, -1), (MORADORES[8], 2.1, 23.5, -1))
    for i, (P, x, y, sn) in enumerate(grupo_):
        trj = tr(P, Pc, (x, y, 0.0), "perfil", sn, "alegria")
        trj.faz(tipo="andar", t0=0.0, dur=1.3, vista="perfil", eixo_vet=V((1.0, 0.0, 0.0)), sentido=sn)
        trj.faz(tipo="funcao", t0=1.3, fn=(lambda P_: lambda v, t, tl_: bracos_abertos(P_, v, t, suave(tl_ / 0.3), ab=55))(P), ease=0.25)
        sts.append(ator(trj, tl))
    return dict(placa="UNI_rua", cam=cam(Pc, (-0.4, 22.8, 1.2), tl, d, 1.6, 1.8, curva=suave), atores=sts, hora="crep")


def U47(tl, d):   # "se uniram": do alto, a cidade sem o muro; confete
    Pc = placa("UNI_alto")
    sts = multidao(Pc, tl, n=32, y0=17.0, y1=31.0, x0=-6.0, x1=6.0, rosto="alegria", semente=44, fn=lambda P, v, t, tl_: bracos_cima(P, v, t, 0.5 + 0.5 * abs(math.sin(tl_ * 3 + t))))
    est = dict(placa="UNI_alto", cam=cam(Pc, (-1.0, 25.0, 0.0), tl, d, 1.0, 1.15, curva=suave), atores=sts, hora="crep")
    return fx(est, lambda cv, X: GX.confete(cv, tl, 1.0))


# 11. o Dudu
def V48(tl, d):   # "E Dudu?": ele se vira para nós
    Pc = placa("UNI_rua")
    trj = tr(DU, Pc, (-0.4, 17.0, 0.0), "costas", 1, "sereno")
    trj.faz(tipo="virar", t0=0.15, vistas=["costas", "tres_quartos", "frente"], passo=0.1)
    trj.rosto(0.0, "sereno").rosto(0.4, "sorriso", (0.0, 0.0))
    return dict(placa="UNI_rua", cam=cam(Pc, (-0.4, 17.0, 1.5), tl, d, 1.8, 2.1, curva=suave), atores=[ator(trj, tl)], hora="crep")


def V49(tl, d):   # "Dudu virou o garoto que revelou a maior mentira": o Dudu no meio da festa, braços para cima
    Pc = placa("UNI_rua")
    du = tr(DU, Pc, (-0.4, 17.0, 0.0), "frente", 1, "grito_feliz")
    du.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: bracos_cima(DU, v, t, suave(tl_ / 0.4)), ease=0.2)
    sts = [ator(du, tl)] + multidao(Pc, tl, n=14, y0=19.0, y1=23.2, x0=-4.0, x1=3.5, rosto="alegria", semente=7,
                                    fn=lambda P, v, t, tl_: bracos_cima(P, v, t, 0.6 + 0.4 * abs(math.sin(tl_ * 3 + t))))
    est = dict(placa="UNI_rua", cam=cam(Pc, (-0.4, 18.5, 1.4), tl, d, 1.3, 1.5, curva=suave), atores=sts, hora="crep")
    return fx(est, lambda cv, X: GX.confete(cv, tl, 1.0))


def V50(tl, d):   # "que aquela cidade já tinha conhecido.": o jornal do bairro
    return dict(insert=lambda t: GX.jornal_bairro(t, cl(tl / 0.5)))


# 12. a moral
def W51(tl, d):   # "Porque, no fim das contas, o muro mais difícil de derrubar nunca foi feito de tijolos...": o entulho, a câmera passa rente
    Pc = placa("UNI_rua")
    du = tr(DU, Pc, (1.2, MY - 1.8, 0.0), "tres_quartos", -1, "pensativo")
    return dict(placa="UNI_rua", cam=cam(Pc, lambda s: V((1.0 - 0.15 * s, MY - 1.8, 1.2)), tl, d, 2.1, 2.45, curva=suave), atores=[ator(du, tl)], hora="crep")


def W52(tl, d):   # "Foi feito de mentiras que fizeram as pessoas acreditarem que eram inimigas.": os tijolos de MENTIRA caem
    return dict(insert=lambda t: GX.insert_muro_mentiras(t, cl((tl - 0.6) / 2.6), 1.0))


def X53(tl, d):   # "E tu, teria coragem de enfrentar Seu Sebastião como Dudu fez?": o Dudu aponta para nós; balão e SEGUIR
    Pc = placa("UNI_rua"); tc = wl("X53", "coragem")
    trj = tr(DU, Pc, (-0.4, 17.0, 0.0), "frente", 1, "convencido")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: gesto_fala(DU, v, t, tl_, 0.8, "e"), ease=0.3)
    trj.faz(tipo="funcao", t0=tc + 0.6, fn=acena(DU, 1.0), ease=0.25)
    trj.rosto(0.0, "falando", (0.0, 0.0)).rosto(tc + 0.9, "sorriso", (0.0, 0.0))
    est = dict(placa="UNI_rua", cam=cam(Pc, (-0.4, 17.0, 1.45), tl, d, 1.7, 1.95, curva=suave), atores=[ator(trj, tl)], hora="crep")
    return fx(est, lambda cv, X: G9.cta(cv, cl((tl - 0.3) / 0.5), tl))


def FIM(tl, d):
    return dict(insert=lambda t: GX.cartela_final(t, tl / 1.6), sem_legenda=True)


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
    L = [("A01", 0.0, A01, None), ("A02", _c("sem", 3.77), A02, "chicote"),
         ("B03", _c("sentado", 6.67), B03, "corte"), ("B04", _c("estava", 10.75), B04, "crash"),
         ("C05", _c("o", 12.2), C05, "flash"), ("C06", _c("pequena", 15.43), C06, "corte"),
         ("D07", _c("dudu", 17.10), D07, "crash"), ("E08", _c("mas", 19.14), E08, "chicote"), ("E09", _c("olhou", 22.73), E09, "corte"),
         ("F10", _c("então", 25.38), F10, "crash"), ("G11", _c("dudu", 28.09), G11, "corte"), ("G12", _c("foi", 30.25), G12, "corte"),
         ("H13", _c("seu", 35.43), H13, "chicote"), ("H14", _c("claro", 38.09), H14, "crash"),
         ("I15", _c("durante", 39.41), I15, "chicote"), ("J16", _c("enquanto", 45.31), J16, "corte"), ("J17", _c("eu", 47.29), J17, "corte"),
         ("J18", _c("daqui", 48.51), J18, "crash"), ("K19", _c("dudu", 49.75), K19, "corte"),
         ("L20", _c("seu", 51.84), L20, "chicote"), ("L21", _c("mansão", 53.41), L21, "corte"), ("L22", _c("escada", 54.17), L22, "corte"),
         ("L23", _c("sustentados", 56.67), L23, "corte"), ("L24", _c("tirava", 59.41), L24, "corte"),
         ("M25", _c("revoltado", 61.40), M25, "crash"), ("M26", _c("deu", 62.65), M26, "corte"),
         ("N27", _c("desceu", 64.54), N27, "chicote"), ("N28", _c("atravessou", 68.07), N28, "chicote"), ("N29", _c("escalou", 70.09), N29, "chicote"),
         ("O30", _c("quando", 73.36), O30, "corte"), ("O31", _c("acordem", 76.44), O31, "crash"),
         ("P32", _c("os", 80.12), P32, "chicote"), ("Q33", _c("dudu", 83.29), Q33, "corte"), ("Q34", _c("é", 86.63), Q34, "crash"),
         ("Q35", _c("ele", 88.21), Q35, "corte"), ("Q36", _c("os", 90.07), Q36, "flash"), ("Q37", _c("ele", 91.91), Q37, "chicote"),
         ("R38", _c("naquele", 96.34), R38, "corte"), ("R39", _c("alguns", 99.30), R39, "corte"), ("R40", _c("outros", 101.29), R40, "crash"),
         ("S41", _c("e", 102.98), S41, "chicote"), ("S42", _c("encontrou", 106.15), S42, "corte"), ("T43", _c("pela", 109.16), T43, "crash"),
         ("U44", _c("os", 112.59), U44, "corte"), ("U45", _c("e", 114.91), U45, "flash"), ("U46", _c("duas", 115.27), U46, "corte"),
         ("U47", _c("se", 117.27), U47, "corte"), ("V48", _c("e", 118.33), V48, "chicote"), ("V49", _c("dudu", 119.13), V49, "corte"),
         ("V50", _c("mentira", 121.51), V50, "flash"), ("W51", _c("porque", 124.25), W51, "corte"), ("W52", _c("tijolos", 129.17), W52, "corte"),
         ("X53", _c("e", 134.92), X53, "chicote"), ("FIM", round(FIM_VOZ + 0.15, 3), FIM, "flash")]
    # Subcortes (mesma ação, outro enquadramento) na palavra: o ritmo da v22 (~35 cortes/min, plano mediano ~1,5 s)
    SUB = [("A01", "mansão", 2.15, 1.3, (0.0, 0.0)), ("B03", "xícara", 9.33, 1.45, (0.0, 0.0)), ("C05", "atravessava", 14.37, 1.25, (0.0, 0.0)),
           ("E08", "seu", 22.01, 1.25, (0.0, 0.0)), ("G12", "você", 32.18, 1.2, (0.0, 0.0)), ("I15", "moradores", 41.39, 1.25, (0.0, 0.0)),
           ("L20", "explicou", 52.73, 1.2, (0.0, 0.0)), ("L24", "moradores", 60.35, 1.15, (0.0, 0.0)), ("N27", "rápido", 66.75, 1.12, (0.0, 0.0)),
           ("O30", "ruas", 75.59, 1.2, (0.0, 0.0)), ("O31", "descobri", 77.91, 1.2, (0.0, 0.0)), ("P32", "entender", 82.09, 1.2, (0.0, 0.0)),
           ("Q33", "revelou", 85.83, 1.3, (0.0, 0.0)), ("Q37", "diferentes", 93.69, 1.2, (0.0, 0.0)), ("R38", "silêncio", 98.41, 1.15, (0.0, 0.0)),
           ("S42", "esperando", 107.75, 1.2, (0.0, 0.0)), ("U46", "cidade", 116.03, 0.9, (0.0, 0.0)), ("V49", "revelou", 120.67, 1.2, (0.0, 0.0)),
           ("W51", "derrubar", 127.59, 1.3, (0.0, 0.0)), ("W52", "pessoas", 132.27, 1.0, (0.0, 0.0)), ("X53", "enfrentar", 136.79, 1.2, (0.0, 0.0))]
    fns = {pid: fn for pid, _, fn, _ in L}; L = list(L); conta = {}
    for pai, w, ta, fat, dl in SUB:
        conta[pai] = conta.get(pai, 0) + 1; fid = pai + "s" + str(conta[pai])
        L.append((fid, _c(w, ta), corte(pai, fns[pai], fid, fat, dl), "corte"))
    L.sort(key=lambda e: e[1])
    for pai in conta:
        i = next(k for k, e in enumerate(L) if e[0] == pai); pid, ini, fn, ent = L[i]
        L[i] = (pid, ini, (lambda fn, pid: lambda tl, d: fn(tl, grupo(pid)[1] - grupo(pid)[0]))(fn, pid), ent)
    out = []
    for i, (pid, ini, fn, ent) in enumerate(L):
        fim = L[i + 1][1] if i + 1 < len(L) else FIM_VOZ + 0.15 + FIM_CARTELA
        out.append((pid, ini, fim, fn, ent))
    return out


PLANOS = _planos(); INI = {p[0]: p[1] for p in PLANOS}; DUR = PLANOS[-1][2]

MAPA = [("janela", "A01", "o rosto do Dudu na janela, de dentro"), ("vendo", "A02", "por cima do ombro: alguém no sofá"),
        ("sofá", "B03", "sentado no sofá, de perfil"), ("café", "B03", "a xícara com vapor"), ("sebastião", "B04", "o Seu Sebastião de frente; o nome"),
        ("porta", "C06", "a lembrança: ele entra na portinha do muro"), ("paralisado", "D07", "o susto do Dudu"),
        ("olhou", "E09", "ele vira a cabeça para a janela"), ("descobriu", "F10", "o rosto dele, falando"), ("assustado", "G11", "o Dudu aflito"),
        ("muro", "G12", "o Dudu pergunta, a mão aberta"), ("risada", "H13", "a risada (HA HA)"), ("rico", "I15", "LADO RICO sobre a cidade"),
        ("pobre", "I15", "LADO POBRE sobre a cidade"), ("brigavam", "J16", "dois moradores discutindo"), ("controlava", "J17", "os fios de marionete"),
        ("acreditar", "K19", "o Dudu balança a cabeça"), ("mansão", "L21", "a fachada da mansão"), ("escada", "L22", "a escada de ouro"),
        ("dinheiro", "L23", "moedas subindo a escada"), ("moradores", "L24", "moradores trabalhando, as moedas saindo deles"),
        ("revoltado", "M25", "o vapor da raiva"), ("correndo", "M26", "ele vira e dispara"), ("escadaria", "N27", "descendo a escada correndo"),
        ("nuvens", "N28", "correndo sobre as nuvens"), ("cenouras", "N29", "a escalada com as cenouras"), ("ruas", "O30", "correndo pela calçada"),
        ("acordem", "O31", "gritando, a onda do grito"), ("casas", "P32", "moradores saindo para a calçada"), ("entender", "P32", "as interrogações"),
        ("apontou", "Q33", "aponta a porta"), ("sebastião", "Q34", "gritando e apontando", 3), ("mundo", "Q35", "a multidão vira para ele"),
        ("iguais", "Q36", "tela dividida com o igual"), ("controlar", "Q37", "os fios sobre a multidão"), ("silêncio", "R38", "todos parados"),
        ("chorar", "R39", "lágrimas"), ("furiosos", "R40", "punhos fechados e o vapor"), ("porta", "S41", "a porta abre e ele sai", 3),
        ("centenas", "S42", "a rua tomada de gente"), ("fugir", "T43", "o medo, a vertigem"), ("derrubar", "U44", "o muro racha"),
        ("cidade", "U46", "os dois lados se encontram"), ("uniram", "U47", "do alto, a festa e o confete"), ("dudu", "V48", "ele vira para nós", 9),
        ("mentira", "V50", "o jornal do bairro"), ("tijolos", "W52", "os tijolos caem"), ("mentiras", "W52", "os tijolos de MENTIRA caem"),
        ("coragem", "X53", "o Dudu fala com a gente; balão e SEGUIR")]


# ======================================================================= legendas
DESTAQUES = {"JANELA", "MANSÃO", "GIGANTESCA", "SOFÁ", "CAFÉ", "SEBASTIÃO", "PORTA", "PARALISADO", "DESCOBRIU", "ASSUSTADO", "MURO", "IGUAIS",
             "RISADA", "CLARO", "RICO", "POBRE", "BRIGAVAM", "ODIAVAM", "CONTROLAVA", "CIMA", "ACREDITAR", "ESCADA", "DOURADA", "LUXO", "TRABALHO",
             "DINHEIRO", "REVOLTADO", "CORRENDO", "ESCADARIA", "NUVENS", "CENOURAS", "ACORDEM", "DESCOBRI", "TUDO", "NADA", "MENTIU", "MUNDO",
             "DIFERENTES", "VIDA", "SILÊNCIO", "CHORAR", "FURIOSOS", "CENTENAS", "FUGIR", "DERRUBAR", "UNIRAM", "DUDU", "MENTIRA", "TIJOLOS",
             "MENTIRAS", "INIMIGAS", "CORAGEM"}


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
    if tipo == "xicara":
        GX.xicara(cv, mx + 0.05 * u * dr, my - 0.05 * u, u, t, 1.0, st.get("vapor", 1.0))
    elif tipo == "vassoura":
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
    camada = alfa < 0.999 or st.get("desfoque")
    if camada:
        pt_ = skia.Paint(Alphaf=alfa)
        if st.get("desfoque"):
            pt_.setImageFilter(skia.ImageFilters.Blur(st["desfoque"], st["desfoque"]))
        cv.saveLayer(None, pt_)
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
            for s2, a2 in st.get("rastro", []):
                pe2, tp2 = proj_ator(Pc, s2); x2, y2, _ = proj(*pe2); _, yt2, _ = proj(*tp2)
                desenhar_ator(cv, dict(s2, alfa=a2 * s2.get("alfa", 1.0)), x2, y2, y2 - yt2, t)
            x, y, _ = proj(*pe); _, yt, _ = proj(*tp)
            if st.get("clip_mundo") is not None:     # parte de baixo escondida atrás de uma parede/peitoril (o teste de profundidade usa um só z)
                _, yc, _ = proj(*ET.projetar(Pc, tuple(st["clip_mundo"]))); st = dict(st, clip_y=yc)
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
SUSTO = {"D07": "vê quem está no sofá e fica paralisado", "T43": "sem ter para onde fugir: o medo diante da multidão"}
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
        c = dict(est["cam"]); z = c["zoom"]
        if FLUIDO:      # v22: a câmera nunca para — aproximação contínua (~2,5 %/s além do movimento do plano) e flutuação leve
            ph = (zlib.crc32(str(est.get("id", "")).encode()) % 628) / 100.0; T = est.get("t", tl)
            z = z * (1 + 0.025 * tl)
            px, py = c.get("pan", (0.0, 0.0))
            c["pan"] = (px + 5.0 * math.sin(0.9 * T + ph), py + 4.0 * math.sin(0.7 * T + 1.3 * ph))
        else:
            z = z * (1 + 0.03 * tl / d)
        c["zoom"] = z; est["cam"] = c
    return est


def estado(n):
    t = n / FPS; pid, ini, fim, fn, ent = plano_em(t); tl = t - ini
    est = fn(tl, fim - ini); est.update(id=pid, tl=tl, entrada=ent, t=t, dur=fim - ini)
    for sub in est.get("split", []):
        sub.update(id=pid, t=t)
    _pos_estado(est, tl, fim - ini)
    for sub in est.get("split", []):
        _pos_estado(sub, tl, fim - ini)
    return est


def _tom(st0, h):
    """Tom de luz X1 (aprovado) e, no LUZ=v22, o passe de volume por cima (PROPOSTA)."""
    t1 = X1.fazer_tom({"pe_mundo": list(map(float, st0["pos"])), "altura_m": AE.altura(st0["P"])})
    if LUZ_MODO not in ("v22", "cine"):
        return t1
    ld = LUZ_DIR.get(h, LUZ_DIR["tarde"])
    rim = (1.0, 0.82, 0.55) if h in ("tarde", "crep") else (1.0, 0.92, 0.78)
    if LUZ_MODO == "cine":      # PROPOSTA 06/12: principal + preenchimento + contraluz com glow + rebatida do chão
        c = CINE_CORES.get(h, CINE_CORES["tarde"])
        return lambda fig, d, P, cam: CI.volume_cine(t1(fig, d, P, cam), luz_dir=ld, **c)
    return lambda fig, d, P, cam: V22.volume(t1(fig, d, P, cam), luz_dir=ld, forca=0.9, rim_cor=rim, rim=0.9)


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
        kw["tom_personagem"] = _tom(st0, est.get("hora", "tarde"))
        _, rosto_y, _ = cabeca_tela(Pc, camr, st0)
    v22 = LUZ_MODO in ("v22", "cine")
    if v22:
        kw["efeitos"] = V22.EfVazio()
    img = np.ascontiguousarray(AT.compor(Pc, camr, **kw))
    if est.get("ceu_janela") and Pc.ultimo_alfa_personagem is not None:     # vidro estourado → céu com mar de nuvens
        _x0 = (Pc.W - OW) // 2; _y0 = (Pc.H - OH) // 2; _al = Pc.ultimo_alfa_personagem[_y0:_y0 + OH, _x0:_x0 + OW]
        if _al.shape[:2] != img.shape[:2]:
            _al = cv2.resize(Pc.ultimo_alfa_personagem, (img.shape[1], img.shape[0]))
        img = GX.ceu_janela(img, _al, t)
    if v22:     # foco raso: no ator mais perto que esteja nítido (ou no ponto pedido pelo plano)
        x0 = (Pc.W - OW) // 2; y0 = (Pc.H - OH) // 2
        z = Pc.ultima_prof_frontal[y0:y0 + OH, x0:x0 + OW]
        al = Pc.ultimo_alfa_personagem[y0:y0 + OH, x0:x0 + OW] if Pc.ultimo_alfa_personagem is not None else None
        if z.shape[:2] != img.shape[:2]:      # placa de prévia (menor que a tela): reamostra
            z = cv2.resize(Pc.ultima_prof_frontal, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_NEAREST)
            al = cv2.resize(Pc.ultimo_alfa_personagem, (img.shape[1], img.shape[0])) if Pc.ultimo_alfa_personagem is not None else None
        nit = [r for r in atores if not r[0].get("desfoque")]
        fm = est.get("foco_m") or (min(r[1][2] for r in nit) if nit else (est.get("prof_objs") or None))
        if fm is None:
            fm = float(np.percentile(z[z < 4e3], 30)) if (z < 4e3).any() else 30.0
        img = V22.foco(img, z, al, fm, forca=est.get("foco_forca", 16.0))
        if LUZ_MODO == "cine" and est.get("hora") != "sala":
            img = CI.volumetrica(img, al, forca=0.3)
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.drawImage(GF.skimg(img), 0, 0)
    sombras(cv, Pc, camr, est)
    extras(cv, Pc, camr, est, tl, t)
    return GF.snap(s), rosto_y


def _vertigem(img, k):
    """Efeito vertigem (v22, espanto): o fundo estica em zoom radial borrado; o centro (o personagem) fica firme."""
    if k <= 0:
        return img
    H, W = img.shape[:2]; acc = img.astype(np.float32); n = 1
    for dz in (0.025, 0.05, 0.075):
        z = 1 + dz * k; M = np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H * 0.42]])
        acc += cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT).astype(np.float32); n += 1
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.clip(np.sqrt(((xx - W / 2) / (W * 0.32)) ** 2 + ((yy - H * 0.42) / (H * 0.26)) ** 2) - 0.6, 0, 1)[..., None]
    return (img * (1 - r) + (acc / n) * r).astype(np.uint8)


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
    if est.get("_lupa"):
        img = GX.lupa(img, *est["_lupa"])
    if est.get("vertigem"):
        img = _vertigem(img, k_(tl, 0.1, 0.8))
    if est.get("flashback"):
        img = GX.moldura_oval(img, 1.0, 0.6)
    if ent == "crash" and tl < 0.2:
        img = V22.crash(img, tl / 0.2)
    elif ent == "chicote" and tl < 0.16:
        img = V22.chicote(img, tl / 0.16, 1 if zlib.crc32(est["id"].encode()) % 2 else -1)
    elif ent == "flash" and tl < 0.12:
        a = 0.85 * (1 - tl / 0.12); img = (img * (1 - a) + 255 * a).astype(np.uint8)
    trm = est.get("tremida")
    if trm and trm[0] <= tl <= trm[1]:
        rng = np.random.default_rng(n); f = est.get("tremida_forca", 1.0)
        amp = 0.014 * OW * f * (1 - 0.7 * (tl - trm[0]) / max(1e-3, trm[1] - trm[0]))
        Mt = np.float32([[1.03, 0, rng.uniform(-amp, amp) - 0.015 * OW], [0, 1.03, rng.uniform(-amp, amp) - 0.015 * OH]])
        img = cv2.warpAffine(img, Mt, (OW, OH), borderMode=cv2.BORDER_REFLECT)
    if LUZ_MODO in ("v22", "cine"):
        img = V22.acabamento(img, n, vinheta=0.7 if est.get("insert") else 1.05)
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
