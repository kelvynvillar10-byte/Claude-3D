#!/usr/bin/env python3
"""Minissérie "E se Matheus pudesse ver o futuro de qualquer pessoa?", EPISÓDIO 1 — decupagem, animação e composição.
Segue o PLANEJAMENTO aprovado pelo diretor (09/12/2026, "Aprovado"): 70 planos, narração exata do roteiro, visão do futuro com
toque → relógio aceso → mergulho no olho → moldura oval, transição "tela rasgando como vidro" nas duas visões mais fortes.
Motor e padrão aprovado (rosto v24 chamativo, HD, lente cinematográfica, sombra da silhueta): motor_ms01.py.
Regras permanentes: olho branco arregalado só nos planos da lista SUSTO; braço nunca cruzando; caminhada de perfil;
mão nunca atravessa apoio; pistola genérica só apontada (sem disparo, sem sangue); o rosto do criminoso nunca aparece.
Uso: cenas_ms01.py [--png pasta --quadros ID,ID:s,N...] | [--seg arq --de N --ate M] | (sem argumentos: vídeo sem áudio)
PREVIA_PLACAS=1 usa as placas de prévia (testes de pose e tempo).
"""
import os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from motor_ms01 import *            # noqa: F401,F403
import motor_ms01 as M              # noqa: E402

FIM_CARTELA = 2.0


def _limpa(w):
    return w.lower().strip('.,!?…":')


def k_(tl, t0, dur=0.3):
    return suave((tl - t0) / dur)


def direcao_tela(Pc, vet):
    """+1 se o vetor do mundo aponta para a direita da tela da placa, −1 se para a esquerda."""
    dx, _ = AT.eixo_tela(Pc); return 1 if float(np.dot(dx[:2], np.asarray(vet, float)[:2])) >= 0 else -1


def vista_do_passo(Pc, vet):
    """A vista que corresponde à direção do passo NA TELA (diretor, 10/12/2026: de perfil indo em profundidade parecia andar de lado):
    passo mais de lado que em profundidade = perfil; mais em profundidade = de frente (vindo para a câmera) ou de costas (indo embora)."""
    v = np.asarray(vet, float)[:2]; v = v / np.linalg.norm(v); dx, dz = AT.eixo_tela(Pc)
    if abs(float(np.dot(dx[:2], v))) >= 0.6:
        return "perfil"
    return "costas" if float(np.dot(dz[:2], v)) > 0 else "frente"


def andando(P, Pc, p0, vet, tl, rosto="neutro", tipo="andar", mult=1.0, fase0=0.0, vista="auto"):
    """Anda (ou corre) ao longo de um vetor do mundo, com o pé plantado (Trajeto do EP02); a vista segue a direção do passo na tela."""
    v = np.asarray(vet, float); v = v / np.linalg.norm(v); d = direcao_tela(Pc, v)
    if vista == "auto":
        vista = vista_do_passo(Pc, v)
    trj = tr(P, Pc, p0, vista, d, rosto)
    trj.faz(tipo=tipo, t0=0.0, dur=99.0, eixo_vet=tuple(v * mult), sentido=1, vista=vista, direcao=d, fase0=fase0)
    return trj


def passantes(Pc, tl, itens, rosto="neutro"):
    """Figurantes andando pela calçada: (P, x, y0, sentido_y, mult, fase)."""
    out = []
    for P, x, y0, sy, mult, fa in itens:
        trj = andando(P, Pc, (x, y0, 0.15), (0.0, sy, 0.0), tl, rosto=rosto, mult=mult, fase0=fa)
        out.append(ator(trj, tl + fa))
    return out


def visao_t(tl):
    return tl * 0.7          # câmera lenta dentro da visão


# ============================================================ posições (mundo, m)
CAL_X = -5.1                 # calçada da esquerda (corredor livre)
PONTO_MU = (4.95, 0.5, 0.15)  # a mulher no ponto de ônibus
BANCO_PORTA = (6.85, PL.PORTA_Y, 0.15)
DENTRO = 0.15


# ============================================================ SEQUÊNCIA 1: gancho
def P01(tl, d):   # "Imagina se tu pudesse…": a calçada lotada vista do alto; tilt para baixo e push-in
    Pc = placa("CEN_geral")
    it = [(FIG[0], -5.0, 2.0, 1, 1.0, 0.0), (FIG[1], -4.4, 12.0, -1, 0.95, 0.4), (FIG[2], -5.5, 6.0, 1, 1.05, 0.9), (FIG[3], -4.2, 16.0, -1, 1.0, 0.2),
          (FIG[4], -5.3, 9.5, -1, 0.9, 0.6), (FIG[5], -4.6, -0.5, 1, 1.0, 0.3), (FIG[6], -5.6, 14.0, -1, 1.1, 0.7), (MT, -4.9, 4.0, 1, 1.0, 0.1)]
    at = passantes(Pc, tl, it)
    c = cam(Pc, (-4.9, 7.0 + 0.6 * tl, 0.9), tl, d, 1.28, 1.48, xf=0.42, yf=0.40 + 0.06 * saida(tl / d))
    return dict(placa="CEN_geral", cam=c, atores=at, hora="manha")


_ROSTOS_GANCHO = [(FIG[7], "pensativo"), (FIG[8], "sorriso"), (FIG[9], "preocupado")]


def P02(tl, d, i=0):   # rajada de 3 rostos de desconhecidos, com brilho ciano fraco de "futuro" atrás
    Pc = placa("CEN_close"); P, r = _ROSTOS_GANCHO[i]
    pos = (-5.05, 6.3, 0.15)
    trj = tr(P, Pc, pos, "frente", 1, r); st = ator(trj, tl + i)
    c = cam(Pc, (pos[0], pos[1], AE.altura(P) * 0.9), tl, 0.5, 1.72 + 0.1 * i, 1.82 + 0.1 * i, yf=0.40)
    est = dict(placa="CEN_close", cam=c, atores=[st], hora="manha")
    fx(est, lambda cv, X: GM.luz_rosto(cv, *X.cabeca(0, 0, -0.1)[:2], X.cabeca(0)[2] * 1.6, 0.5))
    return est


def P02b(tl, d):
    return P02(tl, d, 1)


def P02c(tl, d):
    return P02(tl, d, 2)


def P03(tl, d):   # "…na vida de qualquer pessoa…": pull-out de um rosto para a multidão
    Pc = placa("CEN_medio")
    it = [(FIG[10], -5.05, 6.6, 1, 0.0001, 0.0), (FIG[0], -4.6, 8.6, -1, 1.0, 0.2), (FIG[1], -5.5, 9.5, -1, 0.95, 0.5), (FIG[4], -4.3, 11.0, -1, 1.0, 0.1),
          (FIG[5], -5.7, 5.2, 1, 1.05, 0.7)]
    at = passantes(Pc, tl, it[1:])
    trj = tr(FIG[10], Pc, it[0][1:3] + (0.15,), "frente", 1, "neutro"); at.insert(0, ator(trj, tl))
    c = cam(Pc, (-5.05, 6.6, 1.0 + 0.42 * (1 - saida(tl / d))), tl, d, 2.5, 1.05, yf=0.42 + 0.06 * (1 - saida(tl / d)))
    return dict(placa="CEN_medio", cam=c, atores=at, hora="manha")


def _toque_rua(tl, d, zoom0, zoom1, acende_t=None):
    """Matheus (de perfil) estende a mão até o ombro de um desconhecido na calçada (CEN_calcada)."""
    Pc = placa("CEN_calcada")
    pm = (CAL_X, 7.82, 0.15); pf = (CAL_X - 0.05, 8.42, 0.15)
    f = tr(FIG[2], Pc, pf, "perfil", -1, "neutro"); stf = ator(f, tl + 3)
    trj = tr(MT, Pc, pm, "perfil", 1, "curioso")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: alcancar(MT, v, t, "e", (1.95, -(MT.altura_H * 0.69)), k=sv(tl_ / 0.45)), ease=0.05)
    st = ator(trj, tl, relogio=0.0 if acende_t is None else sv((tl - acende_t) / 0.2))
    alvo = (CAL_X, 8.12, 1.25)
    c = cam(Pc, alvo, tl, d, zoom0, zoom1, yf=0.5)
    return dict(placa="CEN_calcada", cam=c, atores=[stf, st], hora="manha"), Pc


def P04(tl, d):   # "simplesmente…": a mão do Matheus, com o relógio, indo até um ombro
    est, Pc = _toque_rua(tl, d, 2.1, 2.5)
    return est


def P05(tl, d):   # "…tocando nela!": o toque: anel ciano, o relógio acende, quadro de impacto
    est, Pc = _toque_rua(tl + 0.7, d, 2.5, 2.9, acende_t=0.75)
    est["cam"] = cam(Pc, (CAL_X, 8.12, 1.25), tl, d, 2.5, 2.9, yf=0.5)   # câmera no tempo do próprio plano (o tempo adiantado deixava a curva já no fim)
    k = sv((tl - 0.05) / 0.9)
    fx(est, lambda cv, X: GM.anel_toque(cv, *X.mao(1, "e")[0], X.mao(1, "e")[1] * 1.1, tl, k))
    est["impacto"] = 0.12; est["relogio_fx"] = 1
    return est


# ============================================================ SEQUÊNCIA 2: apresentação, manhã e esbarrão
def P06(tl, d):   # "Foi exatamente isso…": Matheus andando de perfil na calçada, de manhã; travelling lateral
    Pc = placa("CEN_calcada")
    trj = andando(MT, Pc, (CAL_X, 7.45, 0.15), (0, 1, 0), tl, rosto="neutro")
    st = ator(trj, tl)
    at = [st] + passantes(Pc, tl, [(FIG[3], CAL_X - 0.6, 11.5, -1, 0.9, 0.3)])
    c = cam(Pc, lambda s: V(trj.estado(s)["pos"], float) + [0.35, 0, 1.0], tl, d, 1.45, 1.6, yf=0.5)
    return dict(placa="CEN_calcada", cam=c, atores=at, hora="manha")


def P07(tl, d):   # "…que aconteceu com Matheus.": plano de apresentação, 3/4, rótulo "MATHEUS", reflexo no relógio
    Pc = placa("CEN_medio"); pos = (-5.05, 6.6, 0.15)
    trj = tr(MT, Pc, pos, "tres_quartos", 1, "convencido")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(MT, v, t, braco_d=10, antebraco_d=18, braco_e=-12, antebraco_e=-30, cabeca=-3 * volta(tl_ / 0.4)), ease=0.3)
    trj.rosto(0.6, "sorriso", (0.2, 0.0))
    st = ator(trj, tl)
    c = cam(Pc, (pos[0], pos[1], 1.32), tl, d, 1.6, 2.0, yf=0.56)
    est = dict(placa="CEN_medio", cam=c, atores=[st], hora="manha")
    fx(est, lambda cv, X: GM.rotulo_nome(cv, "MATHEUS", X.cabeca(0)[0] + 0.0, X.cabeca(0)[1] - X.cabeca(0)[2] * 1.4, k_(tl, 0.2, 0.3)))
    if 0.7 < tl < 1.3:      # o reflexo de luz passa no relógio
        fx(est, lambda cv, X: GM.anel_toque(cv, *X.mao(0, "e")[0], X.mao(0, "e")[1] * 0.3, tl, 0.25 * sv((tl - 0.7) / 0.3)))
    return est


