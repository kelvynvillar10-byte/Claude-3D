#!/usr/bin/env python3
"""EP14 "E se a Terra parasse de girar de repente?" — MOTOR (o motor do EP13, sem mudança de padrão).
Muda: a narração do EP14, as placas (mapa fixo `placas_ep14.json`: o centro da minissérie em três horários, CEN_chao,
CEN_voo e os sprites SP_*), o elenco (Heitor, protagonista aprovado em 29/12/2026, e os figurantes da minissérie) e as
horas "md" (meio-dia, sol a pino, "seis meses de sol") e "noite".
Padrão aprovado: ELENCO=v2 ATUACAO=natural, rosto v24 chamativo, acabamento HD, lente cinematográfica, mãos naturais
(MN.vivo), câmera sem flutuação, tremida só nos impactos.
Os planos estão em cenas_ep14.py.
"""
import os
os.environ.setdefault("ELENCO", "v2"); os.environ.setdefault("ATUACAO", "natural"); os.environ.setdefault("LUZ", "v22")
import copy, json, math, re, subprocess, sys, time, zlib
from pathlib import Path
import numpy as np, cv2, skia

AQUI = Path(__file__).resolve().parent; P_ = AQUI.parent; RAIZ = P_.parents[1]
for sub in ("", "cenografia/testes", "cenografia/nucleo", "personagens/heitor/extensoes/x1_tom_de_luz", "producoes/ep02_presente_videogame/codigo",
            "personagens/criancas", "personagens/elenco_v2", "producoes/ep08_clone/codigo", "producoes/ep09_dias_de_vida/codigo",
            "producoes/ep10_muro/codigo", "producoes/ep12_muro_parte2/codigo", "producoes/ep06_superpoderes_parte2/codigo",
            "producoes/ep05_superpoderes/codigo", "producoes/ms_futuro_ep01/codigo", "producoes/ms_futuro_ep02/codigo", "producoes/ms_futuro_ep03/codigo",
            "producoes/ms_futuro_ep04/codigo"):
    sys.path.insert(0, str(RAIZ / sub))
sys.path.insert(0, str(AQUI))
import atores_ep02 as AE, graficos_ep02 as GF                                           # noqa: E402
import graficos_ep08 as G8, graficos_ep12 as GX, estilo_v22 as V22                      # noqa: E402
import placas_ep14 as PL, graficos_ms01 as GM, graficos_ms02 as G2, graficos_ms03 as G3                    # noqa: E402
import e10_testes as ET, tom_de_luz as X1                                               # noqa: E402
import atuacao_natural as AN, elenco_ms_futuro as MS, elenco_ep12 as E12   # noqa: E402
import rosto_v24 as R24, acabamento_hd as HD, lente_cine as LC, maos_naturais as MN                         # noqa: E402
from cenografia.nucleo.compositor import Placa                                          # noqa: E402

AT, PO = AE.AT, AE.PO
FIG = MS.figurantes()                  # figurantes da minissérie (cabelo, barba e óculos variados)
HEITOR = MS.carregar("heitor")
TODOS = (HEITOR, *FIG)
for _P in TODOS:
    MN.instalar(_P)
AE.ALTURA.update({P.nome: P.altura_m for P in TODOS})
for _P in TODOS:
    AN.instalar_curioso(_P); R24.instalar(_P)
    if not getattr(_P.A, "_loc_natural", False):     # caminhada natural (atuacao_natural.locomocao)
        _P.A._loc_orig = _P.A.pose_locomocao; _P.A._loc_natural = True
        _P.A.pose_locomocao = (lambda P_: (lambda t, vista="perfil", tipo="caminhada": AN.locomocao(P_, P_.A._loc_orig, t, vista, tipo)))(_P)
    _c = _P.H.C["camisa"]; _lum = (0.299 * ((_c >> 16) & 255) + 0.587 * ((_c >> 8) & 255) + 0.114 * (_c & 255)) / 255
    if _lum > 0.62:      # ID-002: em camiseta clara as duas palavras da estampa vão em #1f2a44 (amarelo sobre amarelo some)
        _P.H.C["estampa_modo"] = _P.H.C["estampa_curioso"] = 0xFF1F2A44
_parado = AE.parado


def _fase(P):
    return (zlib.crc32(P.nome.encode()) % 1000) / 1000.0 * 2 * math.pi


def _parado_natural(P, vista, t, extra=None, tremer=0.0, base=None):
    """Corpo vivo e lento (v22/v24): tronco ±1,6°, peso trocando de pé, braços com atraso; a cabeça compensa (sem balanço)."""
    p = _parado(P, vista, t, extra=extra, tremer=0.0, base=base)
    ph = _fase(P); w = 2 * math.pi / 3.8
    sw = math.sin(w * t + ph)
    p["tronco"] = p.get("tronco", 0.0) + 1.6 * sw
    p["cabeca"] = p.get("cabeca", 0.0) - 1.2 * sw
    lag = math.sin(w * (t - 0.32) + ph)
    for l in "de":
        p[f"braco_{l}"] = p.get(f"braco_{l}", 0.0) + 2.0 * lag
    if base is None:
        r = list(p.get("raiz", [0.0, 0.0])); r[0] = r[0] + 0.015 * math.sin(w * 0.5 * t + ph); p["raiz"] = r
    return p


AE.parado = _parado_natural

FPS = 30; OW, OH = 1080, 1920
NARR = RAIZ / "narracao" / "edicoes" / "ep14_terra_parada_narracao"
PAL = json.loads((NARR / "voz_palavras.json").read_text()); PAL = PAL["palavras"] if isinstance(PAL, dict) else PAL; FIM_VOZ = PAL[-1]["fim"]
S = PL.specs(); _PL = {}
S_PREVIA = None
if os.environ.get("PREVIA_PLACAS") in ("1", "2"):      # 2 = prévia SEMPRE que existir (pré-QA durante o render das placas: memória)
    S_PREVIA = PL.specs(previa=True)
