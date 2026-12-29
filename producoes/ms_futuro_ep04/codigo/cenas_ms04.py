#!/usr/bin/env python3
"""Minissérie "E se Matheus pudesse ver o futuro de qualquer pessoa?", EPISÓDIO 4 (FINAL) — decupagem, animação e composição.
Segue o PLANEJAMENTO aprovado pelo diretor em 14/12/2026 ("Pode seguir"; final A: o Matheus diz as duas frases finais na
tela, a câmera sobe sobre a cidade e entra o cartão "FIM DA MINISSÉRIE"; sem gancho para um 5º episódio): 74 planos,
narração integral do roteiro, o mesmo Matheus e o mesmo Rafael dos EPs 1–3, o Matheus do futuro do EP3, o Matheus
criança e a pessoa misteriosa (PROPOSTA aprovada).
Linguagem dos tempos: presente = cor normal; LEMBRANÇA (passado) = âmbar em quadro inteiro, sem moldura; VISÃO (futuro) =
azul na moldura oval (EPs 1–3).
Motor: motor_ms04.py (padrão aprovado: rosto v24 chamativo, HD, lente cinematográfica, sombra da silhueta, mãos naturais).
Regras permanentes: olho branco arregalado só nos planos da lista SUSTO (23, 29, 46); braço nunca cruzando; caminhada de
perfil e vista seguindo o passo; agachar/ajoelhar só de perfil; segurar outro personagem com _ponto_de + _segura +
_suaviza_bracos; nada robótico (tempos desencontrados, olhar antes de mover); ator dentro do quadro (pré-QA).
Uso: cenas_ms04.py [--png pasta --quadros ID,ID:s,N...] | [--seg arq --de N --ate M] | (sem argumentos: vídeo sem áudio)
"""
import os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from motor_ms04 import *            # noqa: F401,F403
import motor_ms04 as M              # noqa: E402

FIM_CARTELA = round(160.5 - FIM_VOZ, 3)


def _limpa(w):
    return w.lower().strip('.,!?…":')


def direcao_tela(Pc, vet):
    dx, _ = AT.eixo_tela(Pc); return 1 if float(np.dot(dx[:2], np.asarray(vet, float)[:2])) >= 0 else -1


def vista_do_passo(Pc, vet):
    """A vista segue a direção do passo NA TELA (regra de 10/12/2026)."""
    v = np.asarray(vet, float)[:2]; v = v / np.linalg.norm(v); dx, dz = AT.eixo_tela(Pc)
    if abs(float(np.dot(dx[:2], v))) >= 0.6:
        return "perfil"
    return "costas" if float(np.dot(dz[:2], v)) > 0 else "frente"


def vista_de(Pc, frente):
    """Vista de quem está virado para `frente` (vetor no chão), vista da câmera da placa."""
    v = np.asarray(frente, float)[:2]; v = v / np.linalg.norm(v); dx, dz = AT.eixo_tela(Pc)
    a = float(np.dot(dx[:2], v)); b = float(np.dot(dz[:2], v))
    if abs(a) >= 0.8:
        return "perfil"
    if b > 0.3:
        return "costas"
    return "frente" if b < -0.8 else "tres_quartos"


def andando(P, Pc, p0, vet, tl, rosto="neutro", tipo="andar", mult=1.0, fase0=0.0, vista="auto", dur=99.0, t0=0.0):
    v = np.asarray(vet, float); v = v / np.linalg.norm(v); d = direcao_tela(Pc, v)
    if vista == "auto":
        vista = vista_do_passo(Pc, v)
    trj = tr(P, Pc, p0, vista, d, rosto)
    trj.faz(tipo=tipo, t0=t0, dur=dur, eixo_vet=tuple(v * mult), sentido=1, vista=vista, direcao=d, fase0=fase0)
    return trj


def passantes(Pc, tl, itens, rosto="neutro", tipo="andar", eixo=(0.0, 1.0)):
    """Figurantes andando: (P, x, y0, sentido, mult, fase). Velocidades e fases diferentes (nada em sincronia)."""
    out = []
    for P, x, y0, sy, mult, fa in itens:
        trj = andando(P, Pc, (x, y0, 0.15), (eixo[0] * sy, eixo[1] * sy, 0.0), tl, rosto=rosto, mult=mult, fase0=fa, tipo=tipo)
        out.append(ator(trj, tl + fa))
    return out


def visao_t(tl):
    return tl * 0.7          # câmera lenta dentro da visão


# Formas de braço (graus): (cotovelo abaixo da horizontal, para fora do ombro; antebraço a partir da vertical para cima, + = para fora)
FORMAS = {
    "ergue":   (58, 4),
    "explica": (80, 52),
    "olha":    (80, 6),
    "relogio": (78, -22),
    "punho":   (72, 0),
}


def braco_forma(P, v, base, l, a_cot, b_ant):
    """Ângulos do braço `l` para a forma pedida (do EP3): cotovelo na direção a_cot (abaixo da horizontal, PARA FORA do
    próprio ombro) e antebraço na direção b_ant (da vertical para cima; + para fora). A mão nunca passa do meio."""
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


def olhar_maos_ik(P, v, t, k=1.0):
    return maos_forma(P, v, t, {"d": "olha", "e": (82, 9)}, k, palma=False, cabeca=9 * k)


def relogio_ik(P, v, t, k=1.0):
    return maos_forma(P, v, t, {"e": "relogio"}, k, mao="relaxada", palma=False, cabeca=8 * k)


def explica(P, v, t, tl, k=1.0, fase=0.0, lados="de"):
    """Fala com as mãos abertas: cotovelos junto do corpo, antebraços abrindo e fechando devagar, cada mão no seu tempo."""
    a = 6 * math.sin(2 * math.pi * 0.6 * tl + fase); b = 6 * math.sin(2 * math.pi * 0.5 * tl + fase + 1.1)
    fm = {}
    if "d" in lados:
        fm["d"] = (80, 52 + a)
    if "e" in lados:
        fm["e"] = (80, 48 + b)
    return maos_forma(P, v, t, fm, k)


def aceno(P, v, t, tl, k=1.0, lado="d"):
    """Aceno com o antebraço PARA CIMA (regra do rig) e a mão balançando."""
    s = 1 if lado == "d" else -1
    kw = {f"braco_{lado}": s * 120 * k, f"antebraco_{lado}": s * (34 + 14 * math.sin(tl * 6.5)) * k}
    p = pose(P, v, t, **kw); p[f"dedos_{lado}"] = P.G.mao("aberta"); p[f"mao_vista_{lado}"] = "palma"; return p


def comemora(P, v, t, tl, k=1.0, fase=0.0):
    """Comemoração: os dois braços para o alto (antebraço para cima), mãos abertas balançando, cada uma no seu tempo."""
    a = 10 * math.sin(tl * 7.0 + fase); b = 10 * math.sin(tl * 6.1 + fase + 1.3)
    return maos_forma(P, v, t, {"d": (-28 + a, 6), "e": (-24 + b, 8)}, k)


# ---------------------------------------------------------------- pontos do corpo de outro personagem (lição do EP2 v2)
def _u(P):
    return AE.altura(P) / P.altura_H


def _ponto_de(PA, poseA, yA, alvo, frente=1):
    """Ponto do corpo de A (de perfil, virado para +y com frente=1 ou para -y com frente=-1) no mundo (y, altura):
    alvo = ('mao'|'cotovelo'|'ombro'|'meio'|'biceps'|'testa', lado)."""
    tipo, l = alvo
    if tipo == "testa":
        return yA + frente * 0.42 * _u(PA), (PA.altura_H - 0.42 - poseA.get("raiz", [0, 0])[1]) * _u(PA)
    M_ = PA.H.esqueleto(mao_anatomica("perfil", poseA, PA), "perfil")
    if tipo == "mao":
        hx, hy = PA.G.encaixe_mundo(mao_anatomica("perfil", poseA, PA), "perfil", l)
    else:
        o = M_[f"antebraco_{l}" if tipo in ("cotovelo", "meio") else f"braco_{l}"].mapXY(0, 0); hx, hy = o.x(), o.y()
        if tipo == "biceps":
            c_ = M_[f"antebraco_{l}"].mapXY(0, 0); hx, hy = (hx + c_.x()) / 2, (hy + c_.y()) / 2
        if tipo == "meio":
            mx, my = PA.G.encaixe_mundo(mao_anatomica("perfil", poseA, PA), "perfil", l); hx, hy = (hx + mx) / 2, (hy + my) / 2
    return yA + frente * hx * _u(PA), -hy * _u(PA)


def _segura(PB, poseB, yB, lado, ponto, k=1.0, mao="punho", frente=1, z0=0.0):
    """B (de perfil, em yB, virado para +y com frente=1 ou para -y com frente=-1) leva a mão 'lado' até o ponto (y, altura)
    do mundo, com a IK estável. z0 = altura do chão de B em relação ao chão do ponto."""
    alvo = (frente * (ponto[0] - yB) / _u(PB), -(ponto[1] - z0) / _u(PB))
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


def _media(fp, s, janela_=0.2, n=4):
    """Pose média numa janela centrada (a IK que persegue um ponto em movimento treme sem isso)."""
    p = fp(s); viz = [fp(max(0.0, s + (i / (n - 1) - 0.5) * janela_)) for i in range(n)]
    return _suaviza_bracos(p, viz)


def boca_muda(st, tl, d, forca=0.32):
    """A boca abre e fecha sem som (tenta falar)."""
    e = dict(st["rosto"] or {}); ab = forca * max(0.0, math.sin(tl * 3.4)) * janela(tl, 0.25, d - 0.2)
    e.update(boca="aberta" if ab > 0.06 else "linha", abertura=ab, largura=0.7); st["rosto"] = e; st["sem_fala_auto"] = True


def olhar(st, x, y=0.0):
    if st.get("rosto"):
        st["rosto"] = dict(st["rosto"], olhar=(x, y))
    return st


def cam_pos(nome):
    return S[nome]["receita"]["camera"]["pos"]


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


EXP = (0.0, 30.0, 0.15)


def _explosao_est(tl, placa_, z0, z1, t_det, dc=1.0, hora="crep", visao="medo"):
    Pc = placa(placa_)
    c = cam(Pc, (0.0, 31.0, 6.0), tl, dc, z0, z1, yf=0.48)
    est = dict(placa=placa_, cam=c, atores=[], hora=hora, visao=visao, prof_objs=40.0)
    te = tl - t_det
    if te >= 0:
        def bola_(cv, X):
            x, y = X.tela(EXP); _, y1 = X.tela((EXP[0], EXP[1], EXP[2] + 1.0)); u = abs(y - y1)
            G2.explosao(cv, x, y, u, te)
            G2.destrocos(cv, x, y - u * 2, u, te)
        dist = float(np.linalg.norm(np.asarray(cam_pos(placa_)) - np.asarray(EXP))) - 6.0
        est["camada_prof"] = [(bola_, dist)]
        est["pos_img"] = [lambda img, z: G2.luz_fogo(img, math.exp(-te / 1.5) * (0.8 + 0.2 * math.sin(te * 13)))]
    return est


# ============================================================ carro (sprite das placas CARRO_*, do EP2)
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


def carro_cena(est, Pc, pos, yaw, t, borrao=0.0, farol=0.0, escuro=0.0):
    cpos = cam_pos(est["placa"])

    def f(cv, X):
        x0, y0 = X.tela((pos[0], pos[1], 0.15)); _, yt = X.tela((pos[0], pos[1], 1.55))
        phi = math.degrees(math.atan2(cpos[1] - pos[1], cpos[0] - pos[0]))
        spr = sprite_carro(phi - yaw)
        if escuro > 0:
            spr = spr.copy(); spr[..., :3] = (spr[..., :3].astype(np.float32) * (1 - escuro)).astype(np.uint8)
        if not (0 < (y0 - yt) * 1.05 < 2.5 * OH):          # o carro passou da câmera (ou colou nela): não desenha (o sprite estoura a memória)
            return
        GM.carro_sprite(cv, spr, x0, y0, (y0 - yt) * 1.05, borrao=borrao)
        if farol > 0:                       # os faróis acesos (à noite): dois pontos e o clarão em volta
            h = (y0 - yt) * 1.05; r = math.radians(phi - yaw)
            if math.cos(r) > -0.2:
                for s_ in (-1, 1):
                    fx_ = x0 + s_ * h * 0.42 * math.cos(r) * 0.9; fy = y0 - h * 0.33
                    g = GF.pt(0xFFFFF2C8, 0.85 * farol); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, h * 0.12)); cv.drawCircle(fx_, fy, h * 0.16, g)
                    cv.drawCircle(fx_, fy, h * 0.05, GF.pt(0xFFFFFFFF, farol))
    dist = lambda q: math.hypot(q[0] - cpos[0], q[1] - cpos[1])
    perto = [a for a in est.get("atores", []) if dist(a["pos"]) < dist(pos)]
    obj(est, f, frente=not perto)
    return est


def farois_tela(cv, x, y, raio, k, t=0.0):
    """O clarão dos faróis vindo na direção da câmera (o carro ainda longe)."""
    if k <= 0:
        return
    for s_ in (-1, 1):
        g = GF.pt(0xFFFFF1C8, 0.55 * k); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, raio * 0.5))
        cv.drawCircle(x + s_ * raio * 0.55, y, raio * (0.6 + 0.08 * math.sin(t * 9)), g)
        cv.drawCircle(x + s_ * raio * 0.55, y, raio * 0.14, GF.pt(0xFFFFFFFF, k))
    gl = GF.pt(0xFFFFF4D6, 0.22 * k); gl.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, raio * 2.5)); cv.drawCircle(x, y, raio * 3.2, gl)


# ============================================================ posições (mundo, m)
CAL_X = -5.1
DUO_MT = (CAL_X, 7.75, 0.15)           # os dois de perfil na calçada (CEN_calcada / TAR_calcada): o Matheus vira para +y
DUO_RF = (CAL_X, 8.5, 0.15)            # o Rafael vira para −y (frente a frente)
CL = (-5.05, 6.3, 0.15)                # closes no CEN_close / TAR_close
OTS_C = (-5.32, 4.95, 0.15); OTS_F = (-4.85, 6.25, 0.15)    # por cima do ombro (de costas, desfocado) e quem está de frente
RF_FUNDO = (-4.35, 9.0, 0.15)          # o Rafael ao fundo (P01)
MED = (-5.05, 6.6, 0.15)               # plano médio no CEN_medio / TAR_medio
# a noite do acidente (BAN_*): calçada do banco x 3,9..6,8; a rua de x −3,9 a 3,9
CRI = (4.75, 10.45, 0.15)              # o Matheus criança na calçada molhada
# a máquina (cenografia/componentes/maquina_ms04.py): piso em z = 0, núcleo em (0, 19), console em y = 13,2
MAQ = (0.0, 19.0)
CON_OP = (0.0, 12.5, 0.0)              # o operador diante do console (virado para +y)
ALAV = (2.95, 13.1, 1.0)               # o topo do pedestal da alavanca
VALV = (-2.95, 13.1, 1.2)              # o topo do pedestal do volante
TAMPA = PL.TAMPA                        # a tampa de serviço na calçada do centro (lado 0,9 m)
SUSTO_EP = ("P23", "P29", "P46")


