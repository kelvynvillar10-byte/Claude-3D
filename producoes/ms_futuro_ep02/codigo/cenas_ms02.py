#!/usr/bin/env python3
"""Minissérie "E se Matheus pudesse ver o futuro de qualquer pessoa?", EPISÓDIO 2 — decupagem, animação e composição.
Segue o PLANEJAMENTO aprovado pelo diretor (11/12/2026, "Aprovado… pode continuar"): 70 planos, narração exata do roteiro,
continuidade do EP1 (mesmo Matheus, mesmo banco à noite, mesmo centro do bairro), visões azuis com distorção (o fogo continua
laranja), explosão em camadas, Rafael com o visual fixo, o motivo da tragédia NÃO é revelado.
Motor: motor_ms02.py (padrão aprovado: rosto v24 chamativo, HD, lente cinematográfica, sombra da silhueta, mãos naturais).
Regras permanentes: olho branco arregalado só nos planos da lista SUSTO; braço nunca cruzando; caminhada de perfil e vista
seguindo o passo; agachar/ir ao chão de perfil; mão nunca atravessa apoio; a pistola aponta para o alvo (nunca para quem
segura); nada robótico (tempos desencontrados, olhar antes de mover); o rosto do criminoso nunca aparece.
Uso: cenas_ms02.py [--png pasta --quadros ID,ID:s,N...] | [--seg arq --de N --ate M] | (sem argumentos: vídeo sem áudio)
PREVIA_PLACAS=1 usa as placas de prévia (testes de pose e tempo).
"""
import os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from motor_ms02 import *            # noqa: F401,F403
import motor_ms02 as M              # noqa: E402

FIM_CARTELA = 2.2


def _limpa(w):
    return w.lower().strip('.,!?…":')


def k_(tl, t0, dur=0.3):
    return suave((tl - t0) / dur)


def direcao_tela(Pc, vet):
    dx, _ = AT.eixo_tela(Pc); return 1 if float(np.dot(dx[:2], np.asarray(vet, float)[:2])) >= 0 else -1


def vista_do_passo(Pc, vet):
    """A vista segue a direção do passo NA TELA (regra de 10/12/2026)."""
    v = np.asarray(vet, float)[:2]; v = v / np.linalg.norm(v); dx, dz = AT.eixo_tela(Pc)
    if abs(float(np.dot(dx[:2], v))) >= 0.6:
        return "perfil"
    return "costas" if float(np.dot(dz[:2], v)) > 0 else "frente"


def andando(P, Pc, p0, vet, tl, rosto="neutro", tipo="andar", mult=1.0, fase0=0.0, vista="auto", dur=99.0):
    v = np.asarray(vet, float); v = v / np.linalg.norm(v); d = direcao_tela(Pc, v)
    if vista == "auto":
        vista = vista_do_passo(Pc, v)
    trj = tr(P, Pc, p0, vista, d, rosto)
    trj.faz(tipo=tipo, t0=0.0, dur=dur, eixo_vet=tuple(v * mult), sentido=1, vista=vista, direcao=d, fase0=fase0)
    return trj


def passantes(Pc, tl, itens, rosto="neutro", tipo="andar"):
    """Figurantes andando: (P, x, y0, sentido_y, mult, fase). Velocidades e fases diferentes (nada em sincronia)."""
    out = []
    for P, x, y0, sy, mult, fa in itens:
        trj = andando(P, Pc, (x, y0, 0.15), (0.0, sy, 0.0), tl, rosto=rosto, mult=mult, fase0=fa, tipo=tipo)
        out.append(ator(trj, tl + fa))
    return out


def visao_t(tl):
    return tl * 0.7          # câmera lenta dentro da visão


def dedos_mix(a, b, k):
    return {c: ([x + (y - x) * k for x, y in zip(a[c], b[c])] if isinstance(a[c], list) else a[c] + (b[c] - a[c]) * k) for c in a}


def olhar_maos(P, v, t, k=1.0):
    """Olha as próprias mãos: os dois antebraços vindo para a câmera (escorço), cotovelos baixos, mãos do próprio lado."""
    p = pose(P, v, t, braco_e=-10 * k, antebraco_e=-108 * k, braco_d=12 * k, antebraco_d=104 * k, cabeca=9 * k)
    p["dedos_e"] = P.G.mao("aberta"); p["dedos_d"] = P.G.mao("aberta"); p["mao_vista_d"] = p["mao_vista_e"] = "palma"
    return p


# Formas de braço (graus): (cotovelo abaixo da horizontal, para fora do ombro; antebraço a partir da vertical para cima, + = para fora)
FORMAS = {
    "ergue":   (58, 4),      # mãos para o alto, palmas para a frente (calma diante da arma)
    "explica": (80, 52),     # cotovelo junto do corpo, antebraço aberto para o lado, palma para cima
    "olha":    (80, 6),      # cotovelo baixo, antebraço em pé diante do ombro, dorso para a câmera (olhar as palmas); mãos separadas
    "relogio": (78, -22),    # o pulso do relógio erguido diante do próprio lado do peito (sem passar do meio)
    "punho":   (72, 0),    # punho fechado erguido diante do peito, do próprio lado
}


def braco_forma(P, v, base, l, a_cot, b_ant):
    """Ângulos do braço `l` para a forma pedida: cotovelo na direção a_cot (abaixo da horizontal, PARA FORA do próprio ombro) e
    antebraço na direção b_ant (da vertical para cima; + para fora). O lado 'para fora' vem do esqueleto (ombro em relação ao meio
    do corpo), nunca de convenção de sinal; das duas soluções da IK fica a do cotovelo mais perto do desejado. A mão nunca passa do meio."""
    H = P.H; Mb = H.esqueleto(base, v); o = Mb[f"braco_{l}"].mapXY(0, 0); sg = 1.0 if o.x() >= 0 else -1.0
    l1 = H.OSS["braco"]; ex_, ey_ = H.ENCAIXE[base.get(f"mao_vista_{l}") or H.VISTA_MAO[v]]; l2 = math.hypot(ex_, H.OSS["antebraco"] + ey_)
    a, b = math.radians(a_cot), math.radians(b_ant)
    cx, cy = o.x() + sg * l1 * math.cos(a), o.y() + l1 * math.sin(a)
    hx, hy = cx + sg * l2 * math.sin(b), cy - l2 * math.cos(b)
    hx = sg * max(0.32, sg * hx)
    sols = []
    for cvb in (1, -1):
        f = dict(base); P.G.ik_braco(f, v, l, (hx, hy), cotovelo=cvb)
        e = H.esqueleto(f, v)[f"antebraco_{l}"].mapXY(0, 0)
        inv = bool(P.G.cotovelo_invertido(f, v, l)[0])
        sols.append((inv, math.hypot(e.x() - cx, e.y() - cy), cvb, f))
    f = sorted(sols, key=lambda s_: s_[:2])[0][3]
    return f[f"braco_{l}"], f[f"antebraco_{l}"]


def maos_forma(P, v, t, formas, k=1.0, mao="aberta", palma=True, pose_fn=None, **extra):
    """formas: {lado: nome em FORMAS ou (a_cot, b_ant)}."""
    p = (pose_fn or pose)(P, v, t, **extra); b = dict(p)
    for l, fm in formas.items():
        if l in ("mao", "palma"):
            continue
        a_cot, b_ant = FORMAS[fm] if isinstance(fm, str) else fm
        if palma:
            b[f"mao_vista_{l}"] = "palma"
        bb, aa = braco_forma(P, v, b, l, a_cot, b_ant)
        p[f"braco_{l}"] = b.get(f"braco_{l}", 0.0) + (bb - b.get(f"braco_{l}", 0.0)) * k
        p[f"antebraco_{l}"] = b.get(f"antebraco_{l}", 0.0) + (aa - b.get(f"antebraco_{l}", 0.0)) * k
        p[f"dedos_{l}"] = P.G.mao(mao)
        if palma:
            p[f"mao_vista_{l}"] = "palma"
    return p


def maos_erguidas(P, v, t, k=1.0, tl=0.0, alt=None):
    """Mãos erguidas, palmas para a frente (calma diante da arma): cotovelo para fora e abaixo do ombro, antebraço para cima;
    as duas mãos com tempos levemente diferentes (nada em sincronia)."""
    b1 = 3.0 * math.sin(2 * math.pi * 0.55 * tl); b2 = 3.0 * math.sin(2 * math.pi * 0.47 * tl + 1.3)
    return maos_forma(P, v, t, {"d": (58 + b1, 4), "e": (60 + b2, 6)}, k)


def olhar_maos_ik(P, v, t, k=1.0):
    return maos_forma(P, v, t, {"d": "olha", "e": (82, 9)}, k, palma=False, cabeca=9 * k)


def relogio_ik(P, v, t, k=1.0):
    return maos_forma(P, v, t, {"e": "relogio"}, k, mao="relaxada", palma=False, cabeca=8 * k)


def explica(P, v, t, tl, k=1.0, fase=0.0):
    """Fala com as mãos abertas: cotovelos junto do corpo, antebraços abrindo e fechando devagar, cada mão no seu tempo."""
    a = 6 * math.sin(2 * math.pi * 0.6 * tl + fase); b = 6 * math.sin(2 * math.pi * 0.5 * tl + fase + 1.1)
    return maos_forma(P, v, t, {"d": (80, 52 + a), "e": (80, 48 + b)}, k)


def aceno(P, v, t, tl, k=1.0, lado="d"):
    """Aceno com o antebraço PARA CIMA (regra do rig) e a mão balançando."""
    s = 1 if lado == "d" else -1
    kw = {f"braco_{lado}": s * 120 * k, f"antebraco_{lado}": s * (34 + 14 * math.sin(tl * 6.5)) * k}
    p = pose(P, v, t, **kw); p[f"dedos_{lado}"] = P.G.mao("aberta"); p[f"mao_vista_{lado}"] = "palma"; return p


def lado_arma(P, v, alvo_H):
    """O braço da pistola é o do lado do alvo (ombro do mesmo lado no esqueleto): o braço nunca cruza o peito para mirar."""
    if v == "perfil":                 # de perfil os dois ombros estão no mesmo lugar: a pistola fica na mão direita
        return "d"
    M_ = P.H.esqueleto(pose(P, v, 0.0), v)
    return min("de", key=lambda l: abs(M_[f"braco_{l}"].mapXY(0, 0).x() - alvo_H[0]))


def braco_arma(P, v, t, alvo_H, mao="punho", base=None, lado=None):
    """Braço da pistola por IK até um ponto (H, referencial do desenho); punho fechado; braço do lado do alvo."""
    l = lado or lado_arma(P, v, alvo_H)
    p = ik_estavel(P, v, pose(P, v, t, base=base), l, alvo_H); p[f"dedos_{l}"] = P.G.mao(mao); return p


# ---------------------------------------------------------------- objetos desenhados
def pasta_mao(cv, mx, my, u, dr):
    """Pasta executiva genérica (sem marca), pendurada na mão."""
    w, h = 0.42 * u, 0.3 * u
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(mx - w / 2, my + 0.03 * u, w, h), 0.03 * u, 0.03 * u), GF.pt(0xFF3B2A20))
    cv.drawRect(skia.Rect.MakeXYWH(mx - w / 2, my + 0.03 * u + h * 0.42, w, h * 0.05), GF.pt(0xFF2A1D16))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(mx - w * 0.15, my - 0.03 * u, w * 0.3, 0.07 * u), 0.03 * u, 0.03 * u), GF.borda(0xFF2A1D16, 0.025 * u))


def chaveiro_mao(cv, mx, my, u, dr):
    """Chaveiro pendurado (argola e duas chaves genéricas)."""
    cv.drawCircle(mx, my + 0.06 * u, 0.045 * u, GF.borda(0xFFD9D4C8, 0.012 * u))
    for i, a in enumerate((-12, 14)):
        cv.save(); cv.translate(mx, my + 0.1 * u); cv.rotate(a)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-0.012 * u, 0, 0.024 * u, 0.13 * u), 0.008 * u, 0.008 * u), GF.pt(0xFFE3C46A if i else 0xFFC8CDD4))
        cv.restore()


def pistola_chao(cv, x, y, s, ang):
    """A pistola caída (vista de lado, com o cabo)."""
    cv.save(); cv.translate(x, y); cv.rotate(ang)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-6 * s / 100, -22 * s / 100, 20 * s / 100, 46 * s / 100), 4 * s / 100, 4 * s / 100), GF.pt(0xFF15161A))
    cv.restore()
    G2.pistola_na_mao(cv, x, y, s, ang, 1)


def braco_primeiro_plano(cv, ombro, mao, alvo, u, desf=10):
    """O braço do criminoso em primeiro plano, desfocado (manga escura, luva preta) e a pistola com o cano no alvo."""
    lay = skia.Paint(); lay.setImageFilter(skia.ImageFilters.Blur(desf, desf)); cv.saveLayer(None, lay)
    p = GF.borda(0xFF17181D, 0.55 * u); p.setStrokeCap(skia.Paint.kRound_Cap); cv.drawLine(*ombro, *mao, p)
    cv.drawCircle(mao[0], mao[1], 0.2 * u, GF.pt(0xFF0E0F12))
    ang = math.degrees(math.atan2(alvo[1] - mao[1], abs(alvo[0] - mao[0]) + 1e-6)); lado_ = 1 if alvo[0] >= mao[0] else -1
    G2.pistola_na_mao(cv, mao[0], mao[1] - 0.05 * u, 0.62 * u, ang * lado_, lado_)
    cv.restore()


# ============================================================ posições (mundo, m)
CAL_X = -5.1
MT_BAN = (5.85, 12.4, 0.15)           # o Matheus na porta do banco (fim do EP1)
CR_BAN = (4.3, 9.6, 0.15)             # o criminoso
VIG = (6.35, 14.3, 0.15)              # o vigia na porta (lado de lá do Matheus)
DENTRO = 0.15
TOM_BAN = "noite"


# ============================================================ SEQUÊNCIA 1: diante da arma, a lembrança
def P01(tl, d):   # "Matheus estava diante de…": por cima do ombro do criminoso: a pistola desfocada apontada para o Matheus
    Pc = placa("BAN_crim_ots"); pos = (5.55, 12.35, 0.15)
    trj = tr(MT, Pc, pos, "frente", 1, "medo")
    st = ator(trj, tl)
    k = 0.75 + 0.15 * math.sin(tl * 1.3)
    st["fpose"] = lambda s: maos_erguidas(MT, "frente", s, 0.85 + 0.15 * sv(s / 0.6), s, alt=0.74)
    c = cam(Pc, (pos[0], pos[1], 1.35), tl, d, 1.25, 1.42, xf=0.5, yf=0.42)
    est = dict(placa="BAN_crim_ots", cam=c, atores=[st], hora="noite", foco_ator=0, susto=True)

    def braco(cv, X):
        hx, hy, u = X.cabeca(0)
        braco_primeiro_plano(cv, (OW * 1.05, OH * 0.98), (OW * 0.74 - 6 * math.sin(tl * 2), OH * 0.66), (hx, hy), u * 1.7, desf=14)
    fx(est, braco)
    est["alvo_arma"] = "cabeca0"
    return est


def P02(tl, d):   # "…um criminoso armado…": de perfil, braço estendido para o Matheus (fora do quadro), contraluz
    Pc = placa("BAN_perfil")
    trj = tr(CR, Pc, CR_BAN, "perfil", direcao_tela(Pc, (0, 1, 0)), "bravo")
    st = ator(trj, tl)
    st["fpose"] = lambda s: braco_arma(CR, "perfil", s, (3.2, -(CR.altura_H * 0.79) - 0.05 * math.sin(s * 2.2)))
    st["arma"] = "d"; st["alvo_mundo"] = (MT_BAN[0], MT_BAN[1], 1.5)
    c = cam(Pc, (CR_BAN[0], CR_BAN[1] - 1.0, 1.35), tl, d, 1.35, 1.55, yf=0.45)
    return dict(placa="BAN_perfil", cam=c, atores=[st], hora="noite", exp_extra=-0.15)