V = np.asarray; suave, saida, lerp = AE.suave, AE.saida, AE.lerp


def _previa_mais_recente(nome):
    """Só para teste em prévia: a prévia mais recente da placa no cache (a chave muda quando o kit muda)."""
    alvo = "ep14_" + nome.lower(); achados = []
    for m in (RAIZ / ".cache" / "cenografia").glob("*/manifest.json"):
        try:
            mm = json.loads(m.read_text())
            if mm.get("receita", {}).get("nome") == alvo and list(mm.get("resolucao", [])) == [338, 600]:
                achados.append((m.stat().st_mtime, m.parent))
        except Exception:
            pass
    return max(achados)[1] if achados else None


def placa(nome):
    if nome not in _PL:
        if len(_PL) >= int(os.environ.get("MAX_PLACAS", "2")):
            _PL.pop(next(iter(_PL)))
        try:
            pasta = PL.pasta_fixa(nome)          # mapa fixo do EP14 (as novas e as reaproveitadas)
        except (KeyError, FileNotFoundError):
            pasta = PL.pasta(nome, S)
        if S_PREVIA is not None and not (pasta / "manifest.json").exists():
            pasta = PL.pasta(nome, S_PREVIA)
        elif os.environ.get("PREVIA_PLACAS") == "2" and nome in S_PREVIA:       # só prévias (teste durante o render das placas cheias)
            pasta = PL.pasta(nome, S_PREVIA) if (PL.pasta(nome, S_PREVIA) / "manifest.json").exists() else (_previa_mais_recente(nome) or pasta)
        if S_PREVIA is not None and not (pasta / "manifest.json").exists():
            pasta = _previa_mais_recente(nome) or pasta
        _PL[nome] = Placa(pasta)
    return _PL[nome]


def cl(x):
    return min(1.0, max(0.0, x))


def sv(x):
    x = cl(x); return x * x * (3 - 2 * x)