def _ator_fixo(st, p):
    st["pose"] = p; st["sem_vivo"] = True; return st


# ============================================================ cenas auxiliares (lupas, telas) fora da linha do tempo
def X_velho(tl, d):   # o Matheus do futuro na rua vazia (EP3), para a lupa branca
    Pc = placa("VAZ_ots"); pos = (-0.15, 19.9, 0.15)
    st = ator(tr(MV, Pc, pos, "frente", 1, "perdeu_tudo"), tl)
    st["fpose"] = lambda s: pose(MV, "frente", s, braco_d=8, antebraco_d=10, braco_e=-8, antebraco_e=-12, cabeca=3)
    c = cam(Pc, (pos[0], pos[1], 1.45), tl, d, 2.3, 2.3, yf=0.42)
    return dict(placa="VAZ_ots", cam=c, atores=[st], hora="vazio")


def X_multidao(tl, d):   # a lembrança do Rafael: a multidão; um garoto de costas no meio dela se acende ciano (o Matheus)
    Pc = placa("CEN_geral")
    it = [(FIG[1], -4.5, 5.0, 1, 1.0, 0.0), (FIG[3], -5.3, 12.0, -1, 1.0, 0.5), (FIG[6], -5.8, 9.5, -1, 0.95, 0.3), (FIG[9], -4.2, 6.5, 1, 1.1, 0.8),
          (FIG[11], -6.0, 11.0, -1, 0.9, 0.15), (FIG[2], -4.6, 13.0, -1, 1.05, 0.65), (FIG[5], -5.6, 4.0, 1, 0.92, 0.4), (FIG[8], -4.9, 10.2, -1, 1.0, 0.9)]
    at = passantes(Pc, tl, it)
    sm = ator(tr(MT, Pc, (CAL_X, 8.4, 0.15), "costas", 1, None), tl)
    c = cam(Pc, (CAL_X, 8.6, 1.0), tl, d, 1.55, 1.55, yf=0.45)
    est = dict(placa="CEN_geral", cam=c, atores=at + [sm], hora="manha", foco_ator=len(at))

    def brilho(cv, X):
        x, y, u = X.cabeca(len(at), 0.0, 1.6)
        g = GF.pt(GM.CIANO, 0.55); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, u * 1.4)); cv.drawCircle(x, y, u * 2.2, g)
    obj(est, brilho)
    return est


def X_des(tl, d):     # o centro destruído do EP2, do alto
    Pc = placa("DES_geral")
    c = cam(Pc, (2.0, 26.0, 5.4), tl, d, 1.25, 1.25, yf=0.5)
    est = dict(placa="DES_geral", cam=c, atores=[], hora="des", prof_objs=30.0)
    _des_fx(est, tl)
    return est


def X_banco(tl, d):   # EP1: a fachada do banco à noite
    Pc = placa("BAN_fachada")
    return dict(placa="BAN_fachada", cam=cam(Pc, (6.85, 11.5, 2.2), tl, d, 1.2, 1.2), atores=[], hora="noite", prof_objs=10.0)


def X_ponto(tl, d):   # EP1: a mulher no ponto de ônibus
    Pc = placa("CEN_ponto"); st = ator(tr(FIG[7], Pc, (4.9, 0.9, 0.15), "tres_quartos", -1, "neutro"), tl)
    return dict(placa="CEN_ponto", cam=cam(Pc, (4.9, 0.9, 1.2), tl, d, 1.5, 1.5), atores=[st], hora="manha")


def X_aven(tl, d):    # EP1/EP2: a avenida com trânsito
    Pc = placa("AVE_rua")
    return dict(placa="AVE_rua", cam=cam(Pc, (0.0, 26.0, 0.8), tl, d, 1.3, 1.3), atores=[], hora="dia", prof_objs=8.0)


EXTRAS = {"X_velho": X_velho, "X_multidao": X_multidao, "X_des": X_des, "X_banco": X_banco, "X_ponto": X_ponto, "X_aven": X_aven}
TELAS = ("X_banco", "X_ponto", "X_aven", "X_des")


# ============================================================ planos de apoio
def _close(tl, P, rosto, z0, z1, d, zf=0.86, pos=CL, placa_="CEN_close", hora="manha", vista="frente"):
    Pc = placa(placa_)
    st = ator(tr(P, Pc, pos, vista, 1, rosto), tl)
    c = cam(Pc, (pos[0], pos[1], pos[2] + AE.altura(P) * zf), tl, d, z0, z1, yf=0.42)
    return dict(placa=placa_, cam=c, atores=[st], hora=hora), st, Pc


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


def _dupla(tl, placa_="CEN_calcada", mt_rosto="preocupacao", rf_rosto="sorriso_estranho", ym=DUO_MT[1], yr=DUO_RF[1], hora="manha", t_rf=0.9):
    """Os dois de perfil na calçada: o Matheus vira para +y, o Rafael para −y (frente a frente)."""
    Pc = placa(placa_); dl = direcao_tela(Pc, (0, 1, 0))
    sm = ator(tr(MT, Pc, (CAL_X, ym, 0.15), "perfil", dl, mt_rosto), tl)
    sr = ator(tr(RF, Pc, (CAL_X, yr, 0.15), "perfil", -dl, rf_rosto), tl + t_rf)
    sm["fpose"] = lambda s: pose(MT, "perfil", s, braco_d=-4, antebraco_d=-14, braco_e=-3, antebraco_e=-10)
    sr["fpose"] = lambda s: pose(RF, "perfil", s, braco_d=-5, antebraco_d=-22, braco_e=-3, antebraco_e=-12)
    return Pc, sm, sr


def _rf_close(tl, d, rosto, z0, z1, placa_="CEN_close", hora="manha", t_off=0.0):
    est, st, Pc = _close(tl + t_off, RF, rosto, z0, z1, d, placa_=placa_, hora=hora)
    est["cam"] = cam(Pc, (CL[0], CL[1], CL[2] + AE.altura(RF) * 0.86), tl, d, z0, z1, yf=0.42)
    st["fpose"] = lambda s: pose(RF, "frente", s, braco_d=6, antebraco_d=10, braco_e=-6, antebraco_e=-10)
    return est, st, Pc


# ============================================================ SEQUÊNCIA 1: a pergunta
def P01(tl, d):   # "Matheus ficou olhando para Rafael,": close 3/4 do Matheus; o Rafael ao fundo, desfocado, com o sorriso estranho
    Pc = placa("CEN_ots"); dx = direcao_tela(Pc, (1, 0, 0))
    sm = ator(tr(MT, Pc, OTS_F, "tres_quartos", dx, "preocupacao"), tl)
    sm["fpose"] = lambda s: pose(MT, "tres_quartos", s, braco_d=8, antebraco_d=14, braco_e=-8, antebraco_e=-16, cabeca=-2)
    olhar(sm, 0.45, -0.12)
    sr = ator(tr(RF, Pc, RF_FUNDO, "tres_quartos", -dx, "sorriso_estranho"), tl + 1.3, desfoque=9)
    sr["fpose"] = lambda s: pose(RF, "tres_quartos", s, braco_d=6, antebraco_d=10, braco_e=-6, antebraco_e=-10)
    c = cam(Pc, (OTS_F[0] + 0.15, OTS_F[1] + 0.5, OTS_F[2] + 1.28), tl, d, 1.32, 1.5, yf=0.45)
    return dict(placa="CEN_ots", cam=c, atores=[sr, sm], hora="manha", foco_ator=1)


def P02(tl, d):   # "…sem entender como ele sabia sobre aquela visão.": por cima do ombro do Matheus; lupa branca com o Matheus do futuro
    est, st = _ots(tl, d, MT, RF, "sorriso_estranho", 1.08, 1.2,
                   fpose=lambda s: pose(RF, "frente", s, braco_d=6, antebraco_d=10, braco_e=-6, antebraco_e=-10, cabeca=-2))
    est["lupa"] = (sv((tl - 0.45) / 0.3) * (1 - sv((tl - d + 0.45) / 0.3)), "X_velho", 1.0, (OW * 0.74, OH * 0.56), "branca")
    return est


def P03(tl, d):   # "Então perguntou:": os dois de perfil; o Matheus olha, depois dá um passo à frente e encara o amigo
    Pc, sm, sr = _dupla(tl, ym=DUO_MT[1] - 0.22)
    trj = andando(MT, Pc, (CAL_X, DUO_MT[1] - 0.22, 0.15), (0, 1, 0), tl, "preocupacao", mult=0.6, t0=0.4, dur=0.75)
    sm = ator(trj, tl)
    olhar(sm, 0.4, 0.0)
    c = cam(Pc, (CAL_X, 8.1, 1.22), tl, d, 1.38, 1.52, yf=0.47)
    return dict(placa="CEN_calcada", cam=c, atores=[sm, sr], hora="manha", foco_ator=0)


def P04(tl, d):   # "Como tu sabe quem eu encontrei?": close do Matheus falando, sobrancelha erguida
    est, st, Pc = _close(tl, MT, "curioso", 1.6, 1.95, d)
    st["fala"] = True
    st["fpose"] = lambda s: gesto_fala(MT, "frente", s, s, 0.55 * sv((s - 0.5) / 0.4), lado="d")
    return est


def P05(tl, d):   # "E o que está escondendo de mim?": por cima do ombro do Rafael: o Matheus abre a mão (do próprio lado)
    est, st = _ots(tl, d, RF, MT, "preocupacao", 1.32, 1.52, fala=True,
                   fpose=lambda s: explica(MT, "frente", s, s, 0.9 * sv((s - 0.15) / 0.4), fase=0.4, lados="d"))
    return est


def P06(tl, d):   # "Rafael abaixou a cabeça": close do Rafael: o sorriso some, o olhar desce, a cabeça baixa devagar
    est, st, Pc = _rf_close(tl, d, "sorriso_estranho", 1.85, 1.95)
    st["rosto"] = RF.A.rosto_com_piscada("sorriso_estranho" if tl < 0.35 else "triste", tl)
    olhar(st, 0.0, 0.55 * sv((tl - 0.3) / 0.5))
    st["fpose"] = lambda s: pose(RF, "frente", s, braco_d=6, antebraco_d=10, braco_e=-6, antebraco_e=-10, cabeca=8 * sv((s - 0.45) / 0.8))
    est["cam"] = cam(Pc, lambda s: (CL[0], CL[1], CL[2] + AE.altura(RF) * (0.86 - 0.04 * sv(s / d))), tl, d, 1.85, 1.95, yf=0.42)
    return est


def P07(tl, d):   # "…e respirou fundo.": plano médio do Rafael: os ombros sobem e descem; ele solta o ar
    Pc = placa("CEN_medio")
    st = ator(tr(RF, Pc, MED, "tres_quartos", 1, "triste"), tl)
    st["rosto"] = RF.A.rosto_com_piscada("triste" if tl < 0.9 else "pensativo", tl)
    olhar(st, -0.2, 0.35)
    st["fpose"] = lambda s: pose(RF, "tres_quartos", s, tronco=-3.5 * janela(s, 0.15, 0.85, 0.35, 0.45), cabeca=6 - 4 * janela(s, 0.15, 0.85, 0.35, 0.45),
                                 braco_d=10 + 3 * janela(s, 0.15, 0.85, 0.35, 0.45), antebraco_d=16, braco_e=-10, antebraco_e=-18)
    c = cam(Pc, (MED[0], MED[1], 1.32), tl, d, 1.85, 2.0, yf=0.45)
    return dict(placa="CEN_medio", cam=c, atores=[st], hora="manha")


# ============================================================ SEQUÊNCIA 2: a revelação
def P08(tl, d):   # "Depois de alguns segundos, revelou:": respiro: a calçada, os dois parados, figurantes e um carro passando
    Pc = placa("CEN_geral")
    it = [(FIG[1], -4.4, 2.5, 1, 1.0, 0.0), (FIG[3], -5.9, 13.0, -1, 1.0, 0.5), (FIG[6], -4.3, 12.5, -1, 1.05, 0.1), (FIG[9], -6.0, 3.5, 1, 1.08, 0.8),
          (FIG[4], 5.0, 12.0, -1, 0.9, 0.2), (FIG[10], 5.4, 2.0, 1, 1.0, 0.6)]
    at = passantes(Pc, tl + 1.0, it)
    dl = direcao_tela(Pc, (0, 1, 0))
    sm = ator(tr(MT, Pc, DUO_MT, vista_de(Pc, (0, 1)), dl, "preocupacao"), tl)
    sr = ator(tr(RF, Pc, DUO_RF, vista_de(Pc, (0, -1)), -dl, "triste"), tl + 0.7)
    c = cam(Pc, (-4.7, 8.3, 0.9), tl, d, 1.5, 1.32, yf=0.45)
    est = dict(placa="CEN_geral", cam=c, atores=at + [sm, sr], hora="manha", foco_ator=len(at))
    carro_cena(est, Pc, (-1.75, 30.0 - 15.0 * tl, 0.15), 270, tl, borrao=8)
    return est


def P09(tl, d):   # "Porque eu já passei por tudo isso, Matheus...": close do Rafael falando, sério; aproximação de ênfase (×3,6)
    est, st, Pc = _rf_close(tl, d, "preocupacao", 1.95, 3.3)
    st["fala"] = True
    olhar(st, 0.0, -0.1 * sv((tl - 1.0) / 0.5))
    est["cam"] = cam(Pc, (CL[0], CL[1], CL[2] + AE.altura(RF) * 0.87), tl, d, 1.95, 3.3, yf=0.42, curva=suave)
    return est


def P10(tl, d):   # "Matheus ficou completamente confuso.": close do Matheus ("curioso"): recua o rosto, pisca duas vezes
    est, st, Pc = _close(tl, MT, "curioso", 2.05, 1.75, d)
    st["rosto"] = MT.A.rosto_com_piscada("curioso", tl + 0.6)
    st["fpose"] = lambda s: recuar(MT, "frente", s, 0.28 * sv((s - 0.35) / 0.4))
    return est


