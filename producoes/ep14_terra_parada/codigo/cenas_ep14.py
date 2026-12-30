#!/usr/bin/env python3
"""EP14 "E se a Terra parasse de girar de repente?" — decupagem, animação e composição.
Segue o PLANEJAMENTO aprovado pelo diretor em 29/12/2026 ("Prosseguir", com as 6 propostas: leste = direita da tela; carro de
teste e boneco genéricos; o próprio Heitor de gorro e cachecol no polo; nenhum cenário 3D novo, o mar como mapa 2D; costura
da barra corrigida no acabamento HD; título "E se a Terra parasse de girar de repente?"): 53 planos, narração integral do
roteiro, protagonista Heitor e os figurantes da minissérie.
Motor: motor_ep14.py (padrão aprovado: rosto v24 chamativo, HD, lente cinematográfica, sombra da silhueta, mãos naturais).
Regras permanentes: olho branco arregalado só no P07 (o único susto); braço nunca cruzando nem mão no rosto; sentado de
corpo inteiro só de perfil; vista seguindo o passo; mão nunca atravessa o apoio (o chão); nada robótico (tempos
desencontrados); ator dentro do quadro (pré-QA); o sorvete como fio condutor (casquinha presa à mão).
Uso: cenas_ep14.py [--png pasta --quadros ID,ID:s,N...] | [--seg arq --de N --ate M] | (sem argumentos: vídeo sem áudio)
"""
import os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from motor_ep14 import *            # noqa: F401,F403
import motor_ep14 as M              # noqa: E402
import graficos_ep14 as G14         # noqa: E402
import graficos_ep13 as G13         # noqa: E402

pt, borda = G14.pt, G14.borda
AMARELO, BRANCO, ESCURO = G14.AMARELO, G14.BRANCO, G14.ESCURO
FIM_TOTAL = 104.80
H_ = HEITOR


def _limpa(w):
    return w.lower().strip('.,!?…":')


def wl(pid, palavra, perto=None):
    """Instante da palavra em tempo local do plano (a ocorrência mais perto do início do plano, ou de 'perto')."""
    ini = INI[pid]; alvo = ini if perto is None else perto
    cands = [p["ini"] for p in PAL if _limpa(p["w"]) == palavra.lower() and p["ini"] >= ini - 0.3]
    return min(cands, key=lambda x: abs(x - alvo)) - ini


def direcao_tela(Pc, vet):
    dx, _ = AT.eixo_tela(Pc); return 1 if float(np.dot(dx[:2], np.asarray(vet, float)[:2])) >= 0 else -1


def vista_do_passo(Pc, vet):
    v = np.asarray(vet, float)[:2]; v = v / np.linalg.norm(v); dx, dz = AT.eixo_tela(Pc)
    if abs(float(np.dot(dx[:2], v))) >= 0.6:
        return "perfil"
    return "costas" if float(np.dot(dz[:2], v)) > 0 else "frente"


def vista_de(Pc, frente):
    v = np.asarray(frente, float)[:2]; v = v / np.linalg.norm(v); dx, dz = AT.eixo_tela(Pc)
    a = float(np.dot(dx[:2], v)); b = float(np.dot(dz[:2], v))
    if abs(a) >= 0.8:
        return "perfil"
    if b > 0.3:
        return "costas"
    return "frente" if b < -0.8 else "tres_quartos"


def andando(P, Pc, p0, vet, tl, rosto="neutro", tipo="andar", mult=1.0, fase0=0.0, vista="auto", dur=99.0, t0=0.0, base=None):
    v = np.asarray(vet, float); v = v / np.linalg.norm(v); d = direcao_tela(Pc, v)
    if vista == "auto":
        vista = vista_do_passo(Pc, v)
    trj = tr(P, Pc, p0, vista, d, rosto, base=base)
    trj.faz(tipo=tipo, t0=t0, dur=dur, eixo_vet=tuple(v * mult), sentido=1, vista=vista, direcao=d, fase0=fase0)
    return trj


def passantes(Pc, tl, itens, rosto="neutro", tipo="andar", eixo=(0.0, 1.0)):
    """Figurantes andando: (P, x, y0, sentido, mult, fase). Velocidades e fases diferentes (nada em sincronia)."""
    out = []
    for P, x, y0, sy, mult, fa in itens:
        trj = andando(P, Pc, (x, y0, 0.15), (eixo[0] * sy, eixo[1] * sy, 0.0), tl, rosto=rosto, mult=mult, fase0=fa, tipo=tipo)
        out.append(ator(trj, tl + fa))
    return out


FORMAS = {"ergue": (58, 4), "explica": (80, 52), "olha": (80, 6), "punho": (72, 0)}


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


def maos_forma(P, v, t, formas, k=1.0, mao="aberta", palma=True, pose_fn=None, maos=None, **extra):
    """formas: {lado: nome em FORMAS ou (a_cot, b_ant)}; maos: {lado: forma da mão} (senão `mao`)."""
    p = (pose_fn or pose)(P, v, t, **extra); b = dict(p)
    for l, fm in formas.items():
        a_cot, b_ant = FORMAS[fm] if isinstance(fm, str) else fm
        if palma:
            b[f"mao_vista_{l}"] = "palma"
        bb, aa = braco_forma(P, v, b, l, a_cot, b_ant)
        p[f"braco_{l}"] = b.get(f"braco_{l}", 0.0) + (bb - b.get(f"braco_{l}", 0.0)) * k
        p[f"antebraco_{l}"] = b.get(f"antebraco_{l}", 0.0) + (aa - b.get(f"antebraco_{l}", 0.0)) * k
        p[f"dedos_{l}"] = P.G.mao((maos or {}).get(l, mao))
        if palma:
            p[f"mao_vista_{l}"] = "palma"
    return p


def olhar(st, x, y=0.0):
    if st.get("rosto"):
        st["rosto"] = dict(st["rosto"], olhar=(x, y))
    return st


def INS(f):
    return dict(insert=f, atores=[])


def _sobre(img, f):
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.drawImage(GF.skimg(img), 0, 0); f(cv); return GF.snap(s)


def _cabeca_mundo(P, pos, z_extra=0.0, fr=0.86):
    return (pos[0], pos[1], pos[2] + AE.altura(P) * fr + z_extra)


def mistura(pa, pb, k):
    """Mistura linear de duas poses (ângulos e raiz); dedos e vistas da mão vêm da mais próxima."""
    k = cl(k); out = dict(pa if k < 0.5 else pb)
    for kk in set(pa) | set(pb):
        a, b = pa.get(kk), pb.get(kk)
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            out[kk] = a + (b - a) * k
        elif kk == "raiz" and a is not None and b is not None:
            out[kk] = [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]
    return out


# ---------------------------------------------------------------- o sorvete (fio condutor) e as poses do Heitor
ALVO_CASQ = {"perfil": (0.5, -3.55), "tres_quartos": (0.42, -3.6), "frente": (0.42, -3.6)}


def segura_casquinha(lado="d", alto=0.0, P=None):
    """Ajuste da pose: a mão segura a casquinha erguida. De frente e 3/4 por FORMA (cotovelo baixo e para fora, antebraço
    para cima: a IK cruzava o cotovelo pela frente do corpo); de perfil por IK diante do peito. alto: 0..1 (até perto do queixo)."""
    P = P or H_

    def f(p, v):
        if v == "perfil":
            ff = ik_estavel(P, v, p, lado, (0.5 - 0.12 * alto, -3.75 - 0.6 * alto))
            p[f"braco_{lado}"] = ff[f"braco_{lado}"]; p[f"antebraco_{lado}"] = ff[f"antebraco_{lado}"]
        else:
            p[f"braco_{lado}"], p[f"antebraco_{lado}"] = braco_forma(P, v, p, lado, 80 - 14 * alto, 10 - 4 * alto)
        p[f"dedos_{lado}"] = P.G.mao("punho")
        return p
    return f


def com_casquinha(st, derrete=0.0, ang=0.0, mordida=0.0, lado="d", tl=0.0, alto=0.0, ajusta=True):
    st["objeto_mao"] = (lado, G14.casquinha_mao(derrete, ang, mordida, tl=tl))
    if ajusta:
        st["ajuste"] = segura_casquinha(lado, alto)
    return st


def arremessado(P, t, k=1.0):
    """Jogado no ar para o leste (perfil, usar com incl ~55–65°): braços se debatendo, pernas soltas, cabeça erguida."""
    s = math.sin(2 * math.pi * 1.3 * t); s2 = math.sin(2 * math.pi * 1.3 * t + 1.3)
    return pose(P, "perfil", t, braco_d=(-128 + 22 * s) * k, antebraco_d=(-26 + 14 * s2) * k, braco_e=(118 - 18 * s2) * k, antebraco_e=(18 + 12 * s) * k,
                coxa_d=(18 + 10 * s2) * k, canela_d=(38 + 8 * s) * k, coxa_e=(-22 + 8 * s) * k, canela_e=(58 - 8 * s2) * k, cabeca=-30 * k, tronco=-2 * k)


def sentado_chao(P, t, k=1.0):
    """Sentado no chão, de PERFIL: pernas esticadas para a frente, joelhos meio dobrados, mãos nos joelhos (acima do chão)."""
    u = AE.altura(P) / P.altura_H; desce = (P.H.PROP["barra_camisa"] - 0.05 / u) * k
    p = pose(P, "perfil", t, raiz=[0.0, desce], coxa_d=-84 * k, canela_d=22 * k, pe_d=-8 * k, coxa_e=-78 * k, canela_e=30 * k, pe_e=-8 * k,
             tronco=-6 * k, cabeca=4 * k)
    if k > 0:
        for l, alvo in (("d", (0.95, -0.62)), ("e", (0.82, -0.66))):
            f = ik_estavel(P, "perfil", p, l, alvo)
            for j in (f"braco_{l}", f"antebraco_{l}"):
                p[j] = p.get(j, 0.0) + (f[j] - p.get(j, 0.0)) * k
            p[f"dedos_{l}"] = P.G.mao("relaxada")
    return p


