#!/usr/bin/env python3
"""EP11 — "E se você voltasse 100 anos no passado no Brasil?": decupagem, animação e composição (motor do EP10, padrão do canal).

Formato especial (vídeo longo, 648,7 s de narração), pedido do diretor: "bem detalhado e sem erros, analisar cena por cena e
fazer ser bem interessante". Decupagem plano a plano em `producoes/ep11_100_anos/DECUPAGEM.md`.
Padrão do diretor (03/12/2026), ligado aqui com setdefault: ELENCO=v2 (elenco v2.1), ATUACAO=natural, LUZ=ref.
O "você" é o Dudu (EP10) com a roupa de hoje; o resto do elenco é de 1926 (`personagens/elenco_v2/elenco_ep11.py`, PROPOSTA).
Regras permanentes: olho branco arregalado só nos planos da lista SUSTO (a máquina do tempo); mão nunca dobrada por cima das
costas; caminhada de PERFIL; sentado de corpo inteiro só de PERFIL; mão e braço nunca atravessam um apoio (pré-QA `mao_no_apoio`:
deitado, os braços ficam por cima do colchão; sentado, as mãos sobre as coxas ou EM CIMA do assento).
Marcas de terceiros (Netflix, YouTube, TikTok, WhatsApp, Google) só faladas e na legenda: na imagem, ícones genéricos.
Uso: cenas_ep11.py [--png pasta --quadros ID,ID:s,N...] | [--seg arq --de N --ate M] | (sem argumentos: vídeo sem áudio)
FORMATO=16x9 (pedido do diretor, 05/12/2026): o mesmo episódio em 1920×1080, tela inteira. Placas horizontais
(placas_ep11.py com FORMATO=16x9), atores e efeitos na tela larga, insertos desenhados numa tela virtual 2880×1620
(mesmo desenho do vertical, reduzido a 2/3, fundo de ponta a ponta), tela dividida lado a lado, legenda e marca d'água
na tela larga. Saídas em _cache_16x9/ e saida_16x9/. Sem FORMATO, tudo fica como no vertical.
"""
import os
os.environ.setdefault("ELENCO", "v2"); os.environ.setdefault("ATUACAO", "natural"); os.environ.setdefault("LUZ", "ref")
import copy, json, math, re, subprocess, sys, time
from pathlib import Path
import numpy as np, cv2, skia

AQUI = Path(__file__).resolve().parent; P_ = AQUI.parent; RAIZ = P_.parents[1]
for sub in ("", "cenografia/testes", "personagens/heitor/extensoes/x1_tom_de_luz", "producoes/ep02_presente_videogame/codigo",
            "personagens/criancas", "personagens/elenco_v2", "producoes/ep08_clone/codigo", "producoes/ep09_dias_de_vida/codigo",
            "producoes/ep10_muro/codigo"):
    sys.path.insert(0, str(RAIZ / sub))
sys.path.insert(0, str(AQUI))
import atores_ep02 as AE, graficos_ep02 as GF                                           # noqa: E402
import graficos_ep08 as G8, graficos_ep09 as G9, graficos_ep10 as G10, graficos_ep11 as G11   # noqa: E402
import placas_ep11 as PL                                                                # noqa: E402
import e10_testes as ET, tom_de_luz as X1                                               # noqa: E402
import atuacao_natural as AN, elenco_ep11 as E11                                        # noqa: E402
from cenografia.nucleo.compositor import Placa                                          # noqa: E402
from cenografia.nucleo import cache as CC                                               # noqa: E402

AT, PO = AE.AT, AE.PO
DU = E11.carregar("dudu")
SP, SF, SC = E11.carregar("senhor_palheta"), E11.carregar("senhor_feltro"), E11.carregar("senhor_colete")
SE, MO, LI = E11.carregar("senhora_cloche"), E11.carregar("moca_cloche"), E11.carregar("lia")
OP, LV, LA = E11.carregar("operario"), E11.carregar("lavrador"), E11.carregar("lavradora")
BE, DR, RJ = E11.carregar("comerciante"), E11.carregar("doutor"), E11.carregar("relojoeiro")
TODOS = (DU, SP, SF, SC, SE, MO, LI, OP, LV, LA, BE, DR, RJ)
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

FPS = 30; OW, OH = 1080, 1920
H16 = os.environ.get("FORMATO") == "16x9"
VIRT_ALTO = (3200, 1800)     # 16:9: insertos com desenho alto (cartela da pergunta, notificações, serviços): 0,6×
ALTO16 = {"E08c", "P02", "M13", "H04", "I08", "H05"}
VIRT = (2880, 1620)          # 16:9: tela virtual dos insertos (o desenho do vertical cabe nela; sai reduzida a 2/3)
KF = 1.0                     # 16:9: escala dos efeitos de tela (ícones, rótulos, selos) — ajustada na revisão
CACHE_VID = P_ / ("_cache_16x9" if H16 else "_cache"); SAIDA_DIR = P_ / ("saida_16x9" if H16 else "saida")
if H16:
    OW, OH = 1920, 1080; KF = float(os.environ.get("KF_16x9", "0.75"))
    AT.enquadrar.__defaults__ = (OW, OH); AT.seguir.__defaults__ = (0.3, 0.35, OW, OH); AT.tela.__defaults__ = (OW, OH)
    AT.Poeira.desenhar.__defaults__ = (0.0, 0.0, 1.0, OW, OH, 1.0)
    GF.Legendas.TAM, GF.Legendas.TOPO, GF.Legendas.BAIXO = 70, 0.18, 0.79
_MODS = None


def tela_fmt(w, h):
    """16:9: troca o tamanho de tela de todos os módulos de gráficos (OW/OH importados do graficos_ep02) e deste."""
    global _MODS
    if _MODS is None:
        _MODS = [m for m in list(sys.modules.values()) if m is not None and m is not sys.modules.get(__name__)
                 and getattr(m, "OW", None) == 1080 and getattr(m, "OH", None) == 1920]
    for m in _MODS:
        m.OW, m.OH = w, h
    globals()["OW"], globals()["OH"] = w, h


if H16:
    tela_fmt(OW, OH)      # desde o início (marca d'água, legendas e gráficos em 1920×1080, não só depois do 1º insert)
NARR = RAIZ / "narracao" / "edicoes" / "ep11_narracao"
PAL = json.loads((NARR / "voz_palavras.json").read_text()); PAL = PAL["palavras"] if isinstance(PAL, dict) else PAL; FIM_VOZ = PAL[-1]["fim"]
S = PL.specs(); _PL = {}
S_PREVIA = PL.specs(previa=True) if os.environ.get("PREVIA_PLACAS") == "1" else None
V = np.asarray; suave, saida, lerp = AE.suave, AE.saida, AE.lerp
FIM_CARTELA = 2.2
CACHE_CEN = RAIZ / ".cache" / "cenografia"
# Placas de HOJE reaproveitadas (o Dudu em 2026, no gancho): a rua do EP08 e o quarto do EP09 (pastas fixas do cache)
MODERNAS = {"HOJE_rua": "2158dfb98c90f32ef958c64a2216784076ab07abbe68214d3c955b4513da9e43",
            "HOJE_quarto": "595e9a68332eba1457281a5b2e82fe7424874ca1428839ab069e5fe9161ce536"}
_CHAVES = P_ / "saida" / ("placas_chaves_16x9.json" if H16 else "placas_chaves.json")
CHAVES = json.loads(_CHAVES.read_text()) if _CHAVES.exists() else {}
CALCADA_Z = 0.15                     # calçada da capital (a rua de paralelepípedo fica em z = 0)
COLCHAO = 0.61                       # topo da coberta da cama de ferro do quarto de 1926
PRACA_Z = 0.15


def placa(nome):
    if nome not in _PL:
        if len(_PL) >= int(os.environ.get("MAX_PLACAS", "2")):
            _PL.pop(next(iter(_PL)))
        if nome in MODERNAS and not H16:     # no 16:9 as placas de hoje entram pelas receitas deitadas (placas_ep11.specs)
            _PL[nome] = Placa(CACHE_CEN / MODERNAS[nome])
        elif os.environ.get("PREVIA_PLACAS") == "1":    # só para o pré-QA de atuação (poses e tempos; a imagem não é usada)
            _PL[nome] = Placa(PL.pasta(nome, S_PREVIA))
        elif nome in CHAVES:
            _PL[nome] = Placa(CC.pasta(CHAVES[nome]))
        else:
            _PL[nome] = Placa(PL.pasta(nome, S))
    return _PL[nome]


def _limpa(w):
    return w.lower().strip('.,!?…":;')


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
    if h == "manha":
        pesos["sol"] = 1.2; exp = -0.05
    elif h == "tarde":
        grade["luz_quente"] = grade.get("luz_quente", 0.0) + 0.5; exp = 0.0
    elif h == "noite":
        pesos["artificial"] = est.get("artificial", 1.1); exp = 0.35
    elif h == "interior":
        exp = 0.3
    elif h == "oficina":
        # −0,4 e saturação ×0,8 (scratchpad grade_o, 05/12): as paredes de relógios saíam laranja estourado
        pesos["artificial"] = est.get("artificial", 1.2); pesos["efeito"] = est.get("efeito", 0.0); exp = 0.05; grade["saturacao"] = grade.get("saturacao", 1.0) * 0.8
    if est.get("efeito") is not None and h != "oficina":
        pesos["efeito"] = est["efeito"]
    grade["exposicao"] = grade.get("exposicao", 0.0) + exp
    if LUZ_REF:
        grade["bloom"] = REF["bloom"]; grade["bloom_limiar"] = REF["bloom_limiar"]
        grade["saturacao"] = grade.get("saturacao", 1.0) * REF["saturacao_fator"]
        grade["exposicao"] = grade["exposicao"] + REF["exposicao_extra"]
    if est.get("placa") not in MODERNAS and h in ("manha", "tarde"):
        # ruas de 1926 (fachadas claras, calçada branca, sol): o bloom do LUZ=ref estourava o céu e as sombras ficavam azuis.
        # Grade de época testada em 05/12 (scratchpad grade2): menos exposição e bloom, menos luz de céu, saturação 0,9 (+ balanço quente no render)
        grade["exposicao"] -= 0.55; grade["bloom"] = 0.3; pesos["ceu"] = 0.6; grade["saturacao"] = grade.get("saturacao", 1.0) * 0.9
        if str(est.get("placa", "")).startswith("P_") and h == "tarde":
            # cidade pequena à tarde (terra clara + cal + sol baixo): medido na prévia L mediana 73–84 e preto p5 31–63 contra 36–58 / 16–27
            # na capital; −0,7 de exposição e saturação ×0,82 tiram o véu sem perder o sol (scratchpad grade_p, 05/12)
            grade["exposicao"] -= 0.7; grade["saturacao"] *= 0.82
    if h == "noite" and str(est.get("placa", "")).startswith("Q_"):
        # quarto de 1926 à noite (parede clara e o lampião perto): a parede saía amarelo saturado e a cama brilhava em vermelho;
        # −0,6 de exposição, saturação ×0,75 e bloom 0,25 (scratchpad grade_n, 05/12)
        grade["exposicao"] -= 0.6; grade["saturacao"] = grade.get("saturacao", 1.0) * 0.75; grade["bloom"] = 0.25
    grade["exposicao"] = grade["exposicao"] + est.get("exp_extra", 0.0)
    if est.get("sepia"):              # lembrança / filme antigo
        grade["saturacao"] = grade.get("saturacao", 1.0) * (1 - 0.8 * est["sepia"])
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
    if v == "perfil" and "braco_d" in k:     # gestos escritos na convenção de frente (braco_d > 0 = para fora); de perfil braço < 0 = para a frente
        k = dict(k, braco_d=-k["braco_d"])
    p = AE.parado(P, v, t, base=base); p.update(AE.espelhar_bracos({a: b for a, b in k.items() if a in AE.BRACOS}, v))
    p.update({a: b for a, b in k.items() if a not in AE.BRACOS})
    for l in "de":    # ângulo pedido que inverteria o cotovelo: mesma dobra para o lado certo (senão a trava do ator() estica o braço)
        a = f"antebraco_{l}"
        if a in k and P.G.cotovelo_invertido(p, v, l)[0]:
            p[a] = -p[a]
            if P.G.cotovelo_invertido(p, v, l)[0]:
                p[a] = -p[a]
    return p


def cam(Pc, alvo, tl, d, z0, z1, xf=0.5, yf=0.45, atraso=0.0, curva=None):
    k = (curva or saida)(min(1.0, max(0.0, tl / max(1e-3, d))))
    f = alvo if callable(alvo) else (lambda s: V(alvo, float))
    if S_PREVIA is not None:      # placa de prévia (338 × 600): a saída equivalente tem a mesma proporção do overscan (senão o pan dá zero)
        return AT.seguir(Pc, f, tl, xf, yf, lerp(z0, z1, k), atraso=atraso, OW=Pc.W * OW / (OW * 1.25), OH=Pc.H * OH / (OH * 1.25))
    return AT.seguir(Pc, f, tl, xf, yf, lerp(z0, z1, k), atraso=atraso)


def fx(est, f):
    est.setdefault("fx", []).append(f); return est


def obj(est, f, frente=False):
    """Objeto do cenário desenhado na camada dos personagens (atrás deles, ou na frente com frente=True)."""
    est.setdefault("objs_frente" if frente else "objs", []).append(f); return est


def eixo_x(Pc):
    """Vetor do chão que a câmera vê como 'para a direita da tela' (caminhada de perfil sempre neste eixo)."""
    return AT.eixo_tela(Pc)[0]


def andar(P, Pc, p0, sen=1, t0=0.0, dur=99.0, rosto="neutro", tipo="andar", eixo=None, centro_t=None, d=None):
    """Caminhada de PERFIL no eixo da tela. centro_t: instante (local) em que o ator passa por p0 (p0 vira o ponto do meio)."""
    e = V(eixo if eixo is not None else eixo_x(Pc), float)
    p = V(p0, float)
    if centro_t is not None:
        p = p - e * sen * AE.vel(P, "caminhada" if tipo == "andar" else "corrida") * (centro_t - t0)
    dsc = 1 if float(np.dot(e * sen, eixo_x(Pc))) >= 0 else -1      # olha para onde anda, na tela
    trj = tr(P, Pc, p, "perfil", dsc, rosto)
    trj.faz(tipo=tipo, t0=t0, dur=dur, vista="perfil", eixo_vet=e, sentido=sen, direcao=dsc)
    return trj


def parar(trj, t0, dur=0.3):
    trj.faz(tipo="parar", t0=t0, dur=dur); return trj


def virar(trj, t0, vistas, direcao=None, passo=0.09):
    a = dict(tipo="virar", t0=t0, vistas=vistas, passo=passo)
    if direcao is not None:
        a["direcao"] = direcao
    trj.faz(**a); return trj


def fica(P, Pc, pos, vista="frente", direcao=1, rosto="neutro", batidas=(), ease=0.25):
    trj = tr(P, Pc, pos, vista, direcao, rosto); return gestos(trj, P, batidas, ease)


def gestos(trj, P, batidas, ease=0.25):
    """batidas: [(t, fn(v, t, tl) → pose)] — pose a pose nas palavras (atuação natural: pose segurada entre as trocas)."""
    for i, (t0, fn) in enumerate(batidas):    # a pose do começo do plano entra já pronta (sem transição da pose em pé: o braço passaria pelo apoio)
        trj.faz(tipo="funcao", t0=max(0.0, t0), fn=fn, ease=1e-3 if (i == 0 and t0 <= 0.0) else ease)
    return trj


def rostos(trj, lista):
    for item in lista:
        trj.rosto(*item)
    return trj


# --------------------------------------------------------------- poses (fn(v, t, tl) → pose)
def g_neutro(P, **k):
    return lambda v, t, tl: pose(P, v, t, **k)


def g_fala(P, forca=1.0, lado="d"):
    def f(v, t, tl):
        b = math.sin(2 * math.pi * 0.45 * tl); s = 1 if lado == "d" else -1
        k = {f"braco_{lado}": s * (24 + 6 * b) * forca, f"antebraco_{lado}": s * (58 + 10 * max(0.0, b)) * forca}
        p = pose(P, v, t, **k); p[f"dedos_{lado}"] = P.G.mao("aberta"); p[f"mao_vista_{lado}"] = "palma"; return p
    return f


def g_abre(P, k=1.0, ab=62, ante=32):
    def f(v, t, tl):
        p = pose(P, v, t, braco_d=ab * k, antebraco_d=ante * k, braco_e=-ab * k, antebraco_e=-ante * k)
        p["dedos_d"] = P.G.mao("aberta"); p["dedos_e"] = P.G.mao("aberta"); return p
    return f


def g_aponta(P, k=1.0, alto=0.0):
    def f(v, t, tl):
        p = pose(P, v, t)
        M = P.H.esqueleto(p, v); o = M["braco_d"].mapXY(0, 0); Lb = P.H.OSS["braco"] + P.H.OSS["antebraco"]
        sx = 1.0 if v == "perfil" else -1.0
        alvo = (o.x() + sx * Lb * 0.92 * k + sx * 0.05, o.y() + Lb * (1 - k) * 0.95 - alto * k)
        P.G.ik_braco(p, v, "d", alvo, cotovelo=None); p["dedos_d"] = P.G.mao("apontar"); return p
    return f


def g_cabeca(P, lado="d"):
    """Coça a cabeça (a dúvida)."""
    def f(v, t, tl):
        p = pose(P, v, t, cabeca=5); hH = P.altura_H; sx = -P.G.lado_tela(v, lado)
        P.G.ik_braco(p, v, lado, (sx * 0.72, -(hH - 0.12)), cotovelo=None); p[f"dedos_{lado}"] = P.G.mao("aberta"); return p
    return f


def g_punho(P, k=1.0):
    def f(v, t, tl):
        p = pose(P, v, t, braco_d=28 * k, antebraco_d=118 * k); p["dedos_d"] = P.G.mao("punho"); return p
    return f


def g_dedo(P):
    """Levanta o dedo indicador ("mas existe um detalhe")."""
    def f(v, t, tl):
        p = pose(P, v, t, braco_d=34, antebraco_d=128); p["dedos_d"] = P.G.mao("conta_1"); return p
    return f


def g_celular(P, alto=0.0):
    """Segura o celular diante do peito (antebraço para cima), olhando a tela."""
    def f(v, t, tl):
        sa = -1.0 if v == "perfil" else 1.0      # de perfil o antebraço dobrado para cima tem sinal negativo (senão o cotovelo inverte)
        p = pose(P, v, t, braco_d=18 + 8 * alto, antebraco_d=sa * (108 + 14 * alto), cabeca=8 - 10 * alto); p["dedos_d"] = P.G.mao("segurar"); return p
    return f


def g_ergue_celular(P):
    """Ergue o celular para o alto procurando sinal."""
    def f(v, t, tl):
        p = pose(P, v, t, braco_d=150 + 6 * math.sin(tl * 3.0), antebraco_d=20, cabeca=-10); p["dedos_d"] = P.G.mao("segurar"); return p
    return f


def g_quadril(P, lado="d", y_rel=0.0):
    """Mão no quadril/bolso (procura nos bolsos; mão na barriga com y_rel < 0)."""
    def f(v, t, tl):
        p = pose(P, v, t); pr = P.H.PROP; sx = -P.G.lado_tela(v, lado)
        P.G.ik_braco(p, v, lado, (sx * (0.55 if v != "perfil" else 0.0) + (0.32 if v == "perfil" else 0.0), -(pr["barra_camisa"] + 0.1 - y_rel)), cotovelo=None)
        p[f"dedos_{lado}"] = P.G.mao("aberta"); return p
    return f


def g_bolsos(P):
    def f(v, t, tl):
        a = g_quadril(P, "d")(v, t, tl); b = g_quadril(P, "e")(v, t, tl)
        for k in ("braco_e", "antebraco_e", "dedos_e"):
            a[k] = b[k]
        return a
    return f


def g_barriga(P):
    return g_quadril(P, "d", y_rel=0.55)


def g_aceno(P, alto=1.0):
    """Aceno: braço aberto para o lado, antebraço em pé, a mão balança (1,2 Hz)."""
    return lambda v, t, tl: pose(P, v, t, braco_d=(88 + 12 * alto) + 4 * math.sin(tl * 7.5), antebraco_d=62 + 16 * math.sin(tl * 7.5), dedos_d=P.G.mao("acenar"), cabeca=-4)


def g_cumprimenta(P):
    """Cumprimento de 1926: inclina a cabeça e levanta a mão aberta."""
    return lambda v, t, tl: pose(P, v, t, braco_d=50, antebraco_d=92, dedos_d=P.G.mao("aberta"), cabeca=-9 * math.sin(math.pi * cl(tl / 0.8)))


def g_abana(P):
    """Abana-se com a mão aberta diante do peito (calor)."""
    return lambda v, t, tl: pose(P, v, t, braco_d=30, antebraco_d=100 + 18 * math.sin(tl * 7), dedos_d=P.G.mao("aberta"))   # 1,1 Hz: abano, não tremor


def g_murcha(P):
    return lambda v, t, tl: pose(P, v, t, braco_d=-4, antebraco_d=-6, braco_e=4, antebraco_e=6, cabeca=12, tronco=4)


def g_segura(P, ab=24, ante=104):
    """As duas mãos à frente do peito (segurando jornal, carta, balde, ingresso)."""
    def f(v, t, tl):
        if v == "perfil":
            p = pose(P, v, t, braco_d=ab, antebraco_d=ante, braco_e=-ab, antebraco_e=-ante)
        else:       # de frente/3-4 os ângulos abririam os braços em "V": as mãos vão por IK para diante do peito
            p = pose(P, v, t); pr = P.H.PROP; y = -(pr["ombro"] - 0.9)
            for l in "de":
                P.G.ik_braco(p, v, l, (-P.G.lado_tela(v, l) * 0.3, y), cotovelo=None)
        p["dedos_d"] = P.G.mao("segurar"); p["dedos_e"] = P.G.mao("segurar"); return p
    return f


def g_enxada(P):
    """Lavrador com a enxada: sobe e desce (perfil)."""
    def f(v, t, tl):
        s = 0.5 + 0.5 * math.sin(2 * math.pi * 0.7 * tl)
        p = pose(P, v, t, braco_d=40 + 70 * s, antebraco_d=40 - 20 * s, braco_e=-(30 + 60 * s), antebraco_e=-(50 - 20 * s), tronco=10 - 8 * s)
        p["dedos_d"] = P.G.mao("punho"); p["dedos_e"] = P.G.mao("punho"); return p
    return f


def g_varre(P):
    return lambda v, t, tl: pose(P, v, t, braco_d=30 + 14 * math.sin(tl * 4), antebraco_d=30, braco_e=-(20 + 14 * math.sin(tl * 4)), antebraco_e=-40,
                                  dedos_d=P.G.mao("punho"), dedos_e=P.G.mao("punho"), tronco=8)


def g_colhe(P):
    """Colhendo café: as duas mãos no pé de café à frente, puxando os galhos."""
    def f(v, t, tl):
        s = math.sin(2 * math.pi * 0.8 * tl)
        p = pose(P, v, t, braco_d=78 + 10 * s, antebraco_d=30, braco_e=-(70 - 10 * s), antebraco_e=-36); p["dedos_d"] = P.G.mao("punho"); p["dedos_e"] = P.G.mao("punho"); return p
    return f


def g_maquina(P, cansado=0.0):
    """Operário na máquina: as mãos à frente na alavanca, empurra e puxa."""
    def f(v, t, tl):
        s = math.sin(2 * math.pi * (0.55 - 0.25 * cansado) * tl)
        p = pose(P, v, t, braco_d=60 + 12 * s, antebraco_d=40 - 8 * s, braco_e=-(56 + 12 * s), antebraco_e=-(44 - 8 * s), tronco=6 + 8 * cansado, cabeca=6 * cansado)
        p["dedos_d"] = P.G.mao("punho"); p["dedos_e"] = P.G.mao("punho"); return p
    return f


def g_estetoscopio(P):
    """O doutor ausculta: braço estendido à frente (o estetoscópio no peito do paciente)."""
    return lambda v, t, tl: pose(P, v, t, braco_d=68, antebraco_d=22, dedos_d=P.G.mao("segurar"), cabeca=6 + 3 * math.sin(tl * 1.4), tronco=6)


# --------------------------------------------------------------- deitado e sentado (regra mao_no_apoio)
def _zpelve(P, pose_):
    u = AE.altura(P) / P.altura_H
    return (P.H.PROP["barra_camisa"] - pose_.get("raiz", [0, 0])[1]) * u


def na_cama(st, incl, z_pelve):
    """Gira o corpo em torno da pelve (incl −90 = deitado de costas, cabeça para o lado em que olha) com a pelve em z_pelve."""
    P = st["P"]; pos = V(st["pos"], float).copy()
    pos[2] = z_pelve - _zpelve(P, st["pose"])
    st["pos"] = pos; st["incl"] = incl; st["deitado"] = abs(math.sin(math.radians(incl))); st["sem_sombra"] = True
    return st


def deitado_pose(P, v, t, braco=6.0, ante=8.0, resp=1.0, extra=None):
    """Deitado: braços ao longo do corpo, por cima do colchão (o braço do lado da câmera fica sobre o tronco), pernas retas."""
    p = pose(P, v, t, braco_d=braco, antebraco_d=ante, braco_e=-braco * 0.6, antebraco_e=-ante * 0.6, tronco=resp * 1.2 * math.sin(t * 2.0))
    p["coxa_d"] = p["coxa_e"] = 0.0; p["canela_d"] = p["canela_e"] = 0.0
    p["dedos_d"] = P.G.mao("relaxada"); p["dedos_e"] = P.G.mao("relaxada")
    p.update(extra or {}); return p


def sentado_cama_pose(P, v, t, k=1.0, maos="colchao"):
    """Sentado na cama com as pernas sobre o colchão (perfil): coxas à frente, quase horizontais; mãos EM CIMA do colchão."""
    p = pose(P, v, t)
    p["coxa_d"] = p["coxa_e"] = -86.0 * k; p["canela_d"] = p["canela_e"] = 4.0 * k
    if maos == "colchao":       # mão apoiada no colchão ao lado do quadril (um pouco atrás), braço esticado para baixo
        u = AE.altura(P) / P.altura_H; pr = P.H.PROP
        for l in "de":
            P.G.ik_braco(p, v, l, (-0.18 if l == "e" else 0.12, -(pr["barra_camisa"] - p.get("raiz", [0, 0])[1]) + 0.12), cotovelo=None)
            p[f"dedos_{l}"] = P.G.mao("aberta")
    return p


def sentado_banco(P, v, t, assento_m=0.47, maos="coxa"):
    """Sentado de PERFIL no banco/beira da cama: pelve na altura do assento, pés no chão, mãos sobre as coxas."""
    p = PO.sentado(P, v); u = AE.altura(P) / P.altura_H
    p["raiz"] = [0.0, P.H.PROP["barra_camisa"] - assento_m / u]
    p["cabeca"] = p.get("cabeca", 0.0) - 1.2 * math.sin(2 * math.pi * t / 2.7)
    if maos == "coxa":
        y = -(assento_m / u) - 0.18
        for l, dx in (("d", 0.62), ("e", 0.5)):
            P.G.ik_braco(p, v, l, (dx, y), cotovelo=None); p[f"dedos_{l}"] = P.G.mao("relaxada")
    return p