# ============================================================ SEQUÊNCIA 3: a lembrança do Rafael (âmbar)
def _tar_rafael_anda(tl, d, y0=6.55, dur=99.0, placa_="TAR_calcada"):
    Pc = placa(placa_)
    trj = andando(RF, Pc, (CAL_X, y0, 0.15), (0, 1, 0), tl, "pensativo", mult=0.95, dur=dur)
    return Pc, trj


def P11(tl, d):   # "Rafael explicou que, alguns anos antes,": onda do olho do Rafael → lembrança em âmbar: ele anda de perfil
    if tl < 0.5:
        est = P09(2.7 + tl, 3.2)
        est["onda_k"] = 0.85 * sv(tl / 0.5); est["memoria"] = sv((tl - 0.12) / 0.38)
        return est
    s = tl - 0.5
    Pc, trj = _tar_rafael_anda(s, d, y0=6.1, placa_="TAR_medio")      # de 3/4 de trás, ele anda em profundidade na calçada
    st = ator(trj, s)
    c = cam(Pc, lambda q: V(trj.estado(q)["pos"], float) + [0.0, 0.0, 1.0], s, d, 1.25, 1.4, yf=0.5)
    return dict(placa="TAR_medio", cam=c, atores=[st], hora="ambar", memoria=1.0, rotulo=("ALGUNS ANOS ANTES", sv((tl - 0.75) / 0.35)))


T_ANDA = 2.3 + 0.55        # tempo de caminhada do Rafael até parar diante da pessoa misteriosa (P11 + P12)


def _misterio_sil(Pc, pos, tl, dl, silhueta=True, vista="tres_quartos"):
    # de 3/4 (de perfil, em silhueta chapada, a figura vira um poste fino)
    si = ator(tr(MI, Pc, pos, vista, dl, "neutro"), tl + 0.4, silhueta=silhueta, silhueta_cor=0xFF120E0C)
    si["fpose"] = lambda s: pose(MI, vista, s, braco_d=-2, antebraco_d=-6, braco_e=-2, antebraco_e=-6)
    return si


def P12(tl, d):   # "…também tinha encontrado uma pessoa misteriosa": contra o sol, a figura de capuz parada; o Rafael para
    Pc, trj = _tar_rafael_anda(tl, d, y0=8.08 - 0.48 * 1.1, dur=1.1)    # entra pela esquerda e para onde fica no P14
    st = ator(trj, tl)
    st["rosto"] = RF.A.rosto_com_piscada("curioso" if tl > 0.5 else "pensativo", tl)
    dl = direcao_tela(Pc, (0, 1, 0))
    si = _misterio_sil(Pc, (CAL_X - 0.05, 8.74, 0.15), tl, -dl)
    c = cam(Pc, (CAL_X, 8.4, 1.1), tl, d, 1.3, 1.45, yf=0.48)
    est = dict(placa="TAR_calcada", cam=c, atores=[st, si], hora="ambar", memoria=1.0, foco_ator=1)

    def sol(cv, X):       # o sol baixo atrás da figura
        x, y, u = X.cabeca(1, 0.0, 0.5)
        g = GF.pt(0xFFFFE1A0, 0.55); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, u * 2.2)); cv.drawCircle(x + u * 0.4, y - u * 0.3, u * 3.2, g)
    obj(est, sol)
    return est


def P13(tl, d):   # "…que conseguia prever o futuro.": plano médio da figura (rosto no escuro do capuz); a mão ergue um anel ciano
    Pc = placa("TAR_medio")
    si = ator(tr(MI, Pc, MED, "frente", 1, "neutro"), tl)
    k = sv((tl - 0.3) / 0.55)
    si["fpose"] = lambda s: maos_forma(MI, "frente", s, {"d": (30, 26)}, sv((s - 0.3) / 0.55), mao="aberta")
    c = cam(Pc, (MED[0], MED[1], 1.35), tl, d, 1.7, 1.95, yf=0.45)
    est = dict(placa="TAR_medio", cam=c, atores=[si], hora="ambar", memoria=1.0)
    est["fx_pos"] = [lambda cv, X: GM.anel_toque(cv, *X.mao(0, "d")[0], X.mao(0, "d")[1] * 1.3, tl, sv((tl - 0.6) / 0.6))]
    return est


def P14(tl, d):   # "Essa pessoa havia dado a ele uma missão:": a figura põe a mão no ombro do Rafael; ele escuta
    Pc = placa("TAR_calcada"); dl = direcao_tela(Pc, (0, 1, 0)); yr, yi = 8.08, 8.74
    sr = ator(tr(RF, Pc, (CAL_X, yr, 0.15), "perfil", dl, "curioso"), tl)
    fr = lambda s: pose(RF, "perfil", s, braco_d=-4, antebraco_d=-14, braco_e=-3, antebraco_e=-10, cabeca=-3)
    sr["fpose"] = fr
    si = ator(tr(MI, Pc, (CAL_X, yi, 0.15), "perfil", -dl, "neutro"), tl + 0.6)
    k = sv((tl - 0.35) / 0.6)

    def fpi(s):
        p = pose(MI, "perfil", s, braco_e=-3, antebraco_e=-10, cabeca=6)
        return _segura(MI, p, yi, "d", _ponto_de(RF, fr(tl), yr, ("ombro", "e"), frente=1), k, mao="aberta", frente=-1)
    si["fpose"] = lambda s: _media(fpi, s)
    olhar(sr, 0.0, -0.15)
    c = cam(Pc, (CAL_X, 8.4, 1.25), tl, d, 1.5, 1.66, yf=0.46)
    return dict(placa="TAR_calcada", cam=c, atores=[sr, si], hora="ambar", memoria=1.0, foco_ator=0)


def P15(tl, d):   # "…encontrar alguém…": close do Rafael na lembrança: o olhar firme
    est, st, Pc = _rf_close(tl, d, "determinado", 1.75, 2.0, placa_="TAR_close", hora="ambar")
    est["memoria"] = 1.0
    return est


def P16(tl, d):   # "…capaz de enxergar o futuro…": lupa em âmbar: na multidão, um garoto de costas se acende ciano
    est, st, Pc = _rf_close(tl, d, "determinado", 2.0, 2.12, placa_="TAR_close", hora="ambar", t_off=1.5)
    est["memoria"] = 1.0
    est["lupa"] = (sv((tl - 0.2) / 0.3), "X_multidao", 1.0, (OW * 0.68, OH * 0.27), "ambar")
    return est


def P17(tl, d):   # "…e ajudá-lo a impedir uma grande tragédia.": dentro da lupa o centro destruído; o Rafael fecha a mão
    est, st, Pc = _rf_close(tl, d, "determinado", 2.12, 1.72, placa_="TAR_close", hora="ambar", t_off=3.4)
    st["fpose"] = lambda s: maos_forma(RF, "frente", s, {"d": "punho"}, sv((s - 3.4 - 1.2) / 0.45), mao="punho", palma=False)
    est["memoria"] = 1.0
    est["lupa"] = ((1 - sv((tl - d + 0.55) / 0.35)), "X_des", 1.0, (OW * 0.68, OH * 0.27), "ambar")
    return est


def P18(tl, d):   # "E esse alguém era Matheus.": corte casado: o Rafael da lembrança vira o de agora; contraplano do Matheus
    if tl < 0.95:
        est, st, Pc = _rf_close(tl, d, "pensativo", 1.9, 1.98)
        olhar(st, 0.15, 0.0)
        est["memoria"] = 1 - sv(tl / 0.5)
        return est
    s = tl - 0.95
    est, st, Pc = _close(s, MT, "curioso", 1.75, 1.95, d - 0.95)
    return est


# ============================================================ SEQUÊNCIA 4: o segredo (o acidente)
def P19(tl, d):   # "Mas havia um detalhe…": respiro: o Rafael desvia o olhar para baixo e mexe os dedos, sem jeito; o Matheus espera
    # (coçar a nuca de perfil foi testado: o braço erguido passava na frente do rosto nos dois lados)
    Pc, sm, sr = _dupla(tl, mt_rosto="curioso", rf_rosto="pensativo")
    yr = DUO_RF[1]
    k = janela(tl, 0.7, 3.2, 0.5, 0.5)
    olhar(sr, 0.0, 0.45 * k)

    def fr(s):
        kk = janela(s, 0.7, 3.2, 0.5, 0.5)
        p = pose(RF, "perfil", s, cabeca=7 + 7 * kk, tronco=2.0 * kk, braco_d=-3 - 4 * kk, antebraco_d=-10 - 26 * kk,
                 braco_e=-3, antebraco_e=-10)
        p["dedos_d"] = RF.G.mao("aberta" if math.sin(s * 3.4) > 0.2 else "relaxada") if kk > 0.5 else p.get("dedos_d")
        return p
    sr["fpose"] = fr
    sm["fpose"] = lambda s: pose(MT, "perfil", s, braco_d=-4, antebraco_d=-14, braco_e=-3, antebraco_e=-10, tronco=1.5 * math.sin(s * 1.6))
    c = cam(Pc, lambda s: (CAL_X + 0.15 * suave(min(1.0, s / d)), 8.05 + 0.25 * suave(min(1.0, s / d)), 1.25), tl, d, 1.45, 1.58, yf=0.46)
    return dict(placa="CEN_calcada", cam=c, atores=[sm, sr], hora="manha", foco_ator=1)


def P20(tl, d):   # "O poder de Matheus não apareceu por acaso.": insert do pulso: o relógio acende ciano
    def ins(t):
        k = sv((tl - 0.6) / 0.6) * (0.88 + 0.12 * math.sin(tl * 5))
        return G3.relogio_close(tl, k_aceso=k, branco=0.0, zoom=1.0 + 0.16 * saida(tl / d))
    return dict(insert=ins, relogio_fx=1)


def _chuva(est, tl, parado=None, k=1.0):
    fx(est, lambda cv, X: G4.chuva(cv, tl, k, parado=parado))
    return est


def _bola_pos(tl, T=0.62):
    f = (tl % T) / T; return abs(math.cos(math.pi * f))     # 1 = na mão, 0 = no chão


def P21(tl, d):   # "Tudo começou quando ele sofreu…": lembrança, noite de chuva: o Matheus criança quica uma bola na calçada
    Pc = placa("BAN_perfil"); v = vista_de(Pc, (-1, 0))
    st = ator(tr(MC, Pc, CRI, v, direcao_tela(Pc, (0, 1, 0)), "sorriso"), tl)
    st["fpose"] = lambda s: pose(MC, v, s, braco_d=14 + 6 * _bola_pos(s), antebraco_d=-8, braco_e=-8, antebraco_e=-14, cabeca=6)
    c = cam(Pc, (CRI[0], CRI[1], 0.8), tl, d, 1.55, 1.7, yf=0.5)
    est = dict(placa="BAN_perfil", cam=c, atores=[st], hora="ambar_noite", memoria=1.0, memoria_noite=True)

    def bola_(cv, X):
        (mx, my), u = X.mao(0, "d"); _, yc = X.tela((CRI[0], CRI[1], 0.15)); r = 0.11 / _u(MC) * u
        h = _bola_pos(tl); y = yc - r + (my + r * 1.2 - (yc - r)) * h
        G4.bola(cv, mx, y, r, giro=tl * 300)
        if h < 0.12:
            G4.respingos(cv, mx, yc, u * 0.6, tl, 0.8)
    fx(est, bola_)
    _chuva(est, tl)
    return est


def P22(tl, d):   # rajada 1 ("…um acidente misterioso…"): a bola escapa e rola para a rua; faróis acendem ao fundo
    Pc = placa("BAN_calcada"); dl = direcao_tela(Pc, (-1, 0, 0)); pc = (5.15, 12.4, 0.15)
    st = ator(tr(MC, Pc, pc, "perfil", dl, "preocupacao"), tl)
    st["fpose"] = lambda s: alcancar(MC, "perfil", s, "d", (0.9, -(MC.altura_H * 0.42)), k=sv((s - 0.15) / 0.3))
    olhar(st, 0.3, 0.4)
    xb = 4.55 - 2.6 * saida(cl(tl / 1.15)); zb = 0.15 + 0.11 + (0.12 * abs(math.sin(tl * 9)) * (1 - tl) if xb > 3.9 else 0.0)
    if xb <= 3.9:
        zb = 0.11 + 0.02
    c = cam(Pc, (3.9, 12.5, 0.7), tl, d, 1.55, 1.72, yf=0.5)
    est = dict(placa="BAN_calcada", cam=c, atores=[st], hora="ambar_noite", memoria=1.0, memoria_noite=True)

    def bola_(cv, X):
        x, y = X.tela((xb, 12.15, zb)); _, y1 = X.tela((xb, 12.15, zb + 0.22)); G4.bola(cv, x, y, abs(y - y1) / 2, giro=-tl * 500)
    fx(est, bola_)
    est["fx_pos"] = [lambda cv, X: farois_tela(cv, *X.tela((1.6, -4.0, 0.7)), 26, sv((tl - 0.55) / 0.2), tl)]
    _chuva(est, tl)
    return est


def P23(tl, d):   # rajada 2 ("…ainda criança."): a criança corre atrás da bola e vira para os faróis (susto); crash-zoom
    Pc = placa("BAN_perfil"); TS = 0.6
    if tl < TS:
        trj = andando(MC, Pc, (4.35, 10.45, 0.15), (-1, -0.12, 0), tl, "preocupacao", tipo="correr", mult=0.9, dur=TS)
        st = ator(trj, tl)
    else:
        trj = andando(MC, Pc, (4.35, 10.45, 0.15), (-1, -0.12, 0), TS, "preocupacao", tipo="correr", mult=0.9, dur=TS)
        p_ = trj.estado(TS)["pos"]; dy = direcao_tela(Pc, (0, -1, 0))
        t2 = tr(MC, Pc, p_, "frente", dy, "medo"); t2.faz(tipo="virar", t0=TS + 0.02, vistas=["frente", "tres_quartos"], passo=0.12, direcao=dy)
        st = ator(t2, tl)
        st["fpose"] = lambda s: recuar(MC, st["vista"], s, sv((s - TS) / 0.25))
    p = V(st["pos"], float)
    c = cam(Pc, (p[0], p[1], 0.95), tl, d, 1.9, 2.5, yf=0.45, curva=lambda x: sv((x * d - TS) / 0.25))
    est = dict(placa="BAN_perfil", cam=c, atores=[st], hora="ambar_noite", memoria=1.0, memoria_noite=True, susto=True)
    lado = direcao_tela(Pc, (0, -1, 0))
    est["fx_pos"] = [lambda cv, X: farois_tela(cv, OW * (0.5 + 0.55 * lado), OH * 0.47, 120, 0.5 + 0.5 * sv((tl - TS) / 0.4), tl)]
    _chuva(est, tl)
    return est


T_GELO = 0.0