# ---------------------------------------------------------------- lugares (mundo, metros) — o centro da minissérie
CALC_X = -5.05
CL_C = (-5.05, 6.3, 0.15)            # diante das câmeras CEN_close / CEN_medio
LESTE = (0.0, 1.0, 0.0)              # na calçada: +y é a direita da tela no CEN_calcada (conferido com direcao_tela)
AR = (-0.45, 2.3, 10.05)             # no ar, diante da câmera CEN_voo (pés)
SUSTO = {"P07": "a Terra para: o único susto do episódio"}


# ---------------------------------------------------------------- sprites (objetos que voam)
_SPR = {}


def sprite_np(nome):
    if nome not in _SPR:
        Pc = placa(nome)
        img = np.asarray(Pc.compor(pesos=Pc.m["pesos_padrao"], saida=(Pc.W, Pc.H)))[..., :3]
        alfa = (np.clip(Pc.camadas["meio"]["alfa"], 0, 1) * 255).astype(np.uint8)
        if alfa.shape[:2] != img.shape[:2]:
            alfa = cv2.resize(alfa, (img.shape[1], img.shape[0]))
        a = np.ascontiguousarray(np.dstack([img, alfa]))
        _SPR[nome] = (a, skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType))
        M._PL.pop(nome, None)
    return _SPR[nome]


def sprite(cv, nome, x, y, larg, ang=0.0, alfa=1.0, espelho=False, borrao=0.0):
    """Desenha o sprite centrado em (x, y) com a largura larg (px) do quadro de 900 px."""
    _, im = sprite_np(nome); w, h = im.width(), im.height(); esc = larg / w
    cv.save(); cv.translate(x, y); cv.rotate(ang); cv.scale(-esc if espelho else esc, esc)
    p = skia.Paint(AntiAlias=True); p.setAlphaf(alfa)
    if borrao > 0:
        p.setImageFilter(skia.ImageFilters.Blur(borrao / esc, 0.15 / esc))
    cv.drawImage(im, -w / 2, -h / 2, skia.SamplingOptions(skia.FilterMode.kLinear), p)
    cv.restore()


def raiz_terra(cv, x, y, r, t, k=1.0):
    """Torrão de terra e raízes embaixo da árvore arrancada (desenho nosso), com terra caindo."""
    cv.drawOval(skia.Rect.MakeXYWH(x - r, y - r * 0.45, 2 * r, r * 0.9), pt(0xFF5A3B24))
    for i in range(9):
        a = math.radians(200 + 140 * i / 8); L = r * (0.9 + 0.5 * G14._h(i, 3))
        pth = skia.Path(); pth.moveTo(x + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.2 + r * 0.2)
        pth.quadTo(x + math.cos(a) * L * 0.8, y + r * 0.6, x + math.cos(a) * L, y + r * (0.5 + 0.6 * G14._h(i, 4)))
        cv.drawPath(pth, borda(0xFF6B4A2E, r * 0.08))
    for i in range(16):
        f = (t * 1.5 + G14._h(i, 6)) % 1.0
        cv.drawCircle(x + (G14._h(i, 7) - 0.5) * r * 1.6, y + r * 0.4 + f * r * 3, r * 0.06, pt(0xFF4E3420, k * (1 - f)))


def boneco(cv, P, x, y, tam, vista, direcao, pose_, rosto, ang=0.0, extras=None):
    """Desenha o personagem (o rig, pela mesma via do motor) dentro de um insert: pés em (x, y), altura tam px, girado ang
    graus em torno dos pés. extras(cv, st, x, y, tam): acessórios por cima (gorro, cachecol, caneca)."""
    st = {"P": P, "vista": vista, "direcao": direcao, "rosto": dict(rosto, **{k: v for k, v in R24.EXTRAS.items() if k not in rosto}), "pose": pose_}
    cv.save(); cv.translate(x, y); cv.rotate(ang); cv.translate(-x, -y)
    M._rig(cv, st, x, y, tam, pose_)
    if extras:
        extras(cv, st, x, y, tam)
    cv.restore()


# ============================================================ 1. O sorvete e o freio (gancho)
def P01(tl, d):   # "Imagina tu…": close do Heitor lambendo a casquinha, feliz
    Pc = placa("CEN_close"); v = vista_de(Pc, (0.05, -1.0))
    st = ator(tr(H_, Pc, CL_C, v, 1, "sorriso"), tl)
    lam = 0.5 + 0.5 * math.sin(2 * math.pi * 1.1 * tl - 1.2)
    st["fpose"] = lambda s: pose(H_, v, s, cabeca=-5 - 4 * (0.5 + 0.5 * math.sin(2 * math.pi * 1.1 * s - 1.2)), braco_e=-6, antebraco_e=-12)
    st["rosto"] = H_.A.rosto_com_piscada("sorriso", tl + 0.4); olhar(st, 0.15, -0.05)
    com_casquinha(st, ang=10 + 6 * lam, tl=tl, alto=0.55 + 0.45 * lam, mordida=0.0)
    return dict(placa="CEN_close", cam=cam(Pc, _cabeca_mundo(H_, CL_C, -0.12), tl, d, 1.45, 1.62, curva=suave), atores=[st], hora="manha")


def P02(tl, d):   # "…andando na rua,": de PERFIL para a direita, a casquinha na mão; figurantes em tempos desencontrados
    Pc = placa("CEN_calcada"); ini = V((CALC_X, 7.9, 0.15))
    trj = andando(H_, Pc, ini, LESTE, tl, "sorriso", mult=0.95)
    sh = com_casquinha(ator(trj, tl), tl=tl)
    at = passantes(Pc, tl, [(FIG[1], -5.7, 11.0, -1, 0.92, 0.4), (FIG[6], -4.45, 4.8, 1, 1.08, 1.1), (FIG[3], -6.1, 5.4, 1, 0.85, 0.2)])
    alvo = lambda s: ini + V(LESTE) * AE.vel(H_, "caminhada") * 0.95 * s + [-0.25, 0.2, 1.05]
    return dict(placa="CEN_calcada", cam=cam(Pc, alvo, tl, d, 1.28, 1.34, atraso=0.2), atores=at + [sh], hora="manha", foco_ator=len(at))


def P03(tl, d):   # "…tomando um sorvete…": a casquinha em macro; uma gota escorre e pinga
    return INS(lambda t_: G14.macro_casquinha(tl, foto("P02", 0.6), cl((tl - 0.15) / (d - 0.25))))


def P04(tl, d):   # "e, do nada,": o centro do alto, tudo normal (respiro antes do susto)
    Pc = placa("CEN_geral")
    it = [(FIG[0], -4.4, 3.0, 1, 1.0, 0.0), (FIG[2], -5.9, 12.5, -1, 0.95, 0.5), (FIG[5], -4.3, 13.0, -1, 1.05, 0.1), (FIG[8], 5.0, 11.5, -1, 0.9, 0.3),
          (FIG[9], 5.4, 2.5, 1, 1.0, 0.7)]
    at = passantes(Pc, tl + 2.0, it)
    trj = andando(H_, Pc, (CALC_X, 8.3, 0.15), LESTE, tl, "sorriso", mult=0.95)
    sh = com_casquinha(ator(trj, tl + 1.3), tl=tl)
    return dict(placa="CEN_geral", cam=cam(Pc, lambda s: (-3.9, 9.4, 0.9 + 0.25 * s), tl, d, 1.22, 1.32), atores=at + [sh], hora="manha", foco_ator=len(at))


def _lon_giro(t):
    return -20.0 - 38.0 * t      # a superfície da frente anda para a DIREITA (leste)


def P05(tl, d):   # "…a Terra…": a Terra girando no espaço
    return INS(lambda t_: G14.insert_globo(tl, _lon_giro(tl), lat0=8.0, R=430 * (1 + 0.05 * tl)))


def P06(tl, d):   # "…PARA…": a Terra trava com um solavanco (quadro de impacto)
    t0 = INI["P06"] - INI["P05"]; tp = min(tl, 0.06)
    k = 1 - sv(tl / d)
    return dict(INS(lambda t_: G14.insert_globo(tl, _lon_giro(t0 + tp) + 1.5 * math.sin(tl * 60) * k, lat0=8.0, R=455 + 30 * sv(tl / 0.15),
                                                extras=lambda cv, G: G14.linhas_parada(cv, G.cx, G.cy, G.R, 0.4 + 0.6 * k, tl))), tremida=(0.0, d), tremida_forca=0.9)


def P07(tl, d):   # "…de girar.": close (SUSTO): o sorvete parado a um dedo da boca
    Pc = placa("CEN_close"); v = vista_de(Pc, (0.05, -1.0))
    st = ator(tr(H_, Pc, CL_C, v, 1, "surpresa"), tl)
    st["fpose"] = lambda s: pose(H_, v, s, cabeca=-3 - 4 * sv(s / 0.12), tronco=-3 * sv(s / 0.15), braco_e=-10, antebraco_e=-24)
    st["rosto"] = dict(H_.A.rosto_com_piscada("surpresa", 0.0)); olhar(st, 0.0, 0.0)
    com_casquinha(st, ang=14, tl=0.0, alto=1.0)
    return dict(placa="CEN_close", cam=cam(Pc, _cabeca_mundo(H_, CL_C, -0.1), tl, d, 1.6, 1.78, curva=saida), atores=[st], hora="manha")