# --------------------------------------------------------------- objetos 2D presos no mundo (camada dos personagens)
def u_px(X, p):
    """px por metro na profundidade do ponto p do mundo (na camada dos personagens)."""
    a = X.tela(p); b = X.tela((p[0], p[1], p[2] + 1.0)); return abs(a[1] - b[1]), a


def carroca_em(est, p0, eixo, sen, t, vel=1.6, poeira=0.6, frente=False):
    """Carroça puxada por cavalo andando no mundo (desenho 2D de perfil, no eixo da tela)."""
    def f(cv, X):
        p = V(p0, float) + V(eixo, float) * sen * vel * t
        u, (x, y) = u_px(X, p); G11.carroca(cv, x, y, u, t, sen, poeira)
    return obj(est, f, frente)


def galinhas_em(est, pts, t):
    def f(cv, X):
        for i, (x, y, z, dr) in enumerate(pts):
            p = (x + 0.15 * math.sin(t * 0.7 + i), y, z); u, (sx, sy) = u_px(X, p); G11.galinha(cv, sx, sy, u, t, dr, fase=i * 0.7)
    return obj(est, f)


def pombos_em(est, pts, t, voa=None):
    def f(cv, X):
        for i, (x, y, z) in enumerate(pts):
            k = 0.0 if voa is None else cl((t - voa) / 1.2)
            p = (x, y, z + 3.0 * k * k); u, (sx, sy) = u_px(X, p); G11.pombo(cv, sx, sy, u, t, k, fase=i * 1.1)
    return obj(est, f)


def fumaca_em(est, pts, t, k=1.0, escala=1.0):
    """Fumaça saindo das chaminés (pontos do mundo), por cima de tudo (efeito de tela)."""
    def f(cv, X):
        for i, p in enumerate(pts):
            x, y = X.tela(p); a = X.tela((p[0], p[1], p[2] + 1.0)); u = abs(a[1] - y)
            G11.fumaca(cv, x, y, u * 2.2 * escala, t + i * 1.7, k)
    return fx(est, f)


# --------------------------------------------------------------- veículos em sprite (placa só com o veículo)
_SPR = {}
PONTO_BONDE = (4.0, 27.0, CALCADA_Z)   # Dudu no ponto do bonde (calçada direita: meio-fio em x = 3,6), no terço direito do quadro


def _sprite(nome, pesos_key):
    """Imagem RGBA (8 bits) do veículo isolado: a placa-sprite composta e recortada pelo alfa da camada 'meio'."""
    ch = (nome, pesos_key)
    if ch not in _SPR:
        Ps = placa(nome); pesos = dict(Ps.m["pesos_padrao"]); _, grade = luz({"hora": "manha", "placa": nome}, Ps, 0.0)   # mesma gradação de 1926 da cena (os pesos do sprite ficam os dele)
        img = np.asarray(Ps.compor(pesos=pesos, grade=grade))
        if img.dtype != np.uint8:
            img = np.clip(img * 255 if img.max() <= 1.5 else img, 0, 255).astype(np.uint8)
        a_full = np.clip(Ps.camadas["meio"]["alfa"], 0, 1)
        oy, ox = (a_full.shape[0] - img.shape[0]) // 2, (a_full.shape[1] - img.shape[1]) // 2   # a composição sai recortada (sem o overscan)
        a = a_full[oy:oy + img.shape[0], ox:ox + img.shape[1]]
        a = np.minimum(a, cv2.erode(np.ascontiguousarray(a, np.float32), np.ones((3, 3), np.uint8)))   # a borda semitransparente traz a cor do céu (contorno claro): tira 1 px
        ys, xs = np.where(a > 0.02)
        y0, y1, x0, x1 = max(0, ys.min() - 4), ys.max() + 5, max(0, xs.min() - 4), xs.max() + 5
        rgba = np.dstack([img[y0:y1, x0:x1, :3], (a[y0:y1, x0:x1] * 255).astype(np.uint8)])
        rgba[..., :3] = (rgba[..., :3].astype(np.float32) * (rgba[..., 3:4] / 255.0)).astype(np.uint8)   # pré-multiplicado
        im = skia.Image.fromarray(np.ascontiguousarray(rgba), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
        _SPR[ch] = (im, x0 + ox, y0 + oy)      # canto em coordenadas da placa inteira (as de ET.projetar)
        _PL.pop(nome, None)
    return _SPR[ch]


def veiculo(est, nome, ancora, desloc, t_desl=None):
    """Desenha o veículo da placa-sprite deslocado no mundo (desloc em m; perspectiva pela profundidade da âncora)."""
    def f(cv, X):
        Pc = X.Pc; im, x0, y0 = _sprite(nome, 0)
        a0 = ET.projetar(Pc, tuple(ancora)); p1 = V(ancora, float) + V(desloc, float); a1 = ET.projetar(Pc, tuple(p1))
        s = a0[2] / a1[2]
        # canto do sprite na placa → deslocado e escalado em torno da âncora; depois para a camada (proj)
        cx0, cy0, _ = X.proj(a0[0], a0[1], a0[2]); cx1, cy1, _ = X.proj(a1[0], a1[1], a1[2])
        k = X.proj(a0[0] + 100.0, a0[1], a0[2])[0] - cx0; k = k / 100.0      # escala placa → camada
        cv.save(); cv.translate(cx1, cy1); cv.scale(s * k, s * k); cv.translate(x0 - a0[0], y0 - a0[1])
        cv.drawImage(im, 0, 0); cv.restore()
    return obj(est, f)


# --------------------------------------------------------------- itens nas mãos
def _item(cv, st, x, y, u, t):
    P = st["P"]; tipo = st["item"][0]; dr = st["direcao"]
    try:
        hx, hy = P.G.encaixe_mundo(st["pose"], st["vista"], st["item"][1] if len(st["item"]) > 1 else "d")
    except Exception:
        return
    mx, my = x + hx * u * dr, y + hy * u
    if tipo == "celular":
        cor = 0xFF5FE0FF if (len(st["item"]) > 2 and st["item"][2]) else 0xFF1E2A44
        cv.save(); cv.translate(mx, my - 0.18 * u); G11._celular(cv, 0, 0, 0.62 * u, tela=cor); cv.restore()
    elif tipo == "jornal":
        hx2, hy2 = P.G.encaixe_mundo(st["pose"], st["vista"], "e")
        cx = (mx + x + hx2 * u * dr) / 2; cy = (my + y + hy2 * u) / 2
        G11.jornal(cv, cx, cy - 0.35 * u, 1.9 * u, "EXTRA!", None, 1.0, linhas_extra=True)
    elif tipo == "pilha_jornais":
        for i in range(5):
            cv.drawRect(skia.Rect.MakeXYWH(mx - 0.9 * u, my - 0.1 * u - i * 0.09 * u, 1.8 * u, 0.09 * u), GF.pt(0xFFF0E6CC if i % 2 else 0xFFE2D6B8))
    elif tipo == "balde":
        cv.drawRect(skia.Rect.MakeXYWH(mx - 0.32 * u, my + 0.05 * u, 0.64 * u, 0.62 * u), GF.pt(0xFF8A7A6A))
        cv.drawRect(skia.Rect.MakeXYWH(mx - 0.32 * u, my + 0.05 * u, 0.64 * u, 0.1 * u), GF.pt(0xFF4FA0D0))
        cv.drawLine(mx - 0.3 * u, my + 0.06 * u, mx, my - 0.05 * u, GF.borda(0xFF3A3A3A, 0.04 * u)); cv.drawLine(mx + 0.3 * u, my + 0.06 * u, mx, my - 0.05 * u, GF.borda(0xFF3A3A3A, 0.04 * u))
    elif tipo == "vassoura":
        hx2, hy2 = P.G.encaixe_mundo(st["pose"], st["vista"], "e")
        G8.vassoura(cv, (mx, my), (x + hx2 * u * dr, y + hy2 * u), u, t)
    elif tipo == "enxada":
        ang = math.atan2(hy, hx * dr); L = 3.6 * u
        ex, ey = mx + math.cos(ang) * L * 0.65, my + math.sin(ang) * L * 0.65
        bx, by = mx - math.cos(ang) * L * 0.35, my - math.sin(ang) * L * 0.35
        cv.drawLine(bx, by, ex, ey, GF.borda(0xFF7A5A3A, 0.09 * u))
        cv.drawRect(skia.Rect.MakeXYWH(ex - 0.25 * u, ey - 0.05 * u, 0.5 * u, 0.32 * u), GF.pt(0xFF5A5A60))
    elif tipo == "carta":
        cv.save(); cv.translate(mx, my - 0.25 * u); cv.rotate(-8 * dr)
        cv.drawRect(skia.Rect.MakeXYWH(-0.45 * u, -0.6 * u, 0.9 * u, 1.2 * u), GF.pt(0xFFF7EEDA))
        for i in range(6):
            cv.drawLine(-0.35 * u, -0.45 * u + i * 0.17 * u, 0.33 * u, -0.45 * u + i * 0.17 * u, GF.borda(0xFF3A3AA0, 0.025 * u))
        cv.restore()
    elif tipo == "relogio_bolso":      # relógio de bolso dourado na mão (os ponteiros andam)
        r = 0.16 * u; cy_ = my - 0.05 * u
        cv.drawCircle(mx, cy_ - r * 1.15, r * 0.22, GF.borda(0xFFD9B04A, 0.035 * u))
        cv.drawCircle(mx, cy_, r, GF.pt(0xFFD9B04A)); cv.drawCircle(mx, cy_, r * 0.8, GF.pt(0xFFF6F0E0))
        for a_, L_ in ((t * 1.2, 0.62), (t * 0.1, 0.42)):
            cv.drawLine(mx, cy_, mx + math.sin(a_) * r * L_, cy_ - math.cos(a_) * r * L_, GF.borda(0xFF2A2A2A, 0.025 * u))
    elif tipo == "compressa":
        hxx, hyy = x, y - (P.altura_H - 0.3) * u        # na testa (0,3 cabeça abaixo do topo), não nos olhos
        cv.drawRRect(G11._rr(hxx - 0.3 * u, hyy - 0.09 * u, 0.6 * u, 0.18 * u, 0.06 * u), GF.pt(0xFFF4F2EE))
        cv.drawLine(hxx - 0.24 * u, hyy, hxx + 0.24 * u, hyy, GF.borda(0xFFD8D4CC, 0.02 * u))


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
    P = st["P"]; u = tam / P.altura_H; pose_ = dict(st["pose"]); dr = st["direcao"]
    cv.save()
    if st.get("clip_y") is not None:
        cv.clipRect(skia.Rect.MakeLTRB(-9999, -9999, 9999, st["clip_y"]))
    if st.get("incl"):
        px, py = pelve_px(st, x, y, tam); cv.translate(px, py); cv.rotate(st["incl"] * dr); cv.translate(-px, -py)
    if st.get("deitado", 0.0) > 0.5:      # sombra de contato no colchão (a cena tira a sombra do chão): sem ela o corpo parece flutuar
        px, py = pelve_px(st, x, y, tam); cv.save(); cv.translate(px, py + 0.05 * tam); cv.rotate(st.get("incl", -90) * dr + 90 * dr)
        cv.drawOval(skia.Rect.MakeXYWH(-0.55 * tam, -0.045 * tam, 1.1 * tam, 0.09 * tam), G8.pt(0xFF000000, 0.38, MaskFilter=G11._blur(0.03 * tam)))
        cv.restore()
    alfa = st.get("alfa", 1.0)
    camada = alfa < 0.999 or st.get("sepia_ator")
    if camada:
        cv.saveLayerAlpha(None, int(255 * alfa))
    _rig(cv, dict(st), x, y, tam, pose_)
    if st.get("item"):
        _item(cv, st, x, y, u, t)
    if st.get("item2"):
        _item(cv, dict(st, item=st["item2"]), x, y, u, t)
    if st.get("sepia_ator"):
        p = skia.Paint(BlendMode=skia.BlendMode.kSrcATop, Color=0xFF3A2A1A); p.setAlphaf(0.45); cv.drawRect(skia.Rect.MakeXYWH(-9999, -9999, 99999, 99999), p)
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
    """Mundo → tela (ou → camada dos personagens); mãos e cabeças dos atores."""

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
        if st.get("incl"):
            px, py = pelve_px(st, x, y, tam); a = math.radians(st["incl"] * st["direcao"])
            ddx, ddy = hx - px, hy - py; hx, hy = px + ddx * math.cos(a) - ddy * math.sin(a), py + ddx * math.sin(a) + ddy * math.cos(a)
        return hx + dx * u, hy + dy * u, u


def sombras(cv, Pc, camr, est):
    for st in est.get("atores", []):
        if st.get("sem_sombra") or st.get("deitado"):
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
    if est.get("vinheta"):
        k = est["vinheta"]; sh = skia.GradientShader.MakeRadial((OW / 2, OH / 2), max(OW, OH) * 0.62, [skia.ColorSetARGB(0, 0, 0, 0), skia.ColorSetARGB(int(235 * k), 0, 0, 0)], [0.45, 1.0])
        cv.drawRect(skia.Rect.MakeWH(OW, OH), skia.Paint(Shader=sh))
    if est.get("sepia_tela"):
        cv.drawRect(skia.Rect.MakeWH(OW, OH), skia.Paint(Color=skia.ColorSetARGB(int(80 * est["sepia_tela"]), 120, 80, 30), BlendMode=skia.BlendMode.kMultiply))


# ======================================================================= ajudantes de cena
def balao(est, i, tipo, k, kx=0.0, dx=0.9, dy=-1.6, w=330):
    """Balão de pensamento com um ícone de hoje sobre a cabeça do ator i."""
    def f(cv, X):
        x, y = X.cabeca(i, dx, dy)[:2]
        if H16:      # 16:9: a tela é mais baixa; o balão não sai pelo alto nem pelas laterais
            ww = w * KF; x, y = min(max(x, 0.3 * ww), OW - 0.8 * ww), max(y, 1.0 * ww)   # nuvem: centro em (x + 0,25 w, y − 0,44 w), altura 0,8 w
        G11.balao_icone(cv, x, y, w * KF, k, tipo, kx)
    return fx(est, f)


def selo(est, txt, k, x=OW / 2, y=OH * 0.3, tam=150, cor=0xFFC8231F, ang=-10):
    return fx(est, lambda cv, X: G11.carimbo(cv, x, y, txt, tam * KF, k, cor, ang))


def rotulo(est, txt, k, x=OW / 2, y=OH * 0.2, tam=96, cor=GF.AMARELO):
    return fx(est, lambda cv, X: G11.titulo(cv, txt, k, y / OH, tam * KF, cor) if k > 0 else None)


def icone_tela(est, tipo, k, kx, x=OW * 0.78, y=OH * 0.24, r=120):
    return fx(est, lambda cv, X: G11.icone(cv, x, y, r * KF, tipo, k, kx))


def interrogacoes(est, i, tl, k=1.0):
    return fx(est, lambda cv, X: G9.interrogacoes_lados(cv, *X.cabeca(i), tl, k))


def suor(est, i, tl):
    sys.path.append(str(RAIZ / "producoes/ep04_presidente_economico/codigo")); import graficos_ep04 as G4
    return fx(est, lambda cv, X: G4.suor(cv, *X.cabeca(i, 0.0, -0.1), tl))


def poeira_luz(est, tl, x0=0.15, x1=0.6, y0=0.1, y1=0.7, n=40, cor=0xFFFFF1C8):
    """Poeira dourada no feixe de sol (partículas lentas)."""
    def f(cv, X):
        rng = np.random.default_rng(7)
        for i in range(n):
            px = (x0 + (x1 - x0) * rng.random()) * OW + 30 * math.sin(tl * 0.4 + i)
            py = ((y0 + (y1 - y0) * rng.random()) * OH - 25 * tl * (0.3 + rng.random())) % OH
            cv.drawCircle(px, py, 2 + 3 * rng.random(), GF.pt(cor, 0.25 + 0.35 * abs(math.sin(tl * 1.3 + i))))
    return fx(est, f)


# ======================================================================= marcas no mundo
PORTA = PL.PORTA_DUDU                         # porta do casarão de onde o Dudu sai (capital)
CAL_X = -5.0                                  # linha de caminhada na calçada esquerda da capital (z = 0,15)
CAMA_P = (1.2, 0.35)                          # pelve do Dudu deitado na cama de 1926 (cabeça para +y, o travesseiro)
BANCO = (-8.3, -2.6, PRACA_Z)                 # pelve de quem senta no banco da praça (virado para +x); assento a 0,50 m do piso
HOJE_CAMA = (1.0, 0.85)


def du_rosto(trj, lista):
    return rostos(trj, lista)


# ======================================================================= planos
# B1 — o gancho
def A01(tl, d):   # "E se você voltasse 100 anos no passado no Brasil?": a rua de hoje; o Dudu anda olhando o celular; aproximação
    Pc = placa("HOJE_rua"); e = V((0.0, 1.0, 0.0)); p0 = V((-4.5, 16.6, 0.15))
    trj = andar(DU, Pc, p0, 1, 0.0, d + 1, "curioso", eixo=e)
    gestos(trj, DU, [(0.0, g_celular(DU))], 0.05)
    trj.rosto(0.0, "curioso", (0.4, 0.5)).rosto(wl("A01", "passado"), "sorriso", (0.4, 0.5))
    st = ator(trj, tl, item=("celular", "d", True))
    st["pose"] = dict(st["pose"]); g = g_celular(DU)("perfil", tl, tl)
    for k in ("braco_d", "antebraco_d", "dedos_d", "cabeca"):
        st["pose"][k] = g[k]
    est = dict(placa="HOJE_rua", cam=cam(Pc, lambda s: p0 + e * AE.vel(DU, "caminhada") * s + [0, 0, 1.15], tl, d, 1.1, 1.55, atraso=0.15), atores=[st], hora="manha")
    return est


def A02(tl, d):   # "Imagine acordar amanhã…": o quarto de hoje; o Dudu dorme; o celular vibra no criado
    Pc = placa("HOJE_quarto"); ta = wl("A02", "acordar")
    trj = tr(DU, Pc, (HOJE_CAMA[0], HOJE_CAMA[1], 0.0), "perfil", 1, "dormindo")
    gestos(trj, DU, [(0.0, lambda v, t, tl_: deitado_pose(DU, v, t))], 0.05)
    trj.rosto(0.0, "dormindo").rosto(ta + 0.25, "sonolento")
    st = na_cama(ator(trj, tl), -90, 0.52)
    est = dict(placa="HOJE_quarto", cam=cam(Pc, (1.0, 1.2, 0.75), tl, d, 1.2, 1.45, curva=suave), atores=[st], hora="manha", prof_fator=0.92)
    fx(est, lambda cv, X: G8.zzz(cv, *X.cabeca(0, 0.3, -0.4), tl, k=1 - k_(tl, ta, 0.3)))
    return fx(est, lambda cv, X: G11.icone(cv, OW * 0.76, OH * 0.28 + 6 * math.sin(tl * 40) * k_(tl, ta - 0.3, 0.2), 95, "notificacao", k_(tl, ta - 0.3, 0.25)))


def A03(tl, d):   # "…descobrir que voltou exatamente 100 anos no tempo": o calendário gira de 2026 a 1926 no túnel do tempo
    f = cl((tl - 0.2) / max(0.5, d - 0.4))
    return dict(insert=lambda t: G11.insert_tunel(t, f, k_(tl, 0.0, 0.3), 0.0), cena_anima=True)


def A04(tl, d):   # "Mas não é qualquer viagem…": o túnel acelera; a silhueta cai girando
    return dict(insert=lambda t: G11.insert_tunel(t * 1.8, 1.0, 1.0, k_(tl, 0.1, 0.4)), tremida=(0.0, d), tremida_forca=0.4, sem_legenda=False)


def A05(tl, d):   # "Você acordou no Brasil de 1926.": a capital de 1926 vista do alto; o carimbo "1926"
    Pc = placa("C_alto"); t26 = wl("A05", "1926")
    est = dict(placa="C_alto", cam=cam(Pc, (-1.0, 20.0, 0.0), tl, d, 1.0, 1.18, curva=suave), hora="manha", cena_anima=True)
    fumaca_em(est, [(-14.0, 30.0, 14.0), (16.0, 46.0, 15.0)], tl, 0.8)
    return selo(est, "1926", k_(tl, t26, 0.25), OW / 2, OH * 0.3, 210)


def A06a(tl, d):   # "Não existe internet,": o ícone de rede sem fio é riscado
    return dict(insert=lambda t: G11.insert_riscados(t, [("wifi", k_(tl, 0.0), k_(tl, wl("A06a", "internet"), 0.35), "INTERNET")]))


def _du_calcada(tl, d, pos=(-4.75, 17.0), vista="frente", rosto="curioso", batidas=(), dr=1):
    Pc = placa("C_calcada")
    return Pc, fica(DU, Pc, (pos[0], pos[1], CALCADA_Z), vista, dr, rosto, batidas)


def A06b(tl, d):   # "não existe celular,": na calçada de 1926, o Dudu ergue o celular procurando sinal
    tc = wl("A06b", "celular")
    Pc, trj = _du_calcada(tl, d, batidas=[(0.0, g_celular(DU)), (tc - 0.2, g_ergue_celular(DU))])
    trj.rosto(0.0, "curioso", (0.0, 0.4)).rosto(tc, "preocupado", (0.3, -0.8))
    # 16:9: tela mais baixa; mira mais alta e menos zoom para o celular erguido caber no quadro
    est = dict(placa="C_calcada", cam=cam(Pc, (-4.75, 17.0, CALCADA_Z + (1.5 if H16 else 1.25)), tl, d, *((1.6, 1.8) if H16 else (1.9, 2.2))), atores=[ator(trj, tl, item=("celular", "d", True))], hora="manha")
    return fx(est, lambda cv, X: G11.icone(cv, OW * 0.74, OH * 0.2, 105, "sem_sinal", k_(tl, tc, 0.25), k_(tl, tc + 0.5, 0.3)))


def A06c(tl, d):   # "não existe televisão na sua casa": a televisão é riscada
    return dict(insert=lambda t: G11.insert_riscados(t, [("tv", k_(tl, 0.0), k_(tl, wl("A06c", "televisão") + 0.2, 0.35), "TELEVISÃO")]))


def A06d(tl, d):   # "e muito menos aplicativos para pedir comida.": celular com sacola e moto de entrega → riscado
    return dict(insert=lambda t: G11.insert_riscados(t, [("entrega", k_(tl, wl("A06d", "aplicativos") - 0.1), k_(tl, wl("A06d", "comida"), 0.35), "APLICATIVOS")]))


def A07a(tl, d):   # "E o pior: você não tem dinheiro,": procura nos bolsos; as moedas riscadas
    td = wl("A07a", "dinheiro")
    Pc, trj = _du_calcada(tl, d, batidas=[(0.0, g_neutro(DU)), (wl("A07a", "pior") - 0.1, g_bolsos(DU)), (td + 0.5, g_abre(DU, 0.6))])
    trj.rosto(0.0, "curioso").rosto(wl("A07a", "pior"), "preocupado", (0.0, 0.6)).rosto(td + 0.4, "aflito")
    est = dict(placa="C_calcada", cam=cam(Pc, (-4.75, 17.0, CALCADA_Z + 1.0), tl, d, 1.45, 1.7), atores=[ator(trj, tl)], hora="manha")
    return icone_tela(est, "moedas", k_(tl, td - 0.15), k_(tl, td + 0.35, 0.3))


def A07b(tl, d):   # "não conhece ninguém": senhores e senhoras de 1926 passam sem olhar para ele; ele tenta acenar
    Pc = placa("C_calcada"); e = V((0.0, 1.0, 0.0))
    du = fica(DU, Pc, (-4.6, 17.4, CALCADA_Z), "frente", 1, "curioso", [(0.0, g_neutro(DU)), (0.35, g_aceno(DU, 0.8)), (1.3, g_murcha(DU))])
    du.rosto(0.0, "sorriso").rosto(1.2, "triste", (-0.5, 0.0))
    a = andar(SP, Pc, (-5.7, 17.3, CALCADA_Z), -1, 0.0, d + 1, "neutro", eixo=e, centro_t=0.7)
    b = andar(SE, Pc, (-5.9, 15.8, CALCADA_Z), 1, 0.0, d + 1, "neutro", eixo=e, centro_t=1.0)
    return dict(placa="C_calcada", cam=cam(Pc, (-5.0, 17.0, 1.2), tl, d, 1.35, 1.45), atores=[ator(du, tl), ator(a, tl), ator(b, tl)], hora="manha")


def A07c(tl, d):   # "e precisa descobrir como sobreviver nesse mundo completamente diferente.": a câmera afasta e sobe; o Dudu pequeno na rua
    Pc = placa("C_alto"); trj = fica(DU, Pc, (0.0, 4.0, 0.0), "frente", 1, "preocupado", [(0.0, g_neutro(DU)), (0.9, g_cabeca(DU))])
    est = dict(placa="C_alto", cam=cam(Pc, (0.0, 6.0, 0.0), tl, d, 2.2, 1.05, curva=suave), atores=[ator(trj, tl)], hora="manha")
    return interrogacoes(est, 0, tl, k_(tl, 1.0, 0.4))


def A08a(tl, d):   # "Mas calma…": close do Dudu respirando fundo
    Pc, trj = _du_calcada(tl, d, batidas=[(0.0, lambda v, t, tl_: pose(DU, v, t, tronco=-3 * math.sin(math.pi * cl(tl_ / 0.8)), cabeca=-4 * math.sin(math.pi * cl(tl_ / 0.8))))])
    trj.rosto(0.0, "pensativo", (0.0, -0.4)).rosto(0.45, "sereno")
    return dict(placa="C_calcada", cam=cam(Pc, (-4.75, 17.0, CALCADA_Z + 1.35), tl, d, 2.5, 2.7), atores=[ator(trj, tl)], hora="manha")


def A08b(tl, d):   # "…pode ser muito mais surpreendente do que imagina": o bonde chega tocando a sineta; o Dudu sorri, curioso
    Pc = placa("C_bonde"); ts = wl("A08b", "surpreendente")
    trj = fica(DU, Pc, PONTO_BONDE, "tres_quartos", -1, "curioso", [(0.0, g_neutro(DU)), (ts - 0.2, g_abre(DU, 0.55))])
    trj.rosto(0.0, "curioso", (-0.8, -0.1)).rosto(ts, "alegria", (-0.6, -0.1))
    est = dict(placa="C_bonde", cam=cam(Pc, (2.2, 30.0, 1.6), tl, d, 1.0, 1.12), atores=[ator(trj, tl)], hora="manha")
    s = 13.0 * (1 - saida(cl(tl / (d * 0.8))))      # vem do fundo pelo trilho e freia no ponto
    veiculo(est, "BONDE_SPR", (0.0, 33.0, 1.5), (0.0, s, 0.0))
    fx(est, lambda cv, X: G11.faisca(cv, *X.tela((0.0, 33.0 + s + 2.0, 5.6)), 60, tl, 1.0 - cl((tl - d * 0.8) / 0.4)))
    return fx(est, lambda cv, X: GF.rotulo(cv, "DING DING!", None, OW * 0.25, OH * 0.22, 1, k_(tl, 0.3) * (1 - k_(tl, 1.6)), 0xFFFFF1C2) if tl < 1.9 else None)


# B2 — o despertar (quarto de 1926)
def _deitado(Pc, tl, rosto="dormindo", lista=(), extra=None, dr=1, cabecas=()):
    trj = tr(DU, Pc, (CAMA_P[0], CAMA_P[1], 0.0), "perfil", dr, rosto)
    bat = [(0.0, lambda v, t, tl_: deitado_pose(DU, v, t, extra=extra))]
    for t0, ang in cabecas:     # vira a cabeça no travesseiro (ação visível de quem está deitado)
        bat.append((t0, (lambda ang: lambda v, t, tl_: deitado_pose(DU, v, t, extra=dict(extra or {}, cabeca=ang)))(ang)))
    gestos(trj, DU, bat, 0.3)
    rostos(trj, lista)
    return na_cama(ator(trj, tl), -90, COLCHAO + 0.09)


def B01(tl, d):   # "Você abre os olhos esperando encontrar seu quarto de sempre.": deitado de perfil, abre os olhos
    Pc = placa("Q_cama"); ta = wl("B01", "olhos")
    st = _deitado(Pc, tl, "dormindo", [(ta, "sonolento", (0.0, -0.5)), (ta + 0.9, "neutro", (0.0, -0.8))])
    est = dict(placa="Q_cama", cam=cam(Pc, (1.2, 0.8, 0.85), tl, d, 1.35, 1.6, curva=suave), atores=[st], hora="manha", prof_fator=0.92)
    return poeira_luz(est, tl, 0.0, 0.5)


def B02(tl, d):   # "Mas alguma coisa está errada.": senta na cama (as pernas sobre o colchão), desconfiado
    Pc = placa("Q_cama"); k = suave(cl((tl - 0.15) / 0.8))
    trj = tr(DU, Pc, (CAMA_P[0], CAMA_P[1], 0.0), "perfil", 1, "neutro")
    gestos(trj, DU, [(0.0, lambda v, t, tl_: sentado_cama_pose(DU, v, t, 1.0))], 0.05)
    trj.rosto(0.0, "neutro").rosto(0.7, "curioso", (-0.6, -0.2)).rosto(wl("B02", "errada"), "desconfiada", (0.6, -0.2))
    st = ator(trj, tl); p = dict(st["pose"])
    p["coxa_d"] = p["coxa_e"] = -86.0 * k; p["canela_d"] = p["canela_e"] = 4.0 * k
    st["pose"] = p
    st = na_cama(st, -90 * (1 - k), COLCHAO + 0.09 - 0.03 * k)
    return dict(placa="Q_cama", cam=cam(Pc, (1.2, 0.5, 1.1), tl, d, 1.5, 1.7), atores=[st], hora="manha", prof_fator=0.92,
                apoios=[("colchão", 9.0, COLCHAO, True)])


def B03a(tl, d):   # "O colchão é diferente,": close da mão apertando o colchão de palha (por cima dele); a palha estala
    Pc = placa("Q_cama"); tc = wl("B03a", "colchão")
    trj = tr(DU, Pc, (CAMA_P[0], CAMA_P[1], 0.0), "perfil", 1, "curioso")
    def f(v, t, tl_):
        p = sentado_cama_pose(DU, v, t, 1.0); s = 0.06 * max(0.0, math.sin(2 * math.pi * 1.6 * max(0.0, tl_ - tc)))
        pr = DU.H.PROP; DU.G.ik_braco(p, v, "d", (0.32, -(pr["barra_camisa"] - p.get("raiz", [0, 0])[1]) + 0.14 + s), cotovelo=None)
        p["dedos_d"] = DU.G.mao("aberta"); return p
    gestos(trj, DU, [(0.0, f)], 0.1)
    trj.rosto(0.0, "curioso", (0.4, 0.8))
    st = na_cama(ator(trj, tl), 0.0, COLCHAO + 0.06)
    est = dict(placa="Q_cama", cam=cam(Pc, (1.2, 0.1, 0.75), tl, d, 2.2, 2.4), atores=[st], hora="manha", prof_fator=0.92, apoios=[("colchão", 9.0, COLCHAO, True)])
    return fx(est, lambda cv, X: GF.rotulo(cv, "CREC!", None, OW * 0.66, OH * 0.62, 1, k_(tl, tc + 0.15, 0.2) * (1 - k_(tl, tc + 1.0, 0.3)), 0xFFFFE6A0))


def B03b(tl, d):   # "o quarto é simples": parede caiada, baú, bacia e jarro
    Pc = placa("Q_geral")
    return dict(placa="Q_geral", cam=cam(Pc, lambda s: V((-1.0 + 0.25 * s, 1.0, 1.0)), tl, d, 1.05, 1.18), hora="manha", cena_anima=True)


def B03c(tl, d):   # "e a luz entra pela janela sem cortinas modernas.": a janela aberta, o feixe de sol com poeira
    Pc = placa("Q_janela"); est = dict(placa="Q_janela", cam=cam(Pc, (-0.8, -2.1, 1.55), tl, d, 1.05, 1.25, curva=suave), hora="manha", cena_anima=True)
    poeira_luz(est, tl, 0.2, 0.75, 0.25, 0.8, 60)
    return fx(est, lambda cv, X: cv.drawRect(skia.Rect.MakeWH(OW, OH), skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [(OW * 0.3, OH * 0.2), (OW * 0.8, OH * 0.9)], [skia.ColorSetARGB(70, 255, 236, 190), skia.ColorSetARGB(0, 255, 236, 190)]), BlendMode=skia.BlendMode.kScreen)))