def P24(tl, d):   # "Naquele dia, uma pessoa desconhecida…": tudo congela; gotas paradas no ar; a figura entra na luz dos faróis
    Pc = placa("BAN_perfil"); dy = direcao_tela(Pc, (0, -1, 0))
    sc = ator(tr(MC, Pc, (3.05, 10.38, 0.15), "tres_quartos", dy, "preocupacao"), 0.0)
    _ator_fixo(sc, recuar(MC, "tres_quartos", 1.0, 1.0))
    trj = andando(MI, Pc, (3.25, 11.35, 0.15), (0, -1, 0), tl, "neutro", mult=0.75, dur=1.4)
    si = ator(trj, tl)
    c = cam(Pc, (3.15, 11.0, 0.95), tl, d, 1.25, 1.45, yf=0.47, curva=lambda x: sv((x * d - 0.6) / (d - 0.6)))
    est = dict(placa="BAN_perfil", cam=c, atores=[sc, si], hora="ambar_noite", memoria=1.0, memoria_noite=True, foco_ator=1)
    est["fx_pos"] = [lambda cv, X: farois_tela(cv, OW * (0.5 + 0.6 * dy), OH * 0.5, 130, 1.0, 0.0)]
    _chuva(est, tl, parado=T_GELO)
    return est


def P25(tl, d):   # "…salvou sua vida…": a figura puxa a criança para a calçada; o carro passa borrado
    Pc = placa("BAN_calcada"); TS = 0.7
    tc = andando(MC, Pc, (2.95, 12.45, 0.15), (1, 0, 0), tl, "preocupacao", tipo="correr", mult=1.0, dur=TS)
    ti = andando(MI, Pc, (2.45, 12.55, 0.15), (1, 0, 0), tl, "neutro", tipo="correr", mult=1.0, dur=TS, fase0=0.25)
    sc = ator(tc, tl); si = ator(ti, tl + 0.25)
    xc = float(V(sc["pos"])[0]); xi = float(V(si["pos"])[0])
    si_pose = si["pose"]
    si["pose"] = _segura(MI, si_pose, xi, "d", _ponto_de(MC, sc["pose"], xc, ("ombro", "e"), frente=1), 1.0, mao="aberta", frente=1)
    si["sem_vivo"] = True
    c = cam(Pc, (3.6, 12.5, 0.8), tl, d, 1.45, 1.55, yf=0.5)
    est = dict(placa="BAN_calcada", cam=c, atores=[sc, si], hora="ambar_noite", memoria=1.0, memoria_noite=True, borrao=True,
               tremida=(0.15, 0.55), tremida_forca=0.9)
    carro_cena(est, Pc, (1.35, 3.0 + 15.0 * tl, 0.15), 90, tl, borrao=22, farol=1.0)
    _chuva(est, tl)
    return est


def P26(tl, d):   # "…e deixou algo dentro dele:": close: a mão da figura na testa da criança; uma luz ciano entra
    Pc = placa("BAN_perfil"); dl = direcao_tela(Pc, (0, 1, 0)); yc, yi = 10.55, 9.92
    sc = ator(tr(MC, Pc, (CRI[0], yc, 0.15), "perfil", -dl, "curioso"), tl)
    fc = lambda s: pose(MC, "perfil", s, braco_d=-3, antebraco_d=-8, braco_e=-2, antebraco_e=-6, cabeca=-4)
    sc["fpose"] = fc
    si = ator(tr(MI, Pc, (CRI[0], yi, 0.15), "perfil", dl, "neutro"), tl + 0.3)
    k = sv((tl - 0.2) / 0.55)
    si["fpose"] = lambda s: _media(lambda q: _segura(MI, pose(MI, "perfil", q, braco_e=-3, antebraco_e=-10, cabeca=10), yi, "d",
                                                     _ponto_de(MC, fc(tl), yc, ("testa", None), frente=-1), k, mao="aberta", frente=1), s)
    if sc["rosto"]:
        e = dict(sc["rosto"]); e["abertura_olho"] = 1 - 0.6 * sv((tl - 1.0) / 0.4); sc["rosto"] = e
    c = cam(Pc, (CRI[0], (yc + yi) / 2, 1.15), tl, d, 2.0, 2.4, yf=0.45)
    est = dict(placa="BAN_perfil", cam=c, atores=[sc, si], hora="ambar_noite", memoria=1.0, memoria_noite=True, foco_ator=0)
    est["fx_pos"] = [lambda cv, X: G4.luz_testa(cv, *X.mao(1, "d")[0], X.mao(1, "d")[1] * 1.4, tl, sv((tl - 0.75) / 1.1))]
    _chuva(est, tl, k=0.7)
    return est


def P27(tl, d):   # "…a capacidade de enxergar…": super close do olho da criança: a íris acende ciano com o anel
    def ins(t):
        img = GM.olho_close(tl, abertura=1.0, susto=False, ciano=sv((tl - 0.25) / 0.6), mergulho=0.25 * sv((tl - 0.9) / 0.6))
        img = G4.ambar(img, tl, 0.45, noite=True)
        s, cv = GM._surf(img)
        GM.anel_toque(cv, OW * 0.5, OH * 0.47, 260, tl, sv((tl - 0.35) / 0.6))
        return GF.snap(s)
    return dict(insert=ins)


def P28(tl, d):   # "…possibilidades do futuro.": corte casado: o olho da criança vira o do Matheus de hoje; abre para o close
    if tl < 0.6:
        return dict(insert=lambda t: GM.olho_close(1.6 + tl, abertura=1.0, susto=False, ciano=1.0 - sv(tl / 0.55), mergulho=0.25 - 0.25 * sv(tl / 0.55)))
    s = tl - 0.6
    est, st, Pc = _close(s, MT, "preocupacao", 2.7, 1.8, d - 0.6)
    return est


# ============================================================ SEQUÊNCIA 5: "Foi planejado?"
def P29(tl, d):   # "Matheus ficou assustado e perguntou:": close (susto): olha as próprias mãos; tremida leve
    est, st, Pc = _close(tl, MT, "medo", 1.6, 1.78, d)
    e = dict(st["rosto"] or {}); e.update(suor=sv(tl / 0.5)); st["rosto"] = e
    st["fpose"] = lambda s: olhar_maos_ik(MT, "frente", s, sv((s - 0.2) / 0.45))
    est["tremida"] = (0.0, 0.7); est["tremida_forca"] = 0.4; est["susto"] = True
    return est


def P30(tl, d):   # "Então quer dizer que tudo isso foi planejado?": por cima do ombro do Rafael: o Matheus fala com as mãos abertas
    est, st = _ots(tl, d, RF, MT, "preocupacao", 1.34, 1.55, fala=True,
                   fpose=lambda s: explica(MT, "frente", s, s, 0.9 * sv((s - 0.1) / 0.4), fase=1.1))
    return est


def P31(tl, d):   # "Rafael respondeu:": o Rafael balança a cabeça devagar
    Pc = placa("CEN_medio")
    st = ator(tr(RF, Pc, MED, "tres_quartos", 1, "pensativo"), tl)
    olhar(st, 0.45 * math.sin(tl * 5.0) * janela(tl, 0.2, d - 0.2, 0.2, 0.3), 0.15)
    st["fpose"] = lambda s: pose(RF, "tres_quartos", s, cabeca=1.8 * math.sin(s * 5.0) * janela(s, 0.2, d - 0.2, 0.2, 0.3),
                                 braco_d=10, antebraco_d=16, braco_e=-10, antebraco_e=-18)
    c = cam(Pc, (MED[0], MED[1], 1.4), tl, d, 1.95, 2.1, yf=0.45)
    return dict(placa="CEN_medio", cam=c, atores=[st], hora="manha")


def P32(tl, d):   # "Não exatamente.": close do Rafael falando
    est, st, Pc = _rf_close(tl, d, "preocupacao", 1.8, 2.0)
    st["fala"] = True
    return est


def P33(tl, d):   # "Mas existe uma coisa que tu ainda não sabe...": o Rafael chega mais perto e baixa a voz; ×4,0
    Pc, sm, sr = _dupla(tl, mt_rosto="curioso", rf_rosto="preocupacao")
    trj = andando(RF, Pc, (CAL_X, DUO_RF[1], 0.15), (0, -1, 0), tl, "preocupacao", mult=0.55, t0=0.25, dur=0.45)
    sr = ator(trj, tl + 0.9); sr["fala"] = True
    k = sv((tl - 0.6) / 0.5)
    sr["fpose"] = lambda s: pose(RF, "perfil", s, braco_d=-5, antebraco_d=-22, braco_e=-3, antebraco_e=-12, tronco=7 * k, cabeca=5 * k)
    sm["fpose"] = lambda s: pose(MT, "perfil", s, braco_d=-4, antebraco_d=-14, braco_e=-3, antebraco_e=-10, cabeca=-6 * sv((s - 0.9) / 0.5))
    c = cam(Pc, (CAL_X, 8.0, 1.5), tl, d, 1.55, 2.45, yf=0.45, curva=suave)
    return dict(placa="CEN_calcada", cam=c, atores=[sm, sr], hora="manha", foco_ator=1)


# ============================================================ SEQUÊNCIA 6: a outra visão (a máquina)
LIGADA = (0.8, (1.0, 1.0, 1.0)); SOBRE = (1.15, (1.0, 0.25, 0.18))   # 1,25 estourava o núcleo em branco dentro da visão


def _maq(tl, placa_, alvo, z0, z1, d, efeito=LIGADA, visao="medo", curva=None, atores=None, yf=0.45):
    Pc = placa(placa_)
    c = cam(Pc, alvo, tl, d, z0, z1, yf=yf, curva=curva)
    w, cor = efeito
    est = dict(placa=placa_, cam=c, atores=atores or [], hora="maq", efeito=(w * (0.92 + 0.08 * math.sin(tl * 6.3)), cor), prof_objs=6.0)
    if visao:
        est["visao"] = visao
    return est, Pc


def _aneis_luz(est, tl, vel=1.0, cor=GM.CIANO, k=1.0):
    """Os anéis da máquina 'girando': um trecho de luz corre por cada anel (projetado do mundo)."""
    def f(cv, X):
        for j, (R, z, v0) in enumerate(((2.9, 4.2, 0.0), (3.5, 6.8, 2.1), (2.6, 9.4, 4.0))):
            a0 = v0 + tl * vel * (1.2 + 0.3 * j) * (1 if j % 2 == 0 else -1)
            pts = [X.tela((MAQ[0] + R * math.cos(a0 + q * 0.06), MAQ[1] + R * math.sin(a0 + q * 0.06), z)) for q in range(14)]
            path = skia.Path(); path.moveTo(*pts[0])
            for p_ in pts[1:]:
                path.lineTo(*p_)
            g = GF.borda(cor, 14, 0.5 * k); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9)); cv.drawPath(path, g)
            cv.drawPath(path, GF.borda(0xFFEFFFFF, 4, 0.85 * k))
    fx(est, f)
    return est


def _energia_cabos(est, tl, k=1.0, vel=1.6, cor=GM.CIANO, nucleo=True):
    def f(cv, X):
        if nucleo:
            G4.energia(cv, [X.tela((MAQ[0], MAQ[1], z)) for z in (2.2, 5.0, 8.0, 11.0)], tl, k, cor, vel, 3, 1.3)
        for j in range(7):
            a = j / 7 * math.tau + 0.3; r1 = 4.6 + 0.8 * GM._hash(j, 3)
            pts = [X.tela((MAQ[0] + (1.1 + (r1 - 1.1) * q) * math.cos(a), MAQ[1] + (1.1 + (r1 - 1.1) * q) * math.sin(a),
                           12.4 + 1.4 * q - 0.6 * math.sin(math.pi * q))) for q in (0.0, 0.25, 0.5, 0.75, 1.0)]
            G4.energia(cv, pts, tl + 0.13 * j, k, cor, vel, 2, 0.9)
    fx(est, f)
    return est


def P34(tl, d):   # "Naquele instante,": insert: o relógio acende ciano de repente (crash-zoom)
    return dict(insert=lambda t: G3.relogio_close(tl, k_aceso=1.0 if tl > 0.1 else 0.15, zoom=1.12 + 0.12 * saida(tl / d)), relogio_fx=1)


def P35(tl, d):   # "…Matheus começou a ter outra visão.": super close do olho; anel ciano e onda; mergulho na pupila
    def ins(t):
        img = GM.olho_close(tl, abertura=volta(tl / 0.25), susto=False, ciano=sv((tl - 0.15) / 0.5), mergulho=0.9 * sv((tl - 1.15) / (d - 1.15)))
        img = GM.onda(img, 0.75 * janela(tl, 0.25, 1.2, 0.15, 0.4))
        s, cv = GM._surf(img); GM.anel_toque(cv, OW * 0.5, OH * 0.47, 260, tl, sv((tl - 0.2) / 0.6)); return GF.snap(s)
    return dict(insert=ins)


def P36(tl, d):   # "A cidade estava destruída novamente.": a visão azul: o centro destruído de cima dos telhados
    Pc = placa("DES_alto")
    c = cam(Pc, (0.3 * math.sin(tl * 0.8), 31.0, 4.0 + 0.4 * math.sin(tl * 0.6)), tl, d, 1.12, 1.22, yf=0.5)
    est = dict(placa="DES_alto", cam=c, atores=[], hora="des", visao="medo", prof_objs=40.0)
    _des_fx(est, tl)
    return est


def P37(tl, d):   # "Mas dessa vez ele viu…": dentro da visão, o Matheus anda nos escombros; o asfalto racha com luz ciano
    Pc = placa("DES_lado"); vt = visao_t(tl)
    trj = andando(MT, Pc, (1.4, 20.75, 0.15), (0, 1, 0), vt, "preocupacao", mult=0.8)
    st = ator(trj, vt)
    olhar(st, 0.2, 0.5 * sv((tl - 0.5) / 0.4))
    c = cam(Pc, lambda s: V(trj.estado(s)["pos"], float) + [0.4, 0.55, 0.95], vt, d * 0.7, 1.45, 1.52, yf=0.48)
    est = dict(placa="DES_lado", cam=c, atores=[st], hora="des", visao="medo")
    fx(est, lambda cv, X: G4.racha_luz(cv, *X.tela((1.55, 22.55, 0.15)), abs(X.tela((1.55, 22.55, 0.15))[1] - X.tela((1.55, 22.55, 1.15))[1]),
                                       sv((tl - 0.35) / 0.9), tl))
    _des_fx(est, tl, fumaca=0.6)
    return est


def P38(tl, d):   # "…o que realmente provocava a tragédia.": a câmera mergulha pela rachadura e atravessa o chão
    return dict(insert=lambda t: G4.atravessa_chao(tl, sv(tl / d) * 0.92 + 0.08 * (tl / d)), visao="medo")