def _mt_porta(tl, rosto, zoom0, zoom1, d, fpose=None, relogio=0.0, crim=True, yf=0.42):
    Pc = placa("BAN_porta")
    trj = tr(MT, Pc, MT_BAN, "frente", 1, rosto); st = ator(trj, tl, relogio=relogio)
    if fpose:
        st["fpose"] = fpose
    at = [st]
    if crim:
        sc = ator(tr(CR, Pc, (4.55, 8.75, 0.15), "costas", 1, None), tl, desfoque=12)
        sc["fpose"] = lambda s: pose(CR, "costas", s, braco_d=8, antebraco_d=6, braco_e=-8, antebraco_e=-6)
        at.insert(0, sc)
    c = cam(Pc, (MT_BAN[0], MT_BAN[1] - 0.1, 1.42), tl, d, zoom0, zoom1, yf=yf)
    return dict(placa="BAN_porta", cam=c, atores=at, hora="noite", foco_ator=len(at) - 1), Pc


def P03(tl, d):   # "…sem saber o que fazer.": close (susto): os olhos vão de um lado para o outro, mãos pedindo calma
    est, Pc = _mt_porta(tl, "medo", 2.1, 2.45, d, fpose=lambda s: maos_erguidas(MT, "frente", s, 1.0, s, alt=0.76 + 0.04 * sv(s / 0.4)))
    st = est["atores"][-1]
    ol = (0.55 if (tl // 0.45) % 2 == 0 else -0.5, 0.05)
    st["rosto"] = dict(st["rosto"] or {}, olhar=ol)
    est["susto"] = True
    return est


def P04(tl, d):   # "Mas, naquele instante…": o relógio: o resto do brilho ciano pisca uma vez
    def ins(t):
        return GM.relogio_close(tl, k_aceso=0.15 + 0.75 * janela(tl, 0.6, 0.95, 0.12, 0.3), noite=1.0, zoom=1.0 + 0.22 * saida(tl / d))
    return dict(insert=ins, relogio_fx=1)


def P05(tl, d):   # "…lembrou da visão que tinha acabado de ter.": super close do olho; mergulho na pupila
    def ins(t):
        mg = sv((tl - 0.7) / (d - 0.7)) * 0.9 if tl > 0.7 else 0.0
        return GM.olho_close(tl, abertura=1.0, susto=False, reflexo=foto("P06", 1.0), mergulho=mg, ciano=0.85, vermelho=0.25)
    return dict(insert=ins)


def P06(tl, d):   # visão: o homem caído no piso (mesmo enquadramento do P67 do EP1), papéis, sem sangue e sem causa
    Pc = placa("BAN_interior")
    st = ator(tr(HO, Pc, (12.15, 11.35, DENTRO), "perfil", 1, "dormindo"), 1.0)
    st["pose"] = pose(HO, "perfil", 1.0, braco_d=-12, antebraco_d=-25, braco_e=8, antebraco_e=-10, coxa_d=-15, canela_d=20)
    deitar(st, 90); st["sem_vivo"] = True
    c = cam(Pc, (11.9, 11.6, 0.4 + 0.12 * saida(tl / d)), tl, d, 1.15, 1.06, yf=0.55, curva=suave)
    est = dict(placa="BAN_interior", cam=c, atores=[st], hora="noite", visao="medo", exp_extra=-0.3)

    def papeis(cv, X):
        x, y, u = X.cabeca(0); G8.papeis(cv, x + 0.6 * u, y + 0.4 * u, u * 0.8, 7, 0.0)
    obj(est, papeis)
    return est


# ============================================================ SEQUÊNCIA 2: a decisão e o grito
def P07(tl, d):   # "Só que dessa vez…": a oval racha; close: preocupação → determinado (troca na piscada)
    est, Pc = _mt_porta(tl, "preocupacao", 2.5, 2.3, d, fpose=lambda s: pose(MT, "frente", s, braco_d=8, antebraco_d=22, braco_e=-8, antebraco_e=-22,
                                                                                         tronco=2.5 * sv((s - 0.75) / 0.35)))
    st = est["atores"][-1]
    st["rosto"] = MT.A.rosto_com_piscada("preocupacao" if tl < 0.8 else "determinado", tl)
    return est


def P08(tl, d):   # "…decidiu que não deixaria aquilo acontecer.": a mão fecha, dedo a dedo, até o punho; o relógio apaga
    est, Pc = _mt_porta(tl, "determinado", 3.0, 3.35, d, crim=False, relogio=0.35 * (1 - sv(tl / 1.2)))
    st = est["atores"][-1]

    def fp(s):
        p = maos_forma(MT, "frente", s, {"e": "punho"}, 1.0, mao="punho", palma=False, cabeca=6)
        a, b = MT.G.mao("aberta"), MT.G.mao("punho")
        dd = {}
        for i, c in enumerate(("indicador", "medio", "anelar", "minimo")):
            kk = sv((s - 0.35 - 0.09 * i) / 0.4); dd[c] = [x + (y - x) * kk for x, y in zip(a[c], b[c])]
        kp = sv((s - 0.75) / 0.35); dd["polegar"] = [x + (y - x) * kp for x, y in zip(a["polegar"], b["polegar"])]
        dd["abertura"] = 1 - sv((s - 0.35) / 0.7); p["dedos_e"] = dd
        return p
    st["fpose"] = fp
    est["cam"] = cam(Pc, (MT_BAN[0], MT_BAN[1], 1.0), tl, d, 2.7, 3.0, xf=0.5, yf=0.5)
    return est


def P09(tl, d):   # "Matheus gritou para todos se afastarem…": boca aberta, braço apontando a calçada; crash e tremida
    est, Pc = _mt_porta(tl, "bravo", 1.75, 2.0, d, crim=False)
    st = est["atores"][-1]
    st["fpose"] = lambda s: (lambda p: (p.update(dedos_d=MT.G.mao("aberta"), mao_vista_d="palma"), p)[1])(
        pose(MT, "frente", s, braco_d=78 * volta(s / 0.3), antebraco_d=12, braco_e=-10, antebraco_e=-18, tronco=4, cabeca=3))
    e = dict(st["rosto"] or {}); e.update(boca="aberta", abertura=0.55 + 0.25 * abs(math.sin(tl * 7)), largura=1.0, dentes=True); st["rosto"] = e
    st["sem_fala_auto"] = True
    est["tremida"] = (0.1, 0.45)
    fx(est, lambda cv, X: GM.grito_ondas(cv, *X.cabeca(0, 0.0, 0.25)[:2], X.cabeca(0)[2], tl, sv((tl - 0.1) / 0.2)))
    return est


_PASS_BAN = [(FIG[7], (5.2, 15.6)), (FIG[10], (4.6, 17.0)), (FIG[2], (5.6, 18.2)), (FIG[0], (4.9, 6.5))]


def P10(tl, d):   # "…e chamou a atenção…": plano aberto; os passantes viram a cabeça, cada um num tempo; o vigia olha
    Pc = placa("BAN_geral")
    sm = ator(tr(MT, Pc, MT_BAN, "tres_quartos", -1, "bravo"), tl)
    sm["fpose"] = lambda s: pose(MT, "tres_quartos", s, braco_d=60, antebraco_d=10, braco_e=-10, antebraco_e=-14)
    sc = ator(tr(CR, Pc, CR_BAN, "tres_quartos", direcao_tela(Pc, (0, 1, 0)), "bravo"), tl)
    sc["fpose"] = lambda s: braco_arma(CR, "tres_quartos", s, (1.9, -(CR.altura_H * 0.76)))
    sc["arma"] = lado_arma(CR, "tres_quartos", (1.9, 0)); sc["alvo_mundo"] = (MT_BAN[0], MT_BAN[1], 1.4)
    at = [sm, sc]
    for j, (P, (x, y)) in enumerate(_PASS_BAN + [(VG, VIG[:2])]):
        t0 = 0.18 + 0.23 * j + 0.07 * (j % 2)
        trj = tr(P, Pc, (x, y, 0.15), "perfil", 1 if j % 2 else -1, "neutro")
        trj.faz(tipo="virar", t0=t0, vistas=["perfil", "tres_quartos"], passo=0.1, direcao=-1 if y > 12.4 else 1)
        trj.rosto(t0 + 0.12, "preocupacao", (0.0, 0.0))
        at.append(ator(trj, tl))
    c = cam(Pc, (5.4, 12.0, 1.6), tl, d, 1.55, 1.15, yf=0.45, curva=suave)
    return dict(placa="BAN_geral", cam=c, atores=at, hora="noite")


_RAJ = [(VG, (6.35, 13.3)), (FIG[7], (5.9, 13.9)), (FIG[10], (6.15, 14.5))]


def P11(tl, d, i=0):   # rajada de 3 rostos virando (0,5 s cada): o vigia, uma senhora e um rapaz
    Pc = placa("BAN_porta"); P, (x, y) = _RAJ[i]
    trj = tr(P, Pc, (x, y, 0.15), "perfil", -1, "neutro")
    trj.faz(tipo="virar", t0=0.06, vistas=["perfil", "tres_quartos"], passo=0.08, direcao=-1)
    trj.rosto(0.12, "preocupacao", (-0.4, 0.0))
    st = ator(trj, tl + 0.0 * i)
    c = cam(Pc, (x, y, AE.altura(P) * 0.9), tl, 0.5, 3.05, 3.5, yf=0.42)       # punch-in curto em cada rosto
    return dict(placa="BAN_porta", cam=c, atores=[st], hora="noite")


def P11b(tl, d):
    return P11(tl, d, 1)


def P11c(tl, d):
    return P11(tl, d, 2)


def P12(tl, d):   # "A confusão foi enorme!": gente correndo para longe e se abaixando; uma sacola cai; o criminoso se distrai
    Pc = placa("BAN_calcada")
    it = [(FIG[1], 4.9, 13.5, 1, 1.0, 0.0), (FIG[3], 5.6, 12.0, 1, 1.1, 0.35), (FIG[8], 4.3, 14.8, 1, 0.92, 0.6), (FIG[6], 6.0, 15.5, 1, 1.05, 0.2)]
    at = passantes(Pc, tl, it, rosto="preocupacao", tipo="correr")
    sc = ator(tr(CR, Pc, CR_BAN, "tres_quartos", -1, "bravo"), tl)
    sc["fpose"] = lambda s: braco_arma(CR, "tres_quartos", s, (2.6 + 0.15 * math.sin(s * 2.1), -(CR.altura_H * 0.66)), base=None)
    sc["arma"] = lado_arma(CR, "tres_quartos", (2.6, 0)); sc["alvo_mundo"] = (5.0, 15.0, 1.3)
    s5 = ator(tr(FIG[4], Pc, (5.3, 11.2, 0.15), "perfil", 1, "preocupacao"), tl)       # um passante se abaixa, de perfil
    s5["pose"] = ajoelhar(FIG[4], tl, sv((tl - 0.3) / 0.45))
    at += [sc, s5, ator(tr(MT, Pc, MT_BAN, "frente", 1, "determinado"), tl)]
    c = cam(Pc, (5.3, 12.5, 1.25), tl, d, 1.15, 1.3, yf=0.45)
    est = dict(placa="BAN_calcada", cam=c, atores=at, hora="noite", tremida=(0.0, 0.35), borrao=True)

    def sacola(cv, X):          # a sacola cai da mão de quem corre
        k = cl((tl - 0.25) / 0.45); x0, y0 = X.tela((5.6, 13.2, 0.95 * (1 - k * k) + 0.18))
        _, yb = X.tela((5.6, 13.2, 0.15)); u = max(6.0, (yb - X.tela((5.6, 13.2, 1.15))[1]))
        cv.save(); cv.translate(x0, y0); cv.rotate(70 * k)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-0.18 * u, -0.2 * u, 0.36 * u, 0.36 * u), 0.04 * u, 0.04 * u), GF.pt(0xFFE9E2D2))
        cv.restore()
    obj(est, sacola)
    return est


# ============================================================ SEQUÊNCIA 3: o criminoso contido, o homem escapa
# v2 (11/12/2026, pedido do diretor: "mais cinematográfico, mostrar os outros segurando no braço dele e ele se rendendo").
# Todos de PERFIL virados para +y (o lado do Matheus; dl = -1 na BAN_perfil): um ponto local (hx, hy) em H de um ator vira
# y_mundo = y_pos + hx * u (u = metros por H), e a altura é -hy * u. Assim a mão de quem segura vai ao braço de quem é seguro.
CB = (CR_BAN[0], CR_BAN[1] + 0.3, CR_BAN[2])           # o criminoso nesta sequência (um pouco à esquerda: cabe com quem o segura)


def _u(P):
    return AE.altura(P) / P.altura_H


def _ponto_de(PA, poseA, yA, alvo):
    """Ponto do corpo de A no mundo (y, altura): alvo = ('mao'|'cotovelo'|'ombro'|'meio'|'biceps', lado)."""
    M_ = PA.H.esqueleto(mao_anatomica("perfil", poseA, PA), "perfil"); tipo, l = alvo
    if tipo == "mao":
        hx, hy = PA.G.encaixe_mundo(mao_anatomica("perfil", poseA, PA), "perfil", l)
    else:
        o = M_[f"antebraco_{l}" if tipo in ("cotovelo", "meio") else f"braco_{l}"].mapXY(0, 0); hx, hy = o.x(), o.y()
        if tipo == "biceps":          # meio do braço (entre o ombro e o cotovelo)
            c_ = M_[f"antebraco_{l}"].mapXY(0, 0); hx, hy = (hx + c_.x()) / 2, (hy + c_.y()) / 2
        if tipo == "meio":            # meio do antebraço (entre o cotovelo e a mão)
            mx, my = PA.G.encaixe_mundo(mao_anatomica("perfil", poseA, PA), "perfil", l); hx, hy = (hx + mx) / 2, (hy + my) / 2
    return yA + hx * _u(PA), -hy * _u(PA)


def _segura(PB, poseB, yB, lado, ponto, k=1.0, mao="punho", frente=1):
    """B (de perfil, em yB, virado para +y com frente=1 ou para -y com frente=-1) leva a mão 'lado' até o ponto (y, altura)
    do mundo, com a IK estável."""
    alvo = (frente * (ponto[0] - yB) / _u(PB), -ponto[1] / _u(PB))
    if k <= 0:
        return poseB
    f = ik_estavel(PB, "perfil", poseB, lado, alvo); p = dict(poseB)
    for j in (f"braco_{lado}", f"antebraco_{lado}"):
        p[j] = poseB.get(j, 0.0) + (f[j] - poseB.get(j, 0.0)) * k
    p[f"dedos_{lado}"] = PB.G.mao(mao if k > 0.6 else "aberta"); return p


def _crim_agarrado(tl):
    """Pose do criminoso no agarrão: mira o Matheus; no contato (0,22 s) o braço armado é forçado para baixo (cano para o chão),
    o tronco dá um tranco para trás e depois curva; a mão abre e solta a pistola em 1,0 s."""
    kb = sv((tl - 0.25) / 0.45)                                   # o braço vai descendo à força
    alvo = (1.25 - 0.35 * kb, -(CR.altura_H * (0.74 - 0.33 * kb)))
    p = braco_arma(CR, "perfil", tl, alvo)
    tranco = janela(tl, 0.22, 0.5, 0.06, 0.25)
    p["tronco"] = -9 * tranco + 12 * sv((tl - 0.5) / 0.4); p["cabeca"] = -8 * tranco + 10 * sv((tl - 0.55) / 0.4)
    if tl > 0.95:
        p["dedos_d"] = CR.G.mao("aberta")
    return p


def _suaviza_bracos(p, vizinhos):
    """Média dos ângulos dos braços com as poses de instantes vizinhos (janela centrada de 0,2 s): a IK que persegue um
    ponto em movimento troca de sentido muitas vezes por segundo (tremor no QA); a média tira isso sem atrasar a mão."""
    for j in ("braco_d", "antebraco_d", "braco_e", "antebraco_e"):
        vals = [p.get(j, 0.0)] + [q.get(j, 0.0) for q in vizinhos]
        p[j] = sum(vals) / len(vals)
    return p