def P08(tl, d):   # "Tudo começou numa manhã comum…": o centro do bairro, sol dourado; pull-out e pan
    Pc = placa("CEN_rua")
    it = [(FIG[0], -4.9, 16.0, 1, 1.0, 0.0), (FIG[1], -5.4, 22.0, -1, 0.95, 0.4), (FIG[5], 4.9, 8.0, 1, 1.0, 0.2), (FIG[6], 5.3, 15.0, -1, 1.0, 0.6),
          (FIG[11], -4.4, 21.0, 1, 0.9, 0.8), (MT, -5.1, 16.2, 1, 1.0, 0.3)]
    at = passantes(Pc, tl, it)
    c = cam(Pc, (-1.5 + 1.8 * saida(tl / d), 14.0, 1.8), tl, d, 1.5, 1.08, yf=0.45)
    return dict(placa="CEN_rua", cam=c, atores=at, hora="manha")


def _esbarrao(tl, d, z0, z1, alvo_y=8.1):
    """O Matheus anda para a direita, o homem vem apressado no sentido contrário; o ombro bate em t=0,55 (tempo do P10)."""
    Pc = placa("CEN_calcada")
    TB = 1.05                                                # instante do esbarrão (contado do início do P09)
    vm = AE.vel(MT, "caminhada"); vh = AE.vel(HO, "caminhada") * 1.35
    ym = alvo_y - 0.2 - vm * (TB - min(tl, TB)); yh = alvo_y + 0.2 + vh * (TB - min(tl, TB))
    tm = andando(MT, Pc, (CAL_X, alvo_y - 0.2 - vm * TB, 0.15), (0, 1, 0), tl, "neutro")
    th = andando(HO, Pc, (CAL_X - 0.12, alvo_y + 0.2 + vh * TB, 0.15), (0, -1, 0), tl, "preocupado", mult=1.35)
    if tl < TB:
        sm, sh = ator(tm, tl), ator(th, tl)
    else:                                                   # o choque: os dois cambaleiam para trás e acomodam
        s = tl - TB; k = volta(s / 0.35)
        sm = ator(tr(MT, Pc, (CAL_X, ym - 0.12 * cl(s / 0.25), 0.15), "perfil", 1, "surpresa"), tl)
        sm["pose"] = recuar(MT, "perfil", tl, 0.8 * k * (1 - sv((s - 0.6) / 0.5)))
        sh = ator(tr(HO, Pc, (CAL_X - 0.12, yh + 0.1 * cl(s / 0.25), 0.15), "perfil", -1, "surpresa"), tl)
        sh["pose"] = recuar(HO, "perfil", tl, 0.6 * k * (1 - sv((s - 0.5) / 0.4)))
    c = cam(Pc, (CAL_X, alvo_y, 1.05), tl, d, z0, z1, yf=0.5)
    return dict(placa="CEN_calcada", cam=c, atores=[sm, sh], hora="manha", borrao=True)


def P09(tl, d):   # "…quando ele esbarrou…": câmera baixa; o homem vem apressado no sentido contrário
    est = _esbarrao(tl, d, 1.35, 1.6); return est


def P10(tl, d):   # "…em um homem na rua.": o esbarrão, ombro com ombro (antecipação, impacto, acomodação)
    est = _esbarrao(tl + INI["P10"] - INI["P09"], d, 1.55, 1.75)
    est["cam"] = cam(placa("CEN_calcada"), (CAL_X, 8.1, 1.05), tl, d, 1.55, 1.75, yf=0.5)   # câmera no tempo do próprio plano
    TB = 1.05 - (INI["P10"] - INI["P09"])
    est["tremida"] = (TB, TB + 0.35)
    return est


# ============================================================ SEQUÊNCIA 3: primeira visão
def _maos(tl, d, z0, z1, acende=None):
    """As mãos se tocando (o Matheus estende a mão para se apoiar no braço do homem): câmera lenta, poeira parada no ar."""
    Pc = placa("CEN_calcada"); yb = 8.1
    sm = ator(tr(MT, Pc, (CAL_X, yb - 0.27, 0.15), "perfil", 1, "surpresa"), 2.0)
    sm["pose"] = alcancar(MT, "perfil", 2.0, "e", (0.98, -(MT.altura_H * 0.55)), k=sv(tl / 0.6))
    sm["relogio"] = 0.0 if acende is None else sv((tl - acende) / 0.25)
    sh = ator(tr(HO, Pc, (CAL_X - 0.12, yb + 0.27, 0.15), "perfil", -1, "surpresa"), 2.0)
    sh["pose"] = alcancar(HO, "perfil", 2.0, "d", (0.96, -(HO.altura_H * 0.52)), k=sv(tl / 0.6))
    c = cam(Pc, (CAL_X, yb, 0.95), tl, d, z0, z1, yf=0.5)
    est = dict(placa="CEN_calcada", cam=c, atores=[sm, sh], hora="manha")

    def poeira(cv, X):
        for i in range(26):
            x = OW * GM._hash(i, 3); y = OH * GM._hash(i, 4) + 6 * math.sin(tl + i)
            p = GF.pt(0xFFFFF1C2, 0.35); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 2.5)); cv.drawCircle(x, y, 2 + 4 * GM._hash(i, 5), p)
    fx(est, poeira)
    return est


def P11(tl, d):   # "Mas, no instante em que suas mãos se tocaram…": insert em câmera lenta das mãos se tocando
    return _maos(tl * 0.5, d, 2.5, 2.8)


def P12(tl, d):   # "…Matheus teve…": o relógio acende e o anel ciano abre no ponto de contato (crash-zoom)
    def ins(t):
        img = GM.relogio_close(tl, k_aceso=sv(tl / 0.35), zoom=0.95 + 0.25 * saida(tl / d))
        s, cv = GM._surf(img); GM.anel_toque(cv, OW * 0.52, OH * 0.5, 420, tl, sv(tl / 0.8)); return GF.snap(s)
    return dict(insert=ins, relogio_fx=1)


_REFLEXO = {}


def foto(pid, tl):
    """Imagem de outro plano (para o reflexo na íris): renderizada uma vez por processo."""
    if (pid, tl) not in _REFLEXO:
        _REFLEXO[(pid, tl)] = quadro_base(INI[pid] + tl)
    return _REFLEXO[(pid, tl)]


def P13(tl, d):   # "…uma visão assustadora!": super close do olho (susto); a íris reflete a visão; mergulho na pupila
    def ins(t):
        mg = sv((tl - 1.05) / (d - 1.05)) if tl > 1.05 else 0.0
        ab = volta(tl / 0.25)
        return GM.olho_close(tl, abertura=ab, susto=True, reflexo=foto("P14", 0.6), mergulho=mg, ciano=0.8)
    return dict(insert=ins, susto=True)


def P14(tl, d):   # visão: o homem correndo desesperadamente, de perfil, com rastro de movimento
    Pc = placa("CEN_geral"); vt = visao_t(tl)          # do alto, acompanhando a corrida pela calçada (de perfil para a câmera)
    trj = andando(HO, Pc, (CAL_X, 4.3, 0.15), (0, 1, 0), vt, "medo", tipo="correr")
    st = com_rastro(ator(trj, vt), lambda s: ator(trj, s), vt)
    at = [st] + passantes(Pc, tl, [(FIG[3], CAL_X + 0.6, 9.5, -1, 0.9, 0.2), (FIG[7], CAL_X - 0.7, 11.5, -1, 1.0, 0.5)])
    c = cam(Pc, lambda s: V(trj.estado(s)["pos"], float) + [0.0, 0.6, 0.9], vt, d, 2.3, 2.7, yf=0.5)
    return dict(placa="CEN_geral", cam=c, atores=at, hora="manha", visao="medo", borrao=True)


def P15(tl, d):   # visão: uma rua movimentada (avenida, carros e pedestres); plano aberto e pan
    Pc = placa("AVE_geral"); vt = visao_t(tl)
    it = [(FIG[0], -9.0, 25.6, 1, 1.0, 0.0), (FIG[3], -6.0, 25.3, 1, 0.9, 0.5), (FIG[5], -10.5, 25.0, 1, 1.1, 0.3)]
    at = []
    for P, x, y, sx, mult, fa in it:
        trj = andando(P, Pc, (x, y, 0.15), (sx, 0, 0), vt, mult=mult, fase0=fa); at.append(ator(trj, vt + fa))
    c = cam(Pc, (2.0 + 3.0 * saida(tl / d), 30.0, 1.0), tl, d, 1.15, 1.3, yf=0.5)
    return dict(placa="AVE_geral", cam=c, atores=at, hora="dia", visao="medo")


_SPR = {}


def sprite_carro(ang):
    """Sprite RGBA do carro no ângulo mais próximo do turntable (16 ângulos)."""
    a = min(PL.ANGULOS, key=lambda x: min(abs(x - ang % 360), 360 - abs(x - ang % 360)))
    if a not in _SPR:
        nome = f"CARRO_{a:03d}"; Pc = placa(nome)
        img = np.asarray(Pc.compor(pesos=Pc.m["pesos_padrao"], saida=(Pc.W, Pc.H)))[..., :3]   # placa 900×900 (o recorte padrão é 1080×1920)
        alfa = (np.clip(Pc.camadas["meio"]["alfa"], 0, 1) * 255).astype(np.uint8)
        if alfa.shape[:2] != img.shape[:2]:
            alfa = cv2.resize(alfa, (img.shape[1], img.shape[0]))
        _SPR[a] = np.dstack([img, alfa])
    return _SPR[a]


def carro_cena(est, Pc, pos, yaw, t, fumaca=0.0, farol=0.0, borrao=0.0):
    """Desenha o carro (sprite) na camada dos personagens, com a profundidade e o ângulo certos (yaw em graus, frente = +x)."""
    I = Pc.m["intrinsecos"]; cpos = np.asarray(I.get("pos", I.get("cam_pos", [0, 0, 0])), float) if ("pos" in I or "cam_pos" in I) else None

    def f(cv, X):
        x0, y0 = X.tela((pos[0], pos[1], 0.15)); _, yt = X.tela((pos[0], pos[1], 1.55))
        cp = PL.CAMS[est["placa"]][2]["pos"]; phi = math.degrees(math.atan2(cp[1] - pos[1], cp[0] - pos[0]))
        spr = sprite_carro(phi - yaw)
        if fumaca > 0:   # fumaça dos pneus atrás e em volta das rodas; o carro por cima
            GM.fumaca(cv, x0, y0 - (y0 - yt) * 0.05, (y0 - yt) * 0.8, t, fumaca)
        GM.carro_sprite(cv, spr, x0, y0, (y0 - yt) * 1.05, borrao=borrao)
        if fumaca > 0:
            GM.fumaca(cv, x0, y0, (y0 - yt) * 0.5, t + 0.37, fumaca * 0.6, semente=5)
        if farol > 0:
            h = y0 - yt; GM.farois(cv, [(x0 - h * 0.45, y0 - h * 0.45, h * 0.08), (x0 + h * 0.45, y0 - h * 0.45, h * 0.08)], farol)
    obj(est, f)
    est["prof_objs"] = float(np.linalg.norm(np.asarray(PL.CAMS[est["placa"]][2]["pos"])[:2] - np.asarray(pos[:2])))
    return est


def P16(tl, d):   # visão: um carro genérico derrapa, com fumaça nos pneus; chicote
    Pc = placa("AVE_geral"); vt = visao_t(tl)
    x = 6.0 - 7.5 * vt; yaw = 180 + 55 * sv(vt / 0.8)
    est = dict(placa="AVE_geral", cam=cam(Pc, (x - 1.0, 29.0, 0.8), tl, d, 1.8, 2.1, yf=0.55), atores=[], hora="dia", visao="medo", borrao=True)
    carro_cena(est, Pc, (x, 29.2 - 0.8 * vt, 0.15), yaw, tl, fumaca=1.0, borrao=6)
    return est