def P39(tl, d):   # "Era uma enorme máquina…": revelação de baixo: o núcleo gigante na gaiola; tilt para cima
    est, Pc = _maq(tl, "MAQ_baixo", lambda s: (MAQ[0], MAQ[1], 3.2 + 5.0 * suave(min(1.0, s / d))), 1.08, 1.0, d)
    _aneis_luz(est, tl); _energia_cabos(est, tl, 0.7, nucleo=True)
    return est


def P40(tl, d):   # "…escondida debaixo da cidade,": plano geral da câmara; pull-out
    est, Pc = _maq(tl, "MAQ_geral", (0.0, 19.0, 5.0), 1.3, 1.05, d)
    _aneis_luz(est, tl, 0.8); _energia_cabos(est, tl, 0.5)
    return est


def P41(tl, d):   # rajada 1 ("…que estava causando…"): a energia sobe pelos cabos até o teto
    est, Pc = _maq(tl, "MAQ_baixo", (MAQ[0], MAQ[1], 9.5), 1.12, 1.2, d, efeito=(1.0, (1.0, 1.0, 1.0)))
    _aneis_luz(est, tl, 1.6); _energia_cabos(est, tl, 1.0, vel=2.6)
    return est


def P42(tl, d):   # rajada 2 ("…explosões…"): em cima, a cidade: uma explosão
    est = _explosao_est(tl, "INT_alto", 1.15, 1.22, 0.0)
    est["tremida"] = (0.02, 0.5); est["tremida_forca"] = 1.0
    return est


def P43(tl, d):   # rajada 3 ("…e apagões."): a cidade dos telhados apaga bairro por bairro
    Pc = placa("INT_alto")
    c = cam(Pc, (0.0, 31.0, 4.0), tl, d, 1.12, 1.16, yf=0.5)
    return dict(placa="INT_alto", cam=c, atores=[], hora="crep", visao="medo", prof_objs=40.0, apagao=sv((tl - 0.05) / (d - 0.25)))


def _operador(Pc, tl, P=None, vista=None, pos=CON_OP, rosto="exausto"):
    P = P or MV; v = vista or vista_de(Pc, (0, 1))
    st = ator(tr(P, Pc, pos, v, direcao_tela(Pc, (0, 1, 0)), rosto), tl)
    return st, v


def P44(tl, d):   # "E diante dela estava…": por cima do ombro de alguém de costas no console, com a máquina à frente
    est, Pc = _maq(tl, "MAQ_ots", (0.0, 14.5, 1.75), 1.25, 1.42, d)
    st, v = _operador(Pc, tl, rosto=None)
    st["fpose"] = lambda s: pose(MV, v, s, braco_d=16 + 4 * math.sin(s * 2.2), antebraco_d=20, braco_e=-16 - 4 * math.sin(s * 1.7 + 1), antebraco_e=-20, cabeca=5)
    est["atores"] = [st]; est["foco_m"] = None
    _aneis_luz(est, tl, 0.9); _telas_console(est, tl)          # as telas brancas da placa ganham os futuros (sem isso estouram)
    return est


def P45(tl, d):   # "…seu próprio eu do futuro!": a figura vira: o Matheus do futuro, o rosto iluminado de ciano; crash-zoom
    Pc = placa("MAQ_ots"); TV = 0.3
    trj = tr(MV, Pc, CON_OP, "costas", direcao_tela(Pc, (1, 0, 0)), "exausto")
    trj.faz(tipo="virar", t0=TV, vistas=["costas", "tres_quartos", "frente"], passo=0.16, direcao=direcao_tela(Pc, (1, 0, 0)))
    st = ator(trj, tl)
    kz = sv((tl - 0.85) / 0.16)
    est, _ = _maq(tl, "MAQ_ots", (CON_OP[0], CON_OP[1], AE.altura(MV) * (0.8 + 0.06 * kz)), 1.3, 1.3, d, atores=[st])
    est["cam"] = cam(Pc, (CON_OP[0], CON_OP[1], AE.altura(MV) * (0.8 + 0.06 * kz)), tl, d, 1.3 + 1.25 * kz, 1.3 + 1.4 * kz, yf=0.43)
    fx(est, lambda cv, X: GM.luz_rosto(cv, *X.cabeca(0, 0.1, -0.1)[:2], X.cabeca(0)[2] * 1.4, 0.85 * sv((tl - 0.45) / 0.4)))
    _telas_console(est, tl)
    return est


def P46(tl, d):   # "Matheus entendeu tudo.": close do Matheus jovem dentro da visão (susto); a compreensão no rosto
    # atrás do console (MAQ_ots): ele de 3/4 para a câmera, a máquina e o velho atrás (na escada a câmera olha para cima e o corta)
    pos = (0.6, 11.3, 0.0)
    est, Pc = _maq(tl, "MAQ_ots", (pos[0], pos[1], 1.4), 1.0, 1.0, d); v = vista_de(Pc, (0.35, -1.0))
    st = ator(tr(MT, Pc, pos, v, direcao_tela(Pc, (0.35, -1.0, 0)), "medo"), tl)
    st["rosto"] = MT.A.rosto_com_piscada("medo" if tl < 1.0 else "preocupacao", tl)
    est["atores"] = [st]; est["susto"] = True; est["foco_ator"] = 0
    est["cam"] = cam(Pc, (pos[0], pos[1], pos[2] + AE.altura(MT) * 0.86), tl, d, 2.0, 2.35, yf=0.42)
    fx(est, lambda cv, X: GM.luz_rosto(cv, *X.cabeca(0, 0.3, 0.0)[:2], X.cabeca(0)[2] * 1.3, 0.6))
    _telas_console(est, tl)
    return est


# ============================================================ SEQUÊNCIA 7: controlar tudo
CY = 13.2


def _telas_console(est, tl, k_red=0.0, troca=None, alto=True):
    """O conteúdo das telas do console (molduras ovais com futuros), projetado nas telas da placa; atrás do operador."""
    def f(cv, X):
        imgs = [foto(p, 1.0, cru=True) for p in TELAS]       # só na hora de desenhar (o estado fica leve para o pré-QA)
        i = 0
        for k in range(6):
            x = -2.1 + k * 0.84; yy = CY + 0.575
            q = [X.tela((x - 0.33, yy, 1.7)), X.tela((x + 0.33, yy, 1.7)), X.tela((x + 0.33, yy, 1.1)), X.tela((x - 0.33, yy, 1.1))]
            kr = max(k_red, troca[1] if troca and troca[0] == i else 0.0)
            G4.tela_conteudo(cv, q, tl, i, kr, imgs[i % len(imgs)]); i += 1
        if alto:
            for k in range(4):
                x = -1.6 + k * 1.05; yy = CY + 0.725
                q = [X.tela((x - 0.41, yy, 2.55)), X.tela((x + 0.41, yy, 2.55)), X.tela((x + 0.41, yy, 1.9)), X.tela((x - 0.41, yy, 1.9))]
                kr = max(k_red, troca[1] if troca and troca[0] == i else 0.0)
                G4.tela_conteudo(cv, q, tl, i, kr, imgs[(i + 1) % len(imgs)]); i += 1
    obj(est, f)
    return est


def _controles(P, v, s, k=1.0, fase=0.0):
    """Mãos nos controles da mesa: antebraços à frente (escorço), cada mão no seu tempo."""
    a = 5 * math.sin(s * 3.1 + fase); b = 5 * math.sin(s * 2.6 + fase + 1.4)
    if v == "perfil":
        return pose(P, v, s, braco_d=-38 * k + a, antebraco_d=-52 * k, braco_e=-34 * k + b, antebraco_e=-56 * k, cabeca=7, tronco=4)
    return pose(P, v, s, braco_d=18 + a, antebraco_d=24, braco_e=-18 - b, antebraco_e=-24, cabeca=6)


def P47(tl, d):   # "Seu eu do futuro havia tentado controlar…": no console, o velho mexe nos controles; as telas com os futuros
    est, Pc = _maq(tl, "MAQ_console", lambda s: (-0.5 + 1.0 * suave(min(1.0, s / d)), CY, 1.5), 1.3, 1.42, d)
    st, v = _operador(Pc, tl, rosto="exausto")
    st["fpose"] = lambda s: _controles(MV, v, s)
    est["atores"] = [st]
    _telas_console(est, tl)
    return est


def P48(tl, d):   # "…cada acontecimento,": insert das telas: ovais com cenas dos EPs 1 e 2 piscando
    return dict(insert=lambda t: G4.parede_telas(tl, [foto(p, 1.0, cru=True) for p in TELAS], zoom=1.0 + 0.14 * saida(tl / d)), visao="medo")


ALAV_OP = (2.95, 12.48, 0.0)


def _lever_draw(est, idx_ator, lado, ang_fn=None, cor_luz=0.0):
    """A alavanca: do topo do pedestal até a mão de quem a segura (fica sempre presa à mão)."""
    def f(cv, X):
        bx, by = X.tela(ALAV); (mx, my), u = X.mao(idx_ator, lado)
        cv.drawLine(bx, by, mx, my, GF.borda(0xFF8C939C, max(3.0, u * 0.09)))
        cv.drawLine(bx, by, mx, my, GF.borda(0xFFD6DCE2, max(1.0, u * 0.025), 0.7))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(bx - u * 0.3, by - u * 0.1, u * 0.6, u * 0.2), u * 0.05, u * 0.05), GF.pt(0xFF3A3F47))
        cv.drawCircle(mx, my, u * 0.14, GF.pt(0xFFC8392C))
        if cor_luz > 0:
            g = GF.pt(G4.VERMELHO, 0.6 * cor_luz); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, u * 0.3)); cv.drawCircle(bx, by, u * 0.25, g)
    fx(est, f)


def _na_alavanca(P, Pc, tl, rosto, puxa, fase=0.0):
    """De perfil diante do pedestal da alavanca: a mão no punho (empurra = 0, puxa = 1)."""
    v = "perfil"; st = ator(tr(P, Pc, ALAV_OP, v, direcao_tela(Pc, (0, 1, 0)), rosto), tl)
    u = _u(P)

    def fp(s):
        p = pose(P, v, s, braco_e=-6, antebraco_e=-30, tronco=4 - 10 * puxa(s), cabeca=4)
        alvo = ((0.62 - 0.32 * puxa(s)) / u, -(1.5 - 0.22 * puxa(s)) / u)
        f = ik_estavel(P, v, p, "d", alvo); p["braco_d"], p["antebraco_d"] = f["braco_d"], f["antebraco_d"]; p["dedos_d"] = P.G.mao("punho"); return p
    st["fpose"] = fp
    return st


def P49(tl, d):   # "…mudar cada destino…": o velho empurra uma alavanca; uma oval troca de cor
    # de lado (MAQ_lado): no MAQ_console a alavanca fica fora da placa; as telas do console ficam de lado, ao fundo
    est, Pc = _maq(tl, "MAQ_lado", (2.95, 12.6, 1.15), 2.2, 2.45, d)
    st = _na_alavanca(MV, Pc, tl, "exausto", lambda s: -0.35 * sv((s - 0.35) / 0.5))
    est["atores"] = [st]
    _lever_draw(est, 0, "d")
    return est


def P50(tl, d):   # "…e impedir todos os problemas.": o núcleo pulsa mais forte e os anéis aceleram
    w = 0.8 + 0.45 * sv(tl / d) + 0.15 * math.sin(tl * (8 + 10 * tl / d))
    # do alto (MAQ_geral): no MAQ_nucleo o núcleo enche o quadro e estoura em branco
    est, Pc = _maq(tl, "MAQ_geral", (0.0, 19.0, 6.5), 1.2, 1.42, d, efeito=(w, (1.0, 1.0, 1.0)))
    _aneis_luz(est, tl * (1 + 1.2 * tl / d), 1.4); _energia_cabos(est, tl, 0.9, vel=2.2)
    return est


def P51(tl, d):   # "Mas, ao tentar controlar tudo, acabou provocando…": sobrecarga: vermelho, faíscas; o velho segura o console
    k = sv((tl - 0.3) / 0.8)
    est, Pc = _maq(tl, "MAQ_lado", (-1.5, 12.9, 1.35), 1.5, 1.75, d,
                   efeito=(0.8 + 0.4 * k, (1.0, 1.0 - 0.75 * k, 1.0 - 0.82 * k)), visao="medo")
    pos = (-1.6, 12.42, 0.0); dl = direcao_tela(Pc, (0, 1, 0))
    st = ator(tr(MV, Pc, pos, "perfil", dl, "esforco"), tl)
    st["rosto"] = MV.A.rosto_com_piscada("exausto" if tl < 0.6 else "esforco", tl)

    def fp(s):
        p = pose(MV, "perfil", s, tronco=8 + 2 * math.sin(s * 5) * k, cabeca=4)
        for l, dy in (("d", 0.0), ("e", 0.05)):
            p = _segura(MV, p, pos[1], l, (12.97 + dy, 1.03), 1.0, mao="punho", frente=1)
        return p
    st["fpose"] = lambda s: _media(fp, s, 0.3)
    est["atores"] = [st]
    for i, x in enumerate((-1.26, 0.42, -2.1)):
        fx(est, (lambda x_, i_: (lambda cv, X: G4.faiscas(cv, *X.tela((x_, CY + 0.55, 1.4)), 60, tl + i_ * 0.3, k * janela(tl, 0.4 + 0.5 * i_, 9, 0.1, 0.1), semente=5 + i_)))(x, i))
    est["tremida"] = (0.3, d); est["tremida_forca"] = 0.25 + 0.6 * sv(tl / d)
    est["giroflex"] = sv((tl - 1.6) / 0.4)
    return est


def P52(tl, d):   # "…justamente a destruição que queria evitar.": uma onda de energia sobe e vira o centro destruído (fusão)
    est, Pc = _maq(tl, "MAQ_geral", (0.0, 19.0, 5.0), 1.12, 1.05, d, efeito=SOBRE)
    _aneis_luz(est, tl, 2.0, cor=G4.VERMELHO)
    cx, cy = OW * 0.5, OH * 0.45
    est["pos_final"] = [lambda img: G2.onda_choque(img, cx, cy, tl, vel=1300.0, larg=70.0, forca=28.0) if tl < 1.6 else img]
    des = dict(placa="DES_alto", cam=cam(placa("DES_alto"), (0.0, 31.0, 4.0 + 1.0 * saida(tl / d)), tl, d, 1.2, 1.1, yf=0.5),
               atores=[], hora="des", prof_objs=40.0)
    _des_fx(des, tl)
    est["mistura"] = (des, sv((tl - 0.9) / 0.8))
    return est