def volta(x, s=1.7):
    """Ease-out que passa do ponto e volta (overshoot)."""
    x = cl(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def janela(t, a, b, ra=0.15, rb=0.2):
    return sv((t - a) / ra) * (1 - sv((t - b) / rb))


# ======================================================================= luz
REF = {"bloom": 0.7, "bloom_limiar": 0.7, "saturacao_fator": 0.86, "exposicao_extra": 0.5}
HORAS = {   # exposição e pesos por hora (manhã dourada, fim de tarde, crepúsculo, noite molhada, meio-dia da avenida, sala)
    "manha": dict(exp=-0.2, sol=1.35, ceu=0.75), "tarde": dict(exp=-0.25, sol=1.5, ceu=0.6), "crep": dict(exp=0.2),
    "noite": dict(exp=-0.2, artificial=1.15), "dia": dict(exp=-0.45, sol=1.1, ceu=0.8), "sala": dict(exp=0.1),
    "quarto": dict(exp=0.25, artificial=1.3), "des": dict(exp=-1.0, sol=0.55, ceu=0.35, artificial=1.6),
    "vazio": dict(exp=-1.35, sol=0.3, ceu=0.62, artificial=0.0),
    "maq": dict(exp=-0.15, sol=0.0, ceu=0.05, artificial=1.0),     # EP4: a câmara subterrânea (luminárias + núcleo no grupo "efeito")
    "ambar": dict(exp=-0.2, sol=1.45, ceu=0.6),                   # EP4: lembrança de fim de tarde (o âmbar vem no pós-processo)
    "ambar_noite": dict(exp=-0.1, artificial=1.2),
    "mer": dict(exp=-1.7, sol=0.7, ceu=0.55, artificial=0.15),     # EP13: supermercado (calhas fluorescentes; medido: luma ~0,58)
    "ban": dict(exp=-0.3, sol=1.0, ceu=0.7, artificial=0.08),      # EP13: banheiro de manhã (a luminária do EP09 estourava: 0,88)
    "seco": dict(exp=-4.1, sol=1.25, ceu=0.7),                     # EP13: campo seco ao meio-dia (medido: luma ~0,58)
    "pipa": dict(exp=-2.0, sol=1.2, ceu=0.75),
    "md": dict(exp=-1.6, sol=1.25, ceu=0.8),                       # EP14: meio-dia, sol a pino ("seis meses de sol")
    "noite_fria": dict(exp=-1.5, sol=0.3, ceu=0.55, artificial=0.75)}                 # EP14: a noite longa (azul e fria)                     # EP13: rua ao meio-dia, sol duro (medido: luma ~0,6)                # EP4: lembrança da noite de chuva     # EP3: a visão branca (céu leitoso, quase sem sol)   # céu fechado de fumaça: o fogo é a luz
LUZ_DIR = {"manha": (0.7, -0.45), "tarde": (-0.75, -0.35), "crep": (0.75, -0.3), "noite": (0.3, -0.85), "dia": (0.2, -0.9), "sala": (-0.3, -0.9),
           "quarto": (-0.6, -0.5), "des": (0.6, -0.4), "vazio": (0.2, -0.95),
           "maq": (0.0, -0.6), "ambar": (-0.75, -0.35), "ambar_noite": (0.3, -0.85),
           "mer": (0.0, -0.95), "ban": (-0.4, -0.7), "seco": (0.25, -0.92), "pipa": (0.25, -0.9), "md": (0.1, -0.97), "noite_fria": (0.3, -0.85)}
RIM = {"manha": (1.0, 0.86, 0.6), "tarde": (1.0, 0.8, 0.52), "crep": (1.0, 0.72, 0.5), "noite": (0.65, 0.78, 1.0), "dia": (1.0, 0.95, 0.85), "sala": (1.0, 0.86, 0.62),
       "quarto": (1.0, 0.8, 0.55), "des": (1.0, 0.55, 0.25), "vazio": (0.92, 0.97, 1.0),
       "maq": (0.62, 0.95, 1.0), "ambar": (1.0, 0.78, 0.5), "ambar_noite": (1.0, 0.82, 0.55),
       "mer": (0.9, 0.97, 1.0), "ban": (1.0, 0.9, 0.72), "seco": (1.0, 0.88, 0.62), "pipa": (1.0, 0.92, 0.75), "md": (1.0, 0.94, 0.8),
       "noite_fria": (0.6, 0.75, 1.0)}


def luz(est, Pc, t):
    pesos = dict(Pc.m["pesos_padrao"]); h = est.get("hora", "manha"); H_ = HORAS.get(h, {})
    grade = dict(ET.GRADE)
    for k in ("sol", "ceu", "artificial"):
        if k in H_:
            pesos[k] = H_[k]
    grade["exposicao"] = grade.get("exposicao", 0.0) + H_.get("exp", 0.0)
    grade["bloom"] = REF["bloom"]; grade["bloom_limiar"] = REF["bloom_limiar"]
    grade["saturacao"] = grade.get("saturacao", 1.0) * REF["saturacao_fator"]
    grade["exposicao"] = grade["exposicao"] + REF["exposicao_extra"]
    b = grade["bloom"]; grade = V22.grade(grade)
    if h in ("ambar", "ambar_noite"):
        for k in ("sol", "ceu", "artificial"):
            if k in H_:
                pesos[k] = H_[k]
    if h in ("tarde", "crep", "manha", "des"):
        grade["sombra_tinta"] = 0.1; grade["luz_quente"] = grade.get("luz_quente", 0.0) + 0.7
    if h == "des":                 # cidade destruída (visão): sem névoa clara; contraste e fogo (o branco estourado lia como dia lavado)
        grade["bloom"] = 0.35; grade["bloom_limiar"] = 0.88; grade["sombra_tinta"] = 0.04; grade["luz_quente"] = grade.get("luz_quente", 0.0) - 0.4
    if h == "vazio":               # luz parada e leitosa: bloom largo e suave, pouca cor, sem tinta nas sombras
        grade["bloom"] = 0.35; grade["bloom_limiar"] = 0.86; grade["sombra_tinta"] = 0.0; grade["luz_quente"] = grade.get("luz_quente", 0.0) - 0.6
        grade["saturacao"] = grade.get("saturacao", 1.0) * 0.55
    if h == "md":                  # sol a pino: luz dura e quente, sombra curta
        grade["luz_quente"] = grade.get("luz_quente", 0.0) + 0.6; grade["sombra_tinta"] = 0.05; grade["bloom"] = 0.45; grade["bloom_limiar"] = 0.84
    if h == "noite_fria":
        grade["bloom"] = 0.3; grade["bloom_limiar"] = 0.92; grade["sombra_tinta"] = 0.04; grade["luz_quente"] = grade.get("luz_quente", 0.0) - 0.5
        grade["saturacao"] = grade.get("saturacao", 1.0) * 0.85
    if h in ("noite", "quarto"):   # vitrine clara + bloom forte virava névoa amarela (teste de 09/12/2026): bloom só nas luzes fortes
        grade["bloom"] = 0.3; grade["bloom_limiar"] = 0.92; grade["sombra_tinta"] = 0.04   # 0,16–0,28 lavava a noite de lilás
    if h == "maq":                 # a câmara: bloom só nas luzes fortes (o núcleo e as telas), sombras sem tinta lilás
        grade["bloom"] = 0.45; grade["bloom_limiar"] = 0.85; grade["sombra_tinta"] = 0.03
    if h in ("ambar", "ambar_noite"):
        grade = luz(dict(est, hora="tarde" if h == "ambar" else "noite"), Pc, t)[1]
    if h == "mer":                 # luz fria de calha: sem tinta lilás nas sombras, bloom só nas calhas
        grade["bloom"] = 0.4; grade["bloom_limiar"] = 0.86; grade["sombra_tinta"] = 0.03; grade["luz_quente"] = grade.get("luz_quente", 0.0) - 0.3
    if h in ("seco", "pipa"):      # meio-dia seco: luz quente e dura, menos cor (o calor do racionamento)
        grade["luz_quente"] = grade.get("luz_quente", 0.0) + (1.0 if h == "seco" else 0.5); grade["sombra_tinta"] = 0.05
        grade["saturacao"] = grade.get("saturacao", 1.0) * (0.82 if h == "seco" else 0.92); grade["bloom"] = 0.45; grade["bloom_limiar"] = 0.84
    if h == "ban":
        grade["luz_quente"] = grade.get("luz_quente", 0.0) + 0.4
    if est.get("seca"):            # a secura avançando (DIA 1 → DIA 30): tira cor e esquenta, 0..1
        grade["saturacao"] = grade.get("saturacao", 1.0) * (1 - 0.3 * est["seca"]); grade["luz_quente"] = grade.get("luz_quente", 0.0) + 0.6 * est["seca"]
    if est.get("efeito") is not None:       # o núcleo da máquina: (força, cor RGB linear) ou força
        pesos["efeito"] = est["efeito"]
    if est.get("memoria_noite") and est.get("placa") == "BAN_perfil":   # a fachada do banco acesa lia como dia na lembrança
        grade["exposicao"] = grade["exposicao"] - 0.5
    if est.get("apagado"):                  # EP4: o apagão (janelas, postes e letreiros apagados; a cidade fica no escuro)
        pesos["artificial"] = 0.0; grade["exposicao"] = grade["exposicao"] - 1.1
    grade["grao"] = 0.0                                          # imagem limpa (HD)
    grade["exposicao"] = grade["exposicao"] + est.get("exp_extra", 0.0)
    return pesos, grade


# ======================================================================= atores
_ROSTO_PARECIDO = {"aflito": "preocupado", "emocionado": "alegria", "pensativo2": "pensativo", "assustado": "medo", "feliz": "sorriso"}


def rosto_de(P, r):
    return r if r in P.A.H.EXPRESSOES else _ROSTO_PARECIDO.get(r, "neutro")


def tr(P, Pc, pos, vista, direcao=1, rosto="neutro", base=None):
    return AE.Trajeto(P, Pc, V(pos, float), vista, direcao, rosto=rosto_de(P, rosto), base=base)


def ator(trj, t, **props):
    """Estado do personagem, com a trava de cotovelo (nunca invertido)."""
    st = trj.estado(t); st.update(props)
    st["_trj"] = trj; st["_t"] = t; st["_pose_trj"] = st["pose"]
    G = st["P"].G
    for l in "de":
        if G.cotovelo_invertido(st["pose"], st["vista"], l)[0]:
            st["pose"] = dict(st["pose"]); st["pose"][f"antebraco_{l}"] = 0.0
    return st


def com_rastro(st, estado_em, tl, n=3, dt=0.045, alfa=0.32):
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
    est.setdefault("objs_frente" if frente else "objs", []).append(f); return est


# ---------------------------------------------------------------- poses
def gesto_fala(P, v, t, tl, forca=1.0, lado="d", base=None):
    b = math.sin(2 * math.pi * 0.8 * tl); s = 1 if lado == "d" else -1
    k = {f"braco_{lado}": s * (22 + 9 * b) * forca, f"antebraco_{lado}": s * (55 + 18 * max(0.0, b)) * forca}
    p = pose(P, v, t, base=base, **k); p[f"dedos_{lado}"] = P.G.mao("aberta"); p[f"mao_vista_{lado}"] = "palma"
    return p


def maos_calma(P, v, t, k=1.0, tl=0.0):
    """As duas mãos abertas à frente, palmas para fora (pedindo calma), cotovelos junto do corpo."""
    b = 4 * math.sin(2 * math.pi * 0.9 * tl)
    sd, se = (-1, -1) if v == "perfil" else (1, -1)          # no perfil o sinal NEGATIVO leva os dois braços para a frente
    p = pose(P, v, t, braco_d=sd * (26 + b) * k, antebraco_d=sd * (70 + b) * k, braco_e=se * (22 - b) * k, antebraco_e=se * (64 - b) * k)
    for l in "de":
        p[f"dedos_{l}"] = P.G.mao("aberta"); p[f"mao_vista_{l}"] = "palma"
    return p


def bracos_abertos(P, v, t, k=1.0, ab=70, ante=25, base=None):
    p = pose(P, v, t, base=base, braco_d=ab * k, antebraco_d=ante * k, braco_e=-ab * k, antebraco_e=-ante * k)
    p["dedos_d"] = P.G.mao("aberta"); p["dedos_e"] = P.G.mao("aberta"); return p


def punho_cima(P, v, t, k=1.0):
    """Comemora: punho direito erguido com o antebraço PARA CIMA (regra do rig)."""
    p = pose(P, v, t, braco_d=128 * k, antebraco_d=38 * k, braco_e=-12 * k, antebraco_e=-20 * k)
    p["dedos_d"] = P.G.mao("punho"); return p


def ik_estavel(P, v, base, lado, alvo_H):
    """IK do braço com escolha ESTÁVEL do cotovelo: das duas soluções, a não invertida e mais perto da pose de base
    (a escolha automática do rig alterna de solução entre quadros vizinhos e faz o braço tremer ou cruzar)."""
    sols = []
    for cvb in (1, -1):
        f = dict(base); P.G.ik_braco(f, v, lado, alvo_H, cotovelo=cvb)
        inv = bool(P.G.cotovelo_invertido(f, v, lado)[0])
        dist = abs(f[f"braco_{lado}"] - base.get(f"braco_{lado}", 0.0)) + 0.5 * abs(f[f"antebraco_{lado}"] - base.get(f"antebraco_{lado}", 0.0))
        sols.append((inv, dist, cvb, f))
    return sorted(sols, key=lambda s_: s_[:3])[0][3]


def alcancar(P, v, t, lado, alvo_H, k=1.0, base=None, mao="aberta"):
    """Estende o braço até um ponto (em H, referencial do desenho: x para a frente/tela, y para baixo a partir dos pés)."""
    p = pose(P, v, t, base=base)
    if k <= 0:
        return p
    f = ik_estavel(P, v, pose(P, v, t, base=base), lado, alvo_H)
    for j in (f"braco_{lado}", f"antebraco_{lado}"):
        p[j] = p.get(j, 0.0) + (f[j] - p.get(j, 0.0)) * k
    p[f"dedos_{lado}"] = P.G.mao(mao); return p


def olhar_relogio(P, v, t, k=1.0):
    """Olha o pulso esquerdo: antebraço vindo para a câmera (escorço), cotovelo baixo junto do corpo, mão do próprio lado."""
    p = pose(P, v, t, braco_e=-10 * k, antebraco_e=-112 * k, cabeca=8 * k)
    p["dedos_e"] = P.G.mao("aberta"); return p


def celular_peito(P, v, t, k=1.0, cabeca=6.0, aperta=0.0):
    """Celular na mão esquerda, erguido ao lado do rosto, com o cotovelo baixo, abaixo da mão (no 2D, o celular "diante do peito"
    obriga o cotovelo para fora ou cruzando o corpo). 'aperta' traz o celular para junto do ombro e do peito (alegria).
    A outra mão fica solta, do próprio lado. Ensaiado no P24/P25 do MS01 em 10/12/2026."""
    p = pose(P, v, t, cabeca=cabeca * (1 - aperta), braco_d=8 * k, antebraco_d=-12 * k)
    if k > 0:
        # alvo e cotovelo testados com cotovelo_invertido e braco_cruzando (o automático cruzava o cotovelo pelo corpo)
        f = dict(p); P.G.ik_braco(f, v, "e", (1.2 - 0.1 * aperta, -4.5 - 0.1 * aperta), cotovelo=-1)
        for j in ("braco_e", "antebraco_e"):
            p[j] = p.get(j, 0.0) + (f[j] - p.get(j, 0.0)) * k
    p["dedos_e"] = P.G.mao("aberta"); return p


def recuar(P, v, t, k=1.0):
    """Susto: tronco para trás, braços sobem um pouco à frente do peito (mãos do próprio lado)."""
    sd, se = (-1, -1) if v == "perfil" else (1, -1)          # no perfil o sinal NEGATIVO leva os dois braços para a frente
    p = pose(P, v, t, tronco=-8 * k, cabeca=-6 * k, braco_d=sd * 30 * k, antebraco_d=sd * 75 * k, braco_e=se * 26 * k, antebraco_e=se * 68 * k)
    p["dedos_d"] = P.G.mao("aberta"); p["dedos_e"] = P.G.mao("aberta"); return p


def agachar_maos_chao(P, v, t, k):
    """Agacha com os joelhos para fora e leva cada mão ao chão do próprio lado (EP07)."""
    sj = -1 if v == "costas" else 1
    p = pose(P, v, t, raiz=[0.0, 0.55 * k], coxa_d=22 * k * sj, canela_d=-44 * k * sj, coxa_e=-22 * k * sj, canela_e=44 * k * sj, tronco=0, cabeca=-8 * k)
    if k > 0:
        hH = P.altura_H
        for l in "de":
            sx = -P.G.lado_tela(v, l)
            P.G.ik_braco(p, v, l, (sx * (0.3 + 0.25 * k), -(hH * 0.55) * (1 - k) - 0.25 * k), cotovelo=None); p[f"dedos_{l}"] = P.G.mao("aberta")
    return p


def ajoelhar(P, t, k, maos=1.0):
    """De PERFIL: ajoelha (coxa em pé, canela deitada no piso para trás), tronco à frente e as duas mãos na nuca.
    Substitui o agachar_maos_chao de 3/4, que só abria as pernas (diretor, 10/12/2026)."""
    ca = P.H.OSS["canela"]
    p = pose(P, "perfil", t, raiz=[0.0, ca * 0.92 * k], coxa_d=-6 * k, canela_d=86 * k, pe_d=8 * k, coxa_e=-2 * k, canela_e=88 * k, pe_e=8 * k,
             tronco=16 * k, cabeca=10 * k)
    if maos > 0:
        for l in "de":
            f = dict(p); P.G.ik_braco(f, "perfil", l, (-0.05, -(P.altura_H - 0.55) + ca * 0.92 * k), cotovelo=None)
            for j in (f"braco_{l}", f"antebraco_{l}"):
                p[j] = p.get(j, 0.0) + (f[j] - p.get(j, 0.0)) * maos * k
            p[f"dedos_{l}"] = P.G.mao("aberta")
    return p


def jogar_no_chao(st, t, g):
    """De PERFIL, ajoelhado (ajoelhar k=1), cai para a frente até ficar de bruços, girando em torno dos JOELHOS no chão
    (girar em torno da pelve levantava as pernas para trás). g: 0 = ajoelhado, 1 = deitado de bruços, mãos sobre a cabeça."""
    P = st["P"]; base = ajoelhar(P, t, 1.0); p = dict(base)
    if g <= 0:
        st["pose"] = p; return st
    for j, alvo in (("tronco", 0.0), ("cabeca", -10.0)):     # as mãos continuam na nuca; o tronco endireita no piso
        p[j] = base.get(j, 0.0) + (alvo - base.get(j, 0.0)) * g
    for l in "de":    # a canela fica deitada no chão enquanto o corpo gira (ângulo relativo diminui com o giro)
        p[f"coxa_{l}"] = base[f"coxa_{l}"] * (1 - g); p[f"canela_{l}"] = base[f"canela_{l}"] * (1 - g); p[f"pe_{l}"] = base.get(f"pe_{l}", 0.0) * (1 - g) + 30 * g
    st["pose"] = p; st["incl"] = 90 * g * QUEDA; st["pivo_H"] = (0.0, P.H.OSS["coxa"]); st["deitado"] = g
    st["ergue_H"] = 0.42 * g * g     # deitado, o peito fica por cima do piso (girar só no joelho afundava o corpo)
    return st


QUEDA = 1     # sentido do giro que leva a cabeça para a frente (de bruços); conferido na folha de teste


def deitar(st, giro):
    """Deitado: o desenho gira em torno da pelve (+ = cai para trás) e desce até o chão (EP07)."""
    P = st["P"]; u = AE.altura(P) / P.altura_H
    st["incl"] = giro; k = abs(math.sin(math.radians(giro)))
    st["pos"] = V(st["pos"], float) - [0, 0, (P.H.PROP["barra_camisa"] - st["pose"].get("raiz", [0, 0])[1] - 0.32) * u * k]
    st["deitado"] = k; return st


# ---------------------------------------------------------------- rosto: fala, extras
def boca_fala(e, t, ritmo=5.2, forca=1.0):
    """Sílabas (aprovado na atuação v24): a boca abre e fecha num ritmo irregular; 'o' de vez em quando."""
    f = ritmo * t + 0.35 * math.sin(1.7 * t) + 0.2 * math.sin(4.1 * t)
    ab = abs(math.sin(math.pi * f)) ** 0.8 * (0.62 if int(f) % 3 else 0.42) * forca
    if ab < 0.12:
        e.update(boca="linha", abertura=0.0)
    elif int(f) % 4 == 2:
        e.update(boca="o", abertura=ab * 0.9, largura=0.75)
    else:
        e.update(boca="aberta", abertura=ab, largura=0.95, dentes=ab > 0.45)
    return e


# ======================================================================= composição
def proj_ator(Pc, st):
    alt = AE.altura(st["P"]); pos = V(st["pos"], float)
    return ET.projetar(Pc, tuple(pos)), ET.projetar(Pc, (pos[0], pos[1], pos[2] + alt))


def mao_anatomica(vista, pose_, P=None):
    """Mão na orientação anatômica no perfil e no 3/4 (regra de 09/12/2026, o diretor viu mãos invertidas no toque):
    o rig desenha o dorso da mão ESQUERDA espelhado nessas vistas; com o braço à frente o polegar ficava para baixo.
    Esquerda: vista da palma (polegar para cima, palma voltada para o corpo); direita: vista do dorso (pedir "palma"
    na direita também virava o polegar para baixo). Fora do rig, só na pose enviada a ele."""
    if vista not in ("perfil", "tres_quartos"):
        return pose_
    p = dict(pose_)
    erguida = {"d": False, "e": False}
    if P is not None and vista == "tres_quartos":
        # 11/12/2026 (o diretor viu mãos invertidas ao erguer): com a mão ACIMA do cotovelo (antebraço para cima), a troca
        # palma ↔ dorso põe o polegar para FORA (a mão aparece de costas). Nesse caso vale a vista pedida, como de frente.
        M_ = P.H.esqueleto(pose_, vista)
        for l in "de":
            erguida[l] = M_[f"mao_{l}"].mapXY(0, 0).y() < M_[f"antebraco_{l}"].mapXY(0, 0).y() - 0.25
    if not erguida["e"] and p.get("mao_vista_e") in (None, "dorso"):
        p["mao_vista_e"] = "palma"
    if not erguida["d"] and p.get("mao_vista_d") == "palma":
        p["mao_vista_d"] = "dorso"
    return p


def _rig(cv, st, x, y, tam, pose_):
    H = st["P"].H
    pose_ = mao_anatomica(st["vista"], pose_, st["P"])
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


def mao_px(st, x, y, tam, lado):
    """Posição da mão (px) do ator desenhado em (x, y) com altura tam."""
    P = st["P"]; u = tam / P.altura_H
    hx, hy = P.G.encaixe_mundo(mao_anatomica(st["vista"], st["pose"], P), st["vista"], lado)
    return x + hx * u * st["direcao"], y + hy * u


def cotovelo_px(st, x, y, tam, lado):
    """Posição do cotovelo (px): origem do antebraço no esqueleto do rig (H, a partir dos pés)."""
    P = st["P"]; u = tam / P.altura_H
    M_ = P.H.esqueleto(mao_anatomica(st["vista"], st["pose"], P), st["vista"])
    o = M_[f"antebraco_{lado}"].mapXY(0, 0)
    return x + o.x() * u * st["direcao"], y + o.y() * u


def arma_direcao(st, x, y, tam):
    """A pistola segue a direção do antebraço NA TELA (cotovelo → mão): o cano aponta para onde o braço aponta
    (regra do diretor de 10/12/2026). Devolve (ângulo em graus na tela, lado do cano ±1)."""
    l = st["arma"]
    ex, ey = cotovelo_px(st, x, y, tam, l); mx, my = mao_px(st, x, y, tam, l)
    dx, dy = mx - ex, my - ey
    if st.get("arma_dir") is not None:          # escorço: braço apontando para a câmera (ponto de vista)
        dx, dy = st["arma_dir"]
    lado_ = 1 if dx >= 0 else -1
    ang = math.degrees(math.atan2(dy, abs(dx) + 1e-6)) * lado_
    return ang, lado_


def desenhar_ator(cv, st, x, y, tam, t):
    P = st["P"]; pose_ = dict(st["pose"]); dr = st["direcao"]
    cv.save()
    if st.get("clip_y") is not None:
        cv.clipRect(skia.Rect.MakeLTRB(-9999, -9999, 9999, st["clip_y"]))
    if st.get("incl"):
        px, py = pelve_px(st, x, y, tam)
        if st.get("pivo_H"):      # gira em torno de outro ponto do corpo (ex.: o joelho no chão), em H a partir da pelve
            u = tam / P.altura_H; kx, ky = st["pivo_H"][0] * u * dr, st["pivo_H"][1] * u; th = math.radians(st["incl"] * dr)
            cv.translate(kx - (kx * math.cos(th) - ky * math.sin(th)), ky - (kx * math.sin(th) + ky * math.cos(th)) - st.get("ergue_H", 0.0) * u)
        cv.translate(px, py); cv.rotate(st["incl"] * dr); cv.translate(-px, -py)
    alfa = st.get("alfa", 1.0)
    camada = alfa < 0.999 or st.get("desfoque") or st.get("silhueta") or st.get("sujo")
    if camada:
        pt_ = skia.Paint(Alphaf=alfa)
        flt = []
        if st.get("desfoque"):
            pt_.setImageFilter(skia.ImageFilters.Blur(st["desfoque"], st["desfoque"]))
        if st.get("silhueta"):        # contraluz: o corpo vira uma silhueta escura (só a borda pega a luz do fogo)
            pt_.setColorFilter(skia.ColorFilters.Blend(st.get("silhueta_cor", 0xFF16151A), skia.BlendMode.kSrcIn))
        cv.saveLayer(None, pt_)
    _rig(cv, dict(st), x, y, tam, pose_)
    if st.get("sujo"):                # poeira e fuligem por cima da roupa e da pele (só onde o corpo foi desenhado)
        u = tam / P.altura_H; k = st["sujo"]
        for i in range(70):
            hx = GM._hash(i, 31) - 0.5; hy = GM._hash(i, 32)
            pp = GF.pt(0xFF3A332E if i % 3 else 0xFFB9A994, 0.33 * k); pp.setBlendMode(skia.BlendMode.kSrcATop)
            pp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 0.05 * u))
            cv.drawCircle(x + hx * 1.6 * u, y - hy * P.altura_H * u, (0.06 + 0.16 * GM._hash(i, 33)) * u, pp)
        pp = GF.pt(0xFF8C7F70, 0.18 * k); pp.setBlendMode(skia.BlendMode.kSrcATop); cv.drawRect(skia.Rect.MakeXYWH(x - 3 * u, y - P.altura_H * u, 6 * u, P.altura_H * u), pp)
    if st.get("arma") and not st.get("incl"):
        ang, lado_ = arma_direcao(st, x, y, tam)
        mx, my = mao_px(st, x, y, tam, st["arma"]); u = tam / P.altura_H
        G2.pistola_na_mao(cv, mx, my, 0.6 * u, ang, lado_, a=st.get("arma_alfa", 1.0))
    for chave in ("objeto_mao", "objeto_mao2"):   # objeto preso à mão: (lado, f(cv, mx, my, u, direcao))
        if st.get(chave):
            lado_o, fo = st[chave]; mx, my = mao_px(st, x, y, tam, lado_o); fo(cv, mx, my, tam / AE.altura(P), dr)   # u = px por METRO
    if st.get("celular"):
        try:
            mx, my = mao_px(st, x, y, tam, st["celular"]); u = tam / P.altura_H
            w_, h_ = 0.2 * u, 0.36 * u
            cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(mx - w_ / 2, my - h_ * 0.75, w_, h_), 0.03 * u, 0.03 * u), GF.pt(0xFF1A1B20))
            g = GF.pt(0xFFE8F6FF, 0.95); cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(mx - w_ * 0.42, my - h_ * 0.7, w_ * 0.84, h_ * 0.88), 0.02 * u, 0.02 * u), g)
            gl = GF.pt(0xFFFFF1C2, 0.5 * st.get("celular_luz", 1.0)); gl.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 0.12 * u))
            cv.drawCircle(mx, my - h_ * 0.3, 0.3 * u, gl)
        except Exception:
            pass
    if camada:
        cv.restore()
    cv.restore()