def P17(tl, d):   # visão: o carro continua girando, desliza na direção da câmera e os faróis estouram em branco; CORTE antes de qualquer impacto
    Pc = placa("AVE_geral"); vt = visao_t(tl); u = saida(min(1.0, tl / d))
    x = -1.5 - 2.2 * u; y = 28.4 - 0.4 * u
    yaw = 235 + 321 * u   # termina de frente para a câmera (faróis para a lente)
    est = dict(placa="AVE_geral", cam=cam(Pc, (x, y, 0.7), tl, d, 1.25, 1.55, yf=0.55), atores=[], hora="dia", visao="medo", borrao=True)
    carro_cena(est, Pc, (x, y, 0.15), yaw, tl, fumaca=0.7, farol=sv((tl - 0.65) / 0.35), borrao=5)
    est["clarao"] = (0.95, 0.25)
    return est


def P18(tl, d):   # "Em poucos segundos, a visão desapareceu.": estilhaços voltando para o relógio; saída do olho (pull-out)
    def ins(t):
        return GM.olho_close(tl, abertura=1.0 - 0.15 * sv(tl / d), susto=True, reflexo=foto("P14", 0.6), mergulho=0.6 * (1 - saida(tl / 0.9)), ciano=0.6 * (1 - tl / d))
    return dict(insert=ins, susto=True)


def P19(tl, d):   # Matheus ofegante na calçada; o homem já se afastando, desfocado; o relógio apaga
    Pc = placa("CEN_medio"); pos = (-5.05, 6.6, 0.15)
    trj = tr(MT, Pc, pos, "tres_quartos", 1, "preocupacao")
    st = ator(trj, tl, relogio=0.6 * (1 - sv(tl / 0.8)))
    st["pose"] = pose(MT, "tres_quartos", tl, tronco=4 + 2.5 * math.sin(tl * 7), cabeca=3, braco_d=8, braco_e=-8)
    st["pos"] = V(pos) + [0, 0, -0.006 * abs(math.sin(tl * 7))]
    sh = ator(andando(HO, Pc, (-5.9, 9.0, 0.15), (0, 1, 0), tl, "neutro", mult=1.2), tl, desfoque=7)
    c = cam(Pc, (pos[0], pos[1], 1.3), tl, d, 1.9, 2.15, yf=0.45)
    return dict(placa="CEN_medio", cam=c, atores=[st, sh], hora="manha")


# ============================================================ SEQUÊNCIA 4: dúvida e segundo toque
def P20(tl, d):   # "Matheus ficou sem entender nada.": close "curioso", olha a mão e o relógio (antebraço para a câmera)
    Pc = placa("CEN_close"); pos = (-5.05, 6.3, 0.15)
    trj = tr(MT, Pc, pos, "frente", 1, "curioso")
    trj.faz(tipo="funcao", t0=0.25, fn=lambda v, t, tl_: olhar_relogio(MT, v, t, sv(tl_ / 0.4)), ease=0.05)
    trj.rosto(0.3, "curioso", (0.15, 0.6))
    st = ator(trj, tl)
    c = cam(Pc, (pos[0], pos[1], AE.altura(MT) * 0.76), tl, d, 1.32, 1.48, xf=0.44, yf=0.42)
    return dict(placa="CEN_close", cam=c, atores=[st], hora="manha")


def P21(tl, d):   # "Achando que estava imaginando coisas…": balança a cabeça e dá um sorriso nervoso; arco lateral
    Pc = placa("CEN_medio"); pos = (-5.05, 6.6, 0.15)
    trj = tr(MT, Pc, pos, "tres_quartos", 1, "preocupacao")
    trj.rosto(0.9, "sorriso", (0.0, 0.0), extra={"sobr": (0.06, 0.04, 0.02)})
    st = ator(trj, tl)
    st["pose"] = pose(MT, "tres_quartos", tl, cabeca=6 * math.sin(tl * 6) * janela(tl, 0.1, 0.9), braco_d=10, antebraco_d=25, braco_e=-10, antebraco_e=-25)
    c = cam(Pc, (pos[0] + 0.3 * saida(tl / d), pos[1], 1.2), tl, d, 1.8, 2.0, yf=0.45)
    return dict(placa="CEN_medio", cam=c, atores=[st], hora="manha")


def _ponto(tl, d, z0, z1, alvo, toque=None, rosto_mu="neutro", rosto_mt="curioso", relogio=None, mt_pos=(4.95, 1.05)):
    """A mulher no ponto de ônibus, de perfil olhando de onde vem o ônibus; o Matheus chega por trás e toca no ombro dela (toque = instante).
    Câmera da calçada (junto às lojas) para a rua: o abrigo do ponto fica atrás dos dois; direita da tela = +y."""
    Pc = placa("CEN_ponto")
    smu = ator(tr(MU, Pc, PONTO_MU, "perfil", -1, rosto_mu), tl + 5)
    trj = tr(MT, Pc, (mt_pos[0], mt_pos[1], 0.15), "perfil", -1, rosto_mt)
    if toque is not None:
        trj.faz(tipo="funcao", t0=max(0.0, toque - 0.45), fn=lambda v, t, tl_: alcancar(MT, v, t, "e", (1.75, -(MT.altura_H * 0.7)), k=sv(tl_ / 0.45)), ease=0.05)
    st = ator(trj, tl)
    if relogio is not None:
        st["relogio"] = sv((tl - relogio) / 0.2)
    c = cam(Pc, alvo, tl, d, z0, z1, yf=0.47)
    return dict(placa="CEN_ponto", cam=c, atores=[smu, st], hora="manha"), Pc


def P22(tl, d):   # "…resolveu tocar em outra pessoa.": a mulher no ponto; ele chega andando de perfil por trás e toca no ombro dela
    Pc = placa("CEN_ponto")
    y0 = 1.62; yf_ = 1.05
    ym = max(yf_, y0 - AE.vel(MT, "caminhada") * tl)
    est, _ = _ponto(tl, d, 1.0, 1.12, (4.95, 0.8, 1.0), toque=1.55, mt_pos=(4.95, ym))
    if ym > yf_:
        trj = andando(MT, Pc, (4.95, y0, 0.15), (0, -1, 0), tl, "curioso"); est["atores"][1] = ator(trj, tl)
    return est


def P23(tl, d):   # "Dessa vez…": o toque, anel ciano, o relógio acende
    est, Pc = _ponto(tl + 1.0, d, 1.5, 1.68, (4.95, 0.78, 1.22), toque=0.6, relogio=1.05)
    est["cam"] = cam(Pc, (4.95, 0.78, 1.22), tl, d, 1.5, 1.68, yf=0.47)   # câmera no tempo do próprio plano
    fx(est, lambda cv, X: GM.anel_toque(cv, *X.mao(1, "e")[0], X.mao(1, "e")[1] * 1.1, tl, sv((tl - 0.05) / 0.7), cor=0xFFFFD27A))
    est["impacto"] = 0.1
    return est


def _sala(tl, d, z0, z1, placa_="C2_sofa", foco=None):
    Pc = placa(placa_)
    return Pc


def P24(tl, d):   # visão DOURADA: a mulher em casa lê o celular (tela sem conteúdo legível)
    Pc = placa("C3_lado"); vt = visao_t(tl); pos = (0.0, -1.45, 0.0)
    trj = tr(MU, Pc, pos, "tres_quartos", -1, "curioso")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: celular_peito(MU, v, t, 1.0), ease=0.05)   # antebraço vindo para a câmera, mão do próprio lado
    trj.rosto(1.0, "curioso", (0.0, 0.5))
    st = ator(trj, vt, celular="e", celular_luz=1.0)
    c = cam(Pc, (pos[0], pos[1], 1.15), tl, d, 1.35, 1.6, xf=0.62, yf=0.45)   # ela de 3/4 para a esquerda: espaço na frente para a mão com o celular
    return dict(placa="C3_lado", cam=c, atores=[st], hora="sala", visao="alegria")


def P25(tl, d):   # "…que a faria chorar de felicidade.": close com lágrimas de alegria, o celular apertado no peito (×4,6)
    Pc = placa("C3_lado"); vt = visao_t(tl); pos = (0.0, -1.45, 0.0)
    trj = tr(MU, Pc, pos, "tres_quartos", -1, "alegria")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: celular_peito(MU, v, t, 1.0, cabeca=-4 * sv(tl_ / 0.6), aperta=sv(tl_ / 0.6)), ease=0.05)
    st = ator(trj, vt, celular="e", celular_luz=0.6)
    kk = sv(tl / 0.7)
    st["rosto"] = dict(st["rosto"] or {}, lagrima=kk, rubor=0.8 * kk, t=tl)
    z = 1.9 + 1.7 * sv(tl / (d * 0.9))   # ×3,6 no fim: o rosto inteiro com as lágrimas, sem cortar a testa
    c = cam(Pc, (pos[0], pos[1], 1.25 + 0.27 * sv(tl / d)), tl, d, z, z, yf=0.46)
    return dict(placa="C3_lado", cam=c, atores=[st], hora="sala", visao="alegria")


# ============================================================ SEQUÊNCIA 5: descoberta e desconhecidos
def P26(tl, d):   # "Foi aí que percebeu:": de volta ao ponto, a mulher sorri educada; Matheus parado
    est, Pc = _ponto(tl, d, 1.12, 1.24, (4.95, 0.84, 1.1), rosto_mu="sorriso", rosto_mt="curioso")
    est["atores"][1]["pose"] = pose(MT, "perfil", tl, braco_d=4, braco_e=-4)
    smu = est["atores"][0]; smu["vista"] = "tres_quartos"; smu["direcao"] = 1          # ela se vira para ele, sorrindo
    return est


def P27(tl, d):   # "…ele conseguia enxergar…": close, a ficha cai ("curioso" e depois alegria); crash-zoom
    est, Pc = _ponto(tl, d, 1.9, 2.15, (4.95, 1.05, 1.4), rosto_mt="curioso")
    st = est["atores"][1]; st["vista"] = "tres_quartos"; st["direcao"] = -1
    st["rosto"] = MT.A.rosto_com_piscada("curioso" if tl < 0.7 else "alegria", tl)
    st["pose"] = pose(MT, "tres_quartos", tl, braco_d=6, braco_e=-6, cabeca=-4 * volta((tl - 0.7) / 0.3) if tl > 0.7 else 0.0)
    est["atores"] = [st]
    return est


def P28(tl, d):   # "…o futuro das pessoas!": um anel de luz sai do relógio e varre a calçada; pull-out forte
    Pc = placa("CEN_geral"); pos = (-5.0, 5.2, 0.15)
    trj = tr(MT, Pc, pos, "frente", 1, "alegria")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: bracos_abertos(MT, v, t, sv(tl_ / 0.4) * 0.6, ab=45, ante=30), ease=0.05)
    st = ator(trj, tl, relogio=0.9)
    it = [(FIG[0], -4.4, 2.0, 1, 1.0, 0.0), (FIG[6], -5.6, 9.0, -1, 0.9, 0.4), (FIG[11], -4.5, 12.0, -1, 1.0, 0.2), (FIG[2], -5.5, 14.5, -1, 1.0, 0.6), (FIG[4], -4.3, 7.5, 1, 1.0, 0.1)]
    at = [st] + passantes(Pc, tl, it)
    c = cam(Pc, (pos[0], pos[1], 1.1), tl, d, 3.2, 1.25, yf=0.5)
    est = dict(placa="CEN_geral", cam=c, atores=at, hora="manha")

    def onda(cv, X):
        k = (tl * 0.9) % 1.0
        for j in range(2):
            kk = (k + 0.5 * j) % 1.0; r = 0.6 + 9.0 * kk; pts = []
            for a in range(0, 361, 10):
                pts.append(X.tela((pos[0] + r * math.cos(math.radians(a)), pos[1] + r * math.sin(math.radians(a)), 0.17)))
            pth = skia.Path(); pth.addPoly([skia.Point(*p) for p in pts], True)
            g = GF.borda(GM.CIANO, 14, 0.5 * (1 - kk)); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 8)); cv.drawPath(pth, g)
            cv.drawPath(pth, GF.borda(0xFFE8FFFF, 3, 0.7 * (1 - kk)))
    obj(est, onda)
    return est