def P13(tl, d):   # "O criminoso acabou…": o vigia avança e agarra com as duas mãos o braço armado e o força para baixo; o passante segura o outro braço
    Pc = placa("BAN_perfil"); dl = direcao_tela(Pc, (0, 1, 0))
    pc = _crim_agarrado(tl)
    sc = ator(tr(CR, Pc, CB, "perfil", dl, "bravo"), tl); sc["pose"] = pc; sc["sem_vivo"] = True
    sc["arma"] = "d" if tl <= 1.0 else None; sc["alvo_mundo"] = None
    # o vigia entra pela frente, do lado da arma (vindo da porta do banco), virado para o criminoso: crava as duas mãos no
    # pulso armado e força o braço para baixo; mais perto da câmera, as mãos dele ficam por cima do antebraço
    def _vig(s):
        kv = sv(s / 0.24); yv = CB[1] + 1.2 - 0.45 * kv; pcs = _crim_agarrado(s)
        pv = pose(VG, "perfil", tl, tronco=8 * kv + 5 * janela(s, 0.22, 0.7), cabeca=6 * kv)
        pv = _segura(VG, pv, yv, "d", _ponto_de(CR, pcs, CB[1], ("mao", "d")), k=sv((s - 0.04) / 0.2), frente=-1)
        pv = _segura(VG, pv, yv, "e", _ponto_de(CR, pcs, CB[1], ("meio", "d")), k=sv((s - 0.1) / 0.2), frente=-1)
        return pv, yv
    pv, yv = _vig(tl); _suaviza_bracos(pv, [_vig(tl + dt)[0] for dt in (-0.1, -0.05, 0.05, 0.1)])   # a mão segue o pulso sem tremer
    sv_ = ator(tr(VG, Pc, (CB[0] - 0.18, yv, 0.15), "perfil", -dl, "determinado"), tl); sv_["pose"] = pv; sv_["sem_vivo"] = True
    # o passante chega um instante depois, por trás, e segura o outro braço e o ombro
    def _pas(s):
        kp = sv((s - 0.12) / 0.28); yp = CB[1] - 0.95 + 0.42 * kp; pcs = _crim_agarrado(s)
        pp = pose(FIG[4], "perfil", tl + 0.4, tronco=6 * kp, cabeca=6 * kp)
        pp = _segura(FIG[4], pp, yp, "d", _ponto_de(CR, pcs, CB[1], ("cotovelo", "e")), k=sv((s - 0.3) / 0.2))
        pp = _segura(FIG[4], pp, yp, "e", _ponto_de(CR, pcs, CB[1], ("biceps", "e")), k=sv((s - 0.36) / 0.2))
        return pp, yp
    pp, yp = _pas(tl); _suaviza_bracos(pp, [_pas(tl + dt)[0] for dt in (-0.1, -0.05, 0.05, 0.1)])
    sp = ator(tr(FIG[4], Pc, (CB[0] - 0.12, yp, 0.15), "perfil", dl, "determinado"), tl + 0.4); sp["pose"] = pp; sp["sem_vivo"] = True
    z = 1.15 + 0.3 * volta((tl - 0.16) / 0.3) + 0.06 * sv(tl / d)        # crash-zoom no agarrão e um push-in curto
    c = cam(Pc, (CB[0], CB[1] + 0.16, 1.32 - 0.12 * sv((tl - 0.3) / 0.5)), tl, d, z, z, yf=0.47)
    est = dict(placa="BAN_perfil", cam=c, atores=[sp, sc, sv_], hora="noite", tremida=(0.2, 0.55), foco_ator=1, clarao=(0.2, 0.03), clarao_saida=0.12)

    def cai(cv, X):                 # a pistola escapa da mão aberta e cai (continua no P14)
        if tl <= 1.0:
            return
        (mx, my), u = X.mao(1, "d"); g = (tl - 1.0) / 0.29
        pistola_chao(cv, mx + 0.4 * u * g, my + 6.0 * u * g * g, 0.6 * u, 25 + 160 * g)
    obj(est, cai, frente=True)
    return est


def P14(tl, d):   # "…sendo contido…": rente ao chão molhado: a pistola cai, desliza para longe e espirra água
    Pc = placa("BAN_rente")
    est = dict(placa="BAN_rente", cam=cam(Pc, (4.9, 10.3, 0.15), tl, d, 1.35, 1.5, yf=0.55), atores=[], hora="noite", borrao=True)
    k = cl(tl / 0.85); xs = 4.6 + 0.9 * saida(k); ys = 10.0 + 1.1 * saida(k)
    zq = max(0.0, 0.55 * (1 - tl / 0.18)) if tl < 0.18 else 0.0

    def arma(cv, X):
        x, y = X.tela((xs, ys, 0.16 + zq)); x2, _ = X.tela((xs + 0.25, ys, 0.16)); s = abs(x2 - x) * 1.25 + 30
        pistola_chao(cv, x, y, s, -8 + 380 * saida(k))
        for i in range(18):                         # o espirro de água
            a = math.pi * (0.1 + 0.8 * GM._hash(i, 4)); r = s * (0.3 + 1.6 * cl((tl - 0.18) / 0.4)) * (0.4 + GM._hash(i, 5))
            dx, dy = math.cos(a) * r, -math.sin(a) * r * 0.7 + 0.6 * s * cl((tl - 0.18) / 0.4) ** 2
            al = 0.8 * (1 - cl((tl - 0.18) / 0.55))
            if tl > 0.18:
                cv.drawCircle(x - s * 0.6 + dx, y + dy, 2 + 4 * GM._hash(i, 6), GF.pt(0xFFD8ECFF, al))
    obj(est, arma)
    est["prof_objs"] = 2.2
    return est


def _contido(tl, foco_homem=0.0, homem_fala=False, vg=None):
    """O criminoso RENDIDO (v2): de joelhos, de perfil, ergue as duas mãos abertas (rendição); o vigia, na frente e virado
    para ele, segura os dois pulsos erguidos; o passante, atrás, segura o outro braço. tl = 0 é o começo do P15."""
    Pc = placa("BAN_perfil"); dl = direcao_tela(Pc, (0, 1, 0))
    kj = 0.85 + 0.15 * sv(tl / 0.25)                   # já vem descendo do agarrão (P13/P14) e assenta nos joelhos
    pc = ajoelhar(CR, tl, kj, maos=0.0)
    km = sv((tl - 0.05) / 0.4)                          # as mãos sobem, abertas: ele se rende
    # mãos ao alto por FORMA (a IK dobrava o cotovelo até a mão ir para trás da cabeça): braço sobe pela frente até a
    # vertical (por cima do ombro, atrás do rosto), antebraço quase reto (dobra anatômica pequena); o rosto fica livre; os dois lados com ângulos diferentes
    for l, ab, aa in (("d", -174.0, -10.0), ("e", -181.0, -6.0)):
        pc[f"braco_{l}"] = pc.get(f"braco_{l}", 0.0) + (ab - pc.get(f"braco_{l}", 0.0)) * km
        pc[f"antebraco_{l}"] = pc.get(f"antebraco_{l}", 0.0) + (aa - pc.get(f"antebraco_{l}", 0.0)) * km
        pc[f"dedos_{l}"] = CR.G.mao("aberta")
    pc["tronco"] = 4 + 1.2 * math.sin(tl * 3.1)        # tronco ereto, respirando ofegante
    pc["cabeca"] = 1 + 3 * sv((tl - 0.3) / 0.4)        # a cabeça desce um pouco: rendido (o rosto continua à vista)
    sc = ator(tr(CR, Pc, CB, "perfil", dl, None), tl); sc["pose"] = pc; sc["sem_vivo"] = True
    yv = CB[1] + 0.75                                  # o vigia na frente, virado para ele: os dois pulsos erguidos
    pv = pose(VG, "perfil", tl, tronco=6, cabeca=10)
    pv = _segura(VG, pv, yv, "d", _ponto_de(CR, pc, CB[1], ("mao", "d")), k=sv((tl - 0.25) / 0.25), frente=-1)
    pv = _segura(VG, pv, yv, "e", _ponto_de(CR, pc, CB[1], ("mao", "e")), k=sv((tl - 0.32) / 0.25), frente=-1)   # os dois pulsos erguidos: nada por cima do rosto
    sv_ = ator(tr(VG, Pc, (CB[0] - 0.18, yv, 0.15), "perfil", -dl, "determinado"), tl); sv_["pose"] = pv; sv_["sem_vivo"] = True
    yp = CB[1] - 0.6                                   # o passante atrás (mais longe da câmera) segura o outro braço
    pp = pose(FIG[4], "perfil", tl + 0.6, tronco=6, cabeca=8)
    pp = _segura(FIG[4], pp, yp, "d", _ponto_de(CR, pc, CB[1], ("biceps", "e")))
    pp = _segura(FIG[4], pp, yp, "e", _ponto_de(CR, pc, CB[1], ("ombro", "e")), mao="aberta")
    sp = ator(tr(FIG[4], Pc, (CB[0] + 0.22, yp, 0.15), "perfil", dl, "preocupacao"), tl + 0.6); sp["pose"] = pp; sp["sem_vivo"] = True
    sh = ator(tr(HO, Pc, (8.0, 11.0, DENTRO), "frente", 1, "preocupacao"), tl, alfa=0.72)
    sh["fpose"] = lambda s: recuar(HO, "frente", s, 0.35)
    return Pc, [sc, sv_, sp, sh]


def P15(tl, d):   # "…e o homem que Matheus…": o criminoso de joelhos se rende, mãos para o alto, seguro pelos dois; ao fundo, pelo vidro, o homem olha; o foco vai para ele
    Pc, at = _contido(tl)
    k = sv((tl - 0.45) / 0.4)                  # primeiro ele se rende (0–0,45 s), depois o foco vai para o homem
    c = cam(Pc, lambda s: (5.6, 9.98 + 0.7 * sv((s - 0.35) / 0.6), 1.05 + 0.15 * sv((s - 0.35) / 0.6)), tl, d, 1.32, 1.45, yf=0.5)   # pan do rendido para o homem atrás do vidro
    est = dict(placa="BAN_perfil", cam=c, atores=at, hora="noite", foco_ator=3 if k > 0.5 else 1)
    at[0]["desfoque"] = 7 * k; at[1]["desfoque"] = 7 * k; at[2]["desfoque"] = 7 * k
    return est


def P16(tl, d):   # "…tinha visto na visão…": lupa com o homem caído da visão por cima do homem em pé e vivo
    Pc, at = _contido(tl + 1.1)
    for s in at[:3]:
        s["desfoque"] = 7
    c = cam(Pc, (7.2, 10.9, 1.3), tl, d, 1.9, 2.1, yf=0.45)
    est = dict(placa="BAN_perfil", cam=c, atores=at, hora="noite", foco_ator=3)
    est["lupa"] = (sv(tl / 0.3) * (1 - sv((tl - d + 0.35) / 0.3)), "P06", 1.0, "cabeca3")
    return est


def P17(tl, d):   # "…conseguiu escapar sem se machucar.": o homem sai do banco e corre de perfil; para e põe a mão no peito
    Pc = placa("BAN_perfil"); TS = 0.95       # a corrida para no ponto do ciclo em que os braços já vão na direção da parada
    vh = AE.vel(HO, "corrida") if hasattr(AE, "vel") else 3.0
    trj = andando(HO, Pc, (5.9, 11.85, 0.15), (0, -1, 0), 0.0, "medo", tipo="correr", mult=0.75)   # sai da porta do banco para o meio do quadro
    p_run = trj.estado(TS)["pose"]                   # a pose em que a corrida para

    def _curva(s):
        """Uma só curva de pose para o plano inteiro: corrida → assenta direto na mão no peito (sem salto na troca)."""
        if s < TS:
            return trj.estado(s)["pose"]
        p = alcancar(HO, "perfil", s, "d", (0.25, -(HO.altura_H * 0.68)), k=1.0, base=None)
        k = sv((s - TS) / 0.45)
        p = {j: (p_run[j] + (v - p_run[j]) * k) if isinstance(v, (int, float)) and isinstance(p_run.get(j), (int, float)) else v for j, v in p.items()}
        p["tronco"] = p.get("tronco", 0) + (6 + 2 * math.sin(s * 6)) * k; p["dedos_d"] = HO.G.mao("aberta"); return p
    if tl < TS:
        sh = com_rastro(ator(trj, tl), lambda s: ator(trj, s), tl)
        yh = trj.estado(tl)["pos"][1]
    else:
        yh = trj.estado(TS)["pos"][1]
        sh = ator(tr(HO, Pc, (5.9, yh, 0.15), "perfil", direcao_tela(Pc, (0, -1, 0)), "aflito"), tl)
    sh["fpose"] = _curva
    sc, sv_, sp = _contido(tl + 2.0)[1][:3]
    for s in (sc, sv_, sp):
        s["desfoque"] = 5
    c = cam(Pc, (5.9, max(yh, 9.6) - 0.3, 1.1), tl, d, 1.35, 1.45, yf=0.47)
    return dict(placa="BAN_perfil", cam=c, atores=[sh, sc, sv_, sp], hora="noite", foco_ator=0, borrao=tl < TS)


# ============================================================ SEQUÊNCIA 4: o futuro mudou
def P18(tl, d):   # "Pela primeira vez…": luzes de sirene no rosto; ele olha as próprias mãos
    est, Pc = _mt_porta(tl, "curioso", 1.9, 2.2, d, crim=False)
    st = est["atores"][-1]; st["fpose"] = lambda s: olhar_maos_ik(MT, "frente", s, sv((s - 0.2) / 0.45))
    fx(est, lambda cv, X: G2.sirene(cv, tl, 1.0))
    return est


def vidro_estilhaca(cv, img, cx, cy, w, h, k, a=1.0):
    """Uma imagem flutuando como uma placa de vidro; com k > 0 ela se parte em cacos que voam e somem."""
    im = cv2.resize(img, (int(w), int(h))); sk = GF.skimg(im)
    n = 5; m = 7
    for i in range(n):
        for j in range(m):
            x0, y0 = i * w / n, j * h / m
            ang = math.atan2(y0 + h / m / 2 - h / 2, x0 + w / n / 2 - w / 2); v = (300 + 500 * GM._hash(i * m + j, 3)) * k
            dx, dy = math.cos(ang) * v, math.sin(ang) * v + 600 * k * k; al = a * (1 - cl(k * 1.4))
            if al <= 0.01:
                continue
            cv.save(); cv.translate(cx - w / 2 + x0 + dx, cy - h / 2 + y0 + dy); cv.rotate(220 * k * (GM._hash(i * m + j, 4) - 0.5))
            cv.clipRect(skia.Rect.MakeXYWH(0, 0, w / n + 1, h / m + 1))
            cv.drawImage(sk, -x0, -y0, skia.SamplingOptions(), skia.Paint(Alphaf=al * 0.85))
            cv.restore()
    if k <= 0:
        g = GF.borda(GM.CIANO, 6, 0.8 * a); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 4))
        cv.drawRect(skia.Rect.MakeXYWH(cx - w / 2, cy - h / 2, w, h), g)