# ============================================================ 2. Tu nem sente
def P08(tl, d):   # "Tu acha que nada ia mudar, né?": dá de ombros ("curioso") e lambe o sorvete de novo
    Pc = placa("CEN_medio"); v = vista_de(Pc, (0.4, -1.0))
    st = ator(tr(H_, Pc, CL_C, v, direcao_tela(Pc, (0.4, -1.0)), "curioso"), tl)
    ko = sv((tl - 0.15) / 0.35) * (1 - sv((tl - 1.15) / 0.35))
    st["fpose"] = lambda s: maos_forma(H_, v, s, {"e": (82, 64)}, sv((s - 0.15) / 0.35) * (1 - sv((s - 1.15) / 0.35)), cabeca=4 * ko)
    st["rosto"] = H_.A.rosto_com_piscada("curioso" if tl < 1.3 else "sorriso", tl)
    com_casquinha(st, ang=8, tl=tl, alto=0.15 + 0.35 * sv((tl - 1.3) / 0.4))
    at = passantes(Pc, tl, [(FIG[4], -4.3, 11.5, -1, 0.9, 0.6)])
    return dict(placa="CEN_medio", cam=cam(Pc, _cabeca_mundo(H_, CL_C, -0.35), tl, d, 1.25, 1.4, curva=suave), atores=at + [st], hora="manha", foco_ator=1)


def _mini_heitor(cv, G, t, lat=-12.0, lon=-50.0, tam=0.24, rosto="sereno"):
    x, y, z = G.tela(lat, lon)
    if z <= 0.1:
        return
    ang = math.degrees(math.atan2(x - G.cx, -(y - G.cy)))
    p = pose(H_, "frente", t)
    boneco(cv, H_, x, y, G.R * tam * (0.6 + 0.4 * z), "frente", 1, p, H_.A.rosto_com_piscada(rosto, t), ang=ang)


def P09(tl, d):   # "Afinal, tu nem sente ela girando.": a Terra girando devagar; um Heitor miniatura tranquilo em cima do Brasil
    def f(t_):
        lon = -42.0 - 9.0 * tl
        return G14.insert_globo(tl, lon, lat0=4.0 + 3 * sv(tl / d), R=470, rot=-4 + 8 * sv(tl / d),
                                extras=lambda cv, G: _mini_heitor(cv, G, tl, -11.0, -50.0, 0.5, "sereno"))
    return INS(f)


# ============================================================ 3. A velocidade do chão
def P10(tl, d):   # "Agora mesmo, aqui no Brasil,": o globo se aproxima do Brasil; o alfinete crava
    k = suave(min(1.0, tl / d)); kp = cl((tl - wl("P10", "brasil") + 0.15) / 0.6)
    return INS(lambda t_: G14.insert_globo(tl, -52.0 - 2 * k, lat0=4.0 - 14.0 * k, R=470 + 520 * k, cy=0.48 + 0.08 * k, brasil=cl(k * 1.4),
                                           extras=lambda cv, G: G14.alfinete(cv, *G.tela(-15.5, -47.5)[:2], kp, tl)))


def P11(tl, d):   # "…o chão embaixo do teu pé…": câmera rente ao chão, o tênis pisando a calçada
    Pc = placa("CEN_chao"); ini = V((CALC_X, 7.95, 0.15))
    trj = andando(H_, Pc, ini, LESTE, tl, "sereno", mult=0.85)
    st = ator(trj, tl); st["fora_de_quadro"] = True
    alvo = lambda s: ini + V(LESTE) * AE.vel(H_, "caminhada") * 0.85 * s + [0.0, 0.1, 0.25]
    est = dict(placa="CEN_chao", cam=cam(Pc, alvo, tl, d, 1.15, 1.22, atraso=0.15), atores=[st], hora="manha")
    fx(est, lambda cv, X: G14.linhas_velocidade(cv, tl, 0.35, 1, n=16, y0=0.82, y1=0.98, cor=0xFFFFF4E0, larg=4, semente=9))
    return est


def P12(tl, d):   # "…está andando a uns mil e quinhentos quilômetros por hora.": seta curva, velocímetro e "≈ 1.500 km/h"
    t_mil = wl("P12", "mil"); t_q = wl("P12", "quinhentos")
    ks = cl((tl - 0.1) / 0.9); val = 1500 * sv((tl - 0.6) / (t_q - 0.6 + 0.35)); kr = cl((tl - t_q - 0.05) / 0.45)
    def ex(cv, G):
        G14.seta_curva(cv, G, -14, -95, -12, k=ks, larg=G.R * 0.045)
        G14.velocimetro(cv, OW / 2, OH * 0.885, 165, val, k=cl((tl - 0.3) / 0.4))
        G14.rotulo(cv, "≈ 1.500 km/h", OW / 2, OH * 0.13, kr, tam=118)
    return INS(lambda t_: G14.insert_globo(tl, -48.0 - 6.0 * tl, lat0=-4.0, R=440 * (1 + 0.04 * tl), cy=0.4, brasil=0.5, extras=ex))


def P13(tl, d):   # "E tu vai junto com ele.": ele anda; a calçada, ele e a rua inteira deslizam juntos para a direita
    Pc = placa("CEN_calcada"); ini = V((CALC_X, 8.0, 0.15))
    trj = andando(H_, Pc, ini, LESTE, tl, "sereno", mult=0.95)
    sh = com_casquinha(ator(trj, tl), tl=tl)
    alvo = lambda s: ini + V(LESTE) * (AE.vel(H_, "caminhada") * 0.95 + 0.6) * s + [-0.2, 0.25, 1.0]
    est = dict(placa="CEN_calcada", cam=cam(Pc, alvo, tl, d, 1.32, 1.12, curva=suave), atores=[sh], hora="manha")
    ka = sv(tl / 0.5)

    def seta(cv, X):
        x0, y0 = X.tela((CALC_X - 0.5, 5.5, 2.05)); x1, y1 = X.tela((CALC_X - 0.5, 5.5 + 7.5 * ka, 2.05))
        cv.drawLine(x0, y0, x1, y1, borda(ESCURO, 72, 0.55)); cv.drawLine(x0, y0, x1, y1, borda(AMARELO, 50, 0.85))
        tri = skia.Path(); tri.moveTo(x1 + 70, y1); tri.lineTo(x1 - 20, y1 - 70); tri.lineTo(x1 - 20, y1 + 70); tri.close(); cv.drawPath(tri, pt(AMARELO, 0.9))
    obj(est, seta)
    fx(est, lambda cv, X: G14.linhas_velocidade(cv, tl, 0.3 * ka, 1, n=18, y0=0.15, y1=0.5, larg=5, semente=13))
    return est


# ============================================================ 4. O chão para, tu não
def P14(tl, d):   # "Se a Terra freia de uma vez,": a Terra freia com faíscas e marcas de freio no espaço
    def f(t_):
        kf = sv((tl - wl("P14", "freia")) / 0.8); lon = -30.0 - 40 * tl + 22 * kf * kf
        def ex(cv, G):
            x, y = G.cx + G.R * 0.98, G.cy - G.R * 0.18
            G14.freio_cartum(cv, x + 30 * (1 - kf), y, 1.2, k_aperto=kf)
            G14.faiscas_freio(cv, x - 10, y + 40, tl, kf, sentido=-1, n=50)
            for i in range(3):     # marcas de freio (cartum) na superfície
                p = G.caminho([(-30 + 9 * i, -60 + j * 2) for j in range(int(18 * kf) + 2)], fechar=False)
                if p is not None:
                    cv.drawPath(p, borda(0xFF1A1A1E, G.R * 0.02, 0.55 * kf))
        return G14.insert_globo(tl, lon, lat0=8.0, R=430, cx=0.44, extras=ex)
    return dict(INS(f), tremida=(wl("P14", "freia"), d), tremida_forca=0.35)


_TPARA = None


def P15(tl, d):   # "…o chão para…": os pés na calçada; o chão para seco e o quadro congela meio segundo
    Pc = placa("CEN_chao"); ini = V((CALC_X, 7.95, 0.15)); tp = wl("P15", "para") - 0.05
    trj = andando(H_, Pc, ini, LESTE, tl, "sereno", mult=0.85, dur=tp)
    tt = min(tl, tp + 0.02)
    st = ator(trj, tt); st["fora_de_quadro"] = True
    alvo = lambda s: ini + V(LESTE) * AE.vel(H_, "caminhada") * 0.85 * min(s, tp) + [0.0, 0.1, 0.25]
    est = dict(placa="CEN_chao", cam=cam(Pc, alvo, tt, d, 1.15, 1.2, atraso=0.12), atores=[st], hora="manha")
    est["cam"] = dict(est["cam"], zoom=est["cam"]["zoom"] * (1 + 0.06 * sv((tl - tp - 0.2) / max(0.1, d - tp - 0.2))))   # o mundo congela, a câmera se aproxima devagar (lição do EP13)
    if tl > tp:      # congela: o quadro perde um pouco de cor e ganha um contorno (o tempo parou)
        k = sv((tl - tp) / 0.12) * (1 - sv((tl - tp - 0.62) / 0.2))
        est["exp_extra"] = -0.15 * k
        est.setdefault("pos_final", []).append(lambda img: G13.secar(img, 0.6 * k))
        fx(est, lambda cv, X: cv.drawRect(skia.Rect.MakeXYWH(18, 18, OW - 36, OH - 36), borda(BRANCO, 14, 0.6 * k)))
    return est