def P29(tl, d):   # "No começo, achou aquilo incrível.": comemora, punho erguido (antebraço para cima) e um pulinho; câmera baixa
    Pc = placa("CEN_ponto"); pos = (4.95, 1.0, 0.15)
    trj = tr(MT, Pc, pos, "tres_quartos", -1, "grito_feliz")
    trj.faz(tipo="funcao", t0=0.1, fn=lambda v, t, tl_: punho_cima(MT, v, t, volta(tl_ / 0.35)), ease=0.05)
    trj.faz(tipo="pulo", t0=0.55, dur=0.42, altura=0.35, bracos=0)
    st = ator(trj, tl)
    c = cam(Pc, (pos[0], pos[1], 1.2), tl, d, 1.08, 1.28, yf=0.5)
    return dict(placa="CEN_ponto", cam=c, atores=[st], hora="manha")


def _rajada(tl, d, placa_, P, pos_f, vista_f, dir_f, pos_m, vista_m, dir_m, alvo_H, lado, zoom, sem=0, az=1.2, yf=0.47):
    """Toque rápido num desconhecido + vislumbre borrado do futuro (nenhum acontecimento legível)."""
    Pc = placa(placa_)
    sf = ator(tr(P, Pc, pos_f, vista_f, dir_f, "neutro"), tl + 2)
    sm = ator(tr(MT, Pc, pos_m, vista_m, dir_m, "curioso"), tl)
    sm["pose"] = alcancar(MT, vista_m, tl, lado, alvo_H, k=sv(tl / 0.18), mao="aberta")
    sm["relogio"] = sv((tl - 0.2) / 0.1)
    alvo = ((pos_f[0] + pos_m[0]) / 2, (pos_f[1] + pos_m[1]) / 2, az)
    est = dict(placa=placa_, cam=cam(Pc, alvo, tl, d, zoom, zoom * 1.12, yf=yf), atores=[sf, sm], hora="manha")
    est["vislumbre"] = (0.32, sem)
    return est


def P30(tl, d):   # rajada 1: toca no ombro do rapaz da fila da padaria
    return _rajada(tl, d, "CEN_medio", FIG[4], (-5.0, 7.05, 0.15), "tres_quartos", -1, (-5.15, 6.35, 0.15), "perfil", 1, (1.8, -4.0), "e", 1.6, 1)


def P31(tl, d):   # rajada 2: aperto de mão com um senhor
    return _rajada(tl, d, "CEN_calcada", FIG[8], (CAL_X - 0.05, 8.32, 0.15), "perfil", -1, (CAL_X, 7.82, 0.15), "perfil", 1, (0.66, -3.4), "d", 1.9, 2)


def P32(tl, d):   # rajada 3: toca a mão de um garoto
    return _rajada(tl, d, "CEN_ots", FIG[9], (-5.1, 6.45, 0.15), "frente", 1, (-4.6, 5.6, 0.15), "tres_quartos", 1, (0.55, -3.3), "e", 1.2, 3, az=1.45)


def P33(tl, d):   # "…com eles.": Matheus anda pela rua enquanto o dia passa em time-lapse (o sol descendo)
    k = sv(tl / d)
    a = _anda_calcada(tl, d, "CEN_calcada", "manha"); b = _anda_calcada(tl, d, "TAR_calcada", "tarde")
    est = dict(a); est["mistura"] = (b, k); est["timelapse"] = k
    return est


def _anda_calcada(tl, d, placa_, hora, y0=7.65):
    Pc = placa(placa_)
    trj = andando(MT, Pc, (CAL_X, y0, 0.15), (0, 1, 0), tl, rosto="sorriso")
    st = ator(trj, tl)
    c = cam(Pc, lambda s: V(trj.estado(s)["pos"], float) + [0.3, 0, 1.0], tl, d, 1.5, 1.6, yf=0.5)
    return dict(placa=placa_, cam=c, atores=[st], hora=hora)


# ============================================================ SEQUÊNCIA 6: reencontro e visão do banco
def P34(tl, d):   # "Até que, no final da tarde…": o mesmo centro no fim da tarde, sombras longas; pan lento
    Pc = placa("TAR_geral")
    it = [(FIG[1], -5.0, 3.0, 1, 0.9, 0.0), (FIG[3], -4.5, 13.0, -1, 0.9, 0.5), (FIG[6], -5.5, 9.0, -1, 0.85, 0.3), (MT, CAL_X, 6.0, 1, 0.9, 0.2)]
    at = passantes(Pc, tl, it)
    c = cam(Pc, (-4.6, 6.0 + 2.0 * saida(tl / d), 0.8), tl, d, 1.1, 1.22, yf=0.42)
    return dict(placa="TAR_geral", cam=c, atores=at, hora="tarde")


def _cruza(tl, d, z0, z1, alvo, foco_homem=True, anda=None):
    """Por cima do ombro do Matheus (calçada da esquerda): o homem do outro lado da rua, na frente do banco."""
    Pc = placa("TAR_cruza")
    sm = ator(tr(MT, Pc, (-4.0, 8.2, 0.15), "costas", 1, None), tl, desfoque=9 if foco_homem else 0)
    if anda is not None:          # o homem chega andando pela calçada do banco e para
        yh = 12.3 + max(0.0, anda - AE.vel(HO, "caminhada") * tl)
        trj = andando(HO, Pc, (4.8, 12.3 + anda, 0.15), (0, -1, 0), tl, "neutro") if yh > 12.3 else tr(HO, Pc, (4.8, 12.3, 0.15), "tres_quartos", -1, "neutro")
        sh = ator(trj, tl)
    else:
        sh = ator(tr(HO, Pc, (4.8, 12.3, 0.15), "tres_quartos", -1, "neutro"), tl)
    est = dict(placa="TAR_cruza", cam=cam(Pc, alvo, tl, d, z0, z1, yf=0.45), atores=[sm, sh], hora="tarde")
    if foco_homem:
        est["foco_ator"] = 1
    return est


def P35(tl, d):   # "…encontrou novamente…": ele para; por cima do ombro, o homem do outro lado; a lente foca o homem
    return _cruza(tl, d, 1.3, 1.75, (3.0, 11.6, 1.3), anda=0.4)


def P36(tl, d):   # "…aquele homem da primeira visão.": lupa com um relance da visão 1 sobre o homem real
    est = _cruza(tl + 1.0, d, 1.9, 2.1, (4.6, 12.2, 1.2))
    est["cam"] = cam(placa("TAR_cruza"), (4.6, 12.2, 1.2), tl, d, 1.9, 2.1, yf=0.45)   # câmera no tempo do próprio plano
    est["lupa_visao"] = (sv(tl / 0.3) * (1 - sv((tl - d + 0.3) / 0.3)))
    return est


def _encontro(tl, d, z0, z1, alvo, placa_="TAR_ots", hora="tarde", mt=(4.35, 12.0), ho=(5.15, 12.1), rosto_mt="curioso", rosto_ho="neutro"):
    """Calçada do banco: o Matheus e o homem frente a frente, de perfil."""
    Pc = placa(placa_)
    sm = ator(tr(MT, Pc, (mt[0], mt[1], 0.15), "perfil", direcao_tela(Pc, (1, 0, 0)), rosto_mt), tl)
    sh = ator(tr(HO, Pc, (ho[0], ho[1], 0.15), "perfil", direcao_tela(Pc, (-1, 0, 0)), rosto_ho), tl + 1.3)
    return dict(placa=placa_, cam=cam(Pc, alvo, tl, d, z0, z1, yf=0.47), atores=[sm, sh], hora=hora), Pc


def P37(tl, d):   # "Quando encostou nele…": a mão do Matheus encosta no braço do homem
    est, Pc = _encontro(tl, d, 1.12, 1.24, (4.8, 12.02, 1.32), mt=(4.5, 12.0), ho=(5.12, 12.05))
    sm = est["atores"][0]; sm["pose"] = alcancar(MT, "perfil", tl, "e", (1.8, -(MT.altura_H * 0.64)), k=sv(tl / 0.45))
    return est


def P38(tl, d):   # "…viu algo ainda pior.": o relógio acende com força e pisca em vermelho; crash até o olho
    def ins(t):
        if tl < 1.15:
            return GM.relogio_close(tl, k_aceso=1.0, vermelho=sv(tl / 0.3), zoom=1.0 + 0.3 * saida(tl / 1.15))
        s = tl - 1.15
        return GM.olho_close(tl, abertura=volta(s / 0.2), susto=True, reflexo=foto("P39", 0.5), mergulho=0.5 * sv(s / (d - 1.15)), vermelho=0.7)
    return dict(insert=ins, susto=True, relogio_fx=1)


def P39(tl, d):   # visão (vermelha): o homem empurra a porta de vidro do banco à noite; câmera baixa
    return _porta_banco(tl, d, visao_=True)


def _porta_banco(tl, d, visao_=False):
    Pc = placa("BAN_porta"); vt = visao_t(tl) if visao_ else tl
    trj = andando(HO, Pc, (5.3, 9.6, 0.15), (0.8, 0.5, 0), vt, "determinado" if visao_ else "preocupado")
    st = ator(trj, vt)
    p = st["pos"]
    if p[0] > 6.7:                                          # entrou: some atrás do vidro (o vidro passa por cima dele)
        st["alfa"] = max(0.35, 1 - (p[0] - 6.7) * 1.2)
    c = cam(Pc, (6.4, PL.PORTA_Y - 0.6, 1.2), tl, d, 1.25, 1.45, yf=0.5)
    est = dict(placa="BAN_porta", cam=c, atores=[st], hora="noite")
    if visao_:
        est["visao"] = "medo"
    return est


def P40(tl, d):   # visão: insert de UMA mão tirando uma pistola genérica da cintura (sem rosto e sem manga); crash-zoom
    def ins(t):
        fundo = cv2.GaussianBlur(foto("P41", 0.2), (0, 0), 18)
        return GM.mao_saca(tl, sv((tl - 0.15) / 0.6), fundo)
    return dict(insert=ins, visao="medo")


_CLIENTES = [(FIG[2], (12.4, 12.6)), (FIG[7], (13.2, 11.3)), (FIG[10], (12.9, 13.7))]


def P41(tl, d, i=0):   # rajada de 3 rostos assustados de clientes (0,5 s cada)
    Pc = placa("BAN_interior"); vt = visao_t(tl)
    at = []
    for j, (P, (x, y)) in enumerate(_CLIENTES):
        s = ator(tr(P, Pc, (x, y, DENTRO), "tres_quartos", -1, "medo"), vt + j)
        s["pose"] = recuar(P, "tres_quartos", vt + j, volta((tl - 0.05) / 0.25))
        at.append(s)
    P, (x, y) = _CLIENTES[i]
    c = cam(Pc, (x, y, 1.45), tl, 0.5, 3.4, 3.7, yf=0.42)
    return dict(placa="BAN_interior", cam=c, atores=at, hora="noite", visao="medo", foco_ator=i, susto=True)


def P41b(tl, d):
    return P41(tl, d, 1)


def P41c(tl, d):
    return P41(tl, d, 2)