SS = HD.SombraSilhueta()


def cena_canvas(Pc, est, t):
    atores = [(st, *proj_ator(Pc, st)) for st in est.get("atores", [])]
    ordem = sorted(atores, key=lambda r: -(r[1][2] + r[0].get("prof_extra", 0.0)))   # prof_extra: desenhar atrás (contorno)

    def desenhar(cv, proj):
        X = Ctx(Pc, None, est, proj=proj).em(cv)
        sombra = [r for r in ordem if not r[0].get("sem_sombra_proj") and not r[0].get("incl")]
        if sombra and est.get("sombra_silhueta", True):            # sombra projetada da silhueta (aplicada no fundo)
            px = []
            for st, pe, tp in sombra:
                x, y, _ = proj(*pe); _, yt, _ = proj(*tp); px.append((st, x, y, y - yt))
            SS.desenhar(Pc.W, Pc.H, px, lambda c_, st, x, y, tam: desenhar_ator(c_, dict(st, desfoque=None, alfa=1.0), x, y, tam, t),
                        LUZ_DIR.get(est.get("hora", "manha"), (0.5, -0.5))[0])
        for f in est.get("objs", []):
            f(cv, X)
        for st, pe, tp in ordem:
            for s2, a2 in st.get("rastro", []):
                pe2, tp2 = proj_ator(Pc, s2); x2, y2, _ = proj(*pe2); _, yt2, _ = proj(*tp2)
                desenhar_ator(cv, dict(s2, alfa=a2 * s2.get("alfa", 1.0)), x2, y2, y2 - yt2, t)
            x, y, _ = proj(*pe); _, yt, _ = proj(*tp)
            if st.get("clip_mundo") is not None:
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
        st, x, y, tam = self.ator_px(i); P = st["P"]; u = tam / P.altura_H
        hx, hy = x, y - (P.altura_H - 0.5 - st["pose"].get("raiz", [0, 0])[1]) * u
        return hx + dx * u, hy + dy * u, u

    def mao(self, i, lado):
        st, x, y, tam = self.ator_px(i); return mao_px(st, x, y, tam, lado), tam / st["P"].altura_H