def P16(tl, d):   # "…mas tu não.": ele tomba para a direita, os pés saem do chão; o sorvete fica parado no ar atrás dele
    Pc = placa("CEN_calcada"); p0 = V((CALC_X, 8.5, 0.15)); dr = direcao_tela(Pc, LESTE)
    k = sv((tl - 0.12) / 0.45); kv = cl((tl - 0.3) / (d - 0.3))
    pos = p0 + V(LESTE) * (0.4 * k + 9.0 * kv * kv) + [0, 0, 0.35 * k + 1.6 * kv]
    st = ator(tr(H_, Pc, tuple(pos), "perfil", dr, "surpresa" if tl < 0.3 else "aflito"), tl)
    st["fpose"] = lambda s: mistura(pose(H_, "perfil", s, braco_d=-14, antebraco_d=-70, braco_e=4, antebraco_e=-8), arremessado(H_, s), sv((s - 0.12) / 0.45))
    st["incl"] = 62 * k; st["sem_sombra_proj"] = k > 0.2; st["sem_vivo"] = True
    st["rosto"] = dict(H_.A.EXPRESSOES if False else H_.A.rosto_com_piscada("aflito", 0.0)) if tl >= 0.3 else H_.A.rosto_com_piscada("neutro", 0.0)
    if tl > 0.65:
        st["fora_de_quadro"] = True
    if tl < 0.12:
        com_casquinha(st, tl=0.0, ajusta=False)
    est = dict(placa="CEN_calcada", cam=cam(Pc, (CALC_X - 0.2, 9.2, 1.05), tl, d, 1.18, 1.2), atores=[st], hora="manha")
    if tl >= 0.12:     # a casquinha fica onde estava, no ar, girando devagar
        mao = p0 + V(LESTE) * 0.28 + [0, 0, 0.93]

        def casq(cv, X):
            x, y = X.tela(tuple(mao)); _, y2 = X.tela(tuple(mao + [0, 0, 1.0]))
            G14.casquinha(cv, x, y - 0.1 * (y - y2), (y - y2), dr, ang=40 * (tl - 0.12), t=tl)
        obj(est, casq)
    fx(est, lambda cv, X: G14.linhas_velocidade(cv, tl, kv, 1, n=26, y0=0.3, y1=0.7, larg=6, semente=17))
    return est


def _voo(Pc, tl, t_ini, v_mund=0.22, rosto="aflito"):
    """O Heitor no ar (diante da câmera CEN_voo), jogado para o leste (+x neste cenário = direita da tela)."""
    dr = direcao_tela(Pc, (1, 0, 0)); s = t_ini + tl
    pos = V(AR) + [v_mund * s - 0.35, 0, 0.12 * math.sin(s * 2.1)]
    st = ator(tr(H_, Pc, tuple(pos), "perfil", dr, rosto), tl)
    st["fpose"] = lambda s_: arremessado(H_, s_ + t_ini)
    st["incl"] = 60 + 4 * math.sin(s * 1.7); st["sem_sombra_proj"] = True; st["sem_vivo"] = True
    st["rosto"] = H_.A.rosto_com_piscada(rosto, s)
    return st, pos, dr


def P17(tl, d):   # "Tu sai voando pro leste,": de PERFIL, deitado no ar para a direita; a rua lá embaixo; "LESTE →"
    Pc = placa("CEN_voo"); st, pos, dr = _voo(Pc, tl, 0.0)
    alvo = lambda s: V(AR) + [0.22 * s - 0.4, 0, 0.55]
    est = dict(placa="CEN_voo", cam=cam(Pc, alvo, tl, d, 1.5, 1.62, atraso=0.1), atores=[st], hora="manha")
    kl = cl((tl - wl("P17", "leste") + 0.1) / 0.4)
    fx(est, lambda cv, X: (G14.linhas_velocidade(cv, tl, 1.0, 1, n=36, larg=6, semente=21), G14.rotulo(cv, "LESTE →", OW * 0.5, OH * 0.2, kl, tam=120)))
    return est


def P18(tl, d):   # "…mais rápido que o som!": anéis de choque e cone de vapor; "> 1.235 km/h"
    Pc = placa("CEN_voo"); st, pos, dr = _voo(Pc, tl, 1.6)
    alvo = lambda s: V(AR) + [0.22 * (s + 1.6) - 0.35, 0, 0.6]
    est = dict(placa="CEN_voo", cam=cam(Pc, alvo, tl, d, 1.75, 2.0, curva=saida), atores=[st], hora="manha")
    ks = cl((tl - wl("P18", "som") + 0.3) / 0.35)

    def f(cv, X):
        st_, x, y, tam = X.ator_px(0); px, py = M.pelve_px(st_, x, y, tam)
        G14.aneis_choque(cv, px + dr * tam * 0.15, py - tam * 0.12, tl, 0.5 + 0.5 * ks, raio=tam * 0.75, sentido=dr)
        G14.linhas_velocidade(cv, tl, 1.0, 1, n=40, larg=7, semente=23)
        G14.rotulo(cv, "> 1.235 km/h", OW * 0.5, OH * 0.16, ks, tam=112, sub="A VELOCIDADE DO SOM")
    fx(est, f)
    return est


def P19(tl, d):   # "É como bater de carro a cinquenta por hora…": carro de teste com boneco bate numa barreira
    tb = wl("P19", "carro") + 0.05; kc = wl("P19", "cinquenta")
    kb = cl(tl / tb) * 0.82 if tl < tb else 0.82 + 0.18 * cl((tl - tb) / 1.2)     # câmera lenta depois da batida
    return dict(INS(lambda t_: G14.insert_crash(tl, kb, sprite_np("SP_carro")[0], cl((tl - kc) / 0.4))), tremida=(tb, tb + 0.35), tremida_forca=0.6)


def P20(tl, d):   # "…só que com quase…": a barra de energia sobe, com o 50 km/h embaixo
    kq = sv((tl - 0.15) / (d - 0.15))
    return INS(lambda t_: G14.insert_barras(tl, [0.012, 0.012 + 0.95 * kq], [("50 km/h", 70), None], [0xFF3F9BE0, 0xFFE5392F], 1.0))


def P21(tl, d):   # "…MIL vezes mais força.": "× 900" cresce e trinca a tela
    def f(t_):
        base = G14.insert_barras(tl, [0.012, 0.97], [("50 km/h", 70), None], [0xFF3F9BE0, 0xFFE5392F], 1.0,
                                 extra=lambda cv: G14.rotulo(cv, "× 900", OW / 2, OH * 0.47, cl(tl / 0.25), tam=300 * (1 + 0.04 * tl), cor=AMARELO))
        return G14.trinca(base, cl((tl - 0.12) / 0.3), OW * 0.55, OH * 0.42)
    return dict(INS(f), tremida=(0.0, 0.5), tremida_forca=1.0)


# ============================================================ 5. Tudo voa
def P22(tl, d):   # "E não é só tu.": no ar, ele olha para trás ("aflito")
    Pc = placa("CEN_voo"); st, pos, dr = _voo(Pc, tl, 3.2, rosto="aflito")
    st["fpose"] = lambda s_: dict(arremessado(H_, s_ + 3.2), cabeca=-6 + 10 * sv(s_ / 0.3))
    olhar(st, -dr * 0.9, -0.1)
    alvo = lambda s: V(AR) + [0.22 * (s + 3.2) - 0.35, 0, 0.62]
    est = dict(placa="CEN_voo", cam=cam(Pc, alvo, tl, d, 1.9, 1.98), atores=[st], hora="manha")
    fx(est, lambda cv, X: G14.linhas_velocidade(cv, tl, 0.9, 1, n=30, larg=6, semente=25))
    return est


def _voa_sprite(est, nome, xa, ya, xb, yb, tl, d, larg, giro=360.0, k0=0.0, borrao=6.0, trilha=True):
    k = cl((tl - k0) / max(1e-3, d - k0)); e = k * k * (3 - 2 * k) * 0.4 + k * 0.6

    def f(cv, X):
        x = xa + (xb - xa) * e; y = ya + (yb - ya) * e - 160 * math.sin(math.pi * k)
        if trilha:
            G14.linhas_velocidade(cv, tl, 0.8, 1, n=14, y0=(y - 120) / OH, y1=(y + 120) / OH, larg=8, semente=31)
        sprite(cv, nome, x, y, larg, ang=giro * e, borrao=borrao)
    fx(est, f)


def P23(tl, d):   # "Carro,": um carro sai do asfalto e voa para a direita, girando
    Pc = placa("CEN_rua")
    est = dict(placa="CEN_rua", cam=cam(Pc, (-0.2, 10.0, 1.6), tl, d, 1.3, 1.38), atores=[], hora="manha", prof_objs=8.0)
    _voa_sprite(est, "SP_carro", OW * 0.28, OH * 0.66, OW * 1.15, OH * 0.38, tl, d, OW * 0.75, giro=95)
    fx(est, lambda cv, X: G13.poeira(cv, tl, 0.6, n=40, semente=8, cor=0xFFD8CDB8, vento=2.0))
    return est


def P24(tl, d):   # "…ônibus,": um ônibus voa de lado, para a direita
    Pc = placa("CEN_rua")
    est = dict(placa="CEN_rua", cam=cam(Pc, (0.6, 16.0, 2.2), tl, d, 1.15, 1.22), atores=[], hora="manha", prof_objs=8.0)
    _voa_sprite(est, "SP_onibus", OW * -0.05, OH * 0.55, OW * 1.2, OH * 0.4, tl, d, OW * 1.25, giro=28)
    return est