def P42(tl, d):   # visão: as pessoas se jogam no piso; câmera baixa de dentro do banco, tilt para baixo
    # (a câmera de cima do BAN_chao mostrava os bonecos 2D "de pé" no piso: lição do EP11, sprite não serve visto de cima)
    Pc = placa("BAN_interior"); vt = visao_t(tl)
    at = []
    for j, (P, (x, y)) in enumerate(_CLIENTES + [(FIG[5], (13.8, 12.3)), (FIG[11], (14.4, 13.4))]):
        # de PERFIL: ajoelha e se joga de bruços com as mãos na cabeça (de 3/4 o agachamento só abria as pernas)
        t0 = 0.05 * j; k1 = sv((vt - t0) / 0.3); k2 = sv((vt - t0 - 0.3) / 0.35)
        s = ator(tr(P, Pc, (x + 0.3, y, DENTRO), "perfil", -1 if j % 2 == 0 else 1, "medo"), vt + j)
        if k2 > 0:
            jogar_no_chao(s, vt, k2)       # gira nos joelhos até ficar de bruços, mãos na nuca
        else:
            s["pose"] = ajoelhar(P, vt, k1)
        at.append(s)
    c = cam(Pc, (12.9, 12.6, 1.2 - 0.55 * sv(tl / d)), tl, d, 1.3, 1.12, yf=0.52)   # abre e desce com a queda: os corpos inteiros no piso
    return dict(placa="BAN_interior", cam=c, atores=at, hora="noite", visao="medo", susto=True)


def P43(tl, d):   # "Matheus ficou desesperado!": sai da visão com clarão; close em desespero (susto), recua um passo
    Pc = placa("TAR_ots"); pos = (4.45, 11.25, 0.15)
    trj = tr(MT, Pc, pos, "frente", 1, "desespero")
    st = ator(trj, tl)
    k = volta((tl - 0.05) / 0.3)
    st["pose"] = recuar(MT, "frente", tl, k * (1 - 0.3 * sv((tl - 0.8) / 0.5)))
    st["pos"] = V(pos) + [0, -0.15 * cl(tl / 0.35), 0]
    c = cam(Pc, (pos[0], pos[1], 1.4), tl, d, 1.02, 1.18, yf=0.42)
    return dict(placa="TAR_ots", cam=c, atores=[st], hora="tarde", tremida=(0.0, 0.4), susto=True)


# ============================================================ SEQUÊNCIA 7: noite, aviso e "maluco"
def P44(tl, d):   # "Ele sabia que aquilo aconteceria…": os ponteiros do relógio giram até a noite; o vidro reflete o céu escurecendo
    def ins(t):
        return GM.relogio_close(tl, k_aceso=0.15, giro=4.0 * sv(tl / d), noite=sv(tl / d), zoom=1.0 + 0.15 * saida(tl / d))
    return dict(insert=ins)


def P45(tl, d):   # "…naquela mesma noite.": close "determinado", o céu azul-roxo atrás dele
    Pc = placa("CRE_ots"); pos = (4.45, 11.25, 0.15)
    trj = tr(MT, Pc, pos, "frente", 1, "preocupacao"); trj.rosto(0.6, "determinado", (0.0, 0.0))
    st = ator(trj, tl)
    st["pose"] = pose(MT, "frente", tl, braco_d=8, antebraco_d=20, braco_e=-8, antebraco_e=-20, tronco=2 * sv((tl - 0.6) / 0.3))
    c = cam(Pc, (pos[0], pos[1], 1.4), tl, d, 1.0, 1.2, yf=0.42)
    return dict(placa="CRE_ots", cam=c, atores=[st], hora="crep")


def P46(tl, d):   # "Então correu até o homem…": correndo de perfil, com rastro de movimento
    Pc = placa("CRE_calcada")
    trj = andando(MT, Pc, (CAL_X, 7.6, 0.15), (0, 1, 0), tl, "determinado", tipo="correr")
    st = com_rastro(ator(trj, tl), lambda s: ator(trj, s), tl)
    c = cam(Pc, lambda s: V(trj.estado(s)["pos"], float) + [0.35, 0.3, 1.0], tl, d, 1.3, 1.42, yf=0.5)
    return dict(placa="CRE_calcada", cam=c, atores=[st], hora="crep", borrao=True)


def P47(tl, d):   # "…e tentou avisá-lo para não fazer aquilo.": por cima do ombro do homem; Matheus fala, mãos abertas pedindo calma
    Pc = placa("CRE_ots")
    sh = ator(tr(HO, Pc, (4.1, 11.2, 0.15), "costas", 1, None), tl, desfoque=10)
    trj = tr(MT, Pc, (4.85, 12.4, 0.15), "frente", 1, "preocupacao")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: maos_calma(MT, v, t, sv(tl_ / 0.35), tl_), ease=0.05)
    st = ator(trj, tl); st["fala"] = True
    c = cam(Pc, (4.75, 12.2, 1.3), tl, d, 1.3, 1.5, yf=0.45)
    return dict(placa="CRE_ots", cam=c, atores=[sh, st], hora="crep", foco_ator=1)


def P48(tl, d):   # "Mas o homem ficou assustado…": contraplano: o homem recua, espantado; crash-zoom curto
    Pc = placa("CRE_ots")
    sm = ator(tr(MT, Pc, (4.1, 11.2, 0.15), "costas", 1, None), tl, desfoque=10)
    trj = tr(HO, Pc, (4.95, 12.35, 0.15), "frente", 1, "surpresa")
    st = ator(trj, tl)
    st["pose"] = recuar(HO, "frente", tl, volta((tl - 0.1) / 0.3))
    st["pos"] = V((4.95, 12.35 + 0.18 * cl(tl / 0.4), 0.15))
    c = cam(Pc, (4.9, 12.4, 1.45), tl, d, 1.5, 1.8, yf=0.43)
    return dict(placa="CRE_ots", cam=c, atores=[sm, st], hora="crep", foco_ator=1, susto=True)


def P49(tl, d):   # "…chamou Matheus de maluco…": close do homem gritando "MALUCO!"; tremida e onda do grito
    Pc = placa("CRE_ots"); pos = (4.95, 12.55, 0.15)
    trj = tr(HO, Pc, pos, "frente", 1, "bravo")
    st = ator(trj, tl); st["fala"] = True
    st["pose"] = pose(HO, "frente", tl, tronco=4, cabeca=3, braco_d=24, antebraco_d=60, braco_e=-12, antebraco_e=-20)
    st["pose"]["dedos_d"] = HO.G.mao("apontar")
    c = cam(Pc, (pos[0], pos[1], 1.55), tl, d, 1.9, 2.15, yf=0.42)
    est = dict(placa="CRE_ots", cam=c, atores=[st], hora="crep", tremida=(0.55, 0.9), leg_fixo=None)
    fx(est, lambda cv, X: GM.grito_ondas(cv, *X.cabeca(0, 0.0, 0.25)[:2], X.cabeca(0)[2], tl, sv((tl - 0.5) / 0.2)))
    return est


def P50(tl, d):   # "…e foi embora.": o homem se afasta rápido; Matheus sozinho em primeiro plano, desfocado; pull-out
    Pc = placa("CRE_ots")
    sm = ator(tr(MT, Pc, (4.05, 11.0, 0.15), "costas", 1, None), tl, desfoque=8)
    trj = tr(HO, Pc, (4.95, 12.6, 0.15), "costas", 1, None)
    trj.faz(tipo="andar", t0=0.0, dur=99, eixo_vet=(0.0, 1.25, 0.0), sentido=1, vista="costas")
    st = ator(trj, tl)
    c = cam(Pc, (4.7, 13.0, 1.2), tl, d, 1.5, 1.05, yf=0.45)
    return dict(placa="CRE_ots", cam=c, atores=[sm, st], hora="crep", foco_ator=1)


def P51(tl, d):   # "Matheus decidiu segui-lo.": olhar firme; ele começa a andar e a câmera vai atrás (de costas, braços soltos)
    Pc = placa("CRE_ots")
    if tl < 0.55:
        st = ator(tr(MT, Pc, (4.6, 11.9, 0.15), "tres_quartos", -1, "determinado"), tl)
    else:
        trj = tr(MT, Pc, (4.6, 11.9, 0.15), "costas", 1, None)
        trj.faz(tipo="andar", t0=0.0, dur=99, eixo_vet=(0.0, 1.0, 0.0), sentido=1, vista="costas")
        st = ator(trj, tl - 0.55)
    c = cam(Pc, (4.6, 12.0 + 0.9 * sv((tl - 0.55) / 1.0), 1.2), tl, d, 1.2, 1.05, yf=0.45)
    return dict(placa="CRE_ots", cam=c, atores=[st], hora="crep")


# ============================================================ SEQUÊNCIA 8: no banco, a verdade
def P52(tl, d):   # "Só que, quando chegou ao banco…": a fachada à noite, asfalto molhado; Matheus chegando atrás de um poste
    Pc = placa("BAN_fachada")
    trj = andando(MT, Pc, (4.5, 8.4, 0.15), (0, 1, 0), tl, "determinado")
    st = ator(trj, tl)
    c = cam(Pc, lambda s: V(trj.estado(s)["pos"], float) + [0.3, 0.6, 1.9 - 0.5 * saida(s / d)], tl, d, 1.05, 1.25, yf=0.47)
    return dict(placa="BAN_fachada", cam=c, atores=[st], hora="noite")


def P53(tl, d):   # "…percebeu que alguma coisa…": o homem entrando no banco (MESMO enquadramento do plano 39, cor real)
    return _porta_banco(tl * 0.9 + 0.2, d)


def _dentro_homem(tl, Pc, pos=(11.0, 11.6), gesto=True, protege=0.0, olhar_rua=False):
    trj = tr(HO, Pc, (pos[0], pos[1], DENTRO), "frente", 1, "preocupacao")
    st = ator(trj, tl); st["fala"] = gesto
    if protege > 0:
        st["pose"] = bracos_abertos(HO, "frente", tl, protege, ab=34, ante=14)   # protege os clientes (72° virava um "T")
    elif gesto:
        st["pose"] = maos_calma(HO, "frente", tl, 0.8, tl)
    if olhar_rua and st["rosto"]:
        st["rosto"] = dict(st["rosto"], olhar=(-0.6, 0.0))
    return st


def P54(tl, d):   # "…estava diferente…": Matheus espia pelo vidro; lá dentro o homem fala com urgência, de mãos abertas
    Pc = placa("BAN_vidro")
    sm = ator(tr(MT, Pc, (6.15, 14.55, 0.15), "perfil", direcao_tela(Pc, (1, 0, 0)), "curioso"), tl, desfoque=0)
    sh = _dentro_homem(tl, Pc, (11.2, 11.8))
    cli = [ator(tr(FIG[2], Pc, (12.6, 12.9, DENTRO), "tres_quartos", -1, "preocupado"), tl), ator(tr(FIG[7], Pc, (13.3, 11.4, DENTRO), "tres_quartos", -1, "preocupado"), tl + 1)]
    c = cam(Pc, (9.0, 12.6, 1.3), tl, d, 1.25, 1.6, yf=0.47, curva=suave)
    return dict(placa="BAN_vidro", cam=c, atores=[sm, sh] + cli, hora="noite", foco_ator=1)


def P55(tl, d):   # "O homem não estava armado.": tela dividida: a mão com a pistola da visão × as mãos vazias do homem
    def ins(t):
        a = GM.visao(GM.mao_saca(0.0, 1.0, cv2.GaussianBlur(foto("P41", 0.2), (0, 0), 18)), tl, 1.0, "medo", moldura=False)
        b = foto_maos_vazias(tl)
        return GM.split_lr(a, b, sv(tl / 0.4), tl)
    return dict(insert=ins)


def foto_maos_vazias(tl):
    Pc = placa("BAN_interior")
    sh = _dentro_homem(tl, Pc, (11.0, 11.6))
    sh["pose"] = maos_calma(HO, "frente", tl, 1.0, tl)
    est = dict(placa="BAN_interior", cam=cam(Pc, (11.0, 11.6, 1.05), tl, 1.0, 3.4, 3.6, yf=0.5), atores=[sh], hora="noite", id="P55", t=tl, tl=tl)
    pos_estado(est, tl, 1.0)
    img, _ = render_cena(est, 0, tl, tl)
    return img