def _beira(Pc, tl, rosto="curioso", batidas_extra=None, lista=()):
    trj = tr(DU, Pc, (0.8, 0.9, 0.0), "perfil", -1, rosto)   # pelve na beira do colchão (a cama começa em x = 0,75), perto do travesseiro: mais longe da lente, cabe no quadro
    gestos(trj, DU, [(0.0, lambda v, t, tl_: sentado_banco(DU, v, t, 0.6))] + (batidas_extra or []), 0.25)
    rostos(trj, lista)
    st = ator(trj, tl); st["sem_sombra"] = True; return st


def B04(tl, d):   # "Você olha para a parede procurando seu celular.": sentado de perfil na beira da cama, olha a parede; o contorno do celular
    Pc = placa("Q_parede"); tp = wl("B04", "procurando")
    st = _beira(Pc, tl, lista=[(0.0, "curioso", (-0.8, -0.2)), (tp, "curioso", (-0.9, -0.4))])
    est = dict(placa="Q_parede", cam=cam(Pc, (0.9, 0.9, 1.0), tl, d, 1.05, 1.25), atores=[st], hora="manha", apoios=[("cama", 9.0, 0.58, False)])
    def contorno(cv, X):
        k = k_(tl, tp, 0.3)
        if k <= 0:
            return
        x, y = X.tela((-0.1, 2.08, 1.0)); p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=7, Color=GF.BRANCO,
                                                        PathEffect=skia.DashPathEffect.Make([18, 12], tl * 30))
        p.setAlphaf(0.9 * k); cv.drawRRect(G11._rr(x - 40, y - 75, 80, 150, 14), p)
        GF.centro(cv, "?", x, y + 22, 70 * k, GF.AMARELO)
    return fx(est, contorno)


def B05(tl, d):   # "Mas ele não está lá.": no criado-mudo, só uma lamparina
    Pc = placa("Q_criado")
    est = dict(placa="Q_criado", cam=cam(Pc, (1.25, 1.75, 0.85), tl, d, 1.0, 1.2, curva=suave), hora="manha", cena_anima=True)
    return fx(est, lambda cv, X: GF.brilhos(cv, *X.tela((1.2, 1.72, 0.8)), 70, tl, n=5, forca=0.6))


def B06(tl, d):   # "Na verdade, não existe celular.": close de frente (cintura para cima), preocupado
    Pc = placa("Q_parede"); tc = wl("B06", "celular")
    trj = tr(DU, Pc, (0.95, 0.1, 0.0), "frente", 1, "preocupado")
    gestos(trj, DU, [(0.0, lambda v, t, tl_: sentado_banco(DU, v, t, 0.6, maos=None)), (tc - 0.2, lambda v, t, tl_: g_abre(DU, 0.5)(v, t, tl_) | {"raiz": sentado_banco(DU, v, t, 0.6, maos=None)["raiz"]})], 0.25)
    trj.rosto(0.0, "preocupado", (0.0, 0.0)).rosto(tc, "aflito")
    st = ator(trj, tl); st["sem_sombra"] = True
    est = dict(placa="Q_parede", cam=cam(Pc, (0.95, 0.1, 1.15), tl, d, 2.35, 2.55), atores=[st], hora="manha")
    return icone_tela(est, "celular", k_(tl, tc - 0.2), k_(tl, tc + 0.3, 0.3), OW * 0.8, OH * 0.22, 110)


def B07a(tl, d):   # "Você se levanta e percebe que está": levanta e anda de perfil pelo quarto
    Pc = placa("Q_geral"); e = eixo_x(Pc)
    trj = tr(DU, Pc, (0.75, 0.55, 0.0), "perfil", -1, "curioso")
    trj.faz(tipo="andar", t0=0.35, dur=1.1, vista="perfil", eixo_vet=e, sentido=-1, direcao=-1)
    parar(trj, 1.45, 0.3); virar(trj, 1.8, ["perfil", "tres_quartos"], -1)
    trj.rosto(0.0, "curioso", (-0.6, -0.3)).rosto(1.6, "curioso", (-0.6, -0.6))
    return dict(placa="Q_geral", cam=cam(Pc, lambda s: V((0.4 - 0.8 * cl(s / 1.6), 0.4, 1.0)), tl, d, 1.2, 1.35, atraso=0.2), atores=[ator(trj, tl)], hora="manha")


def B07b(tl, d):   # "em uma casa brasileira de 1926.": a folhinha na parede com "1926"
    t26 = wl("B07b", "1926")
    return dict(insert=lambda t: G11.insert_objeto(t, "folhinha", k_(tl, 0.0, 0.3), f=0.0, titulo_=None) if tl < t26 - 0.05 else
                G11.insert_objeto(t, "folhinha", 1.0, f=0.0, titulo_="1926"))


# B3 — a rua
def C01(tl, d):   # "Ao sair na rua,": o Dudu sai pela porta do casarão para a calçada
    Pc = placa("C_porta"); x0, y0 = PORTA
    trj = tr(DU, Pc, (x0 + 0.35, y0, CALCADA_Z), "perfil", 1, "curioso")
    trj.faz(tipo="andar", t0=0.0, dur=1.0, vista="perfil", eixo_vet=V((1.0, 0.0, 0.0)), sentido=1, direcao=1)
    trj.faz(tipo="andar", t0=1.0, dur=d, vista="perfil", eixo_vet=V((0.0, 1.0, 0.0)), sentido=1, direcao=1, fase0=1.0)
    trj.rosto(0.0, "curioso", (0.6, -0.3)).rosto(1.2, "curioso", (0.9, -0.5))
    return dict(placa="C_porta", cam=cam(Pc, lambda s: V((x0 + 0.35 + min(s, 1.0) * 1.0, y0 + max(0.0, s - 1.0) * 1.1, 1.2)), tl, d, 1.15, 1.3, atraso=0.2),
                atores=[ator(trj, tl)], hora="manha")


def C02(tl, d):   # "a primeira coisa que chama sua atenção é o silêncio.": a rua calma; ele olha em volta
    Pc = placa("C_geral"); ts = wl("C02", "silêncio")
    trj = fica(DU, Pc, (0.6, -4.2, 0.0), "frente", 1, "curioso", [(0.0, g_neutro(DU))])
    virar(trj, 0.4, ["frente", "tres_quartos"], 1); virar(trj, 1.3, ["tres_quartos", "frente", "tres_quartos"], -1)
    trj.rosto(0.0, "curioso", (0.8, -0.2)).rosto(1.3, "curioso", (-0.8, -0.2)).rosto(ts, "sereno", (0.0, -0.4))
    est = dict(placa="C_geral", cam=cam(Pc, (0.6, -4.2, 1.1), tl, d, 1.3, 1.5), atores=[ator(trj, tl)], hora="manha")
    pombos_em(est, [(-2.0, 2.0, 0.0), (-1.4, 2.6, 0.0), (2.4, 1.4, 0.0)], tl)
    return fx(est, lambda cv, X: GF.rotulo(cv, "shhh…", None, OW * 0.72, OH * 0.24, -1, k_(tl, ts - 0.1, 0.3), GF.BRANCO))


def C03a(tl, d):   # "Não existem carros passando a todo instante,": o carro de hoje é riscado
    return dict(insert=lambda t: G11.insert_riscados(t, [("carro", k_(tl, 0.0), k_(tl, wl("C03a", "instante") - 0.1, 0.35), "CARROS")]))


def C03b(tl, d):   # "motos fazendo barulho": a moto é riscada
    return dict(insert=lambda t: G11.insert_riscados(t, [("moto", k_(tl, 0.0), k_(tl, wl("C03b", "barulho"), 0.35), "MOTOS")]))


def C03c(tl, d):   # "ou pessoas olhando para telas enquanto caminham.": em 1926 andam de cabeça erguida e se cumprimentam
    Pc = placa("C_calcada"); e = V((0.0, 1.0, 0.0)); tt = wl("C03c", "telas")
    a = andar(SF, Pc, (-5.6, 16.5, CALCADA_Z), 1, 0.0, 1.05, "sorriso", eixo=e, centro_t=0.6)      # param a 1,1 m um do outro, os dois no quadro
    b = andar(MO, Pc, (-5.6, 18.0, CALCADA_Z), -1, 0.0, 1.05, "sorriso", eixo=e, centro_t=0.6)
    gestos(a, SF, [(1.15, g_cumprimenta(SF))]); gestos(b, MO, [(1.15, g_cumprimenta(MO))])
    est = dict(placa="C_calcada", cam=cam(Pc, (-5.6, 17.2, 1.25), tl, d, 1.3, 1.42), atores=[ator(a, tl), ator(b, tl)], hora="manha")
    return icone_tela(est, "telas", k_(tl, tt - 0.4), k_(tl, tt + 0.2, 0.3), OW * 0.8, OH * 0.2, 105)


def C04a(tl, d):   # "Em algumas cidades, você encontra bondes elétricos circulando pelos trilhos,": o bonde passa na frente da câmera; faísca
    Pc = placa("C_bonde"); s = 14.0 - 21.0 * cl(tl / d)      # passa inteiro pelo trilho (~7 m/s), do fundo até sair do quadro (nunca atrás da câmera)
    trj = fica(DU, Pc, PONTO_BONDE, "tres_quartos", 1, "alegria", [(0.0, g_neutro(DU)), (wl("C04a", "bondes") - 0.1, g_aponta(DU, 0.8, 0.2))])   # virado para o bonde (à esquerda)
    trj.rosto(0.0, "curioso", (-0.6, -0.1)).rosto(wl("C04a", "bondes"), "alegria", (-0.7, -0.2))
    est = dict(placa="C_bonde", cam=cam(Pc, (1.8, 31.0, 1.8), tl, d, 1.0, 1.12), atores=[ator(trj, tl)], hora="manha")
    veiculo(est, "BONDE_SPR", (0.0, 33.0, 1.5), (0.0, s, 0.0))
    return fx(est, lambda cv, X: G11.faisca(cv, *X.tela((0.0, 33.0 + s + 2.0, 5.6)), 70, tl, 1.0))


def C04b(tl, d):   # "carroças puxadas por animais": a carroça puxada pelo cavalo atravessa a rua
    Pc = placa("C_geral"); e = eixo_x(Pc)
    est = dict(placa="C_geral", cam=cam(Pc, (0.0, 4.0, 1.4), tl, d, 1.35, 1.5), hora="manha", cena_anima=True)
    a = andar(SC, Pc, (-5.3, 6.5, CALCADA_Z), 1, 0.0, d + 1, "neutro", eixo=V((0.0, 1.0, 0.0)))
    est["atores"] = [ator(a, tl)]
    return carroca_em(est, V((-4.5, 3.6, 0.0)), e, 1, tl, vel=1.7, poeira=0.7)


def C04c(tl, d):   # "e automóveis que ainda são novidade para muita gente.": o automóvel antigo passa; os senhores viram a cabeça
    Pc = placa("C_geral"); tn = wl("C04c", "novidade"); s = 34.0 - 24.0 * saida(cl(tl / d))      # vem do fundo da rua na direção da câmera
    a = fica(SP, Pc, (-4.9, 3.6, CALCADA_Z), "tres_quartos", 1, "neutro", [(0.0, g_neutro(SP)), (tn - 0.3, g_aponta(SP, 0.7))])
    b = fica(SE, Pc, (-5.6, 4.4, CALCADA_Z), "tres_quartos", 1, "neutro", [(0.0, g_neutro(SE))])
    a.rosto(0.0, "neutro").rosto(0.6, "curioso", (0.6, -0.2)); b.rosto(0.8, "sorriso", (0.6, -0.2))
    est = dict(placa="C_geral", cam=cam(Pc, (-1.0, 8.0, 1.4), tl, d, 1.2, 1.35), atores=[ator(a, tl), ator(b, tl)], hora="manha")
    return veiculo(est, "AUTO_SPR", (1.8, 16.0, 0.8), (0.0, s - 16.0, 0.0))


# B4 — a cidade pequena
def D01(tl, d):   # "Nas cidades menores, a paisagem é ainda mais diferente.": a rua de terra, as casas térreas, a igreja ao fundo; a câmera desce
    Pc = placa("P_geral")
    est = dict(placa="P_geral", cam=cam(Pc, lambda s: V((0.0, 40.0, 3.2 + 4.0 * (1 - suave(cl(s / d))))), tl, d, 1.15, 1.0), hora="tarde", cena_anima=True)
    a = andar(LA, Pc, (-3.5, 8.0, 0.0), 1, 0.0, d + 1, "neutro")
    est["atores"] = [ator(a, tl)]
    return carroca_em(est, V((4.0, 22.0, 0.0)), eixo_x(Pc), -1, tl, vel=1.2, poeira=0.8)


def D02(tl, d):   # "Ruas de terra, animais,": rente ao chão: galinhas ciscando; a carroça levanta poeira lá atrás
    Pc = placa("P_baixo")
    est = dict(placa="P_baixo", cam=cam(Pc, (-0.5, 9.0, 0.6), tl, d, 1.05, 1.2), hora="tarde", cena_anima=True)
    galinhas_em(est, [(-0.6, 5.2, 0.0, 1), (0.5, 6.4, 0.0, -1), (-1.4, 7.6, 0.0, 1), (1.3, 8.8, 0.0, -1)], tl)
    return carroca_em(est, V((-4.5, 24.0, 0.0)), eixo_x(Pc), 1, tl, vel=1.4, poeira=1.0)   # lá atrás, cruzando o meio do quadro


def D03(tl, d):   # "casas simples": a casa de pau a pique; a lavradora varre a porta
    Pc = placa("P_casebre")
    a = fica(LA, Pc, (-5.0, -8.3, 0.0), "perfil", 1, "neutro", [(0.0, g_varre(LA))])
    est = dict(placa="P_casebre", cam=cam(Pc, (-5.6, -8.0, 1.6), tl, d, 1.1, 1.3), atores=[ator(a, tl, item=("vassoura", "d"))], hora="tarde")
    return galinhas_em(est, [(-3.6, -9.6, 0.0, -1)], tl)


def D04(tl, d):   # "e pessoas realizando praticamente todas as tarefas do dia a dia sem a tecnologia que conhecemos.": o lavrador passa com o balde
    Pc = placa("P_rua"); e = V((0.0, 1.0, 0.0)); tt = wl("D04", "tecnologia")
    a = andar(LV, Pc, (-2.2, 13.0, 0.0), 1, 0.0, d + 1, "neutro", eixo=e, centro_t=d / 2)
    gestos(a, LV, []); st = ator(a, tl, item=("balde", "d"))
    st["pose"] = dict(st["pose"], braco_d=-6 if st["direcao"] > 0 else 6, antebraco_d=-4 if st["direcao"] > 0 else 4)
    est = dict(placa="P_rua", cam=cam(Pc, lambda s: V((-2.2, 13.0 + AE.vel(LV, "caminhada") * (s - d / 2), 1.2)), tl, d, 1.25, 1.35, atraso=0.2), atores=[st], hora="tarde")
    return icone_tela(est, "celular", k_(tl, tt - 0.3), k_(tl, tt + 0.25, 0.3), OW * 0.8, OH * 0.2, 100)


def D05(tl, d):   # "E você percebe uma coisa: você não está apenas em outro século.": o Dudu para no meio da rua; aproximação lenta
    Pc = placa("P_rua"); e = V((0.0, 1.0, 0.0)); ts = wl("D05", "século")
    trj = andar(DU, Pc, (-1.2, 13.3, 0.0), 1, 0.0, 1.0, "curioso", eixo=e, centro_t=1.0)
    parar(trj, 1.0, 0.35); virar(trj, 1.4, ["perfil", "tres_quartos", "frente"], 1)
    gestos(trj, DU, [(2.0, g_neutro(DU)), (ts - 0.2, g_dedo(DU))])
    trj.rosto(0.0, "curioso", (0.6, -0.3)).rosto(2.0, "pensativo", (0.0, -0.3)).rosto(ts, "curioso", (0.0, 0.0))
    return dict(placa="P_rua", cam=cam(Pc, (-1.2, 13.3, 1.2), tl, d, 1.25, 1.9, curva=suave), atores=[ator(trj, tl)], hora="tarde")


def D06(tl, d):   # "Você está em outro mundo.": a câmera sobe; o Dudu pequeno na cidade
    Pc = placa("P_alto"); trj = fica(DU, Pc, (-1.2, 13.3, 0.0), "frente", 1, "curioso", [(0.0, g_abre(DU, 0.7))])
    est = dict(placa="P_alto", cam=cam(Pc, (-1.0, 16.0, 0.0), tl, d, 1.9, 1.15, curva=suave), atores=[ator(trj, tl)], hora="tarde", cena_anima=True)
    return est   # sem a carroça: na câmera quase a pino o desenho 2D de perfil saía maior que o Dudu (ela aparece de perto em D01–D02)


# B5 — a capital, as roupas e a desigualdade
def E01(tl, d):   # "Você começa a caminhar pela cidade.": anda de perfil pela calçada de pedra portuguesa
    Pc = placa("C_calcada"); e = V((0.0, 1.0, 0.0)); p0 = V((CAL_X + 0.3, 15.9, CALCADA_Z))
    trj = andar(DU, Pc, p0, 1, 0.0, d + 1, "curioso", eixo=e)
    trj.rosto(0.0, "curioso", (0.7, -0.3)).rosto(1.0, "alegria", (0.4, -0.5))
    return dict(placa="C_calcada", cam=cam(Pc, lambda s: p0 + e * AE.vel(DU, "caminhada") * s + [0, 0, 1.15], tl, d, 1.25, 1.35, atraso=0.2), atores=[ator(trj, tl)], hora="manha")


def E02(tl, d):   # "Se estiver em uma grande capital, como São Paulo ou Rio de Janeiro,": o mapa com alfinetes em SP e no Rio
    return dict(insert=lambda t: G11.insert_mapa(t, "capitais", k_(tl, 0.0, 0.4), (k_(tl, wl("E02", "são"), 0.3), k_(tl, wl("E02", "rio"), 0.3)), titulo_="CAPITAIS"))


def E03a(tl, d):   # "encontrará construções antigas, bondes,": panorâmica nos casarões; o bonde ao fundo
    Pc = placa("C_alto")
    return dict(placa="C_alto", cam=cam(Pc, lambda s: V((-6.0 + 2.2 * s, 18.0 + 4.0 * s, 4.0)), tl, d, 1.5, 1.6), hora="manha", cena_anima=True)


def E03b(tl, d):   # "lojas, cafés": senhores sentados de perfil no café
    Pc = placa("C_cafe")
    # os dois na MESMA mesa (y = 10,1; cadeiras a ±0,62 m), frente a frente, de perfil e à mesma distância da câmera
    a = fica(SC, Pc, (-5.55, 9.48, CALCADA_Z), "perfil", 1, "sorriso", [(0.0, lambda v, t, tl_: sentado_banco(SC, v, t, 0.49)),
                                                                     (1.0, lambda v, t, tl_: sentado_banco(SC, v, t, 0.49) | {"cabeca": -6})])
    b = fica(SF, Pc, (-5.55, 10.72, CALCADA_Z), "perfil", -1, "falando", [(0.0, lambda v, t, tl_: sentado_banco(SF, v, t, 0.49)),
                                                                      (0.6, lambda v, t, tl_: sentado_banco(SF, v, t, 0.49) | {"cabeca": 5})])
    sa, sb = ator(a, tl), ator(b, tl); sa["sem_sombra"] = sb["sem_sombra"] = True
    est = dict(placa="C_cafe", cam=cam(Pc, (-5.6, 10.1, 1.0), tl, d, 1.35, 1.5), atores=[sa, sb], hora="manha", apoios=[("cadeira", 99.0, CALCADA_Z + 0.5, False)])
    return fx(est, lambda cv, X: [G9.vapor(cv, *X.tela((-5.55, y, 0.98)), 30, tl) if hasattr(G9, "vapor") else None for y in (9.95, 10.25)])


def E03c(tl, d):   # "e pessoas vestidas de maneira muito diferente.": o Dudu olha a própria camiseta, depois os outros
    tp = wl("E03c", "pessoas")
    Pc, trj = _du_calcada(tl, d, batidas=[(0.0, lambda v, t, tl_: pose(DU, v, t, cabeca=16)), (tp + 0.4, g_neutro(DU))])
    trj.rosto(0.0, "curioso", (0.0, 1.0)).rosto(tp + 0.4, "curioso", (-0.9, -0.2))
    e = V((0.0, 1.0, 0.0)); a = andar(SC, Pc, (-5.7, 16.2, CALCADA_Z), 1, 0.0, d + 1, "neutro", eixo=e, centro_t=1.4)
    return dict(placa="C_calcada", cam=cam(Pc, (-4.9, 17.0, 1.1), tl, d, 1.5, 1.6), atores=[ator(trj, tl), ator(a, tl)], hora="manha")


def E04(tl, d):   # "Os homens costumam usar chapéus, paletós e roupas sociais em diversas situações.": o senhor de palheta passa e cumprimenta; close no paletó
    Pc = placa("C_calcada"); e = V((0.0, 1.0, 0.0)); tc = wl("E04", "chapéus"); tp = wl("E04", "paletós")
    a = andar(SP, Pc, (-5.1, 16.9, CALCADA_Z), 1, 0.0, 1.6, "sorriso", eixo=e, centro_t=1.6)
    parar(a, 1.6, 0.3); virar(a, 1.9, ["perfil", "tres_quartos"], -1); gestos(a, SP, [(2.2, g_cumprimenta(SP)), (3.6, g_neutro(SP))])
    st = ator(a, tl); x = float(st["pos"][1])
    est = dict(placa="C_calcada", cam=cam(Pc, (-5.1, x, CALCADA_Z + (1.55 if tl < tp else 1.25)), tl, d, 1.5, 2.1, curva=suave), atores=[st], hora="manha")
    rotulo(est, "CHAPÉU", k_(tl, tc) * (1 - k_(tl, tp - 0.1)), y=OH * 0.18)
    return rotulo(est, "PALETÓ", k_(tl, tp), y=OH * 0.18)