def P25(tl, d):   # "…árvore,": uma árvore arrancada com raiz e terra
    Pc = placa("CEN_medio")
    est = dict(placa="CEN_medio", cam=cam(Pc, (-5.0, 7.5, 1.6), tl, d, 1.1, 1.16), atores=[], hora="manha", prof_objs=5.0)
    k = cl(tl / d)

    def f(cv, X):
        x = OW * (0.35 + 0.55 * k); y = OH * (0.52 - 0.12 * k); a = 35 * k
        cv.save(); cv.translate(x, y); cv.rotate(a); raiz_terra(cv, 0, OW * 0.36, OW * 0.13, tl); cv.restore()
        sprite(cv, "SP_arvore", x, y, OW * 0.95, ang=a, borrao=3.0)
        G14.papeis(cv, tl, 0.7, n=22, semente=41, cores=(0xFF6E9E48, 0xFF4E7F34, 0xFF5A3B24))
    fx(est, f)
    return est


def P26(tl, d):   # "…tudo que não está bem preso no chão sai disparado.": lixeiras, cadeiras, bicicleta, placas voando; os prédios ficam
    Pc = placa("CEN_geral")
    est = dict(placa="CEN_geral", cam=cam(Pc, (-2.6, 10.0, 1.4), tl, d, 1.35, 1.1, curva=suave), atores=[], hora="manha", prof_objs=8.0)
    itens = [("SP_lixo", 0.05, 0.62, 0.30, 0.0), ("SP_mesa", 0.2, 0.7, 0.26, 0.5), ("SP_bike", 0.1, 0.56, 0.32, 1.1), ("SP_mesa", 0.0, 0.5, 0.22, 1.7),
             ("SP_lixo", 0.25, 0.75, 0.24, 2.2), ("SP_carro", 0.05, 0.64, 0.42, 0.9)]

    def f(cv, X):
        G13.poeira(cv, tl, 1.0, n=120, semente=6, cor=0xFFE0D4BC, vento=2.4)
        for i, (nome, x0, y0, larg, t0) in enumerate(itens):
            k = (tl - t0) / 1.6
            if 0 < k < 1:
                x = OW * (x0 + 1.2 * k); y = OH * (y0 - 0.18 * k) - 120 * math.sin(math.pi * k)
                sprite(cv, nome, x, y, OW * larg, ang=(220 + 90 * i) * k * (1 if i % 2 else -1), borrao=4.0)
        G14.papeis(cv, tl, 1.0, n=50, semente=43)
    fx(est, f)
    return est


# ============================================================ 6. O vento
def P27(tl, d):   # "O ar também não para.": as nuvens disparam para a direita; uma bandeira estica na horizontal
    Pc = placa("CEN_voo")
    est = dict(placa="CEN_voo", cam=cam(Pc, lambda s: (-1.5 + 2.2 * s, 30.0, 9.5 + 0.6 * s), tl, d, 1.2, 1.28), atores=[], hora="manha", prof_objs=20.0)
    fx(est, lambda cv, X: (G14.nuvens_disparando(cv, tl, 1.0, 0.0, 0.42), G14.bandeira(cv, OW * 0.22, OH * 0.62, OH * 0.3, tl, 1.0),
                           G14.papeis(cv, tl, 0.6, n=20, semente=45, y0=0.45, y1=0.9)))
    return est


def P28(tl, d):   # "Vira um vento de mil e quinhentos quilômetros por hora.": toldos arrancados, papéis e folhas na horizontal
    Pc = placa("CEN_rua")
    est = dict(placa="CEN_rua", cam=cam(Pc, (-1.5, 12.0, 1.2), tl, d, 1.25, 1.32), atores=[], hora="manha", prof_objs=6.0,
               tremida=(0.0, d), tremida_forca=0.3)
    kr = cl((tl - wl("P28", "mil") + 0.1) / 0.4)

    def f(cv, X):
        for i in range(5):        # pedaços de toldo listrado voando
            k = ((tl + 0.45 * i) / 1.4) % 1.0
            x = OW * (-0.2 + 1.4 * k); y = OH * (0.28 + 0.12 * i) - 80 * math.sin(math.pi * k)
            cv.save(); cv.translate(x, y); cv.rotate(400 * k + 70 * i); cv.scale(1.0, 0.4 + 0.6 * abs(math.sin(tl * 6 + i)))
            for j in range(4):
                cv.drawRect(skia.Rect.MakeXYWH(-120 + j * 60, -45, 60, 90), pt([0xFFE0473A, 0xFFF5F0E6][j % 2], 0.95))
            cv.restore()
        G14.papeis(cv, tl, 1.0, n=70, semente=47)
        G14.rotulo(cv, "1.500 km/h", OW * 0.5, OH * 0.15, kr, tam=130)
    fx(est, f)
    return est


def P29(tl, d):   # "Quase QUATRO vezes a rajada mais forte que já mediram no planeta.": 408 km/h × 1.500 km/h → × 3,7
    a1 = 0.26 * sv(tl / 0.45); a2 = 0.97 * sv((tl - 0.25) / 0.6); k4 = cl((tl - wl("P29", "quatro") + 0.05) / 0.35)
    kr = cl((tl - wl("P29", "rajada") + 0.2) / 0.4)
    def f(t_):
        img = G14.insert_barras(tl, [a1, a2], [("408 km/h", 66, "MAIOR RAJADA JÁ MEDIDA" if kr > 0 else None), ("1.500 km/h", 74)],
                                [0xFF7FB2E0, 0xFFFF8A1F], 1.0, titulo="× 3,7", k_tit=k4)
        z = 1.0 + 0.05 * sv(tl / d)
        if z > 1.001:
            Mz = cv2.getRotationMatrix2D((OW * 0.62, OH * 0.5), 0, z); img = cv2.warpAffine(img, Mz, (OW, OH), borderMode=cv2.BORDER_REFLECT)
        return img
    return INS(f)


# ============================================================ 7. O mar foge
def P30(tl, d):   # "E o mar?": o Atlântico entre o Brasil (esquerda) e a África (direita), mar calmo
    return INS(lambda t_: G14.insert_mapa_atlantico(tl, zoom=1.0 + 0.06 * sv(tl / d)))


def P31(tl, d):   # "Aqui no Brasil, ele faria o contrário do que tu imagina:": a onda "esperada" na costa é riscada; "?"
    kx = cl((tl - wl("P31", "contrário") + 0.1) / 0.7)
    return INS(lambda t_: G14.insert_mapa_atlantico(tl, k_onda=cl((tl - 0.2) / 0.5), k_x=kx, zoom=1.06 + 0.12 * sv(tl / d), foco=(0.42, 0.52)))


def P32(tl, d):   # "…ia fugir da praia,": a água recua da costa, a faixa de areia aparece, barquinhos encalhados
    return INS(lambda t_: G14.insert_mapa_atlantico(tl, k_recua=sv(tl / (d * 0.8)), zoom=1.45 + 0.1 * sv(tl / d), foco=(0.36, 0.53)))


def P33(tl, d):   # "…correndo na direção da África.": a massa de água corre para a direita, seta grande até a África
    return INS(lambda t_: G14.insert_mapa_atlantico(tl, k_recua=1.0, k_corre=sv(tl / (d * 0.85)), zoom=1.3 - 0.3 * sv(tl / d), foco=(0.42 + 0.08 * sv(tl / d), 0.52)))


# ============================================================ 8. Duzentos gramas
def P34(tl, d):   # "Ah, e sem o giro, tu ainda ficaria um pouquinho mais pesado.": sentado na rua bagunçada; a balança desliza; ele sobe
    Pc = placa("CEN_calcada"); p0 = (CALC_X, 7.7, 0.15); dr = direcao_tela(Pc, LESTE)
    tlev = 2.4; tsobe = 3.3; kl = sv((tl - tlev) / 0.8); ks = cl((tl - tsobe) / 0.5); ksob = sv(ks)
    bal = V((CALC_X, 8.75, 0.15))          # a balança vem da direita e para diante dos pés (nunca passa por baixo das pernas)
    pos = V(p0) + V(LESTE) * 1.05 * ksob + [0, 0, 0.055 * ksob + 0.2 * math.sin(math.pi * ks)]       # o pulinho para cima da balança
    st = ator(tr(H_, Pc, tuple(pos), "perfil", dr, "aflito"), tl)
    def fp(s):
        a = sentado_chao(H_, s); b = pose(H_, "perfil", s, braco_d=-8, antebraco_d=-14, braco_e=6, antebraco_e=-10)
        return mistura(a, b, sv((s - tlev) / 0.8))
    st["fpose"] = fp
    st["rosto"] = H_.A.rosto_com_piscada("aflito" if tl < 1.4 else "curioso", tl)
    olhar(st, 0.5 * dr if 1.0 < tl < tlev else 0.0, 0.4 if 1.0 < tl < tlev else 0.0)
    est = dict(placa="CEN_calcada", cam=cam(Pc, lambda s: (CALC_X - 0.2, 8.1 + 0.4 * sv((s - tsobe) / 0.6), 0.85 + 0.25 * sv((s - tlev) / 0.8) - 0.32 * sv((s - tsobe) / 0.6)), tl, d, 1.42, 1.36, curva=suave), atores=[st], hora="manha")
    kb = sv((tl - 0.6) / 1.0)

    def lixo(cv, X):         # a rua bagunçada: papéis e folhas espalhados no chão
        for i in range(26):
            x, y = X.tela((CALC_X + (G14._h(i, 3) - 0.5) * 1.6, 6.0 + 6.0 * G14._h(i, 4), 0.155))
            cv.save(); cv.translate(x, y); cv.rotate(G14._h(i, 5) * 360); cv.scale(1.0, 0.35)
            cv.drawRect(skia.Rect.MakeXYWH(-22, -14, 44, 28), pt([0xFFF4EFE4, 0xFFDCC08A, 0xFF6E9E48][i % 3], 0.9)); cv.restore()
        bx, by = X.tela(tuple(bal + V(LESTE) * 1.6 * (1 - kb))); bx2, _ = X.tela(tuple(bal + V(LESTE) * 1.6 * (1 - kb) + [0, 0.33, 0]))
        G14.balanca(cv, bx, by, abs(bx2 - bx) * 1.0, tl, persp=0.3)
    obj(est, lixo)
    return est