def P56(tl, d):   # "Na verdade, estava tentando impedir um assalto!": o homem na frente dos clientes, braços abertos; manda abaixar
    Pc = placa("BAN_interior")
    sh = _dentro_homem(tl, Pc, (11.0, 11.6), gesto=True, protege=volta((tl - 0.2) / 0.4), olhar_rua=True)
    at = [sh]
    for j, (P, (x, y)) in enumerate(_CLIENTES + [(FIG[5], (13.8, 12.3))]):
        s = ator(tr(P, Pc, (x + 0.3, y, DENTRO), "perfil", -1 if j % 2 == 0 else 1, "preocupado"), tl + j)
        s["pose"] = ajoelhar(P, tl, sv((tl - 0.9 - 0.15 * j) / 0.5))   # de PERFIL, ajoelhados com as mãos na nuca
        at.append(s)
    c = cam(Pc, (11.6, 12.2, 1.1), tl, d, 1.35, 1.6, yf=0.47, curva=suave)
    return dict(placa="BAN_interior", cam=c, atores=at, hora="noite", foco_ator=0)


def P57(tl, d):   # "Matheus tinha interpretado…": Matheus do lado de fora; "curioso" que vira preocupação
    Pc = placa("BAN_rua"); pos = (5.65, 12.7, 0.15)
    trj = tr(MT, Pc, pos, "perfil", direcao_tela(Pc, (1, 0, 0)), "curioso"); trj.rosto(0.8, "preocupacao", None)
    st = ator(trj, tl)
    c = cam(Pc, (pos[0], pos[1], 1.4), tl, d, 2.2, 2.6, yf=0.43)
    return dict(placa="BAN_rua", cam=c, atores=[st], hora="noite")


_REBOBINA = [("P42", 0.9), ("P41", 0.3), ("P40", 0.6), ("P39", 1.2)]


def P58(tl, d):   # "…a visão completamente errado.": a visão do banco volta de trás para a frente (rebobinar) e termina no rosto dele
    def ins(t):
        u = cl(tl / (d - 0.45))
        if u < 1.0:
            i = min(len(_REBOBINA) - 1, int(u * len(_REBOBINA))); pid, tt = _REBOBINA[i]
            f = u * len(_REBOBINA) - i
            img = quadro_base(INI[pid] + max(0.0, tt * (1 - f)))
            return GM.rebobinar(img, tl, 1.0)
        a = quadro_base(INI["P57"] + 1.6)
        return GM.rebobinar(a, tl, 1 - sv((tl - d + 0.45) / 0.4))
    return dict(insert=ins)


# ============================================================ SEQUÊNCIA 9: o criminoso e a nova visão
def P59(tl, d):   # "Mas, de repente…": close do Matheus parado; push-in lento (a trilha silencia)
    Pc = placa("BAN_rua"); pos = (5.65, 12.7, 0.15)
    st = ator(tr(MT, Pc, pos, "perfil", direcao_tela(Pc, (1, 0, 0)), "preocupacao"), tl + 1)
    c = cam(Pc, (pos[0], pos[1], 1.45), tl, d, 2.8, 3.1, yf=0.42)
    return dict(placa="BAN_rua", cam=c, atores=[st], hora="noite")


CRIM = (3.6, 9.0, 0.15)


def P60(tl, d):   # "…ouviu um grito atrás dele.": nuca do Matheus na frente, silhueta escura ao fundo; o foco passa para o fundo
    Pc = placa("BAN_rua"); pos = (5.65, 12.7, 0.15)
    k = sv((tl - 0.35) / 0.5)
    sm = ator(tr(MT, Pc, pos, "perfil", direcao_tela(Pc, (1, 0, 0)), "surpresa"), tl, desfoque=1 + 9 * k)
    sm["pose"] = recuar(MT, "perfil", tl, 0.4 * volta((tl - 0.3) / 0.25))
    sc = ator(tr(CR, Pc, CRIM, "frente", 1, "bravo"), tl, desfoque=9 * (1 - k))
    sc["pose"] = pose(CR, "frente", tl, braco_d=8, braco_e=-8)
    c = cam(Pc, (4.6, 10.6, 1.4), tl, d, 1.6, 1.9, yf=0.45)
    est = dict(placa="BAN_rua", cam=c, atores=[sm, sc], hora="noite", tremida=(0.3, 0.6), foco_ator=1 if k > 0.5 else 0, susto=True)
    est["foco_m"] = None
    return est


def P61(tl, d):   # "Quando se virou…": Matheus se vira (antecipação e giro); chicote de 0,13 s
    Pc = placa("BAN_porta"); pos = (5.85, 12.4, 0.15)
    trj = tr(MT, Pc, pos, "perfil", direcao_tela(Pc, (1, 0, 0)), "surpresa")
    trj.faz(tipo="virar", t0=0.25, vistas=["perfil", "tres_quartos", "frente"], passo=0.09, direcao=-1)
    st = ator(trj, tl, borrao=True)
    if tl < 0.25:
        st["pose"] = pose(MT, "perfil", tl, tronco=4 * sv(tl / 0.2), cabeca=3 * sv(tl / 0.2))
    c = cam(Pc, (pos[0], pos[1], 1.4), tl, d, 2.4, 2.7, yf=0.43)
    return dict(placa="BAN_porta", cam=c, atores=[st], hora="noite", borrao=True, susto=True)


def P62(tl, d):   # "…viu um criminoso apontando uma arma…": boné e balaclava, contraluz do poste, pistola apontada (ponto de vista)
    Pc = placa("BAN_rua")
    trj = tr(CR, Pc, (4.5, 9.4, 0.15), "tres_quartos", direcao_tela(Pc, (0, 1, 0)), "bravo")
    st = ator(trj, tl)
    p = pose(CR, "tres_quartos", tl)
    M_ = CR.H.esqueleto(p, "tres_quartos"); o = M_["braco_d"].mapXY(0, 0); Lb = CR.H.OSS["braco"] + CR.H.OSS["antebraco"]
    CR.G.ik_braco(p, "tres_quartos", "d", (o.x() - Lb * 0.9, o.y() - 0.06 - 0.06 * volta(tl / 0.3)), cotovelo=None)
    p["dedos_d"] = CR.G.mao("punho"); st["pose"] = p; st["arma"] = "d"; st["arma_lado"] = st["direcao"]
    c = cam(Pc, (4.5, 9.4, 1.35), tl, d, 1.9, 2.4, yf=0.45)
    return dict(placa="BAN_rua", cam=c, atores=[st], hora="noite", exp_extra=-0.15)


def P63(tl, d):   # "…em sua direção.": close do olho arregalado (susto); a luz vermelha da rua no rosto; crash-zoom
    def ins(t):
        return GM.olho_close(tl, abertura=volta(tl / 0.2), susto=True, vermelho=0.8, mergulho=0.04 * tl)
    return dict(insert=ins, susto=True)


def P64(tl, d):   # "E naquele instante…": o relógio acende sozinho e o ciano sobe pelo braço
    def ins(t):
        img = GM.relogio_close(tl, k_aceso=sv(tl / 0.4), noite=1.0, zoom=1.15 - 0.15 * saida(tl / d))
        s, cv = GM._surf(img); GM.luz_braco(cv, (OW * 0.5, OH * 0.5), (-OW * 0.1, OH * 0.95), sv((tl - 0.3) / 0.8), 260); return GF.snap(s)
    return dict(insert=ins, relogio_fx=1)


def P65(tl, d):   # "…Matheus teve uma nova visão…": mergulho no olho (a visão seguinte entra com a tela rasgando como vidro)
    def ins(t):
        return GM.olho_close(tl, abertura=1.0, susto=False, reflexo=foto("P67", 1.0), mergulho=sv((tl - 0.3) / (d - 0.3)) * 0.85, ciano=0.9, vermelho=0.4)
    return dict(insert=ins)


def P66(tl, d):   # visão (vermelha, escura): a câmera corre baixa até a manga cinza-azulada e a mão parada do homem
    Pc = placa("BAN_interior"); vt = visao_t(tl)
    st = ator(tr(HO, Pc, (11.3, 12.4, DENTRO), "perfil", 1, "dormindo"), 1.0)
    st["pose"] = pose(HO, "perfil", 1.0, braco_d=-150, antebraco_d=-20, braco_e=160, antebraco_e=-10, coxa_d=-15, canela_d=20)
    deitar(st, -90)
    c = cam(Pc, (11.6, 12.4, 0.35), tl, d, 1.8, 3.2, yf=0.6, curva=suave)
    return dict(placa="BAN_interior", cam=c, atores=[st], hora="noite", visao="medo", exp_extra=-0.35)


def P67(tl, d):   # visão: o homem caído no piso, olhos fechados, papéis espalhados; SEM sangue e sem mostrar a causa
    # câmera baixa de dentro do banco (de cima, o boneco deitado virava um risco)
    Pc = placa("BAN_interior")
    st = ator(tr(HO, Pc, (12.15, 11.35, DENTRO), "perfil", 1, "dormindo"), 1.0)
    st["pose"] = pose(HO, "perfil", 1.0, braco_d=-12, antebraco_d=-25, braco_e=8, antebraco_e=-10, coxa_d=-15, canela_d=20)
    deitar(st, 90)      # de costas no piso: o rosto (olhos fechados) para cima, braços ao longo do corpo
    c = cam(Pc, (11.9, 11.6, 0.4), tl, d, 1.15, 1.03, yf=0.55, curva=suave)
    est = dict(placa="BAN_interior", cam=c, atores=[st], hora="noite", visao="medo", exp_extra=-0.3)

    def papeis(cv, X):
        x, y, u = X.cabeca(0); G8.papeis(cv, x + 0.6 * u, y + 0.4 * u, u * 0.8, 7, 0.0)
    obj(est, papeis)
    return est


# ============================================================ SEQUÊNCIA 10: gancho final
def P68(tl, d):   # "Será que Matheus conseguiria…": close com o ciano e o vermelho; a pistola em primeiro plano, desfocada
    Pc = placa("BAN_porta")
    sc = ator(tr(CR, Pc, (5.0, 8.9, 0.15), "costas", 1, None), tl, desfoque=12)
    p = pose(CR, "costas", tl); p["braco_d"] = -60; p["antebraco_d"] = -10; sc["pose"] = p
    trj = tr(MT, Pc, (5.85, 12.4, 0.15), "frente", 1, "medo")
    st = ator(trj, tl, relogio=0.8)
    st["pose"] = recuar(MT, "frente", tl, 0.5)
    c = cam(Pc, (5.7, 11.9, 1.45), tl, d, 2.2, 2.5, yf=0.42)
    est = dict(placa="BAN_porta", cam=c, atores=[sc, st], hora="noite", foco_ator=1, susto=True)
    fx(est, lambda cv, X: GM.luz_rosto(cv, *X.cabeca(1)[:2], X.cabeca(1)[2], 0.8))
    return est


def P69(tl, d):   # "…mudar aquele futuro?": super close do olho com o reflexo do homem caído
    def ins(t):
        return GM.olho_close(tl, abertura=0.95, susto=False, reflexo=foto("P67", 1.5), mergulho=0.08 * sv(tl / d), ciano=0.5, vermelho=0.5)
    return dict(insert=ins)