def cabeca_tela(Pc, camr, st):
    alt = AE.altura(st["P"]); pos = V(st["pos"], float); Hh = st["P"].altura_H
    dy = -st["pose"].get("raiz", [0, 0])[1] * alt / Hh
    _, yt = AT.tela(Pc, camr, ET.projetar(Pc, (pos[0], pos[1], pos[2] + alt + dy - 0.5 / Hh * alt)))
    x, yp = AT.tela(Pc, camr, ET.projetar(Pc, tuple(pos))); _, ytopo = AT.tela(Pc, camr, ET.projetar(Pc, (pos[0], pos[1], pos[2] + alt)))
    return x, yt, (yp - ytopo) / Hh


def _tom(st0, h):
    """Tom de luz X1 (aprovado) + volume e contorno de luz por hora; a sombra da silhueta entra no fundo antes do personagem."""
    t1 = X1.fazer_tom({"pe_mundo": list(map(float, st0["pos"])), "altura_m": AE.altura(st0["P"])})
    ld = LUZ_DIR.get(h, LUZ_DIR["manha"]); rim = RIM.get(h, RIM["manha"])

    def f(fig, d, P, cam_):
        SS.aplicar(d)
        return V22.volume(t1(fig, d, P, cam_), luz_dir=ld, forca=0.9, rim_cor=rim, rim=0.9 if h != "noite" else 1.1)
    return f