def P35(tl, d):   # "Uns duzentos gramas…": o visor da balança gira e marca "+200 g"
    return INS(lambda t_: G14.insert_balanca(tl, cl((tl - 0.1) / (wl("P35", "gramas") - 0.1)), zoom=1.0 + 0.08 * sv(tl / d)))


def P36(tl, d):   # "…a mais.": close indignado ("aflito") olhando para a câmera (gag)
    Pc = placa("CEN_close"); v = vista_de(Pc, (0.05, -1.0))
    st = ator(tr(H_, Pc, CL_C, v, 1, "aflito"), tl)
    st["fpose"] = lambda s: maos_forma(H_, v, s, {"d": (82, 58)}, sv((s - 0.1) / 0.3), cabeca=-4)
    st["rosto"] = H_.A.rosto_com_piscada("aflito", tl); olhar(st, 0.0, 0.0)
    return dict(placa="CEN_close", cam=cam(Pc, _cabeca_mundo(H_, CL_C, -0.12), tl, d, 1.55, 1.62), atores=[st], hora="manha")


# ============================================================ 9. Os polos
def P37(tl, d):   # "Sabe quem ia ficar de boa?": close erguendo a sobrancelha ("curioso")
    Pc = placa("CEN_close"); v = vista_de(Pc, (0.25, -1.0))
    st = ator(tr(H_, Pc, CL_C, v, direcao_tela(Pc, (0.25, -1.0)), "curioso"), tl)
    st["fpose"] = lambda s: pose(H_, v, s, cabeca=5 * sv((s - 0.3) / 0.5), braco_d=6, antebraco_d=10, braco_e=-6, antebraco_e=-10)
    st["rosto"] = H_.A.rosto_com_piscada("curioso", tl); olhar(st, 0.3 * math.sin(tl * 1.3), -0.1)
    return dict(placa="CEN_close", cam=cam(Pc, _cabeca_mundo(H_, CL_C, -0.12), tl, d, 1.45, 1.62, curva=suave), atores=[st], hora="manha")


def P38(tl, d):   # "Só quem estivesse exatamente em cima do Polo Norte…": a câmera sobe até o Polo Norte; "0 km/h"
    k = suave(min(1.0, tl / (d * 0.85))); kr = cl((tl - wl("P38", "polo") + 0.1) / 0.4)
    return INS(lambda t_: G14.insert_globo(tl, -40.0 - 8 * tl, lat0=6.0 + 72.0 * k, R=450 + 40 * k,
                                           extras=lambda cv, G: (G14.rotulo(cv, "0 km/h", OW / 2, OH * 0.15, kr, tam=130),
                                                                 G14.alfinete(cv, *G.tela(89.0, 0.0)[:2], kr, tl, txt="POLO NORTE"))))


def P39(tl, d):   # "…ou do Polo Sul.": o globo gira até o Polo Sul; "0 km/h"
    k = sv(tl / 0.35); kr = cl((tl - 0.3) / 0.35)
    return INS(lambda t_: G14.insert_globo(tl, -40.0 - 8 * (tl + 2.9), lat0=78.0 - 156.0 * k, R=490,
                                           extras=lambda cv, G: (G14.rotulo(cv, "0 km/h", OW / 2, OH * 0.15, kr, tam=130),
                                                                 G14.alfinete(cv, *G.tela(-89.0, 0.0)[:2], kr, tl, txt="POLO SUL"))))


def _polo_extras(cv, st, x, y, tam, t):
    """Gorro, cachecol e a caneca fumegante do Heitor no polo (por cima do boneco)."""
    P = st["P"]; u = tam / P.altura_H; dr = st["direcao"]
    hx, hy = x, y - (P.altura_H - 0.5 - st["pose"].get("raiz", [0, 0])[1]) * u
    G14.cachecol(cv, hx, hy + 0.62 * u, u, dr, t)
    G14.gorro(cv, hx, hy - 0.05 * u, u, dr)
    mx, my = M.mao_px(st, x, y, tam, "d"); G14.caneca(cv, mx, my + 0.02 * tam, tam / AE.altura(P), t)


def P40(tl, d):   # "Lá, o chão praticamente não se mexe.": o planetinha: no topo do globo, ele sentado de PERFIL numa cadeira de praia no gelo
    def f(t_):
        def ex(cv, G):
            x, y, _ = G.tela(90.0, 0.0); u_m = G.R * 0.27
            G14.cadeira_praia(cv, x + 0.25 * u_m, y + 0.02 * u_m, u_m, 1)
            p = sentado_chao(H_, tl)
            u = AE.altura(H_) / H_.altura_H; p["raiz"] = [0.0, H_.H.PROP["barra_camisa"] - 0.4 / u]
            p.update(coxa_d=-82, canela_d=60, coxa_e=-78, canela_e=66, tronco=-14)
            f2 = ik_estavel(H_, "perfil", p, "d", (0.55, -3.2)); p["braco_d"] = f2["braco_d"]; p["antebraco_d"] = f2["antebraco_d"]; p["dedos_d"] = H_.G.mao("segurar")
            boneco(cv, H_, x - 0.1 * u_m, y + 0.02 * u_m, u_m * AE.altura(H_), "perfil", 1, p, H_.A.rosto_com_piscada("sereno", tl),
                   extras=lambda c2, st, xx, yy, tam: _polo_extras(c2, st, xx, yy, tam, tl))
            for i in range(7):     # coisas voando em volta do planeta (o resto da Terra no caos)
                a = math.radians(200 + 26 * i + 40 * tl); rr = G.R * (1.12 + 0.08 * (i % 3))
                ox, oy = G.cx + math.cos(a) * rr, G.cy + math.sin(a) * rr * 0.9
                nome = ("SP_carro", "SP_lixo", "SP_mesa", "SP_bike")[i % 4]
                sprite(cv, nome, ox, oy, G.R * 0.22, ang=tl * 120 + 50 * i, borrao=1.0)
        return G14.insert_globo(tl, -40.0 - 4 * tl, lat0=22.0, R=1000, cy=0.95, rot=-6 + 12 * sv(tl / d), extras=ex)
    return INS(f)


# ============================================================ 10. Um dia de um ano
def P41(tl, d):   # "Mas o pior vem depois.": close ("preocupacao"); a luz cai e a vinheta fecha
    Pc = placa("CEN_close"); v = vista_de(Pc, (0.05, -1.0)); k = sv((tl - 0.2) / (d - 0.4))
    st = ator(tr(H_, Pc, CL_C, v, 1, "preocupacao"), tl)
    st["fpose"] = lambda s: pose(H_, v, s, cabeca=-5 * sv(s / 0.8), braco_d=4, antebraco_d=8, braco_e=-4, antebraco_e=-8)
    st["rosto"] = H_.A.rosto_com_piscada("preocupacao", tl); olhar(st, 0.0, 0.15)

    def vinheta(img):
        h, w = img.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h * 0.42) / (h / 2)) ** 2)
        m = np.clip((r - (0.95 - 0.45 * k)) / 0.45, 0, 1)[..., None] * 0.85 * k
        return (img.astype(np.float32) * (1 - m)).astype(np.uint8)
    return dict(placa="CEN_close", cam=cam(Pc, _cabeca_mundo(H_, CL_C, -0.1), tl, d, 1.45, 1.85, curva=suave), atores=[st], hora="manha",
                exp_extra=-0.75 * k, pos_final=[vinheta])


def P42(tl, d):   # "Com a Terra parada, um dia não dura mais vinte e quatro horas…": relógio de 24 h; os ponteiros giram e travam
    tv = wl("P42", "horas") + 0.1; kt = cl((tl - tv) / 0.6)
    s = min(tl, tv); am = 360 * 1.6 * s * s; ah = am / 24
    return INS(lambda t_: G14.insert_relogio(tl, ah, am, k_trava=kt if tl > tv else 0.0, k_rot=cl((tl - wl("P42", "vinte") + 0.1) / 0.4)))


def P43(tl, d):   # "…dura um ano inteiro.": as 365 folhas voam de uma vez; "1 DIA = 1 ANO"
    return INS(lambda t_: G14.insert_calendario(tl, sv((tl - 0.05) / 1.2), cl((tl - wl("P43", "ano") + 0.1) / 0.4)))