def E05(tl, d):   # "As mulheres também seguem padrões de vestimenta… vestidos, saias e chapéus.": a senhora e a moça de cloche passam conversando
    Pc = placa("C_calcada"); e = V((0.0, 1.0, 0.0))
    # entram conversando, param à DIREITA do lampião de y = 15,5 e seguem a conversa (andando o plano todo saíam do alcance da câmera)
    tp = 2.4
    a = andar(SE, Pc, (-5.0, 17.0, CALCADA_Z), 1, 0.0, tp, "falando", eixo=e, centro_t=tp)
    b = andar(MO, Pc, (-5.6, 17.6, CALCADA_Z), 1, 0.0, tp, "sorriso", eixo=e, centro_t=tp)
    parar(a, tp); parar(b, tp); virar(b, tp + 0.35, ["perfil", "tres_quartos"])
    gestos(a, SE, [(tp + 0.4, g_fala(SE, 0.8)), (d - 1.3, g_neutro(SE))]); gestos(b, MO, [(tp + 0.9, g_abre(MO, 0.35)), (d - 1.8, g_neutro(MO))])
    a.rosto(1.5, "sorriso").rosto(3.0, "falando"); b.rosto(2.0, "alegria").rosto(3.6, "sorriso")
    sa, sb = ator(a, tl), ator(b, tl); y = 0.5 * (float(sa["pos"][1]) + float(sb["pos"][1]))
    est = dict(placa="C_calcada", cam=cam(Pc, (-5.3, y, 1.15), tl, d, 1.25, 1.45, atraso=0.2), atores=[sa, sb], hora="manha")
    # um rótulo sai por completo antes do próximo entrar (antes "SAIAS" entrava por cima de "VESTIDOS")
    ws, wc = wl("E05", "saias"), wl("E05", "chapéus")
    rotulo(est, "VESTIDOS", k_(tl, wl("E05", "vestidos")) * (1 - k_(tl, ws - 0.32, 0.2)), y=OH * 0.18)
    rotulo(est, "SAIAS", k_(tl, ws - 0.08, 0.25) * (1 - k_(tl, wc - 0.32, 0.2)), y=OH * 0.18)
    return rotulo(est, "CHAPÉUS", k_(tl, wc - 0.08, 0.25), y=OH * 0.18)


def E06(tl, d):   # "Mas existe uma diferença ainda maior.": close do Dudu ficando sério
    Pc, trj = _du_calcada(tl, d, batidas=[(0.0, g_neutro(DU)), (0.6, g_dedo(DU))])
    trj.rosto(0.0, "curioso").rosto(0.5, "pensativo", (0.0, 0.2))
    return dict(placa="C_calcada", cam=cam(Pc, (-4.75, 17.0, CALCADA_Z + 1.35), tl, d, 2.3, 2.6), atores=[ator(trj, tl)], hora="manha")


def E07(tl, d):   # "A vida era muito mais desigual.": tela dividida: o palacete × o casebre
    a = dict(placa="C_palacete", cam=cam(placa("C_palacete"), (8.5, 24.0, 3.2), tl, d, 1.05, 1.15), hora="manha")
    b = dict(placa="P_casebre", cam=cam(placa("P_casebre"), (-6.0, -8.0, 1.8), tl, d, 1.05, 1.15), hora="tarde")
    return dict(split=[a, b], split_k=k_(tl, wl("E07", "desigual") - 0.1, 0.3), split_tipo="desigual")


def E08a(tl, d):   # "Enquanto algumas famílias viviam em casas luxuosas,": o casal rico no portão do palacete; o automóvel
    Pc = placa("C_palacete")
    # o casal no portão, à direita do automóvel estacionado (antes o carro em primeiro plano os escondia)
    # 16:9: o quadro largo mostra o automóvel inteiro na frente do casal; o casal anda para a direita da tela, fora do carro
    dx = V(eixo_x(Pc), float) * (float(os.environ.get("E08A_DX", "3.2")) if H16 else 0.0)
    pa, pb, al = V((6.2, 21.7, CALCADA_Z)) + dx, V((6.3, 22.6, CALCADA_Z)) + dx, V((6.1, 22.2, 1.6)) + dx
    a = fica(SC, Pc, tuple(pa), "tres_quartos", -1, "convencido", [(0.0, g_neutro(SC)), (1.2, g_fala(SC, 0.8))])
    b = fica(SE, Pc, tuple(pb), "tres_quartos", -1, "sorriso", [(0.0, g_neutro(SE)), (1.8, g_abre(SE, 0.4))])
    est = dict(placa="C_palacete", cam=cam(Pc, tuple(al), tl, d, 1.15 * (float(os.environ.get("E08A_Z", "1.3")) if H16 else 1.0), 1.35 * (float(os.environ.get("E08A_Z", "1.3")) if H16 else 1.0)), atores=[ator(a, tl), ator(b, tl)], hora="manha")
    return fx(est, lambda cv, X: GF.brilhos(cv, *X.tela((9.5, 24.0, 4.0)), 260, tl, n=10, forca=0.6))


def E08b(tl, d):   # "outras enfrentavam condições extremamente difíceis, com moradias precárias": o casebre; a lavradora na porta
    Pc = placa("P_casebre")
    a = fica(LA, Pc, (-5.2, -8.2, 0.0), "frente", 1, "triste", [(0.0, g_neutro(LA)), (1.4, g_murcha(LA)), (2.6, g_neutro(LA, cabeca=-4))])
    a.rosto(0.0, "triste", (0.6, -0.2)).rosto(1.4, "triste", (-0.2, 0.4)).rosto(2.6, "exausto", (0.0, 0.2))
    return dict(placa="P_casebre", cam=cam(Pc, (-5.6, -8.0, 1.4), tl, d, 1.15, 1.45, curva=suave), atores=[ator(a, tl)], hora="tarde", exp_extra=-0.15)


def E08c(tl, d):   # "e pouco acesso a serviços básicos.": a torneira seca, o balde, o lampião
    return dict(insert=lambda t: G11.insert_objeto(t, "servicos_casa", k_(tl, 0.0, 0.3), k_(tl, wl("E08c", "serviços"), 0.3), titulo_="SERVIÇOS BÁSICOS"))


def E09(tl, d):   # "E não pense que todo mundo vivia como nos filmes antigos.": o fotograma de filme antigo (baile elegante) que se rasga
    return dict(insert=lambda t: G11.insert_objeto(t, "filme", k_(tl, 0.0, 0.3), f=cl((tl - wl("E09", "filmes")) / 1.0)))


def E10(tl, d):   # "A realidade da maioria dos brasileiros era muito mais dura.": o lavrador com a enxada sob o sol, suando
    Pc = placa("F_perto")
    # na cabeceira da rua entre duas fileiras (fileiras em y = −19 + 2,4k; o terreiro, x > −4, é livre): nada entre ele e a câmera
    a = fica(LV, Pc, (-4.5, 20.6, 0.0), "perfil", -1, "exausto", [(0.0, g_enxada(LV))])      # no eixo da câmera
    est = dict(placa="F_perto", cam=cam(Pc, (-4.7, 20.7, 1.3), tl, d, 1.3, 1.5, curva=suave), atores=[ator(a, tl, item=("enxada", "d"))], hora="manha", exp_extra=0.1)
    return suor(est, 0, tl)


# B6 — o Brasil rural
def F01(tl, d):   # "O Brasil ainda era predominantemente rural.": o mapa coberto de campos, poucas cidades
    return dict(insert=lambda t: G11.insert_mapa(t, "rural", k_(tl, 0.0, 0.4), f=cl(tl / d), titulo_="BRASIL RURAL" if tl > wl("F01", "rural") - 0.1 else None))


def F02a(tl, d):   # "Grande parte da população trabalhava na agricultura,": os morros de café; lavradores colhendo
    Pc = placa("F_geral")
    a = fica(LV, Pc, (-6.6, 11.0, 0.0), "perfil", 1, "neutro", [(0.0, g_colhe(LV))])
    b = fica(LA, Pc, (-9.2, 13.4, 0.0), "perfil", 1, "neutro", [(0.0, g_colhe(LA))])
    return dict(placa="F_geral", cam=cam(Pc, lambda s: V((-7.9 + 0.4 * s, 12.2, 1.4)), tl, d, 1.45, 1.65), atores=[ator(a, tl), ator(b, tl)], hora="manha")   # nos dois lavradores (entre as fileiras)


def F02b(tl, d):   # "especialmente nas regiões ligadas à produção de café.": o galho com as cerejas e as sacas empilhadas
    return dict(insert=lambda t: G11.insert_objeto(t, "cafe", k_(tl, 0.0, 0.3), k_(tl, wl("F02b", "café") - 0.3, 0.4), titulo_="CAFÉ"))


def F03a(tl, d):   # "E se você tivesse nascido em uma família pobre do campo,": a família na porta do casebre
    Pc = placa("P_casebre")
    a = fica(LV, Pc, (-5.0, -7.4, 0.0), "frente", 1, "exausto", [(0.0, g_neutro(LV)), (0.8, g_quadril(LV)), (2.2, g_neutro(LV, cabeca=6))])
    b = fica(LA, Pc, (-5.3, -8.6, 0.0), "frente", 1, "triste", [(0.0, g_neutro(LA)), (1.6, g_fala(LA, 0.6, "e"))])
    return dict(placa="P_casebre", cam=cam(Pc, (-5.2, -8.0, 1.3), tl, d, 1.2, 1.5, curva=suave), atores=[ator(a, tl), ator(b, tl)], hora="tarde")


def F03b(tl, d):   # "provavelmente teria uma vida de trabalho pesado desde muito cedo.": o sol atravessa o céu depressa; o lavrador continua
    Pc = placa("F_perto"); f = cl(tl / d)
    a = fica(LV, Pc, (-4.5, 20.6, 0.0), "perfil", -1, "exausto", [(0.0, g_enxada(LV))])      # mesma posição do E10 (entre as fileiras, no eixo da câmera)
    est = dict(placa="F_perto", cam=cam(Pc, (-4.7, 20.7, 1.2), tl, d, 1.15, 1.3), atores=[ator(a, tl, item=("enxada", "d"))], hora="manha",
               exp_extra=-0.5 * abs(2 * f - 1), sepia=0.0)
    def sol(cv, X):
        x = OW * (0.1 + 0.8 * f); y = OH * (0.2 - 0.1 * math.sin(math.pi * f))
        cv.drawCircle(x, y, 110, GF.pt(0xFFFFE08A, 0.9, MaskFilter=G11._blur(40))); cv.drawCircle(x, y, 60, GF.pt(0xFFFFF6D0))
    fx(est, sol); suor(est, 0, tl)
    return fx(est, lambda cv, X: G10.relogio_rapido(cv, OW * 0.82, OH * 0.34, 70, tl * 4, 1.0) if hasattr(G10, "relogio_rapido") else None)


# B7 — comida
def G01(tl, d):   # "Depois de caminhar bastante, seu estômago começa a reclamar.": anda cansado, a mão na barriga; o "ronco"
    Pc = placa("P_rua"); e = V((0.0, 1.0, 0.0)); te = wl("G01", "estômago")
    trj = andar(DU, Pc, (-1.6, 13.0, 0.0), 1, 0.0, te + 0.1, "exausto", eixo=e, centro_t=te)
    parar(trj, te + 0.1, 0.3); gestos(trj, DU, [(te + 0.4, g_barriga(DU))])
    trj.rosto(0.0, "exausto").rosto(te + 0.4, "aflito", (0.0, 0.6))
    est = dict(placa="P_rua", cam=cam(Pc, lambda s: V((-1.6, 13.0 + AE.vel(DU, "caminhada") * (min(s, te) - te), 1.1)), tl, d, 1.35, 1.6, atraso=0.2), atores=[ator(trj, tl)], hora="tarde")
    return fx(est, lambda cv, X: GF.rotulo(cv, "RONC!", None, *X.cabeca(0, 0.9, 2.2)[:2], -1, k_(tl, wl("G01", "reclamar"), 0.2), 0xFFFFE6A0))


def G02(tl, d):   # "Você procura algum lugar para comer.": olha para um lado e para o outro
    Pc = placa("P_rua")
    trj = fica(DU, Pc, (-1.6, 13.0, 0.0), "frente", 1, "curioso", [(0.0, g_barriga(DU)), (0.75, g_neutro(DU, cabeca=-4)), (1.55, g_quadril(DU)), (d - 0.5, g_barriga(DU))])
    virar(trj, 0.2, ["frente", "tres_quartos"], 1); virar(trj, 1.1, ["tres_quartos", "frente", "tres_quartos"], -1)
    trj.rosto(0.0, "curioso", (0.8, 0.0)).rosto(1.1, "curioso", (-0.8, 0.0))
    return dict(placa="P_rua", cam=cam(Pc, (-1.6, 13.0, 1.2), tl, d, 1.6, 1.75), atores=[ator(trj, tl)], hora="tarde")


def G03(tl, d):   # "E encontra uma venda.": a fachada "SECOS E MOLHADOS"
    Pc = placa("P_venda"); e = V((0.0, 1.0, 0.0))
    trj = andar(DU, Pc, (-3.6, 21.0, 0.0), 1, 0.0, d + 1, "alegria", eixo=e)
    est = dict(placa="P_venda", cam=cam(Pc, (-6.0, 25.0, 2.6), tl, d, 1.15, 1.35, curva=suave), atores=[ator(trj, tl)], hora="tarde")
    return fx(est, lambda cv, X: GF.brilhos(cv, *X.tela((-6.1, 25.5, 3.4)), 220, tl, n=8, forca=0.7))


def G04(tl, d):   # "Nada de aplicativo, entrega em poucos minutos ou pagamento por aproximação.": três ícones riscados, um por palavra
    ta, te, tp = wl("G04", "aplicativo"), wl("G04", "entrega"), wl("G04", "aproximação")
    return dict(insert=lambda t: G11.insert_riscados(t, [("celular", k_(tl, ta - 0.1), k_(tl, ta + 0.6), "APLICATIVO"), ("relogio_rapido", k_(tl, te - 0.1), k_(tl, te + 0.9), "ENTREGA"),
                                                         ("aproximacao", k_(tl, tp - 0.4), k_(tl, tp + 0.4), "APROXIMAÇÃO")], cols=2))


def G05(tl, d):   # "Você precisa entrar, conversar com o comerciante e comprar o que precisa.": entra de perfil; o Seu Bento cumprimenta atrás do balcão
    Pc = placa("V_balcao"); tc = wl("G05", "conversar")
    trj = tr(DU, Pc, (-2.0, -0.45, 0.0), "perfil", 1, "curioso")
    trj.faz(tipo="andar", t0=0.0, dur=1.6, vista="perfil", eixo_vet=eixo_x(Pc), sentido=1, direcao=1)
    parar(trj, 1.6, 0.3); virar(trj, 1.9, ["perfil", "costas"], 1)
    be = fica(BE, Pc, (0.25, 1.55, 0.0), "frente", 1, "sorriso", [(0.0, g_neutro(BE)), (tc - 0.3, g_cumprimenta(BE)), (tc + 1.2, g_fala(BE))])
    be.rosto(0.0, "sorriso").rosto(tc + 1.2, "falando")
    return dict(placa="V_balcao", cam=cam(Pc, (0.0, 0.6, 1.35), tl, d, 1.1, 1.3), atores=[ator(trj, tl), ator(be, tl)], hora="interior")


def G06(tl, d):   # "O arroz, o feijão, a farinha, o milho e outros alimentos já faziam parte da alimentação brasileira.": cada saco acende na palavra
    Pc = placa("V_sacos"); sacos = [("arroz", -2.3), ("feijão", -1.7), ("farinha", -1.1), ("milho", -0.5)]
    xi = max([i for i, (w, _) in enumerate(sacos) if tl >= wl("G06", w) - 0.1] or [0])
    est = dict(placa="V_sacos", cam=cam(Pc, (sacos[xi][1], 0.42, 0.6), tl, d, 1.25, 1.35, atraso=0.35), hora="interior", cena_anima=True)
    def rot(cv, X):
        for w, x in sacos:
            k = k_(tl, wl("G06", w) - 0.05, 0.25)
            if k > 0:
                sx, sy = X.tela((x, 0.42, 0.95)); GF.brilhos(cv, sx, sy - 40, 110, tl, n=6, forca=0.6 * k)
                GF.centro(cv, w.upper(), sx, sy - 70, 54 * GF.pop(k), GF.BRANCO)
    return fx(est, rot)


def G07(tl, d):   # "Dependendo da região… também era comum consumir carne, ovos, legumes e frutas.": os alimentos entram um a um
    ks = [k_(tl, wl("G07", w) - 0.1) for w in ("carne", "ovos", "legumes", "frutas")]
    pre = (k_(tl, 0.1), k_(tl, wl("G07", "financeira") - 0.1)); tit = "DEPENDE DA REGIÃO" if tl < wl("G07", "financeira") - 0.15 else ("E DO BOLSO" if tl < wl("G07", "consumir") else "O QUE SE COMIA")
    return dict(insert=lambda t: G11.insert_objeto(t, "alimentos", ks[0], ks[1], ks[2], f=ks[3], titulo_=tit, pre=pre))


def G08(tl, d):   # "Mas existe um detalhe importante.": o Seu Bento levanta o dedo
    Pc = placa("V_balcao")
    be = fica(BE, Pc, (0.25, 1.55, 0.0), "frente", 1, "convencido", [(0.0, g_neutro(BE)), (0.2, g_dedo(BE)), (1.6, g_fala(BE)), (2.5, g_abre(BE, 0.5))])
    be.rosto(0.0, "convencido").rosto(1.6, "falando").rosto(2.5, "curioso")
    return dict(placa="V_balcao", cam=cam(Pc, (0.25, 1.55, 1.45), tl, d, 1.9, 2.1), atores=[ator(be, tl)], hora="interior")


def G09(tl, d):   # "A conservação dos alimentos era muito mais difícil.": a carne-seca pendurada, o barril de sal
    Pc = placa("V_geral")
    be = fica(BE, Pc, (1.7, 1.6, 0.0), "tres_quartos", 1, "pensativo", [(0.0, g_neutro(BE)), (1.0, g_aponta(BE, 0.8, 0.5))])
    est = dict(placa="V_geral", cam=cam(Pc, lambda s: V((1.6 + 0.3 * s, 2.0, 2.2 - 0.25 * s)), tl, d, 1.2, 1.4), atores=[ator(be, tl)], hora="interior")
    return fx(est, lambda cv, X: GF.rotulo(cv, "CARNE-SECA", None, *X.tela((1.8, 2.35, 2.8)), 1, k_(tl, 0.4), GF.BRANCO))


def G10(tl, d):   # "Geladeiras domésticas ainda não faziam parte da realidade da maioria das famílias brasileiras.": a geladeira é riscada
    return dict(insert=lambda t: G11.insert_riscados(t, [("geladeira", k_(tl, 0.0), k_(tl, wl("G10", "realidade"), 0.35), "GELADEIRA")]))


def G11_(tl, d):   # "Muitos alimentos precisavam ser consumidos rapidamente, preparados na hora ou conservados por métodos tradicionais."
    return dict(insert=lambda t: G11.insert_objeto(t, "fogao", k_(tl, 0.0, 0.3), k_(tl, wl("G11", "preparados"), 0.3), k_(tl, wl("G11", "conservados"), 0.3)))


def G12(tl, d):   # "E se você quisesse uma bebida gelada?": o Dudu suando se abana; o balão com o copo gelado
    Pc = placa("V_balcao")
    trj = fica(DU, Pc, (-0.25, -0.2, 0.0), "frente", 1, "exausto", [(0.0, g_abana(DU))])
    trj.rosto(0.0, "exausto").rosto(wl("G12", "gelada"), "sonolento")
    est = dict(placa="V_balcao", cam=cam(Pc, (-0.25, -0.2, 1.3), tl, d, 1.5, 1.7), atores=[ator(trj, tl)], hora="interior")
    suor(est, 0, tl)
    return balao(est, 0, "lata", k_(tl, wl("G12", "bebida") - 0.1, 0.3))


def G13(tl, d):   # "Boa sorte!": close do Seu Bento rindo
    Pc = placa("V_balcao")
    be = fica(BE, Pc, (0.25, 1.55, 0.0), "frente", 1, "grito_feliz", [(0.0, lambda v, t, tl_: pose(BE, v, t, tronco=-4 * math.sin(tl_ * 14), cabeca=-6))])
    return dict(placa="V_balcao", cam=cam(Pc, (0.25, 1.55, 1.55), tl, d, 2.4, 2.6), atores=[ator(be, tl)], hora="interior", tremida=(0.0, 0.3), tremida_forca=0.25)


def G14(tl, d):   # "Você não poderia simplesmente abrir a geladeira e pegar uma lata de refrigerante.": a porta abre no vazio; a lata riscada
    tg, tl_ = wl("G14", "geladeira"), wl("G14", "lata")
    return dict(insert=lambda t: G11.insert_riscados(t, [("geladeira", k_(tl, 0.0), 0.0, None), ("lata", k_(tl, tl_ - 0.1), k_(tl, tl_ + 0.5), "REFRIGERANTE")], cols=2))


def G15(tl, d):   # "Aliás, você provavelmente sentiria muita falta das facilidades mais simples da sua cozinha atual.": micro-ondas, liquidificador, torneira se apagando
    ks = [k_(tl, 0.3 + 0.7 * i) for i in range(3)]; kx = k_(tl, wl("G15", "cozinha"), 0.4)
    return dict(insert=lambda t: G11.insert_riscados(t, [("microondas", ks[0], kx, "MICRO-ONDAS"), ("liquidificador", ks[1], kx, "LIQUIDIFICADOR"), ("torneira", ks[2], kx, "TORNEIRA")], cols=2))


# B8 — comunicação e notícias
def H01(tl, d):   # "Agora você precisa encontrar alguém.": o Dudu na rua olhando em volta
    Pc = placa("C_geral")
    trj = fica(DU, Pc, (0.6, -4.2, 0.0), "frente", 1, "curioso", [(0.0, g_neutro(DU))])
    virar(trj, 0.3, ["frente", "tres_quartos"], -1); virar(trj, 1.1, ["tres_quartos", "frente", "tres_quartos"], 1)
    trj.rosto(0.0, "curioso", (-0.8, -0.2)).rosto(1.1, "curioso", (0.8, -0.2))
    e = V((1.0, 0.0, 0.0)); a = andar(SF, Pc, (-1.5, 1.5, 0.0), 1, 0.0, d + 1, "neutro", eixo=e)
    return dict(placa="C_geral", cam=cam(Pc, (0.3, -2.0, 1.2), tl, d, 1.35, 1.5), atores=[ator(trj, tl), ator(a, tl)], hora="manha")


def H02(tl, d):   # "Mas como vai fazer isso sem WhatsApp?": o celular com o balão de conversa genérico e "sem conexão"
    return dict(insert=lambda t: G11.celular_tela(t, "sem_conexao", (k_(tl, 0.1), k_(tl, wl("H02", "whatsapp"), 0.3)), k_(tl, 0.0, 0.3)))


def H03a(tl, d):   # "Em 1926, as pessoas se comunicavam principalmente pessoalmente,": dois senhores conversam e gesticulam
    Pc = placa("C_calcada")
    a = fica(SF, Pc, (-5.3, 16.4, CALCADA_Z), "perfil", 1, "falando", [(0.0, g_fala(SF)), (1.6, g_abre(SF, 0.6)), (2.6, g_fala(SF)), (3.8, g_dedo(SF)), (4.7, g_fala(SF, 0.8))])
    b = fica(SC, Pc, (-5.3, 17.5, CALCADA_Z), "perfil", -1, "sorriso", [(0.0, g_neutro(SC)), (1.0, g_fala(SC, 0.8)), (2.2, g_dedo(SC)), (3.3, g_abre(SC, 0.6)), (4.3, g_neutro(SC))])
    a.rosto(1.6, "sorriso").rosto(2.6, "falando").rosto(3.8, "convencido").rosto(4.7, "falando")
    b.rosto(1.0, "falando").rosto(2.2, "convencido").rosto(3.3, "grito_feliz").rosto(4.3, "sorriso")
    return dict(placa="C_calcada", cam=cam(Pc, (-5.3, 16.95, 1.3), tl, d, 1.5, 1.7), atores=[ator(a, tl), ator(b, tl)], hora="manha")


def H03b(tl, d):   # "por cartas": o envelope com selo
    return dict(insert=lambda t: G11.insert_objeto(t, "envelope", k_(tl, 0.0, 0.3), titulo_="CARTAS"))


def H03c(tl, d):   # "e por telefone, quando tinham acesso a esse serviço.": o telefone de parede de manivela
    return dict(insert=lambda t: G11.insert_objeto(t, "telefone", k_(tl, 0.0, 0.3), k_(tl, 0.6, 0.2) * (0.5 + 0.5 * math.sin(tl * 30)), titulo_="TELEFONE"))


def H04(tl, d):   # "O telefone já existia no Brasil, mas estava longe de ser algo disponível para todo mundo.": poucas casas com telefone
    return dict(insert=lambda t: G11.insert_objeto(t, "poucos_telefones", k_(tl, 0.0, 0.4), f=cl((tl - wl("H04", "longe")) / 1.4), titulo_="PARA POUCOS"))


def H05(tl, d):   # "Se você quisesse falar com alguém que morava em outra cidade, uma carta poderia ser a solução.": o envelope viaja no mapa
    return dict(insert=lambda t: G11.insert_mapa(t, "carta", k_(tl, 0.0, 0.4), f=cl((tl - 0.6) / max(0.6, d - 0.8))))


def H06(tl, d):   # "E não era só mandar uma mensagem.": o "enviar" do celular × o envelope
    return dict(insert=lambda t: G11.celular_tela(t, "enviar", (cl((tl - 0.3) / 1.2),), k_(tl, 0.0, 0.3)))


def H07a(tl, d):   # "Era escrever,": close da pena escrevendo
    return dict(insert=lambda t: G11.insert_objeto(t, "pena", k_(tl, 0.0, 0.2), f=cl(tl / max(0.5, d))))


def H07b(tl, d):   # "entregar aos serviços postais": a carta entra na caixa de correio
    return dict(insert=lambda t: G11.insert_objeto(t, "caixa_correio", k_(tl, 0.0, 0.2), f=cl(tl / max(0.5, d))))


def H07c(tl, d):   # "e esperar.": a folhinha virando
    return dict(insert=lambda t: G11.insert_objeto(t, "folhinha", 1.0, f=cl(tl / max(0.5, d)) * 3))


def H08(tl, d):   # "Imagine mandar uma mensagem para sua namorada dizendo: 'Amor, estou chegando.'": a carta escrita à mão
    ka = cl((tl - wl("H08", "amor") + 0.1) / 1.2)
    def f(t):
        s, cv = G11._sup(t, sepia=True); G11.carta_amor(cv, OW / 2, OH * 0.5, 800 * GF.pop(k_(tl, 0.0, 0.4)), ka, t); return GF.snap(s)
    return dict(insert=f)