def P19(tl, d):   # "…Matheus tinha conseguido mudar o futuro!": anel ciano varre a rua; a imagem do homem caído se estilhaça
    Pc = placa("BAN_geral")
    st = ator(tr(MT, Pc, MT_BAN, "frente", 1, "curioso"), tl, relogio=0.9)
    st["fpose"] = lambda s: bracos_abertos(MT, "frente", s, 0.45 * sv(s / 0.5), ab=40, ante=28)
    sc, sv_, sp = _contido(tl + 3.0)[1][:3]
    c = cam(Pc, (MT_BAN[0], MT_BAN[1], 1.2), tl, d, 2.6, 1.3, yf=0.5)
    est = dict(placa="BAN_geral", cam=c, atores=[st, sc, sv_, sp], hora="noite", foco_ator=0)

    def onda(cv, X):
        k = (tl * 0.8) % 1.0
        for j in range(2):
            kk = (k + 0.5 * j) % 1.0; r = 0.5 + 10.0 * kk
            pts = [X.tela((MT_BAN[0] + r * math.cos(math.radians(a_)), MT_BAN[1] + r * math.sin(math.radians(a_)), 0.17)) for a_ in range(0, 361, 10)]
            pth = skia.Path(); pth.addPoly([skia.Point(*p) for p in pts], True)
            g = GF.borda(GM.CIANO, 14, 0.5 * (1 - kk)); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 8)); cv.drawPath(pth, g)
            cv.drawPath(pth, GF.borda(0xFFE8FFFF, 3, 0.7 * (1 - kk)))
    obj(est, onda)
    fx(est, lambda cv, X: vidro_estilhaca(cv, G2.visao(foto("P06", 1.2), tl, 1.0, "medo", moldura=False), OW * 0.5, OH * 0.27 - 30 * tl,
                                          OW * 0.5, OH * 0.22, cl((tl - 0.95) / 1.0), a=sv(tl / 0.3)))
    return est


def P20(tl, d):   # "Ele ficou impressionado com o próprio poder.": close, sorriso incrédulo; olha o relógio (antebraço para a câmera)
    est, Pc = _mt_porta(tl, "curioso", 1.9, 1.9, d, crim=False, relogio=0.4 * janela(tl, 0.8, 1.6))
    st = est["atores"][-1]; st["fpose"] = lambda s: relogio_ik(MT, "frente", s, sv((s - 0.3) / 0.4))
    st["rosto"] = MT.A.rosto_com_piscada("curioso" if tl < 0.65 else "sorriso", tl)
    z = 1.9 + 1.7 * sv(tl / (d * 0.9))
    est["cam"] = cam(Pc, (MT_BAN[0], MT_BAN[1] - 0.1, 1.42 - 0.1 * sv(tl / d)), tl, d, z, z, yf=0.42)
    return est


def P21(tl, d):   # "Afinal, se conseguia impedir uma tragédia…": anda de perfil pela calçada molhada; vitrines refletindo
    Pc = placa("BAN_perfil")
    trj = andando(MT, Pc, (5.4, 11.9, 0.15), (0, -1, 0), tl, rosto="pensativo")   # passa pelo centro da placa (o pan não chega à borda)
    st = ator(trj, tl)
    c = cam(Pc, lambda s: V(trj.estado(s)["pos"], float) + [0.0, 0.25, 1.0], tl, d, 1.5, 1.62, yf=0.5)
    return dict(placa="BAN_perfil", cam=c, atores=[st], hora="noite")


def P22(tl, d):   # "…poderia usar aquilo para ajudar…": a rua cheia vista do alto; cada pessoa com um pontinho ciano de "futuro"
    Pc = placa("BAN_geral")
    it = [(FIG[0], 4.8, 6.0, 1, 0.9, 0.0), (FIG[2], 5.5, 16.5, -1, 1.0, 0.3), (FIG[5], 4.4, 13.5, -1, 0.85, 0.6), (FIG[8], 5.9, 9.0, 1, 1.05, 0.2),
          (FIG[11], -4.9, 8.0, 1, 0.95, 0.45), (FIG[6], -5.4, 14.0, -1, 1.0, 0.1), (MT, 5.4, 10.5, 1, 0.9, 0.7)]
    at = passantes(Pc, tl, it)
    c = cam(Pc, (3.2, 11.0, 1.2), tl, d, 1.75, 1.3, yf=0.47)
    est = dict(placa="BAN_geral", cam=c, atores=at, hora="noite")

    def pontos(cv, X):
        for i in range(len(at)):
            x, y, u = X.cabeca(i, 0, -0.95)
            k = sv((tl - 0.12 * i) / 0.3) * (0.75 + 0.25 * math.sin(tl * 4 + i))
            g = GF.pt(GM.CIANO, 0.7 * k); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, u * 0.25)); cv.drawCircle(x, y, u * 0.4, g)
            cv.drawCircle(x, y, u * 0.12, GF.pt(0xFFE8FFFF, k))
    fx(est, pontos)
    return est


def P23(tl, d):   # "…milhares de pessoas.": o mapa de luzes: a rua vira o bairro e depois a cidade
    return dict(insert=lambda t: G2.mapa_luzes(tl, saida(tl / d)))


# ============================================================ SEQUÊNCIA 5: os dias seguintes
def P24(tl, d):   # "Nos dias seguintes…": time-lapse do centro: dias passando, sombras girando
    k = 0.5 - 0.5 * math.cos(2 * math.pi * 1.5 * tl / d)
    a = _geral_dia(tl, d, "CEN_geral", "manha"); b = _geral_dia(tl, d, "TAR_geral", "tarde")
    est = dict(a); est["mistura"] = (b, k); est["timelapse"] = k
    return est


def _geral_dia(tl, d, placa_, hora):
    Pc = placa(placa_)
    it = [(FIG[1], -5.0, 3.0, 1, 1.0, 0.0), (FIG[3], -4.5, 13.0, -1, 1.0, 0.5), (FIG[6], -5.5, 9.0, -1, 0.95, 0.3), (FIG[9], -4.4, 6.0, 1, 1.1, 0.8),
          (MT, CAL_X, 5.0, 1, 1.0, 0.2)]
    at = passantes(Pc, tl, it)
    c = cam(Pc, (-4.4 + 1.2 * saida(tl / d), 7.0, 0.9), tl, d, 1.2, 1.32, yf=0.42)
    return dict(placa=placa_, cam=c, atores=at, hora=hora)


def _rajada(tl, d, placa_, P, pos_f, vista_f, dir_f, pos_m, vista_m, dir_m, alvo_H, lado, zoom, sem=0, az=1.2, yf=0.47, aperto=False):
    """Toque rápido num desconhecido + vislumbre borrado do futuro (nenhum acontecimento legível)."""
    Pc = placa(placa_)
    sf = ator(tr(P, Pc, pos_f, vista_f, dir_f, "neutro"), tl + 2)
    if aperto:
        sf["pose"] = alcancar(P, vista_f, tl, "d", alvo_H, k=sv(tl / 0.18))
    sm = ator(tr(MT, Pc, pos_m, vista_m, dir_m, "curioso"), tl)
    sm["pose"] = alcancar(MT, vista_m, tl, lado, alvo_H, k=sv(tl / 0.18), mao="aberta")
    sm["relogio"] = sv((tl - 0.2) / 0.1)
    alvo = ((pos_f[0] + pos_m[0]) / 2, (pos_f[1] + pos_m[1]) / 2, az)
    est = dict(placa=placa_, cam=cam(Pc, alvo, tl, d, zoom, zoom * 1.12, yf=yf), atores=[sf, sm], hora="manha")
    est["vislumbre"] = (0.3, sem)
    return est


def P25(tl, d):   # rajada 1: toca no ombro de uma senhora
    return _rajada(tl, d, "CEN_calcada", FIG[7], (CAL_X - 0.05, 8.42, 0.15), "perfil", -1, (CAL_X, 7.82, 0.15), "perfil", 1, (1.95, -(MT.altura_H * 0.69)), "e", 2.1, 4)


def P26(tl, d):   # rajada 2: aperto de mão com um rapaz
    return _rajada(tl, d, "CEN_calcada", FIG[10], (CAL_X - 0.05, 8.32, 0.15), "perfil", -1, (CAL_X, 7.82, 0.15), "perfil", 1, (0.66, -3.4), "d", 1.9, 5, aperto=True)


def P27(tl, d):   # "…e avisar sobre os perigos…": por cima do ombro da senhora: ele fala de mãos abertas; ela concorda com a cabeça
    Pc = placa("CEN_ots")
    sf = ator(tr(FIG[7], Pc, (-5.32, 4.95, 0.15), "costas", 1, None), tl, desfoque=10)
    sf["fpose"] = lambda s: pose(FIG[7], "costas", s, cabeca=5 * math.sin(s * 5.5) * janela(s, 0.3, 0.95))
    trj = tr(MT, Pc, (-4.85, 6.25, 0.15), "frente", 1, "preocupacao")
    st = ator(trj, tl); st["fala"] = True
    st["fpose"] = lambda s: explica(MT, "frente", s, s, sv(s / 0.3))
    c = cam(Pc, (-4.95, 5.9, 1.3), tl, d, 1.3, 1.45, yf=0.45)
    return dict(placa="CEN_ots", cam=c, atores=[sf, st], hora="manha", foco_ator=1)


def P28(tl, d):   # "…que enxergava.": aponta para fora do quadro; um garoto recua um passo (nenhum acontecimento é mostrado)
    Pc = placa("CEN_medio")
    trj = tr(MT, Pc, (-5.05, 6.6, 0.15), "tres_quartos", 1, "preocupacao")
    st = ator(trj, tl); st["fala"] = True
    st["fpose"] = lambda s: (lambda p: (p.update(dedos_d=MT.G.mao("apontar")), p)[1])(pose(MT, "tres_quartos", s, braco_d=70 * volta(s / 0.35), antebraco_d=8, braco_e=-10, antebraco_e=-16))
    sg = ator(tr(FIG[9], Pc, (-4.35, 7.45, 0.15), "tres_quartos", -1, "preocupacao"), tl)
    sg["fpose"] = lambda s: recuar(FIG[9], "tres_quartos", s, 0.6 * volta((s - 0.45) / 0.3))
    sg["pos"] = V(sg["pos"]) + [0, 0.22 * sv((tl - 0.45) / 0.35), 0]
    c = cam(Pc, (-4.75, 6.95, 1.2), tl, d, 1.4, 1.6, yf=0.45)
    return dict(placa="CEN_medio", cam=c, atores=[st, sg], hora="manha", foco_ator=0)


# ============================================================ SEQUÊNCIA 6: as consequências
def P29(tl, d):   # "Mas algo estranho começou a acontecer…": fim de tarde; a imagem falha e o relógio pisca vermelho uma vez
    Pc = placa("TAR_calcada"); pos = (CAL_X, 8.0, 0.15)
    st = ator(tr(MT, Pc, pos, "perfil", 1, "curioso"), tl)
    st["fpose"] = lambda s: olhar_relogio(MT, "perfil", s, 0.0) if s < 1.2 else pose(MT, "perfil", s, cabeca=6 * sv((s - 1.2) / 0.4))
    c = cam(Pc, (pos[0], pos[1], 1.2), tl, d, 1.6, 1.85, yf=0.47)
    est = dict(placa="TAR_calcada", cam=c, atores=[st], hora="tarde")
    est["falha"] = janela(tl, 0.9, 1.25, 0.05, 0.15) + 0.6 * janela(tl, 1.7, 1.85, 0.03, 0.08)

    def pisca(cv, X):
        k = janela(tl, 1.0, 1.3, 0.05, 0.15)
        if k > 0:
            (mx, my), u = X.mao(0, "e"); g = GF.pt(G2.VERMELHO, 0.8 * k); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, u * 0.3)); cv.drawCircle(mx, my, u * 0.45, g)
    fx(est, pisca)
    return est


def P30(tl, d):   # "Toda vez que Matheus mudava o futuro de alguém…": dominós ciano; o dedo segura a peça que ia cair
    return dict(insert=lambda t: G2.dominos(tl, cam_x=-1.0 + 1.6 * saida(tl / d), zoom=1.15 + 0.1 * tl / d, segura=sv(tl / 0.5), dedo=sv(tl / 0.35)))


def P31(tl, d):   # "…outra coisa inesperada acontecia.": na outra ponta, uma fileira vermelha cai sozinha
    return dict(insert=lambda t: G2.dominos(tl, cam_x=0.6 + 8.0 * suave(tl / (d * 0.55)), zoom=1.25 - 0.45 * sv((tl - d * 0.45) / (d * 0.55)), segura=1.0,
                                            queda_vermelha=sv((tl - 0.6) / (d - 0.8)), dedo=1.0 - sv(tl / 0.6)))


# faixa de pedestres (CEN_faixa): o apressado anda pela calçada (x = −4,3) no sentido +y e vira para atravessar (+x)
FX_X = -3.85; FX_Y = 22.55


def _faixa(tl, d, t_off=0.0):
    Pc = placa("CEN_faixa"); t = tl + t_off
    va = AE.vel(AP, "caminhada") * 1.2; TV = 0.85          # vira em TV
    y0 = FX_Y - va * TV
    if t < TV:
        sa = ator(andando(AP, Pc, (FX_X, y0, 0.15), (0, 1, 0), t, "preocupado", mult=1.2), t)
    else:
        trj = tr(AP, Pc, (FX_X, FX_Y, 0.15), "perfil", direcao_tela(Pc, (0, 1, 0)), "preocupado")
        trj.faz(tipo="virar", t0=TV, vistas=["perfil", "tres_quartos", "costas"], passo=0.08, direcao=direcao_tela(Pc, (1, 0, 0)))
        sa = ator(trj, t)
        sa["pos"] = V(sa["pos"]) + [0.25 * sv((t - TV) / 0.35) - 0.35 * volta((t - 1.25) / 0.3) * (t > 1.25), 0, 0]
        if t > 1.25:
            sa["vista"] = "perfil"; sa["direcao"] = direcao_tela(Pc, (0, 1, 0))
            sa["pose"] = recuar(AP, "perfil", t, 0.7 * volta((t - 1.25) / 0.3))
            sa["rosto"] = AP.A.rosto_com_piscada("surpresa", t)
    sa["objeto_mao"] = ("e", pasta_mao); sa["fpose"] = None
    # o Matheus vem logo atrás e puxa o antebraço dele
    ym = FX_Y - 0.62 - va * max(0.0, 0.7 - t)
    sm = ator(tr(MT, Pc, (FX_X - 0.05, ym, 0.15), "perfil", direcao_tela(Pc, (0, 1, 0)), "determinado"), t)
    sm["pose"] = alcancar(MT, "perfil", t, "e", (1.05, -(MT.altura_H * 0.6)), k=sv((t - 0.95) / 0.25) * (1 - 0.3 * sv((t - 1.35) / 0.3)))
    return Pc, sa, sm


def P32(tl, d):   # "Um homem que ele salvou de um acidente…": o apressado atravessa olhando o relógio; Matheus o puxa pelo antebraço
    Pc, sa, sm = _faixa(tl, d)
    c = cam(Pc, (FX_X + 0.2, FX_Y - 0.3, 1.15), tl, d, 1.45, 1.6, yf=0.47)
    return dict(placa="CEN_faixa", cam=c, atores=[sa, sm], hora="manha", foco_ator=0)


def P33(tl, d):   # (acidente) um carro genérico passa raspando: borrão, vento na roupa, tremida; ninguém é atingido
    Pc, sa, sm = _faixa(tl, d, t_off=INI["P33"] - INI["P32"])
    sa["pose"]["tronco"] = sa["pose"].get("tronco", 0) - 6 * janela(tl, 0.1, 0.3, 0.05, 0.1)
    c = cam(Pc, (FX_X + 0.6, FX_Y - 0.3, 1.0), tl, d, 1.5, 1.62, yf=0.47)
    est = dict(placa="CEN_faixa", cam=c, atores=[sa, sm], hora="manha", borrao=True, tremida=(0.05, 0.38), tremida_forca=1.3)
    yc = FX_Y + 7.0 - 34.0 * tl
    carro_cena(est, Pc, (-1.75, yc, 0.15), 270, tl, borrao=26)
    return est