def P44(tl, d):   # "Seis meses de sol direto na cabeça…": meio-dia, sol a pino parado; ondas de calor; ele sua; o sorvete derrete
    Pc = placa("MD_calcada"); p0 = (CALC_X, 8.6, 0.15); dr = direcao_tela(Pc, LESTE)
    st = ator(tr(H_, Pc, p0, "perfil", dr, "exausto"), tl)
    st["fpose"] = lambda s: pose(H_, "perfil", s, cabeca=8, tronco=4, braco_e=4, antebraco_e=-6)
    st["rosto"] = H_.A.rosto_com_piscada("exausto", tl)
    kd = sv(tl / d)
    com_casquinha(st, derrete=0.4 + 0.6 * kd, ang=-8 - 14 * kd, tl=tl)
    k = suave(min(1.0, tl / (d * 0.7)))
    alvo = lambda s: (CALC_X - 0.2, 8.75, 2.6 - 1.55 * suave(min(1.0, s / (d * 0.7))))
    est = dict(placa="MD_calcada", cam=cam(Pc, alvo, tl, d, 1.35, 1.45), atores=[st], hora="md", pos_final=[lambda img: G13.calor(img, tl, 1.0)])

    def f(cv, X):
        cv.drawCircle(OW * 0.5, -OH * 0.02 + 220 * k, 420, pt(0xFFFFF6D8, 0.45, MaskFilter=G14._blur(160)))
        hx, hy, u = X.cabeca(0, 0.0, 0.0); G14.suor(cv, hx + dr * 0.2 * u, hy - 0.15 * u, u * H_.altura_H / AE.altura(H_), tl, cl(tl / 0.5))
        mx, my = X.mao(0, "d")[0]
        for i in range(3):        # pingos de sorvete caindo no chão
            ff = ((tl * 1.4) + i / 3) % 1.0
            cv.drawCircle(mx - 4 + 6 * i, my + 30 + ff * 380, 7, pt(0xFFF6A3C0, 0.9 * (1 - ff * 0.3)))
    fx(est, f)
    return est


def P45(tl, d):   # "…e seis meses de noite.": o mesmo lugar à noite; ele de lanterna, tremendo de frio
    Pc = placa("NT_calcada"); dr = direcao_tela(Pc, LESTE)
    jit = 0.004 * math.sin(tl * 47) + 0.003 * math.sin(tl * 31 + 1.0)
    p0 = (CALC_X, 8.6 + jit, 0.15)
    st = ator(tr(H_, Pc, p0, "perfil", dr, "preocupado"), tl)
    st["fpose"] = lambda s: pose(H_, "perfil", s, cabeca=10, tronco=6, braco_e=5, antebraco_e=-22)
    st["rosto"] = H_.A.rosto_com_piscada("preocupado", tl)
    st["objeto_mao"] = ("d", G14.lanterna_mao(-6.0)); st["ajuste"] = segura_casquinha("d", 0.0)
    est = dict(placa="NT_calcada", cam=cam(Pc, (CALC_X - 0.2, 8.8, 1.05), tl, d, 1.35, 1.48, curva=suave), atores=[st], hora="noite_fria")

    def f(cv, X):
        (mx, my), u = X.mao(0, "d")
        G14.facho(cv, mx + dr * 20, my, 10 if dr > 0 else 170, OW * 0.95, 1.0, abre=26)
        hx, hy, uh = X.cabeca(0, 0.0, 0.0)
        for i in range(2):      # o bafo de frio
            ff = (tl * 0.8 + i / 2) % 1.0
            cv.drawCircle(hx + dr * (0.6 + 0.9 * ff) * uh, hy + 0.25 * uh - ff * 0.4 * uh, (0.12 + 0.3 * ff) * uh, pt(0xFFE8F0FF, 0.35 * (1 - ff), MaskFilter=G14._blur(0.1 * uh)))
        G14.estrelas(cv, tl, 0.8, y1=0.18, n=60)
    fx(est, f)
    return est


# ============================================================ 11. Calma
def P46(tl, d):   # "Calma:": a luz normal volta; ele solta o ar, mão no peito
    Pc = placa("CEN_medio"); v = vista_de(Pc, (0.4, -1.0))
    st = ator(tr(H_, Pc, CL_C, v, direcao_tela(Pc, (0.4, -1.0)), "sereno"), tl)

    def fp(s):
        p = pose(H_, v, s, cabeca=-4 * sv(s / 0.4), braco_e=-6, antebraco_e=-10)
        f = ik_estavel(H_, v, p, "d", (0.18 * (1 if H_.G.lado_tela(v, "d") < 0 else -1) * -1, -3.9))
        k = sv(s / 0.3); p["braco_d"] += (f["braco_d"] - p["braco_d"]) * k; p["antebraco_d"] += (f["antebraco_d"] - p["antebraco_d"]) * k; p["dedos_d"] = H_.G.mao("aberta")
        return p
    st["fpose"] = fp; st["rosto"] = H_.A.rosto_com_piscada("sereno", tl + 0.2)
    return dict(placa="CEN_medio", cam=cam(Pc, _cabeca_mundo(H_, CL_C, -0.35), tl, d, 1.3, 1.36), atores=[st], hora="manha")


def P47(tl, d):   # "…a Terra está freando de verdade,": a Terra girando, um freio minúsculo encostado nela
    def ex(cv, G):
        x, y = G.cx + G.R * 0.995, G.cy - G.R * 0.1
        G14.freio_cartum(cv, x, y, 0.32, 1.0)
        G14.rotulo(cv, "FREANDO…", OW / 2, OH * 0.15, cl((tl - wl("P47", "freando") + 0.1) / 0.4), tam=110, cor=BRANCO)
        cv.drawCircle(x + 6, y, 50, borda(AMARELO, 6, 0.6 + 0.3 * math.sin(tl * 4)))
    return INS(lambda t_: G14.insert_globo(tl, -30.0 - 30 * tl, lat0=8.0, R=430 * (1 + 0.07 * sv(tl / d)), cx=0.47, extras=ex))


def P48(tl, d):   # "…mas tão devagar que o dia fica só uns dois milésimos de segundo…": cronômetro "+0,002 s"
    return INS(lambda t_: G14.insert_cronometro(tl, cl((tl - wl("P48", "dois") + 0.1) / 0.6), zoom=1.0 + 0.12 * sv(tl / d)))


def P49(tl, d):   # "…mais longo a cada cem anos.": o contador passa de 2026 para 2126; ele ri aliviado ("sorriso")
    Pc = placa("CEN_close"); v = vista_de(Pc, (0.05, -1.0))
    st = ator(tr(H_, Pc, CL_C, v, 1, "sorriso"), tl)
    st["fpose"] = lambda s: pose(H_, v, s, cabeca=3 * math.sin(s * 3.2), tronco=1.5 * math.sin(s * 3.2 + 0.4), braco_d=5, antebraco_d=8, braco_e=-5, antebraco_e=-8)
    st["rosto"] = H_.A.rosto_com_piscada("sorriso" if tl > 0.5 else "sereno", tl)
    est = dict(placa="CEN_close", cam=cam(Pc, _cabeca_mundo(H_, CL_C, -0.1), tl, d, 1.6, 1.42, curva=suave), atores=[st], hora="manha")
    kc = cl((tl - 0.05) / (wl("P49", "anos") - 0.05 + 0.2))
    fx(est, lambda cv, X: G14.contador_anos(cv, OW / 2, OH * 0.17, kc, tl))
    return est


# ============================================================ 12. Comenta e parte 2
def P50(tl, d):   # "E aí, onde tu ia querer estar quando a Terra parasse?": sorvete novo; olha a câmera; três balões atrás
    Pc = placa("CEN_medio"); v = vista_de(Pc, (0.25, -1.0))
    st = ator(tr(H_, Pc, CL_C, v, direcao_tela(Pc, (0.25, -1.0)), "curioso"), tl)
    st["fpose"] = lambda s: pose(H_, v, s, cabeca=4 * math.sin(s * 1.1), braco_e=-6, antebraco_e=-10)
    st["rosto"] = H_.A.rosto_com_piscada("curioso", tl); olhar(st, 0.0, 0.0)
    com_casquinha(st, ang=6, tl=tl)
    est = dict(placa="CEN_medio", cam=cam(Pc, _cabeca_mundo(H_, CL_C, 0.0), tl, d, 1.25, 1.36, curva=suave), atores=[st], hora="manha")
    t_e = wl("P50", "estar")

    def f(cv, X):
        hx, hy, u = X.cabeca(0, 0.0, 0.0)
        for i, (des, dx, dy) in enumerate(((G14.mini_rua, -1.85, -0.75), (G14.mini_polo, 0.0, -1.85), (G14.mini_aviao, 1.85, -0.75))):
            G14.balao(cv, hx + dx * u, hy + dy * u, 0.8 * u, cl((tl - (t_e - 0.9) - 0.35 * i) / 0.4), des, tl)
    obj(est, f)
    return est


def P51(tl, d):   # "Comenta aí!": ele aponta para a câmera (mão do próprio lado); ícone de comentário
    Pc = placa("CEN_medio"); v = vista_de(Pc, (0.25, -1.0))
    st = ator(tr(H_, Pc, CL_C, v, direcao_tela(Pc, (0.25, -1.0)), "sorriso"), tl)
    st["fpose"] = lambda s: maos_forma(H_, v, s, {"d": (40, 60)}, sv(s / 0.25), mao="apontar", palma=False, cabeca=-3)
    st["rosto"] = H_.A.rosto_com_piscada("sorriso", tl); olhar(st, 0.0, 0.0)
    est = dict(placa="CEN_medio", cam=cam(Pc, _cabeca_mundo(H_, CL_C, -0.3), tl, d, 1.42, 1.55, curva=saida), atores=[st], hora="manha")
    fx(est, lambda cv, X: G14.icone_comentario(cv, OW * 0.74, OH * 0.3, cl((tl - 0.05) / 0.35), tl))
    return est