# ============================================================ SEQUÊNCIA 8: a escolha e a descida
def P53(tl, d):   # "Matheus percebeu que precisava fazer diferente.": clarão de saída: o centro, de manhã; ofegante, olha o relógio
    Pc = placa("CEN_medio")
    st = ator(tr(MT, Pc, MED, "tres_quartos", 1, "preocupacao"), tl, relogio=0.12)
    # uma curva só (sem trocar de função no meio): ofegante (tronco lento) e a mão sobe até o relógio
    kr = sv((tl - 0.9) / 0.5); olhar(st, 0.55 * kr, -0.12 * kr)          # os olhos vão para o pulso

    def _rel(s_):
        p = maos_forma(MT, "tres_quartos", s_, {"e": (76, 8)}, sv((s_ - 0.9) / 0.5), mao="relaxada", palma=False, cabeca=8 * sv((s_ - 0.9) / 0.5))
        p["tronco"] = 2.2 * math.sin(s_ * 5.5) * (1 - 0.6 * sv((s_ - 0.9) / 0.5))
        if s_ > 1.0:                                                      # punho solto, o dorso (o mostrador) para a câmera: não lê como aceno
            p["dedos_e"] = MT.G.mao("punho"); p["mao_vista_e"] = "dorso"
        return p
    st["fpose"] = lambda s: _media(_rel, s, 0.25)
    c = cam(Pc, (MED[0], MED[1], 1.38), tl, d, 1.85, 2.1, yf=0.45)
    return dict(placa="CEN_medio", cam=c, atores=[st], hora="manha", clarao=(0.0, 0.05), clarao_saida=0.35)


def _mao_cobre(cv, k, t):
    """A outra mão cobrindo o relógio (vem da direita): palma e dedos, na pele do Matheus."""
    if k <= 0:
        return
    x = OW * (1.25 - 0.62 * sv(k)); y = OH * 0.47
    pele, som = 0xFFC98A5E, 0xFFA96C44
    cv.save(); cv.translate(x, y); cv.rotate(-18)
    cv.drawRect(skia.Rect.MakeLTRB(160, -170, 1200, 170), GF.pt(0xFF7A2A30))                       # a manga vinho
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-260, -200, 220, 200), 170, 170), GF.pt(pele))
    for i in range(4):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-470, -185 + i * 96, -180, -105 + i * 96), 42, 42), GF.pt(pele))
        cv.drawLine(-430, -108 + i * 96, -200, -108 + i * 96, GF.borda(som, 7, 0.7))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-468, -176 + i * 96, -430, -134 + i * 96), 16, 16), GF.pt(0xFFF0D6C4, 0.75))
    cv.drawRect(skia.Rect.MakeLTRB(-260, 80, 220, 200), GF.pt(som, 0.6))
    cv.restore()


def P54(tl, d):   # "Em vez de tentar prever cada detalhe,": o relógio tenta acender; ele cobre com a outra mão e o anel se fecha
    def ins(t):
        kc = sv((tl - 0.75) / 0.45)
        ka = sv((tl - 0.1) / 0.45) * (1 - kc)
        img = G3.relogio_close(tl, k_aceso=0.8 * ka, zoom=1.05 + 0.1 * saida(tl / d))
        s, cv = GM._surf(img)
        a = math.radians(-28); cx = OW / 2 + 35 * math.cos(a); cy = OH * 0.5 + 35 * math.sin(a)
        GM.anel_toque(cv, cx, cy, 240, tl, 0.9 * ka)
        _mao_cobre(cv, kc, tl)
        return GF.snap(s)
    return dict(insert=ins, relogio_fx=1)


def P55(tl, d):   # "…decidiu confiar nas próprias escolhas…": close (decisão); olha para o Rafael e acena com a cabeça; ×4,0
    est, st, Pc = _close(tl, MT, "determinado", 2.1, 3.6, d)
    olhar(st, 0.45 * sv((tl - 0.7) / 0.3), 0.0)
    st["fpose"] = lambda s: pose(MT, "frente", s, braco_d=8, antebraco_d=14, braco_e=-8, antebraco_e=-16,
                                 cabeca=7 * janela(s, 1.3, 1.65, 0.18, 0.22))
    est["cam"] = cam(Pc, (CL[0], CL[1], CL[2] + AE.altura(MT) * 0.87), tl, d, 2.1, 3.6, yf=0.42, curva=suave)
    return est


def P56(tl, d):   # "…e agir para desligar a máquina.": os dois correm de perfil; a cidade em perigo (tremor, vapor, faíscas, gente)
    Pc = placa("CEN_calcada")
    tm = andando(MT, Pc, (-4.9, 7.45, 0.15), (0, 1, 0), tl, "determinado", tipo="correr", mult=0.9)
    trf = andando(RF, Pc, (-5.45, 7.8, 0.15), (0, 1, 0), tl + 0.3, "preocupacao", tipo="correr", mult=0.9, fase0=0.3)
    sm = ator(tm, tl); sr = ator(trf, tl + 0.3)
    it = [(FIG[2], -6.2, 13.0, -1, 1.0, 0.0), (FIG[5], -4.2, 14.5, -1, 0.9, 0.4)]
    at = passantes(Pc, tl, it, rosto="medo" if False else "preocupacao", tipo="correr")
    c = cam(Pc, lambda s: V(tm.estado(s)["pos"], float) + [-0.25, 0.2, 1.0], tl, d, 1.2, 1.28, yf=0.5)
    est = dict(placa="CEN_calcada", cam=c, atores=at + [sr, sm], hora="manha", foco_ator=len(at) + 1, tremida=(0.0, d), tremida_forca=0.35,
               exp_extra=-0.3 + 0.12 * math.sin(tl * 13.0))
    fx(est, lambda cv, X: G4.vapor(cv, *X.tela((-3.75, 10.4, 0.15)), abs(X.tela((-3.75, 10.4, 0.15))[1] - X.tela((-3.75, 10.4, 1.15))[1]), tl))
    fx(est, lambda cv, X: G4.faiscas(cv, *X.tela((-6.55, 11.2, 3.1)), 70, tl, 1.0, semente=9))
    return est


TQ = 0.45                     # metade do lado da tampa


def _tampa_quad(X, abre=0.0):
    """Os 4 cantos da tampa na tela; abre 0..1 gira a chapa em torno da borda do fundo (y +)."""
    x0, y0 = TAMPA; z = 0.165; a = math.radians(105 * abre)
    yh = y0 + TQ
    pts = [(x0 - TQ, yh, z), (x0 + TQ, yh, z), (x0 + TQ, yh - 2 * TQ * math.cos(a), z + 2 * TQ * math.sin(a)), (x0 - TQ, yh - 2 * TQ * math.cos(a), z + 2 * TQ * math.sin(a))]
    return [X.tela(p) for p in pts]


def _tampa_chao(X):
    x0, y0 = TAMPA; z = 0.165
    return [X.tela(p) for p in ((x0 - TQ, y0 + TQ, z), (x0 + TQ, y0 + TQ, z), (x0 + TQ, y0 - TQ, z), (x0 - TQ, y0 - TQ, z))]


RF_TAMPA = (TAMPA[0] - 0.36, TAMPA[1] - 0.24, 0.15)     # ajoelhado ao lado da tampa, de perfil para a câmera


def _rf_tampa(Pc, tl, puxa):
    f = (0.79, 0.61); dl = direcao_tela(Pc, (f[0], f[1], 0))
    st = ator(tr(RF, Pc, RF_TAMPA, "perfil", dl, "esforco"), tl)
    u = _u(RF)

    def fp(s):
        p = ajoelhar(RF, s, 1.0, maos=0.0)
        # inclinado sobre a tampa (a mão não alcançava a alça: o braço esticava no ar a 30 cm do chão)
        p["tronco"] = p.get("tronco", 0) + 30 - 16 * puxa(s); p["cabeca"] = p.get("cabeca", 0) - 6 * puxa(s)
        for l, dx in (("d", 0.0), ("e", 0.05)):
            f_ = ik_estavel(RF, "perfil", p, l, ((0.36 + dx - 0.08 * puxa(s)) / u, -(0.2 + 0.16 * puxa(s)) / u))
            p[f"braco_{l}"], p[f"antebraco_{l}"] = f_[f"braco_{l}"], f_[f"antebraco_{l}"]; p[f"dedos_{l}"] = RF.G.mao("punho")
        return p
    st["fpose"] = fp
    return st


def P57(tl, d):   # "Com a ajuda de Rafael,": na calçada, o Rafael puxa a alça da tampa (esforço); luz ciano pelas frestas
    Pc = placa("CEN_tampa")
    sr = _rf_tampa(Pc, tl, lambda s: 0.5 + 0.5 * math.sin(s * 4.2 - 1.2))
    sm = ator(tr(MT, Pc, (TAMPA[0] - 0.3, TAMPA[1] + 1.05, 0.15), "tres_quartos", direcao_tela(Pc, (-1, 0, 0)), "determinado"), tl + 0.5)
    sm["fpose"] = lambda s: pose(MT, "tres_quartos", s, cabeca=9, braco_d=12, antebraco_d=18, braco_e=-12, antebraco_e=-20)
    olhar(sm, 0.0, 0.5)
    c = cam(Pc, (TAMPA[0] - 0.1, TAMPA[1], 0.6), tl, d, 1.15, 1.32, yf=0.5)
    est = dict(placa="CEN_tampa", cam=c, atores=[sr, sm], hora="manha", foco_ator=0, tremida=(0.0, d), tremida_forca=0.15)
    obj(est, lambda cv, X: G4.tampa_luz(cv, _tampa_chao(X), tl, 0.45 + 0.4 * sv(tl / d)))
    return est


def P58(tl, d):   # "…encontrou a entrada secreta…": a tampa abre: a escada em caracol desce para a luz ciano; os dois descem
    Pc = placa("CEN_tampa"); ka = volta(sv((tl - 0.05) / 0.55))
    sr = _rf_tampa(Pc, tl, lambda s: 1.0)
    if tl > 0.75:
        sr = ator(tr(RF, Pc, RF_TAMPA, "perfil", direcao_tela(Pc, (0.79, 0.61, 0)), "determinado"), tl)
    kd = sv((tl - 0.85) / (d - 0.85))
    pm = (TAMPA[0] + 0.05, TAMPA[1] - 0.05, 0.15 - 1.3 * kd)
    sm = ator(tr(MT, Pc, pm, "costas", 1, None), tl)
    sm["clip_mundo"] = (TAMPA[0], TAMPA[1] - TQ, 0.165)
    sm["fpose"] = lambda s: pose(MT, "costas", s, braco_d=14, antebraco_d=10, braco_e=-14, antebraco_e=-10)
    sm["sem_sombra_proj"] = True
    c = cam(Pc, (TAMPA[0], TAMPA[1], 0.55 - 0.3 * sv(tl / d)), tl, d, 1.25, 1.4, yf=0.5)
    est = dict(placa="CEN_tampa", cam=c, atores=[sm, sr] if tl > 0.6 else [sr], hora="manha", foco_ator=0)
    obj(est, lambda cv, X: G4.buraco_tampa(cv, _tampa_chao(X), cl(ka * 1.5), tl))
    fx(est, lambda cv, X: G4.chapa(cv, _tampa_quad(X, ka), 1.0))
    return est


VALV_OP = (-2.95, 13.62, 0.0)


def P59(tl, d):   # rajada 1 ("…e conseguiu desligá-la…"): o Matheus puxa a alavanca; o Rafael gira o volante (tempo real, sem visão)
    # de lado (MAQ_lado): o Rafael na válvula perto da câmera, o Matheus na alavanca ao fundo (no MAQ_console a alavanca fica fora da placa)
    est, Pc = _maq(tl, "MAQ_lado", (-0.5, 13.2, 1.2), 1.25, 1.36, d, efeito=SOBRE, visao=None)
    sm = _na_alavanca(MT, Pc, tl, "esforco", lambda s: sv((s - 0.2) / 0.7))
    vr = vista_de(Pc, (0, -1))
    sr = ator(tr(RF, Pc, VALV_OP, vr, direcao_tela(Pc, (1, 0, 0)), "esforco"), tl + 0.4)
    sr["fpose"] = lambda s: maos_forma(RF, vr, s, {"d": (52, 40), "e": (54, 38)}, 1.0, mao="punho", palma=False, tronco=3)
    est["atores"] = [sm, sr]
    _lever_draw(est, 0, "d", cor_luz=1.0)
    fx(est, lambda cv, X: G4.valvula(cv, *X.tela((VALV[0], VALV[1] - 0.02, VALV[2] + 0.12)),
                                     0.6 * abs(X.tela(VALV)[1] - X.tela((VALV[0], VALV[1], VALV[2] + 1.0))[1]), tl * 260))
    est["giroflex"] = 0.8; est["tremida"] = (0.0, d); est["tremida_forca"] = 0.35
    return est


def P60(tl, d):   # rajada 2 ("…segundos antes…"): o núcleo vermelho racha; giroflex e alarme
    est, Pc = _maq(tl, "MAQ_nucleo", (0.0, 19.0, 6.0), 1.15, 1.25, d, efeito=(1.3, (1.0, 0.22, 0.15)), visao=None)
    fx(est, lambda cv, X: G4.nucleo_racha(cv, X.tela((MAQ[0], MAQ[1], 3.0))[0], X.tela((MAQ[0], MAQ[1], 3.0))[1], X.tela((MAQ[0], MAQ[1], 10.0))[1],
                                          abs(X.tela((MAQ[0] - 0.62, MAQ[1], 6.0))[0] - X.tela((MAQ[0] + 0.62, MAQ[1], 6.0))[0]), sv(tl / 0.7), tl))
    fx(est, lambda cv, X: G4.faiscas(cv, *X.tela((MAQ[0] + 0.7, MAQ[1], 5.5)), 90, tl, 1.0, semente=12))
    _aneis_luz(est, tl, 2.6, cor=G4.VERMELHO)
    est["giroflex"] = 1.0; est["tremida"] = (0.0, d); est["tremida_forca"] = 0.7
    return est