def H09(tl, d):   # "E a resposta só aparecer vários dias depois.": os dias passam; a Lia lê a carta na porta de casa e sorri
    Pc = placa("C_porta"); td = wl("H09", "dias")
    li = fica(LI, Pc, (PORTA[0] + 0.6, PORTA[1] + 0.5, CALCADA_Z), "tres_quartos", 1, "neutro", [(0.0, g_segura(LI))])
    li.rosto(0.0, "curioso", (0.0, 0.7)).rosto(td + 0.6, "apaixonada", (0.0, 0.7))
    est = dict(placa="C_porta", cam=cam(Pc, (PORTA[0] + 0.6, PORTA[1] + 0.5, 1.6), tl, d, 1.6, 1.85), atores=[ator(li, tl, item=("carta", "d"))], hora="manha")
    fx(est, lambda cv, X: G11.folhinha(cv, OW * 0.8, OH * 0.22, 220, "1926", virando=cl((tl - td + 0.2) / 1.2) * 3 % 1.0))
    return fx(est, lambda cv, X: G9.coracoes(cv, *X.cabeca(0, 0.0, -0.9), tl, k_(tl, td + 0.8, 0.3)))


def H10(tl, d):   # "Sem visualização, sem áudio de três minutos… 'Você está online e não me responde por quê?'": o celular com tudo isso
    ks = (k_(tl, wl("H10", "visualização") - 0.1), k_(tl, wl("H10", "áudio") - 0.1), k_(tl, wl("H10", "online") - 0.4), k_(tl, wl("H10", "online") - 0.1))
    return dict(insert=lambda t: G11.celular_tela(t, "visto", ks, 1.0))


def H11(tl, d):   # "Mas existe algo ainda mais curioso.": close do Dudu, curioso
    Pc, trj = _du_calcada(tl, d, batidas=[(0.0, g_neutro(DU)), (0.5, g_cabeca(DU))])
    trj.rosto(0.0, "curioso", (0.6, -0.3))
    est = dict(placa="C_calcada", cam=cam(Pc, (-4.75, 17.0, CALCADA_Z + 1.35), tl, d, 2.3, 2.6), atores=[ator(trj, tl)], hora="manha")
    return interrogacoes(est, 0, tl, k_(tl, 0.6, 0.3))


def H12(tl, d):   # "As notícias não chegavam em tempo real.": o selo "AO VIVO" riscado
    return dict(insert=lambda t: G11.insert_riscados(t, [("ao_vivo", k_(tl, 0.0), k_(tl, wl("H12", "real"), 0.35), "TEMPO REAL")]))


def H13(tl, d):   # "Você poderia passar boa parte do dia sem saber o que estava acontecendo em outra região do país.": o mapa com regiões apagadas
    return dict(insert=lambda t: G11.insert_mapa(t, "regioes", k_(tl, 0.0, 0.4), f=cl((tl - 0.5) / 2.5)))


def H14a(tl, d):   # "Os jornais impressos": o jornaleiro com a pilha de jornais (cabeçalho "MODO CURIOSO")
    Pc = placa("C_calcada")
    a = fica(OP, Pc, (-5.0, 16.8, CALCADA_Z), "frente", 1, "falando", [(0.0, g_segura(OP)), (1.4, g_aponta(OP, 0.7, 0.3))])
    est = dict(placa="C_calcada", cam=cam(Pc, (-5.0, 16.8, 1.35), tl, d, 1.7, 1.9), atores=[ator(a, tl, item=("jornal", "d"))], hora="manha")
    return fx(est, lambda cv, X: G11.jornal(cv, OW * 0.76, OH * 0.27, 330, "JORNAL", "DE HOJE", k_(tl, 0.3, 0.3)))


def H14b(tl, d):   # "e o rádio, que começava a ganhar espaço no Brasil, eram importantes meios de informação.": o rádio de madeira com ondas
    return dict(insert=lambda t: G11.insert_objeto(t, "radio", k_(tl, 0.0, 0.3), 0.0, titulo_="RÁDIO"))


# B9 — trabalho
def I01(tl, d):   # "Agora chegou a hora de conseguir dinheiro.": o Dudu vira os bolsos vazios
    Pc, trj = _du_calcada(tl, d, batidas=[(0.0, g_neutro(DU)), (0.3, g_bolsos(DU)), (wl("I01", "dinheiro") - 0.1, g_abre(DU, 0.6))])
    trj.rosto(0.0, "determinado").rosto(wl("I01", "dinheiro"), "aflito", (0.0, 0.5))
    est = dict(placa="C_calcada", cam=cam(Pc, (-4.75, 17.0, CALCADA_Z + 1.0), tl, d, 1.5, 1.75), atores=[ator(trj, tl)], hora="manha")
    return icone_tela(est, "moedas", k_(tl, wl("I01", "dinheiro") - 0.2), k_(tl, wl("I01", "dinheiro") + 0.4, 0.3))


I_PORTAO = (-6.85, 17.0)                      # portão da fábrica (lote de y −1 a 35, portão no meio)
CHAMINES = [(-23.65, 8.0, 25.2), (-16.45, 27.8, 25.2)]   # topo das chaminés (fabrica_1926: (0,7·D, 0,25·L) e (0,4·D, 0,8·L))


def I02(tl, d):   # "Você procura um emprego.": o portão da fábrica com a placa "PRECISA-SE"
    Pc = placa("I_ext"); e = V((0.0, 1.0, 0.0))
    trj = andar(DU, Pc, (-4.8, 13.2, CALCADA_Z), 1, 0.0, d + 1, "determinado", eixo=e)
    est = dict(placa="I_ext", cam=cam(Pc, (-6.85, 17.0, 3.6), tl, d, 1.1, 1.25, curva=suave), atores=[ator(trj, tl)], hora="manha")
    return fumaca_em(est, CHAMINES, tl, 1.0)


def I03(tl, d):   # "Mas esqueça currículo enviado pela internet, entrevista por videochamada ou carteira de trabalho digital.": três ícones riscados
    tc, tv, td = wl("I03", "currículo"), wl("I03", "videochamada"), wl("I03", "carteira")
    return dict(insert=lambda t: G11.insert_riscados(t, [("curriculo", k_(tl, tc - 0.1), k_(tl, tc + 0.9), "CURRÍCULO"), ("videochamada", k_(tl, tv - 0.2), k_(tl, tv + 0.8), "VIDEOCHAMADA"),
                                                         ("carteira_digital", k_(tl, td - 0.1), k_(tl, td + 0.9), "CARTEIRA DIGITAL")], cols=2))


def I04(tl, d):   # "A realidade era completamente diferente.": as chaminés soltando fumaça; os operários entrando
    Pc = placa("I_ext"); e = V((0.0, 1.0, 0.0))
    a = andar(OP, Pc, (-5.2, 12.6, CALCADA_Z), 1, 0.0, d + 1, "neutro", eixo=e)
    b = andar(LV, Pc, (-5.6, 10.8, CALCADA_Z), 1, 0.0, d + 1, "exausto", eixo=e)
    est = dict(placa="I_ext", cam=cam(Pc, (-6.85, 18.0, 6.0), tl, d, 1.0, 1.12), atores=[ator(a, tl), ator(b, tl)], hora="manha")
    fumaca_em(est, CHAMINES, tl, 1.0, 1.3)
    return fx(est, lambda cv, X: GF.rotulo(cv, "FIUUU!", None, OW * 0.3, OH * 0.18, 1, k_(tl, 0.2, 0.2) * (1 - k_(tl, 1.4, 0.3)), GF.BRANCO))


def I05a(tl, d):   # "O Brasil ainda tinha uma economia muito ligada à agricultura": os morros de café
    return F02a(tl, d)


def I05b(tl, d):   # "e o trabalho nas lavouras,": o lavrador com a enxada
    Pc = placa("F_perto"); a = fica(LV, Pc, (-5.6, 21.8, 0.0), "perfil", -1, "exausto", [(0.0, g_enxada(LV))])
    return dict(placa="F_perto", cam=cam(Pc, (-5.6, 21.8, 1.2), tl, d, 1.25, 1.4), atores=[ator(a, tl, item=("enxada", "d"))], hora="manha")


def I05c(tl, d):   # "fábricas,": as fileiras de máquinas
    Pc = placa("I_int"); a = fica(OP, Pc, (2.35, 4.2, 0.0), "perfil", 1, "neutro", [(0.0, g_maquina(OP))])
    return dict(placa="I_int", cam=cam(Pc, lambda s: V((1.7, 4.4 + 0.5 * s, 1.5)), tl, d, 1.15, 1.3), atores=[ator(a, tl)], hora="interior")   # no operário, as fileiras de máquinas ao fundo


def I05d(tl, d):   # "oficinas": a oficina do relojoeiro de dia
    # em 3/4 na ponta da bancada, com o relógio de bolso nas mãos: olha o relógio, ajusta, ergue o olhar satisfeito
    # (de costas a franja branca na nuca parecia máscara e as mãos sumiam na frente do corpo)
    Pc = placa("O_oficina")
    def olha(cab):     # só a mão direita sobe com o relógio diante do peito; a esquerda fica solta
        def f(v, t, tl_):
            p = pose(RJ, v, t, cabeca=cab); pr = RJ.H.PROP
            RJ.G.ik_braco(p, v, "d", (-RJ.G.lado_tela(v, "d") * 0.1, -(pr["ombro"] - 1.12)), cotovelo=None)
            p["dedos_d"] = RJ.G.mao("segurar"); return p
        return f
    a = fica(RJ, Pc, (-1.9, 1.75, 0.0), "tres_quartos", -1, "pensativo", [(0.0, olha(12)), (d * 0.45, olha(16)), (d * 0.8, olha(2))])
    a.rosto(0.0, "pensativo", (-0.2, 0.7)).rosto(d * 0.8, "sorriso", (-0.5, 0.0))
    st = ator(a, tl); st["item"] = ("relogio_bolso", "d")
    return dict(placa="O_oficina", cam=cam(Pc, (-1.9, 1.9, 1.35), tl, d, 1.3, 1.45), atores=[st], hora="oficina", artificial=1.4)


def I05e(tl, d):   # "e comércios fazia parte da vida de milhões de pessoas.": a venda; bonequinhos se multiplicando
    Pc = placa("P_venda"); tm = wl("I05e", "milhões")
    a = fica(BE, Pc, (-5.2, 25.0, 0.0), "frente", 1, "sorriso", [(0.0, g_neutro(BE)), (0.6, g_aceno(BE, 0.8))])
    est = dict(placa="P_venda", cam=cam(Pc, (-5.6, 25.0, 1.8), tl, d, 1.2, 1.35), atores=[ator(a, tl)], hora="tarde")
    def multid(cv, X):
        k = cl((tl - tm + 0.3) / 1.0)
        if k <= 0:
            return
        n = int(1 + 40 * k)
        for i in range(n):
            x = OW * (0.08 + 0.84 * ((i * 0.618) % 1.0)); y = OH * (0.78 + 0.14 * ((i * 0.37) % 1.0))
            G11.silhueta_pessoa(cv, x, y, 110, 0xFF2A1E14)
    return fx(est, multid)


def I06(tl, d):   # "Nas cidades, a industrialização estava avançando, especialmente em São Paulo.": o mapa com SP e as chaminés crescendo
    return dict(insert=lambda t: G11.insert_mapa(t, "industria", k_(tl, 0.0, 0.4), f=cl((tl - wl("I06", "industrialização")) / 2.5), titulo_="SÃO PAULO" if tl > wl("I06", "são") - 0.1 else None))


def I07(tl, d):   # "Mas as condições de trabalho podiam ser muito difíceis.": o operário exausto na máquina
    Pc = placa("I_int"); a = fica(OP, Pc, (2.35, 4.2, 0.0), "perfil", 1, "exausto", [(0.0, g_maquina(OP, 1.0))])
    est = dict(placa="I_int", cam=cam(Pc, (2.6, 4.2, 1.5), tl, d, 1.7, 2.0, curva=suave), atores=[ator(a, tl)], hora="interior", exp_extra=-0.1)
    suor(est, 0, tl)
    return fx(est, lambda cv, X: G11.faisca(cv, *X.tela((3.2, 4.4, 1.2)), 60, tl, 0.8))


def I08(tl, d):   # "Jornadas longas, pouca proteção e direitos trabalhistas muito diferentes dos que conhecemos hoje.": relógio de ponto, faísca, balança
    return dict(insert=lambda t: G11.insert_objeto(t, "ponto", k_(tl, 0.0, 0.3), k_(tl, wl("I08", "proteção") - 0.1, 0.3), k_(tl, wl("I08", "direitos") - 0.1, 0.3)))


def I09(tl, d):   # "E tem outro detalhe.": close do Dudu erguendo a sobrancelha
    Pc = placa("I_int"); td = wl("I09", "detalhe")
    trj = fica(DU, Pc, (0.7, 3.0, 0.0), "frente", 1, "curioso", [(0.0, g_neutro(DU, cabeca=-3)), (td - 0.3, g_dedo(DU)), (td + 0.5, lambda v, t, tl_: g_dedo(DU)(v, t, tl_) | {"cabeca": 6})])
    trj.rosto(0.0, "curioso", (0.3, 0.0)).rosto(td - 0.25, "desconfiada", (0.0, -0.1))
    return dict(placa="I_int", cam=cam(Pc, (0.7, 3.0, 1.45), tl, d, 2.3, 2.5), atores=[ator(trj, tl)], hora="interior")


def I10(tl, d):   # "A Consolidação das Leis do Trabalho, a famosa CLT, ainda não existia.": o documento "CLT" só em contorno pontilhado
    return dict(insert=lambda t: G11.insert_objeto(t, "clt", k_(tl, 0.0, 0.3), k_(tl, wl("I10", "existia") - 0.3, 0.3)))


def I11(tl, d):   # "Ela só seria criada em 1943.": a linha do tempo 1926 → 1943 com carimbo
    t43 = wl("I11", "1943")
    return dict(insert=lambda t: G11.insert_linha_tempo(t, [("1926", 0.15, k_(tl, 0.0), True), ("1943", 0.85, k_(tl, t43 - 0.2), False)], k_(tl, 0.0, 0.4),
                                                        cursor=0.15 + 0.7 * suave(cl((tl - 0.3) / max(0.3, t43 - 0.3))), carimbo_txt="CLT", k_car=k_(tl, t43 + 0.2, 0.25)))


def I12a(tl, d):   # "Ou seja, se você reclamasse que estava trabalhando demais,": o Dudu reclama, gesticulando
    Pc = placa("I_int")
    trj = fica(DU, Pc, (0.7, 3.0, 0.0), "frente", 1, "irritada", [(0.0, g_fala(DU)), (1.4, g_abre(DU, 0.8)), (2.8, g_fala(DU, 1.1))])
    trj.rosto(0.0, "irritada").rosto(1.4, "bravo").rosto(2.8, "irritada")
    a = fica(OP, Pc, (2.35, 4.2, 0.0), "perfil", 1, "exausto", [(0.0, g_maquina(OP, 0.5))])
    return dict(placa="I_int", cam=cam(Pc, (0.9, 3.0, 1.3), tl, d, 1.55, 1.75), atores=[ator(trj, tl), ator(a, tl)], hora="interior")


def I12b(tl, d):   # "talvez descobrisse rapidamente que aquele mundo não era para quem gostava de direitos trabalhistas.": o capataz aponta o portão; o Dudu sai
    Pc = placa("I_ext"); e = V((0.0, -1.0, 0.0))
    cap = fica(SF, Pc, (-6.2, 17.6, CALCADA_Z), "tres_quartos", 1, "bravo", [(0.0, g_neutro(SF)), (0.4, g_aponta(SF, 1.0, 0.0))])
    trj = andar(DU, Pc, (-5.4, 16.6, CALCADA_Z), -1, 1.0, d, "triste", eixo=e)
    trj.rosto(0.0, "aflito").rosto(1.2, "triste")
    est = dict(placa="I_ext", cam=cam(Pc, (-5.8, 16.4, 1.5), tl, d, 1.35, 1.25), atores=[ator(cap, tl), ator(trj, tl)], hora="manha")
    return fumaca_em(est, CHAMINES, tl, 1.0)


# B10 — lazer
def J01(tl, d):   # "Depois de um dia inteiro trabalhando, você finalmente quer descansar.": fim de tarde; o Dudu senta no banco (de perfil)
    Pc = placa("C_banco"); ts = wl("J01", "descansar"); bx, by, bz = BANCO
    trj = tr(DU, Pc, (bx + 1.4, by, bz), "perfil", 1, "exausto")
    trj.faz(tipo="andar", t0=0.0, dur=1.3, vista="perfil", eixo_vet=V((-1.0, 0.0, 0.0)), sentido=1, direcao=-1)
    parar(trj, 1.3, 0.2); virar(trj, 1.5, ["perfil"], 1)
    k = suave(cl((tl - 1.7) / 0.6))
    gestos(trj, DU, [(1.7, lambda v, t, tl_: sentado_banco(DU, v, t, 0.5))], 0.6)
    st = ator(trj, tl)
    if tl >= 1.5:
        st["pos"] = V((bx + (1.4 - AE.vel(DU, "caminhada") * 1.3) * (1 - k), by, bz)); st["direcao"] = 1
    trj.rosto(0.0, "exausto").rosto(ts, "sereno")
    st["rosto"] = trj._rosto(tl)
    return dict(placa="C_banco", cam=cam(Pc, (bx + 0.6, by, 1.0), tl, d, 1.05, 1.2), atores=[st], hora="tarde", apoios=[("banco", 99.0, PRACA_Z + 0.5, False)])


def J02(tl, d):   # "Mas não existe Netflix, YouTube, TikTok ou videogame.": quatro ícones genéricos riscados, um por nome (sem logotipo)
    ts = [wl("J02", w) for w in ("netflix", "youtube", "tiktok", "videogame")]
    tipos = ("streaming", "video", "video_curto", "controle")
    return dict(insert=lambda t: G11.insert_riscados(t, [(tp, k_(tl, t0 - 0.15), k_(tl, t0 + 0.45), None) for tp, t0 in zip(tipos, ts)], cols=2))


def J03(tl, d):   # "Então, o que as pessoas faziam?": no banco, o Dudu olha em volta
    Pc = placa("C_banco"); bx, by, bz = BANCO
    trj = fica(DU, Pc, (bx, by, bz), "perfil", 1, "curioso", [(0.0, lambda v, t, tl_: sentado_banco(DU, v, t, 0.5)),
                                                              (0.8, lambda v, t, tl_: sentado_banco(DU, v, t, 0.5) | {"cabeca": -8.0})])
    trj.rosto(0.0, "curioso", (0.8, -0.3)).rosto(0.9, "curioso", (0.3, -0.7))
    st = ator(trj, tl); st["sem_sombra"] = True
    est = dict(placa="C_banco", cam=cam(Pc, (bx, by, 1.1), tl, d, 1.5, 1.7), atores=[st], hora="tarde", apoios=[("banco", 99.0, PRACA_Z + 0.5, False)])
    return interrogacoes(est, 0, tl, k_(tl, 0.5, 0.3))


def J04a(tl, d):   # "Muita gente frequentava praças, conversava com amigos,": pessoas passeando em volta do coreto, conversando
    Pc = placa("C_praca"); e = V((1.0, 0.0, 0.0))
    a = andar(SE, Pc, (-1.0, -3.9, PRACA_Z), 1, 0.0, d + 1, "falando", eixo=e, centro_t=d / 2)
    b = andar(SC, Pc, (-1.5, -4.2, PRACA_Z), 1, 0.0, d + 1, "sorriso", eixo=e, centro_t=d / 2)
    c = fica(SF, Pc, (2.6, -5.6, PRACA_Z), "perfil", -1, "falando", [(0.0, g_fala(SF))]); f_ = fica(MO, Pc, (2.0, -5.8, PRACA_Z), "perfil", 1, "alegria", [(0.0, g_neutro(MO))])
    est = dict(placa="C_praca", cam=cam(Pc, (0.0, -4.5, 1.5), tl, d, 1.4, 1.55), atores=[ator(a, tl), ator(b, tl), ator(c, tl), ator(f_, tl)], hora="tarde")
    return pombos_em(est, [(-3.0, -7.5, PRACA_Z), (-2.4, -7.9, PRACA_Z)], tl)


def J04b(tl, d):   # "participava de festas, ia a teatros, bailes": bandeirinhas, cortina de teatro, casal dançando
    return dict(insert=lambda t: G11.insert_objeto(t, "festas", k_(tl, wl("J04b", "festas") - 0.2), k_(tl, wl("J04b", "teatros") - 0.2), k_(tl, wl("J04b", "bailes") - 0.2)))


def J04c(tl, d):   # "e cinemas.": a fachada do cinema acesa
    Pc = placa("C_cinema")
    est = dict(placa="C_cinema", cam=cam(Pc, (0.0, 26.0, 4.6), tl, d, 1.1, 1.3, curva=suave), hora="tarde", efeito=1.0, cena_anima=True)
    return fx(est, lambda cv, X: GF.brilhos(cv, *X.tela((0.0, 25.8, 5.6)), 300, tl, n=14, forca=0.8))


def J05(tl, d):   # "O futebol já era uma paixão nacional em crescimento.": o jogo no campinho de terra; a torcida
    Pc = placa("P_campo"); e = eixo_x(Pc)
    a = andar(OP, Pc, (1.0, 30.0, 0.0), -1, 0.0, d + 1, "determinado", tipo="correr", eixo=e, centro_t=d * 0.5)
    b = andar(LV, Pc, (2.6, 28.4, 0.0), -1, 0.0, d + 1, "grito_feliz", tipo="correr", eixo=e, centro_t=d * 0.6)
    t1 = fica(MO, Pc, (5.4, 24.6, 0.0), "tres_quartos", -1, "grito_feliz", [(0.0, g_aceno(MO, 1.0))])
    t2 = fica(SC, Pc, (6.0, 25.6, 0.0), "tres_quartos", -1, "alegria", [(0.0, g_abre(SC, 0.9))])
    sa = ator(a, tl); est = dict(placa="P_campo", cam=cam(Pc, lambda s: V((1.0, 30.0, 1.0)) + V(e) * -1 * AE.vel(OP, "corrida") * (s - d * 0.5) * 0.6, tl, d, 1.2, 1.3, atraso=0.3),
                                 atores=[sa, ator(b, tl), ator(t1, tl), ator(t2, tl)], hora="tarde")
    def bola(cv, X):
        p = V(sa["pos"], float) + V(e) * -0.6; h = 0.11 + 0.25 * abs(math.sin(tl * 6))
        u, (x, y) = u_px(X, (p[0], p[1], p[2] + h)); cv.drawCircle(x, y, 0.11 * u, GF.pt(0xFF6A3A1A)); cv.drawCircle(x, y, 0.11 * u, GF.borda(0xFF2A1A0A, 0.02 * u))
    return obj(est, bola, frente=True)


def J06(tl, d):   # "Os cinemas também eram uma forma importante de entretenimento, e os filmes mudos…": gente entrando no cinema; a tela P&B
    Pc = placa("C_cinema"); e = V((1.0, 0.0, 0.0)); tf = wl("J06", "filmes")
    if tl >= tf - 0.1:
        return dict(insert=lambda t: G11.insert_objeto(t, "cinema_mudo", 1.0, 0.0, 0.0), cena_anima=True)
    a = andar(SE, Pc, (-2.6, 24.6, PRACA_Z), 1, 0.0, d + 1, "sorriso", eixo=e)
    b = andar(SP, Pc, (-3.4, 24.3, PRACA_Z), 1, 0.0, d + 1, "sorriso", eixo=e)
    c = andar(MO, Pc, (3.4, 24.5, PRACA_Z), -1, 0.0, d + 1, "alegria", eixo=e)
    return dict(placa="C_cinema", cam=cam(Pc, (0.0, 25.0, 2.6), tl, d, 1.2, 1.35), atores=[ator(a, tl), ator(b, tl), ator(c, tl)], hora="tarde", efeito=1.0)


def J07(tl, d):   # "Imagine entrar em um cinema e assistir a uma história sem os diálogos falados…": sala escura, cartela de diálogo, pianista
    return dict(insert=lambda t: G11.insert_objeto(t, "cinema_mudo", k_(tl, 0.0, 0.3), k_(tl, wl("J07", "diálogos") - 0.2, 0.3), k_(tl, wl("J07", "ouvir") - 0.3, 0.3)))


def J08(tl, d):   # "A música era outra parte importante da vida brasileira.": o gramofone com as notas
    return dict(insert=lambda t: G11.insert_objeto(t, "gramofone", k_(tl, 0.0, 0.3), titulo_="MÚSICA"))


def J09(tl, d):   # "O rádio começava a transformar a maneira como as pessoas ouviam notícias e música.": as ondas do rádio cobrindo a cidade
    return dict(insert=lambda t: G11.insert_objeto(t, "radio", k_(tl, 0.0, 0.3), k_(tl, wl("J09", "transformar") - 0.1, 0.6)))


def J10(tl, d):   # "E se você tivesse dinheiro e acesso, poderia aproveitar algumas dessas novidades.": o senhor de palheta compra o ingresso
    Pc = placa("C_cinema"); td = wl("J10", "dinheiro")
    a = fica(SP, Pc, (-0.8, 24.7, PRACA_Z), "tres_quartos", 1, "convencido", [(0.0, g_neutro(SP)), (td - 0.2, g_segura(SP, 30, 96)), (td + 1.5, g_cumprimenta(SP))])
    est = dict(placa="C_cinema", cam=cam(Pc, (-0.8, 24.7, 1.6), tl, d, 1.6, 1.8), atores=[ator(a, tl)], hora="tarde", efeito=1.0)
    return icone_tela(est, "moedas", k_(tl, td - 0.1), 0.0, OW * 0.78, OH * 0.26, 110)


def J11(tl, d):   # "Mas, se fosse uma pessoa pobre, suas opções seriam muito mais limitadas.": o operário olha de fora; a luz da porta se apaga
    Pc = placa("C_cinema"); tp = wl("J11", "pobre")
    a = fica(OP, Pc, (1.8, 23.2, PRACA_Z), "tres_quartos", -1, "triste", [(0.0, g_neutro(OP)), (0.9, g_neutro(OP, cabeca=-6)), (tp, g_murcha(OP)), (tp + 1.2, g_bolsos(OP))])
    a.rosto(0.0, "curioso", (-0.6, -0.4)).rosto(tp, "triste", (-0.6, 0.2))
    return dict(placa="C_cinema", cam=cam(Pc, (1.6, 23.6, 1.6), tl, d, 1.5, 1.7), atores=[ator(a, tl)], hora="tarde", efeito=1.0 - 0.8 * k_(tl, tp + 0.6, 0.6))


def J12(tl, d):   # "A diversão também dependia bastante de onde você morava e de quanto dinheiro tinha.": capital × cidade pequena; a pilha de moedas
    a = dict(placa="C_cinema", cam=cam(placa("C_cinema"), (0.0, 26.0, 4.4), tl, d, 1.05, 1.15), hora="tarde", efeito=1.0)
    b = dict(placa="P_geral", cam=cam(placa("P_geral"), (0.0, 40.0, 3.4), tl, d, 1.15, 1.25), hora="tarde")
    return dict(split=[a, b], split_k=k_(tl, wl("J12", "dinheiro") - 0.1, 0.3), split_tipo="moedas")