def P34(tl, d):   # "…perdeu uma oportunidade importante.": a porta de vidro fecha na frente dele; lá dentro, duas silhuetas apertam as mãos
    Pc = placa("ESC_dentro")
    a = ator(tr(FIG[3], Pc, (-0.45, 0.35, 0.0), "perfil", 1, None), tl, silhueta=True, silhueta_cor=0xFF2A2C34)
    b = ator(tr(FIG[0], Pc, (0.25, 0.3, 0.0), "perfil", -1, None), tl + 0.5, silhueta=True, silhueta_cor=0xFF2A2C34)
    kk = 0.6 + 0.4 * math.sin(tl * 5)
    a["fpose"] = lambda s: alcancar(FIG[3], "perfil", s, "d", (1.2, -(FIG[3].altura_H * 0.55) + 0.05 * math.sin(s * 6)), k=1.0)
    b["fpose"] = lambda s: alcancar(FIG[0], "perfil", s, "d", (1.2, -(FIG[0].altura_H * 0.55) + 0.05 * math.sin(s * 6 + 0.5)), k=1.0)
    c = cam(Pc, (-0.1, 0.4, 1.1), tl, d, 1.1, 1.28, yf=0.45)
    est = dict(placa="ESC_dentro", cam=c, atores=[a, b], hora="tarde", foco_m=None, lente_forca=1.6, sombra_silhueta=False)
    TF = 0.55                                                # a porta termina de fechar

    def porta(cv, X):
        kf = sv(tl / TF); w2 = OW * 0.5 * kf
        for lado_ in (-1, 1):
            x0 = 0 if lado_ < 0 else OW - w2
            r = skia.Rect.MakeXYWH(x0, 0, w2, OH)
            cv.drawRect(r, GF.pt(0xFF9FC6D8, 0.22)); cv.drawRect(r, GF.borda(0xFF2B2F36, 22))
            for i in range(3):          # reflexos na lâmina
                xx = x0 + w2 * (0.2 + 0.25 * i)
                g = GF.pt(0xFFFFFFFF, 0.08); cv.save(); cv.clipRect(r); cv.rotate(8); cv.drawRect(skia.Rect.MakeXYWH(xx, -200, 40 + 30 * i, OH + 400), g); cv.restore()
            cv.drawRect(skia.Rect.MakeXYWH((x0 + w2 - 60) if lado_ < 0 else (x0 + 20), OH * 0.48, 40, 160), GF.pt(0xFFB8BEC6))
        cv.drawRect(skia.Rect.MakeXYWH(0, OH * 0.93, OW, OH * 0.07), GF.pt(0xFF3A3C42))
        # o apressado, de costas, chega correndo e para; a pasta cai; ombros sobem e braços soltos (reação de costas)
        T_PARA = 0.7; s_ = min(tl, T_PARA)
        trj = tr(AP, Pc, (0, 0, 0), "costas", 1, None)
        stp = trj.estado(tl)
        if tl <= T_PARA:         # chega às pressas: de costas, braços balançando PARA FORA (nunca atrás das costas)
            bal = math.sin(tl * 13.0) * (1 - sv(tl / T_PARA) * 0.6)
            stp["pose"] = pose(AP, "costas", tl, braco_d=14 + 9 * bal, antebraco_d=10, braco_e=-14 + 9 * bal, antebraco_e=-10, tronco=4)
        else:
            k2 = sv((tl - T_PARA) / 0.35)
            stp["pose"] = pose(AP, "costas", tl, braco_d=18 * k2, antebraco_d=10 * k2, braco_e=-18 * k2, antebraco_e=-10 * k2, cabeca=-8 * k2, tronco=-3 * k2)
        stp.update(vista="costas", direcao=1, rosto=None)
        tam = OH * (0.95 - 0.12 * saida(s_ / T_PARA)); x = OW * 0.66
        y = OH * (1.18 - 0.05 * saida(s_ / T_PARA)) - (abs(math.sin(tl * 13.0)) * OH * 0.012 if tl < T_PARA else 0)
        if tl < T_PARA + 0.12:
            stp["objeto_mao"] = ("e", pasta_mao)
        desenhar_ator(cv, stp, x, y, tam, tl)
        if tl >= T_PARA + 0.12:      # a pasta caindo até o chão
            kq = cl((tl - T_PARA - 0.12) / 0.3); u = tam / AP.altura_H
            cv.save(); cv.translate(x - 0.45 * u, y - 2.7 * u + 2.5 * u * kq * kq); cv.rotate(80 * kq); pasta_mao(cv, 0, 0, u, 1); cv.restore()
    fx(est, porta)
    return est


def P35(tl, d):   # "Uma mulher que ele avisou sobre uma traição…": por cima do ombro do Matheus; ela leva a mão ao peito; lupa com duas silhuetas
    Pc = placa("TAR_ots")
    sm = ator(tr(MT, Pc, (4.1, 11.2, 0.15), "costas", 1, None), tl, desfoque=10)
    sm["fpose"] = lambda s: pose(MT, "costas", s, braco_d=10, antebraco_d=6, braco_e=-12, antebraco_e=-8)
    trj = tr(NA, Pc, (4.85, 12.4, 0.15), "frente", 1, "neutro"); trj.rosto(0.7, "preocupacao", (0.0, 0.0))
    st = ator(trj, tl)
    st["fpose"] = lambda s: maos_forma(NA, "frente", s, {"e": (80, -14)}, sv((s - 0.75) / 0.4), mao="relaxada", palma=False)
    c = cam(Pc, (4.8, 12.3, 1.3), tl, d, 1.35, 1.55, yf=0.45)
    est = dict(placa="TAR_ots", cam=c, atores=[sm, st], hora="tarde", foco_ator=1)
    est["lupa_img"] = (sv((tl - 0.9) / 0.25) * (1 - sv((tl - d + 0.3) / 0.25)), _abraco_silhuetas, (OW * 0.28, OH * 0.3))
    return est


_ABR = {}


def _abraco_silhuetas(t):
    """A visão dele, ambígua de propósito: duas silhuetas abraçadas, sem rosto, num fundo azul."""
    key = int(t * 10)
    if key in _ABR:
        return _ABR[key]
    s, cv = G2._fundo_azul(t, 3)
    g = GF.pt(0xFF8FE8FF, 0.55); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, OW * 0.12))
    cv.drawOval(skia.Rect.MakeXYWH(OW * 0.22, OH * 0.3, OW * 0.56, OH * 0.4), g)          # luz atrás: as silhuetas recortam
    for P, x, dr, ab in ((NA, OW * 0.44, 1, 1), (NO, OW * 0.58, -1, -1)):
        st = dict(P=P, vista="tres_quartos", direcao=dr, rosto=None, pose=pose(P, "tres_quartos", t, braco_d=40 * ab if dr > 0 else -40, antebraco_d=60 if dr > 0 else -60, cabeca=-8 * dr))
        desenhar_ator(cv, dict(st, silhueta=True, silhueta_cor=0xFF10162A), x, OH * 0.9, OH * 0.62, t)
    img = GF.snap(s); _ABR.clear(); _ABR[key] = img
    return img


def P36(tl, d):   # "…acabou terminando seu relacionamento…": ela devolve o chaveiro, vira as costas e vai embora; ele fica de mãos abertas
    Pc = placa("TAR_medio2")
    pn = (-5.0, 11.55, 0.15); po = (-5.0, 12.25, 0.15)
    dn = direcao_tela(Pc, (0, 1, 0))
    TV = 0.95
    if tl < TV:
        sn = ator(tr(NA, Pc, pn, "perfil", dn, "triste"), tl)
        sn["pose"] = alcancar(NA, "perfil", tl, "e", (1.6, -(NA.altura_H * 0.55)), k=sv(tl / 0.35) * (1 - sv((tl - 0.7) / 0.25)))
        if tl < 0.6:
            sn["objeto_mao"] = ("e", chaveiro_mao)
    else:
        trj = andando(NA, Pc, pn, (0, -1, 0), tl - TV, "triste")
        sn = ator(trj, tl - TV)
    so = ator(tr(NO, Pc, po, "perfil", -dn, "curioso"), tl)
    so["fpose"] = lambda s: maos_calma(NO, "perfil", s, 0.4 + 0.5 * sv((s - 1.0) / 0.4), s) if s > 0.5 else alcancar(NO, "perfil", s, "d", (1.4, -(NO.altura_H * 0.55)), k=sv((s - 0.2) / 0.3))
    if 0.6 <= tl:
        so["objeto_mao"] = ("d", chaveiro_mao)
    c = cam(Pc, (-5.0, 11.8, 1.15), tl, d, 1.4, 1.5, yf=0.47)
    return dict(placa="TAR_medio2", cam=c, atores=[sn, so], hora="tarde", foco_ator=1)


def P37(tl, d):   # "…antes mesmo de descobrir a verdade.": close do namorado, sem entender; ela ao fundo, desfocada, indo embora
    Pc = placa("TAR_close")
    st = ator(tr(NO, Pc, (-5.05, 6.3, 0.15), "frente", 1, "curioso"), tl)
    st["fpose"] = lambda s: pose(NO, "frente", s, braco_d=10, antebraco_d=30, braco_e=-10, antebraco_e=-30, cabeca=-4 * sv((s - 0.8) / 0.5))
    sn = ator(andando(NA, Pc, (-5.6, 9.2, 0.15), (0, 1, 0), tl, "triste"), tl, desfoque=9)
    c = cam(Pc, (-5.05, 6.3, AE.altura(NO) * 0.78), tl, d, 1.35, 1.55, xf=0.46, yf=0.42)
    return dict(placa="TAR_close", cam=c, atores=[st, sn], hora="tarde", foco_ator=0)


CAMA = (0.72, 0.62, 0.0)
COLCHAO = 0.52


def _cama(tl, rosto, relogio_olha=True):
    Pc = placa("QUA_cama")
    trj = tr(MT, Pc, CAMA, "perfil", direcao_tela(Pc, (-1, 0, 0)), rosto, base=None)
    st = ator(trj, tl)
    u = AE.altura(MT) / MT.altura_H

    def fp(s):
        p = PO.sentado(MT, "perfil"); p["raiz"] = [0.0, MT.H.PROP["barra_camisa"] - COLCHAO / u]
        base = AE.parado(MT, "perfil", s, base=p)
        # a mão de trás apoiada EM CIMA do colchão (mao_no_apoio); a da frente com o relógio à frente do peito
        f = dict(base); MT.G.ik_braco(f, "perfil", "d", (-0.55, -(COLCHAO / u) - 0.05), cotovelo=None)
        base["braco_d"], base["antebraco_d"] = f["braco_d"], f["antebraco_d"]; base["dedos_d"] = MT.G.mao("aberta")
        # a mão da frente descansa EM CIMA da coxa (nunca pendurada abaixo do colchão)
        h = dict(base); MT.G.ik_braco(h, "perfil", "e", (0.62, -(COLCHAO / u) - 0.42), cotovelo=None)
        base["braco_e"], base["antebraco_e"] = h["braco_e"], h["antebraco_e"]; base["dedos_e"] = MT.G.mao("relaxada")
        if relogio_olha:
            k = sv((s - 0.2) / 0.45)
            g = dict(base); MT.G.ik_braco(g, "perfil", "e", (0.85, -(COLCHAO / u) - 1.25), cotovelo=None)
            base["braco_e"] = base.get("braco_e", 0) + (g["braco_e"] - base.get("braco_e", 0)) * k
            base["antebraco_e"] = base.get("antebraco_e", 0) + (g["antebraco_e"] - base.get("antebraco_e", 0)) * k
            base["cabeca"] = base.get("cabeca", 0) + 10 * k
        return base
    st["fpose"] = fp; st["apoio_m"] = COLCHAO
    return Pc, st


def P38(tl, d):   # "Matheus começou a perceber…": à noite, no quarto, sentado de perfil na beira da cama, olha o relógio
    Pc, st = _cama(tl, "pensativo")
    c = cam(Pc, (CAMA[0], CAMA[1], 0.95), tl, d, 1.35, 1.6, yf=0.5)
    return dict(placa="QUA_cama", cam=c, atores=[st], hora="quarto")


def P39(tl, d):   # "…que seu poder tinha consequências.": close; cacos de vidro com os desfechos flutuam em volta
    Pc, st = _cama(tl + 2.0, "preocupacao", relogio_olha=False)
    z = 2.3 + 1.7 * sv(tl / d)
    c = cam(Pc, (CAMA[0], CAMA[1], COLCHAO + 0.95), tl, d, z, z, yf=0.42)
    est = dict(placa="QUA_cama", cam=c, atores=[st], hora="quarto")
    fx(est, lambda cv, X: G2.cacos_desfechos(cv, [foto("P34", 1.3), foto("P36", 1.5), foto("P33", 0.2), foto("P37", 1.0)], tl,
                                             *X.cabeca(0)[:2], X.cabeca(0)[2] * 1.2, k=sv(tl / 0.4)))
    return est


# ============================================================ SEQUÊNCIA 7: Rafael
def P40(tl, d):   # "Até que, certo dia…": uma nova manhã no centro, plano geral; tilt para baixo
    Pc = placa("CEN_geral")
    it = [(FIG[5], -5.0, 2.0, 1, 0.9, 0.0), (FIG[2], -4.4, 12.0, -1, 1.0, 0.4), (FIG[8], -5.5, 6.0, 1, 1.05, 0.9), (FIG[11], -4.3, 15.0, -1, 0.9, 0.2), (MT, CAL_X, 4.5, 1, 1.0, 0.1)]
    at = passantes(Pc, tl, it)
    c = cam(Pc, (-4.6, 7.5, 1.6 - 0.7 * saida(tl / d)), tl, d, 1.18, 1.3, xf=0.45, yf=0.42)
    return dict(placa="CEN_geral", cam=c, atores=at, hora="manha")


def P41(tl, d):   # "…encontrou seu melhor amigo…": anda de perfil; à frente alguém acena e ele sorri
    Pc = placa("CEN_calcada")
    trj = andando(MT, Pc, (CAL_X, 8.1, 0.15), (0, 1, 0), tl, rosto="neutro", mult=0.8)    # começa dentro do quadro (o pan não passa de y ≈ 8)
    trj.rosto(1.2, "sorriso", (0.3, 0.0))
    st = ator(trj, tl)
    sr = ator(tr(RF, Pc, (CAL_X - 0.15, 9.7, 0.15), "tres_quartos", -1, "sorriso"), tl, desfoque=5 * (1 - sv((tl - 1.0) / 0.6)))
    sr["fpose"] = lambda s: aceno(RF, "tres_quartos", s, s, sv((s - 0.9) / 0.3))
    c = cam(Pc, lambda s: V(trj.estado(s)["pos"], float) + [0.3, 1.0, 1.0], tl, d, 1.15, 1.25, yf=0.5)
    return dict(placa="CEN_calcada", cam=c, atores=[st, sr], hora="manha", foco_ator=0)


def P42(tl, d):   # "…Rafael.": apresentação; 3/4, acenando e sorrindo; rótulo "RAFAEL"
    Pc = placa("CEN_medio"); pos = (-5.05, 6.6, 0.15)
    trj = tr(RF, Pc, pos, "tres_quartos", 1, "sorriso")
    st = ator(trj, tl); st["fpose"] = lambda s: aceno(RF, "tres_quartos", s, s, 1.0 - 0.6 * sv((s - 0.8) / 0.3))
    c = cam(Pc, (pos[0], pos[1], 1.35), tl, d, 1.55, 1.95, yf=0.55)
    est = dict(placa="CEN_medio", cam=c, atores=[st], hora="manha")
    fx(est, lambda cv, X: GM.rotulo_nome(cv, "RAFAEL", X.cabeca(0)[0], X.cabeca(0)[1] - X.cabeca(0)[2] * 1.4, k_(tl, 0.15, 0.3)))
    return est


def _dupla(tl, mt_rosto="sorriso", rf_rosto="sorriso", ym=7.82, yr=8.45):
    Pc = placa("CEN_calcada")
    sm = ator(tr(MT, Pc, (CAL_X, ym, 0.15), "perfil", 1, mt_rosto), tl)
    sr = ator(tr(RF, Pc, (CAL_X - 0.05, yr, 0.15), "perfil", -1, rf_rosto), tl + 0.9)
    return Pc, sm, sr