def _antebraco(cv, x, y, ang, esc, pele, manga):
    """Antebraço com a mão fechada (sem relógio), no desenho do insert do pulso (EP3)."""
    cv.save(); cv.translate(x, y); cv.scale(esc, esc); cv.rotate(ang)
    br = skia.Path(); br.moveTo(-1300, -175); br.cubicTo(-600, -205, 200, -190, 360, -150); br.lineTo(360, 150)
    br.cubicTo(200, 190, -600, 210, -1300, 190); br.close()
    cv.drawPath(br, GF.pt(pele[0])); cv.save(); cv.clipPath(br); cv.drawRect(skia.Rect.MakeLTRB(-1400, 60, 500, 260), GF.pt(pele[1], 0.8)); cv.restore()
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(330, -190, 720, 200), 150, 160), GF.pt(pele[0]))
    for i in range(4):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(640, -170 + i * 90, 770, -90 + i * 90), 40, 40), GF.pt(pele[0]))
        cv.drawLine(650, -92 + i * 90, 740, -92 + i * 90, GF.borda(pele[1], 6, 0.7))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(735, -160 + i * 90, 768, -120 + i * 90), 14, 14), GF.pt(0xFFF0D6C4, 0.75))
    cv.drawRect(skia.Rect.MakeLTRB(-1500, -260, -1120, 280), GF.pt(manga[0])); cv.drawRect(skia.Rect.MakeLTRB(-1150, -260, -1110, 280), GF.pt(manga[1]))
    cv.restore()


PELE_RF = (0xFF7C4A2D, 0xFF5F3620); MANGA_RF = (0xFF2F7F86, 0xFF226167)


def P61(tl, d):   # rajada 3 ("…de uma grande…"): as quatro mãos juntas na alavanca (insert)
    def ins(t):
        s, cv = GM._surf(); cv.drawPaint(GF.pt(0xFF12080A))
        g = skia.GradientShader.MakeRadial((OW / 2, OH * 0.4), OH * 0.7, [0xFF7A1C16, 0xFF12080A]); cv.drawPaint(skia.Paint(Shader=g, Alphaf=0.6 + 0.4 * (0.5 + 0.5 * math.sin(tl * 10))))
        # alavanca mais curta e com giro menor: com 1250 px e −30° a pega (e as quatro mãos) saía do quadro pela esquerda
        k = sv(tl / 0.45); ang = -3 - 13 * k; L = 1000; X0, Y0 = OW * 0.6, OH * 0.93
        cv.save(); cv.translate(X0, Y0); cv.rotate(ang)
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-34, -L, 68, L), 30, 30), GF.pt(0xFF8C939C))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-90, -L - 170, 180, 260), 70, 70), GF.pt(0xFFC8392C))
        cv.restore()
        hx = X0 + math.sin(math.radians(ang)) * (L + 40); hy = Y0 - math.cos(math.radians(ang)) * (L + 40)
        for (dx, dy, a, pele, manga) in ((-520, -40, 8, G3.PELE_JOVEM, G3.MANGA_JOVEM), (-520, 160, 14, PELE_RF, MANGA_RF),
                                         (520, -120, 186, PELE_RF, MANGA_RF), (520, 80, 172, G3.PELE_JOVEM, G3.MANGA_JOVEM)):
            _antebraco(cv, hx + dx * 0.55 + (-30 if dx < 0 else 30) * k, hy + dy, a, 0.55, pele, manga)
        return GF.snap(G4.giroflex(GF.snap(s), tl, 0.8) if False else s)
    return dict(insert=ins, tremida=(0.0, d), tremida_forca=0.8)


def P62(tl, d):   # "…explosão.": o núcleo se apaga: clarão, a energia implode e tudo escurece (silêncio)
    k = sv(tl / (d * 0.8))
    est, Pc = _maq(tl, "MAQ_geral", (0.0, 19.0, 5.0), 1.12, 1.16, d, efeito=(1.3 * (1 - sv(tl / 0.5)), (1.0, 0.25, 0.18)), visao=None)
    est["pos_final"] = [lambda img: G4.implosao(img, k, OW * 0.5, OH * 0.45)]
    return est


# ============================================================ SEQUÊNCIA 9: a cidade salva
def P63(tl, d):   # "A cidade foi salva!": de volta à rua: o tremor para, as luzes voltam; as pessoas comemoram; grua subindo
    Pc = placa("CEN_geral"); at = []
    for i, (P, x, y, fa) in enumerate(((FIG[1], -4.5, 6.0, 0.0), (FIG[3], -5.6, 7.4, 0.5), (FIG[6], -4.3, 9.0, 0.9), (FIG[9], -5.9, 10.3, 0.2),
                                       (FIG[11], -4.8, 11.6, 0.7), (FIG[2], 4.8, 9.0, 0.35), (FIG[5], 5.4, 6.5, 0.6), (FIG[8], -5.2, 4.6, 0.15))):
        v = vista_de(Pc, (0.3 if x < 0 else -0.3, -1)); st = ator(tr(P, Pc, (x, y, 0.15), v, 1 if i % 2 else -1, "grito_feliz" if i % 3 == 0 else "alegria"), tl + fa)
        t0 = 0.25 + 0.12 * (i % 4)
        st["fpose"] = (lambda P_, v_, t0_, fa_: (lambda s: comemora(P_, v_, s, s, sv((s - fa_ - t0_) / 0.35), fase=fa_ * 3)))(P, v, t0, fa)
        at.append(st)
    c = cam(Pc, lambda s: (-4.8, 8.4, 0.8 + 1.1 * suave(min(1.0, s / d))), tl, d, 1.45, 1.25, yf=0.48)
    return dict(placa="CEN_geral", cam=c, atores=at, hora="manha", exp_extra=-0.35 * (1 - sv((tl - 0.2) / 0.8)))


# ============================================================ SEQUÊNCIA 10: o poder desaparece (fim de tarde)
def _dois_andando(tl, rosto_m="exausto", rosto_r="exausto", sujo=0.0, y0=6.4, mult=0.75):
    Pc = placa("TAR_calcada")
    tm = andando(MT, Pc, (-4.9, y0, 0.15), (0, 1, 0), tl, rosto_m, mult=mult)
    trf = andando(RF, Pc, (-5.42, y0 + 0.35, 0.15), (0, 1, 0), tl + 0.4, rosto_r, mult=mult, fase0=0.37)
    sm = ator(tm, tl, sujo=sujo); sr = ator(trf, tl + 0.4, sujo=sujo)
    return Pc, tm, sm, sr


def P64(tl, d):   # "Depois de tudo, Matheus percebeu…": fim de tarde: os dois caminham de perfil, sujos de poeira, cansados
    Pc, tm, sm, sr = _dois_andando(tl, sujo=0.55, y0=7.85)   # centrado na placa (de 6,4 o pan travava e o Matheus saía do quadro)
    c = cam(Pc, lambda s: V(tm.estado(s)["pos"], float) + [0.3, 0.3, 1.0], tl, d, 1.32, 1.42, yf=0.5)
    return dict(placa="TAR_calcada", cam=c, atores=[sr, sm], hora="tarde", foco_ator=1)


def P65(tl, d):   # "…que seus olhos já não brilhavam mais.": o reflexo do Matheus numa vitrine: o último brilho ciano sai do olho
    est, st, Pc = _close(tl, MT, "pensativo", 1.95, 2.25, d, placa_="TAR_close", hora="tarde")
    st["sujo"] = 0.4
    est["vitrine"] = 1.0
    est["fx_pos"] = [lambda cv, X: G4.brilho_olho(cv, *X.cabeca(0, 0.2, 0.08)[:2], X.cabeca(0)[2], sv((tl - 0.6) / 1.3))]
    return est


def P66(tl, d):   # "Ele tentou tocar em Rafael para ver seu futuro...": a mão no ombro do Rafael; o anel tenta abrir e se desfaz
    Pc = placa("TAR_calcada"); dl = direcao_tela(Pc, (0, 1, 0)); ym, yr = 7.8, 8.45
    sr = ator(tr(RF, Pc, (CAL_X, yr, 0.15), "perfil", -dl, "curioso"), tl + 0.9, sujo=0.45)
    fr = lambda s: pose(RF, "perfil", s, braco_d=-5, antebraco_d=-22, braco_e=-3, antebraco_e=-12)
    sr["fpose"] = fr
    sm = ator(tr(MT, Pc, (CAL_X, ym, 0.15), "perfil", dl, "curioso"), tl, sujo=0.45)
    k = sv((tl - 0.3) / 0.55)
    sm["fpose"] = lambda s: _media(lambda q: _segura(MT, pose(MT, "perfil", q, braco_e=-3, antebraco_e=-10), ym, "e",
                                                     _ponto_de(RF, fr(tl + 0.9), yr, ("ombro", "d"), frente=-1), k, mao="aberta", frente=1), s)
    c = cam(Pc, (CAL_X, 8.12, 1.3), tl, d, 1.55, 1.72, yf=0.46)
    est = dict(placa="TAR_calcada", cam=c, atores=[sm, sr], hora="tarde", foco_ator=0)
    fx(est, lambda cv, X: G4.anel_falha(cv, *X.mao(0, "e")[0], X.mao(0, "e")[1] * 1.6, tl, sv((tl - 0.9) / 1.8)))
    return est


def P67(tl, d):   # "Mas não conseguiu enxergar absolutamente nada.": close: espera, pisca; nada acontece
    est, st, Pc = _close(tl, MT, "curioso", 1.85, 2.2, d, placa_="TAR_close", hora="tarde")
    st["sujo"] = 0.4
    st["rosto"] = MT.A.rosto_com_piscada("curioso" if tl < 2.0 else "pensativo", tl)
    olhar(st, 0.25 * janela(tl, 0.4, 1.6), 0.1)
    return est


def _fundo_por_do_sol():
    g = np.linspace(0, 1, OH, dtype=np.float32)[:, None, None]
    c0 = np.array([255, 178, 96], np.float32); c1 = np.array([120, 70, 110], np.float32)
    return np.clip(c1 * (1 - g) + c0 * g, 0, 255).astype(np.uint8) * np.ones((1, OW, 1), np.uint8)


_FPS = None


def P68(tl, d):   # "Seu poder havia desaparecido.": o brilho escorre do relógio, que vira um relógio comum; partículas sobem
    global _FPS
    if _FPS is None:
        _FPS = _fundo_por_do_sol()

    def ins(t):
        img = G4.relogio_comum(tl, k_luz=1.0 - sv((tl - 0.3) / 1.6), zoom=1.02 + 0.1 * saida(tl / d), k_part=sv((tl - 0.6) / 2.4), fundo=_FPS, segundos_t=tl)
        dy = int(OH * 0.18 * sv((tl - d + 1.4) / 1.3))          # tilt para cima no fim: o pulso desce, o céu entra
        if dy > 0:
            img = np.concatenate([_FPS[:dy], img[:OH - dy]], axis=0)
        return img
    return dict(insert=ins, relogio_fx=1)


# ============================================================ SEQUÊNCIA 11: o final
def P69(tl, d):   # "E, pela primeira vez, Matheus estava tranquilo…": close com um sorriso tranquilo, luz dourada de contorno
    est, st, Pc = _close(tl, MT, "sereno", 1.85, 2.3, d, placa_="TAR_close", hora="tarde")
    st["sujo"] = 0.35
    return est


def P70(tl, d):   # "…sem saber o que aconteceria no dia seguinte.": os dois caminham de perfil entre os passantes
    Pc, tm, sm, sr = _dois_andando(tl + 1.2, "sereno", "sorriso", sujo=0.3, y0=7.1, mult=0.8)
    it = [(FIG[4], -4.35, 12.5, -1, 0.9, 0.2), (FIG[10], -6.1, 11.0, -1, 1.05, 0.6), (FIG[7], -6.0, 4.0, 1, 0.95, 0.1)]
    at = passantes(Pc, tl, it)
    for a in at:
        if float(V(a["pos"])[0]) > -4.6:
            a["desfoque"] = 8
    c = cam(Pc, lambda s: V(tm.estado(s)["pos"], float) + [0.3, 0.4, 1.0], tl + 1.2, d, 1.25, 1.32, yf=0.5)
    return dict(placa="TAR_calcada", cam=c, atores=at + [sr, sm], hora="tarde", foco_ator=len(at) + 1)


OTS_T_C = (3.94, 11.2, 0.15); OTS_T_F = (5.0, 12.08, 0.15)   # a mesma geometria relativa do CEN_ots (o Rafael a 1 m da câmera tapava o quadro)


def P71(tl, d):   # "Porque finalmente entendeu que o futuro…": por cima do ombro do Rafael: o Matheus fala com o amigo
    Pc = placa("TAR_ots")
    sc = ator(tr(RF, Pc, OTS_T_C, "costas", 1, None), tl, desfoque=10, sujo=0.3)
    sc["fpose"] = lambda s: pose(RF, "costas", s, braco_d=11, antebraco_d=6, braco_e=-11, antebraco_e=-6)
    st = ator(tr(MT, Pc, OTS_T_F, "frente", 1, "sereno"), tl, sujo=0.3); st["fala"] = True
    st["fpose"] = lambda s: explica(MT, "frente", s, s, 0.7 * sv((s - 0.3) / 0.45), fase=0.3, lados="d")
    c = cam(Pc, (4.74, 11.83, 1.32), tl, d, 1.3, 1.48, yf=0.45)
    return dict(placa="TAR_ots", cam=c, atores=[sc, st], hora="tarde", foco_ator=1)


def P72(tl, d):   # "…não existe para ser controlado...": close do Matheus dizendo a frase, sorriso leve (×3,6); o Rafael sorri de volta
    if tl < 1.75:
        est, st, Pc = _close(tl, MT, "sereno", 2.1, 3.3, d, placa_="TAR_close", hora="tarde")
        st["fala"] = True; st["sujo"] = 0.3
        est["cam"] = cam(Pc, (CL[0], CL[1], CL[2] + AE.altura(MT) * 0.87), tl, 1.75, 2.1, 3.3, yf=0.42, curva=suave)
        return est
    s = tl - 1.75
    est, st, Pc = _rf_close(s, d - 1.75, "sorriso", 1.9, 2.05, placa_="TAR_close", hora="tarde")
    st["sujo"] = 0.3
    return est


def P73(tl, d):   # "Ele existe para ser construído através das nossas escolhas.": os dois de perfil; ele diz a frase; voltam a andar; a câmera sobe
    TW = 2.55
    Pc, sm, sr = _dupla(tl, placa_="TAR_calcada", mt_rosto="sereno", rf_rosto="sorriso", hora="tarde")
    sm["fala"] = tl < 2.45
    sm["sujo"] = sr["sujo"] = 0.3
    if tl > TW:
        tm = andando(MT, Pc, (CAL_X, DUO_MT[1], 0.15), (0, 1, 0), tl - TW, "sereno", mult=0.75)
        sm = ator(tm, tl - TW, sujo=0.3)
        trf = tr(RF, Pc, (CAL_X, DUO_RF[1], 0.15), "perfil", -direcao_tela(Pc, (0, 1, 0)), "sorriso")
        trf.faz(tipo="virar", t0=0.0, vistas=["perfil", "tres_quartos", "perfil"], passo=0.15, direcao=direcao_tela(Pc, (0, 1, 0)))
        sr = ator(trf, tl - TW, sujo=0.3)
    c = cam(Pc, lambda s: (CAL_X, 8.1 + 0.3 * sv((s - TW) / 1.0), 1.3 + 0.6 * sv((s - TW) / 1.2)), tl, d, 1.5, 1.3, yf=0.47)
    est = dict(placa="TAR_calcada", cam=c, atores=[sm, sr], hora="tarde", foco_ator=0)
    alto = dict(placa="INT_alto", cam=cam(placa("INT_alto"), (0.0, 31.0, 2.6 + 1.6 * sv((tl - 2.9) / 1.2)), tl, d, 1.3, 1.18, yf=0.5),
                atores=[], hora="crep", prof_objs=40.0)
    est["mistura"] = (alto, sv((tl - 2.9) / 0.9))
    return est