# B11 — saúde
def K01(tl, d):   # "Agora imagine que você fica doente.": deitado, abatido, compressa na testa
    Pc = placa("Q_cama"); st = _deitado(Pc, tl, "exausto", [(0.0, "exausto", (0.0, -0.4)), (wl("K01", "doente"), "aflito", (0.0, -0.6)), (1.9, "exausto", (0.4, -0.3))],
                                        cabecas=[(0.9, -9.0), (1.9, 6.0)])
    st["item"] = ("compressa", "d")
    return dict(placa="Q_cama", cam=cam(Pc, (1.2, 0.8, 0.8), tl, d, 1.6, 1.9, curva=suave), atores=[st], hora="manha", prof_fator=0.92, exp_extra=-0.25,
                apoios=[("colchão", 9.0, COLCHAO, True)])


def K02(tl, d):   # "Uma simples infecção que hoje poderia ser tratada… pode se tornar um problema muito sério.": as bactérias se multiplicando
    return dict(insert=lambda t: G11.insert_objeto(t, "bacterias", k_(tl, 0.0, 0.3), k_(tl, wl("K02", "medicamentos") - 0.1, 0.3), f=cl(tl / d)))


def K03(tl, d):   # "A medicina já tinha avançado bastante… mas ainda não contava com muitos dos recursos atuais.": o doutor ausculta com o estetoscópio
    Pc = placa("K_consult")
    tm = wl("K03", "mas")
    du = fica(DU, Pc, (1.5, 0.25, 0.0), "perfil", -1, "preocupado", [(0.0, lambda v, t, tl_: sentado_banco(DU, v, t, 0.72)),
                                                                      (1.2, lambda v, t, tl_: sentado_banco(DU, v, t, 0.72) | {"cabeca": 9, "tronco": 3}),       # olha o estetoscópio no peito
                                                                      (tm + 0.4, lambda v, t, tl_: sentado_banco(DU, v, t, 0.72) | {"cabeca": -6})])             # ergue o olhar para o doutor
    du.rosto(0.0, "preocupado").rosto(1.2, "curioso", (0.2, 0.5)).rosto(tm + 0.4, "preocupado", (0.6, -0.3))
    dr = fica(DR, Pc, (0.72, 0.25, 0.0), "perfil", 1, "pensativo", [(0.0, g_neutro(DR)), (0.5, g_estetoscopio(DR)), (wl("K03", "mas") + 0.2, g_dedo(DR))])
    dr.rosto(0.0, "pensativo").rosto(wl("K03", "mas") + 0.2, "falando")
    sd = ator(du, tl); sd["sem_sombra"] = True
    return dict(placa="K_consult", cam=cam(Pc, (1.1, 0.25, 1.2), tl, d, 1.25, 1.5, curva=suave), atores=[sd, ator(dr, tl)], hora="interior",
                apoios=[("maca", 99.0, 0.72, False)])


def K04(tl, d):   # "Os antibióticos modernos… ainda não estavam disponíveis…": o armário de vidros; a cápsula só em contorno
    Pc = placa("K_armario"); ta = wl("K04", "antibióticos")
    est = dict(placa="K_armario", cam=cam(Pc, (0.35, 2.0, 1.45), tl, d, 1.05, 1.2, curva=suave), hora="interior", cena_anima=True)
    def caps(cv, X):
        k = k_(tl, ta - 0.1, 0.3)
        if k <= 0:
            return
        x, y = OW / 2, OH * (0.33 if H16 else 0.45); p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=12 * KF, Color=GF.BRANCO, PathEffect=skia.DashPathEffect.Make([30 * KF, 20 * KF], tl * 40))
        p.setAlphaf(k); cv.save(); cv.translate(x, y); cv.scale(KF, KF); cv.rotate(-30); cv.drawRRect(G11._rr(-210 * GF.pop(k), -90, 420 * GF.pop(k), 180, 90), p); cv.restore()
        GF.centro(cv, "ANTIBIÓTICO", x, y + 220 * KF, 74 * KF * GF.pop(k), GF.AMARELO); GF.centro(cv, "AINDA NÃO", x, y + 310 * KF, 64 * KF * GF.pop(k_(tl, wl("K04", "disponíveis") - 0.2)), GF.BRANCO)
    return fx(est, caps)


def K05(tl, d):   # "A penicilina só seria descoberta em 1928, e seu uso terapêutico só se desenvolveria posteriormente.": a placa de Petri; a linha do tempo
    t28 = wl("K05", "1928")
    if tl < t28 - 0.3:
        return dict(insert=lambda t: G11.insert_objeto(t, "petri", k_(tl, 0.0, 0.3), k_(tl, wl("K05", "penicilina"), 0.5), titulo_="PENICILINA"))
    return dict(insert=lambda t: G11.insert_linha_tempo(t, [("1926", 0.12, 1.0, True), ("1928", 0.45, k_(tl, t28 - 0.2), False), ("DEPOIS", 0.85, k_(tl, wl("K05", "posteriormente") - 0.3), False)],
                                                        1.0, cursor=0.12 + 0.33 * suave(cl((tl - t28 + 0.2) / 0.8)) + 0.4 * suave(cl((tl - wl("K05", "posteriormente") + 0.3) / 0.8)),
                                                        titulo_="PENICILINA"))


def K06(tl, d):   # "Vacinas e medidas de saúde pública já existiam, mas o acesso ao atendimento era muito desigual.": o mapa com poucos postos
    return dict(insert=lambda t: G11.insert_mapa(t, "postos", k_(tl, 0.0, 0.4), f=cl((tl - 0.4) / 2.0), titulo_="SAÚDE PÚBLICA" if tl < wl("K06", "desigual") - 0.2 else "DESIGUAL"))


def K07(tl, d):   # "Em muitas regiões, a população enfrentava dificuldades para conseguir médicos, medicamentos e condições adequadas de higiene."
    ks = [k_(tl, wl("K07", w) - 0.15) for w in ("médicos", "medicamentos", "higiene")]
    return dict(insert=lambda t: G11.insert_objeto(t, "longe_servicos", ks[0], ks[1], ks[2], f=cl(tl / d)))


def K08(tl, d):   # "E é aqui que você começa a perceber que nem tudo era mais simples antigamente.": o Dudu pensativo na janela
    Pc = placa("Q_janela"); trj = fica(DU, Pc, (-0.75, -1.45, 0.0), "costas", 1, None, [(0.0, lambda v, t, tl_: pose(DU, v, t, braco_d=-8, braco_e=8, cabeca=4)),
                                                                                         (0.55, lambda v, t, tl_: pose(DU, v, t, braco_d=-8, braco_e=8, cabeca=-3, tronco=-2)),   # respira fundo, olha lá fora
                                                                                         (1.1, lambda v, t, tl_: pose(DU, v, t, braco_d=-6, braco_e=6, cabeca=12, tronco=3))])
    virar(trj, d * 0.5, ["costas", "tres_quartos"], 1); gestos(trj, DU, [(d * 0.5 + 0.7, g_cabeca(DU))])
    trj.rosto(0.0, "pensativo", (0.6, -0.2)).rosto(d * 0.5 + 0.7, "curioso", (0.5, -0.3))
    return dict(placa="Q_janela", cam=cam(Pc, (-0.75, -1.6, 1.4), tl, d, 1.3, 1.55, curva=suave), atores=[ator(trj, tl)], hora="tarde")


def K09(tl, d):   # "Algumas coisas eram até mais tranquilas.": a tarde calma na praça; os pombos
    Pc = placa("C_praca")
    est = dict(placa="C_praca", cam=cam(Pc, (0.0, -6.0, 1.2), tl, d, 1.25, 1.4), hora="tarde", cena_anima=True)
    a = andar(SC, Pc, (-1.0, -3.9, PRACA_Z), 1, 0.0, d + 1, "sereno", eixo=V((1.0, 0.0, 0.0)))
    est["atores"] = [ator(a, tl)]
    return pombos_em(est, [(-1.6, -8.4, PRACA_Z), (-0.8, -8.8, PRACA_Z), (0.4, -8.2, PRACA_Z), (1.2, -8.9, PRACA_Z)], tl, voa=d * 0.65)


def K10(tl, d):   # "Mas outras poderiam colocar sua vida em risco.": de volta à cama à noite; escurece; vinheta
    Pc = placa("Q_cama_n"); st = _deitado(Pc, tl, "aflito", [(0.0, "aflito", (0.0, -0.6)), (1.2, "preocupado", (0.5, -0.4))], cabecas=[(0.6, -10.0), (1.6, 4.0)])
    return dict(placa="Q_cama_n", cam=cam(Pc, (1.2, 0.8, 0.8), tl, d, 1.5, 1.85, curva=suave), atores=[st], hora="noite", prof_fator=0.92,
                vinheta=0.4 + 0.5 * cl(tl / d), apoios=[("colchão", 9.0, COLCHAO, True)])


# B12 — política e sociedade
def L01a(tl, d):   # "Enquanto você tenta se adaptar, descobre que o Brasil era": o jornaleiro grita "Extra!"; o Dudu pega o jornal
    Pc = placa("C_calcada"); td = wl("L01a", "descobre")
    jo = fica(OP, Pc, (-5.3, 16.2, CALCADA_Z), "tres_quartos", 1, "grito_feliz", [(0.0, g_segura(OP)), (td - 0.3, g_aponta(OP, 0.8, 0.2))])
    du = fica(DU, Pc, (-4.7, 17.4, CALCADA_Z), "tres_quartos", -1, "curioso", [(0.0, g_neutro(DU)), (td, g_segura(DU))])
    est = dict(placa="C_calcada", cam=cam(Pc, (-5.0, 16.8, 1.3), tl, d, 1.45, 1.65), atores=[ator(jo, tl, item=("pilha_jornais", "d")), ator(du, tl, item=("jornal", "d") if tl > td + 0.2 else None)],
               hora="manha")
    return fx(est, lambda cv, X: GF.rotulo(cv, "EXTRA! EXTRA!", None, *X.cabeca(0, -0.6, -1.2)[:2], -1, k_(tl, 0.1, 0.2), GF.BRANCO))


def L01b(tl, d):   # "governado pelo presidente Artur Bernardes.": o jornal "MODO CURIOSO" com a manchete (sem retrato)
    def f(t):
        s, cv = G11._sup(t, sepia=True); G11.jornal(cv, OW / 2, OH * 0.5, 900 * GF.pop(k_(tl, 0.0, 0.4)), "PRESIDENTE\nARTUR BERNARDES", "REPÚBLICA DOS ESTADOS UNIDOS DO BRASIL", 1.0)
        return GF.snap(s)
    return dict(insert=f)


def L02(tl, d):   # "O país vivia um período de grande instabilidade política.": as manchetes tremendo; nuvens sobre um palácio genérico
    def f(t):
        s, cv = G11._sup(t, sepia=True)
        G11.jornal(cv, OW / 2, OH * 0.52, 860, "INSTABILIDADE\nPOLÍTICA", "TENSÃO NO GOVERNO", 1.0, tremor=k_(tl, wl("L02", "instabilidade") - 0.1, 0.3), t=t)
        return GF.snap(s)
    return dict(insert=f, tremida=(wl("L02", "instabilidade"), wl("L02", "instabilidade") + 0.5), tremida_forca=0.3)


def L03(tl, d):   # "O governo enfrentava tensões… e o estado de sítio estava em vigor…": a manchete "ESTADO DE SÍTIO"; o mapa rachando
    te = wl("L03", "estado")
    if tl < te - 0.2:
        return dict(insert=lambda t: G11.insert_mapa(t, "racha", 1.0, f=cl(tl / max(0.5, te - 0.2)), titulo_="TENSÕES"))
    def f(t):
        s, cv = G11._sup(t, sepia=True); G11.jornal(cv, OW / 2, OH * 0.5, 880 * GF.pop(k_(tl, te - 0.2, 0.3)), "ESTADO\nDE SÍTIO", "EM BOA PARTE DO PERÍODO", 1.0)
        G11.carimbo(cv, OW / 2 + 120, OH * 0.6, "EM VIGOR", 120, k_(tl, wl("L03", "vigor") - 0.1, 0.25)); return GF.snap(s)
    return dict(insert=f)


def L04(tl, d):   # "A República Velha ainda não tinha chegado ao fim.": a linha do tempo 1889 — 1926 — 1930
    return dict(insert=lambda t: G11.insert_linha_tempo(t, [("1889", 0.1, k_(tl, 0.0), False), ("1926", 0.62, k_(tl, 0.3), True), ("1930", 0.9, k_(tl, wl("L04", "fim") - 0.2), False)],
                                                        k_(tl, 0.0, 0.4), cursor=0.62, titulo_="REPÚBLICA VELHA"))


def L05a(tl, d):   # "O voto era muito diferente do atual: mulheres não tinham direito ao voto nacional,": a urna; a figura de mulher barrada
    return dict(insert=lambda t: G11.insert_objeto(t, "urna", k_(tl, 0.0, 0.3), k_(tl, wl("L05a", "mulheres") - 0.1, 0.3), titulo_="VOTO"))


def L05b(tl, d):   # "e grande parte da população masculina também ficava excluída do processo eleitoral.": a fila de homens, a maioria em cinza
    return dict(insert=lambda t: G11.insert_objeto(t, "fila", k_(tl, 0.0, 0.3), k_(tl, wl("L05b", "excluída") - 0.2, 0.4)))


def L06(tl, d):   # "O país ainda carregava profundas desigualdades sociais e raciais.": a balança desequilibrada
    return dict(insert=lambda t: G11.insert_balanca(t, 18 * k_(tl, 0.3, 0.8), k_(tl, 0.0, 0.3), titulo_="DESIGUALDADE"))


def L07a(tl, d):   # "A escravidão havia sido abolida em 1888,": a linha do tempo 1888; a corrente que se parte
    t88 = wl("L07a", "1888")
    if tl < wl("L07a", "abolida") - 0.1:
        return dict(insert=lambda t: G11.insert_objeto(t, "corrente", k_(tl, 0.0, 0.3), f=0.0))
    return dict(insert=lambda t: G11.insert_objeto(t, "corrente", 1.0, f=cl((tl - wl("L07a", "abolida") + 0.1) / 0.8), titulo_="1888" if tl > t88 - 0.15 else None))


def L07b(tl, d):   # "mas a população negra continuava enfrentando discriminação e enormes barreiras sociais e econômicas.": o caminho com barreiras
    return dict(insert=lambda t: G11.insert_objeto(t, "barreiras", k_(tl, 0.0, 0.3), k_(tl, wl("L07b", "barreiras") - 0.2, 0.4)))


def L08(tl, d):   # "E você começa a entender que voltar 100 anos no tempo não seria simplesmente conhecer roupas antigas, carros diferentes…"
    tr_, tc, te = wl("L08", "roupas"), wl("L08", "carros"), wl("L08", "construções")
    if tl < tr_ - 0.15:
        Pc, trj = _du_calcada(tl, d, batidas=[(0.0, g_neutro(DU)), (0.8, g_fala(DU, 0.8))]); trj.rosto(0.0, "pensativo", (0.4, -0.2))
        return dict(placa="C_calcada", cam=cam(Pc, (-4.75, 17.0, 1.35), tl, d, 2.0, 2.3), atores=[ator(trj, tl)], hora="tarde")
    if tl < tc - 0.15:
        Pc = placa("C_calcada"); e = V((0.0, 1.0, 0.0))
        a = andar(SE, Pc, (-5.2, 16.6, CALCADA_Z), 1, 0.0, d + 1, "sorriso", eixo=e, centro_t=tr_ + 0.5); b = andar(SP, Pc, (-5.7, 17.4, CALCADA_Z), -1, 0.0, d + 1, "sorriso", eixo=e, centro_t=tr_ + 0.6)
        return dict(placa="C_calcada", cam=cam(Pc, (-5.3, 17.0, 1.2), tl, d, 1.5, 1.65), atores=[ator(a, tl), ator(b, tl)], hora="tarde")
    if tl < te - 0.15:
        Pc = placa("C_geral"); est = dict(placa="C_geral", cam=cam(Pc, (0.0, 12.0, 1.4), tl, d, 1.4, 1.55), hora="tarde", cena_anima=True)
        return veiculo(est, "AUTO_SPR", (1.8, 16.0, 0.8), (0.0, 14.0 - 6.0 * cl((tl - tc) / 1.5), 0.0))
    Pc = placa("C_alto")
    return dict(placa="C_alto", cam=cam(Pc, lambda s: V((-4.0 + 1.5 * (s - te), 26.0, 5.0)), tl, d, 1.6, 1.7), hora="tarde", cena_anima=True)


def L09(tl, d):   # "Seria viver em uma sociedade com regras e oportunidades completamente diferentes.": o entardecer; a câmera sobe
    Pc = placa("C_alto")
    est = dict(placa="C_alto", cam=cam(Pc, (-1.0, 26.0, 0.0), tl, d, 1.45, 1.0, curva=suave), hora="tarde", exp_extra=-0.25 * cl(tl / d), cena_anima=True)
    return fumaca_em(est, [(-14.0, 30.0, 14.0), (16.0, 46.0, 15.0)], tl, 0.7)


# B13 — em casa, à noite
def M01(tl, d):   # "Agora imagine chegar em casa depois de tudo isso.": o Dudu volta pela rua dos lampiões
    Pc = placa("C_noite"); e = V((-1.0, 0.0, 0.0)); p0 = V((1.8, 4.0, 0.0))
    trj = andar(DU, Pc, p0, 1, 0.0, d + 1, "exausto", eixo=e)
    return dict(placa="C_noite", cam=cam(Pc, lambda s: p0 + e * AE.vel(DU, "caminhada") * s + [0, 0, 1.1], tl, d, 1.35, 1.45, atraso=0.2), atores=[ator(trj, tl)], hora="noite")


def M02(tl, d):   # "Você está cansado.": senta na beira da cama (de perfil), exausto
    Pc = placa("Q_parede_n")
    st = _beira(Pc, tl, "exausto", [(0.5, lambda v, t, tl_: sentado_banco(DU, v, t, 0.6) | {"tronco": 10.0, "cabeca": 12.0})], [(0.0, "exausto", (-0.4, 0.4))])
    return dict(placa="Q_parede_n", cam=cam(Pc, (1.0, 0.9, 1.0), tl, d, 1.1, 1.25), atores=[st], hora="noite", apoios=[("cama", 9.0, 0.58, False)])


def _m_cama(tl, d, z0=1.12, z1=1.28):
    Pc = placa("Q_parede_n")
    return Pc, dict(placa="Q_parede_n", cam=cam(Pc, (1.0, 0.9, 1.1), tl, d, z0, z1), hora="noite", apoios=[("cama", 9.0, 0.58, False)])


def M03(tl, d):   # "Quer tomar um banho quente, assistir a um vídeo, conversar com seus amigos e pedir alguma coisa para comer.": os balões
    Pc, est = _m_cama(tl, d)
    est["atores"] = [_beira(Pc, tl, "sonolento", [], [(0.0, "sonolento", (-0.4, -0.6)), (1.5, "sorriso", (-0.4, -0.7))])]
    for i, (w, tp, dx, dy) in enumerate((("banho", "chuveiro", -1.6, -1.9), ("vídeo", "video", 0.6, -2.6), ("amigos", "amigos", -1.9, -0.6), ("pedir", "comida", 1.3, -1.0))):
        balao(est, 0, tp, k_(tl, wl("M03", w) - 0.1, 0.3), 0.0, dx, dy, 300)
    return est


def M04(tl, d):   # "Mas nada disso funciona como você conhece.": os balões estouram; o Dudu murcha
    Pc, est = _m_cama(tl, d, 1.2, 1.35); tn = wl("M04", "nada")
    est["atores"] = [_beira(Pc, tl, "sorriso", [(tn + 0.3, lambda v, t, tl_: sentado_banco(DU, v, t, 0.6) | {"tronco": 10.0, "cabeca": 14.0})],
                            [(0.0, "sorriso", (-0.4, -0.7)), (tn + 0.2, "triste", (-0.4, 0.4))])]
    for i, (tp, dx, dy) in enumerate((("chuveiro", -1.6, -1.9), ("video", 0.6, -2.6), ("amigos", -1.9, -0.6), ("comida", 1.3, -1.0))):
        balao(est, 0, tp, 1.0, k_(tl, tn + 0.12 * i, 0.4), dx, dy, 300)
    return est


def M05(tl, d):   # "O abastecimento de água, a eletricidade e o saneamento variavam muito de uma região para outra.": os três ícones mudando por região
    return dict(insert=lambda t: G11.insert_mapa(t, "servicos", k_(tl, 0.0, 0.4), (k_(tl, wl("M05", "água") - 0.1), k_(tl, wl("M05", "eletricidade") - 0.1), k_(tl, wl("M05", "saneamento") - 0.1)),
                                                 f=cl((tl - wl("M05", "variavam")) / 1.5)))


def M06(tl, d):   # "Em algumas áreas urbanas, você encontraria iluminação elétrica e serviços modernos para a época.": os lampiões acesos
    Pc = placa("C_noite"); ti = wl("M06", "iluminação")
    return dict(placa="C_noite", cam=cam(Pc, lambda s: V((-3.6, 10.0 + 2.0 * s, 3.2)), tl, d, 1.2, 1.35), hora="noite", artificial=0.4 + 1.0 * k_(tl, ti - 0.2, 0.5), cena_anima=True)


def M07(tl, d):   # "Em outras, a infraestrutura seria bastante limitada.": só a luz de lamparina nas janelas
    Pc = placa("P_noite")
    return dict(placa="P_noite", cam=cam(Pc, (-1.0, 30.0, 2.4), tl, d, 1.1, 1.25, curva=suave), hora="noite", artificial=0.8 + 0.15 * math.sin(tl * 9), exp_extra=-0.2, cena_anima=True)


def M08(tl, d):   # "Não existiria ar-condicionado para enfrentar o calor.": o Dudu se abana; o ícone riscado
    Pc, est = _m_cama(tl, d, 1.2, 1.38); ta = wl("M08", "ar-condicionado")
    def abana_sentado(v, t, tl_):   # sentado na beira da cama: a mão esquerda fica na coxa, a direita abana diante do peito
        p = sentado_banco(DU, v, t, 0.6); a = g_abana(DU)(v, t, tl_)
        for k_ in ("braco_d", "antebraco_d", "dedos_d"):
            p[k_] = a[k_]
        return p
    est["atores"] = [_beira(Pc, tl, "exausto", [(0.2, abana_sentado)], [(0.0, "exausto", (-0.4, 0.0))])]
    suor(est, 0, tl)
    return icone_tela(est, "ar_condicionado", k_(tl, ta - 0.1), k_(tl, ta + 0.6, 0.3))


def M09(tl, d):   # "Não existiria GPS para encontrar um endereço.": o alfinete de mapa riscado
    return dict(insert=lambda t: G11.insert_riscados(t, [("gps", k_(tl, 0.0), k_(tl, wl("M09", "gps") + 0.3, 0.35), "GPS")]))


def M10(tl, d):   # "Não existiria Google para responder suas dúvidas.": a barra de busca riscada
    return dict(insert=lambda t: G11.insert_riscados(t, [("busca", k_(tl, 0.0), k_(tl, wl("M10", "google") + 0.3, 0.35), "BUSCA")]))


def M11(tl, d):   # "E se você se perdesse, teria que pedir informação para alguém.": o Dudu pergunta; o senhor de feltro aponta o caminho
    Pc = placa("C_calcada"); ti = wl("M11", "informação")
    du = fica(DU, Pc, (-4.75, 17.4, CALCADA_Z), "perfil", -1, "curioso", [(0.0, g_neutro(DU)), (0.4, g_fala(DU, 0.8))])
    sf = fica(SF, Pc, (-5.15, 16.3, CALCADA_Z), "perfil", 1, "sorriso", [(0.0, g_neutro(SF)), (ti - 0.2, g_aponta(SF, 1.0, 0.2))])
    sf.rosto(ti, "falando")
    return dict(placa="C_calcada", cam=cam(Pc, (-4.95, 16.85, 1.3), tl, d, 1.5, 1.7), atores=[ator(du, tl), ator(sf, tl)], hora="tarde")


def M12(tl, d):   # "Mas talvez a maior dificuldade fosse outra.": pensativo na beira da cama; a lamparina tremula
    Pc, est = _m_cama(tl, d, 1.18, 1.32)
    est["atores"] = [_beira(Pc, tl, "pensativo", [(1.0, lambda v, t, tl_: sentado_banco(DU, v, t, 0.6) | {"cabeca": 11, "tronco": 4}),
                                                  (2.3, lambda v, t, tl_: sentado_banco(DU, v, t, 0.6) | {"cabeca": -5})],
                            [(0.0, "pensativo", (-0.6, -0.4)), (1.0, "pensativo2", (-0.2, 0.5)), (2.3, "curioso", (-0.7, -0.5))])]
    est["artificial"] = 0.9 + 0.2 * math.sin(tl * 11) * math.sin(tl * 3.7)
    return est


def M13(tl, d):   # "Você teria que aprender a viver sem a quantidade absurda de informações e estímulos que recebe todos os dias.": a tempestade de notificações
    return dict(insert=lambda t: G11.insert_objeto(t, "notificacoes", k_(tl, 0.0, 0.3), f=cl((tl - wl("M13", "estímulos")) / 2.0) if tl > wl("M13", "estímulos") else 0.0))


def M14(tl, d):   # "Sem notificações. Sem redes sociais. Sem vídeos curtos. Sem ficar olhando para uma tela a cada cinco minutos.": quatro cartões
    ks = [k_(tl, wl("M14", w, INI["M14"] + dt) - 0.05, 0.2) for w, dt in (("sem", 0.0), ("sem", 1.7), ("sem", 3.1), ("sem", 4.5))]
    return dict(insert=lambda t: G11.cartoes_sem(t, ["SEM NOTIFICAÇÕES.", "SEM REDES SOCIAIS.", "SEM VÍDEOS CURTOS.", "SEM OLHAR A TELA."], ks))


# B14 — saudade e felicidade
def N01(tl, d):   # "Depois de passar alguns dias no Brasil de 1926, você começa a sentir falta da sua vida.": o Dudu na janela à noite, triste
    Pc = placa("Q_janela_n"); trj = fica(DU, Pc, (-0.75, -1.45, 0.0), "costas", 1, None, [(0.0, lambda v, t, tl_: pose(DU, v, t, braco_d=-6, braco_e=6, cabeca=8, tronco=4))])
    est = dict(placa="Q_janela_n", cam=cam(Pc, (-0.75, -1.6, 1.4), tl, d, 1.25, 1.5, curva=suave), atores=[ator(trj, tl)], hora="noite")
    return fx(est, lambda cv, X: G11.folhinha(cv, OW * 0.8, OH * 0.2, 210, "1926", virando=(tl * 0.9) % 1.0))