def P43(tl, d):   # "Os dois se cumprimentaram normalmente.": aperto de mão de amigo; tapinha no ombro; os dois rindo
    Pc, sm, sr = _dupla(tl, "alegria", "alegria")
    meio = (0.95, -(MT.altura_H * 0.52))
    sm["fpose"] = lambda s: (lambda p: (MT.G.ik_braco(p, "perfil", "e", (1.55, -(MT.altura_H * 0.79) + 0.08 * abs(math.sin(s * 5.5)) * janela(s, 1.0, 1.7)), cotovelo=None)
                                        if s > 0.85 else None, p)[1])(alcancar(MT, "perfil", s, "d", (meio[0], meio[1] + 0.06 * math.sin(s * 8) * janela(s, 0.3, 0.9)), k=sv(s / 0.3)))
    sr["fpose"] = lambda s: alcancar(RF, "perfil", s, "d", (0.95, -(RF.altura_H * 0.52) + 0.06 * math.sin(s * 8) * janela(s, 0.3, 0.9)), k=sv((s - 0.9) / 0.3))
    c = cam(Pc, (CAL_X, 8.13, 1.2), tl, d, 1.75, 1.9, yf=0.48, curva=suave)
    est = dict(placa="CEN_calcada", cam=c, atores=[sm, sr], hora="manha")
    return est


def P44(tl, d):   # "Mas, quando Matheus…": close, ainda sorrindo (a trilha para)
    Pc = placa("CEN_close"); pos = (-5.05, 6.3, 0.15)
    st = ator(tr(MT, Pc, pos, "frente", 1, "sorriso"), tl)
    c = cam(Pc, (pos[0], pos[1], AE.altura(MT) * 0.86), tl, d, 1.5, 1.68, yf=0.42)
    return dict(placa="CEN_close", cam=c, atores=[st], hora="manha")


def P45(tl, d):   # "…tocou no braço dele…": câmera lenta: a mão no antebraço; o anel ciano abre, o relógio acende e pisca vermelho
    Pc, sm, sr = _dupla(tl * 0.5, "sorriso", "sorriso", ym=7.85, yr=8.4)
    sm["pose"] = alcancar(MT, "perfil", 2.0, "e", (0.9, -(MT.altura_H * 0.56)), k=sv(tl / 0.55))
    sm["relogio"] = sv((tl - 0.55) / 0.25); sm["sem_vivo"] = True
    c = cam(Pc, (CAL_X, 8.12, 1.0), tl, d, 2.5, 2.85, yf=0.5)
    est = dict(placa="CEN_calcada", cam=c, atores=[sm, sr], hora="manha")
    k = sv((tl - 0.55) / 0.7); verm = janela(tl, 1.05, 1.5, 0.08, 0.1)
    fx(est, lambda cv, X: GM.anel_toque(cv, *X.mao(0, "e")[0], X.mao(0, "e")[1] * 1.1, tl, k, cor=G2.VERMELHO if verm > 0.5 else GM.CIANO))
    return est


def P46(tl, d):   # "…teve a visão…": super close do olho arregalado (susto); crash-zoom
    return dict(insert=lambda t: GM.olho_close(tl, abertura=volta(tl / 0.2), susto=True, ciano=0.8, vermelho=0.3, mergulho=0.05 * tl), susto=True)


def P47(tl, d):   # "…mais assustadora de sua vida.": mergulho na pupila (sai com a tela rasgando como vidro)
    return dict(insert=lambda t: GM.olho_close(tl, abertura=1.0, susto=True, reflexo=foto("P49", 0.6), mergulho=sv((tl - 0.2) / (d - 0.2)) * 0.9, ciano=0.9, vermelho=0.5),
                susto=True)


# ============================================================ SEQUÊNCIA 8: a explosão (visão)
EXP = (0.0, 30.0, 0.15)


def _explosao_est(tl, placa_, z0, z1, t_det, dc=1.0):
    Pc = placa(placa_)
    c = cam(Pc, (0.0, 31.0, 6.0), tl, dc, z0, z1, yf=0.48)
    est = dict(placa=placa_, cam=c, atores=[], hora="crep", visao="medo", prof_objs=40.0)
    te = tl - t_det
    if te >= 0:
        def bola(cv, X):
            x, y = X.tela(EXP); _, y1 = X.tela((EXP[0], EXP[1], EXP[2] + 1.0)); u = abs(y - y1)
            G2.explosao(cv, x, y, u, te)
            G2.destrocos(cv, x, y - u * 2, u, te)
        dist = float(np.linalg.norm(np.asarray(PL.CAMS[placa_][1]["pos"]) - np.asarray(EXP))) - 6.0
        est["camada_prof"] = [(bola, dist)]
        est["pos_img"] = [lambda img, z: G2.luz_fogo(img, math.exp(-te / 1.5) * (0.8 + 0.2 * math.sin(te * 13)))]
    return est


def P48(tl, d):   # "Ele viu uma enorme…": o centro de cima dos telhados, ainda inteiro, em silêncio
    est = _explosao_est(tl, "INT_alto", 1.1, 1.26, 99.0, dc=d)       # push-in lento sobre os telhados
    return est


def P49(tl, d):   # "…explosão…": clarão; a bola de fogo vira um cogumelo maior que os prédios; onda de choque; vidros estouram
    est = _explosao_est(tl, "INT_alto", 1.16, 1.02, 0.0)
    est["clarao"] = (0.0, 0.1); est["clarao_saida"] = 0.35
    est["tremida"] = (0.02, 0.62); est["tremida_forca"] = 2.2
    est["onda"] = (OW * 0.5, OH * 0.5, tl)
    return est


def _fogo_janelas(t, perto=9.0):
    def f(img, z):
        fl = img.astype(np.float32) / 255.0
        lum = fl.max(axis=2); q = fl[..., 0] - fl[..., 2]
        m = ((lum > 0.6) & (q > 0.07) & (z > perto) & (z < 3e3)).astype(np.float32)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        return G2.fogo_janelas(img, m, t, 0.8)
    return f


def _des_fx(est, tl, fumaca=1.0, cinzas_k=1.0, parado=None, baixa=True):
    est.setdefault("pos_img", []).append(_fogo_janelas(tl if parado is None else min(tl, parado)))
    fx(est, lambda cv, X: G2.fumaca_tela(cv, tl if parado is None else min(tl, parado), 0.8 * fumaca, baixa=baixa))
    fx(est, lambda cv, X: G2.cinzas(cv, tl, cinzas_k, parado=parado))


def P50(tl, d):   # "…pessoas correndo pelas ruas…": na rua, de frente, gente correndo para a câmera em câmera lenta (0,7×)
    Pc = placa("DES_rua"); vt = visao_t(tl)
    it = [(FIG[0], -0.6, 14.0, -1, 1.0, 0.0), (FIG[1], 1.1, 16.0, -1, 0.9, 0.3), (FIG[5], -1.6, 18.5, -1, 0.8, 0.55), (FIG[8], 2.0, 12.0, -1, 1.1, 0.15),
          (FIG[6], 0.4, 20.0, -1, 0.85, 0.7), (FIG[11], -2.3, 22.0, -1, 0.95, 0.4)]
    at = passantes(Pc, vt, it, rosto="medo", tipo="correr")
    c = cam(Pc, (0.0, 15.0 - 1.2 * saida(tl / d), 1.3), tl, d, 1.25, 1.15, yf=0.5)
    est = dict(placa="DES_rua", cam=c, atores=at, hora="des", visao="medo", susto=True)
    _des_fx(est, tl)
    return est


DES_FACHADA = (600, 530, 910, 960)      # só a parede do prédio da frente (abaixo do telhado), medida no quadro em resolução cheia da DES_geral


def P51(tl, d):   # "…e vários prédios destruídos.": plano aberto; uma fachada desaba; fogo nas janelas; pessoas pequenas
    Pc = placa("DES_geral"); vt = visao_t(tl)
    it = [(FIG[2], -1.0, 16.0, -1, 1.0, 0.0), (FIG[3], 1.5, 19.0, -1, 0.9, 0.3), (FIG[9], 0.2, 22.0, -1, 1.1, 0.6)]
    at = passantes(Pc, vt, it, rosto="medo", tipo="correr")
    c = cam(Pc, (2.0, 26.0, 5.0 + 1.2 * saida(tl / d)), tl, d, 1.3, 1.1, yf=0.5)
    est = dict(placa="DES_geral", cam=c, atores=at, hora="des", visao="medo")
    _des_fx(est, tl)
    est["desaba"] = (DES_FACHADA, tl - 0.35)
    return est


def P52(tl, d):   # "E no meio daquela confusão…": dentro da fumaça; gente passando em primeiro plano, desfocada
    Pc = placa("DES_meio"); vt = visao_t(tl)
    at = []
    for P, x, y, sx, fa in ((FIG[4], -0.6, 16.0, 1, 0.0), (FIG[10], 2.4, 18.5, -1, 0.4)):
        trj = andando(P, Pc, (x, y, 0.15), (sx, 0.2, 0), vt, "medo", tipo="correr", fase0=fa); at.append(ator(trj, vt + fa, desfoque=12))
    sr = ator(tr(RF, Pc, (0.9, 23.0, 0.15), "tres_quartos", 1, "medo"), tl, sujo=1.0, desfoque=6)
    at.append(sr)
    c = cam(Pc, (0.5 + 0.8 * tl, 22.0, 1.3), tl, d, 1.2, 1.3, yf=0.48)
    est = dict(placa="DES_meio", cam=c, atores=at, hora="des", visao="medo", foco_m=10.0, susto=True)
    _des_fx(est, tl, fumaca=1.4, baixa=False)
    return est


def _rafael_des(tl, rosto="medo", tosse=True):
    Pc = placa("DES_meio"); pos = (0.9, 23.0, 0.15)
    trj = tr(RF, Pc, pos, "tres_quartos", 1, rosto)
    trj.faz(tipo="virar", t0=0.5, vistas=["tres_quartos", "frente", "tres_quartos"], passo=0.18, direcao=-1)
    st = ator(trj, tl, sujo=1.0)
    if tosse:
        st["fpose"] = lambda s: (lambda p: (p.update(dedos_d=RF.G.mao("punho")), p)[1])(
            maos_forma(RF, "tres_quartos", s, {"d": (70, -30)}, janela(s, 1.05, 1.65, 0.15, 0.2), mao="punho", palma=False))
    return Pc, st, pos


def P53(tl, d):   # "…estava Rafael!": no meio da rua, sujo de poeira, olhando em volta e tossindo; a luz do fogo pisca nele
    Pc, st, pos = _rafael_des(tl)
    c = cam(Pc, (pos[0], pos[1], 1.25), tl, d, 1.8, 2.25, yf=0.45)
    est = dict(placa="DES_meio", cam=c, atores=[st], hora="des", visao="medo", susto=True)
    _des_fx(est, tl)
    est["pos_img"].append(lambda img, z: G2.luz_fogo(img, 0.25 + 0.2 * math.sin(tl * 17) * math.sin(tl * 5)))
    return est


def P54(tl, d):   # "Mas o pior ainda estava por vir…": respiro: cinzas em câmera lenta; Rafael desfocado ao fundo
    Pc, st, pos = _rafael_des(tl + 2.0, "medo", tosse=False)
    st["desfoque"] = 9
    c = cam(Pc, (pos[0] - 0.8, pos[1] - 2.0, 1.5 + 0.08 * math.sin(tl * 1.4)), tl, d, 1.25, 1.35, yf=0.45)
    est = dict(placa="DES_meio", cam=c, atores=[st], hora="des", visao="medo", foco_m=4.0, susto=True)
    _des_fx(est, tl * 0.5, cinzas_k=1.3)
    return est


# ============================================================ SEQUÊNCIA 9: a pessoa na fumaça
MT_DES = (1.4, 21.4, 0.15)
SIL = (3.9, 22.9, 0.15)


def P55(tl, d):   # "Na visão, Matheus olhou para o lado…": Matheus dentro da visão vira a cabeça devagar (olhar antes de mover)
    Pc = placa("DES_lado")
    trj = tr(MT, Pc, MT_DES, "frente", 1, "preocupacao")
    trj.faz(tipo="virar", t0=0.9, vistas=["frente", "tres_quartos"], passo=0.22, direcao=direcao_tela(Pc, (1, 0.4, 0)))
    st = ator(trj, tl)
    if st["rosto"]:
        st["rosto"] = dict(st["rosto"], olhar=(0.6 * sv((tl - 0.3) / 0.4), 0.0))
    c = cam(Pc, (MT_DES[0], MT_DES[1], 1.5), tl, d, 1.6, 1.85, yf=0.5)        # cabeça inteira dentro da moldura oval
    est = dict(placa="DES_lado", cam=c, atores=[st], hora="des", visao="medo")
    _des_fx(est, tl)
    return est


def _silhueta(tl, revela=0.0):
    Pc = placa("DES_lado")
    trj = tr(MT, Pc, SIL, "perfil", direcao_tela(Pc, (1, 0.3, 0)), "neutro")
    if revela > 0:
        trj = tr(MT, Pc, SIL, "tres_quartos", -direcao_tela(Pc, (1, 0.3, 0)), "neutro")
    st = ator(trj, tl, relogio=1.0)
    st["fpose"] = lambda s: pose(MT, st["vista"], s, braco_d=10, antebraco_d=30 if st["vista"] != "perfil" else -30, braco_e=-6, antebraco_e=-10)
    return Pc, st


def P56(tl, d):   # "…e viu uma pessoa…": ponto de vista: uma silhueta parada em contraluz do fogo, no meio da fumaça
    Pc, st = _silhueta(tl)
    st["silhueta"] = True
    c = cam(Pc, (SIL[0], SIL[1], 1.1), tl, d, 1.45, 1.6, yf=0.47)
    est = dict(placa="DES_lado", cam=c, atores=[st], hora="des", visao="medo", exp_extra=-0.2)

    def contraluz(cv, X):     # brilho de fogo atrás da silhueta
        st_, x, y, tam = X.ator_px(0)
        g = GF.pt(0xFFFF8A2A, 0.55 + 0.1 * math.sin(tl * 11)); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, tam * 0.25))
        cv.drawOval(skia.Rect.MakeXYWH(x - tam * 0.7, y - tam * 1.1, tam * 1.4, tam * 1.2), g)
    obj(est, contraluz)
    _des_fx(est, tl, fumaca=1.3)
    return est


def P57(tl, d):   # "…segurando um objeto…": a mão com um objeto pequeno e escuro, luz vermelha piscando; a forma fica escondida
    return dict(insert=lambda t: G2.visao(G2.mao_objeto(tl, sv(tl / 0.35), cv2.GaussianBlur(foto("P56", 0.6), (0, 0), 16)), t, 1.0, "medo"))


def P58(tl, d):   # "…que fez seu coração gelar.": close (susto); o tempo congela: cinzas e chamas param no ar
    Pc = placa("DES_lado")
    st = ator(tr(MT, Pc, MT_DES, "tres_quartos", direcao_tela(Pc, (1, 0.4, 0)), "medo"), tl)
    st["fpose"] = lambda s: recuar(MT, "tres_quartos", s, 0.35 * volta(s / 0.3))
    c = cam(Pc, (MT_DES[0], MT_DES[1], 1.62), tl, d, 2.1, 2.4, yf=0.5)        # close do rosto inteiro (o topo da cabeça cortava na moldura)
    est = dict(placa="DES_lado", cam=c, atores=[st], hora="des", visao="medo", susto=True)
    _des_fx(est, tl, parado=0.35)
    est["frio"] = sv((tl - 0.35) / 0.4)
    return est


def P59(tl, d):   # "Era ele mesmo!": a silhueta vira o rosto; a luz do fogo revela o próprio Matheus (sério, metade na sombra)
    k = sv((tl - 0.25) / 0.35)
    Pc, st = _silhueta(tl, revela=1.0)
    st["rosto"] = dict(st["rosto"] or {}); st["rosto"].update(MT.A.rosto_com_piscada("determinado", tl) or {})
    ss = dict(st, silhueta=True, alfa=1 - k); st["alfa"] = max(0.02, k)
    z = 1.6 + 1.3 * volta(tl / 0.3) + 0.35 * sv(tl / d)            # o crash e, depois, um push-in lento (a câmera nunca para)
    c = cam(Pc, (SIL[0], SIL[1], 1.42 + 0.05 * sv(tl / d)), tl, d, z, z, yf=0.42)
    est = dict(placa="DES_lado", cam=c, atores=[st, ss], hora="des", visao="medo", foco_ator=0, exp_extra=-0.15)

    ss["alfa"] = 1 - 0.55 * k            # metade na sombra: a silhueta escura fica por cima, mais fraca

    def luz_fogo_lado(cv, X):             # o fogo de um lado revela o rosto (brilho atrás, sem tapar)
        x, y, u = X.cabeca(0)
        q = GF.pt(0xFFFF9A40, 0.4 * k); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, u * 0.9)); cv.drawCircle(x + u * 1.3, y + u * 0.3, u * 1.1, q)
    obj(est, luz_fogo_lado)
    _des_fx(est, tl, parado=0.0)
    return est