def render_cena(est, n, t, tl):
    Pc = placa(est["placa"]); camr = est["cam"]
    pesos, grade = luz(est, Pc, t)
    des, perto, atores = cena_canvas(Pc, est, t)
    kw = dict(pesos=pesos, grade=grade, semente_grao=n, efeitos=V22.EfVazio())
    rosto_y = None
    if perto is not None or est.get("objs"):
        kw.update(personagem=des, profundidade_personagem=(perto * est.get("prof_fator", 1.0) if perto is not None else est.get("prof_objs", 0.05)))
    if perto is not None:
        st0 = min(atores, key=lambda r: r[1][2])[0]
        kw["tom_personagem"] = _tom(st0, est.get("hora", "manha"))
        foco_st = est.get("foco_ator")
        st_r = atores[foco_st][0] if foco_st is not None else min([r for r in atores if not r[0].get("desfoque")] or atores, key=lambda r: r[1][2])[0]
        _, rosto_y, _ = cabeca_tela(Pc, camr, st_r)
    SS.mask = None
    img = np.ascontiguousarray(AT.compor(Pc, camr, **kw))
    SS.mask = None
    if img.shape[:2] != (OH, OW):          # placa de prévia (resolução menor): só para testes de enquadramento
        img = cv2.resize(img, (OW, OH), interpolation=cv2.INTER_LINEAR)
    # lente cinematográfica: foco no ator mais perto que esteja nítido (ou no ponto pedido pelo plano)
    x0 = (Pc.W - OW) // 2; y0 = (Pc.H - OH) // 2
    z = Pc.ultima_prof_frontal[y0:y0 + OH, x0:x0 + OW]
    al = Pc.ultimo_alfa_personagem[y0:y0 + OH, x0:x0 + OW] if Pc.ultimo_alfa_personagem is not None else None
    if z.shape[:2] != img.shape[:2]:
        z = cv2.resize(Pc.ultima_prof_frontal, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_NEAREST)
        al = cv2.resize(Pc.ultimo_alfa_personagem, (img.shape[1], img.shape[0])) if Pc.ultimo_alfa_personagem is not None else None
    if est.get("camada_prof") or est.get("pos_img"):
        zc = z
        if al is not None:            # o personagem conta como PERTO: fogo das janelas e camadas de fundo nunca pegam na pele/roupa
            zc = np.where((al if al.shape[:2] == z.shape[:2] else cv2.resize(al, (z.shape[1], z.shape[0]))) > 0.05, np.minimum(z, 0.5), z)
        img = camadas_prof(img, est, Pc, camr, zc)
    nit = [r for r in atores if not r[0].get("desfoque")]
    fm = est.get("foco_m") or (min(r[1][2] for r in nit) if nit else (est.get("prof_objs") or None))
    if fm is None:
        fm = float(np.percentile(z[z < 4e3], 30)) if (z < 4e3).any() else 30.0
    if est.get("lente", True):
        f_px = Pc.f * (img.shape[1] / OW) if z.shape[1] != Pc.W else Pc.f
        img = LC.aplicar(img, z, al, fm, LC.px_por_m_placa(f_px, camr["zoom"], fm), forca=est.get("lente_forca", 1.0))
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.drawImage(GF.skimg(img), 0, 0)
    X = Ctx(Pc, camr, est).em(cv)
    for f in est.get("fx", []):
        f(cv, X)
    return GF.snap(s), rosto_y


