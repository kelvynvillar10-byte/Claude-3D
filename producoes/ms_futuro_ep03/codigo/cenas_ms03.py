#!/usr/bin/env python3
"""Minissérie "E se Matheus pudesse ver o futuro de qualquer pessoa?", EPISÓDIO 3 — decupagem, animação e composição.
Segue o PLANEJAMENTO aprovado pelo diretor em 12/12/2026 ("Aprovado"): 65 planos, narração exata do roteiro, o mesmo
Matheus e o mesmo Rafael dos EPs 1 e 2, o Matheus do futuro (PROPOSTA aprovada), a visão "diferente" (anel e relógio
BRANCOS, a visão azul que congela, a fumaça recuando, os prédios voltando ao normal na mesma câmera e a rua vazia num
branco-pálido parado), a saída em cacos de vidro, o sorriso estranho do Rafael. Nada é resolvido: ninguém aparece como
"quem deu o poder".
Motor: motor_ms03.py (padrão aprovado: rosto v24 chamativo, HD, lente cinematográfica, sombra da silhueta, mãos naturais).
Regras permanentes: olho branco arregalado só nos planos da lista SUSTO; braço nunca cruzando; caminhada de perfil e vista
seguindo o passo; sentado só de perfil e a mão nunca atravessa o apoio; segurar outro personagem com _ponto_de + _segura +
_suaviza_bracos; nada robótico (tempos desencontrados, olhar antes de mover).
Uso: cenas_ms03.py [--png pasta --quadros ID,ID:s,N...] | [--seg arq --de N --ate M] | (sem argumentos: vídeo sem áudio)
PREVIA_PLACAS=1 usa as placas de prévia (testes de pose e tempo).
"""
import os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from motor_ms03 import *            # noqa: F401,F403
import motor_ms03 as M              # noqa: E402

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
        dist = float(np.linalg.norm(np.asarray(PL.P2.CAMS[placa_][1]["pos"]) - np.asarray(EXP))) - 6.0
        est["camada_prof"] = [(bola, dist)]
        est["pos_img"] = [lambda img, z: G2.luz_fogo(img, math.exp(-te / 1.5) * (0.8 + 0.2 * math.sin(te * 13)))]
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



# ---------------------------------------------------------------- pontos do corpo de outro personagem (lição do EP2 v2)
def _u(P):
    return AE.altura(P) / P.altura_H


def _ponto_de(PA, poseA, yA, alvo, frente=1):
    """Ponto do corpo de A (de perfil, virado para +y com frente=1 ou para -y com frente=-1) no mundo (y, altura):
    alvo = ('mao'|'cotovelo'|'ombro'|'meio'|'biceps', lado)."""
    M_ = PA.H.esqueleto(mao_anatomica("perfil", poseA, PA), "perfil"); tipo, l = alvo
    if tipo == "mao":
        hx, hy = PA.G.encaixe_mundo(mao_anatomica("perfil", poseA, PA), "perfil", l)
    else:
        o = M_[f"antebraco_{l}" if tipo in ("cotovelo", "meio") else f"braco_{l}"].mapXY(0, 0); hx, hy = o.x(), o.y()
        if tipo == "biceps":
            c_ = M_[f"antebraco_{l}"].mapXY(0, 0); hx, hy = (hx + c_.x()) / 2, (hy + c_.y()) / 2
        if tipo == "meio":
            mx, my = PA.G.encaixe_mundo(mao_anatomica("perfil", poseA, PA), "perfil", l); hx, hy = (hx + mx) / 2, (hy + my) / 2
    return yA + frente * hx * _u(PA), -hy * _u(PA)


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


def _suaviza_bracos(p, vizinhos):
    for j in ("braco_d", "antebraco_d", "braco_e", "antebraco_e"):
        vals = [p.get(j, 0.0)] + [q.get(j, 0.0) for q in vizinhos]
        p[j] = sum(vals) / len(vals)
    return p


def fala_rosto(st, tl, forca=1.0):
    """Boca mexendo na fala (rosto v24) sem trocar a expressão."""
    st["fala"] = True; return st


def boca_muda(st, tl, d, forca=0.32):
    """A boca abre e fecha sem som (tenta falar)."""
    e = dict(st["rosto"] or {}); ab = forca * max(0.0, math.sin(tl * 3.4)) * janela(tl, 0.25, d - 0.2)
    e.update(boca="aberta" if ab > 0.06 else "linha", abertura=ab, largura=0.7); st["rosto"] = e; st["sem_fala_auto"] = True


# ============================================================ posições (mundo, m)
CAL_X = -5.1
PT_MT = (4.95, 0.5, 0.15)              # o Matheus no ponto de ônibus (vira para +y)
PT_RF = (4.9, 1.05, 0.15)              # o Rafael esperando o ônibus (vira para -y)
CL = (-5.05, 6.3, 0.15)                # closes no CEN_close
OTS_C = (-5.32, 4.95, 0.15); OTS_F = (-4.85, 6.25, 0.15)    # por cima do ombro (de costas, desfocado) e quem está de frente
FX_X = -3.85; FX_Y = 22.55             # a faixa de pedestres (CEN_faixa)
MT_DES = (1.4, 21.4, 0.15)             # o Matheus dentro da visão destruída (DES_lado)
SIL = (3.9, 22.9, 0.15)                # a silhueta do EP2 (o próprio Matheus)
MT_V = (0.2, 18.0, 0.15)               # o Matheus jovem na rua vazia (vira para +y)
MV_V = (-0.15, 19.9, 0.15)             # o Matheus do futuro parado diante dele (vira para -y)
SUSTO_EP = ("P19", "P27", "P28", "P37", "P52")


# ============================================================ cenas auxiliares (fotos, lupas, reflexos) fora da linha do tempo
def X_sil(tl, d):    # a revelação do EP2 (P59): a silhueta vira o rosto e é o próprio Matheus, na fumaça
    Pc = placa("DES_lado")
    st = ator(tr(MT, Pc, SIL, "tres_quartos", -direcao_tela(Pc, (1, 0.3, 0)), "determinado"), tl, relogio=1.0)
    st["fpose"] = lambda s: pose(MT, "tres_quartos", s, braco_d=10, antebraco_d=30, braco_e=-6, antebraco_e=-10)
    c = cam(Pc, (SIL[0], SIL[1], 1.45), tl, d, 2.4, 2.4, yf=0.42)
    est = dict(placa="DES_lado", cam=c, atores=[st], hora="des", visao="medo", exp_extra=-0.15)

    def luz_fogo_lado(cv, X):
        x, y, u = X.cabeca(0)
        q = GF.pt(0xFFFF9A40, 0.4); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, u * 0.9)); cv.drawCircle(x + u * 1.3, y + u * 0.3, u * 1.1, q)
    obj(est, luz_fogo_lado)
    _des_fx(est, tl, parado=0.0)
    return est


def X_foto(tl, d):   # a foto dos dois amigos sorrindo (desenho nosso, sem escrita), de manhã no centro
    Pc = placa("CEN_medio")
    sm = ator(tr(MT, Pc, (-5.2, 6.45, 0.15), "tres_quartos", 1, "alegria"), 1.0)
    sr = ator(tr(RF, Pc, (-4.75, 6.75, 0.15), "tres_quartos", -1, "alegria"), 1.7)
    sm["fpose"] = lambda s: pose(MT, "tres_quartos", s, braco_d=12, antebraco_d=20, braco_e=-10, antebraco_e=-18)
    sr["fpose"] = lambda s: aceno(RF, "tres_quartos", s, s, 1.0, lado="e")
    c = cam(Pc, (-4.98, 6.6, 1.45), tl, d, 1.95, 1.95, yf=0.42)
    return dict(placa="CEN_medio", cam=c, atores=[sm, sr], hora="manha")


def X_rafsujo(tl, d):   # o Rafael da visão (EP2), sujo de poeira no meio da destruição
    Pc = placa("DES_meio"); pos = (0.9, 23.0, 0.15)
    st = ator(tr(RF, Pc, pos, "tres_quartos", 1, "preocupacao"), tl, sujo=1.0)
    c = cam(Pc, (pos[0], pos[1], 1.35), tl, d, 2.3, 2.3, yf=0.42)
    est = dict(placa="DES_meio", cam=c, atores=[st], hora="des", visao="medo")
    _des_fx(est, tl)
    return est


def X_exp(tl, d):    # a explosão do EP2 (para o reflexo no olho do Matheus do futuro)
    est = _explosao_est(tl, "INT_alto", 1.12, 1.12, 0.0)
    return est


def _toque_lembranca(tl, d, P, y_f, lado, alvo_H, aperto=False):
    Pc = placa("CEN_calcada")
    sf = ator(tr(P, Pc, (CAL_X - 0.05, y_f, 0.15), "perfil", -1, "neutro"), tl + 2)
    if aperto:
        sf["pose"] = alcancar(P, "perfil", tl, "d", alvo_H, k=1.0)
    sm = ator(tr(MT, Pc, (CAL_X, 7.82, 0.15), "perfil", 1, "curioso"), tl, relogio=1.0)
    sm["pose"] = alcancar(MT, "perfil", tl, lado, alvo_H, k=1.0, mao="aberta")
    c = cam(Pc, (CAL_X, (y_f + 7.82) / 2, 1.2), tl, d, 2.0, 2.0, yf=0.47)
    est = dict(placa="CEN_calcada", cam=c, atores=[sf, sm], hora="manha")
    fx(est, lambda cv, X: GM.anel_toque(cv, *X.mao(1, lado)[0], X.mao(1, lado)[1] * 1.1, tl, 1.0))
    return est


def X_toque1(tl, d):   # o toque na senhora (EP2)
    return _toque_lembranca(tl, d, FIG[7], 8.42, "e", (1.95, -(MT.altura_H * 0.69)))


def X_toque2(tl, d):   # o aperto de mão com o rapaz (EP2)
    return _toque_lembranca(tl, d, FIG[10], 8.32, "d", (0.66, -3.4), aperto=True)


EXTRAS = {"X_sil": X_sil, "X_foto": X_foto, "X_rafsujo": X_rafsujo, "X_exp": X_exp, "X_toque1": X_toque1, "X_toque2": X_toque2}


# ============================================================ SEQUÊNCIA 1: a visão não sai da cabeça
def P01(tl, d):   # "Matheus não conseguia…": o quarto à noite; sentado de perfil na beira da cama, a mão em cima do colchão
    Pc, st = _cama(tl, "pensativo", relogio_olha=False)
    c = cam(Pc, (CAMA[0], CAMA[1], 0.95), tl, d, 1.3, 1.5, yf=0.5)
    return dict(placa="QUA_cama", cam=c, atores=[st], hora="quarto")