# ============================================================ SEQUÊNCIA 10: o braço solto
def P60(tl, d):   # "Matheus soltou…": clarão de saída; ele puxa a mão (antecipação e puxão) e recua um passo
    Pc, sm, sr = _dupla(tl, "medo", "surpresa")
    k = volta((tl - 0.15) / 0.3)
    sm["pose"] = alcancar(MT, "perfil", tl, "e", (0.9, -(MT.altura_H * 0.56)), k=1.0 - k if tl > 0.15 else 1.0)
    sm["pos"] = V(sm["pos"]) + [0, -0.22 * sv((tl - 0.2) / 0.35), 0]
    sm["pose"]["tronco"] = -7 * sv((tl - 0.15) / 0.3)
    sr["fpose"] = lambda s: alcancar(RF, "perfil", s, "d", (0.9, -(RF.altura_H * 0.55)), k=0.8)
    c = cam(Pc, (CAL_X, 8.0, 1.15), tl, d, 1.65, 1.78, yf=0.48)
    return dict(placa="CEN_calcada", cam=c, atores=[sm, sr], hora="manha", susto=True, clarao=(0.0, 0.08), clarao_saida=0.3)


def P61(tl, d):   # "…o braço do amigo imediatamente.": os dois de perfil; Rafael surpreso com a mão no ar; Matheus ofegante
    Pc, sm, sr = _dupla(tl + 1.2, "medo", "curioso", ym=7.6)
    sm["fpose"] = lambda s: pose(MT, "perfil", s, tronco=5 + 2.5 * math.sin(s * 7), cabeca=3, braco_d=-6, braco_e=-12, antebraco_e=-40)
    sr["fpose"] = lambda s: alcancar(RF, "perfil", s, "d", (0.85, -(RF.altura_H * 0.6)), k=0.75 - 0.3 * sv((s - 2.2) / 0.5))
    c = cam(Pc, (CAL_X, 8.0, 1.15), tl, d, 1.55, 1.78, yf=0.48)       # aproxima devagar na respiração ofegante
    return dict(placa="CEN_calcada", cam=c, atores=[sm, sr], hora="manha", tremida=(0.0, 0.25), tremida_forca=0.4, susto=True)


def P62(tl, d):   # "Rafael perguntou o que tinha acontecido…": por cima do ombro do Matheus; Rafael fala preocupado, mãos abertas
    Pc = placa("CEN_ots")
    sm = ator(tr(MT, Pc, (-5.32, 4.95, 0.15), "costas", 1, None), tl, desfoque=10)
    sm["fpose"] = lambda s: pose(MT, "costas", s, tronco=2 * math.sin(s * 6), braco_d=12, antebraco_d=6, braco_e=-12, antebraco_e=-6)
    st = ator(tr(RF, Pc, (-4.85, 6.25, 0.15), "frente", 1, "preocupacao"), tl); st["fala"] = True
    st["fpose"] = lambda s: explica(RF, "frente", s, s, 0.9 * sv(s / 0.35), fase=0.7)
    c = cam(Pc, (-4.95, 5.9, 1.32), tl, d, 1.3, 1.52, yf=0.45)
    return dict(placa="CEN_ots", cam=c, atores=[sm, st], hora="manha", foco_ator=1)


def P63(tl, d):   # "…mas Matheus não conseguiu responder.": close: a boca abre e fecha sem som, respiração curta, suor (×4,6)
    Pc = placa("CEN_close"); pos = (-5.05, 6.3, 0.15)
    st = ator(tr(MT, Pc, pos, "frente", 1, "medo"), tl)
    st["fpose"] = lambda s: pose(MT, "frente", s, tronco=1.5 * math.sin(s * 8), braco_d=6, braco_e=-6)
    e = dict(st["rosto"] or {}); ab = 0.32 * max(0.0, math.sin(tl * 3.4)) * janela(tl, 0.3, d - 0.3)
    e.update(boca="aberta" if ab > 0.06 else "linha", abertura=ab, largura=0.7, suor=sv(tl / 0.6), t=tl); st["rosto"] = e
    st["sem_fala_auto"] = True
    z = 1.5 + 2.3 * sv(tl / (d * 0.9))
    c = cam(Pc, (pos[0], pos[1], AE.altura(MT) * (0.86 + 0.05 * sv(tl / d))), tl, d, z, z, yf=0.42)
    return dict(placa="CEN_close", cam=c, atores=[st], hora="manha", susto=True)


# ============================================================ SEQUÊNCIA 11: as perguntas
def P64(tl, d):   # "Como seu melhor amigo poderia…": Rafael em câmera lenta, sorrindo sem saber de nada
    Pc = placa("CEN_medio"); pos = (-5.05, 6.6, 0.15)
    st = ator(tr(RF, Pc, pos, "tres_quartos", 1, "sorriso"), tl * 0.5)
    st["fpose"] = lambda s: pose(RF, "tres_quartos", s * 0.5, braco_d=10, antebraco_d=20, braco_e=-10, antebraco_e=-25, cabeca=-3 * math.sin(s * 0.8))
    c = cam(Pc, (pos[0], pos[1], 1.4), tl, d, 1.9, 2.25, yf=0.47)
    return dict(placa="CEN_medio", cam=c, atores=[st], hora="manha")


def P65(tl, d):   # "…estar envolvido em uma tragédia?": lupa com o Rafael da visão (sujo de poeira) por cima do Rafael real
    est = P64(tl + 1.6, d)
    est["cam"] = cam(placa("CEN_medio"), (-5.05, 6.6, 1.4), tl, d, 2.25, 2.4, yf=0.47)
    est["lupa"] = (sv(tl / 0.3) * (1 - sv((tl - d + 0.35) / 0.3)), "P53", 1.0, None)
    return est


def P66(tl, d):   # "E por que ele próprio aparecia…": olha as próprias mãos e o relógio (antebraço para a câmera)
    Pc = placa("CEN_close"); pos = (-5.05, 6.3, 0.15)
    st = ator(tr(MT, Pc, pos, "frente", 1, "preocupacao"), tl, relogio=0.3 * janela(tl, 0.7, 1.4))
    st["fpose"] = lambda s: olhar_maos_ik(MT, "frente", s, sv((s - 0.15) / 0.45))
    c = cam(Pc, (pos[0], pos[1], AE.altura(MT) * 0.74), tl, d, 1.35, 1.55, yf=0.45)
    return dict(placa="CEN_close", cam=c, atores=[st], hora="manha")


def P67(tl, d):   # "…no meio daquela destruição?": o reflexo dele na vitrine vira, por um instante, o Matheus da visão (fusão)
    Pc = placa("CEN_calcada"); y = 8.1
    sm = ator(tr(MT, Pc, (-5.9, y + 0.42, 0.15), "costas", 1, None), tl)
    sm["fpose"] = lambda s: pose(MT, "costas", s, braco_d=9, antebraco_d=6, braco_e=-9, antebraco_e=-6, cabeca=-4)
    sr = ator(tr(MT, Pc, (-7.6, y - 0.45, 0.15), "frente", 1, "preocupacao"), tl, alfa=0.38, sem_sombra_proj=True)
    c = cam(Pc, (-6.6, y, 1.35), tl, d, 1.9, 2.1, yf=0.42)
    est = dict(placa="CEN_calcada", cam=c, atores=[sr, sm], hora="manha", foco_ator=1)
    k = janela(tl, 0.45, 1.25, 0.25, 0.3)

    def fusao(cv, X):
        if k <= 0:
            return
        x, y_, u = X.cabeca(0)
        w, h = u * 2.4, u * 3.0
        fo = foto("P59", 0.9); H0, W0 = fo.shape[:2]
        rec = fo[int(H0 * 0.18):int(H0 * 0.52), int(W0 * 0.22):int(W0 * 0.78)]          # o rosto do Matheus da visão
        im = cv2.resize(rec, (int(w), int(h)))
        ov = skia.Path(); ov.addOval(skia.Rect.MakeXYWH(x - w / 2, y_ - h * 0.45, w, h))
        cv.save(); cv.clipPath(ov, doAntiAlias=True)
        cv.drawImage(GF.skimg(im), x - w / 2, y_ - h * 0.45, skia.SamplingOptions(), skia.Paint(Alphaf=0.7 * k)); cv.restore()
        g = GF.borda(GM.CIANO, 5, 0.6 * k); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 4)); cv.drawPath(ov, g)
    fx(est, fusao)
    return est


def P68(tl, d):   # "Será que Matheus estava tentando impedir uma tragédia…": super close do olho com o reflexo da explosão
    return dict(insert=lambda t: GM.olho_close(tl, abertura=0.95, susto=False, reflexo=foto("P49", 0.7), mergulho=0.1 * sv(tl / d), ciano=0.5, vermelho=0.55))


def P69(tl, d):   # "…que ele mesmo provocaria?": pull-out lento: Matheus pequeno; Rafael indo embora e acenando; a sombra comprida
    Pc = placa("CEN_calcada")
    st = ator(tr(MT, Pc, (CAL_X, 8.3, 0.15), "perfil", 1, "preocupacao"), tl)       # dentro do quadro (antes em 7,6: cortado na borda)
    st["fpose"] = lambda s: pose(MT, "perfil", s, cabeca=-5, braco_d=-4, braco_e=-4)
    if tl < 1.4:
        trj = andando(RF, Pc, (CAL_X - 0.1, 8.9, 0.15), (0, 1, 0), tl, "sorriso", mult=0.6); sr = ator(trj, tl)
    else:
        y_ = andando(RF, Pc, (CAL_X - 0.1, 8.9, 0.15), (0, 1, 0), 1.4, "sorriso", mult=0.6).estado(1.4)["pos"][1]
        sr = ator(tr(RF, Pc, (CAL_X - 0.1, y_, 0.15), "tres_quartos", -1, "sorriso"), tl)
        sr["fpose"] = lambda s: aceno(RF, "tres_quartos", s, s, sv((s - 1.5) / 0.3))
    c = cam(Pc, lambda s: (CAL_X, 8.75 + 0.4 * sv(s / d), 1.3), tl, d, 1.7, 1.02, yf=0.47, curva=suave)
    return dict(placa="CEN_calcada", cam=c, atores=[st, sr], hora="manha", foco_ator=0)


def P70(tl, d):   # "Continua no episódio 3…": o relógio piscando entre ciano e vermelho; cartão
    def ins(t):
        verm = 1.0 if (tl * 1.4) % 1.0 < 0.5 else 0.0
        img = GM.relogio_close(tl, k_aceso=1.0, vermelho=verm, noite=0.4, zoom=1.0 + 0.2 * saida(tl / d))
        img = (img.astype(np.float32) * (1 - 0.5 * sv((tl - d + 1.2) / 1.0))).astype(np.uint8)
        return G2.cartela_continua(img, t, sv((tl - 0.5) / 0.7), ep=3)
    return dict(insert=ins, relogio_fx=1, cartela=sv((tl - 0.5) / 0.7))


# ---------------------------------------------------------------- o carro (sprite) da avenida do EP1
_SPR = {}


def sprite_carro(ang):
    a = min(PL.P1.ANGULOS, key=lambda x: min(abs(x - ang % 360), 360 - abs(x - ang % 360)))
    if a not in _SPR:
        Pc = placa(f"CARRO_{a:03d}")
        img = np.asarray(Pc.compor(pesos=Pc.m["pesos_padrao"], saida=(Pc.W, Pc.H)))[..., :3]
        alfa = (np.clip(Pc.camadas["meio"]["alfa"], 0, 1) * 255).astype(np.uint8)
        if alfa.shape[:2] != img.shape[:2]:
            alfa = cv2.resize(alfa, (img.shape[1], img.shape[0]))
        _SPR[a] = np.dstack([img, alfa])
    return _SPR[a]


def carro_cena(est, Pc, pos, yaw, t, borrao=0.0):
    nome = est["placa"]; cp = (PL.CAMS.get(nome) or PL.P1.CAMS[nome])
    cpos = cp[1]["pos"] if len(cp) == 2 else cp[2]["pos"]

    def f(cv, X):
        x0, y0 = X.tela((pos[0], pos[1], 0.15)); _, yt = X.tela((pos[0], pos[1], 1.55))
        phi = math.degrees(math.atan2(cpos[1] - pos[1], cpos[0] - pos[0]))
        GM.carro_sprite(cv, sprite_carro(phi - yaw), x0, y0, (y0 - yt) * 1.05, borrao=borrao)
    # profundidade real: o carro só fica por cima de quem está MAIS LONGE da câmera que ele (nunca atravessa os personagens)
    dist = lambda q: math.hypot(q[0] - cpos[0], q[1] - cpos[1])
    perto = [a for a in est.get("atores", []) if dist(a["pos"]) < dist(pos)]
    obj(est, f, frente=not perto)
    return est


# ============================================================ lista de planos
def _c(pal, t_aprox, ant=0.08):
    cands = [p["ini"] for p in PAL if _limpa(p["w"]) == pal.lower()]
    return round(min(cands, key=lambda x: abs(x - t_aprox)) - ant, 3)


def _planos():
    L = [("P01", 0.0, P01, None), ("P02", _c("criminoso", 1.58), P02, "corte"), ("P03", _c("sem", 2.82), P03, "corte"),
         ("P04", _c("mas", 4.34), P04, "corte"), ("P05", _c("lembrou", 6.12), P05, "crash"), ("P06", _c("ele", 8.33), P06, "mergulho"),
         ("P07", _c("só", 11.01), P07, "estilhaco"), ("P08", _c("decidiu", 12.42), P08, "corte"), ("P09", _c("matheus", 14.62), P09, "crash"),
         ("P10", _c("e", 16.88), P10, "corte"), ("P11", _c("das", 17.76), P11, "corte"), ("P11b", _c("que", 18.34, 0.04), P11b, "corte"),
         ("P11c", _c("próximas", 18.74, 0.06), P11c, "corte"), ("P12", _c("a", 19.59), P12, "chicote"), ("P13", _c("o", 21.47), P13, "corte"),
         ("P14", _c("contido", 22.76), P14, "corte"), ("P15", _c("o", 23.70), P15, "corte"), ("P16", _c("visto", 24.78), P16, "corte"),
         ("P17", _c("conseguiu", 26.16), P17, "corte"), ("P18", _c("pela", 28.14), P18, "corte"), ("P19", _c("matheus", 29.96), P19, "corte"),
         ("P20", _c("ele", 32.60), P20, "corte"), ("P21", _c("afinal", 35.34), P21, "chicote"), ("P22", _c("usar", 38.46, 0.2), P22, "corte"),
         ("P23", _c("milhares", 39.58, 0.25), P23, "flash_ciano"), ("P24", _c("nos", 41.40), P24, "chicote"), ("P25", _c("começou", 42.78), P25, "corte"),
         ("P26", _c("desconhecidos", 43.50), P26, "corte"), ("P27", _c("e", 44.20), P27, "corte"), ("P28", _c("perigos", 45.28), P28, "corte"),
         ("P29", _c("mas", 46.90), P29, "corte"), ("P30", _c("toda", 49.85), P30, "corte"), ("P31", _c("outra", 53.24, 0.4), P31, "corte"),
         ("P32", _c("um", 55.32), P32, "chicote"), ("P33", _c("acidente", 56.90), P33, "corte"), ("P34", _c("perdeu", 57.34), P34, "corte"),
         ("P35", _c("uma", 59.38), P35, "chicote"), ("P36", _c("acabou", 61.74), P36, "corte"), ("P37", _c("antes", 63.69), P37, "corte"),
         ("P38", _c("matheus", 66.41), P38, "corte"), ("P39", _c("poder", 68.18), P39, "corte"), ("P40", _c("até", 70.36), P40, "chicote"),
         ("P41", _c("dia", 71.44), P41, "corte"), ("P42", _c("rafael", 73.96, 0.26), P42, "corte"), ("P43", _c("os", 74.63, 0.0), P43, "corte"),
         ("P44", _c("mas", 77.04), P44, "corte"), ("P45", _c("tocou", 78.24), P45, "corte"), ("P46", _c("teve", 79.73), P46, "crash"),
         ("P47", _c("assustadora", 80.82), P47, "crash"), ("P48", _c("ele", 82.67), P48, "vidro"), ("P49", _c("explosão", 84.00, 0.02), P49, "corte"),
         ("P50", _c("pessoas", 85.02), P50, "corte"), ("P51", _c("e", 86.40), P51, "corte"), ("P52", _c("e", 88.70), P52, "corte"),
         ("P53", _c("confusão", 89.82, 0.0), P53, "crash"), ("P54", _c("mas", 91.95), P54, "corte"), ("P55", _c("na", 94.38), P55, "corte"),
         ("P56", _c("lado", 96.44), P56, "chicote"), ("P57", _c("segurando", 97.52), P57, "crash"), ("P58", _c("que", 98.56), P58, "corte"),
         ("P59", _c("era", 100.51), P59, "crash"), ("P60", _c("matheus", 102.24, 0.34), P60, "vidro"), ("P61", _c("braço", 103.08), P61, "corte"),
         ("P62", _c("rafael", 105.02), P62, "corte"), ("P63", _c("mas", 107.16), P63, "corte"), ("P64", _c("como", 109.66), P64, "corte"),
         ("P65", _c("estar", 111.24), P65, "corte"), ("P66", _c("e", 113.42), P66, "corte"), ("P67", _c("no", 115.12), P67, "corte"),
         ("P68", _c("será", 117.28), P68, "crash"), ("P69", _c("que", 119.86, 0.5), P69, "corte"), ("P70", _c("continua", 122.27, 0.07), P70, "corte")]
    out = []
    for i, (pid, ini, fn, ent) in enumerate(L):
        fim = L[i + 1][1] if i + 1 < len(L) else FIM_VOZ + FIM_CARTELA
        out.append((pid, ini, fim, fn, ent))
    return out