def N02(tl, d):   # "Sente falta da sua família, da sua casa, da comida, da tecnologia e de todas aquelas pequenas coisas…": os retratos de lembrança
    ks = [k_(tl, wl("N02", w) - 0.1) for w in ("família", "casa", "comida", "tecnologia")]; kp = k_(tl, wl("N02", "pequenas") - 0.1)
    return dict(insert=lambda t: G11.insert_objeto(t, "lembrancas", ks[0], ks[1], ks[2], f=max(ks[3], 0.5 + 0.5 * kp) if kp > 0 else ks[3] * 0.999))


def N03(tl, d):   # "Mas também percebe algo curioso.": de dia, ele olha para fora pela janela
    Pc = placa("Q_janela"); trj = fica(DU, Pc, (-0.75, -1.45, 0.0), "costas", 1, None, [(0.0, lambda v, t, tl_: pose(DU, v, t, braco_d=-8, braco_e=8, cabeca=-4))])
    virar(trj, 0.9, ["costas", "tres_quartos"], 1); trj.rosto(0.0, "curioso", (0.6, -0.3))
    est = dict(placa="Q_janela", cam=cam(Pc, (-0.75, -1.8, 1.5), tl, d, 1.2, 1.35), atores=[ator(trj, tl)], hora="manha")
    return poeira_luz(est, tl, 0.2, 0.8)


def N04(tl, d):   # "As pessoas daquela época tinham suas próprias formas de felicidade.": a Lia e a moça rindo na praça
    Pc = placa("C_praca")
    a = fica(LI, Pc, (-0.6, -5.6, PRACA_Z), "perfil", 1, "alegria", [(0.0, g_fala(LI, 0.8)), (1.4, g_abre(LI, 0.5))])
    b = fica(MO, Pc, (0.3, -5.6, PRACA_Z), "perfil", -1, "grito_feliz", [(0.0, lambda v, t, tl_: pose(MO, v, t, tronco=-3 * math.sin(tl_ * 12)))])
    return dict(placa="C_praca", cam=cam(Pc, (-0.15, -5.6, 1.35), tl, d, 1.9, 2.1), atores=[ator(a, tl), ator(b, tl)], hora="tarde")


def N05a(tl, d):   # "Conversavam, encontravam amigos,": dois senhores se cumprimentam
    Pc = placa("C_praca"); e = V((1.0, 0.0, 0.0)); ta = wl("N05a", "encontravam")
    a = andar(SF, Pc, (-0.55, -4.0, PRACA_Z), 1, 0.0, ta, "sorriso", eixo=e, centro_t=ta)
    b = andar(SC, Pc, (0.55, -4.0, PRACA_Z), -1, 0.0, ta, "sorriso", eixo=e, centro_t=ta)
    for x, P in ((a, SF), (b, SC)):
        parar(x, ta, 0.25); gestos(x, P, [(ta + 0.25, g_cumprimenta(P))]); x.rosto(ta, "alegria")
    return dict(placa="C_praca", cam=cam(Pc, (0.0, -4.0, 1.3), tl, d, 1.7, 1.9), atores=[ator(a, tl), ator(b, tl)], hora="tarde")


def N05b(tl, d):   # "construíam famílias": o casal passeando
    Pc = placa("C_praca"); e = V((1.0, 0.0, 0.0))
    a = andar(LI, Pc, (-1.2, -3.9, PRACA_Z), 1, 0.0, d + 1, "apaixonada", eixo=e); b = andar(SP, Pc, (-1.75, -4.1, PRACA_Z), 1, 0.0, d + 1, "sorriso", eixo=e)
    est = dict(placa="C_praca", cam=cam(Pc, lambda s: V((-1.4 + AE.vel(LI, "caminhada") * s, -4.0, 1.2)), tl, d, 1.6, 1.7, atraso=0.2), atores=[ator(a, tl), ator(b, tl)], hora="tarde")
    return fx(est, lambda cv, X: G9.coracoes(cv, *X.cabeca(0, 0.0, -1.0), tl, k_(tl, 0.4, 0.3)))


def N05c(tl, d):   # "e aproveitavam os momentos de acordo com as possibilidades daquele mundo.": a banda no coreto; as pessoas paradas ouvindo
    Pc = placa("C_praca")
    a = fica(SE, Pc, (-1.4, -5.2, PRACA_Z), "tres_quartos", 1, "sereno", [(0.0, g_neutro(SE))]); b = fica(OP, Pc, (1.3, -5.4, PRACA_Z), "tres_quartos", -1, "sorriso", [(0.0, g_neutro(OP))])
    est = dict(placa="C_praca", cam=cam(Pc, (0.0, -2.0, 2.0), tl, d, 1.25, 1.45, curva=suave), atores=[ator(a, tl), ator(b, tl)], hora="tarde")
    return fx(est, lambda cv, X: G11.notas(cv, *X.tela((0.0, 0.0, 3.6)), 90, tl, 1.0, 6))


def N06(tl, d):   # "Não significa que a vida fosse melhor. Nem que fosse pior em todos os aspectos.": a balança 1926 × 2026 oscilando até o equilíbrio
    tm, tp = wl("N06", "melhor"), wl("N06", "pior"); tt = wl("N06", "aspectos")
    inc = 16 * k_(tl, tm - 0.2, 0.4) - 32 * k_(tl, tp - 0.2, 0.4) + 16 * k_(tl, tt - 0.1, 0.6)
    return dict(insert=lambda t: G11.insert_balanca(t, inc + 2 * math.sin(t * 3) * (1 - k_(tl, tt, 0.6)), 1.0, rot_e="1926", rot_d="2026"))


def N07(tl, d):   # "Significa que o mundo mudou de uma maneira gigantesca em apenas 100 anos.": a rua de 1926 vira a rua de hoje numa cortina; "100 ANOS"
    tg = wl("N07", "gigantesca"); f = suave(cl((tl - tg + 0.6) / 1.4))
    a = dict(placa="C_calcada", cam=cam(placa("C_calcada"), (-5.4, 17.0, 1.8), tl, d, 1.05, 1.15), hora="tarde")
    b = dict(placa="HOJE_rua", cam=cam(placa("HOJE_rua"), (-6.0, 17.9, 1.8), tl, d, 1.05, 1.15), hora="manha")
    return dict(split=[a, b], split_tipo="cortina", split_f=f, split_k=k_(tl, wl("N07", "100") - 0.2, 0.3))


# B15 — a máquina do tempo
def O01(tl, d):   # "E agora imagine uma última coisa.": a oficina escura, os relógios tiquetaqueando
    Pc = placa("O_oficina")
    est = dict(placa="O_oficina", cam=cam(Pc, lambda s: V((-1.4 + 0.25 * s, 2.6, 2.0)), tl, d, 1.15, 1.3), hora="oficina", artificial=0.8, cena_anima=True)
    return fx(est, lambda cv, X: GF.rotulo(cv, "TIC… TAC…", None, OW * 0.72, OH * 0.24, -1, k_(tl, 0.3, 0.3), 0xFFFFE6A0))


def O02a(tl, d):   # "Você finalmente encontra uma máquina do tempo": a máquina acende; o Dudu espantado (SUSTO)
    Pc = placa("O_maquina"); tm = wl("O02a", "máquina"); kb = k_(tl, tm - 0.3, 0.6)
    trj = fica(DU, Pc, (-0.15, -0.55, 0.0), "tres_quartos", 1, "curioso", [(0.0, g_neutro(DU)), (tm, g_abre(DU, 0.9))])
    trj.rosto(0.0, "curioso", (0.7, -0.2)).rosto(tm, "surpresa", (0.7, -0.3))
    est = dict(placa="O_maquina", cam=cam(Pc, (0.4, 0.2, 1.5), tl, d, 1.15, 1.4), atores=[ator(trj, tl)], hora="oficina", efeito=2.5 * kb, artificial=0.9,
               tremida=(tm, tm + 0.3), tremida_forca=0.3)
    return obj(est, lambda cv, X: G11.portal(cv, *X.tela((0.9, 0.62, 1.55)), 300 * kb + 1, tl, kb))


def O02b(tl, d):   # "e recebe a oportunidade de voltar para 2026.": o mostrador girando até 2026
    return dict(insert=lambda t: G11.insert_objeto(t, "mostrador", 1.0, f=cl((tl - 0.2) / max(0.5, wl("O02b", "2026") - 0.1))))


def O03(tl, d):   # "Mas, antes de entrar, alguém pergunta:": o relojoeiro sai da sombra
    Pc = placa("O_oficina"); e = eixo_x(Pc)
    rj = andar(RJ, Pc, (-2.35, 1.2, 0.0), 1, 0.0, 1.3, "sereno", eixo=e)
    parar(rj, 1.3, 0.3); virar(rj, 1.6, ["perfil", "tres_quartos"], 1)
    est = dict(placa="O_oficina", cam=cam(Pc, (-1.6, 1.2, 1.3), tl, d, 1.35, 1.5), atores=[ator(rj, tl, alfa=0.35 + 0.65 * k_(tl, 0.0, 0.8))], hora="oficina", artificial=0.9)
    return est


def O04a(tl, d):   # "'Se você pudesse escolher, gostaria de viver'": close do relojoeiro perguntando
    Pc = placa("O_oficina"); te = wl("O04a", "escolher")
    rj = fica(RJ, Pc, (-1.0, 1.2, 0.0), "tres_quartos", 1, "falando", [(0.0, g_fala(RJ, 0.8)), (te, g_dedo(RJ))])
    rj.rosto(0.0, "falando").rosto(te + 0.3, "sereno").rosto(te + 0.8, "falando")
    return dict(placa="O_oficina", cam=cam(Pc, (-1.0, 1.2, 1.5), tl, d, 2.2, 2.5), atores=[ator(rj, tl)], hora="oficina", artificial=0.9)


def O04b(tl, d):   # "'em 1926 ou continuar vivendo em 2026?'": tela dividida 1926 × 2026
    a = dict(placa="C_calcada", cam=cam(placa("C_calcada"), (-5.4, 17.0, 1.8), tl, d, 1.05, 1.12), hora="tarde")
    b = dict(placa="HOJE_rua", cam=cam(placa("HOJE_rua"), (-6.0, 17.9, 1.8), tl, d, 1.05, 1.12), hora="manha")
    return dict(split=[a, b], split_tipo="escolha", split_k=k_(tl, 0.0, 0.3), split_k2=k_(tl, wl("O04b", "2026") - 0.2, 0.3), split_k1=k_(tl, wl("O04b", "1926") - 0.2, 0.3))


def O05(tl, d):   # "Porque, depois de conhecer aquele Brasil, talvez você nunca mais olhasse para as coisas simples da sua vida da mesma maneira."
    Pc = placa("O_maquina")
    trj = fica(DU, Pc, (-0.15, -0.55, 0.0), "costas", 1, None, [(0.0, lambda v, t, tl_: pose(DU, v, t, braco_d=-8, braco_e=8))])
    virar(trj, 1.6, ["costas", "tres_quartos"], -1); trj.rosto(0.0, "emocionado", (-0.7, -0.2)).rosto(3.5, "sereno", (-0.6, -0.2))
    est = dict(placa="O_maquina", cam=cam(Pc, (0.1, -0.3, 1.5), tl, d, 1.3, 1.65, curva=suave), atores=[ator(trj, tl)], hora="oficina", efeito=2.5, artificial=0.8)
    return obj(est, lambda cv, X: G11.portal(cv, *X.tela((0.9, 0.62, 1.55)), 300, tl, 1.0))


# B16 — chamada final
def P01(tl, d):   # "E agora eu quero saber de você:": o Dudu vira para a câmera
    Pc = placa("O_maquina")
    trj = fica(DU, Pc, (-0.15, -0.55, 0.0), "tres_quartos", -1, "sereno", [(0.0, g_neutro(DU)), (0.9, g_aponta(DU, 0.8, 0.0))])
    virar(trj, 0.3, ["tres_quartos", "frente"], 1); trj.rosto(0.0, "sereno").rosto(0.6, "sorriso", (0.0, 0.0))
    est = dict(placa="O_maquina", cam=cam(Pc, (-0.15, -0.55, 1.4), tl, d, 1.7, 1.95), atores=[ator(trj, tl)], hora="oficina", efeito=2.5, artificial=0.8)
    return obj(est, lambda cv, X: G11.portal(cv, *X.tela((0.9, 0.62, 1.55)), 300, tl, 1.0))


def P02(tl, d):   # "Se pudesse passar uma semana no Brasil de 1926, você teria coragem?": a cartela da pergunta
    return dict(insert=lambda t: G11.cartela_pergunta(t, k_(tl, 0.0, 0.5)), sem_legenda=True)


def P03(tl, d):   # "Comenta aqui embaixo e segue o Modo Curioso…": o Dudu acena e entra no portal; o balão e o SEGUIR
    Pc = placa("O_maquina"); tc = wl("P03", "comenta"); tsg = wl("P03", "segue")
    trj = fica(DU, Pc, (-0.15, -0.55, 0.0), "frente", 1, "alegria", [(0.0, g_aceno(DU, 1.0)), (tsg + 0.6, g_neutro(DU))])
    virar(trj, tsg + 0.8, ["frente", "tres_quartos", "costas"], 1)
    alfa = 1.0 - k_(tl, tsg + 1.8, 1.2)
    st = ator(trj, tl, alfa=alfa)
    if tl > tsg + 1.1:
        st["pos"] = V(st["pos"], float) + V((0.45, 0.55, 0.0)) * cl((tl - tsg - 1.1) / 2.0)
    est = dict(placa="O_maquina", cam=cam(Pc, (0.3, 0.0, 1.45), tl, d, 1.35, 1.5), atores=[st], hora="oficina", efeito=2.5 + 2.0 * k_(tl, tsg + 1.8, 1.0), artificial=0.8)
    obj(est, lambda cv, X: G11.portal(cv, *X.tela((0.9, 0.62, 1.55)), 300 + 120 * k_(tl, tsg + 1.8, 1.0), tl, 1.0))
    return fx(est, lambda cv, X: G9.cta(cv, k_(tl, tc - 0.1, 0.4), tl))


def FIM(tl, d):
    return dict(insert=lambda t: G11.cartela_final(t, tl / 1.6), sem_legenda=True)


# ======================================================================= lista de planos
SUBS = {}
INSERTS = set("A03 A04 A06a A06c A06d B07b C03a C03b E02 E07 E08c E09 F01 F02b G04 G07 G10 G11 G14 G15 H02 H03b H03c H04 H05 H06 H07a H07b "
              "H07c H08 H10 H12 H13 H14b I03 I06 I08 I10 I11 J02 J04b J07 J08 J09 J12 K02 K05 K06 K07 L01b L02 L03 L04 L05a L05b L06 L07a "
              "L07b M05 M09 M10 M13 M14 N02 N06 N07 O02b O04b P02 FIM J06 L08".split())


def manter_atores(est, c, margem=0.1, z_min=None):
    """Subcorte (zoom + deslocamento): corrige o pan para que os atores visíveis (peito e cabeça) fiquem dentro da margem da tela."""
    atores = [st for st in est.get("atores") or [] if st.get("alfa", 1.0) > 0.3]
    if any(st.get("incl") for st in atores):      # deitado: o corpo é mais largo que o quadro; o enquadramento do plano já privilegia o rosto
        return c
    if not atores or not est.get("placa"):
        return c
    Pc = placa(est["placa"]); OWe, OHe = Pc.W * OW / (OW * 1.25), Pc.H * OH / (OH * 1.25); z = c.get("zoom", 1.0)
    los, his = [], []
    for st in atores:      # extensão do corpo na tela: eixo (peito e cabeça) ± 0,3 m
        pos = V(st["pos"], float); alt = AE.altura(st["P"])
        tl_ = lambda zf: AT.tela(Pc, c, ET.projetar(Pc, (pos[0], pos[1], pos[2] + alt * zf)), OWe, OHe)
        ppm = abs(tl_(1.0)[1] - tl_(0.0)[1]) / alt; meia = 0.3 * ppm
        xs = [tl_(zf)[0] for zf in (0.55, 0.9)]
        los.append(min(xs) - meia); his.append(max(xs) + meia)
    lo, hi = min(los), max(his); m = margem * OWe
    if hi - lo > OWe - 2 * m and z_min is not None and z > z_min + 1e-3:
        # não cabem (dois atores num subcorte apertado): abre o zoom até caberem, no mínimo o zoom do plano-pai
        c = dict(c); c["zoom"] = max(z_min, z * (OWe - 2 * m) / (hi - lo)); return manter_atores(est, c, margem)
    if hi - lo > OWe - 2 * m:
        dx = OWe / 2 - (lo + hi) / 2
    else:
        dx = (m - lo) if lo < m else ((OWe - m) - hi if hi > OWe - m else 0.0)
    if abs(dx) < 0.5:
        return c
    px, py = c.get("pan", (0.0, 0.0)); mx = max(0.0, (Pc.W - OWe / z) / 2 - 6)
    c = dict(c); c["pan"] = (max(-mx, min(mx, px - dx / z)), py); return c


def manter_cabecas(est, c, margem=0.045):
    """16:9: a tela é mais baixa que a do vertical; a cabeça de quem está em pé, visível e de corpo inteiro ou médio
    não sai pelo alto. Só desce o pan (contínuo, no máximo 22 % da altura, dentro da placa); closes ficam como estão."""
    if not est.get("placa"):
        return c
    atores = [st for st in est.get("atores") or [] if st.get("alfa", 1.0) > 0.3 and not st.get("incl")]
    if not atores:
        return c
    Pc = placa(est["placa"]); OWe, OHe = Pc.W * OW / (OW * 1.25), Pc.H * OH / (OH * 1.25)
    tops = []
    for st in atores:
        pos = V(st["pos"], float); alt = AE.altura(st["P"]) * 1.04
        xb, yb = AT.tela(Pc, c, ET.projetar(Pc, (pos[0], pos[1], pos[2] + alt * 0.5)), OWe, OHe)
        yp = AT.tela(Pc, c, ET.projetar(Pc, tuple(pos)), OWe, OHe)[1]
        yt = AT.tela(Pc, c, ET.projetar(Pc, (pos[0], pos[1], pos[2] + alt)), OWe, OHe)[1]
        if -0.05 * OWe < xb < 1.05 * OWe and yb < OHe and (yp - yt) < 1.6 * OHe:     # na tela e não é close
            tops.append(yt)
    if not tops or min(tops) >= margem * OHe:
        return c
    z = c.get("zoom", 1.0); px, py = c.get("pan", (0.0, 0.0)); my = max(0.0, (Pc.H - OHe / z) / 2 - 6)
    desce = min(margem * OHe - min(tops), 0.22 * OHe)
    c = dict(c); c["pan"] = (px, max(-my, min(my, py - desce / z))); return c


def corte(pai_id, pai_fn, filho_id, fator, desloc=(0.0, 0.0), zins=None):
    SUBS[filho_id] = pai_id

    def f(tl, d):
        off = INI[filho_id] - INI[pai_id]; gi, gf = grupo(filho_id); est = pai_fn(tl + off, gf - gi)
        if est.get("cam"):
            c = dict(est["cam"]); c["zoom"] = c["zoom"] * fator; px, py = c.get("pan", (0.0, 0.0)); c["pan"] = (px + desloc[0], py + desloc[1])
            est["cam"] = manter_atores(est, c, z_min=est["cam"]["zoom"])
        if zins is not None and est.get("insert"):
            est["zoom_insert"] = zins
        return est
    return f


def _c(pal, t_aprox, ant=0.08):
    cands = [p["ini"] for p in PAL if _limpa(p["w"]) == pal.lower()]
    return round(min(cands, key=lambda x: abs(x - t_aprox)) - ant, 3)


_TAB = """A01 0 0 - | A02 imagine 3.90 c | A03 voltou 5.88 f | A04 mas 8.07 c | A05 você 9.59 f | A06a não 13.43 x | A06b não 15.13 c | A06c não 16.66 c |
A06d e 18.83 c | A07a e 21.58 x | A07b não 23.67 c | A07c e 24.70 c | A08a mas 29.27 x | A08b porque 30.21 c | B01 você 34.43 f | B02 mas 37.78 c |
B03a o 39.41 c | B03b o 40.67 c | B03c e 41.78 c | B04 você 44.85 x | B05 mas 47.57 c | B06 na 48.87 c | B07a você 51.08 c | B07b uma 53.06 c |
C01 ao 55.68 x | C02 que 58.04 c | C03a não 60.44 x | C03b motos 63.24 c | C03c ou 64.50 c | C04a em 67.27 x | C04b carroças 71.98 c | C04c e 73.77 c |
D01 nas 77.31 f | D02 ruas 80.81 c | D03 casas 82.74 c | D04 e 83.90 c | D05 e 89.96 x | D06 você 94.09 c | E01 você 95.70 x | E02 se 97.80 c |
E03a encontrará 101.92 c | E03b lojas 104.74 c | E03c e 106.01 c | E04 os 108.68 c | E05 as 114.65 c | E06 mas 121.46 x | E07 a 123.60 c |
E08a enquanto 125.46 c | E08b outras 128.82 c | E08c e 133.12 c | E09 e 135.39 x | E10 a 139.17 c | F01 o 142.74 f | F02a grande 145.94 c |
F02b especialmente 148.92 c | F03a e 152.00 x | F03b provavelmente 155.18 c | G01 depois 158.75 f | G02 você 162.22 c | G03 e 164.37 c |
G04 nada 166.14 x | G05 você 170.93 c | G06 o 175.22 c | G07 dependendo 182.37 c | G08 mas 189.91 x | G09 a 191.88 c | G10 geladeiras 194.70 c |
G11 muitos 199.87 c | G12 e 207.02 x | G13 boa 209.30 c | G14 você 210.26 c | G15 aliás 214.67 c | H01 agora 220.88 f | H02 mas 222.90 c |
H03a em 225.76 c | H03b por 231.32 c | H03c e 232.04 c | H04 o 235.26 c | H05 se 240.27 c | H06 não 244.76 c | H07a era 246.54 x | H07b entregar 247.70 c |
H07c e 249.33 c | H08 imagine 250.46 x | H09 e 255.31 c | H10 sem 258.36 c | H11 mas 265.63 x | H12 as 268.14 c | H13 você 270.52 c | H14a os 275.96 c |
H14b e 277.27 c | I01 agora 282.32 f | I02 você 284.92 c | I03 mas 286.95 x | I04 a 293.21 c | I05a o 296.04 c | I05b e 299.46 c | I05c fábricas 301.03 c |
I05d oficinas 301.87 c | I05e e 302.48 c | I06 nas 305.85 c | I07 mas 310.81 x | I08 jornadas 314.05 c | I09 e 320.35 x | I10 a 321.65 c | I11 ela 326.10 c |
I12a ou 329.73 x | I12b talvez 333.62 c | J01 depois 338.86 f | J02 mas 343.39 x | J03 então 347.95 c | J04a muita 350.17 c | J04b participava 353.74 c |
J04c e 356.10 c | J05 o 356.92 x | J06 os 360.29 c | J07 imagine 367.31 c | J08 a 374.04 c | J09 o 377.28 c | J10 e 381.46 x | J11 mas 385.94 c |
J12 a 390.56 c | K01 agora 395.76 f | K02 uma 398.63 c | K03 a 405.93 c | K04 os 412.76 c | K05 a 419.41 c | K06 vacinas 428.30 c | K07 em 433.93 c |
K08 e 442.54 x | K09 algumas 447.74 c | K10 mas 450.30 c | L01a enquanto 452.90 f | L01b governado 456.40 c | L02 o 459.66 c | L03 o 463.43 c |
L04 a 469.83 c | L05a o 472.87 x | L05b e 477.92 c | L06 o 482.94 c | L07a a 487.59 c | L07b mas 492.10 c | L08 e 498.91 x | L09 seria 507.78 c |
M01 agora 512.95 f | M02 você 516.15 c | M03 quer 517.59 c | M04 mas 523.44 c | M05 o 526.32 x | M06 em 532.58 c | M07 em 538.39 c | M08 não 542.01 x |
M09 não 545.09 c | M10 não 547.96 c | M11 e 550.82 c | M12 mas 553.96 x | M13 você 557.16 c | M14 sem 564.31 c | N01 depois 571.58 f | N02 sente 577.14 c |
N03 mas 586.48 x | N04 as 588.67 c | N05a conversavam 592.40 c | N05b construíam 594.84 c | N05c e 595.94 c | N06 não 600.02 x | N07 significa 606.06 c |
O01 e 611.06 f | O02a você 613.47 c | O02b e 615.86 c | O03 mas 619.43 x | O04a se 621.83 c | O04b em 624.34 c | O05 porque 629.00 x | P01 e 635.32 f |
P02 se 637.24 c | P03 comenta 642.48 x"""
ENTRADA = {"c": "corte", "x": "chicote", "f": "flash", "-": None}
FN = {"G11": G11_}
ANT = {"H06": 0.3}         # "E não era só mandar": o alinhamento espremeu "ser a solução. E" (conferido pela energia da voz)