def _cama_close(tl, rosto):
    """Close em 3/4 do Matheus sentado na cama (da cintura para cima: regra do EP09), virado para a câmera, no escuro."""
    Pc = placa("QUA_cama"); u = AE.altura(MT) / MT.altura_H
    pos = (CAMA[0] - 0.05, CAMA[1] - 0.1, COLCHAO - (MT.H.PROP["barra_camisa"] * u) - 0.02)
    st = ator(tr(MT, Pc, pos, "tres_quartos", direcao_tela(Pc, (-1, 0, 0)), rosto), tl)
    st["fpose"] = lambda s: pose(MT, "tres_quartos", s, braco_d=8, antebraco_d=14, braco_e=-8, antebraco_e=-16, tronco=3, cabeca=4)
    st["sem_sombra_proj"] = True
    return Pc, st, pos


def P02(tl, d):   # "…tirar aquela visão da cabeça.": close no escuro; um reflexo azul da visão passa pelo rosto (×3,6)
    Pc, st, pos = _cama_close(tl, "pensativo")
    st["rosto"] = dict(MT.A.rosto_com_piscada("preocupacao" if tl > 0.9 else "pensativo", tl) or {}, olhar=(0.25, -0.1))
    z = 2.4 + 1.2 * sv(tl / (d * 0.9))
    c = cam(Pc, (pos[0], pos[1], pos[2] + AE.altura(MT) * 0.86), tl, d, z, z, yf=0.42)
    est = dict(placa="QUA_cama", cam=c, atores=[st], hora="quarto")
    fx(est, lambda cv, X: GM.luz_rosto(cv, *X.cabeca(0, 0.2, -0.3)[:2], X.cabeca(0)[2] * 1.3, 0.9 * janela(tl, 0.5, 1.6, 0.3, 0.35)))
    return est


def P03(tl, d):   # "Como ele próprio poderia aparecer…": lupa azul: a silhueta do EP2 vira o rosto e é o próprio Matheus
    est = P02(tl + 2.0, d)
    p_ = est["atores"][0]["pos"]; est["cam"] = cam(placa("QUA_cama"), (p_[0], p_[1], p_[2] + AE.altura(MT) * 0.86), tl, d, 3.6, 3.85, yf=0.44)
    est["lupa"] = (sv(tl / 0.3) * (1 - sv((tl - d + 0.3) / 0.28)), "X_sil", 0.8, (OW * 0.66, OH * 0.27), "azul")
    return est


def P04(tl, d):   # "…no meio de uma cidade destruída?": o centro destruído do alto (azul, fogo laranja); pull-out
    Pc = placa("DES_geral"); vt = visao_t(tl)
    it = [(FIG[2], -1.0, 16.0, -1, 1.0, 0.0), (FIG[3], 1.5, 19.0, -1, 0.9, 0.3), (FIG[9], 0.2, 22.0, -1, 1.1, 0.6)]
    at = passantes(Pc, vt, it, rosto="preocupacao", tipo="correr")
    c = cam(Pc, (2.0, 26.0, 5.6 - 0.6 * saida(tl / d)), tl, d, 1.35, 1.12, yf=0.5)
    est = dict(placa="DES_geral", cam=c, atores=at, hora="des", visao="medo")
    _des_fx(est, tl)
    return est


def P05(tl, d):   # "E por que seu melhor amigo, Rafael,": o celular na mão com a foto dos dois sorrindo; push-in
    return dict(insert=lambda t: G3.celular_foto(tl, foto("X_foto", 1.0, cru=True), zoom=1.0 + 0.12 * saida(tl / d)))


def P06(tl, d):   # "…estava envolvido naquela tragédia?": a foto falha (ciano) e vira o Rafael da visão, sujo de poeira
    def ins(t):
        kf = janela(tl, 0.75, 1.55, 0.12, 0.25)
        return G3.celular_foto(tl, foto("X_foto", 1.0, cru=True), foto2=foto("X_rafsujo", 1.0), k_falha=kf, zoom=1.12 + 0.18 * sv(tl / d))
    return dict(insert=ins)