def P70(tl, d):   # "Continua no episódio 2…": a fachada à noite, Matheus e o criminoso pequenos; o homem pelo vidro; cartão
    Pc = placa("BAN_geral")
    sm = ator(tr(MT, Pc, (5.4, 12.0, 0.15), "tres_quartos", -1, "medo"), tl)
    sm["pose"] = recuar(MT, "tres_quartos", tl, 0.4)
    sc = ator(tr(CR, Pc, (4.3, 9.6, 0.15), "tres_quartos", 1, "bravo"), tl)
    p = pose(CR, "tres_quartos", tl); M_ = CR.H.esqueleto(p, "tres_quartos"); o = M_["braco_d"].mapXY(0, 0)
    CR.G.ik_braco(p, "tres_quartos", "d", (o.x() + 1.0, o.y() - 0.1), cotovelo=None); p["dedos_d"] = CR.G.mao("punho"); sc["pose"] = p; sc["arma"] = "d"
    sh = ator(tr(HO, Pc, (9.6, 11.2, DENTRO), "frente", 1, "preocupacao"), tl)
    c = cam(Pc, (5.5, 11.0, 1.7), tl, d, 1.8, 1.15, yf=0.45, curva=suave)
    return dict(placa="BAN_geral", cam=c, atores=[sm, sc, sh], hora="noite", cartela=sv((tl - 0.4) / 0.6))


# ============================================================ lista de planos
SUBS = {}


def _c(pal, t_aprox, ant=0.08):
    cands = [p["ini"] for p in PAL if _limpa(p["w"]) == pal.lower()]
    return round(min(cands, key=lambda x: abs(x - t_aprox)) - ant, 3)


def _planos():
    L = [("P01", 0.0, P01, None), ("P02", _c("descobrir", 1.27), P02, "corte"), ("P02b", _c("tudo", 1.89, 0.04), P02b, "corte"),
         ("P02c", _c("acontecer", 2.51, 0.06), P02c, "corte"), ("P03", _c("na", 2.97), P03, "corte"), ("P04", _c("simplesmente", 5.33), P04, "corte"),
         ("P05", _c("tocando", 5.89), P05, "crash"), ("P06", _c("foi", 7.26), P06, "flash_ciano"), ("P07", _c("que", 8.55), P07, "corte"),
         ("P08", _c("tudo", 10.02), P08, "chicote"), ("P09", _c("quando", 12.19), P09, "corte"), ("P10", _c("em", 13.01), P10, "corte"),
         ("P11", _c("mas", 14.34), P11, "corte"), ("P12", _c("matheus", 17.17), P12, "crash"), ("P13", _c("uma", 17.61), P13, "crash"),
         ("P14", _c("ele", 19.61), P14, "mergulho"), ("P15", _c("uma", 22.39), P15, "corte"), ("P16", _c("e", 23.55), P16, "chicote"),
         ("P17", _c("o", 24.77), P17, "crash"), ("P18", _c("em", 25.82), P18, "estilhaco"), ("P19", _c("visão", 27.25), P19, "corte"),
         ("P20", _c("matheus", 28.66), P20, "corte"), ("P21", _c("achando", 30.49), P21, "corte"), ("P22", _c("resolveu", 32.93), P22, "chicote"),
         ("P23", _c("dessa", 34.87), P23, "corte"), ("P24", _c("viu", 35.57), P24, "flash_dourado"), ("P25", _c("que", 37.49), P25, "corte"),
         ("P26", _c("foi", 39.73), P26, "estilhaco_dourado"), ("P27", _c("ele", 41.18), P27, "crash"), ("P28", _c("o", 42.53), P28, "corte"),
         ("P29", _c("no", 44.59), P29, "chicote"), ("P30", _c("começou", 46.89), P30, "corte"), ("P31", _c("desconhecidos", 47.61), P31, "corte"),
         ("P32", _c("para", 48.29), P32, "corte"), ("P33", _c("o", 48.95), P33, "corte"), ("P34", _c("até", 50.93), P34, "corte"),
         ("P35", _c("encontrou", 52.91), P35, "corte"), ("P36", _c("aquele", 53.77), P36, "corte"), ("P37", _c("quando", 55.72), P37, "corte"),
         ("P38", _c("viu", 57.13), P38, "crash"), ("P39", _c("o", 58.81), P39, "vidro"), ("P40", _c("sacando", 60.69), P40, "crash"),
         ("P41", _c("e", 61.45), P41, "corte"), ("P41b", _c("várias", 62.09, 0.12), P41b, "corte"), ("P41c", _c("pessoas", 62.51, 0.06), P41c, "corte"),
         ("P42", _c("se", 62.97), P42, "corte"), ("P43", _c("matheus", 64.53), P43, "estilhaco"), ("P44", _c("ele", 66.41), P44, "chicote"),
         ("P45", _c("naquela", 67.97), P45, "corte"), ("P46", _c("então", 69.57), P46, "chicote"), ("P47", _c("e", 70.71), P47, "corte"),
         ("P48", _c("mas", 73.26), P48, "crash"), ("P49", _c("chamou", 75.01), P49, "corte"), ("P50", _c("e", 76.23), P50, "corte"),
         ("P51", _c("matheus", 77.57), P51, "corte"), ("P52", _c("só", 78.85), P52, "chicote"), ("P53", _c("percebeu", 80.97), P53, "corte"),
         ("P54", _c("estava", 82.49), P54, "corte"), ("P55", _c("o", 83.91), P55, "flash"), ("P56", _c("na", 85.89), P56, "corte"),
         ("P57", _c("matheus", 88.86), P57, "corte"), ("P58", _c("a", 90.27), P58, "corte"), ("P59", _c("mas", 92.75), P59, "corte"),
         ("P60", _c("ouviu", 93.93), P60, "crash"), ("P61", _c("quando", 95.47), P61, "chicote"), ("P62", _c("viu", 96.36), P62, "corte"),
         ("P63", _c("em", 98.21), P63, "crash"), ("P64", _c("e", 99.31), P64, "corte"), ("P65", _c("matheus", 100.71), P65, "crash"),
         ("P66", _c("dessa", 102.51), P66, "vidro"), ("P67", _c("que", 104.63), P67, "corte"), ("P68", _c("será", 107.43), P68, "estilhaco"),
         ("P69", _c("mudar", 108.63), P69, "crash"), ("P70", _c("continua", 110.39, 0.45), P70, "corte")]
    out = []
    for i, (pid, ini, fn, ent) in enumerate(L):
        fim = L[i + 1][1] if i + 1 < len(L) else FIM_VOZ + FIM_CARTELA
        out.append((pid, ini, fim, fn, ent))
    return out


PLANOS = _planos(); INI = {p[0]: p[1] for p in PLANOS}; DUR = PLANOS[-1][2]
ANTERIOR = {PLANOS[i][0]: PLANOS[i - 1][0] for i in range(1, len(PLANOS))}

MAPA = [("imagina", "P01", "a calçada lotada do alto"), ("pessoa", "P03", "o rosto e a multidão"), ("tocando", "P05", "o toque: anel ciano e relógio aceso"),
        ("matheus", "P07", "apresentação com o rótulo MATHEUS"), ("manhã", "P08", "o centro do bairro de manhã"), ("esbarrou", "P09", "o homem vem no sentido contrário"),
        ("homem", "P10", "o esbarrão", 1), ("mãos", "P11", "as mãos se tocando"), ("visão", "P13", "o olho arregalado e o mergulho", 1),
        ("correndo", "P14", "o homem correndo"), ("rua", "P15", "a avenida movimentada", 2), ("carro", "P16", "o carro derrapando"),
        ("controle", "P17", "o carro gira, faróis estouram"), ("desapareceu", "P19", "a visão some; o relógio apaga"), ("nada", "P20", "olha a mão e o relógio"),
        ("imaginando", "P21", "balança a cabeça"), ("tocar", "P22", "toca no ombro da mulher"), ("mulher", "P24", "a mulher em casa com o celular"),
        ("notícia", "P24", "a tela do celular brilha"), ("chorar", "P25", "lágrimas de alegria"), ("percebeu", "P26", "de volta ao ponto"),
        ("futuro", "P28", "o anel de luz varre a calçada", 1), ("incrível", "P29", "comemora"), ("desconhecidos", "P31", "toques rápidos"),
        ("eles", "P33", "time-lapse até a tarde"), ("tarde", "P34", "o centro no fim da tarde"), ("homem", "P36", "a lupa sobre o homem real (aquele homem da primeira visão)", 3),
        ("encostou", "P37", "a mão no braço"), ("pior", "P38", "relógio vermelho, o olho"), ("banco", "P39", "o homem entra no banco", 1),
        ("arma", "P40", "a mão tira a pistola genérica", 1), ("pessoas", "P41c", "rostos assustados", 2), ("chão", "P42", "todos se jogam no chão", 1),
        ("desesperado", "P43", "o desespero"), ("noite", "P45", "naquela mesma noite: o céu azul-roxo atrás dele"), ("correu", "P46", "correndo"),
        ("avisá-lo", "P47", "fala com as mãos pedindo calma"), ("assustado", "P48", "o homem recua"), ("maluco", "P49", "MALUCO!"),
        ("embora", "P50", "ele vai embora"), ("segui-lo", "P51", "vai atrás dele"), ("banco", "P52", "a fachada do banco", 2),
        ("diferente", "P54", "espia pelo vidro"), ("armado", "P55", "pistola × mãos vazias"), ("assalto", "P56", "protege os clientes"),
        ("errado", "P58", "a visão rebobinando"), ("grito", "P60", "o grito atrás dele"), ("virou", "P61", "ele se vira"),
        ("criminoso", "P62", "o criminoso de boné e balaclava"), ("direção", "P63", "o olho arregalado"), ("instante", "P64", "o relógio acende sozinho"),
        ("visão", "P65", "o mergulho no olho", 6), ("caído", "P67", "o homem caído no chão"), ("futuro", "P69", "o olho com o reflexo", 2),
        ("continua", "P70", "CONTINUA NO EPISÓDIO 2")]


# ============================================================ legendas
DESTAQUES = {"FUTURO", "QUALQUER", "PESSOA", "TOCANDO", "NELA", "MATHEUS", "ESBARROU", "HOMEM", "MÃOS", "VISÃO", "ASSUSTADORA", "CORRENDO",
             "CARRO", "CONTROLE", "DESAPARECEU", "NADA", "TOCAR", "MULHER", "NOTÍCIA", "FELICIDADE", "PERCEBEU", "INCRÍVEL", "DESCONHECIDOS",
             "TARDE", "PIOR", "BANCO", "ARMA", "CHÃO", "DESESPERADO", "NOITE", "MALUCO", "ARMADO", "ASSALTO", "ERRADO", "GRITO", "CRIMINOSO",
             "NOVA", "CAÍDO", "MUDAR", "EPISÓDIO", "2"}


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
        palavras = ['"MALUCO!"' if w.startswith("MALUCO") else w for w in palavras]
        dest = [x[0]["w"].upper().strip('"') for x in b if x[0]["w"].upper().strip('"') in DESTAQUES]
        out.append({"ini": round(ini, 3), "fim": round(fim, 3), "txt": " ".join(palavras), "dest": dest + (['"MALUCO!"'] if any(w.startswith('"MALUCO') for w in palavras) else [])})
    return out


LEG = GF.Legendas(legendas())

# Olho branco arregalado ("surpresa", "medo", "desespero") SÓ nos planos de susto (regra do diretor, 03/12/2026)
SUSTO = {"P09": "o esbarrão (surpresa do choque)", "P10": "o esbarrão", "P11": "as mãos se tocam no susto do esbarrão",
         "P13": "a visão assustadora (olho arregalado)", "P14": "o homem correndo desesperado (visão)", "P18": "saindo da visão assustadora",
         "P41": "clientes assustados (visão)", "P41b": "clientes assustados", "P41c": "clientes assustados", "P42": "todos se jogam no chão (visão)",
         "P43": "Matheus desesperado", "P48": "o homem fica assustado", "P60": "o grito atrás dele", "P61": "vira para o grito",
         "P63": "a arma apontada (olho arregalado)", "P68": "a arma apontada", "P70": "a arma apontada (de longe)"}