def _planos():
    L = []
    for item in _TAB.replace("\n", " ").split("|"):
        pid, w, ta, ent = item.split()
        ini = 0.0 if w == "0" else _c(w, float(ta), ANT.get(pid, 0.08))
        L.append((pid, ini, FN.get(pid) or globals()[pid], ENTRADA[ent]))
    L.append(("FIM", round(FIM_VOZ + 0.15, 3), FIM, "flash"))
    L.sort(key=lambda e: e[1])
    # Subcortes de câmera (mesma ação, outro enquadramento) na palavra do meio dos planos de cena com mais de 3,2 s
    SUB = [("E04", "paletós", 110.99, 1.25), ("E05", "vestidos", 119.0, 0.86), ("D04", "tarefas", 86.62, 1.25), ("K03", "mas", 409.74, 1.2),
           ("K04", "disponíveis", 415.84, 1.25), ("M03", "amigos", 521.12, 0.88), ("N01", "você", 574.83, 1.25), ("O05", "nunca", 631.80, 1.3),
           ("G06", "farinha", 177.22, 1.15), ("G05", "comerciante", 173.08, 1.3), ("D05", "você", 91.68, 1.2), ("D01", "paisagem", 78.76, 1.2),
           ("A01", "anos", 1.50, 1.2), ("F02a", "agricultura", 147.94, 1.25), ("I12a", "trabalhando", 332.06, 1.25),
           ("I12b", "mundo", 335.72, 1.2), ("J01", "finalmente", 341.38, 1.25), ("J05", "nacional", 358.80, 1.2), ("J10", "aproveitar", 383.78, 1.25),
           ("J11", "opções", 388.38, 1.25), ("K08", "nem", 445.14, 1.2), ("L09", "oportunidades", 510.36, 0.9), ("M06", "serviços", 536.48, 1.2),
           ("M11", "informação", 552.72, 1.25), ("N05c", "possibilidades", 598.36, 1.2), ("H03a", "pessoalmente", 230.24, 1.25), ("E08a", "luxuosas", 127.52, 1.2),
           ("C04a", "circulando", 70.26, 1.15), ("C04c", "novidade", 75.44, 1.2), ("F03b", "pesado", 156.76, 1.2), ("G09", "difícil", 193.84, 1.2), ("I04", "diferente", 295.02, 1.2),
           ("I07", "difíceis", 313.22, 1.25), ("K01", "doente", 397.80, 1.2), ("M07", "limitada", 541.08, 1.2),
           ("M12", "dificuldade", 555.42, 1.2), ("N04", "felicidade", 591.30, 1.2), ("O03", "alguém", 620.86, 1.2),
           ("A07c", "mundo", 27.12, 0.85), ("B01", "quarto", 36.74, 1.2), ("J04a", "amigos", 352.86, 1.2),
           ("H09", "dias", 257.26, 1.2), ("P03", "segue", 643.84, 1.15)]
    fns = {pid: fn for pid, _, fn, _ in L}; conta = {}
    for pai, w, ta, fat in SUB:
        conta[pai] = conta.get(pai, 0) + 1; fid = pai + "s" + str(conta[pai])
        L.append((fid, _c(w, ta), corte(pai, fns[pai], fid, fat), "corte"))
    L.sort(key=lambda e: e[1])
    # Subcortes automáticos: todo trecho de CENA com mais de 3,2 s ganha um corte de câmera na palavra mais perto do meio
    # (pelo menos 1,1 s de cada lado); enquadramento alterna aproximação e lado (a ação continua a mesma)
    fim_total = FIM_VOZ + 0.15
    for _ in range(4):
        novos = []
        for i, (pid, ini, fn, ent) in enumerate(L):
            raiz = SUBS.get(pid, pid) if pid in SUBS else pid
            raiz = pid.split("s")[0] if pid not in fns else pid
            if raiz in ("FIM", "E07", "J12", "N07", "O04b"):    # telas divididas e cartela final: sem subcorte
                continue
            ins = raiz in INSERTS
            fim = L[i + 1][1] if i + 1 < len(L) else fim_total
            if fim - ini <= 3.2:
                continue
            meio = (ini + fim) / 2
            cands = [w["ini"] - 0.08 for w in PAL if ini + 1.1 <= w["ini"] - 0.08 <= fim - 1.1]
            if not cands:
                continue
            tc = round(min(cands, key=lambda x: abs(x - meio)), 3)
            conta[raiz] = conta.get(raiz, 0) + 1; n_ = conta[raiz]; fid = raiz + "s" + str(n_)
            fat = (1.22, 1.38, 1.15, 1.3)[(n_ - 1) % 4]; dx = (45.0, -45.0, 0.0, 30.0)[(n_ - 1) % 4]
            if ins:     # inserto: aproxima 1,1× (ímpar) e volta ao quadro aberto (par)
                novos.append((fid, tc, corte(raiz, fns[raiz], fid, 1.0, (0.0, 0.0), 1.1 if n_ % 2 else 1.0), "corte"))
            else:
                novos.append((fid, tc, corte(raiz, fns[raiz], fid, fat, (dx, 0.0)), "corte"))
        if not novos:
            break
        L.extend(novos); L.sort(key=lambda e: e[1])
    for pai in conta:   # o plano-pai enxerga a duração do grupo inteiro (as batidas foram escritas para ela)
        i = next(k for k, e in enumerate(L) if e[0] == pai); pid, ini, fn, ent = L[i]
        L[i] = (pid, ini, (lambda fn, pid: lambda tl, d: fn(tl, grupo(pid)[1] - grupo(pid)[0]))(fn, pid), ent)
    out = []
    for i, (pid, ini, fn, ent) in enumerate(L):
        fim = L[i + 1][1] if i + 1 < len(L) else FIM_VOZ + 0.15 + FIM_CARTELA
        out.append((pid, ini, fim, fn, ent))
    return out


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


PLANOS = _planos(); INI = {p[0]: p[1] for p in PLANOS}; DUR = PLANOS[-1][2]

# palavra-chave → plano em que a ação aparece (o QA confere pelos tempos das palavras)
MAPA = [("voltasse", "A01", "o Dudu de hoje na rua"), ("acordar", "A02", "o Dudu dormindo; o celular vibra"), ("tempo", "A03", "o calendário 2026 → 1926 no túnel"),
        ("viagem", "A04", "a silhueta cai no túnel"), ("1926", "A05", "a capital de 1926 e o carimbo"), ("internet", "A06a", "rede sem fio riscada"),
        ("celular", "A06b", "ergue o celular: sem sinal"), ("televisão", "A06c", "TV riscada"), ("comida", "A06d", "entrega riscada"),
        ("dinheiro", "A07a", "bolsos vazios; moedas riscadas"), ("ninguém", "A07b", "passam sem olhar"), ("sobreviver", "A07c", "pequeno no meio da rua"),
        ("calma", "A08a", "respira fundo"), ("surpreendente", "A08b", "o bonde chega; ele sorri"), ("olhos", "B01", "abre os olhos"),
        ("errada", "B02", "senta na cama, desconfiado"), ("colchão", "B03a", "a mão aperta o colchão de palha"), ("simples", "B03b", "o quarto simples"),
        ("janela", "B03c", "a janela aberta e o feixe de sol"), ("parede", "B04", "olha a parede; contorno do celular"), ("lá", "B05", "só a lamparina no criado"),
        ("levanta", "B07a", "levanta e anda"), ("1926", "B07b", "a folhinha 1926", 2), ("rua", "C01", "sai pela porta"), ("silêncio", "C02", "a rua calma"),
        ("carros", "C03a", "carro riscado"), ("motos", "C03b", "moto riscada"), ("telas", "C03c", "pessoas de cabeça erguida se cumprimentam"),
        ("bondes", "C04a", "o bonde passa"), ("carroças", "C04b", "a carroça atravessa"), ("automóveis", "C04c", "o automóvel antigo passa"),
        ("menores", "D01", "a cidade pequena"), ("animais", "D02", "galinhas e carroça"), ("casas", "D03", "casa de pau a pique"), ("tecnologia", "D04", "o lavrador com o balde"),
        ("século", "D05", "o Dudu para no meio da rua"), ("mundo", "D06", "a câmera sobe"), ("caminhar", "E01", "anda pela calçada"),
        ("paulo", "E02", "alfinete em São Paulo"), ("janeiro", "E02", "alfinete no Rio"), ("construções", "E03a", "os casarões"), ("cafés", "E03b", "senhores no café"),
        ("vestidas", "E03c", "olha a própria camiseta"), ("chapéus", "E04", "o senhor de palheta"), ("paletós", "E04s1", "o paletó"), ("vestidos", "E05s1", "senhora e moça de cloche"),
        ("desigual", "E07", "palacete × casebre"), ("luxuosas", "E08a", "casal rico no portão"), ("precárias", "E08b", "o casebre"), ("básicos", "E08c", "torneira seca e lampião"),
        ("filmes", "E09", "o filme antigo que se rasga"), ("dura", "E10", "o lavrador com a enxada"), ("rural", "F01", "o mapa rural"),
        ("agricultura", "F02a", "lavradores colhendo café"), ("café", "F02b", "o galho de café e as sacas"), ("pobre", "F03a", "a família na porta do casebre"),
        ("estômago", "G01", "a mão na barriga"), ("venda", "G03", "a fachada SECOS E MOLHADOS"), ("aplicativo", "G04", "celular riscado"),
        ("aproximação", "G04", "pagamento por aproximação riscado"), ("comerciante", "G05s1", "o Seu Bento cumprimenta"), ("arroz", "G06", "o saco de arroz acende"),
        ("feijão", "G06", "o saco de feijão"), ("milho", "G06s1", "o saco de milho"), ("ovos", "G07", "os ovos"), ("detalhe", "G08", "o dedo levantado"),
        ("conservação", "G09", "a carne-seca pendurada"), ("geladeiras", "G10", "geladeira riscada"), ("gelada", "G12", "balão com a lata gelada"),
        ("sorte", "G13", "o Seu Bento ri"), ("refrigerante", "G14", "lata riscada"), ("cozinha", "G15", "a cozinha de hoje riscada"),
        ("whatsapp", "H02", "celular sem conexão"), ("pessoalmente", "H03as1", "os senhores conversam"), ("cartas", "H03b", "o envelope"),
        ("telefone", "H03c", "o telefone de manivela"), ("carta", "H05", "o envelope viaja no mapa"), ("escrever", "H07a", "a pena escrevendo"),
        ("postais", "H07b", "a caixa de correio"), ("esperar", "H07c", "a folhinha virando"), ("amor", "H08", "a carta de amor"), ("dias", "H09s1", "a Lia lê a carta"),
        ("online", "H10", "o celular: online e sem resposta"), ("real", "H12", "AO VIVO riscado"), ("região", "H13", "regiões apagadas"), ("jornais", "H14a", "o jornaleiro"),
        ("rádio", "H14b", "o rádio de madeira"), ("emprego", "I02", "o portão da fábrica PRECISA-SE"), ("videochamada", "I03", "videochamada riscada"),
        ("lavouras", "I05b", "o lavrador"), ("fábricas", "I05c", "as máquinas"), ("oficinas", "I05d", "a oficina"), ("milhões", "I05e", "a multidão"),
        ("industrialização", "I06", "as chaminés crescendo no mapa"), ("difíceis", "I07s1", "o operário exausto"), ("jornadas", "I08", "o relógio de ponto"),
        ("clt", "I10", "a CLT em contorno pontilhado"), ("1943", "I11", "a linha do tempo 1943"), ("reclamasse", "I12a", "o Dudu reclama"),
        ("trabalhistas", "I12bs1", "o capataz aponta o portão", 2), ("descansar", "J01s1", "senta no banco"), ("netflix", "J02", "streaming riscado"),
        ("videogame", "J02", "controle riscado"), ("praças", "J04a", "gente passeando na praça"), ("festas", "J04b", "as bandeirinhas"),
        ("cinemas", "J04c", "a fachada do cinema"), ("futebol", "J05", "o jogo no campinho"), ("mudos", "J06", "a tela em preto e branco"),
        ("diálogos", "J07", "a cartela de diálogo"), ("música", "J08", "o gramofone"), ("transformar", "J09", "as ondas do rádio"),
        ("dinheiro", "J10", "o ingresso e as moedas", 2), ("pobre", "J11", "o operário de fora", 2), ("onde", "J12", "capital × cidade pequena"),
        ("doente", "K01s1", "deitado, compressa na testa"), ("infecção", "K02", "as bactérias"), ("medicina", "K03", "o doutor ausculta"),
        ("antibióticos", "K04", "a cápsula pontilhada"), ("1928", "K05", "a linha do tempo 1928"), ("vacinas", "K06", "o mapa dos postos"),
        ("higiene", "K07", "os serviços longe"), ("antigamente", "K08s1", "pensativo na janela"), ("tranquilas", "K09", "a praça calma"),
        ("risco", "K10", "escurece; vinheta"), ("bernardes", "L01b", "o jornal com a manchete"), ("instabilidade", "L02", "as manchetes tremendo"),
        ("sítio", "L03", "ESTADO DE SÍTIO"), ("república", "L04", "a linha 1889–1930"), ("mulheres", "L05a", "a mulher barrada na urna"),
        ("excluída", "L05b", "a fila em cinza"), ("raciais", "L06", "a balança desequilibrada"), ("1888", "L07a", "a corrente que se parte"),
        ("barreiras", "L07b", "o caminho com barreiras"), ("roupas", "L08", "pessoas de 1926 passando"), ("carros", "L08", "o automóvel", 2),
        ("históricas", "L08", "os casarões do alto"), ("sociedade", "L09", "a cidade ao entardecer"), ("casa", "M01", "volta pela rua dos lampiões", 3),
        ("cansado", "M02", "senta na cama, exausto"), ("banho", "M03", "balão do chuveiro"), ("vídeo", "M03", "balão do vídeo"), ("comer", "M03s1", "balão da comida", 2),
        ("funciona", "M04", "os balões estouram"), ("saneamento", "M05", "os serviços por região"), ("iluminação", "M06", "os lampiões acendem"),
        ("limitada", "M07s1", "só lamparinas"), ("ar-condicionado", "M08", "o ar-condicionado riscado"), ("gps", "M09", "o alfinete riscado"),
        ("google", "M10", "a busca riscada"), ("informação", "M11s1", "o senhor aponta o caminho"), ("estímulos", "M13", "a tempestade de notificações"),
        ("notificações", "M14", "o cartão SEM NOTIFICAÇÕES"), ("falta", "N01", "na janela à noite"), ("família", "N02", "o retrato da família"),
        ("felicidade", "N04s1", "a Lia e a moça rindo"), ("amigos", "N05a", "os senhores se cumprimentam", 3), ("famílias", "N05b", "o casal passeando"),
        ("melhor", "N06", "a balança pende"), ("gigantesca", "N07", "a cortina 1926 → hoje"), ("máquina", "O02a", "a máquina acende"),
        ("2026", "O02b", "o mostrador em 2026"), ("pergunta", "O03", "o relojoeiro sai da sombra"), ("escolher", "O04a", "o relojoeiro pergunta"),
        ("continuar", "O04b", "a tela dividida 1926 × 2026"), ("simples", "O05s1", "o Dudu na luz do portal", 5), ("coragem", "P02", "a cartela da pergunta"),
        ("comenta", "P03", "o balão e o SEGUIR")]


# ======================================================================= legendas
DESTAQUES = {"100", "ANOS", "BRASIL", "1926", "INTERNET", "CELULAR", "TELEVISÃO", "APLICATIVOS", "COMIDA", "DINHEIRO", "NINGUÉM", "SOBREVIVER", "CALMA",
             "SURPREENDENTE", "COLCHÃO", "SIMPLES", "JANELA", "SILÊNCIO", "CARROS", "MOTOS", "TELAS", "BONDES", "CARROÇAS", "AUTOMÓVEIS", "NOVIDADE",
             "TERRA", "MUNDO", "CAPITAL", "CHAPÉUS", "PALETÓS", "VESTIDOS", "SAIAS", "DESIGUAL", "LUXUOSAS", "PRECÁRIAS", "DURA", "RURAL", "CAFÉ",
             "VENDA", "ARROZ", "FEIJÃO", "FARINHA", "MILHO", "GELADEIRAS", "GELADA", "SORTE!", "REFRIGERANTE", "WHATSAPP", "CARTAS", "TELEFONE",
             "ESPERAR", "AMOR", "ONLINE", "NOTÍCIAS", "JORNAIS", "RÁDIO", "EMPREGO", "INTERNET", "FÁBRICAS", "CLT", "1943", "DIREITOS", "NETFLIX",
             "YOUTUBE", "TIKTOK", "VIDEOGAME", "FUTEBOL", "CINEMAS", "MUDOS", "MÚSICA", "POBRE", "DOENTE", "INFECÇÃO", "ANTIBIÓTICOS", "PENICILINA",
             "1928", "VACINAS", "RISCO", "BERNARDES", "SÍTIO", "VOTO", "MULHERES", "ESCRAVIDÃO", "1888", "BARREIRAS", "CANSADO", "GPS", "GOOGLE",
             "NOTIFICAÇÕES", "FALTA", "FELICIDADE", "MELHOR", "PIOR", "GIGANTESCA", "MÁQUINA", "2026", "CORAGEM", "COMENTA", "CURIOSO"}


def legendas():
    det = json.loads((NARR / "palavras_final_detalhe.json").read_text()); texto = (NARR / "texto.txt").read_text()
    blocos, cur = [], []
    for k, (p, dd) in enumerate(zip(PAL, det)):
        pont = texto[dd["c1"]:dd["c1"] + 2]; cur.append((p, pont))
        prox = PAL[k + 1] if k + 1 < len(PAL) else None
        quebra = bool(re.match(r'\s*["\']?[.?!…,:]', pont)) or (prox is not None and prox["ini"] - p["fim"] >= 0.25)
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


# Olho branco arregalado ("surpresa", "medo") SÓ em susto ou espanto (diretor, 03/12/2026); o QA reprova fora destes planos
SUSTO = {"O02a": "a máquina do tempo acende diante dele (o espanto da descoberta)"}
SUSTO.update({k + "s1": v for k, v in list(SUSTO.items())})
MOV = {}


def _pos_estado(est, tl, d):
    for st in est.get("atores", []):     # nenhum braço cruzando: a mão que passa do meio do corpo volta para o próprio lado
        if not st.get("incl"):
            st["pose"] = AN.corrigir_cruzamento(st["P"], st["pose"], st["vista"])
    if est.get("cam"):
        est["cam"] = dict(est["cam"], zoom=est["cam"]["zoom"] * (1 + 0.03 * tl / d))
        if H16:
            est["cam"] = manter_cabecas(est, est["cam"])
    return est


def estado(n):
    t = n / FPS; pid, ini, fim, fn, ent = plano_em(t); tl = t - ini
    est = fn(tl, fim - ini); est.update(id=pid, tl=tl, entrada=ent, t=t, dur=fim - ini)
    est["atores"] = [a for a in est.get("atores", []) if a is not None]
    _pos_estado(est, tl, fim - ini)
    for sub in est.get("split", []):
        _pos_estado(sub, tl, fim - ini)
    return est


WB_RUA = np.array([1.09, 1.01, 0.80], np.float32); WB_INT = np.array([1.04, 1.0, 0.92], np.float32)


def render_cena(est, n, t, tl):
    Pc = placa(est["placa"]); camr = est["cam"]
    pesos, grade = luz(est, Pc, t)
    des, perto, atores = cena_canvas(Pc, est, t)
    kw = dict(pesos=pesos, grade=grade, semente_grao=n, saida=(OW, OH))
    rosto_y = None
    if perto is not None or est.get("objs") or est.get("objs_frente"):
        kw.update(personagem=des, profundidade_personagem=(perto * est.get("prof_fator", 1.0) if perto is not None else est.get("prof_objs", 0.05)))
    if perto is not None:
        st0 = min(atores, key=lambda r: r[1][2])[0]
        kw["tom_personagem"] = X1.fazer_tom({"pe_mundo": list(map(float, st0["pos"])), "altura_m": AE.altura(st0["P"])})
        _, rosto_y, _ = cabeca_tela(Pc, camr, st0)
    img = np.ascontiguousarray(AT.compor(Pc, camr, **kw))
    if est["placa"] not in MODERNAS:      # balanço de branco "de época": quente nas ruas, mais leve nos interiores e à noite
        wb = WB_RUA if est.get("hora") in ("manha", "tarde") else WB_INT
        img = np.clip(img.astype(np.float32) * wb, 0, 255).astype(np.uint8)
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.drawImage(GF.skimg(img), 0, 0)
    sombras(cv, Pc, camr, est)
    extras(cv, Pc, camr, est, tl, t)
    return GF.snap(s), rosto_y


def render_split(est, n, t, tl):
    """Tela dividida (metade de cima × metade de baixo), ou a cortina que troca uma cena pela outra (split_tipo='cortina')."""
    a, _ = render_cena(est["split"][0], n, t, tl); b, _ = render_cena(est["split"][1], n, t, tl)
    tipo = est.get("split_tipo")
    if tipo == "cortina":
        f = est.get("split_f", 0.0); xc = int(OW * (1 - f))
        img = a.copy(); img[:, xc:] = b[:, xc:]
        s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.drawImage(GF.skimg(img), 0, 0)
        if 0 < f < 1:
            cv.drawRect(skia.Rect.MakeXYWH(xc - 6, 0, 12, OH), G8.pt(0xFFFFFFFF)); cv.drawRect(skia.Rect.MakeXYWH(xc - 40, 0, 80, OH), G8.pt(0xFFFFF1C2, 0.25, MaskFilter=G11._blur(30)))
        G11.titulo(cv, "100 ANOS", est.get("split_k", 0.0), 0.2, 170, GF.AMARELO)
        G11.carimbo(cv, OW * 0.25, OH * 0.34, "1926", 90, cl(1 - f * 2) if f < 0.5 else 0.0, 0xFF8A5A2A)
        G11.carimbo(cv, OW * 0.75, OH * 0.34, "HOJE", 90, cl(f * 2 - 1), 0xFF3FA7F0)
        return GF.snap(s)
    if H16:
        return _split_lados(a, b, est, tipo)
    h = OH // 2; y0 = OH // 4
    img = np.concatenate([a[y0:y0 + h], b[y0:y0 + h]], axis=0)
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.drawImage(GF.skimg(img), 0, 0)
    cv.drawRect(skia.Rect.MakeXYWH(0, h - 5, OW, 10), G8.pt(0xFFFFFFFF))
    k = est.get("split_k", 0.0)
    if tipo == "desigual":
        G11.carimbo(cv, OW * 0.27, h * 0.22, "LUXO", 90, k, 0xFFD9A84A, -6); G11.carimbo(cv, OW * 0.73, h * 1.22, "PRECÁRIO", 90, k, 0xFF8A5A2A, 6)
        G11.balanca_desenho(cv, OW * 0.86, h - 10, 150 * GF.pop(k), 14 * k) if k > 0 else None
    elif tipo == "moedas":
        G11.carimbo(cv, OW * 0.27, h * 0.2, "CAPITAL", 80, k, 0xFFD9A84A, -6); G11.carimbo(cv, OW * 0.72, h * 1.2, "CIDADE PEQUENA", 70, k, 0xFF8A5A2A, 6)
        for i in range(int(8 * k)):
            cv.drawOval(skia.Rect.MakeXYWH(OW * 0.8 - 60, h - 30 - i * 16, 120, 34), G8.pt(G11.LATAO)); cv.drawOval(skia.Rect.MakeXYWH(OW * 0.8 - 60, h - 30 - i * 16, 120, 34), GF.borda(0xFF8A6A1A, 3))
    elif tipo == "escolha":
        G11.carimbo(cv, OW / 2, h * 0.5, "1926", 150, est.get("split_k1", k), 0xFF8A5A2A, -6); G11.carimbo(cv, OW / 2, h * 1.5, "2026", 150, est.get("split_k2", 0.0), 0xFF3FA7F0, 6)
        cv.drawCircle(OW / 2, h, 90 * GF.pop(k), G8.pt(GF.AMARELO)); GF.centro(cv, "?", OW / 2, h + 45, 140 * GF.pop(k), GF.ESCURO)
    return GF.snap(s)


def _split_lados(a, b, est, tipo):
    """16:9: tela dividida lado a lado (esquerda × direita), cada metade é o meio da sua cena."""
    w = OW // 2; x0 = OW // 4
    img = np.concatenate([a[:, x0:x0 + w], b[:, x0:x0 + w]], axis=1)
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.drawImage(GF.skimg(img), 0, 0)
    cv.drawRect(skia.Rect.MakeXYWH(w - 5, 0, 10, OH), G8.pt(0xFFFFFFFF))
    k = est.get("split_k", 0.0)
    if tipo == "desigual":
        G11.carimbo(cv, w * 0.5, OH * 0.2, "LUXO", 80, k, 0xFFD9A84A, -6); G11.carimbo(cv, w * 1.5, OH * 0.2, "PRECÁRIO", 80, k, 0xFF8A5A2A, 6)
        G11.balanca_desenho(cv, w, OH * 0.86, 130 * GF.pop(k), 14 * k) if k > 0 else None
    elif tipo == "moedas":
        G11.carimbo(cv, w * 0.5, OH * 0.2, "CAPITAL", 72, k, 0xFFD9A84A, -6); G11.carimbo(cv, w * 1.5, OH * 0.2, "CIDADE PEQUENA", 62, k, 0xFF8A5A2A, 6)
        for i in range(int(8 * k)):
            cv.drawOval(skia.Rect.MakeXYWH(w * 0.5 - 55, OH * 0.9 - i * 15, 110, 31), G8.pt(G11.LATAO)); cv.drawOval(skia.Rect.MakeXYWH(w * 0.5 - 55, OH * 0.9 - i * 15, 110, 31), GF.borda(0xFF8A6A1A, 3))
    elif tipo == "escolha":
        G11.carimbo(cv, w * 0.5, OH * 0.22, "1926", 130, est.get("split_k1", k), 0xFF8A5A2A, -6); G11.carimbo(cv, w * 1.5, OH * 0.22, "2026", 130, est.get("split_k2", 0.0), 0xFF3FA7F0, 6)
        cv.drawCircle(w, OH / 2, 80 * GF.pop(k), G8.pt(GF.AMARELO)); GF.centro(cv, "?", w, OH / 2 + 40, 125 * GF.pop(k), GF.ESCURO)
    return GF.snap(s)


def _insert(est, t):
    if not H16:
        return est["insert"](t)
    tela_fmt(*(VIRT_ALTO if re.sub(r"s\d+$", "", est["id"]) in ALTO16 else VIRT))   # o inserto desenha na tela virtual larga (fundo de ponta a ponta)
    try:
        img = est["insert"](t)
    finally:
        tela_fmt(1920, 1080)
    return cv2.resize(np.ascontiguousarray(img), (OW, OH), interpolation=cv2.INTER_AREA)


def quadro(n):
    est = estado(n); tl, t = est["tl"], est["t"]; rosto_y = None
    if est.get("insert"):
        img = _insert(est, t)
        z = est.get("zoom_insert")
        if z and abs(z - 1.0) > 1e-3:     # subcorte do inserto: aproximação centrada um pouco acima do meio (o título continua no quadro)
            Mz = np.float32([[z, 0, OW / 2 * (1 - z)], [0, z, OH * 0.22 * (1 - z)]])
            img = cv2.warpAffine(np.ascontiguousarray(img), Mz, (OW, OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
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
        LEG.desenhar(cv, t, rosto_y, fixo=est.get("leg_fixo") or (0.9 if H16 and est.get("insert") else None))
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
    sd = SAIDA_DIR; sd.mkdir(exist_ok=True); mapa = []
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
                lista.append(int(round((INI[x] + 0.5 * (plano_em(INI[x] + 0.01)[2] - INI[x])) * FPS)))
            elif ":" in x:                       # ID:segundos dentro do plano
                pid, s_ = x.split(":"); lista.append(int(round((INI[pid] + float(s_)) * FPS)))
            else:
                lista.append(int(x))
        for n in lista:
            cv2.imwrite(str(pasta / f"q{n:05d}_{plano_em(n / FPS)[0]}.jpg"), cv2.cvtColor(quadro(n), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
        return
    if "--seg" in a:
        segmento(int(a[a.index("--de") + 1]), int(a[a.index("--ate") + 1]), Path(a[a.index("--seg") + 1])); return
    simult = int(os.environ.get("TRABALHADORES", "3")); trab = int(os.environ.get("SEGMENTOS", "36"))
    tmp = CACHE_VID / "segmentos"; tmp.mkdir(parents=True, exist_ok=True)
    so = os.environ.get("SO_SEGMENTOS")          # refazer só alguns segmentos (lista "3,7,12")
    alvo = [int(x) for x in so.split(",")] if so else list(range(trab))
    for i in alvo:
        for f in tmp.glob(f"seg_{i}.mp4"):
            f.unlink()
        for f in tmp.glob(f"seg_{i}b.mp4"):
            f.unlink()
    cortes = [round(N * i / trab) for i in range(trab + 1)]
    fila = list(alvo); rodando = []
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
                    str(CACHE_VID / "video_sem_audio.mp4")], check=True)
    nq = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=nb_read_frames",
                             "-of", "csv=p=0", str(CACHE_VID / "video_sem_audio.mp4")], capture_output=True, text=True).stdout.strip() or 0)
    print("ok:", CACHE_VID / "video_sem_audio.mp4", nq, "quadros (esperado", N, ")")


if __name__ == "__main__":
    main()