# ============================================================ SEQUÊNCIA 2: a procura
def P07(tl, d):   # "Desesperado por respostas,": anda rápido de perfil pela calçada, olhando em volta; travelling
    Pc = placa("CEN_calcada")
    trj = andando(MT, Pc, (CAL_X, 7.4, 0.15), (0, 1, 0), tl, rosto="preocupacao", mult=1.05)
    st = ator(trj, tl)
    if st["rosto"]:
        st["rosto"] = dict(st["rosto"], olhar=(0.55 if (tl // 0.7) % 2 == 0 else -0.35, 0.0))
    c = cam(Pc, lambda s: V(trj.estado(s)["pos"], float) + [0.3, 0.6, 1.0], tl, d, 1.3, 1.42, yf=0.5)
    return dict(placa="CEN_calcada", cam=c, atores=[st], hora="manha")


def P08(tl, d):   # rajada 1 ("…Matheus decidiu procurar…"): na faixa, olha para um lado e para o outro
    Pc = placa("CEN_faixa"); pos = (FX_X - 0.15, FX_Y - 0.6, 0.15)
    trj = tr(MT, Pc, pos, "tres_quartos", direcao_tela(Pc, (1, 0, 0)), "preocupacao")
    trj.faz(tipo="virar", t0=0.42, vistas=["tres_quartos", "frente", "tres_quartos"], passo=0.1, direcao=-direcao_tela(Pc, (1, 0, 0)))
    st = ator(trj, tl)
    if st["rosto"]:
        st["rosto"] = dict(st["rosto"], olhar=(0.6 if tl < 0.45 else -0.6, 0.0))
    c = cam(Pc, (pos[0], pos[1], 1.3), tl, d, 2.2, 2.55, yf=0.45)
    return dict(placa="CEN_faixa", cam=c, atores=[st], hora="manha")


def P09(tl, d):   # rajada 2 ("…Rafael."): de cima, ele pequeno na calçada cheia; o Rafael longe, parado
    Pc = placa("CEN_geral")
    it = [(FIG[1], -5.0, 2.5, 1, 1.0, 0.0), (FIG[3], -4.5, 12.0, -1, 1.0, 0.5), (FIG[6], -5.5, 8.5, -1, 0.95, 0.3), (FIG[9], -4.4, 5.5, 1, 1.1, 0.8),
          (FIG[11], -4.9, 10.5, -1, 0.9, 0.15)]
    at = passantes(Pc, tl, it)
    sm = ator(tr(MT, Pc, (CAL_X, 4.6, 0.15), "tres_quartos", 1, "preocupacao"), tl)
    sr = ator(tr(RF, Pc, (-4.3, 14.2, 0.15), "tres_quartos", -1, "neutro"), tl + 1.0, celular="e")
    sr["fpose"] = lambda s: celular_peito(RF, "tres_quartos", s)
    c = cam(Pc, (-4.6, 8.5, 0.9), tl, d, 1.25, 1.42, yf=0.45)
    return dict(placa="CEN_geral", cam=c, atores=at + [sm, sr], hora="manha", foco_ator=len(at))


def P10(tl, d):   # "Quando encontrou o amigo,": no ponto de ônibus, Rafael mexe no celular, ergue a cabeça, sorri e acena
    Pc = placa("CEN_ponto"); dl = direcao_tela(Pc, (0, 1, 0))
    trj = tr(RF, Pc, PT_RF, "tres_quartos", -dl, "neutro"); trj.rosto(0.55, "sorriso", (0.0, 0.0))
    st = ator(trj, tl)
    kc = 1 - sv((tl - 0.4) / 0.3)

    def fp(s):
        p = celular_peito(RF, "tres_quartos", s, kc, cabeca=12 * kc)
        if s > 0.75:
            q = aceno(RF, "tres_quartos", s, s, sv((s - 0.75) / 0.3), lado="d")
            p.update({j: q[j] for j in ("braco_d", "antebraco_d", "dedos_d", "mao_vista_d") if j in q})
        return p
    st["fpose"] = fp
    if tl < 0.6:
        st["celular"] = "e"
    c = cam(Pc, (PT_RF[0], PT_RF[1], 1.42), tl, d, 1.7, 1.95, yf=0.42)
    return dict(placa="CEN_ponto", cam=c, atores=[st], hora="manha")


def _dupla(tl, mt_rosto="sorriso", rf_rosto="sorriso", ym=PT_MT[1], yr=PT_RF[1]):
    """Os dois de perfil no ponto de ônibus: o Matheus vira para +y, o Rafael para -y (frente a frente)."""
    Pc = placa("CEN_ponto"); dl = direcao_tela(Pc, (0, 1, 0))
    sm = ator(tr(MT, Pc, (PT_MT[0], ym, 0.15), "perfil", dl, mt_rosto), tl)
    sr = ator(tr(RF, Pc, (PT_RF[0], yr, 0.15), "perfil", -dl, rf_rosto), tl + 0.9)
    return Pc, sm, sr


def P11(tl, d):   # "…tentou agir normalmente,": o Matheus chega de perfil, desacelera e ergue a mão num "oi" (sem tocar)
    Pc, sm, sr = _dupla(tl, "sorriso", "sorriso")
    TS = 0.8; y0 = PT_MT[1] - AE.vel(MT, "caminhada") * 0.85 * TS
    if tl < TS:
        trj = andando(MT, Pc, (PT_MT[0], y0, 0.15), (0, 1, 0), tl, "sorriso", mult=0.85); sm = ator(trj, tl)
    else:
        sm["fpose"] = lambda s: alcancar(MT, "perfil", s, "d", (0.55, -(MT.altura_H * 0.86)), k=janela(s, TS + 0.1, 1.45, 0.25, 0.25))
    sr["fpose"] = lambda s: pose(RF, "perfil", s, braco_d=-6, antebraco_d=-30, braco_e=-4, antebraco_e=-12)
    c = cam(Pc, lambda s: (PT_MT[0], 0.62 + 0.16 * sv(s / 0.9), 1.15), tl, d, 1.25, 1.35, yf=0.48)   # acompanha a chegada
    return dict(placa="CEN_ponto", cam=c, atores=[sm, sr], hora="manha", foco_ator=0)


def _close_mt(tl, rosto, z0, z1, d, zf=0.86, pos=CL, P=None):
    P = P or MT; Pc = placa("CEN_close")
    st = ator(tr(P, Pc, pos, "frente", 1, rosto), tl)
    c = cam(Pc, (pos[0], pos[1], AE.altura(P) * zf), tl, d, z0, z1, yf=0.42)
    return dict(placa="CEN_close", cam=c, atores=[st], hora="manha"), st, Pc


def P12(tl, d):   # "…mas estava morrendo de curiosidade.": close: sorriso amarelo; o olhar desce para o braço do Rafael e volta
    est, st, Pc = _close_mt(tl, "sorriso", 1.55, 1.85, d)
    st["rosto"] = MT.A.rosto_com_piscada("sorriso" if tl < 0.6 else "curioso", tl)
    if st["rosto"]:
        st["rosto"] = dict(st["rosto"], olhar=(0.35 * janela(tl, 0.7, 1.7), 0.5 * janela(tl, 0.7, 1.7)))
    st["fpose"] = lambda s: pose(MT, "frente", s, braco_d=8, antebraco_d=18, braco_e=-8, antebraco_e=-20, tronco=1.2 * math.sin(s * 5.5))
    return est


# ============================================================ SEQUÊNCIA 3: a pergunta
def _ots(tl, d, P_costas, P_frente, rosto, z0, z1, fala=False, fpose=None):
    Pc = placa("CEN_ots")
    sc = ator(tr(P_costas, Pc, OTS_C, "costas", 1, None), tl, desfoque=10)
    sc["fpose"] = lambda s: pose(P_costas, "costas", s, braco_d=11, antebraco_d=6, braco_e=-11, antebraco_e=-6)
    st = ator(tr(P_frente, Pc, OTS_F, "frente", 1, rosto), tl)
    if fala:
        st["fala"] = True
    if fpose:
        st["fpose"] = fpose
    c = cam(Pc, (-4.95, 5.9, 1.32), tl, d, z0, z1, yf=0.45)
    return dict(placa="CEN_ots", cam=c, atores=[sc, st], hora="manha", foco_ator=1), st


def P13(tl, d):   # "Então perguntou:": por cima do ombro do Rafael: o Matheus respira fundo (ombros sobem e descem)
    est, st = _ots(tl, d, RF, MT, "preocupacao", 1.3, 1.5,
                   fpose=lambda s: pose(MT, "frente", s, tronco=-3 * janela(s, 0.15, 0.9, 0.3, 0.35), cabeca=-4 * janela(s, 0.15, 0.9, 0.3, 0.35),
                                        braco_d=9, antebraco_d=14, braco_e=-9, antebraco_e=-14))
    return est


def P14(tl, d):   # "Rafael, tu está escondendo alguma coisa de mim?": close falando, sobrancelha erguida
    est, st, Pc = _close_mt(tl, "curioso", 1.6, 1.95, d)
    st["fala"] = True
    st["fpose"] = lambda s: gesto_fala(MT, "frente", s, s, 0.55 * sv((s - 0.6) / 0.4), lado="d")
    return est


def P15(tl, d):   # "Rafael ficou confuso e respondeu:": close do Rafael ("curioso"), dá de ombros e ri sem graça
    est, st, Pc = _close_mt(tl, "curioso", 1.55, 1.72, d, P=RF)
    st["rosto"] = RF.A.rosto_com_piscada("curioso" if tl < 1.1 else "sorriso", tl)
    st["fpose"] = lambda s: maos_forma(RF, "frente", s, {"d": (82, 46), "e": (84, 42)}, volta((s - 0.9) / 0.35) * (1 - 0.6 * sv((s - 1.8) / 0.4)),
                                       tronco=-2 * janela(s, 0.9, 1.6))
    return est


def P16(tl, d):   # "Do que tu está falando, cara?": por cima do ombro do Matheus: o Rafael fala com as mãos abertas
    est, st = _ots(tl, d, MT, RF, "curioso", 1.32, 1.52, fala=True, fpose=lambda s: explica(RF, "frente", s, s, 0.9 * sv(s / 0.35), fase=0.7))
    return est


# ============================================================ SEQUÊNCIA 4: o toque diferente
TOQUE_ALVO = (0.9, None)


def _toque_pose(s, k):
    return alcancar(MT, "perfil", s, "e", (0.9, -(MT.altura_H * 0.56)), k=k)


def P17(tl, d):   # "Matheus resolveu tocar novamente no braço dele.": a mão no antebraço do Rafael ("relaxa")
    Pc, sm, sr = _dupla(tl, "preocupacao", "curioso", yr=PT_MT[1] + 0.55)
    sm["fpose"] = lambda s: _toque_pose(s, sv((s - 1.4) / 0.5))
    sr["fpose"] = lambda s: pose(RF, "perfil", s, braco_d=-5, antebraco_d=-28, braco_e=-3, antebraco_e=-10)
    c = cam(Pc, (PT_MT[0], 0.78, 1.15), tl, d, 1.3, 1.62, yf=0.48)
    return dict(placa="CEN_ponto", cam=c, atores=[sm, sr], hora="manha")


def P18(tl, d):   # "Mas dessa vez aconteceu algo…": insert do toque em câmera lenta: o anel abre BRANCO; o relógio acende branco
    Pc, sm, sr = _dupla(tl * 0.5 + 2.9, "preocupacao", "curioso", yr=PT_MT[1] + 0.55)
    sm["pose"] = _toque_pose(2.0, 1.0); sm["sem_vivo"] = True
    sm["relogio"] = sv((tl - 0.4) / 0.3); sm["relogio_branco"] = 1.0
    c = cam(Pc, (PT_MT[0], 0.8, 1.0), tl, d, 2.45, 2.8, yf=0.5)
    sm["fora_de_quadro"] = sr["fora_de_quadro"] = True      # insert das mãos: as cabeças ficam fora por escolha
    est = dict(placa="CEN_ponto", cam=c, atores=[sm, sr], hora="manha")
    k = sv((tl - 0.35) / 0.8)
    fx(est, lambda cv, X: GM.anel_toque(cv, *X.mao(0, "e")[0], X.mao(0, "e")[1] * 1.1, tl, k, cor=0xFFF4FAFF))
    return est


def P19(tl, d):   # "…completamente diferente.": super close do olho (susto); onda de distorção branca; mergulho na pupila
    def ins(t):
        mg = sv((tl - 0.9) / (d - 0.9)) * 0.9 if tl > 0.9 else 0.0
        img = GM.olho_close(tl, abertura=volta(tl / 0.22), susto=True, ciano=0.15, mergulho=mg)
        img = GM.onda(img, 0.8 * janela(tl, 0.1, 0.8, 0.1, 0.4))
        return GM.clarao(img, 0.35 * janela(tl, 0.05, 0.4, 0.05, 0.3))
    return dict(insert=ins, susto=True)


def P20(tl, d):   # "A visão começou normalmente,": a visão azul de sempre: a rua destruída, fumaça, fogo laranja, gente correndo
    Pc = placa("DES_rua"); vt = visao_t(tl)
    it = [(FIG[0], -0.6, 14.0, -1, 1.0, 0.0), (FIG[1], 1.1, 16.0, -1, 0.9, 0.3), (FIG[5], -1.6, 18.5, -1, 0.8, 0.55), (FIG[8], 2.0, 12.0, -1, 1.1, 0.15),
          (FIG[6], 0.4, 20.0, -1, 0.85, 0.7), (FIG[11], -2.3, 22.0, -1, 0.95, 0.4)]
    at = passantes(Pc, vt, it, rosto="preocupacao", tipo="correr")
    c = cam(Pc, (0.1 * math.sin(tl * 1.3), 15.0 - 1.0 * saida(tl / d), 1.3 + 0.05 * math.sin(tl * 1.7)), tl, d, 1.25, 1.15, yf=0.5)
    est = dict(placa="DES_rua", cam=c, atores=at, hora="des", visao="medo")
    _des_fx(est, tl)
    return est


def P21(tl, d):   # "…mostrando a cidade destruída.": plano aberto do alto: o centro em ruínas; ondas de distorção
    Pc = placa("DES_geral"); vt = visao_t(tl + 2.0)
    it = [(FIG[2], -1.0, 16.0, -1, 1.0, 0.0), (FIG[3], 1.5, 19.0, -1, 0.9, 0.3)]
    at = passantes(Pc, vt, it, rosto="preocupacao", tipo="correr")
    c = cam(Pc, (2.0, 26.0, 5.0 + 0.9 * saida(tl / d)), tl, d, 1.28, 1.08, yf=0.5)
    est = dict(placa="DES_geral", cam=c, atores=at, hora="des", visao="medo")
    _des_fx(est, tl + 2.0)
    est["onda_k"] = 0.55 * janela(tl, 0.3, 1.2, 0.25, 0.4)
    return est


# ============================================================ SEQUÊNCIA 5: o silêncio
T_CONGELA = 0.42


def P22(tl, d):   # "Só que, de repente,": dentro da fumaça tudo CONGELA (cinzas, chamas e gente paradas no ar); o som corta
    Pc = placa("DES_meio"); te = min(tl, T_CONGELA); vt = visao_t(te + 3.0)
    at = []
    for P, x, y, sx, fa in ((FIG[4], -0.6, 16.0, 1, 0.0), (FIG[10], 2.4, 18.5, -1, 0.4), (FIG[8], 0.2, 21.0, 1, 0.2)):
        trj = andando(P, Pc, (x, y, 0.15), (sx, 0.2, 0), vt, "preocupacao", tipo="correr", fase0=fa)
        s_ = ator(trj, vt + fa, desfoque=10 if y < 20 else 3); s_["sem_vivo"] = True; at.append(s_)
    c = cam(Pc, (0.6 + 0.5 * te + 0.05 * tl, 22.0, 1.3), tl, d, 1.2, 1.26, yf=0.48)
    est = dict(placa="DES_meio", cam=c, atores=at, hora="des", visao="medo", foco_m=8.0)
    _des_fx(est, tl + 3.0, fumaca=1.3, baixa=False, parado=T_CONGELA + 3.0)
    est["frio"] = 0.6 * sv((tl - T_CONGELA) / 0.4)
    return est


def P23(tl, d):   # "…tudo ficou em silêncio.": close do Matheus dentro da visão, olhando em volta devagar; partículas paradas
    Pc = placa("DES_lado")
    trj = tr(MT, Pc, MT_DES, "frente", 1, "preocupacao")
    trj.faz(tipo="virar", t0=0.85, vistas=["frente", "tres_quartos"], passo=0.24, direcao=direcao_tela(Pc, (1, 0.4, 0)))
    st = ator(trj, tl)
    if st["rosto"]:
        st["rosto"] = dict(st["rosto"], olhar=(-0.5 * janela(tl, 0.05, 0.7, 0.3, 0.3) + 0.6 * sv((tl - 0.6) / 0.4), 0.0))
    c = cam(Pc, (MT_DES[0], MT_DES[1], 1.5), tl, d, 1.65, 1.82, yf=0.5)
    est = dict(placa="DES_lado", cam=c, atores=[st], hora="des", visao="medo")
    _des_fx(est, 3.5, parado=3.5)
    est["frio"] = 0.6
    return est


def P24(tl, d):   # "A fumaça desapareceu.": a fumaça recua e se desfaz, como um vídeo ao contrário; o céu clareia; tilt para cima
    Pc = placa("DES_rua"); k = sv((tl - 0.15) / (d - 0.35))
    c = cam(Pc, (0.0, 16.0, 1.3 + 1.3 * suave(tl / d)), tl, d, 1.2, 1.12, yf=0.5)
    est = dict(placa="DES_rua", cam=c, atores=[], hora="des", visao="medo", prof_objs=30.0)
    tr_ = max(0.0, 3.5 - 2.2 * k)                         # o tempo da fumaça andando para trás

    def fogo(img, z):
        fl = img.astype(np.float32) / 255.0; lum = fl.max(axis=2); q = fl[..., 0] - fl[..., 2]
        m = ((lum > 0.6) & (q > 0.07) & (z > 9.0) & (z < 3e3)).astype(np.float32)
        return G2.fogo_janelas(img, m, tr_, 0.8 * (1 - k))
    est["pos_img"] = [fogo]
    fx(est, lambda cv, X: G2.fumaca_tela(cv, tr_, 0.85 * (1 - k), baixa=True))
    fx(est, lambda cv, X: G2.cinzas(cv, 3.5, 1.0 - k, parado=3.5))
    est["frio"] = 0.6 * (1 - k)
    est["exp_extra"] = 0.5 * k
    return est


def _vaz_rua(tl, d):
    Pc = placa("VAZ_rua")
    c = cam(Pc, (0.0, 16.0, 2.6 + 0.2 * sv(tl / d)), tl, d, 1.12, 1.18, yf=0.5)
    return dict(placa="VAZ_rua", cam=c, atores=[], hora="vazio")


def P25(tl, d):   # "Os prédios voltaram ao normal.": fusão do destruído para o inteiro, na mesma câmera; a cor vai do azul ao branco
    Pc = placa("DES_rua")
    c = cam(Pc, (0.0, 16.0, 2.6 + 0.2 * sv(tl / d)), tl, d, 1.12, 1.18, yf=0.5)
    a = dict(placa="DES_rua", cam=c, atores=[], hora="des", exp_extra=0.5)
    k = sv((tl - 0.15) / (d - 0.45))
    a["recompor"] = (_vaz_rua(tl, d), k)
    a["visao_trans"] = k
    return a


def _velho_andando(Pc, tl, y0=19.75, mult=0.42, rosto="exausto"):
    return andando(MV, Pc, (MV_V[0], y0, 0.15), (0, -1, 0), tl, rosto=rosto, mult=mult)


def _cabeca_sombra(st, k=0.85):
    """Cópia do ator em silhueta recortada no pescoço: o rosto fica na sombra, o corpo e a camiseta à vista."""
    p = V(st["pos"], float); alt = AE.altura(st["P"])
    return dict(st, silhueta=True, silhueta_cor=0xFF2A2D35, alfa=k, clip_mundo=(p[0], p[1], p[2] + alt * 0.8), sem_sombra_proj=True)


def P26(tl, d):   # "E uma pessoa apareceu caminhando no meio da rua.": alguém caminha devagar de perfil; o rosto na sombra
    Pc = placa("VAZ_lado")
    trj = _velho_andando(Pc, tl)
    st = ator(trj, tl)
    ss = _cabeca_sombra(st)
    c = cam(Pc, lambda s: V(trj.estado(s)["pos"], float) + [0.0, -0.4, 0.95], tl, d, 1.45, 1.55, yf=0.5)
    return dict(placa="VAZ_lado", cam=c, atores=[st, ss], hora="vazio", visao="branca", foco_ator=0)


def P27(tl, d):   # "Matheus ficou paralisado.": o jovem de frente, imóvel, olhos arregalados (susto); a figura chegando, desfocada
    Pc = placa("VAZ_rev")
    st = ator(tr(MT, Pc, MT_V, "frente", 1, "medo"), tl)
    st["fpose"] = lambda s: pose(MT, "frente", s, braco_d=6, antebraco_d=8, braco_e=-6, antebraco_e=-8, tronco=0.6 * math.sin(s * 9))
    trj = andando(MV, Pc, (-0.6, 21.9, 0.15), (0, -1, 0), tl, "exausto", mult=0.42)
    sv_ = ator(trj, tl, desfoque=12)
    z = 1.7 + 0.5 * sv(tl / d)
    c = cam(Pc, (MT_V[0], MT_V[1], MT_V[2] + AE.altura(MT) * 0.86), tl, d, z, z, yf=0.42)
    return dict(placa="VAZ_rev", cam=c, atores=[sv_, st], hora="vazio", visao="branca", foco_ator=1, susto=True)


# ============================================================ SEQUÊNCIA 6: "Era ele mesmo!"
def _velho_ots(tl, rosto, z0, z1, d, zf=0.86, jovem=False, olhar=None, fpose=None, alvo_z=None):
    Pc = placa("VAZ_ots")
    st = ator(tr(MV, Pc, MV_V, "frente", 1, rosto), tl)
    if olhar is not None and st["rosto"]:
        st["rosto"] = dict(st["rosto"], olhar=olhar)
    st["fpose"] = fpose or (lambda s: pose(MV, "frente", s, braco_d=7, antebraco_d=10, braco_e=-8, antebraco_e=-28, tronco=2.0))
    at = [st]
    if jovem:
        sj = ator(tr(MT, Pc, (0.75, 17.3, 0.15), "costas", 1, None), tl, desfoque=11)
        sj["fpose"] = lambda s: pose(MT, "costas", s, braco_d=9, antebraco_d=5, braco_e=-9, antebraco_e=-5)
        at.insert(0, sj)
    az = alvo_z if alvo_z is not None else AE.altura(MV) * (zf + 0.04)
    c = cam(Pc, (MV_V[0], MV_V[1], MV_V[2] + az) if not callable(az) else (lambda s: (MV_V[0], MV_V[1], MV_V[2] + az(s))), tl, d, z0, z1, yf=0.42)
    return dict(placa="VAZ_ots", cam=c, atores=at, hora="vazio", visao="branca", foco_ator=len(at) - 1), st, Pc


def P28(tl, d):   # "Era ele mesmo!": a figura ergue o rosto para a luz: o Matheus do futuro; crash-zoom (entra rasgando como vidro)
    k = sv((tl - 0.2) / 0.45)
    est, st, Pc = _velho_ots(tl, "exausto", 1.0, 1.0, d,
                             fpose=lambda s: pose(MV, "frente", s, cabeca=14 * (1 - sv((s - 0.2) / 0.45)), braco_d=7, antebraco_d=10, braco_e=-8, antebraco_e=-28))
    ss = _cabeca_sombra(st, 0.85 * (1 - k)); est["atores"].append(ss)
    z = 2.3 + 1.0 * volta(tl / 0.3) + 0.3 * sv(tl / d)
    est["cam"] = cam(Pc, (MV_V[0], MV_V[1], MV_V[2] + AE.altura(MV) * 0.88), tl, d, z, z, yf=0.42)
    est["susto"] = True; est["foco_ator"] = 0
    return est


def P29(tl, d):   # "Mas não era o Matheus de agora.": tela dividida por uma linha de vidro: o jovem de um lado, o velho do outro
    def ins(t):
        a = foto("P36", 0.5 + 0.4 * tl, cru=True); b = foto("P31", 0.4 + 0.4 * tl, cru=True)
        z = 1.0 + 0.06 * sv(tl / d)
        if z > 1.001:
            a = cv2.resize(a, None, fx=z, fy=z)[int(OH * (z - 1) / 2):int(OH * (z - 1) / 2) + OH, int(OW * (z - 1) / 2):int(OW * (z - 1) / 2) + OW]
            b = cv2.resize(b, None, fx=z, fy=z)[int(OH * (z - 1) / 2):int(OH * (z - 1) / 2) + OH, int(OW * (z - 1) / 2):int(OW * (z - 1) / 2) + OW]
        return G3.visao_branca(GM.split_lr(a, b, sv(tl / 0.35), t), t, 1.0)
    return dict(insert=ins)


def P30(tl, d):   # "Era uma versão muito mais velha,": tilt descendo pelo velho: grisalho, rugas, barba e o relógio rachado
    est, st, Pc = _velho_ots(tl, "exausto", 2.4, 2.55, d, alvo_z=lambda s: AE.altura(MV) * (0.9 - 0.3 * suave(min(1.0, s / d))),
                             fpose=lambda s: maos_forma(MV, "frente", s, {"e": (80, -62)}, sv((s - 0.5) / 0.6), mao="relaxada", palma=False,
                                                        braco_d=7, antebraco_d=10, tronco=2.0))
    return est


def P31(tl, d):   # "…com o rosto cansado…": close ("exausto"): olheira e olhar pesado
    est, st, Pc = _velho_ots(tl, "exausto", 3.0, 3.35, d)
    return est


def P32(tl, d):   # "…e uma expressão de quem tinha perdido tudo.": mais perto ("perdeu tudo"), olhos marejados (×4,6)
    est, st, Pc = _velho_ots(tl, "perdeu_tudo", 3.4, 4.6, d, zf=0.88)
    e = dict(st["rosto"] or {}); e["lagrima"] = 0.35 * sv((tl - 0.6) / 1.0); st["rosto"] = e
    return est


# ============================================================ SEQUÊNCIA 7: a conversa
def P33(tl, d):   # "O homem olhou diretamente para ele": ergue os olhos direto para a câmera (ponto de vista do jovem)
    est, st, Pc = _velho_ots(tl, "perdeu_tudo", 2.7, 3.05, d, olhar=(0.0, 0.3 * (1 - sv((tl - 0.6) / 0.5))))
    return est


def P34(tl, d):   # "…e disse:": por cima do ombro do jovem: o velho a alguns metros, na rua vazia
    est, st, Pc = _velho_ots(tl, "perdeu_tudo", 1.35, 1.5, d, jovem=True, zf=0.7)
    return est


def P35(tl, d):   # "Finalmente tu conseguiu me encontrar...": close do velho falando; no fim, um meio sorriso triste
    est, st, Pc = _velho_ots(tl, "perdeu_tudo", 2.9, 3.3, d)
    st["fala"] = True
    if tl > d - 0.75:
        st["rosto"] = dict(st["rosto"] or {}, sorriso=0.25 * sv((tl - d + 0.75) / 0.4))
    return est


def _jovem_rev(tl, rosto, z0, z1, d, zf=0.82, fpose=None):
    Pc = placa("VAZ_rev")
    st = ator(tr(MT, Pc, MT_V, "frente", 1, rosto), tl)
    st["fpose"] = fpose or (lambda s: pose(MT, "frente", s, braco_d=6, antebraco_d=8, braco_e=-6, antebraco_e=-8))
    sv_ = ator(tr(MV, Pc, (-0.5, 21.2, 0.15), "costas", 1, None), tl, desfoque=12)
    sv_["fpose"] = lambda s: pose(MV, "costas", s, braco_d=8, antebraco_d=5, braco_e=-8, antebraco_e=-5)
    c = cam(Pc, (MT_V[0], MT_V[1], MT_V[2] + AE.altura(MT) * (zf + 0.04)), tl, d, z0, z1, yf=0.42)
    return dict(placa="VAZ_rev", cam=c, atores=[sv_, st], hora="vazio", visao="branca", foco_ator=1), st, Pc


def P36(tl, d):   # "Matheus tentou falar,": close do jovem: a boca abre e não sai som
    est, st, Pc = _jovem_rev(tl, "preocupacao", 2.5, 2.7, d)
    boca_muda(st, tl, d)
    return est


def _contorno(st, tl, k):
    """O contorno branco que prende o jovem: quatro cópias em silhueta branca, desfocadas, um pouco deslocadas e desenhadas ATRÁS
    dele (prof_extra), tremendo: aparece só a borda branca em volta do corpo."""
    if k <= 0:
        return []
    p = V(st["pos"], float); out = []
    for i, (dx, dy) in enumerate(((0.06, 0.06), (-0.06, -0.06), (0.06, -0.06), (-0.06, 0.06))):
        j = 0.01 * math.sin(tl * 47 + i * 1.7) + 0.008 * math.sin(tl * 31 + i)
        out.append(dict(st, silhueta=True, silhueta_cor=0xFFBFEFFF, alfa=0.95 * k, desfoque=3, pos=p + [dx + j, dy - j, 0.0],
                        prof_extra=0.4, sem_sombra_proj=True, sem_vivo=True))
    return out

def P37(tl, d):   # "…mas não conseguia se mexer.": os braços tentam subir e travam; um contorno branco treme em volta e o prende
    # duas tentativas lentas de erguer os braços, que travam e voltam (sem vibração: regra do tremor)
    tenta = lambda s: 0.45 * janela(s, 0.2, 0.75, 0.25, 0.2) + 0.55 * janela(s, 0.95, 1.6, 0.25, 0.25)
    est, st, Pc = _jovem_rev(tl, "medo", 1.55, 1.72, d, zf=0.62,
                             fpose=lambda s: maos_forma(MT, "frente", s, {"d": (70, 30), "e": (72, 26)}, tenta(s), tronco=1.5 * tenta(s)))
    est["atores"][1:1] = _contorno(st, tl, sv(tl / 0.3))
    est["susto"] = True; est["foco_ator"] = len(est["atores"]) - 1
    return est


def _medio(tl, d, yv=19.85, ym=18.9, rosto_v="perdeu_tudo", rosto_m="preocupacao"):
    Pc = placa("VAZ_medio"); dl = direcao_tela(Pc, (0, 1, 0))
    sm = ator(tr(MT, Pc, (0.1, ym, 0.15), "perfil", dl, rosto_m), tl)
    sv_ = ator(tr(MV, Pc, (-0.05, yv, 0.15), "perfil", -dl, rosto_v), tl + 0.6)
    return Pc, sm, sv_, dl


def P38(tl, d):   # "Então seu eu do futuro continuou:": os dois de perfil, frente a frente; o velho dá dois passos lentos
    Pc, sm, sv_, dl = _medio(tl, d)
    TS = 1.45
    trj = andando(MV, Pc, (-0.05, 20.3, 0.15), (0, -1, 0), min(tl, TS), "perdeu_tudo", mult=0.4)
    if tl < TS:
        sv_ = ator(trj, tl)
    else:
        y_ = trj.estado(TS)["pos"][1]; sv_ = ator(tr(MV, Pc, (-0.05, y_, 0.15), "perfil", -dl, "perdeu_tudo"), tl)
    sm["fpose"] = lambda s: pose(MT, "perfil", s, braco_d=-4, antebraco_d=-10, braco_e=-3, antebraco_e=-8)
    c = cam(Pc, (0.0, 19.38, 1.15), tl, d, 0.92, 0.98, yf=0.48)
    return dict(placa="VAZ_medio", cam=c, atores=[sm, sv_], hora="vazio", visao="branca", foco_ator=1)


def P39(tl, d):   # "Escuta com atenção.": close do velho, o indicador erguido (mão do próprio lado, sem tapar o rosto)
    est, st, Pc = _velho_ots(tl, "perdeu_tudo", 1.7, 1.9, d, zf=0.8,
                             fpose=lambda s: maos_forma(MV, "frente", s, {"d": (66, 16)}, volta((s - 0.1) / 0.35), mao="apontar", palma=False))
    st["fala"] = True
    return est


_TOQ = {}


def _lembranca_toques(t):
    """A lupa da fala "parar de tentar mudar o futuro": os toques do EP2, em flashes ciano que se apagam um a um."""
    key = int(t * 15)
    if key in _TOQ:
        return _TOQ[key]
    i = 0 if t < 1.1 else 1; t0 = 0.0 if i == 0 else 1.1
    img = foto("X_toque1" if i == 0 else "X_toque2", 0.8, cru=True)
    k = 1 - sv((t - t0 - 0.55) / 0.45)
    img = GM.clarao(img, 0.55 * janela(t - t0, 0.0, 0.18, 0.02, 0.12), (150, 245, 255))
    img = (img.astype(np.float32) * (0.25 + 0.75 * k)).astype(np.uint8)
    _TOQ.clear(); _TOQ[key] = img
    return img


def P40(tl, d):   # "Tu precisa parar de tentar mudar o futuro.": lupa com os toques do EP2, que se apagam um a um; volta ao velho
    est, st, Pc = _velho_ots(tl, "perdeu_tudo", 2.5, 2.8, d)
    st["fala"] = True
    est["lupa_img"] = (sv((tl - 0.15) / 0.25) * (1 - sv((tl - d + 0.4) / 0.3)), _lembranca_toques, (OW * 0.3, OH * 0.29), "azul")
    return est


def P41(tl, d):   # "Cada vez que usa esse poder,": insert: o relógio do jovem acende ciano; atrás, uma rachadura corre pelo ar
    def ins(t):
        fundo = np.zeros((OH, OW, 3), np.uint8); fundo[:] = (222, 230, 238)
        g = np.linspace(0.0, 1.0, OH, dtype=np.float32)[:, None, None]; fundo = (fundo * (0.92 - 0.2 * g)).astype(np.uint8)
        img = G3.relogio_close(tl, k_aceso=sv((tl - 0.2) / 0.4), branco=0.0, zoom=0.95 + 0.12 * saida(tl / d), fundo=fundo)
        s, cv = GM._surf(img)
        GX.rachaduras(cv, OW * 0.74, OH * 0.22, OH * 0.42, sv((tl - 0.6) / 1.1), semente=6, luz=0xFF9FEFFF)
        return G3.visao_branca(GF.snap(s), t, 1.0)
    return dict(insert=ins, relogio_fx=1)


def P42(tl, d):   # "…fica mais perto de provocar…": os dominós (EP2): a fileira ciano empurra a vermelha, que corre até o fim
    return dict(insert=lambda t: G2.dominos(tl, cam_x=0.4 + 7.0 * suave(tl / d), zoom=1.2 - 0.3 * sv((tl - d * 0.5) / (d * 0.5)), segura=0.0,
                                            queda_vermelha=sv((tl - 0.2) / (d - 0.3)), dedo=0.0))


def P43(tl, d):   # "…a tragédia que tanto quer evitar.": super close dos olhos do velho com o reflexo da explosão
    return dict(insert=lambda t: G3.visao_branca(G3.olho_velho(tl, reflexo=foto("X_exp", 0.6), mergulho=0.12 * sv(tl / d)), t, 0.8))


def P44(tl, d):   # "Matheus perguntou desesperado:": o contorno estoura; o jovem consegue se mexer: um passo à frente, mãos abertas
    Pc, sm, sv_, dl = _medio(tl, d, yv=19.75, rosto_m="preocupacao")
    sm["pos"] = V(sm["pos"]) + [0, 0.22 * sv((tl - 0.3) / 0.45), 0]
    sm["fpose"] = lambda s: maos_calma(MT, "perfil", s, 0.85 * sv((s - 0.35) / 0.4), s)
    ct = _contorno(sm, tl, 1 - sv(tl / 0.25))
    at = [sm, sv_] + ct
    c = cam(Pc, (0.0, 19.35, 1.15), tl, d, 0.95, 1.02, yf=0.48)
    est = dict(placa="VAZ_medio", cam=c, atores=at, hora="vazio", visao="branca", foco_ator=0)

    def estouro(cv, X):
        k = cl(tl / 0.45)
        if k >= 1:
            return
        x, y, u = X.cabeca(0, 0, 2.2)
        g = GF.borda(0xFFFFFFFF, 18 * (1 - k), 0.9 * (1 - k)); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 8))
        cv.drawOval(skia.Rect.MakeXYWH(x - u * (1.5 + 3 * k), y - u * (3 + 4 * k), u * (3 + 6 * k), u * (6 + 8 * k)), g)
    fx(est, estouro)
    return est


def P45(tl, d):   # "Mas como eu posso impedir isso?": close do jovem, boca mexendo, lágrima (×4)
    est, st, Pc = _jovem_rev(tl, "preocupacao", 2.6, 4.0, d, zf=0.85)
    st["fala"] = True
    e = dict(st["rosto"] or {}); e["lagrima"] = 0.5 + 0.4 * sv(tl / 1.2); st["rosto"] = e
    return est


def P46(tl, d):   # "O homem se aproximou e respondeu:": de perfil: o velho anda até ele e põe a mão no ombro dele
    Pc, sm, sv_, dl = _medio(tl, d)
    ym = 18.9; TS = 1.3
    trj = andando(MV, Pc, (-0.05, 19.85, 0.15), (0, -1, 0), min(tl, TS), "perdeu_tudo", mult=0.6)
    yv = trj.estado(min(tl, TS))["pos"][1]
    pm = pose(MT, "perfil", tl, braco_d=-4, antebraco_d=-10, braco_e=-3, antebraco_e=-8)
    sm["pose"] = pm; sm["sem_vivo"] = True

    def _v(s):
        s = max(0.0, s)
        yv_ = trj.estado(min(s, TS))["pos"][1]
        if s < TS:
            return trj.estado(s)["pose"], yv_
        pv = pose(MV, "perfil", s, tronco=4); w = trj.estado(TS)["pose"]; kk = sv((s - TS) / 0.4)
        for k_ in ("braco_d", "braco_e", "antebraco_d", "antebraco_e"):     # os braços saem do balanço do passo sem salto
            pv[k_] = w.get(k_, 0.0) + (pv.get(k_, 0.0) - w.get(k_, 0.0)) * kk
        return _segura(MV, pv, yv_, "d", _ponto_de(MT, pm, ym, ("ombro", "d"), frente=1), k=sv((s - TS) / 0.45), mao="aberta", frente=-1), yv_
    pv, yv = _v(tl)
    _suaviza_bracos(pv, [_v(tl + dt)[0] for dt in (-0.15, -0.1, -0.05, 0.05, 0.1, 0.15)])   # também na passagem do passo para a mão no ombro
    if tl >= TS:
        sv_ = ator(tr(MV, Pc, (-0.05, yv, 0.15), "perfil", -dl, "perdeu_tudo"), tl)
    else:
        sv_ = ator(trj, tl)
    sv_["pose"] = dict(sv_.get("pose") or {}, **{k: pv[k] for k in ("braco_d", "braco_e", "antebraco_d", "antebraco_e") if k in pv}) if tl < TS else pv
    sv_["sem_vivo"] = True
    sv_["fala"] = tl > 1.6
    c = cam(Pc, (0.0, ym + 0.3, 1.2), tl, d, 1.0, 1.15, yf=0.47)
    return dict(placa="VAZ_medio", cam=c, atores=[sm, sv_], hora="vazio", visao="branca", foco_ator=1)


def P47(tl, d):   # "Existe apenas uma maneira...": close do velho, voz baixa, olhar firme
    est, st, Pc = _velho_ots(tl, "perdeu_tudo", 3.0, 3.4, d, olhar=(0.0, 0.0))
    st["fala"] = True
    return est


def P48(tl, d):   # "…tu precisa descobrir quem te deu esse poder.": as mãos: a do jovem com brilho ciano fraco, a do velho por cima
    def ins(t):
        img = G3.maos_relogios(tl, k_jovem=0.25 + 0.15 * math.sin(tl * 2.2), k_velho=sv((tl - 0.3) / 0.8))
        z = 1.0 + 0.08 * sv(tl / d)
        img = cv2.resize(img, None, fx=z, fy=z)
        y0 = (img.shape[0] - OH) // 2; x0 = (img.shape[1] - OW) // 2; img = img[y0:y0 + OH, x0:x0 + OW]
        return G3.visao_branca(img, t, 1.0)
    return dict(insert=ins)


# ============================================================ SEQUÊNCIA 8: a volta
def P49(tl, d):   # "Antes que pudesse explicar,": o velho abre a boca para continuar e o rosto começa a rachar
    est, st, Pc = _velho_ots(tl, "perdeu_tudo", 3.1, 3.35, d)
    boca_muda(st, tl, d, 0.25)
    est["estilhaca"] = (0.24 * sv((tl - 0.35) / (d - 0.4)), (OW * 0.5, OH * 0.5))
    return est


def P50(tl, d):   # "…a visão começou a desaparecer.": a rua vazia racha como vidro e se desfaz no branco; o jovem estica a mão
    Pc, sm, sv_, dl = _medio(tl, d, yv=19.6)
    sm["fpose"] = lambda s: alcancar(MT, "perfil", s, "d", (1.4, -(MT.altura_H * 0.68)), k=sv((s - 0.2) / 0.5))
    sm["rosto"] = MT.A.rosto_com_piscada("preocupacao", tl)
    c = cam(Pc, (0.0, 19.25, 1.2), tl, d, 1.1, 0.92, yf=0.47)
    est = dict(placa="VAZ_medio", cam=c, atores=[sm, sv_], hora="vazio", visao="branca", foco_ator=0)
    est["estilhaca"] = (0.2 + 0.8 * sv((tl - 0.35) / (d - 0.5)), (OW * 0.5, OH * 0.42))
    return est


def P51(tl, d):   # "Matheus voltou à realidade": clarão de saída; no centro, de manhã, ele solta o braço do Rafael e recua
    Pc, sm, sr = _dupla(tl, "preocupacao", "curioso", yr=PT_MT[1] + 0.55)
    k = volta((tl - 0.2) / 0.3)
    sm["pose"] = _toque_pose(tl, 1.0 - k if tl > 0.2 else 1.0)
    sm["pos"] = V(sm["pos"]) + [0, -0.24 * sv((tl - 0.25) / 0.35), 0]
    sm["pose"]["tronco"] = -7 * sv((tl - 0.2) / 0.3)
    sr["fpose"] = lambda s: pose(RF, "perfil", s, braco_d=-5, antebraco_d=-28, braco_e=-3, antebraco_e=-10)
    c = cam(Pc, (PT_MT[0], 0.68, 1.15), tl, d, 1.0, 1.08, yf=0.48)
    return dict(placa="CEN_ponto", cam=c, atores=[sm, sr], hora="manha", clarao=(0.0, 0.06), clarao_saida=0.32)


def P52(tl, d):   # "…completamente assustado.": close: ofegante, suor (susto); tremida leve
    est, st, Pc = _close_mt(tl, "medo", 1.85, 2.05, d)
    e = dict(st["rosto"] or {}); e.update(suor=sv(tl / 0.4)); st["rosto"] = e
    st["fpose"] = lambda s: pose(MT, "frente", s, tronco=2.0 * math.sin(s * 8), braco_d=8, antebraco_d=12, braco_e=-8, antebraco_e=-12)
    est["tremida"] = (0.0, 0.6); est["tremida_forca"] = 0.45; est["susto"] = True
    return est


def _mao_e_rafael(tl, d, foco_rf):
    """O Matheus olhando a mão tremendo, de frente; o Rafael ao fundo, parado, olhando fixo. foco_rf 0→1 passa o foco."""
    Pc = placa("CEN_ots")
    sm = ator(tr(MT, Pc, OTS_F, "frente", 1, "preocupacao"), tl, desfoque=8 * foco_rf)
    sm["fpose"] = lambda s: (lambda p: (p.update({"mao_e": p.get("mao_e", 0) + 3 * math.sin(s * 21)}), p)[1])((lambda k: maos_forma(MT, "frente", s, {"e": (80, -62)}, k, mao="relaxada", palma=False, cabeca=10 * k))(sv((s - 0.1) / 0.45)))
    sr = ator(tr(RF, Pc, (-5.3, 8.7, 0.15), "frente", 1, "neutro"), tl, desfoque=9 * (1 - foco_rf))
    sr["fpose"] = lambda s: pose(RF, "frente", s, braco_d=6, antebraco_d=8, braco_e=-6, antebraco_e=-8)
    if sr["rosto"]:
        sr["rosto"] = dict(sr["rosto"], olhar=(0.15, 0.0))
    return Pc, sm, sr


def P53(tl, d):   # "Mas havia um detalhe…": respiro: ele olha a própria mão tremendo; Rafael desfocado ao fundo; arco lento
    Pc, sm, sr = _mao_e_rafael(tl, d, 0.0)
    c = cam(Pc, lambda s: (-4.95 + 0.25 * suave(min(1.0, s / d)), 6.6, 1.25), tl, d, 1.3, 1.42, yf=0.45)
    return dict(placa="CEN_ots", cam=c, atores=[sr, sm], hora="manha", foco_ator=1)


def P54(tl, d):   # "Rafael estava olhando para ele": o foco passa do Matheus para o Rafael ao fundo, que olha fixo
    k = sv((tl - 0.25) / 0.7)
    Pc, sm, sr = _mao_e_rafael(tl + 3.1, d, k)
    c = cam(Pc, lambda s: (-4.7 - 0.3 * suave(min(1.0, s / d)), 7.2, 1.3), tl, d, 1.42, 1.62, yf=0.45)
    return dict(placa="CEN_ots", cam=c, atores=[sr, sm], hora="manha", foco_ator=0 if k > 0.5 else 1)


def P55(tl, d):   # "…com um sorriso estranho.": close do Rafael ("sorriso estranho"); uma nuvem passa e metade do rosto escurece
    est, st, Pc = _close_mt(tl, "sorriso_estranho", 1.7, 1.95, d, P=RF)
    st["fpose"] = lambda s: pose(RF, "frente", s, braco_d=6, antebraco_d=10, braco_e=-6, antebraco_e=-10, cabeca=-2)

    def nuvem(cv, X):
        k = sv((tl - 0.3) / 0.6); x, y, u = X.cabeca(0)
        if k <= 0:
            return
        g = skia.GradientShader.MakeLinear([(x - u * 0.2, 0), (x + u * 0.9, 0)], [skia.Color4f(0.05, 0.06, 0.12, 0.0), skia.Color4f(0.05, 0.06, 0.12, 0.5 * k)])
        p = skia.Paint(Shader=g); p.setBlendMode(skia.BlendMode.kMultiply)
        cv.drawRect(skia.Rect.MakeXYWH(x - u * 3, 0, OW, OH), p)
    fx(est, nuvem)
    return est


def P56(tl, d):   # "E então disse:": o Matheus vira devagar para ele (olha antes de mover)
    Pc = placa("CEN_medio"); pos = (-5.05, 6.6, 0.15)
    trj = tr(MT, Pc, pos, "perfil", -1, "preocupacao")
    trj.faz(tipo="virar", t0=0.55, vistas=["perfil", "tres_quartos"], passo=0.3, direcao=-1)
    st = ator(trj, tl)
    if st["rosto"]:
        st["rosto"] = dict(st["rosto"], olhar=(-0.6 * sv((tl - 0.1) / 0.35), 0.0))
    c = cam(Pc, (pos[0], pos[1], 1.4), tl, d, 1.9, 2.05, yf=0.45)
    return dict(placa="CEN_medio", cam=c, atores=[st], hora="manha")


def P57(tl, d):   # "Tu finalmente encontrou ele, né?": close do Rafael falando com o mesmo sorriso
    est, st, Pc = _close_mt(tl, "sorriso_estranho", 1.85, 2.2, d, P=RF)
    st["fala"] = True
    st["fpose"] = lambda s: pose(RF, "frente", s, braco_d=6, antebraco_d=10, braco_e=-6, antebraco_e=-10, cabeca=-3 + 2 * sv(s / 1.5))
    est["exp_extra"] = -0.12
    return est


def P58(tl, d):   # "Matheus ficou sem entender.": close: "curioso" passando a "preocupação"; recua o rosto; pull-out curto
    est, st, Pc = _close_mt(tl, "curioso", 2.0, 1.75, d)
    st["rosto"] = MT.A.rosto_com_piscada("curioso" if tl < 0.9 else "preocupacao", tl)
    st["fpose"] = lambda s: recuar(MT, "frente", s, 0.3 * sv((s - 0.5) / 0.4))
    return est


# ============================================================ SEQUÊNCIA 10: as perguntas e o gancho
def P59(tl, d):   # "Como Rafael sabia daquela visão?": lupa branca: o rosto do Matheus do futuro por cima do rosto do Rafael
    Pc = placa("CEN_medio"); pos = (-5.05, 6.6, 0.15)
    st = ator(tr(RF, Pc, pos, "tres_quartos", 1, "sorriso_estranho"), tl * 0.6)
    st["fpose"] = lambda s: pose(RF, "tres_quartos", s * 0.6, braco_d=10, antebraco_d=20, braco_e=-10, antebraco_e=-25)
    c = cam(Pc, (pos[0], pos[1], 1.4), tl, d, 2.05, 2.3, yf=0.47)
    est = dict(placa="CEN_medio", cam=c, atores=[st], hora="manha")
    est["lupa"] = (sv((tl - 0.15) / 0.3) * (1 - sv((tl - d + 0.35) / 0.3)), "P32", 1.4, "cabeca0", "branca")
    return est


def P60(tl, d):   # "E como poderia conhecer alguém que só existia no futuro?": os dois relógios em cacos de vidro; pull-out lento
    def ins(t):
        img = G3.dois_relogios(tl, k=sv(tl / 0.6), k_aceso=0.8 + 0.2 * math.sin(tl * 3))
        z = 1.12 - 0.12 * saida(tl / d)
        img = cv2.resize(img, None, fx=z, fy=z); y0 = (img.shape[0] - OH) // 2; x0 = (img.shape[1] - OW) // 2
        return img[y0:y0 + OH, x0:x0 + OW]
    return dict(insert=ins)


def P61(tl, d):   # "Naquele momento, Matheus percebeu": close: a ficha cai ("preocupação")
    est, st, Pc = _close_mt(tl, "preocupacao", 1.8, 2.5, d, zf=0.87)
    st["rosto"] = MT.A.rosto_com_piscada("pensativo" if tl < 0.8 else "preocupacao", tl)
    return est


def P62(tl, d):   # "…que seu melhor amigo escondia": o Rafael vai embora de perfil e, no fim, olha de canto por cima do ombro
    Pc = placa("CEN_calcada"); TS = 0.95
    trj = andando(RF, Pc, (CAL_X - 0.1, 8.05, 0.15), (0, 1, 0), min(tl, TS), "sorriso_estranho", mult=0.75)
    if tl < TS:
        st = ator(trj, tl)
    else:
        y_ = trj.estado(TS)["pos"][1]
        t2 = tr(RF, Pc, (CAL_X - 0.1, y_, 0.15), "perfil", direcao_tela(Pc, (0, 1, 0)), "sorriso_estranho")
        t2.faz(tipo="virar", t0=TS + 0.05, vistas=["perfil", "tres_quartos"], passo=0.2, direcao=-direcao_tela(Pc, (0, 1, 0)))
        st = ator(t2, tl)
    c = cam(Pc, (CAL_X, 8.45, 1.25), tl, d, 1.45, 1.55, yf=0.47)
    return dict(placa="CEN_calcada", cam=c, atores=[st], hora="manha")


def P63(tl, d):   # "…um segredo muito maior do que imaginava.": plano aberto: o Matheus parado; a sombra do Rafael na parede, enorme
    Pc = placa("CEN_calcada")
    st = ator(tr(MT, Pc, (CAL_X, 8.0, 0.15), "perfil", 1, "preocupacao"), tl)
    st["fpose"] = lambda s: pose(MT, "perfil", s, cabeca=-4, braco_d=-4, braco_e=-4)
    sr = ator(andando(RF, Pc, (CAL_X - 0.1, 9.0, 0.15), (0, 1, 0), tl + 1.0, "sorriso_estranho", mult=0.55), tl + 1.0)
    sr["fora_de_quadro"] = True            # ele sai de quadro indo embora; fica a sombra enorme na parede
    c = cam(Pc, lambda s: (CAL_X, 8.6 + 0.3 * sv(s / d), 1.3), tl, d, 1.55, 1.05, yf=0.47, curva=suave)
    est = dict(placa="CEN_calcada", cam=c, atores=[st, sr], hora="manha", foco_ator=0)

    def sombra(cv, X):           # a sombra do Rafael na parede das lojas, muito maior do que ele (luz baixa da manhã)
        p = V(sr["pos"], float); x, y = X.tela((-6.55, p[1] - 0.6, 0.15)); _, yt = X.tela((-6.55, p[1] - 0.6, 0.15 + AE.altura(RF) * 2.0))
        sh = dict(sr, silhueta=True, silhueta_cor=0xFF1A1C24, alfa=0.42 * sv((tl - 0.15) / 0.6), desfoque=5, sem_sombra_proj=True)
        desenhar_ator(cv, sh, x, y, y - yt, tl)
    obj(est, sombra)
    return est


def P64(tl, d):   # "Mas será que Rafael também sabia de onde vinha aquele poder?": o relógio piscando; no vidro, o Rafael sorrindo
    def ins(t):
        k = 0.55 + 0.45 * (1.0 if (tl * 1.2) % 1.0 < 0.55 else 0.0)
        return G3.relogio_close(tl, k_aceso=k, branco=0.0, zoom=1.0 + 0.3 * saida(tl / d), reflexo=foto("P57", 1.2, cru=True), reflexo_a=0.5 * sv((tl - 0.6) / 0.8), noite=0.0)
    return dict(insert=ins, relogio_fx=1)


def P65(tl, d):   # "Continua no episódio 4...": o relógio pisca entre ciano e branco; cartão
    def ins(t):
        br = 1.0 if (tl * 1.3) % 1.0 < 0.5 else 0.0
        img = G3.relogio_close(tl, k_aceso=1.0, branco=br, zoom=1.3 + 0.15 * saida(tl / d), noite=0.4)
        img = (img.astype(np.float32) * (1 - 0.5 * sv((tl - d + 1.2) / 1.0))).astype(np.uint8)
        return G2.cartela_continua(img, t, sv((tl - 0.5) / 0.7), ep=4)
    return dict(insert=ins, relogio_fx=1, cartela=sv((tl - 0.5) / 0.7))


# ============================================================ lista de planos
def _c(pal, t_aprox, ant=0.08):
    cands = [p["ini"] for p in PAL if _limpa(p["w"]) == pal.lower()]
    return round(min(cands, key=lambda x: abs(x - t_aprox)) - ant, 3)


def _planos():
    L = [("P01", 0.0, P01, None), ("P02", _c("tirar", 1.67), P02, "corte"), ("P03", _c("como", 3.64), P03, "corte"),
         ("P04", _c("no", 5.47), P04, "corte"), ("P05", _c("e", 7.72), P05, "corte"), ("P06", _c("estava", 9.65), P06, "corte"),
         ("P07", _c("desesperado", 12.24), P07, "chicote"), ("P08", _c("matheus", 14.27), P08, "corte"), ("P09", _c("rafael", 15.25), P09, "corte"),
         ("P10", _c("quando", 16.26), P10, "corte"), ("P11", _c("tentou", 17.71), P11, "corte"), ("P12", _c("mas", 19.16), P12, "corte"),
         ("P13", _c("então", 21.47), P13, "corte"), ("P14", _c("rafael", 22.84), P14, "corte"), ("P15", _c("rafael", 26.05), P15, "corte"),
         ("P16", _c("do", 28.46), P16, "corte"), ("P17", _c("matheus", 30.41, 0.03), P17, "corte"), ("P18", _c("mas", 33.28), P18, "corte"),
         ("P19", _c("completamente", 35.18), P19, "crash"), ("P20", _c("a", 37.32), P20, "mergulho"), ("P21", _c("mostrando", 39.41), P21, "corte"),
         ("P22", _c("só", 41.14), P22, "corte"), ("P23", _c("tudo", 42.71), P23, "corte"), ("P24", _c("a", 44.26), P24, "corte"),
         ("P25", _c("os", 46.02), P25, "corte"), ("P26", _c("e", 48.22), P26, "corte"), ("P27", _c("matheus", 51.42), P27, "corte"),
         ("P28", _c("era", 53.50), P28, "vidro"), ("P29", _c("mas", 54.97), P29, "corte"), ("P30", _c("era", 56.67), P30, "corte"),
         ("P31", _c("com", 58.76), P31, "corte"), ("P32", _c("e", 60.16), P32, "corte"), ("P33", _c("o", 62.80), P33, "corte"),
         ("P34", _c("disse", 65.13), P34, "corte"), ("P35", _c("finalmente", 66.11), P35, "corte"), ("P36", _c("matheus", 68.53), P36, "corte"),
         ("P37", _c("mas", 69.85), P37, "corte"), ("P38", _c("então", 71.72), P38, "corte"), ("P39", _c("escuta", 74.05), P39, "corte"),
         ("P40", _c("tu", 75.67), P40, "corte"), ("P41", _c("cada", 78.40), P41, "flash_ciano"), ("P42", _c("fica", 80.45, 0.06), P42, "corte"),
         ("P43", _c("tragédia", 82.03, 0.25), P43, "crash"), ("P44", _c("matheus", 84.15), P44, "chicote"), ("P45", _c("mas", 86.04), P45, "corte"),
         ("P46", _c("o", 88.26), P46, "corte"), ("P47", _c("existe", 90.78), P47, "corte"), ("P48", _c("tu", 92.81), P48, "corte"),
         ("P49", _c("antes", 95.78), P49, "corte"), ("P50", _c("a", 97.31), P50, "corte"), ("P51", _c("matheus", 99.49), P51, "flash"),
         ("P52", _c("assustado", 101.84), P52, "corte"), ("P53", _c("mas", 102.90), P53, "corte"), ("P54", _c("rafael", 106.02), P54, "corte"),
         ("P55", _c("um", 107.78, 0.06), P55, "corte"), ("P56", _c("e", 109.17), P56, "corte"), ("P57", _c("tu", 110.54), P57, "corte"),
         ("P58", _c("matheus", 112.83), P58, "corte"), ("P59", _c("como", 114.72), P59, "corte"), ("P60", _c("e", 117.14), P60, "corte"),
         ("P61", _c("naquele", 120.57), P61, "corte"), ("P62", _c("que", 122.52), P62, "chicote"), ("P63", _c("um", 124.00), P63, "corte"),
         ("P64", _c("mas", 126.71), P64, "corte"), ("P65", _c("continua", 130.55, 0.07), P65, "corte")]
    out = []
    for i, (pid, ini, fn, ent) in enumerate(L):
        fim = L[i + 1][1] if i + 1 < len(L) else FIM_VOZ + FIM_CARTELA
        out.append((pid, ini, fim, fn, ent))
    return out


PLANOS = _planos(); INI = {p[0]: p[1] for p in PLANOS}; DUR = PLANOS[-1][2]
ANTERIOR = {PLANOS[i][0]: PLANOS[i - 1][0] for i in range(1, len(PLANOS))}

MAPA = [("visão", "P02", "o reflexo azul passa pelo rosto"), ("próprio", "P03", "a lupa: a silhueta é o próprio Matheus"),
        ("destruída", "P04", "o centro destruído"), ("rafael", "P05", "a foto dos dois amigos"), ("tragédia", "P06", "a foto falha: o Rafael da visão"),
        ("desesperado", "P07", "anda rápido olhando em volta"), ("procurar", "P08", "olha para os dois lados"), ("rafael", "P09", "o Rafael longe", 2),
        ("encontrou", "P10", "o Rafael ergue a cabeça e acena"), ("normalmente", "P11", "acena forçando um sorriso"), ("curiosidade", "P12", "o olhar desce para o braço"),
        ("perguntou", "P13", "respira fundo"), ("escondendo", "P14", "pergunta"), ("confuso", "P15", "dá de ombros, sem graça"), ("falando", "P16", "o Rafael responde"),
        ("braço", "P17", "a mão no antebraço"), ("vez", "P18", "o anel abre branco"), ("diferente", "P19", "o olho arregalado"), ("visão", "P20", "a visão azul", 3),
        ("destruída", "P21", "o centro em ruínas", 2), ("repente", "P22", "tudo congela"), ("silêncio", "P23", "olha em volta, partículas paradas"),
        ("fumaça", "P24", "a fumaça recua"), ("prédios", "P25", "os prédios se recompõem"), ("pessoa", "P26", "alguém caminhando"),
        ("paralisado", "P27", "o jovem imóvel"), ("ele", "P28", "era ele mesmo", 4), ("agora", "P29", "a tela dividida"), ("velha", "P30", "o relógio rachado"),
        ("cansado", "P31", "olheira"), ("perdido", "P32", "olhos marejados"), ("diretamente", "P33", "olha para a câmera"), ("encontrar", "P35", "fala"),
        ("falar", "P36", "a boca abre sem som"), ("mexer", "P37", "o contorno branco o prende"), ("continuou", "P38", "o velho dá dois passos"),
        ("atenção", "P39", "o indicador erguido"), ("futuro", "P40", "os toques se apagam", 2), ("poder", "P41", "o relógio acende; rachadura"),
        ("provocar", "P42", "os dominós vermelhos"), ("tragédia", "P43", "o olho com a explosão", 2), ("desesperado", "P44", "o contorno estoura", 2),
        ("impedir", "P45", "lágrima"), ("aproximou", "P46", "a mão no ombro"), ("maneira", "P47", "olhar firme"), ("deu", "P48", "as mãos e os dois relógios"),
        ("explicar", "P49", "o rosto racha"), ("desaparecer", "P50", "a rua se desfaz em cacos"), ("realidade", "P51", "solta o braço e recua"),
        ("assustado", "P52", "ofegante, suor"), ("detalhe", "P53", "olha a mão tremendo"), ("olhando", "P54", "o foco passa para o Rafael"),
        ("sorriso", "P55", "o sorriso estranho"), ("disse", "P56", "vira devagar", 2), ("encontrou", "P57", "o Rafael fala sorrindo", 2),
        ("entender", "P58", "recua o rosto"), ("visão", "P59", "a lupa com o Matheus do futuro", 4), ("futuro", "P60", "os dois relógios", 4),
        ("percebeu", "P61", "a ficha cai"), ("escondia", "P62", "o Rafael vai embora"), ("segredo", "P63", "a sombra enorme na parede"),
        ("poder", "P64", "o reflexo do Rafael no relógio", 3), ("continua", "P65", "CONTINUA NO EPISÓDIO 4")]


# ============================================================ legendas
DESTAQUES = {"MATHEUS", "VISÃO", "CIDADE", "DESTRUÍDA", "RAFAEL", "TRAGÉDIA", "DESESPERADO", "PROCURAR", "CURIOSIDADE", "ESCONDENDO", "CONFUSO",
             "TOCAR", "BRAÇO", "DIFERENTE", "SILÊNCIO", "FUMAÇA", "PRÉDIOS", "PESSOA", "PARALISADO", "ELE", "MESMO", "VELHA", "CANSADO",
             "PERDIDO", "TUDO", "FINALMENTE", "MEXER", "FUTURO", "PODER", "TRAGÉDIA", "IMPEDIR", "MANEIRA", "DESCOBRIR", "DESAPARECER",
             "REALIDADE", "ASSUSTADO", "DETALHE", "SORRISO", "ESTRANHO", "ENCONTROU", "SEGREDO", "EPISÓDIO", "4"}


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
        palavras = [x[0]["w"].upper().strip('"') + ("?" if "?" in x[1] else "") + ("!" if "!" in x[1] else "") + ("..." if "…" in x[1] or "..." in x[1][:2] else "") for x in b]
        dest = [x[0]["w"].upper().strip('"') for x in b if x[0]["w"].upper().strip('"') in DESTAQUES]
        out.append({"ini": round(ini, 3), "fim": round(fim, 3), "txt": " ".join(palavras), "dest": dest})
    return out


LEG = GF.Legendas(legendas())

# Olho branco arregalado ("surpresa", "medo", "desespero") SÓ nos planos de susto do planejamento aprovado (19, 27, 28, 37, 52)
SUSTO = {"P19": "o toque diferente: o olho arregalado", "P27": "Matheus paralisado diante da pessoa na rua vazia",
         "P28": "era ele mesmo (o velho não arregala o olho)", "P37": "não consegue se mexer, preso pelo contorno",
         "P52": "volta à realidade completamente assustado"}


# ============================================================ estado e quadro
def plano_em(t):
    for p in PLANOS:
        if p[1] <= t < p[2]:
            return p
    return PLANOS[-1]


_JUNTAS = ("braco_d", "braco_e", "antebraco_d", "antebraco_e", "mao_d", "mao_e", "cabeca", "tronco")


def _suave(f, t, dt=1 / 30):
    """Filtro temporal leve (¼, ½, ¼) nos ângulos do corpo (o mesmo do EP2): tira o ziguezague de ~1° por quadro sem atrasar o gesto."""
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
        if st.get("_pronto"):
            continue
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
    # cópias (silhueta do rosto na sombra, contorno branco) seguem a pose final do ator de origem
    for st in est.get("atores", []):
        src = st.get("_copia_de")
        if src is not None:
            st["pose"] = src["pose"]; st["rosto"] = src.get("rosto")
    for sub in [est.get("mistura", (None,))[0], est.get("recompor", (None,))[0]]:
        if sub:
            pos_estado(sub, tl, d)
    return est


def _liga_copias(est):
    """As cópias feitas com dict(st, …) antes do pos_estado apontam para o ator de origem (mesma pose final)."""
    ats = est.get("atores", [])
    for st in ats:
        if st.get("silhueta") and st.get("sem_sombra_proj"):
            for o in ats:
                if o is not st and o["P"] is st["P"] and not o.get("silhueta"):
                    st["_copia_de"] = o; st["sem_vivo"] = True; break


def estado(t):
    pid, ini, fim, fn, ent = plano_em(t); tl = t - ini
    est = fn(tl, fim - ini); est.update(id=pid, tl=tl, entrada=ent, t=t, dur=fim - ini)
    for k_ in ("mistura", "recompor"):
        if est.get(k_):
            est[k_][0].update(id=pid, tl=tl, t=t)
    _liga_copias(est)
    pos_estado(est, tl, fim - ini)
    return est


_BASE = {}
_REFLEXO = {}


def _estado_extra(pid, tl):
    est = EXTRAS[pid](tl, 2.0); est.update(id=pid, tl=tl, entrada=None, t=tl, dur=2.0)
    _liga_copias(est); pos_estado(est, tl, 2.0)
    return est


def foto(pid, tl, cru=False):
    """Imagem de outro plano ou de uma cena auxiliar (reflexos, lupas, fotos): renderizada uma vez por processo.
    cru=True: sem a visão (cor e moldura) por cima, para compor dentro de outra imagem."""
    if (pid, tl, cru) not in _REFLEXO:
        if pid in EXTRAS:
            est = _estado_extra(pid, tl)
            img = render_cena(est, 0, tl, tl)[0]
            if not cru:
                img = _visao(img, est, tl)
        else:
            img = quadro_base(INI[pid] + tl, cru=cru)
        _REFLEXO[(pid, tl, cru)] = img
    return _REFLEXO[(pid, tl, cru)]


def _ponto_tela(est, alvo):
    """'cabecaN' → a cabeça do ator N na tela."""
    if isinstance(alvo, str) and alvo.startswith("cabeca"):
        Pc = placa(est["placa"]); x, y, _ = cabeca_tela(Pc, est["cam"], est["atores"][int(alvo[6:])]); return x, y
    return alvo


def _visao(img, est, t):
    v = est.get("visao")
    if v == "branca":
        return G3.visao_branca(img, t, est.get("visao_k", 1.0), moldura=est.get("moldura", True))
    if v:
        return G2.visao(img, t, 1.0, v)
    return img


_BRANCO = None


def _branco():
    global _BRANCO
    if _BRANCO is None:
        g = np.linspace(0, 1, OH, dtype=np.float32)[:, None, None]
        _BRANCO = np.clip(np.array([244, 248, 252], np.float32) * (1 - 0.06 * g), 0, 255).astype(np.uint8) * np.ones((1, OW, 1), np.uint8)
    return _BRANCO


def quadro_base(t, n=None, cru=False):
    """Imagem do quadro sem legenda nem marca d'água (também usada nas transições, lupas e reflexos)."""
    key = (round(t * FPS * 2) / 2, cru)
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
        if est.get("recompor"):                 # os prédios voltando ao normal (fusão do destruído para o inteiro, mesma câmera)
            b, k = est["recompor"]
            if k > 0.0:
                img2, _ = render_cena(b, n, t, tl); img = G3.recompor(img, img2, k)
    if est.get("onda_k"):
        img = GM.onda(img, est["onda_k"])
    if est.get("lupa"):
        k, pid, tf, onde, tipo = est["lupa"]
        if k > 0:
            if tipo == "branca":
                fo = G3.visao_branca(foto(pid, tf + 0.3 * tl, cru=True), t, 1.0, moldura=False)
            else:
                fo = G2.visao(foto(pid, tf + 0.3 * tl, cru=True), t, 1.0, "medo", moldura=False)
            ox, oy = (OW * 0.72, OH * 0.3) if onde is None else _ponto_tela(est, onde)
            img = _lupa_com(img, fo, min(OW - 250, max(250, ox)), max(260, oy - 60), 230, k, branca=(tipo == "branca"))
    if est.get("lupa_img"):
        k, f, (ox, oy), tipo = est["lupa_img"]
        if k > 0:
            img = _lupa_com(img, G2.visao(f(tl), t, 1.0, "medo", moldura=False), ox, oy, 230, k)
    if not cru:
        img = _visao(img, est, t)
        if est.get("visao_trans") is not None:
            img = G3.visao_transicao(img, t, est["visao_trans"])
    if est.get("frio"):
        k = est["frio"]; f = img.astype(np.float32); g = f.mean(axis=2, keepdims=True)
        img = np.clip(f * (1 - 0.45 * k) + g * 0.45 * k * np.array([0.85, 0.95, 1.15]), 0, 255).astype(np.uint8)
    if est.get("estilhaca") and not cru:        # a visão racha como vidro e se desfaz no branco
        k, alvo = est["estilhaca"]
        if k > 0:
            img = GM.estilhacar(img, _branco(), k, alvo=alvo, flash=k > 0.5)
    if est.get("clarao") and tl >= est["clarao"][0]:
        c0, c1 = est["clarao"]; sai = est.get("clarao_saida")
        kc = sv((tl - c0) / c1) if sai is None else (sv((tl - c0) / c1) * (1 - sv((tl - c0 - c1) / sai)))
        img = GM.clarao(img, kc)
    _BASE[key] = img
    if len(_BASE) > 40:
        _BASE.pop(next(iter(_BASE)))
    return img


def _lupa_com(img, conteudo, ox, oy, r, k, branca=False):
    """Lupa oval com outra imagem dentro (o relance da visão sobre a realidade); a da visão branca tem a borda branca."""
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
    cv2.circle(out, (x0 + rr, y0 + rr), rr, (240, 247, 255) if branca else (111, 243, 255), 6, cv2.LINE_AA)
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