def P74(tl, d):   # "FIM DA MINISSÉRIE.": cartão sobre a cidade ao anoitecer
    Pc = placa("INT_alto")
    c = cam(Pc, (0.0, 31.0, 4.2 + 0.4 * saida(tl / d)), tl, d, 1.18, 1.1, yf=0.5)
    return dict(placa="INT_alto", cam=c, atores=[], hora="crep", prof_objs=40.0, cartela=sv((tl - 0.25) / 0.8), fim=sv((tl - d + 1.0) / 0.9))


# ============================================================ lista de planos (inícios do planejamento aprovado, entre palavras)
INICIOS = [0.00, 2.26, 5.20, 6.60, 8.60, 10.40, 12.10, 13.70, 15.75, 18.70, 21.20, 24.00, 25.95, 28.00, 31.15, 32.70, 34.55, 38.35, 40.20, 43.90,
           47.10, 48.80, 50.00, 51.45, 53.80, 55.05, 57.25, 58.80, 61.30, 63.80, 66.40, 67.95, 69.70, 72.70, 74.00, 75.95, 78.55, 80.05, 82.50, 83.75,
           85.50, 86.60, 87.20, 88.40, 89.90, 92.50, 94.20, 96.90, 98.20, 99.90, 102.30, 105.85, 108.50, 111.75, 113.60, 115.90, 117.90, 119.65, 121.30,
           122.75, 123.78, 124.40, 125.40, 127.30, 129.35, 131.80, 134.90, 138.30, 142.20, 144.90, 147.60, 150.00, 152.45, 156.40]
ENTRADAS = {"P02": "corte", "P08": "corte", "P11": "corte", "P19": "corte", "P20": "corte", "P21": "fusao", "P22": "corte", "P23": "crash", "P24": "corte",
            "P25": "chicote", "P26": "corte", "P27": "mergulho", "P28": "corte", "P29": "corte", "P34": "flash_ciano", "P35": "crash", "P36": "mergulho",
            "P37": "corte", "P38": "mergulho", "P39": "corte", "P41": "corte", "P42": "corte", "P43": "corte", "P45": "crash", "P46": "corte",
            "P48": "corte", "P52": "corte", "P53": "flash", "P56": "chicote", "P59": "corte", "P60": "corte", "P61": "corte", "P62": "corte",
            "P63": "flash", "P64": "fusao", "P68": "corte", "P74": "corte"}


def _planos():
    out = []
    for i, ini in enumerate(INICIOS):
        pid = f"P{i + 1:02d}"; fim = INICIOS[i + 1] if i + 1 < len(INICIOS) else FIM_VOZ + FIM_CARTELA
        out.append((pid, ini, fim, globals()[pid], None if i == 0 else ENTRADAS.get(pid, "corte")))
    return out


PLANOS = _planos(); INI = {p[0]: p[1] for p in PLANOS}; DUR = PLANOS[-1][2]
ANTERIOR = {PLANOS[i][0]: PLANOS[i - 1][0] for i in range(1, len(PLANOS))}

MAPA = [("olhando", "P01", "o Matheus olha o Rafael"), ("visão", "P02", "a lupa branca com o Matheus do futuro"), ("perguntou", "P03", "um passo à frente"),
        ("encontrei", "P04", "pergunta"), ("escondendo", "P05", "abre a mão"), ("abaixou", "P06", "a cabeça baixa"), ("respirou", "P07", "os ombros sobem e descem"),
        ("revelou", "P08", "os dois parados na calçada"), ("passei", "P09", "o Rafael fala, sério"), ("confuso", "P10", "recua o rosto"),
        ("antes", "P11", "ALGUNS ANOS ANTES: a lembrança em âmbar"), ("misteriosa", "P12", "a figura de capuz contra o sol"),
        ("prever", "P13", "a mão ergue um anel ciano"), ("missão", "P14", "a mão no ombro do Rafael"), ("encontrar", "P15", "o olhar firme"),
        ("enxergar", "P16", "a lupa: o garoto que se acende"), ("tragédia", "P17", "a lupa: o centro destruído"), ("matheus", "P18", "o corte casado: o Rafael de agora", 3),
        ("detalhe", "P19", "coça a nuca"), ("poder", "P20", "o relógio acende"), ("criança", "P23", "a criança vira para os faróis", 1), ("acidente", "P22", "a bola rola para a rua"),
        ("desconhecida", "P24", "tudo congela; a figura entra"), ("salvou", "P25", "a figura puxa a criança"), ("deixou", "P26", "a mão na testa, a luz entra"),
        ("capacidade", "P27", "a íris acende ciano"), ("possibilidades", "P28", "o olho da criança vira o de hoje"), ("assustado", "P29", "olha as mãos"),
        ("planejado", "P30", "fala com as mãos abertas"), ("respondeu", "P31", "balança a cabeça"), ("exatamente", "P32", "o Rafael fala"),
        ("sabe", "P33", "chega mais perto"), ("instante", "P34", "o relógio acende"), ("visão", "P35", "o olho e o anel"), ("destruída", "P36", "a cidade destruída"),
        ("viu", "P37", "o asfalto racha com luz ciano"), ("tragédia", "P38", "atravessa o chão", 2), ("máquina", "P39", "a máquina de baixo"),
        ("cidade", "P40", "a câmara inteira", 2), ("causando", "P41", "a energia sobe pelos cabos"), ("explosões", "P42", "a explosão na cidade"),
        ("apagões", "P43", "os bairros apagam"), ("diante", "P44", "alguém de costas no console"), ("futuro", "P45", "o Matheus do futuro vira", 3),
        ("entendeu", "P46", "o susto do jovem"), ("controlar", "P47", "mexe nos controles"), ("acontecimento", "P48", "as telas com os futuros"),
        ("destino", "P49", "a alavanca; uma oval troca de cor"), ("impedir", "P50", "o núcleo pulsa"), ("provocando", "P51", "sobrecarga vermelha"),
        ("destruição", "P52", "a onda vira o centro destruído"), ("percebeu", "P53", "de volta: olha o relógio"), ("prever", "P54", "cobre o relógio", 2),
        ("escolhas", "P55", "acena com a cabeça"), ("desligar", "P56", "os dois correm; a cidade em perigo"), ("rafael", "P57", "o Rafael puxa a tampa", 3),
        ("secreta", "P58", "a tampa abre; descem"), ("desligá-la", "P59", "a alavanca e o volante"), ("segundos", "P60", "o núcleo racha"),
        ("grande", "P61", "as quatro mãos na alavanca", 2), ("explosão", "P62", "a implosão"), ("salva", "P63", "as pessoas comemoram"),
        ("tudo", "P64", "os dois caminham, cansados", 3), ("brilhavam", "P65", "o último brilho sai do olho"), ("tocar", "P66", "o anel tenta abrir e se desfaz"),
        ("nada", "P67", "nada acontece"), ("desaparecido", "P68", "o relógio vira comum"), ("tranquilo", "P69", "o sorriso tranquilo"),
        ("seguinte", "P70", "caminham entre os passantes"), ("futuro", "P71", "o Matheus fala com o amigo", 6), ("controlado", "P72", "ele diz a frase"),
        ("construído", "P73", "ele continua a frase; a câmera sobe"), ("fim", "P74", "FIM DA MINISSÉRIE")]


# ============================================================ legendas
DESTAQUES = {"MATHEUS", "RAFAEL", "VISÃO", "ESCONDENDO", "REVELOU", "CONFUSO", "MISTERIOSA", "FUTURO", "MISSÃO", "TRAGÉDIA", "DETALHE", "PODER", "ACASO",
             "ACIDENTE", "CRIANÇA", "SALVOU", "VIDA", "ENXERGAR", "POSSIBILIDADES", "ASSUSTADO", "PLANEJADO", "EXATAMENTE", "DESTRUÍDA", "MÁQUINA",
             "EXPLOSÕES", "APAGÕES", "PRÓPRIO", "CONTROLAR", "DESTINO", "DESTRUIÇÃO", "DIFERENTE", "ESCOLHAS", "DESLIGAR", "SECRETA", "EXPLOSÃO",
             "SALVA", "BRILHAVAM", "NADA", "DESAPARECIDO", "TRANQUILO", "CONTROLADO", "CONSTRUÍDO", "FIM", "MINISSÉRIE"}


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

# Olho branco arregalado ("surpresa", "medo", "desespero") SÓ nos planos de susto do planejamento aprovado (23, 29, 46)
SUSTO = {"P23": "a criança vira para os faróis", "P29": "Matheus assustado: tudo foi planejado?", "P46": "Matheus entende tudo: o próprio eu do futuro"}


# ============================================================ estado e quadro
def plano_em(t):
    for p in PLANOS:
        if p[1] <= t < p[2]:
            return p
    return PLANOS[-1]


_JUNTAS = ("braco_d", "braco_e", "antebraco_d", "antebraco_e", "mao_d", "mao_e", "cabeca", "tronco")


def _suave(f, t, dt=1 / 30):
    """Filtro temporal leve (¼, ½, ¼) nos ângulos do corpo: tira o ziguezague de ~1° por quadro sem atrasar o gesto."""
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
                st["pose"] = _suave(lambda s_: MN.vivo(P, fp, max(0.0, s_)), max(0.0, st.get("_t", tl)))
            except Exception:
                st["pose"] = fp(max(0.0, st.get("_t", tl)))
        elif st.get("fpose"):
            st["pose"] = _suave(st["fpose"], max(0.0, st.get("_t", tl)))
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
        st["_pronto"] = True
    for st in est.get("atores", []):
        src = st.get("_copia_de")
        if src is not None:
            st["pose"] = src["pose"]; st["rosto"] = src.get("rosto")
    sub = est.get("mistura", (None,))[0]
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


def _estado_extra(pid, tl):
    est = EXTRAS[pid](tl, 2.0); est.update(id=pid, tl=tl, entrada=None, t=tl, dur=2.0)
    pos_estado(est, tl, 2.0)
    return est


def foto(pid, tl, cru=False):
    """Imagem de outro plano ou de uma cena auxiliar (lupas, telas): renderizada uma vez por processo.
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


def _desenha_pos(img, est, fns):
    """Grafismo desenhado DEPOIS do âmbar e da vitrine (o ciano continua ciano dentro da lembrança)."""
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.drawImage(GF.skimg(img), 0, 0)
    if est.get("placa"):
        X = Ctx(placa(est["placa"]), est["cam"], est).em(cv)
    else:
        X = None
    for f in fns:
        f(cv, X)
    return GF.snap(s)


def quadro_base(t, n=None, cru=False):
    """Imagem do quadro sem legenda nem marca d'água (também usada nas transições, lupas e telas)."""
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
        if est.get("apagao") is not None and est["apagao"] > 0:          # a cidade apaga por bairros (sem a luz das janelas e postes)
            img2, _ = render_cena(dict(est, apagado=True), n, t, tl)
            m = G4.mascara_bairros(est["apagao"])[..., None]
            img = (img * (1 - m) + img2 * m).astype(np.uint8)
    for f in est.get("pos_final", []):
        img = f(img)
    if est.get("giroflex"):
        img = G4.giroflex(img, tl, est["giroflex"])
    if est.get("onda_k"):
        img = GM.onda(img, est["onda_k"])
    if est.get("lupa"):
        k, pid, tf, onde, tipo = est["lupa"]
        if k > 0:
            fo = foto(pid, tf + 0.3 * tl, cru=True)
            if tipo == "branca":
                fo = G3.visao_branca(fo, t, 1.0, moldura=False)
            elif tipo == "ambar":
                fo = G4.ambar(fo, t, 1.0, noite=False)
            else:
                fo = G2.visao(fo, t, 1.0, "medo", moldura=False)
            ox, oy = (OW * 0.72, OH * 0.3) if onde is None else _ponto_tela(est, onde)
            img = _lupa_com(img, fo, min(OW - 250, max(250, ox)), max(260, oy - 60), 230, k, branca=(tipo == "branca"), ambar=(tipo == "ambar"))
    if est.get("memoria") and not cru:
        img = G4.ambar(img, t, est["memoria"], semente=zlib.crc32(est["id"].encode()) % 7, noite=bool(est.get("memoria_noite")))
    if est.get("vitrine"):
        img = G4.vitrine(img, t, est["vitrine"])
    pos_fx = list(est.get("fx_pos", []))
    if est.get("rotulo"):
        txt, kr = est["rotulo"]; pos_fx.append(lambda cv, X: G4.rotulo_tempo(cv, txt, kr))
    if pos_fx and not cru:
        img = _desenha_pos(img, est, pos_fx)
    if not cru:
        img = _visao(img, est, t)
    if est.get("clarao") and tl >= est["clarao"][0]:
        c0, c1 = est["clarao"]; sai = est.get("clarao_saida")
        kc = sv((tl - c0) / c1) if sai is None else (sv((tl - c0) / c1) * (1 - sv((tl - c0 - c1) / sai)))
        img = GM.clarao(img, kc)
    if est.get("cartela"):
        img = G4.cartela_fim(img, tl, est["cartela"])
    if est.get("fim"):
        img = (img.astype(np.float32) * (1 - 0.92 * est["fim"])).astype(np.uint8)
    _BASE[key] = img
    if len(_BASE) > 40:
        _BASE.pop(next(iter(_BASE)))
    return img


def _lupa_com(img, conteudo, ox, oy, r, k, branca=False, ambar=False):
    """Lupa oval com outra imagem dentro (o relance da visão ou da lembrança sobre a cena)."""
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
    cor = (240, 247, 255) if branca else ((255, 214, 150) if ambar else (111, 243, 255))
    cv2.circle(out, (x0 + rr, y0 + rr), rr, cor, 6, cv2.LINE_AA)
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
    if ent == "fusao" and tl < 0.4:
        prev = _fim_anterior(est["id"]); k = sv(tl / 0.4); img = (prev * (1 - k) + img * k).astype(np.uint8)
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