# ============================================================ estado e quadro
def plano_em(t):
    for p in PLANOS:
        if p[1] <= t < p[2]:
            return p
    return PLANOS[-1]


def pos_estado(est, tl, d):
    for st in est.get("atores", []):
        st["pose"] = AN.corrigir_cruzamento(st["P"], st["pose"], st["vista"])
        if st.get("rosto") is not None:
            e = dict(st["rosto"])
            for k, v in R24.EXTRAS.items():
                e.setdefault(k, v)
            if st.get("fala"):
                boca_fala(e, est.get("t", tl) + 0.37 * len(st["P"].nome))
            st["rosto"] = e
    for sub in [est.get("mistura", (None,))[0]]:
        if sub:
            pos_estado(sub, tl, d)
    return est


def estado(t):
    pid, ini, fim, fn, ent = plano_em(t); tl = t - ini
    est = fn(tl, fim - ini); est.update(id=pid, tl=tl, entrada=ent, t=t, dur=fim - ini)
    if est.get("mistura"):
        est["mistura"][0].update(id=pid, tl=tl, t=t)
    pos_estado(est, tl, fim - ini)
    return est


_BASE = {}


def quadro_base(t, n=None):
    """Imagem do quadro sem legenda nem marca d'água (também usada nas transições e nos reflexos)."""
    key = round(t * FPS * 2) / 2
    if key in _BASE:
        return _BASE[key]
    n = int(round(t * FPS)) if n is None else n
    est = estado(t); tl = est["tl"]
    if est.get("insert"):
        img = est["insert"](t)
    else:
        img, _ = render_cena(est, n, t, tl)
        if est.get("mistura"):
            b, k = est["mistura"]
            if k > 0.01:
                img2, _ = render_cena(b, n, t, tl); img = (img * (1 - k) + img2 * k).astype(np.uint8)
            if est.get("timelapse"):
                s, cv = GM._surf(img); GM.timelapse_sombra(cv, est["timelapse"]); img = GF.snap(s)
    if est.get("lupa_visao"):
        k = est["lupa_visao"]; fo = GM.visao(foto("P14", 0.5 + 0.5 * tl), t, 1.0, "medo", moldura=False)
        img = _lupa_com(img, fo, OW * 0.72, OH * 0.3, 230, k)
    if est.get("visao"):
        img = GM.visao(img, t, 1.0, est["visao"])
    if est.get("vislumbre") and tl >= est["vislumbre"][0]:
        k = sv((tl - est["vislumbre"][0]) / 0.08); img = GM.vislumbre(img, t, k, est["vislumbre"][1])
    if est.get("clarao") and tl >= est["clarao"][0]:
        img = GM.clarao(img, sv((tl - est["clarao"][0]) / est["clarao"][1]))
    if est.get("cartela") is not None:
        img = GM.cartela_continua(img, t, est["cartela"])
    _BASE[key] = img
    if len(_BASE) > 40:
        _BASE.pop(next(iter(_BASE)))
    return img


def _lupa_com(img, conteudo, ox, oy, r, k):
    """Lupa oval com outra imagem dentro (o relance da visão 1 sobre o homem real)."""
    if k <= 0:
        return img
    rr = max(4, int(r * GF.pop(cl(k))))
    c = cv2.resize(conteudo, (int(OW * 0.5), int(OH * 0.5)))
    h, w = c.shape[:2]; crop = c[h // 2 - rr:h // 2 + rr, w // 2 - rr:w // 2 + rr]
    crop = cv2.resize(crop, (2 * rr, 2 * rr))
    m = np.zeros((2 * rr, 2 * rr), np.float32); cv2.ellipse(m, (rr, rr), (rr, rr), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    out = img.copy(); y0, x0 = int(oy - rr), int(ox - rr)
    sub = out[y0:y0 + 2 * rr, x0:x0 + 2 * rr]; mm = m[:sub.shape[0], :sub.shape[1], None] * cl(k * 2)
    out[y0:y0 + 2 * rr, x0:x0 + 2 * rr] = (sub * (1 - mm) + crop[:sub.shape[0], :sub.shape[1]] * mm).astype(np.uint8)
    cv2.circle(out, (int(ox), int(oy)), rr, (111, 243, 255), 6, cv2.LINE_AA)
    return out


def _fim_anterior(pid):
    a = ANTERIOR.get(pid)
    if a is None:
        return None
    ini = INI[a]; fim = next(p[2] for p in PLANOS if p[0] == a)
    return quadro_base(fim - 1.0 / FPS)


def quadro(n, legenda=True):
    t = n / FPS
    img = quadro_base(t, n).copy()
    est = estado(t); tl = est["tl"]; ent = est["entrada"]
    rosto_y = None
    if not est.get("insert") and est.get("atores"):
        Pc = placa(est["placa"]); fa = est.get("foco_ator")
        sts = est["atores"]; st_r = sts[fa] if fa is not None else min(sts, key=lambda s: proj_ator(Pc, s)[0][2])
        _, rosto_y, _ = cabeca_tela(Pc, est["cam"], st_r)
    if est.get("borrao") and not est.get("insert"):          # desfoque de movimento vetorial (obturador de 180°)
        img = HD.desfoque_movimento(img, quadro_base(t + 1 / (2 * FPS)))
    if ent in ("vidro",) and tl < 0.55:
        prev = _fim_anterior(est["id"]); img = GM.rasgar_vidro(prev, img, tl / 0.55)
    elif ent in ("estilhaco", "estilhaco_dourado") and tl < 0.5:
        prev = _fim_anterior(est["id"]); img = GM.estilhacar(prev, img, tl / 0.5, alvo=(OW * 0.55, OH * 0.72))
    elif ent == "mergulho" and tl < 0.25:
        img = GM.onda(img, 1 - tl / 0.25)
    elif ent == "crash" and tl < 0.2:
        img = V22.crash(img, tl / 0.2)
    elif ent == "chicote" and tl < 0.16:
        img = V22.chicote(img, tl / 0.16, 1 if zlib.crc32(est["id"].encode()) % 2 else -1)
    elif ent == "flash" and tl < 0.12:
        img = GM.clarao(img, 0.85 * (1 - tl / 0.12))
    elif ent == "flash_ciano" and tl < 0.16:
        img = GM.clarao(img, 0.75 * (1 - tl / 0.16), (150, 245, 255))
    elif ent == "flash_dourado" and tl < 0.16:
        img = GM.clarao(img, 0.75 * (1 - tl / 0.16), (255, 226, 150))
    if est.get("impacto") is not None and est["impacto"] <= tl < est["impacto"] + 2.0 / FPS:
        img = _impacto(img)
    trm = est.get("tremida")
    if trm and trm[0] <= tl <= trm[1]:
        rng = np.random.default_rng(n); f = est.get("tremida_forca", 1.0)
        amp = 0.012 * OW * f * (1 - 0.7 * (tl - trm[0]) / max(1e-3, trm[1] - trm[0]))
        Mt = np.float32([[1.03, 0, rng.uniform(-amp, amp) - 0.015 * OW], [0, 1.03, rng.uniform(-amp, amp) - 0.015 * OH]])
        img = cv2.warpAffine(img, Mt, (OW, OH), borderMode=cv2.BORDER_REFLECT)
    img = V22.acabamento(img, n, vinheta=0.75 if est.get("insert") else 1.05, papel=0.0, grao=0.0)
    img = HD.final_hd(img)
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.drawImage(GF.skimg(img), 0, 0)
    if legenda and t < FIM_VOZ + 0.1 and not est.get("sem_legenda") and est.get("cartela", 0) < 0.3:
        LEG.desenhar(cv, t, rosto_y, fixo=est.get("leg_fixo"))
    GF.marca_dagua(cv)
    return GF.snap(s)


def _impacto(img):
    g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY); m = (g > np.percentile(g, 62)).astype(np.float32)
    base = np.zeros_like(img); base[:] = (10, 26, 44)
    out = base * (1 - m[..., None]) + np.array([200, 250, 255]) * m[..., None]
    s, cv = GM._surf(out.astype(np.uint8)); GF.raios(cv, OW / 2, OH * 0.45, 0.0, cor=0xFF9FF6FF, n=22, r0=200, r1=1600, a=0.35)
    return GF.snap(s)


# ============================================================ saída
def segmento(n0, n1, saida_):
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "pipe:0",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-tune", "animation", "-pix_fmt", "yuv420p", str(saida_)], stdin=subprocess.PIPE)
    for n in range(n0, n1):
        ff.stdin.write(np.ascontiguousarray(quadro(n)).tobytes())
        if (n - n0) % 60 == 0:
            print(f"{saida_.name}: {n - n0}/{n1 - n0}", flush=True)
    ff.stdin.close(); ff.wait()


def gravar_saidas():
    sd = P_ / "saida"; sd.mkdir(exist_ok=True); mapa = []
    for item in MAPA:
        pal, pid, acao = item[:3]; ini = INI[pid]
        cands = sorted(p["ini"] for p in PAL if _limpa(p["w"]) == pal.lower() and p["ini"] >= ini - 0.1)
        tt = cands[0] if cands else None
        real = plano_em(tt)[0] if tt is not None else None
        mapa.append(dict(palavra=pal, t=round(tt, 3) if tt is not None else None, plano=pid, plano_no_instante=real, acao=acao))
    (sd / "mapa_fala_imagem.json").write_text(json.dumps(mapa, ensure_ascii=False, indent=1) + "\n")
    (sd / "legendas.json").write_text(json.dumps(LEG.b, ensure_ascii=False, indent=1) + "\n")
    (sd / "planos.json").write_text(json.dumps([dict(id=p[0], ini=p[1], fim=round(p[2], 3), entrada=p[4]) for p in PLANOS], ensure_ascii=False, indent=1) + "\n")
    (sd / "susto.json").write_text(json.dumps(SUSTO, ensure_ascii=False, indent=1) + "\n")


def main():
    a = sys.argv; N = int(round(DUR * FPS))
    gravar_saidas()
    if "--png" in a:
        pasta = Path(a[a.index("--png") + 1]); pasta.mkdir(parents=True, exist_ok=True)
        lista = []
        for x in a[a.index("--quadros") + 1].split(","):
            if x in INI:
                fim = next(p[2] for p in PLANOS if p[0] == x); lista.append(int(round((INI[x] + fim) / 2 * FPS)))
            elif ":" in x:
                pid, s_ = x.split(":"); lista.append(int(round((INI[pid] + float(s_)) * FPS)))
            else:
                lista.append(int(x))
        for n in lista:
            cv2.imwrite(str(pasta / f"q{n:04d}_{plano_em(n / FPS)[0]}.jpg"), cv2.cvtColor(quadro(n), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
            print("ok", n, plano_em(n / FPS)[0], flush=True)
        return
    if "--seg" in a:
        segmento(int(a[a.index("--de") + 1]), int(a[a.index("--ate") + 1]), Path(a[a.index("--seg") + 1])); return
    simult = int(os.environ.get("TRABALHADORES", "2")); trab = int(os.environ.get("SEGMENTOS", "8"))
    tmp = P_ / "_cache" / "segmentos"; tmp.mkdir(parents=True, exist_ok=True)
    cortes = [round(N * i / trab) for i in range(trab + 1)]
    so = os.environ.get("SO_SEG")
    fila = [int(x) for x in so.split(",")] if so else list(range(trab)); rodando = []
    if not so:
        for f in tmp.glob("seg_*.mp4"):
            f.unlink()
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