PLANOS = _planos(); INI = {p[0]: p[1] for p in PLANOS}; DUR = PLANOS[-1][2]
ANTERIOR = {PLANOS[i][0]: PLANOS[i - 1][0] for i in range(1, len(PLANOS))}

MAPA = [("criminoso", "P02", "o criminoso com a pistola apontada"), ("fazer", "P03", "as mãos pedindo calma"), ("instante", "P04", "o relógio pisca"),
        ("visão", "P05", "o olho e o mergulho"), ("caído", "P06", "o homem caído (visão)"), ("decidiu", "P08", "a mão fecha em punho"),
        ("gritou", "P09", "o grito"), ("atenção", "P10", "os passantes viram a cabeça"), ("pessoas", "P11", "rostos virando"),
        ("confusão", "P12", "gente correndo"), ("criminoso", "P13", "o criminoso agarrado", 2), ("contido", "P14", "a pistola cai e desliza"),
        ("homem", "P15", "o homem pelo vidro", 2), ("visão", "P16", "a lupa com o homem caído", 2), ("escapar", "P17", "o homem foge correndo"),
        ("primeira", "P18", "olha as mãos sob a sirene"), ("futuro", "P19", "o anel ciano; a visão se estilhaça"), ("poder", "P20", "sorriso incrédulo"),
        ("tragédia", "P21", "anda pensando"), ("ajudar", "P22", "pontos ciano sobre cada pessoa"), ("milhares", "P23", "o mapa de luzes"),
        ("dias", "P24", "time-lapse"), ("tocar", "P25", "toca uma senhora"), ("desconhecidos", "P26", "aperto de mão"), ("avisar", "P27", "fala de mãos abertas"),
        ("estranho", "P29", "a imagem falha; relógio vermelho"), ("futuro", "P30", "o dedo segura o dominó", 3), ("inesperada", "P31", "os dominós vermelhos caem"),
        ("homem", "P32", "o apressado na faixa", 3), ("acidente", "P33", "o carro passa raspando"), ("oportunidade", "P34", "a porta de vidro fecha"),
        ("traição", "P35", "a lupa com as silhuetas"), ("relacionamento", "P36", "devolve o chaveiro e vai embora"), ("verdade", "P37", "ele sem entender"),
        ("perceber", "P38", "no quarto, olha o relógio"), ("consequências", "P39", "os cacos com os desfechos"), ("certo", "P40", "uma nova manhã"),
        ("amigo", "P41", "alguém acena"), ("rafael", "P42", "RAFAEL"), ("cumprimentaram", "P43", "aperto de mão e tapinha"),
        ("braço", "P45", "a mão no braço; anel; relógio vermelho"), ("visão", "P46", "o olho arregalado", 4), ("explosão", "P49", "a explosão"),
        ("correndo", "P50", "gente correndo"), ("destruídos", "P51", "a fachada desaba"), ("confusão", "P53", "Rafael no meio da destruição", 3),
        ("pior", "P54", "cinzas em câmera lenta"), ("olhou", "P55", "vira a cabeça"), ("pessoa", "P56", "a silhueta"), ("objeto", "P57", "a mão com o objeto"),
        ("gelar", "P58", "o tempo congela"), ("ele", "P59", "era ele mesmo", 12), ("soltou", "P60", "solta o braço"), ("perguntou", "P62", "Rafael pergunta"),
        ("responder", "P63", "a boca abre sem som"), ("amigo", "P64", "Rafael sorrindo", 4), ("tragédia", "P65", "a lupa com o Rafael da visão", 3),
        ("próprio", "P66", "olha as mãos"), ("destruição", "P67", "o reflexo vira o Matheus da visão"), ("impedir", "P68", "o olho com a explosão", 2),
        ("provocaria", "P69", "Matheus sozinho; Rafael acena"), ("continua", "P70", "CONTINUA NO EPISÓDIO 3")]


# ============================================================ legendas
DESTAQUES = {"MATHEUS", "CRIMINOSO", "ARMADO", "VISÃO", "HOMEM", "CAÍDO", "CHÃO", "DECIDIU", "GRITOU", "AFASTAREM", "CONFUSÃO", "ENORME", "CONTIDO",
             "ESCAPAR", "PRIMEIRA", "FUTURO", "PODER", "TRAGÉDIA", "MILHARES", "DESCONHECIDOS", "PERIGOS", "ESTRANHO", "INESPERADA", "ACIDENTE",
             "OPORTUNIDADE", "TRAIÇÃO", "RELACIONAMENTO", "VERDADE", "CONSEQUÊNCIAS", "RAFAEL", "BRAÇO", "ASSUSTADORA", "EXPLOSÃO", "CORRENDO",
             "DESTRUÍDOS", "PIOR", "PESSOA", "OBJETO", "GELAR", "ELE", "MESMO", "SOLTOU", "RESPONDER", "DESTRUIÇÃO", "PROVOCARIA", "EPISÓDIO", "3"}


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

# Olho branco arregalado ("surpresa", "medo", "desespero") SÓ nos planos de susto (regra do diretor, 03/12/2026)
SUSTO = {"P01": "a pistola apontada para ele", "P03": "sem saber o que fazer, diante da arma", "P11": "rostos virando para o grito (preocupação)",
         "P12": "a confusão: gente fugindo", "P13": "o criminoso agarrado", "P17": "o homem fugindo em pânico", "P32": "o carro vindo (o apressado puxado)",
         "P33": "o carro passa raspando", "P46": "a visão mais assustadora (olho arregalado)", "P47": "o mergulho na visão assustadora",
         "P49": "a explosão", "P50": "pessoas fugindo da explosão", "P52": "gente fugindo na fumaça", "P53": "Rafael perdido na destruição",
         "P54": "Rafael na destruição", "P58": "o coração gela (o tempo congela)", "P60": "solta o braço do amigo, assustado",
         "P61": "Rafael surpreso; Matheus ofegante", "P63": "não consegue responder (susto)", "P51": "gente fugindo da explosão (visão)"}


# ============================================================ estado e quadro
def plano_em(t):
    for p in PLANOS:
        if p[1] <= t < p[2]:
            return p
    return PLANOS[-1]


_JUNTAS = ("braco_d", "braco_e", "antebraco_d", "antebraco_e", "mao_d", "mao_e", "cabeca", "tronco")


def _suave(f, t, dt=1 / 30):
    """Filtro temporal leve (¼, ½, ¼ em t − 1 quadro, t, t + 1 quadro) nos ângulos do corpo: tira o ziguezague de ~1° por quadro
    (pose segurada viva em degraus de 0,15 s) que o QA de tremor acusava, sem atrasar o gesto. Não mistura poses de vistas
    diferentes nem a troca de lado do cotovelo (salto > 25° num quadro fica como está)."""
    p = f(t)
    try:
        a, b = f(max(0.0, t - dt)), f(t + dt)
    except Exception:
        return p
    out = dict(p)
    for j in _JUNTAS:
        if j in p and isinstance(p[j], (int, float)):
            va, vb, v = a.get(j, p[j]), b.get(j, p[j]), p[j]
            if abs(va - v) < 25 and abs(vb - v) < 25:
                out[j] = 0.25 * va + 0.5 * v + 0.25 * vb
    return out


def pos_estado(est, tl, d):
    for st in est.get("atores", []):
        P = st["P"]
        if not st.get("sem_vivo") and not st.get("incl"):          # mãos naturais: braço vivo com atraso e pose segurada viva
            if st.get("fpose"):
                fp = st["fpose"]
            elif st.get("_trj") is not None and st["pose"] is st.get("_pose_trj"):
                fp = (lambda trj: (lambda s: trj.estado(s)["pose"]))(st["_trj"])
            else:
                fp = (lambda p0: (lambda s: p0))(st["pose"])
            try:
                st["pose"] = _suave(lambda s_: MN.vivo(P, fp, s_), st.get("_t", tl))
            except Exception:
                st["pose"] = fp(st.get("_t", tl))
        elif st.get("fpose"):
            st["pose"] = _suave(st["fpose"], st.get("_t", tl))
        st["pose"] = AN.corrigir_cruzamento(P, st["pose"], st["vista"])
        for l in "de":
            if P.G.cotovelo_invertido(st["pose"], st["vista"], l)[0]:
                st["pose"] = dict(st["pose"]); st["pose"][f"antebraco_{l}"] = 0.0
        if st.get("rosto") is not None:
            e = dict(st["rosto"])
            for k, v in R24.EXTRAS.items():
                e.setdefault(k, v)
            if st.get("fala") and not st.get("sem_fala_auto"):
                boca_fala(e, est.get("t", tl) + 0.37 * len(P.nome))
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
_REFLEXO = {}


def foto(pid, tl):
    """Imagem de outro plano (reflexos, lupas, cacos): renderizada uma vez por processo."""
    if (pid, tl) not in _REFLEXO:
        _REFLEXO[(pid, tl)] = quadro_base(INI[pid] + tl)
    return _REFLEXO[(pid, tl)]


def _ponto_tela(est, alvo):
    """'cabecaN' → a cabeça do ator N na tela."""
    if isinstance(alvo, str) and alvo.startswith("cabeca"):
        Pc = placa(est["placa"]); x, y, _ = cabeca_tela(Pc, est["cam"], est["atores"][int(alvo[6:])]); return x, y
    return alvo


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
    if est.get("desaba"):
        ret, td = est["desaba"]; img = G2.fachada_desaba(img, ret, td)
    if est.get("onda"):
        cx, cy, te = est["onda"]; img = G2.onda_choque(img, cx, cy, te)
    if est.get("lupa"):
        k, pid, tf, onde = est["lupa"]
        if k > 0:
            fo = G2.visao(foto(pid, tf + 0.3 * tl), t, 1.0, "medo", moldura=False)
            ox, oy = (OW * 0.72, OH * 0.3) if onde is None else _ponto_tela(est, onde)
            img = _lupa_com(img, fo, min(OW - 250, max(250, ox)), max(260, oy - 60), 230, k)
    if est.get("lupa_img"):
        k, f, (ox, oy) = est["lupa_img"]
        if k > 0:
            img = _lupa_com(img, G2.visao(f(tl), t, 1.0, "medo", moldura=False), ox, oy, 230, k)
    if est.get("visao"):
        img = G2.visao(img, t, 1.0, est["visao"])
    if est.get("frio"):
        k = est["frio"]; f = img.astype(np.float32); g = f.mean(axis=2, keepdims=True)
        img = np.clip(f * (1 - 0.45 * k) + g * 0.45 * k * np.array([0.85, 0.95, 1.15]), 0, 255).astype(np.uint8)
    if est.get("falha"):
        img = G2.falha(img, t, est["falha"])
    if est.get("vislumbre") and tl >= est["vislumbre"][0]:
        k = sv((tl - est["vislumbre"][0]) / 0.08); img = GM.vislumbre(img, t, k, est["vislumbre"][1])
    if est.get("clarao") and tl >= est["clarao"][0]:
        c0, c1 = est["clarao"]; sai = est.get("clarao_saida")
        kc = sv((tl - c0) / c1) if sai is None else (sv((tl - c0) / c1) * (1 - sv((tl - c0 - c1) / sai)))
        img = GM.clarao(img, kc)
    _BASE[key] = img
    if len(_BASE) > 40:
        _BASE.pop(next(iter(_BASE)))
    return img


def _lupa_com(img, conteudo, ox, oy, r, k):
    """Lupa oval com outra imagem dentro (o relance da visão sobre a realidade)."""
    if k <= 0:
        return img
    rr = max(4, int(r * GF.pop(cl(k))))
    c = cv2.resize(conteudo, (int(OW * 0.5), int(OH * 0.5)))
    h, w = c.shape[:2]; crop = c[h // 2 - rr:h // 2 + rr, w // 2 - rr:w // 2 + rr]
    crop = cv2.resize(crop, (2 * rr, 2 * rr))
    m = np.zeros((2 * rr, 2 * rr), np.float32); cv2.ellipse(m, (rr, rr), (rr, rr), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    out = img.copy(); y0, x0 = int(oy - rr), int(ox - rr)
    y0 = max(0, min(OH - 2 * rr, y0)); x0 = max(0, min(OW - 2 * rr, x0))
    sub = out[y0:y0 + 2 * rr, x0:x0 + 2 * rr]; mm = m[:sub.shape[0], :sub.shape[1], None] * cl(k * 2)
    out[y0:y0 + 2 * rr, x0:x0 + 2 * rr] = (sub * (1 - mm) + crop[:sub.shape[0], :sub.shape[1]] * mm).astype(np.uint8)
    cv2.circle(out, (x0 + rr, y0 + rr), rr, (111, 243, 255), 6, cv2.LINE_AA)
    return out


def _fim_anterior(pid):
    a = ANTERIOR.get(pid)
    if a is None:
        return None
    fim = next(p[2] for p in PLANOS if p[0] == a)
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
    if est.get("borrao") and not est.get("insert"):
        img = HD.desfoque_movimento(img, quadro_base(t + 1 / (2 * FPS)))
    if ent in ("vidro",) and tl < 0.55:
        prev = _fim_anterior(est["id"]); img = GM.rasgar_vidro(prev, img, tl / 0.55)
    elif ent == "estilhaco" and tl < 0.5:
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
    if legenda and t < FIM_VOZ + 0.1 and not est.get("sem_legenda") and (est.get("cartela") or 0) < 0.3:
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
            try:
                cv2.imwrite(str(pasta / f"q{n:04d}_{plano_em(n / FPS)[0]}.jpg"), cv2.cvtColor(quadro(n), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
                print("ok", n, plano_em(n / FPS)[0], flush=True)
            except Exception as e:
                import traceback; traceback.print_exc(); print("ERRO", n, plano_em(n / FPS)[0], e, flush=True)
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