def P52(tl, d):   # "E segue aí pra ver, na parte dois,": acena e aponta para cima; "PARTE 2"
    Pc = placa("CEN_medio"); v = vista_de(Pc, (0.25, -1.0))
    st = ator(tr(H_, Pc, CL_C, v, direcao_tela(Pc, (0.25, -1.0)), "alegria"), tl)
    tp = wl("P52", "parte") - 0.3

    def fp(s):
        if s < tp:
            w = 10 * math.sin(2 * math.pi * 1.2 * s)
            return maos_forma(H_, v, s, {"d": (50, 8 + w)}, sv(s / 0.3), mao="acenar")
        return maos_forma(H_, v, s, {"d": (30, 0)}, 1.0, mao="apontar", palma=False)
    st["fpose"] = fp; st["rosto"] = H_.A.rosto_com_piscada("alegria", tl); olhar(st, 0.0, -0.1 if tl < tp else -0.6)
    est = dict(placa="CEN_medio", cam=cam(Pc, _cabeca_mundo(H_, CL_C, -0.35), tl, d, 1.45, 1.22, curva=suave), atores=[st], hora="manha")
    fx(est, lambda cv, X: G14.etiqueta_parte2(cv, OW * 0.5, OH * 0.17, cl((tl - tp - 0.2) / 0.4), tl))
    return est


def P53(tl, d):   # "…o que acontece com os oceanos.": a Terra escura parada, os oceanos escorrendo para os polos; segura até o fim
    est = INS(lambda t_: G14.insert_oceanos(tl, sv((tl - 0.2) / 2.4), zoom=1.0 + 0.12 * sv(tl / d)))
    est["fim"] = sv((tl - (d - 0.6)) / 0.6)
    return est


# ============================================================ lista de planos (inícios do planejamento aprovado, entre palavras)
import decupagem_ep14 as DEC      # noqa: E402
INICIOS = [it[0] for _, itens in DEC.SEQ for it in itens]
assert len(INICIOS) == 53
ENTRADAS = {"P06": "crash", "P07": "crash", "P08": "chicote", "P18": "crash", "P21": "crash", "P24": "chicote", "P35": "crash", "P39": "chicote",
            "P45": "fusao", "P46": "fusao", "P48": "crash", "P53": "fusao"}


def _planos():
    out = []
    for i, ini in enumerate(INICIOS):
        pid = f"P{i + 1:02d}"; fim = INICIOS[i + 1] if i + 1 < len(INICIOS) else FIM_TOTAL
        out.append((pid, ini, fim, globals()[pid], None if i == 0 else ENTRADAS.get(pid, "corte")))
    return out


PLANOS = _planos(); INI = {p[0]: p[1] for p in PLANOS}; DUR = {p[0]: p[2] - p[1] for p in PLANOS}; DUR_TOTAL = PLANOS[-1][2]
ANTERIOR = {PLANOS[i][0]: PLANOS[i - 1][0] for i in range(1, len(PLANOS))}

# mapa fala → imagem: a palavra-chave de cada plano e a ação que aparece nela
MAPA = [("imagina", "P01", "lambendo a casquinha"), ("andando", "P02", "anda de perfil"), ("sorvete", "P03", "a casquinha em macro"),
        ("nada", "P04", "o centro normal"), ("terra", "P05", "a Terra girando"), ("para", "P06", "a Terra trava"), ("girar", "P07", "o susto"),
        ("mudar", "P08", "dá de ombros"), ("girando", "P09", "o mini-Heitor no globo"), ("brasil", "P10", "o alfinete no Brasil"),
        ("pé", "P11", "o tênis pisando"), ("mil", "P12", "o velocímetro"), ("junto", "P13", "tudo desliza para a direita"),
        ("freia", "P14", "o freio e as faíscas"), ("para", "P15", "os pés param; congela"), ("não", "P16", "ele tomba e voa"),
        ("leste", "P17", "LESTE →"), ("som", "P18", "anéis de choque"), ("carro", "P19", "o carro de teste bate"), ("quase", "P20", "a barra sobe"),
        ("mil", "P21", "× 900"), ("só", "P22", "olha para trás"), ("carro", "P23", "o carro voa"), ("ônibus", "P24", "o ônibus voa"),
        ("árvore", "P25", "a árvore arrancada"), ("disparado", "P26", "tudo voando"), ("ar", "P27", "as nuvens disparam"),
        ("vento", "P28", "toldos e papéis"), ("quatro", "P29", "× 3,7"), ("mar", "P30", "o Atlântico"), ("contrário", "P31", "a onda riscada"),
        ("praia", "P32", "o mar recua"), ("áfrica", "P33", "a água corre para a África"), ("pesado", "P34", "a balança"),
        ("duzentos", "P35", "+200 g"), ("mais", "P36", "o close indignado"), ("boa", "P37", "a sobrancelha"), ("norte", "P38", "o Polo Norte"),
        ("sul", "P39", "o Polo Sul"), ("mexe", "P40", "o Heitor de gorro no polo"), ("pior", "P41", "a luz cai"), ("horas", "P42", "o relógio trava"),
        ("ano", "P43", "1 DIA = 1 ANO"), ("sol", "P44", "o sol a pino"), ("noite", "P45", "a noite, a lanterna"), ("calma", "P46", "mão no peito"),
        ("freando", "P47", "o freio minúsculo"), ("milésimos", "P48", "+0,002 s"), ("cem", "P49", "2026 → 2126"), ("parasse", "P50", "os três balões"),
        ("comenta", "P51", "aponta; ícone de comentário"), ("parte", "P52", "PARTE 2"), ("oceanos", "P53", "os oceanos escorrem")]


# ============================================================ legendas
DESTAQUES = {"IMAGINA", "SORVETE", "TERRA", "PARA", "GIRAR", "BRASIL", "MIL", "QUINHENTOS", "LESTE", "SOM", "CINQUENTA", "FORÇA", "CARRO", "ÔNIBUS",
             "ÁRVORE", "DISPARADO", "AR", "VENTO", "QUATRO", "RAJADA", "MAR", "PRAIA", "ÁFRICA", "PESADO", "DUZENTOS", "POLO", "NORTE", "SUL",
             "PIOR", "ANO", "SOL", "NOITE", "CALMA", "FREANDO", "MILÉSIMOS", "CEM", "COMENTA", "PARTE", "OCEANOS"}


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
            if st.get("ajuste"):
                fp = (lambda f0, aj, v_: (lambda s: aj(dict(f0(s)), v_)))(fp, st["ajuste"], st["vista"])
            try:
                st["pose"] = _suave(lambda s_: MN.vivo(P, fp, max(0.0, s_)), max(0.0, st.get("_t", tl)))
            except Exception:
                st["pose"] = fp(max(0.0, st.get("_t", tl)))
        elif st.get("fpose"):
            fp = st["fpose"]
            if st.get("ajuste"):
                fp = (lambda f0, aj, v_: (lambda s: aj(dict(f0(s)), v_)))(fp, st["ajuste"], st["vista"])
            st["pose"] = _suave(fp, max(0.0, st.get("_t", tl)))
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
    return est


def estado(t):
    pid, ini, fim, fn, ent = plano_em(t); tl = t - ini
    est = fn(tl, fim - ini); est.update(id=pid, tl=tl, entrada=ent, t=t, dur=fim - ini)
    pos_estado(est, tl, fim - ini)
    return est


_BASE = {}
_FOTO = {}


def foto(pid, tl):
    """Imagem de outro plano (o fundo do insert da casquinha): renderizada uma vez por processo."""
    if (pid, tl) not in _FOTO:
        _FOTO[(pid, tl)] = quadro_base(INI[pid] + tl)
    return _FOTO[(pid, tl)]


def quadro_base(t, n=None):
    """Imagem do quadro sem legenda nem marca d'água (também usada nas transições)."""
    key = round(t * FPS * 2) / 2
    if key in _BASE:
        return _BASE[key]
    n = int(round(t * FPS)) if n is None else n
    est = estado(t); tl = est["tl"]
    if est.get("insert"):
        img = est["insert"](t)
    else:
        img, _ = render_cena(est, n, t, tl)
    for f in est.get("pos_final", []):
        img = f(img)
    if est.get("fim"):
        img = (img.astype(np.float32) * (1 - 0.92 * est["fim"])).astype(np.uint8)
    _BASE[key] = img
    if len(_BASE) > 40:
        _BASE.pop(next(iter(_BASE)))
    return img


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
    if ent == "fusao" and tl < 0.4:
        prev = _fim_anterior(est["id"]); k = sv(tl / 0.4); img = (prev * (1 - k) + img * k).astype(np.uint8)
    elif ent == "crash" and tl < 0.2:
        img = V22.crash(img, tl / 0.2)
    elif ent == "chicote" and tl < 0.16:
        img = V22.chicote(img, tl / 0.16, 1)            # o chicote corre para a direita (leste), como tudo no episódio
    trm = est.get("tremida")
    if trm and trm[0] <= tl <= trm[1]:
        rng = np.random.default_rng(n); f = est.get("tremida_forca", 1.0)
        amp = 0.012 * OW * f * (1 - 0.7 * (tl - trm[0]) / max(1e-3, trm[1] - trm[0]))
        Mt = np.float32([[1.03, 0, rng.uniform(-amp, amp) - 0.015 * OW], [0, 1.03, rng.uniform(-amp, amp) - 0.015 * OH]])
        img = cv2.warpAffine(img, Mt, (OW, OH), borderMode=cv2.BORDER_REFLECT)
    img = V22.acabamento(img, n, vinheta=0.75 if est.get("insert") else 1.05, papel=0.0, grao=0.0)
    img = HD.final_hd(img)
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.drawImage(GF.skimg(img), 0, 0)
    if legenda and t < FIM_VOZ + 0.1 and not est.get("sem_legenda"):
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
    a = sys.argv; N = int(round(DUR_TOTAL * FPS))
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