def camadas_prof(img, est, Pc, camr, z):
    """Efeitos atrás do que está mais perto da câmera: cada camada (fn, dist_m) é desenhada à parte e só aparece onde a
    cena está mais longe que dist_m (a explosão entre os prédios, o fogo atrás da fachada da frente).
    pos_img: funções (img, profundidade) → img aplicadas antes da lente (fogo nas janelas, luz do fogo)."""
    z0 = z if z.shape[:2] == img.shape[:2] else cv2.resize(z, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_NEAREST)
    for f in est.get("pos_img", []):
        img = f(img, z0)
    for fn, dist in est.get("camada_prof", []):
        s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.clear(0x00000000)
        fn(cv, Ctx(Pc, camr, est).em(cv))
        rgba = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)
        a = rgba[..., 3:4].astype(np.float32) / 255.0
        cor = rgba[..., :3].astype(np.float32) * a             # não pré-multiplicado → multiplica pelo alfa
        zz = z if z.shape[:2] == img.shape[:2] else cv2.resize(z, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_NEAREST)
        m = np.clip((zz - dist) / max(0.5, dist * 0.04), 0, 1)[..., None]
        img = np.clip(img.astype(np.float32) * (1 - a * m) + cor * m, 0, 255).astype(np.uint8)
    return img


def ativar_padrao(on=True):
    R24.ativar(on, chamativo=True if on else False); HD.ativar(on); MN.ativar(on)


ativar_padrao(True)
