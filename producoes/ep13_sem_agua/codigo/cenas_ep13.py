#!/usr/bin/env python3
"""EP13 "E se o Brasil ficasse 30 dias sem água?" — decupagem, animação e composição.
Segue o PLANEJAMENTO autorizado pelo diretor em 18/12/2026 ("Pode", com as 7 propostas: ~163 s, contador DIA 1 → DIA 30 →
"30 DIAS?", números só ilustrativos, banho só sugerido, gado só em silhueta ao longe, notícia e banco genéricos, título
"E se o Brasil ficasse 30 dias sem água?"): 88 planos, narração integral do roteiro, protagonista Caio (escolhido pelo
diretor em 18/12/2026) e os figurantes da minissérie (o de camiseta verde troca para vinho neste episódio).
Motor: motor_ep13.py (padrão aprovado: rosto v24 chamativo, HD, lente cinematográfica, sombra da silhueta, mãos naturais).
Regras permanentes: olho branco arregalado só no P08 (o único susto); braço nunca cruzando nem mão no rosto; sentado de
corpo inteiro só de perfil; vista seguindo o passo; mão nunca atravessa o apoio; nada robótico (tempos desencontrados);
ator dentro do quadro (pré-QA); balde e galão pela alça; celular erguido ao lado do rosto.
Mudanças de encenação em relação ao planejamento (no README): sem plano de espelho com reflexo 3D do personagem (o reflexo é
desenhado no vidro, como no EP09); o caminhão-pipa já está parado na rua (a chegada é sugerida pela poeira e pelo travelling);
os carrinhos lotados viram fardos carregados pela alça; o "menino" do gag é um rapaz (não há criança no elenco de figurantes);
o protagonista se senta num balde virado (no lugar do degrau); no P50 ele sacode a garrafa vazia acima da cabeça (a mão na
boca reprova no QA de mão no rosto); sem ônibus nem semáforo no P78/P79 (os figurantes param e a imagem congela).
Uso: cenas_ep13.py [--png pasta --quadros ID,ID:s,N...] | [--seg arq --de N --ate M] | (sem argumentos: vídeo sem áudio)
"""
import os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from motor_ep13 import *            # noqa: F401,F403
import motor_ep13 as M              # noqa: E402
import graficos_ep13 as G13         # noqa: E402

FIM_TOTAL = 163.0
SECA = {}          # secura por plano (DIA 1 → DIA 30), preenchida pelos planos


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


def andando(P, Pc, p0, vet, tl, rosto="neutro", tipo="andar", mult=1.0, fase0=0.0, vista="auto", dur=99.0, t0=0.0, base=None):
    v = np.asarray(vet, float); v = v / np.linalg.norm(v); d = direcao_tela(Pc, v)
    if vista == "auto":
        vista = vista_do_passo(Pc, v)
    trj = tr(P, Pc, p0, vista, d, rosto, base=base)
    trj.faz(tipo=tipo, t0=t0, dur=dur, eixo_vet=tuple(v * mult), sentido=1, vista=vista, direcao=d, fase0=fase0)
    return trj


def braco_carrega(lado):
    """Ajuste da pose de quem anda carregando algo pesado pela alça: o braço do objeto fica caído do próprio lado, sem balançar
    (o ciclo balançando com o balde tremia e, de costas, levava o cotovelo para dentro). De costas o sinal dos braços é invertido."""
    def f(p, v):
        s = (1 if lado == "d" else -1) * (-1 if v == "costas" else 1)
        b, a = (2.0, -4.0) if v == "perfil" else (6.0 * s, 3.0 * s)
        p[f"braco_{lado}"] = b; p[f"antebraco_{lado}"] = a; return p
    return f


def passantes(Pc, tl, itens, rosto="neutro", tipo="andar", eixo=(0.0, 1.0), objetos=None):
    """Figurantes andando: (P, x, y0, sentido, mult, fase). Velocidades e fases diferentes (nada em sincronia).
    objetos: {índice: (lado, f)} = objeto na mão (balde, galão, fardo)."""
    out = []
    for i, (P, x, y0, sy, mult, fa) in enumerate(itens):
        trj = andando(P, Pc, (x, y0, 0.15), (eixo[0] * sy, eixo[1] * sy, 0.0), tl, rosto=rosto, mult=mult, fase0=fa, tipo=tipo)
        st = ator(trj, tl + fa)
        if objetos and i in objetos:
            st["objeto_mao"] = objetos[i]; st["ajuste"] = braco_carrega(objetos[i][0])
        out.append(st)
    return out


# Formas de braço (graus): (cotovelo abaixo da horizontal, para fora do ombro; antebraço a partir da vertical para cima, + = para fora)
FORMAS = {"ergue": (58, 4), "explica": (80, 52), "olha": (80, 6), "punho": (72, 0), "carrega": (84, 178)}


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


def ombros(P, v, t, k=1.0, **extra):
    """Dar de ombros: as duas mãos abrem para fora com as palmas para cima, cotovelos junto do corpo; a cabeça inclina."""
    return maos_forma(P, v, t, {"d": (82, 70), "e": (80, 64)}, k, cabeca=4 * k, **extra)


def olhar(st, x, y=0.0):
    if st.get("rosto"):
        st["rosto"] = dict(st["rosto"], olhar=(x, y))
    return st


def segura(P, v, t, lado="d", k=1.0, **extra):
    """Braço caído do próprio lado carregando algo pela alça (balde, galão): punho fechado, cotovelo quase reto."""
    s = 1 if lado == "d" else -1
    p = pose(P, v, t, **{f"braco_{lado}": s * 6 * k, f"antebraco_{lado}": s * 3 * k}, **extra)
    p[f"dedos_{lado}"] = P.G.mao("punho"); return p


def explica(P, v, t, tl, k=1.0, fase=0.0, lados="de"):
    """Fala com as mãos abertas: cotovelos junto do corpo, antebraços abrindo e fechando devagar, cada mão no seu tempo."""
    a = 6 * math.sin(2 * math.pi * 0.6 * tl + fase); b = 6 * math.sin(2 * math.pi * 0.5 * tl + fase + 1.1)
    fm = {}
    if "d" in lados:
        fm["d"] = (80, 52 + a)
    if "e" in lados:
        fm["e"] = (80, 48 + b)
    return maos_forma(P, v, t, fm, k)


def beira(P, v="perfil", assento_m=0.52):
    """Sentado na beira de um apoio (cama, balde virado): a coxa na altura do assento (do EP09)."""
    p = PO.sentado(P, v); u = AE.altura(P) / P.altura_H
    if v == "perfil":
        p["raiz"] = [0.0, P.H.PROP["barra_camisa"] - assento_m / u]
        # mãos no colo, EM CIMA da coxa (regra do diretor: a mão nunca desce abaixo do assento; com o atraso do braço vivo, medido ≥ assento + 4 cm)
        p.update(braco_d=-10.0, antebraco_d=-64.0, braco_e=-8.0, antebraco_e=-62.0)   # cotovelo dobrado, mão pousada na coxa
        if assento_m >= 0.5:      # cama: o braço vivo deriva para trás durante o celular; folga de 5 cm (medida no pré-QA)
            p.update(braco_d=-14.0, antebraco_d=-72.0, braco_e=-12.0, antebraco_e=-70.0)
    return p


# ---------------------------------------------------------------- lugares (mundo, metros)
# banheiro (o do EP09 com vaso, chuveiro e balde): pia na parede y = 1,4, espelho acima
ESPELHO = [(-0.32, 1.386, 2.0), (0.32, 1.386, 2.0), (0.32, 1.386, 1.2), (-0.32, 1.386, 1.2)]; Y_ESP = 1.386
PIA = (-0.1, 0.6, 0.0)                  # diante da pia, de costas para a câmera (BAN13_esp)
BICA = (0.0, 1.28, 0.98)                # a bica da torneira da pia (aprox.)
FRENTE_PORTA = (-0.35, 0.0, 0.0)        # de pé no meio do banheiro, de frente para a câmera da porta (BAN13_porta)
VASO_LADO = (0.45, 0.55, 0.0)           # ao lado do vaso, de perfil: o botão fica à frente dele na tela (em 0,62/0,3 ficava atrás do corpo)
BOTAO = (1.02, 0.55, 0.86)              # o botão da caixa acoplada
BOX_OLHA = (0.15, -0.5, 0.0)            # vestido, na porta do box, olhando o balde (BAN13_box)
BALDE_BOX = (0.78, -0.92, 0.0)
# quarto (EP09)
CAMA = (1.0, 0.85, 0.43); BEIRA = (0.5, 0.65, 0.0)
# rua da casa (EP08)
PORTAO = (-6.85, 8.15, 0.15); CALCADA_X = -5.6
# caminhão-pipa e fila (meio-dia): a fila na calçada x = −5,0, virada para +y (o caminhão em y 10–14)
FILA_X = -5.0
REGISTRO = (-2.5, 14.35, 1.0)
# serviços (âncoras da placa)
ANC = PL.specs()["SERV_rest"]["receita"]["ancoras"]
# supermercado: corredor da água entre x −0,95 e 0,95
MER_CLOSE = (0.2, 9.2, 0.0)
# sala (EP02, CASA13_sala)
SALA_FIM = (0.35, 0.45, 0.0)
# centro da minissérie
CL_C = (-5.05, 6.3, 0.15)

# figurantes com papéis (cópias da minissérie; o elenco aprovado não muda)
_j = copy.deepcopy(MS.RA.ESPECS["fig2_8"])
_j["paleta"] = dict(_j["paleta"], camisa="#f2f1ec", camisa_s="#d3d4d0", gola="#c4c6c2"); _j["nome"] = "Funcionário de jaleco (EP13)"
MS.RA.ESPECS["fig13_jaleco"] = _j; MS.EL.NOMES.setdefault("fig13_jaleco", "fig13_jaleco")
JALECO = MS.carregar("fig13_jaleco"); AE.ALTURA[JALECO.nome] = JALECO.altura_m
MOTORISTA = FIG[7]
VIZ_A, VIZ_B = FIG[0], FIG[5]          # os vizinhos da calçada
SUSTO = {"P08": "a torneira não solta nada: o único susto do episódio"}


# ---------------------------------------------------------------- o reflexo no espelho (desenhado no vidro, como no EP09)
def reflexo(est, st, rosto=None, escova=False):
    """O reflexo do personagem no espelho: posição espelhada no plano do espelho, recortado no vidro, atrás do ator real."""
    def f(cv, X):
        cantos = [X.tela(c) for c in ESPELHO]
        clip = skia.Path(); clip.moveTo(*cantos[0])
        for c in cantos[1:]:
            clip.lineTo(*c)
        clip.close()
        cv.save(); cv.clipPath(clip, doAntiAlias=True)
        P = st["P"]; pos = V(st["pos"], float); p2 = (pos[0], 2 * Y_ESP - pos[1], pos[2])
        s2 = dict(st); s2["pos"] = p2
        s2["vista"] = {"costas": "frente", "frente": "costas"}.get(st["vista"], st["vista"])
        s2["direcao"] = -st["direcao"] if st["vista"] in ("perfil", "tres_quartos") else st["direcao"]
        if rosto is not None:
            s2["rosto"] = rosto if isinstance(rosto, dict) else P.A.rosto_com_piscada(rosto, est.get("tl", 0.0))
            s2["rosto"] = dict(s2["rosto"], **{k: v for k, v in R24.EXTRAS.items() if k not in s2["rosto"]})
        if s2["vista"] == "frente":      # os braços do de-costas valem para o de-frente com o sinal trocado (pose() espelha)
            s2["pose"] = dict(st["pose"])
            for l in "de":
                for j in ("braco", "antebraco"):
                    if f"{j}_{l}" in s2["pose"]:
                        s2["pose"][f"{j}_{l}"] = -s2["pose"][f"{j}_{l}"]
        s2.pop("objeto_mao", None)
        alt = AE.altura(P); x, y = X.tela(p2); _, yt = X.tela((p2[0], p2[1], p2[2] + alt)); tam = y - yt
        desenhar_ator(cv, s2, x, y, tam, 0.0)
        if escova:                      # a escova presa nos dentes, no canto da boca do reflexo
            u = tam / P.altura_H; hy = y - (P.altura_H - 0.5 - s2["pose"].get("raiz", [0, 0])[1]) * u
            G13._escova(cv, x + 0.12 * u, hy + 0.32 * u, 0.00095 * u, 8, pasta=True)
        cv.drawRect(skia.Rect.MakeXYWH(-9999, -9999, 30000, 30000), GF.pt(0xFFFFFFFF, 0.07))     # o vidro
        cv.restore()
    return obj(est, f)


def escova_boca(est, i=0, dx=0.16, dy=0.3, ang=6.0):
    """A escova presa nos dentes (sem a mão: a mão no rosto reprova no QA)."""
    def f(cv, X):
        hx, hy, u = X.cabeca(i, dx * est["atores"][i]["direcao"], dy)
        G13._escova(cv, hx, hy, 0.00095 * u, ang * est["atores"][i]["direcao"], pasta=True)
    return obj(est, f, frente=True)


def suor(est, i=0, k=1.0, t=0.0):
    """Uma gota de suor escorrendo na têmpora."""
    def f(cv, X):
        hx, hy, u = X.cabeca(i, -0.32 * est["atores"][i]["direcao"], -0.15 + 0.12 * cl(t / 1.2))
        G13.gota(cv, hx, hy, 0.05 * u, a=k, brilho=0.3)
    return obj(est, f, frente=True)


def balde_sob(est, i, altura_m=0.42, cor=0xFF3F86C6):
    """O balde virado em que o personagem se senta (desenhado ATRÁS dele, a base no chão)."""
    def f(cv, X):
        st = est["atores"][i]; pos = V(st["pos"], float)
        x, y = X.tela(pos); _, yt = X.tela((pos[0], pos[1], pos[2] + altura_m)); h = y - yt
        w = h * 0.95; p = skia.Path()
        p.moveTo(x - w * 0.38, y - h); p.lineTo(x + w * 0.38, y - h); p.lineTo(x + w / 2, y); p.lineTo(x - w / 2, y); p.close()   # virado: a boca para baixo
        cv.drawPath(p, GF.pt(cor)); cv.drawPath(p, G13.borda(G13._mix(cor, 0xFF000000, 0.35), h * 0.03))
        cv.drawOval(skia.Rect.MakeXYWH(x - w * 0.38, y - h - h * 0.07, w * 0.76, h * 0.14), GF.pt(G13._mix(cor, 0xFFFFFFFF, 0.15)))
    return obj(est, f)


def balde_no_chao(est, p, altura_m=0.36, cor=0xFF3F86C6, agua=0.0, frente=False):
    def f(cv, X):
        x, y = X.tela(p); _, yt = X.tela((p[0], p[1], p[2] + altura_m)); G13.balde_chao(cv, x, y, y - yt, cor, agua)
    return obj(est, f, frente=frente)


def mangueira_mao():
    """Mangueira de jardim verde saindo da mão e caindo até o chão (só o bico na mão)."""
    def f(cv, mx, my, u, dr):
        p = skia.Path(); p.moveTo(mx, my); p.cubicTo(mx + 0.2 * u * dr, my + 0.6 * u, mx - 0.3 * u * dr, my + 1.4 * u, mx + 0.5 * u * dr, my + 2.2 * u)
        cv.drawPath(p, G13.borda(0xFF2E8B3E, 0.06 * u)); cv.drawPath(p, G13.borda(0xFF57B865, 0.02 * u, 0.7))
        cv.drawRoundRect(skia.Rect.MakeXYWH(mx - 0.05 * u, my - 0.14 * u, 0.1 * u, 0.18 * u), 0.03 * u, 0.03 * u, GF.pt(0xFFE0A020))
    return f


def xicara_mao():
    def f(cv, mx, my, u, dr):
        cv.drawRoundRect(skia.Rect.MakeXYWH(mx - 0.06 * u, my - 0.12 * u, 0.12 * u, 0.13 * u), 0.02 * u, 0.02 * u, GF.pt(0xFFF4F1EA))
        cv.drawArc(skia.Rect.MakeXYWH(mx + 0.04 * u * dr - 0.03 * u, my - 0.1 * u, 0.07 * u, 0.08 * u), -90, 180 * dr, False, G13.borda(0xFFF4F1EA, 0.015 * u))
        GF.vapor(cv, mx, my - 0.2 * u, 0.0, forca=0.25, esc=u / 200)
    return f


def objeto(fn_desenho):
    """Objeto desenhado entre as mãos (banheirinha, vaso de planta): f(cv, x, y, u)."""
    return lambda cv, mx, my, u, dr: fn_desenho(cv, mx, my + 0.05 * u, u)


def _sobre(img, f):
    """Desenha f(cv) por cima de uma imagem pronta (inserts)."""
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.drawImage(GF.skimg(img), 0, 0); f(cv); return GF.snap(s)


def INS(f):
    return dict(insert=f, atores=[])


def _cabeca_mundo(P, pos, z_extra=0.0, fr=0.86):
    return (pos[0], pos[1], pos[2] + AE.altura(P) * fr + z_extra)


# ============================================================ 1. A torneira seca (gancho)
def P01(tl, d):   # "Imagina…": super close: o olho abre na cama; sol da manhã
    Pc = placa("QUA_a")
    trj = tr(CAIO, Pc, CAMA, "perfil", 1, "dormindo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(CAIO, v, t, braco_d=10, antebraco_d=-20, braco_e=-6, antebraco_e=15, coxa_d=-8, canela_d=12,
                                                             tronco=1.2 * math.sin(tl_ * 2.2)), ease=0.05)
    trj.rosto(0.0, "dormindo").rosto(0.42, "sonolento")
    st = deitar(ator(trj, tl), -90)
    est = dict(placa="QUA_a", cam=cam(Pc, (1.0, 1.62, 0.72), tl, d, 1.8, 2.2, curva=suave), atores=[st], hora="manha")
    if tl < 0.45:
        fx(est, lambda cv, X: G8.zzz(cv, *X.cabeca(0, 0.3, -0.4), tl))
    return est


def P02(tl, d):   # "…acordar amanhã,": de PERFIL, senta na beira da cama, espreguiça e boceja
    Pc = placa("QUA_b"); k = sv((tl - 0.05) / 0.4) * (1 - sv((tl - 0.5) / 0.25))
    trj = tr(CAIO, Pc, BEIRA, "perfil", -1, "sonolento", base=lambda v, t: beira(CAIO, v))
    st = ator(trj, tl); st["apoio_m"] = 0.5
    kd = lambda s: sv((s - 0.05) / 0.4) * (1 - sv((s - 0.5) / 0.25)); ke = lambda s: sv((s - 0.1) / 0.4) * (1 - sv((s - 0.52) / 0.25))
    st["fpose"] = lambda s: pose(CAIO, "perfil", s, base=beira(CAIO, "perfil"), braco_d=-10 - 154 * kd(s), antebraco_d=-64 + 52 * kd(s),
                                 braco_e=-8 - 150 * ke(s), antebraco_e=-62 + 52 * ke(s),
                                 tronco=-4 * k, cabeca=-8 * k)
    e = dict(CAIO.A.rosto_com_piscada("sonolento", tl)); ab = 0.55 * janela(tl, 0.1, 0.55, 0.15, 0.15)
    e.update(boca="aberta" if ab > 0.05 else e.get("boca", "linha"), abertura=ab); st["rosto"] = e; st["sem_fala_auto"] = True
    return dict(placa="QUA_b", cam=cam(Pc, (0.45, 0.65, 1.12), tl, d, 1.75, 1.5), atores=[st], hora="manha")


def P03(tl, d):   # "…ir até o banheiro,": entra de perfil, escova de dentes na mão
    Pc = placa("BAN13_porta"); ini = V((-0.35, -0.6, 0.0))
    trj = andando(CAIO, Pc, ini, (0, 1, 0), tl, "sonolento", mult=0.9)
    st = ator(trj, tl); st["objeto_mao"] = ("d", G13.escova_mao(-70))
    alvo = lambda s: ini + V((0, 1, 0)) * AE.vel(CAIO, "caminhada") * 0.9 * s + [0, 0, 1.2]
    return dict(placa="BAN13_porta", cam=cam(Pc, alvo, tl, d, 1.15, 1.25, atraso=0.2), atores=[st], hora="ban")


def _na_pia(tl, k_mao=0.0, rosto="sonolento", escova=False, fpose=None):
    Pc = placa("BAN13_esp")
    st = ator(tr(CAIO, Pc, PIA, "costas", 1, None), tl)
    st["fora_de_quadro"] = True     # por cima do ombro: a nuca sai pelo topo de propósito; o rosto inteiro está no espelho (conferido no v1)
    st["fpose"] = fpose or (lambda s: pose(CAIO, "costas", s, braco_d=22 * k_mao, antebraco_d=-18 * k_mao, braco_e=10, antebraco_e=6,
                                           cabeca=3 * k_mao))
    est = dict(placa="BAN13_esp", atores=[st], hora="ban")
    reflexo(est, st, rosto, escova=escova)
    return est, st, Pc


def P04(tl, d):   # "…abrir a torneira…": por cima do ombro, no espelho: a mão gira o registro da pia
    est, st, Pc = _na_pia(tl, k_mao=sv((tl - 0.1) / 0.4))
    st["fpose"] = lambda s: pose(CAIO, "costas", s, braco_d=22 * sv((s - 0.1) / 0.4), antebraco_d=-18 * sv((s - 0.1) / 0.4), braco_e=10, antebraco_e=6)
    est["cam"] = cam(Pc, (-0.05, 1.2, 1.5), tl, d, 1.25, 1.45)
    return est


def P05(tl, d):   # "…para escovar os dentes...": insert: a escova com pasta parada debaixo da bica
    return INS(lambda t_: G13.torneira(tl, "espera", zoom0=1.0, zoom1=1.16, dur=d, escova=True, giro=0.35))


def P06(tl, d):   # rajada 1 ("e não sair…"): só um sopro de ar; a gota treme e não cai
    return INS(lambda t_: G13.torneira(tl, "seca", zoom0=1.3, zoom1=1.5, dur=d, giro=0.4, escova=True))


def P07(tl, d):   # rajada 2 ("…absolutamente…"): a mão gira o registro até o fim; o cano dá um estalo seco
    g = 0.4 + 0.6 * sv(tl / 0.35)
    img = lambda t_: _sobre(G13.torneira(tl, "seca", zoom0=1.15, zoom1=1.2, dur=d, giro=g), lambda cv: G13.estalo(cv, OW * 0.36, OH * 0.4, tl - 0.38, k=1.0))
    return dict(INS(img), tremida=(0.36, 0.55), tremida_forca=0.5)


def P08(tl, d):   # "…nada!": close (SUSTO): a escova parada na boca
    Pc = placa("BAN13_porta")
    trj = tr(CAIO, Pc, FRENTE_PORTA, "frente", 1, "surpresa")
    st = ator(trj, tl); st["rosto"] = CAIO.A.rosto_com_piscada("surpresa", tl + 2.0)
    st["fpose"] = lambda s: recuar(CAIO, "frente", s, 0.8 * volta(s / 0.3))
    est = dict(placa="BAN13_porta", cam=cam(Pc, _cabeca_mundo(CAIO, FRENTE_PORTA, 0.22), tl, d, 2.3, 2.6), atores=[st], hora="ban",
               tremida=(0.0, 0.35), tremida_forca=0.6)
    escova_boca(est)
    return est


# ============================================================ 2. A notícia
def P09(tl, d):   # "No começo, tu pensa que é só uma manutenção…": dá de ombros ("neutro")
    Pc = placa("BAN13_porta"); v = vista_de(Pc, (1.0, 0.45))
    trj = tr(CAIO, Pc, FRENTE_PORTA, v, direcao_tela(Pc, (0, 1, 0)), "neutro")
    st = ator(trj, tl); st["rosto"] = CAIO.A.rosto_com_piscada("neutro" if tl < 0.9 else "pensativo", tl)
    st["fpose"] = lambda s: ombros(CAIO, v, s, 0.9 * janela(s, 0.35, 1.15, 0.3, 0.35))
    olhar(st, 0.3, -0.1)
    alvo = lambda s: (FRENTE_PORTA[0] + 0.0, FRENTE_PORTA[1] - 0.1 + 0.25 * sv(s / d), 1.42)   # v1: 1,2 com zoom 1,55: a cabeça saía pelo topo
    return dict(placa="BAN13_porta", cam=cam(Pc, alvo, tl, d, 1.35, 1.5), atores=[st], hora="ban")


def P10(tl, d):   # "…no bairro.": a rua com cones; um vizinho abre a torneira do jardim e nada sai
    Pc = placa("RUA13_cones"); pv = (-4.7, 8.2, 0.15)
    trj = tr(VIZ_A, Pc, pv, vista_de(Pc, (-1, 0.2)), direcao_tela(Pc, (-1, 0, 0)), "curioso")
    st = ator(trj, tl); st["objeto_mao"] = ("d", mangueira_mao())
    st["fpose"] = lambda s: pose(VIZ_A, st["vista"], s, braco_d=-38 - 10 * math.sin(s * 9) * janela(s, 0.5, 1.2), antebraco_d=-40, braco_e=-6, antebraco_e=-8,
                                 cabeca=6)
    at = passantes(Pc, tl, [(FIG[3], -4.2, 13.5, -1, 0.95, 0.3)])
    alvo = lambda s: (-3.9 + 0.5 * sv(s / d), 9.5, 1.0)
    return dict(placa="RUA13_cones", cam=cam(Pc, alvo, tl, d, 1.3, 1.4), atores=at + [st], hora="manha", foco_ator=len(at))


def cel(P, v, t, k=1.0, base=None, cabeca=5.0, **extra):
    """O celular_peito do motor (celular erguido ao lado do rosto, cotovelo baixo) sobre qualquer base (sentado: o alvo da mão
    desce junto com a raiz)."""
    if base is not None and "braco_d" in base:          # sentado: o braço livre fica no colo (pose da base)
        p = pose(P, v, t, base=base, cabeca=cabeca * k, **extra)
    else:
        p = pose(P, v, t, base=base, cabeca=cabeca * k, braco_d=8 * k, antebraco_d=-12 * k, **extra)
    if k > 0:
        dy = p.get("raiz", [0, 0])[1] - P.H.pose_base(v).get("raiz", [0, 0])[1]
        f = dict(p); P.G.ik_braco(f, v, "e", (1.2, -4.5 + dy) if v == "perfil" else (1.4, -4.4 + dy), cotovelo=-1)
        for j in ("braco_e", "antebraco_e"):
            p[j] = p.get(j, 0.0) + (f[j] - p.get(j, 0.0)) * k
    p["dedos_e"] = P.G.mao("aberta"); return p


def _sentado_quarto(tl, k_cel, rosto, fpose_extra=None):
    Pc = placa("QUA_b")
    trj = tr(CAIO, Pc, BEIRA, "perfil", -1, rosto, base=lambda v, t: beira(CAIO, v))
    st = ator(trj, tl); st["apoio_m"] = 0.5
    st["fpose"] = lambda s: cel(CAIO, "perfil", s, k_cel(s), base=beira(CAIO, "perfil"))
    st["celular"] = "e"
    return Pc, st


def P11(tl, d):   # "Mas aí pega o celular…": sentado de PERFIL na beira da cama, ergue o celular ao lado do rosto
    Pc, st = _sentado_quarto(tl, lambda s: sv((s - 0.15) / 0.55), "neutro")
    st["rosto"] = CAIO.A.rosto_com_piscada("neutro" if tl < 0.9 else "curioso", tl)
    olhar(st, 0.3, 0.2)
    return dict(placa="QUA_b", cam=cam(Pc, (0.45, 0.65, 1.15), tl, d, 1.5, 1.8), atores=[st], hora="manha")


def P12(tl, d):   # "…e descobre uma notícia…": a tela com a manchete genérica; crash-zoom
    return INS(lambda t_: G13.celular_insert(tl, foto("P11", 1.6), "noticia", k=sv(tl / 0.2), zoom0=1.0, zoom1=1.12, dur=d, crash=(0.15, 1.45)))


def P13(tl, d):   # "…assustadora:": close ("preocupacao"); a luz da tela no rosto
    Pc, st = _sentado_quarto(tl, lambda s: 1.0, "preocupacao")
    est = dict(placa="QUA_b", cam=cam(Pc, (0.42, 0.65, 1.32), tl, d, 2.7, 3.1), atores=[st], hora="manha", exp_extra=-0.2)
    fx(est, lambda cv, X: cv.drawCircle(*X.cabeca(0, 0.25 * st["direcao"], 0.1)[:2], X.cabeca(0)[2] * 0.6,
                                        GF.pt(0xFFBFE4FF, 0.22, MaskFilter=G13._blur(X.cabeca(0)[2] * 0.25))))
    return est


def P14(tl, d):   # "…o Brasil inteiro está enfrentando…": o mapa: as regiões passam de azul a marrom-seco, uma a uma
    ks = {"Nordeste": sv((tl - 0.1) / 0.5), "Centro-Oeste": sv((tl - 0.5) / 0.5), "Sudeste": sv((tl - 0.85) / 0.5), "Sul": sv((tl - 1.15) / 0.5),
          "Norte": sv((tl - 1.4) / 0.6)}
    return INS(lambda t_: G13.mapa_seco(tl, ks, zoom=29.0 - 4.0 * suave(min(1.0, tl / d))))


def P15(tl, d):   # "…uma crise de abastecimento.": a rede de canos; a água para trecho a trecho
    return INS(lambda t_: G13.canos(tl, sv((tl - 0.15) / 1.5), desloc=-140 * tl))


def P16(tl, d):   # "Não existe água chegando às casas…": as caixas d'água; o nível de uma desce
    return INS(lambda t_: G13.caixas_dagua(tl, 1.0 - 0.92 * sv((tl - 0.3) / 1.7), tilt=suave(min(1.0, tl / d))))


def P17(tl, d):   # "…de milhões de pessoas.": o centro; rótulo "MILHÕES DE PESSOAS SEM ÁGUA"
    Pc = placa("CEN_geral")
    it = [(FIG[1], -4.4, 2.5, 1, 1.0, 0.0), (FIG[3], -5.9, 13.0, -1, 0.95, 0.5), (FIG[6], -4.3, 12.5, -1, 1.05, 0.1), (FIG[9], -6.0, 3.5, 1, 1.08, 0.8),
          (FIG[4], 5.0, 12.0, -1, 0.9, 0.2), (FIG[10], 5.4, 2.0, 1, 1.0, 0.6), (FIG[2], -5.2, 7.0, 1, 0.92, 1.1)]
    at = passantes(Pc, tl + 1.0, it)
    km = sv((tl - wl("P17", "milhões") + 0.05) / 0.3)
    est = dict(placa="CEN_geral", cam=cam(Pc, (-3.8, 9.5, 0.9), tl, d, 1.45, 1.15), atores=at, hora="manha")
    fx(est, lambda cv, X: G13.faixa(cv, ["MILHÕES DE PESSOAS", "SEM ÁGUA"], km, y=0.6))
    return est


# ============================================================ 3. Dia 1 e dia 3
def P18(tl, d):   # "No primeiro dia,": o calendário vira para "DIA 1"
    return INS(lambda t_: G13.contador(tl, [(0.0, None), (0.12, 1)], zoom0=1.0, zoom1=1.1, dur=d))


def P19(tl, d):   # "…todo mundo fica tranquilo.": vizinhos conversando na calçada; o Caio passa de perfil
    Pc = placa("CASA_a"); ini = V((CALCADA_X, 6.3, 0.15))
    trj = andando(CAIO, Pc, ini, (0, 1, 0), tl, "sereno", mult=0.95)
    sc = ator(trj, tl); olhar(sc, 0.2, 0.0)
    dl = direcao_tela(Pc, (0, 1, 0))
    va = ator(tr(VIZ_A, Pc, (-6.3, 7.45, 0.15), "perfil", dl, "sorriso"), tl + 0.3); va["objeto_mao"] = ("e", xicara_mao())
    va["fpose"] = lambda s: pose(VIZ_A, "perfil", s, braco_e=-38, antebraco_e=-88, braco_d=-4, antebraco_d=-10)
    vb = ator(tr(VIZ_B, Pc, (-6.3, 8.2, 0.15), "perfil", -dl, "alegria"), tl + 0.9)
    vb["fpose"] = lambda s: explica(VIZ_B, "perfil", s, s + 0.7, 0.8, fase=1.3, lados="d")
    vb["fala"] = True
    alvo = lambda s: ini + V((0, 1, 0)) * AE.vel(CAIO, "caminhada") * 0.95 * s + [-0.3, 0.45, 1.2]
    return dict(placa="CASA_a", cam=cam(Pc, alvo, tl, d, 1.25, 1.3, atraso=0.25), atores=[va, vb, sc], hora="manha", foco_ator=2)


def P20(tl, d):   # "Afinal, deve voltar logo, né?": no portão, de 3/4: dá de ombros, meio sorriso, olha a caixa d'água
    Pc = placa("CASA_a"); p0 = (-6.15, 8.15, 0.15); v = vista_de(Pc, (1.0, -0.35))
    st = ator(tr(CAIO, Pc, p0, v, direcao_tela(Pc, (0, -1, 0)), "sorriso"), tl)
    st["fpose"] = lambda s: ombros(CAIO, v, s, 0.85 * janela(s, 0.25, 1.2, 0.3, 0.4), tronco=0)
    st["rosto"] = CAIO.A.rosto_com_piscada("sorriso" if tl < 1.35 else "curioso", tl)
    olhar(st, 0.25, -0.75 * sv((tl - 1.35) / 0.4))
    if tl > 1.35:
        st["fpose"] = (lambda f0: (lambda s: dict(f0(s), cabeca=-10 * sv((s - 1.35) / 0.4))))(st["fpose"])
    return dict(placa="CASA_a", cam=cam(Pc, (p0[0], p0[1], 1.55), tl, d, 1.75, 2.05), atores=[st], hora="manha", seca=0.05)


def P21(tl, d):   # "Mas passam…": a folha voa: DIA 2, DIA 3 (a luz muda de tarde para manhã)
    return INS(lambda t_: G13.contador(tl, [(0.0, 1), (0.1, 2), (0.55, 3)], riscos=0.4, luz_tarde=1.0 - sv((tl - 0.3) / 0.6), zoom0=1.05, zoom1=1.12, dur=d))


def P22(tl, d):   # "…três dias...": de novo diante da pia; abre a torneira devagar, esperançoso
    est, st, Pc = _na_pia(tl, rosto="curioso")
    st["fpose"] = lambda s: pose(CAIO, "costas", s, braco_d=22 * sv((s - 0.3) / 0.9), antebraco_d=-18 * sv((s - 0.3) / 0.9), braco_e=10, antebraco_e=6,
                                 cabeca=4 * sv((s - 0.3) / 0.9))
    est["cam"] = cam(Pc, (-0.05, 1.2, 1.5), tl, d, 1.3, 1.5, curva=suave)
    est["seca"] = 0.05
    return est


def P23(tl, d):   # "…e nada!": a bica seca levanta um fiapo de poeira; corta: a cabeça cai de lado ("aflito"), no espelho
    if tl < 0.62:
        return dict(INS(lambda t_: G13.torneira(tl, "seca", zoom0=1.35, zoom1=1.5, dur=0.62, giro=1.0, poeira=1.0)), tremida=(0.0, 0.2), tremida_forca=0.4)
    s0 = tl - 0.62
    est, st, Pc = _na_pia(tl, rosto="aflito")
    st["fpose"] = lambda s: pose(CAIO, "costas", s, braco_d=8, antebraco_d=2, braco_e=10, antebraco_e=6, cabeca=-12 * volta(max(0.0, s - 0.62) / 0.35))
    est["cam"] = cam(Pc, (PIA[0], 2 * Y_ESP - PIA[1], 1.55), s0, d - 0.62, 2.0, 2.2)
    est["seca"] = 0.08
    return est


# ============================================================ 4. O supermercado
def P24(tl, d):   # "Tu vai ao supermercado…": entra apressado pela porta automática, de perfil
    Pc = placa("MER_entrada"); ini = V((0.0, -0.45, 0.0))
    trj = andando(CAIO, Pc, ini, (0, 1, 0), tl, "determinado", mult=1.25)
    alvo = lambda s: ini + V((0, 1, 0)) * AE.vel(CAIO, "caminhada") * 1.25 * s + [0, 0.25, 1.15]
    return dict(placa="MER_entrada", cam=cam(Pc, alvo, tl, d, 1.45, 1.6, atraso=0.2), atores=[ator(trj, tl)], hora="mer", seca=0.08)


def P25(tl, d):   # "…comprar algumas garrafas,": no corredor com a placa "ÁGUA", anda de costas até ela
    Pc = placa("MER_corredor"); ini = V((0.1, 2.7, 0.0))
    trj = andando(CAIO, Pc, ini, (0, 1, 0), tl, None, mult=1.1)
    return dict(placa="MER_corredor", cam=cam(Pc, (0.0, 7.5, 1.85), tl, d, 1.02, 1.3, curva=suave), atores=[ator(trj, tl)], hora="mer", seca=0.08)


def P26(tl, d):   # "…mas encontra as prateleiras…": revelação: a gôndola vazia, só as etiquetas
    Pc = placa("MER_vazio")
    alvo = lambda s: (-0.95, 8.7 + 1.6 * suave(min(1.0, s / d)), 1.0)
    return dict(placa="MER_vazio", cam=cam(Pc, alvo, tl, d, 1.05, 1.15), atores=[], hora="mer", seca=0.08)


def P27(tl, d):   # "…completamente vazias.": close ("preocupacao"), olhando de cima a baixo das prateleiras
    Pc = placa("MER_close"); v = vista_de(Pc, (-0.45, -0.9))
    st = ator(tr(CAIO, Pc, MER_CLOSE, v, direcao_tela(Pc, (1, 0, 0)), "preocupacao"), tl)
    olhar(st, -0.55, -0.6 + 1.1 * sv((tl - 0.35) / 1.1))
    st["fpose"] = lambda s: pose(CAIO, v, s, cabeca=-6 + 12 * sv((s - 0.35) / 1.1), braco_d=8, antebraco_d=12, braco_e=-8, antebraco_e=-14)
    return dict(placa="MER_close", cam=cam(Pc, _cabeca_mundo(CAIO, MER_CLOSE, -0.05), tl, d, 2.0, 2.35), atores=[st], hora="mer", seca=0.08)


def P28(tl, d):   # "Todo mundo teve a mesma ideia.": pessoas levando fardos de água; o último fardo passa na frente dele
    Pc = placa("MER_aberto"); pc = (-1.9, 3.35, 0.0); v = vista_de(Pc, (1.0, -0.2))
    sc = ator(tr(CAIO, Pc, pc, v, direcao_tela(Pc, (1, 0, 0)), "aflito"), tl)
    sc["fpose"] = lambda s: alcancar(CAIO, v, s, "d", (1.6, -3.0), 0.7 * janela(s, 1.05, 1.7, 0.25, 0.3))
    olhar(sc, 0.5, 0.1)
    itens = [(FIG[2], 2.4, 2.35, -1, 1.15, 0.0, 1.05), (FIG[9], -0.2, 2.85, 1, 1.05, 0.4, 0.9), (FIG[11], 3.6, 2.1, -1, 1.2, 0.8, 1.15),
             (FIG[6], -4.6, 2.5, 1, 1.0, 1.1, 1.0)]
    at = []
    for P, x0, y0, sx, mult, fa, esc in itens:
        trj = andando(P, Pc, (x0, y0, 0.0), (sx, 0.0, 0.0), tl, "determinado", mult=mult, fase0=fa)
        s_ = ator(trj, tl + fa); s_["objeto_mao"] = ("d" if sx < 0 else "e", G13.fardo_mao(esc)); s_["ajuste"] = braco_carrega(s_["objeto_mao"][0]); at.append(s_)
    alvo = lambda s: (-1.2 + 1.1 * suave(min(1.0, s / d)), 4.0, 1.0)
    return dict(placa="MER_aberto", cam=cam(Pc, alvo, tl, d, 1.35, 1.45), atores=at + [sc], hora="mer", foco_ator=len(at), seca=0.08)


# ============================================================ 5. Dia 5: cada gota
def P29(tl, d):   # "No quinto dia,": "DIA 5"; os dias anteriores riscados
    return INS(lambda t_: G13.contador(tl, [(0.0, 4), (0.12, 5)], riscos=0.5 + 0.5 * sv(tl / 0.8), zoom0=1.0, zoom1=1.1, dur=d))


def P30(tl, d):   # "…tomar banho começa a virar um luxo.": o box: a câmera desce do chuveiro seco ao balde com um dedo de água e a caneca
    # v1 tinha o Caio na porta do box: a câmera do box (1,65 m, olhando para baixo) não alcança a cabeça dele e o corpo
    # aparecia sem cabeça. Fica só o tilt do chuveiro seco ao balde, com o brilho de "luxo".
    Pc = placa("BAN13_box")
    alvo = lambda s: (1.0 - 0.22 * suave(min(1.0, max(0.0, (s - 0.25) / 1.5))), -0.9, 1.95 - 1.55 * suave(min(1.0, max(0.0, (s - 0.25) / 1.5))))
    est = dict(placa="BAN13_box", cam=cam(Pc, alvo, tl, d, 1.35, 1.6), atores=[], hora="ban", seca=0.15)
    kb = janela(tl, 1.75, 2.4, 0.2, 0.25)
    if kb > 0:
        fx(est, lambda cv, X: GF.brilhos(cv, *X.tela((BALDE_BOX[0] + 0.08, BALDE_BOX[1], 0.42)), 200, tl, n=8, cor=0xFFFFE08A, forca=kb))
    return est


def P31(tl, d):   # "As pessoas passam a economizar cada gota.": macro: uma gota escorre da caneca para a bacia, em câmera lenta
    return INS(lambda t_: G13.macro_caneca(tl, 0.42 * tl ** 1.25, zoom0=1.0, zoom1=1.25, dur=d))


def _serv(tl, d, placa_, alvo, z0, z1):
    Pc = placa(placa_)
    return Pc, dict(placa=placa_, cam=cam(Pc, alvo, tl, d, z0, z1), atores=[], hora="manha", exp_extra=-0.45, seca=0.15)


def P32(tl, d):   # rajada 1 ("Restaurantes fecham,"): a porta de aço desce; placa "FECHADO"
    alvo = lambda s: (-6.6, 5.5, 2.25 - 0.8 * suave(min(1.0, s / d)))
    Pc, est = _serv(tl, d, "SERV_rest", alvo, 1.15, 1.3)
    fx(est, lambda cv, X: G13.porta_aco(cv, [X.tela(ANC[k]) for k in ("porta_a", "porta_b", "porta_c", "porta_d")], 0.15 + 0.85 * sv(tl / 0.85), tl,
                                        placa_txt=sv((tl - 0.85) / 0.25)))
    return est


def P33(tl, d):   # rajada 2 ("…escolas suspendem as aulas…"): portão acorrentado e o cartaz "AULAS SUSPENSAS"
    Pc, est = _serv(tl, d, "SERV_escola", (-6.7, 16.4, 1.55), 1.2, 1.45)

    def f(cv, X):
        G13.cartaz(cv, [X.tela(ANC[k]) for k in ("cartaz_a", "cartaz_b", "cartaz_c", "cartaz_d")], ["AULAS", "SUSPENSAS"], k=sv((tl - 0.1) / 0.25))
        a = X.tela((-6.8, 15.6, 1.05)); b = X.tela((-6.8, 17.3, 1.05)); n = 14
        for i in range(n):
            x = a[0] + (b[0] - a[0]) * i / n; y = a[1] + (b[1] - a[1]) * i / n + 14 * math.sin(math.pi * i / n)
            cv.drawOval(skia.Rect.MakeXYWH(x - 12, y - 8, 24, 16), G13.borda(0xFF7C7F84, 5))
        cv.drawRoundRect(skia.Rect.MakeXYWH((a[0] + b[0]) / 2 - 22, (a[1] + b[1]) / 2 + 4, 44, 52), 8, 8, GF.pt(0xFFB98A2E))
    fx(est, f)
    return est


def _fila_hosp(Pc, tl, n=4):
    it = [(FIG[1], 7.55, 9.55), (FIG[8], 7.6, 8.8), (FIG[2], 7.5, 8.05), (FIG[10], 7.6, 7.3)][:n]
    out = []
    for i, (P, x, y) in enumerate(it):
        v = vista_de(Pc, (0.1, 1.0)); s_ = ator(tr(P, Pc, (x, y, 0.15), v, direcao_tela(Pc, (0, 1, 0)), ["preocupado", "triste", "neutro", "aflito"][i]), tl + 0.37 * i)
        s_["fpose"] = (lambda P_, v_, ph: (lambda s: pose(P_, v_, s + ph, cabeca=3 * math.sin(s * 0.9 + ph), braco_d=6, antebraco_d=8, braco_e=-6, antebraco_e=-8)))(P, v, 0.6 * i)
        out.append(s_)
    return out


def P34(tl, d):   # rajada 3 ("…e até os hospitais…"): o hospital; fila na porta
    Pc, est = _serv(tl, d, "SERV_hosp", (7.2, 9.5, 2.0), 1.05, 1.18)
    est["atores"] = _fila_hosp(Pc, tl)
    return est


def P35(tl, d):   # "…começam a enfrentar dificuldades…": um funcionário de jaleco carrega galões; aviso "ATENDIMENTO REDUZIDO"
    Pc, est = _serv(tl, d, "SERV_hosp_porta", (7.6, 9.6, 1.25), 1.25, 1.5)
    ini = V((5.3, 7.6, 0.15)); vet = V((7.75, 9.7, 0.0)) - ini; vet[2] = 0.0
    trj = andando(JALECO, Pc, ini, vet, tl, "exausto", mult=0.8, dur=2.9)
    sj = ator(trj, tl); sj["objeto_mao"] = ("d", G13.galao_mao(1.0, 0.9))
    # o braço do galão fica caído do próprio lado (o ciclo de costas levava o cotovelo para dentro); de costas o sinal é invertido
    sj["ajuste"] = braco_carrega("d")
    est["atores"] = _fila_hosp(Pc, tl, 3) + [sj]
    fx(est, lambda cv, X: G13.cartaz(cv, [X.tela(ANC[k]) for k in ("aviso_a", "aviso_b", "aviso_c", "aviso_d")], ["ATENDIMENTO", "REDUZIDO"],
                                     k=sv((tl - 0.5) / 0.3), fundo=0xFFFFFFFF, cor=0xFF1F7A4A))
    return est


# ============================================================ 6. A descarga
def _vaso(tl, rosto, k_mao, cel_k=0.0, alvo=(1.07, -3.22)):
    Pc = placa("BAN13_vaso"); v = vista_de(Pc, (0.25, -1.0)); dr = direcao_tela(Pc, (1, 0, 0))
    st = ator(tr(CAIO, Pc, VASO_LADO, v, dr, rosto), tl)
    st["fpose"] = lambda s: alcancar(CAIO, v, s, "d", alvo, k_mao(s), base=cel(CAIO, v, s, cel_k) if cel_k else None)   # alvo = o botão (medido na tela)
    if cel_k:
        st["celular"] = "e"
    return Pc, st


def P36(tl, d):   # "E aquela descarga que tu dava sem pensar duas vezes?": lembrança: aperta a descarga sem olhar, olhando o celular
    Pc, st = _vaso(tl, "sereno", lambda s: janela(s, 0.6, 1.9, 0.35, 0.4), cel_k=1.0)
    olhar(st, -0.2, 0.35)
    est = dict(placa="BAN13_vaso", cam=cam(Pc, _cabeca_mundo(CAIO, VASO_LADO, -0.3), tl, d, 1.0, 1.12), atores=[st], hora="ban",
               pos_final=[lambda img: G13.lembranca(img, 1.0)])
    kd = janela(tl, 1.2, 2.6, 0.2, 0.4)
    if kd > 0:      # a água descendo no vaso (brilho e redemoinho)
        fx(est, lambda cv, X: GF.brilhos(cv, *X.tela((0.95, 0.55, 0.45)), 160, tl, n=10, cor=0xFFCFEFFF, forca=kd))
    return est


def P37(tl, d):   # "Agora tu precisa pensar muito bem…": a mão parada sobre o botão, olhos apertados, uma gota de suor; ×3,6
    Pc, st = _vaso(tl, "pensativo", lambda s: sv(s / 0.4), alvo=(1.02, -3.5))   # a mão parada logo acima do botão
    olhar(st, 0.55, 0.25)
    est = dict(placa="BAN13_vaso", atores=[st], hora="ban", seca=0.15,
               cam=cam(Pc, _cabeca_mundo(CAIO, VASO_LADO, -0.12), tl, d, 1.15, 2.0, curva=suave))
    suor(est, 0, sv((tl - 0.5) / 0.3), tl - 0.5)
    return est


def P38(tl, d):   # "…antes de apertar.": insert: o dedo encosta no botão e recua; a caixa quase sem água
    return INS(lambda t_: G13.caixa_acoplada(tl, janela(tl, 0.05, 0.75, 0.3, 0.3), 0.1))


# ============================================================ 7. Dia 7: caminhões-pipa e filas
def P39(tl, d):   # "Uma semana depois,": "DIA 7"
    return INS(lambda t_: G13.contador(tl, [(0.0, 6), (0.12, 7)], riscos=1.0, seca=0.2, zoom0=1.0, zoom1=1.1, dur=d))


def P40(tl, d):   # "…caminhões-pipa começam…": câmera baixa: o caminhão-pipa na rua, poeira
    Pc = placa("PIPA_baixo")
    at = passantes(Pc, tl, [(FIG[3], -4.3, 3.5, 1, 1.05, 0.0), (FIG[10], -4.9, 1.2, 1, 0.95, 0.6)], rosto="curioso",
                   objetos={0: ("e", G13.balde_mao(0xFFE0453A)), 1: ("d", G13.galao_mao())})
    alvo = lambda s: (-1.9, 6.0 + 1.6 * suave(min(1.0, s / d)), 1.5)
    est = dict(placa="PIPA_baixo", cam=cam(Pc, alvo, tl, d, 1.15, 1.28), atores=at, hora="pipa", seca=0.3)
    fx(est, lambda cv, X: G13.poeira(cv, tl, 1.0, n=90, vento=1.6))
    est["pos_final"] = [lambda img: G13.calor(img, tl, 0.6)]
    return est


def P41(tl, d):   # "…a abastecer os bairros.": o motorista abre o registro; a mangueira enche um balde
    Pc = placa("PIPA_traseira"); pm = (-3.15, 14.55, 0.15); v = vista_de(Pc, (0.75, 0.6))
    sm = ator(tr(MOTORISTA, Pc, pm, v, direcao_tela(Pc, (1, 0, 0)), "determinado"), tl)
    sm["fpose"] = lambda s: alcancar(MOTORISTA, v, s, "e", (1.8, -3.1), sv((s - 0.05) / 0.35))   # a mão do lado do registro (sem cruzar o corpo)
    olhar(sm, 0.4, 0.3)
    est = dict(placa="PIPA_traseira", cam=cam(Pc, (-2.95, 14.2, 0.85), tl, d, 1.35, 1.6), atores=[sm], hora="pipa", seca=0.3)
    pb = (-2.85, 13.75, 0.15)
    balde_no_chao(est, pb, cor=0xFFE0453A, agua=0.3 + 0.6 * sv((tl - 0.45) / 1.1))
    kj = sv((tl - 0.4) / 0.15)
    fx(est, lambda cv, X: G13.jato_mangueira(cv, X.tela(REGISTRO), X.tela((pb[0], pb[1], 0.5)), tl, kj, larg=14))
    return est


def _fila(Pc, tl, y_fim=2.9, n=14, sem=(), passo=0.82, rostos=("neutro", "exausto", "preocupado", "aflito", "triste")):
    """A fila na calçada (x = −5,0), virada para +y; cada um no seu tempo, com balde ou galão pela alça."""
    out = []; cores = (0xFFE0453A, 0xFF3F86C6, 0xFF58A65C, 0xFFE8A33A)
    for i in range(n):
        if i in sem:
            continue
        P = FIG[(i * 5) % len(FIG)]; y = y_fim + i * passo + 0.08 * math.sin(i * 2.3); x = FILA_X + 0.12 * math.sin(i * 1.7)
        v = vista_de(Pc, (0.08, 1.0)); dr = direcao_tela(Pc, (0, 1, 0))
        s_ = ator(tr(P, Pc, (x, y, 0.15), v, dr, rostos[i % len(rostos)]), tl + 0.53 * i)
        lado = "d" if i % 2 else "e"
        s_["fpose"] = (lambda P_, v_, ph, l_: (lambda s: segura(P_, v_, s + ph, l_, cabeca=2.5 * math.sin(s * 0.7 + ph))))(P, v, 0.41 * i, lado)
        s_["objeto_mao"] = (lado, G13.galao_mao(0.0) if i % 3 == 0 else G13.balde_mao(cores[i % 4]))
        out.append(s_)
    return out


def P42(tl, d):   # "Filas enormes…": do alto, a fila dobra a esquina; grua subindo
    Pc = placa("FILA_alto")
    at = _fila(Pc, tl, y_fim=-2.6, n=19)
    alvo = lambda s: (-4.6, 8.5 - 1.5 * suave(min(1.0, s / d)), 0.4 + 0.5 * suave(min(1.0, s / d)))
    return dict(placa="FILA_alto", cam=cam(Pc, alvo, tl, d, 1.35, 1.05), atores=at, hora="pipa", seca=0.3)


def P43(tl, d):   # "…se formam nas ruas.": o Caio chega ao fim da fila, de perfil, com dois galões vazios; solta o ar
    Pc = placa("FILA_lado"); ini = V((FILA_X, 3.95, 0.15))
    trj = andando(CAIO, Pc, ini, (0, 1, 0), tl, "exausto", mult=0.95, dur=1.0)
    sc = ator(trj, tl); sc["objeto_mao"] = ("d", G13.galao_mao(0.0)); sc["objeto_mao2"] = ("e", G13.galao_mao(0.0))
    sc["ajuste"] = lambda p, v: braco_carrega("e")(braco_carrega("d")(p, v), v)
    at = _fila(Pc, tl, y_fim=5.25, n=7)
    alvo = lambda s: (FILA_X, 4.6 + 0.4 * suave(min(1.0, s / d)), 1.1)
    return dict(placa="FILA_lado", cam=cam(Pc, alvo, tl, d, 1.4, 1.55, atraso=0.2), atores=at + [sc], hora="pipa", foco_ator=len(at), seca=0.3)


def P44(tl, d):   # rajada 1 ("Pessoas carregam baldes,"): mãos segurando baldes pela alça
    Pc = placa("FILA_lado")
    at = _fila(Pc, tl, y_fim=3.5, n=4)
    return dict(placa="FILA_lado", cam=cam(Pc, (FILA_X, 4.3, 0.75), tl, d, 2.4, 2.7), atores=at, hora="pipa", seca=0.3)


def P45(tl, d):   # rajada 2 ("…galões…"): um vizinho com um galão passa pela câmera
    Pc = placa("FILA_lado")
    at = _fila(Pc, tl, y_fim=3.8, n=6)
    trj = andando(FIG[4], Pc, (-3.1, 5.3, 0.15), (0, -1, 0), tl, "esforco", mult=1.1)
    sv_ = ator(trj, tl); sv_["objeto_mao"] = ("d", G13.galao_mao(1.0, 1.1)); sv_["ajuste"] = braco_carrega("d")
    return dict(placa="FILA_lado", cam=cam(Pc, (-3.6, 4.4, 1.0), tl, d, 1.55, 1.7), atores=at + [sv_], hora="pipa", foco_ator=len(at), seca=0.3)


def P46(tl, d):   # gag ("…e qualquer recipiente que possa guardar água."): uma panela, uma banheirinha de bebê, um vaso de planta
    Pc = placa("FILA_lado")
    at = _fila(Pc, tl, y_fim=3.3, n=11, sem=(3, 5, 7))
    especiais = [(FIG[11], 5.75, ("d", G13.panela_mao(1.0)), "pensativo"), (FIG[1], 7.4, ("e", objeto(G13.banheirinha)), "sorriso"),
                 (FIG[2], 9.05, ("d", objeto(G13.vaso_planta)), "curioso")]
    for P, y, om, r in especiais:
        v = vista_de(Pc, (0.08, 1.0)); s_ = ator(tr(P, Pc, (FILA_X, y, 0.15), v, direcao_tela(Pc, (0, 1, 0)), r), tl + y)
        s_["fpose"] = (lambda P_, v_, l_, ph: (lambda s: pose(P_, v_, s + ph, **{f"braco_{l_}": (-30 if v_ == "perfil" else 30) * (1 if l_ == "d" else -1),
                                                                                f"antebraco_{l_}": (-70 if v_ == "perfil" else 70) * (1 if l_ == "d" else -1)})))(P, v, om[0], y)
        s_["objeto_mao"] = om; at.append(s_)
    alvo = lambda s: (FILA_X, 4.6 + 3.6 * suave(min(1.0, s / d)), 1.05)
    return dict(placa="FILA_lado", cam=cam(Pc, alvo, tl, d, 1.55, 1.6), atores=at, hora="pipa", seca=0.3)


# ============================================================ 8. O dinheiro
def _caio_fila(tl, rosto, fpose, placa_="FILA_lado"):
    Pc = placa(placa_); p0 = (FILA_X - 0.05, 4.55, 0.15); v = vista_de(Pc, (0.75, 0.6))
    st = ator(tr(CAIO, Pc, p0, v, direcao_tela(Pc, (0, 1, 0)), rosto), tl)
    st["fpose"] = lambda s: fpose(v, s)
    at = _fila(Pc, tl, y_fim=5.35, n=5)
    return Pc, st, at, p0


def P47(tl, d):   # "E o mais assustador é que o dinheiro…": na fila, olha o celular ("preocupacao"); o vento passa
    Pc, st, at, p0 = _caio_fila(tl, "preocupacao", lambda v, s: cel(CAIO, v, s, 1.0))
    st["celular"] = "e"; olhar(st, -0.3, 0.3)
    est = dict(placa="FILA_lado", cam=cam(Pc, _cabeca_mundo(CAIO, p0, -0.1), tl, d, 2.2, 2.55), atores=at + [st], hora="pipa", foco_ator=len(at), seca=0.32)
    fx(est, lambda cv, X: G13.poeira(cv, tl, 0.9, n=80, vento=2.2))
    return est


def P48(tl, d):   # "…começa a perder importância.": uma nota rola pela sarjeta seca; passam por cima com os baldes
    Pc = placa("SARJETA")
    at = passantes(Pc, tl, [(FIG[8], -4.25, 7.5, -1, 1.0, 0.0), (FIG[6], -4.55, 10.0, -1, 1.1, 0.7)], rosto="exausto",
                   objetos={0: ("d", G13.balde_mao(0xFF3F86C6, 0.8)), 1: ("e", G13.galao_mao(1.0))})
    yn = 6.2 - 1.6 * tl
    est = dict(placa="SARJETA", cam=cam(Pc, (-3.5, 4.8, 0.12), tl, d, 1.1, 1.2), atores=at, hora="pipa", seca=0.35)

    def f(cv, X):
        x, y = X.tela((-3.5, yn, 0.03)); _, y2 = X.tela((-3.5, yn, 0.2))
        G13.nota(cv, x, y, max(0.3, (y - y2) / 45), ang=tl * 140, dobra=0.3 * math.sin(tl * 5) ** 2)
    obj(est, f)
    fx(est, lambda cv, X: G13.poeira(cv, tl, 0.7, n=50, vento=1.5))
    return est


def P49(tl, d):   # "Porque tu pode ter milhões na conta,": o app de banco genérico com R$ 1.000.000,00; crash-zoom no número
    return INS(lambda t_: G13.celular_insert(tl, foto("P47", 1.0), "banco", k=sv(tl / 0.2), zoom0=1.0, zoom1=1.1, dur=d, crash=(0.7, 1.4)))


def P50(tl, d):   # "…mas, se não tiver água para beber,": vira a garrafa vazia acima da cabeça e sacode; nada cai ("aflito")
    def fp(v, s):
        k = sv((s - 0.1) / 0.45)
        p = maos_forma(CAIO, v, s, {"d": (-40 - 6 * math.sin(s * 11) * janela(s, 0.7, 2.2), 8)}, k, mao="punho", palma=False, cabeca=-12 * k)
        return p
    Pc, st, at, p0 = _caio_fila(tl, "aflito", fp)
    st["objeto_mao"] = ("d", G13.garrafa_mao(0.0, 180.0))
    olhar(st, 0.1, -0.8)
    est = dict(placa="FILA_lado", cam=cam(Pc, _cabeca_mundo(CAIO, p0, 0.1), tl, d, 1.9, 2.2), atores=at + [st], hora="pipa", foco_ator=len(at), seca=0.35)
    return est


def P51(tl, d):   # "…esses milhões não vão resolver muita coisa.": por cima do ombro do motorista: o Caio mostra o celular; ele nega e aponta o fim da fila
    Pc = placa("PIPA_ots"); pm = (-2.3, 15.0, 0.15); pc = (-4.95, 13.85, 0.15)
    sm = ator(tr(MOTORISTA, Pc, pm, "costas", direcao_tela(Pc, (-1, 0, 0)), "neutro"), tl + 0.2)
    kp = sv((tl - 1.3) / 0.35)
    sm["fpose"] = lambda s: maos_forma(MOTORISTA, "costas", s, {"e": (40, 60)}, sv((s - 1.3) / 0.35), mao="apontar", palma=False,
                                       cabeca=7 * math.sin(2 * math.pi * 1.6 * s) * janela(s, 0.45, 1.3, 0.1, 0.15))
    sm["desfoque"] = 5.0
    v = vista_de(Pc, (0.85, 0.55))
    sc = ator(tr(CAIO, Pc, pc, v, direcao_tela(Pc, (1, 0, 0)), "aflito"), tl)
    sc["fpose"] = lambda s: alcancar(CAIO, v, s, "e", (1.55, -4.0), sv((s - 0.1) / 0.35) * (1 - 0.6 * sv((s - 1.6) / 0.4)))
    sc["celular"] = "e"; sc["rosto"] = CAIO.A.rosto_com_piscada("aflito" if tl < 1.7 else "triste", tl); olhar(sc, 0.5, -0.2)
    at = _fila(Pc, tl, y_fim=10.6, n=4, passo=1.0)
    return dict(placa="PIPA_ots", cam=cam(Pc, _cabeca_mundo(CAIO, pc, -0.15), tl, d, 1.35, 1.6), atores=at + [sc, sm], hora="pipa", foco_ator=len(at), seca=0.35)


# ============================================================ 9. Dia 15: a comida
def P52(tl, d):   # "Depois de quinze dias,": "DIA 15"; o papel amarelado
    return INS(lambda t_: G13.contador(tl, [(0.0, 14), (0.12, 15)], riscos=1.0, velho=1.0, seca=0.5, zoom0=1.0, zoom1=1.1, dur=d))


def P53(tl, d):   # "…a situação fica ainda pior.": rua mais seca, poeira, céu alaranjado; o Caio de costas com o galão vazio
    Pc = placa("CEN_rua"); ini = V((-1.0, 0.2, 0.15))
    trj = andando(CAIO, Pc, ini, (0, 1, 0), tl, "exausto", mult=0.75)
    sc = ator(trj, tl); sc["objeto_mao"] = ("d", G13.galao_mao(0.0)); sc["ajuste"] = braco_carrega("d")
    at = passantes(Pc, tl, [(FIG[9], -5.3, 12.0, -1, 0.8, 0.4), (FIG[5], 4.6, 6.0, 1, 0.85, 0.9)], rosto="exausto",
                   objetos={0: ("e", G13.balde_mao(0xFFE0453A)), 1: ("d", G13.galao_mao(0.0))})
    alvo = lambda s: (-1.0, 0.8 + 0.35 * s, 1.15)
    est = dict(placa="CEN_rua", cam=cam(Pc, alvo, tl, d, 1.45, 1.2, curva=suave), atores=at + [sc], hora="manha", foco_ator=len(at), seca=0.55,
               exp_extra=-0.2, pos_final=[lambda img: G13.calor(img, tl, 0.8)])
    fx(est, lambda cv, X: G13.poeira(cv, tl, 1.0, n=110, vento=1.4))
    return est


def P54(tl, d):   # "A produção de alimentos começa a ser afetada.": o campo: milharal seco, cerca, o açude quase vazio
    Pc = placa("CAMPO_geral"); k = suave(min(1.0, tl / d))
    est = dict(placa="CAMPO_geral", cam=cam(Pc, lambda s: (10.0, 60.0, 6.0 - 5.0 * suave(min(1.0, s / d))), tl, d, 1.12, 1.2), atores=[], hora="seco",
               seca=0.6, pos_final=[lambda img: G13.calor(img, tl, 1.0)])
    fx(est, lambda cv, X: G13.poeira(cv, tl, 0.7, n=60, vento=1.8))
    return est


def P55(tl, d):   # "Plantações secam,": close do chão: a rachadura cresce no barro; uma folha de milho murcha e cai
    Pc = placa("CAMPO_chao")
    est = dict(placa="CAMPO_chao", cam=cam(Pc, (-6.0, 16.4, 0.0), tl, d, 1.15, 1.35), atores=[], hora="seco", seca=0.6)
    kr = sv((tl - 0.05) / 1.2)

    def f(cv, X):
        x0, y0 = X.tela((-6.25, 16.0, 0.0)); x1, y1 = X.tela((-5.7, 16.9, 0.0))
        p = skia.Path(); p.moveTo(x0, y0); n = 9
        for i in range(1, n + 1):
            q = i / n
            if q > kr:
                break
            p.lineTo(x0 + (x1 - x0) * q + 18 * math.sin(i * 2.7), y0 + (y1 - y0) * q + 10 * math.cos(i * 1.9))
        cv.drawPath(p, G13.borda(0xFF2B1D12, 7)); cv.drawPath(p, G13.borda(0xFF4A3322, 14, 0.4))
        # a folha de milho caindo, balançando
        kf = sv((tl - 0.3) / 1.2); fxp, fyp = X.tela((-5.9, 16.5, 1.1 - 1.08 * kf))
        cv.save(); cv.translate(fxp + 40 * math.sin(tl * 3.2), fyp); cv.rotate(30 * math.sin(tl * 2.6) + 50 * kf)
        fl = skia.Path(); fl.moveTo(0, 0); fl.cubicTo(30, -12, 90, -14, 150, 6); fl.cubicTo(90, 2, 30, 6, 0, 0)
        cv.drawPath(fl, GF.pt(0xFFB79A55)); cv.drawPath(fl, G13.borda(0xFF7D6534, 2)); cv.restore()
    obj(est, f, frente=True)
    return est


def P56(tl, d):   # "…animais sofrem…": ao longe, gado magro em silhueta perto do açude seco (tom sério)
    Pc = placa("CAMPO_acude")
    est = dict(placa="CAMPO_acude", cam=cam(Pc, (-14.0, 38.5, -0.4), tl, d, 1.25, 1.38), atores=[], hora="seco", seca=0.65)

    def f(cv, X):
        for i, (x, y, fa, lado) in enumerate([(-16.6, 40.5, 0.0, 1), (-15.2, 42.0, 1.3, -1), (-11.6, 41.2, 2.1, 1)]):
            bx, by = X.tela((x, y, 0.0)); _, bt = X.tela((x, y, 1.25))
            G13.boi(cv, bx, by, by - bt, tl, fase=fa, cor=0xFF3B302A, a=0.92, lado=lado)
    obj(est, f)
    est["pos_final"] = [lambda img: G13.calor(img, tl, 1.0)]
    return est


def P57(tl, d):   # "…e os preços dos alimentos disparam.": a etiqueta troca R$ 4,99 → 19,90 → 39,90; seta vermelha
    Pc = placa("MER_prat")
    t1 = wl("P57", "preços") + 0.05; t2 = wl("P57", "disparam") - 0.1
    z = 1.05 + 0.08 * min(1.0, tl / d) + 0.32 * sv((tl - t2 + 0.05) / 0.12)          # crash-zoom quando dispara
    est = dict(placa="MER_prat", cam=AT.seguir(Pc, lambda s: V((-0.95, 10.7, 1.02)), tl, 0.5, 0.45, z), atores=[], hora="mer", seca=0.6)

    def f(cv, X):
        x, y = X.tela((-0.9, 10.62, 0.98))
        G13.etiqueta_preco(cv, x, y, 1.6, tl, [(0.0, "R$ 4,99"), (t1, "R$ 19,90"), (t2, "R$ 39,90")], seta=sv((tl - t2) / 0.3))
    fx(est, f)
    return est


def P58(tl, d):   # "A água potável passa a ser tratada…": a última garrafa na prateleira vazia; uma mão se aproxima com cuidado
    Pc = placa("MER_prat")
    est = dict(placa="MER_prat", cam=cam(Pc, (-0.62, 10.6, 1.02), tl, d, 1.3, 1.6, curva=suave), atores=[], hora="mer", seca=0.6)

    def f(cv, X):
        bx, by = X.tela((-0.62, 10.6, 0.86)); _, bt = X.tela((-0.62, 10.6, 1.2))
        G13.garrafa(cv, bx, by, by - bt, cheia=1.0)
        G13.mao_entra(cv, OW * 1.15, by - (by - bt) * 0.2, bx + (by - bt) * 0.28, by - (by - bt) * 0.5, sv((tl - 0.6) / 1.3) * 0.92, larg=(by - bt) * 0.42)
    fx(est, f)
    return est


def P59(tl, d):   # "…como ouro.": a garrafa na vitrine com cadeado, luz dourada
    return INS(lambda t_: G13.vitrine_ouro(tl, k=sv(tl / 0.3), arco=tl / d))


# ============================================================ 10. Dia 30: o Brasil
def P60(tl, d):   # "E depois de um mês,": "DIA 30"; o calendário inteiro riscado
    return INS(lambda t_: G13.contador(tl, [(0.0, 29), (0.12, 30)], riscos=1.0, velho=1.0, seca=0.8, zoom0=1.0, zoom1=1.12, dur=d))


def P61(tl, d):   # "…o Brasil que tu conhece já não é mais o mesmo.": o mapa todo seco, rachado
    ks = {r: 1.0 for r in ("Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul")}
    return INS(lambda t_: G13.mapa_seco(tl, ks, zoom=24.0 - 5.0 * suave(min(1.0, tl / d)), rachado=sv((tl - 0.2) / 1.5)))


def P62(tl, d):   # "Cidades inteiras enfrentam dificuldades.": o centro seco, poeira, uma fila na esquina
    Pc = placa("CEN_geral")
    it = [(FIG[1], -4.4, 2.5, 1, 0.8, 0.0), (FIG[6], 5.1, 11.5, -1, 0.75, 0.6), (FIG[10], 5.4, 2.0, 1, 0.85, 1.1)]
    at = passantes(Pc, tl + 0.5, it, rosto="exausto", objetos={0: ("d", G13.galao_mao(0.0)), 1: ("e", G13.galao_mao(0.0)), 2: ("e", G13.balde_mao(0xFF58A65C))})
    for i in range(6):           # a fila na esquina, virada para +y
        P = FIG[(i * 7 + 3) % len(FIG)]; y = 9.2 + 0.8 * i
        s_ = ator(tr(P, Pc, (-5.3 + 0.1 * math.sin(i), y, 0.15), "perfil", direcao_tela(Pc, (0, -1, 0)), ["exausto", "triste", "preocupado"][i % 3]), tl + 0.47 * i)
        s_["fpose"] = (lambda P_, ph, l_: (lambda s: segura(P_, "perfil", s + ph, l_)))(P, 0.33 * i, "d" if i % 2 else "e")
        s_["objeto_mao"] = ("d" if i % 2 else "e", G13.balde_mao(0xFF3F86C6) if i % 2 else G13.galao_mao(0.0)); at.append(s_)
    alvo = lambda s: (-4.0, 10.0, 0.6 + 0.8 * suave(min(1.0, s / d)))
    est = dict(placa="CEN_geral", cam=cam(Pc, alvo, tl, d, 1.35, 1.15), atores=at, hora="manha", seca=0.8, exp_extra=-0.25,
               pos_final=[lambda img: G13.secar(img, 0.8), lambda img: G13.calor(img, tl, 0.7)])
    fx(est, lambda cv, X: G13.poeira(cv, tl, 1.0, n=120, vento=1.6))
    return est


def _sala(est):
    """Bacias e garrafas PET cheias espalhadas pelo chão da sala (a nova rotina)."""
    def f(cv, X):
        for p, cor, ag in [((-0.95, -0.2, 0.0), 0xFFE8A33A, 0.5), ((0.6, -0.9, 0.0), 0xFF3F86C6, 0.7), ((-0.2, -1.6, 0.0), 0xFF58A65C, 0.3)]:
            x, y = X.tela(p); _, yt = X.tela((p[0], p[1], 0.22)); G13.balde_chao(cv, x, y, y - yt, cor, ag)
        for i in range(6):
            p = (-1.5 + 0.13 * i, -0.75 - 0.04 * i, 0.0); x, y = X.tela(p); _, yt = X.tela((p[0], p[1], 0.3))
            G13.garrafa(cv, x, y, y - yt, cheia=0.85)
    return obj(est, f)


def P63(tl, d):   # "As pessoas precisam mudar completamente seus hábitos.": a sala com bacias e garrafas; o Caio passa com um balde
    Pc = placa("CASA13_sala"); ini = V((0.75, -1.35, 0.0)); vet = (-0.7, 0.72, 0.0)
    trj = andando(CAIO, Pc, ini, vet, tl, "exausto", mult=0.75)
    sc = ator(trj, tl); sc["objeto_mao"] = ("d" if sc["direcao"] > 0 else "e", G13.balde_mao(0xFF3F86C6, 0.6)); sc["ajuste"] = braco_carrega(sc["objeto_mao"][0])
    est = dict(placa="CASA13_sala", cam=cam(Pc, (-0.2, -0.6, 0.85), tl, d, 1.4, 1.15, curva=suave), atores=[sc], hora="sala", seca=0.8)
    return _sala(est)


def P64(tl, d):   # rajada 1 ("Lavar roupa,")
    return INS(lambda t_: G13.roupa_bacia(tl))


def P65(tl, d):   # rajada 2 ("…cozinhar,")
    return INS(lambda t_: G13.panela_fogao(tl))


def P66(tl, d):   # rajada 3 ("…tomar banho…"): a caneca sobre o balde no box
    Pc = placa("BAN13_box")
    est = dict(placa="BAN13_box", cam=cam(Pc, (BALDE_BOX[0], BALDE_BOX[1], 0.3), tl, d, 1.6, 1.9), atores=[], hora="ban", seca=0.8, foco_m=2.5)
    kb = janela(tl, 0.3, 0.9, 0.2, 0.2)
    fx(est, lambda cv, X: GF.brilhos(cv, *X.tela((BALDE_BOX[0] + 0.08, BALDE_BOX[1], 0.42)), 160, tl, n=6, cor=0xFFFFE08A, forca=0.5 * kb))
    return est


def P67(tl, d):   # rajada 4 ("…e até escovar os dentes…"): no espelho, escova os dentes com um copinho de água
    est, st, Pc = _na_pia(tl, rosto="exausto", escova=True)
    st["fpose"] = lambda s: pose(CAIO, "costas", s, braco_d=40, antebraco_d=-70 + 6 * math.sin(s * 10), braco_e=10, antebraco_e=6)
    est["cam"] = cam(Pc, (PIA[0], 2 * Y_ESP - PIA[1], 1.55), tl, d, 2.0, 2.15); est["seca"] = 0.8

    def f(cv, X):         # o copinho de água em cima da pia
        x, y = X.tela((0.22, 1.3, 0.9)); _, yt = X.tela((0.22, 1.3, 1.0)); h = y - yt
        cv.drawRect(skia.Rect.MakeXYWH(x - h * 0.3, y - h, h * 0.6, h), GF.pt(0xFFE8F4FB, 0.7))
        cv.drawRect(skia.Rect.MakeXYWH(x - h * 0.3, y - h * 0.35, h * 0.6, h * 0.35), GF.pt(0xFF9BD0F0, 0.8))
    obj(est, f)
    return est


def P68(tl, d):   # "…se tornam desafios diários.": senta num balde virado na calçada, de PERFIL ("exausto"); uma gota de suor
    Pc = placa("CASA_a"); p0 = (-6.3, 8.75, 0.15)
    trj = tr(CAIO, Pc, p0, "perfil", direcao_tela(Pc, (0, 1, 0)), "exausto", base=lambda v, t: beira(CAIO, v, 0.42))
    st = ator(trj, tl); st["apoio_m"] = 0.42
    ks = sv((tl - 0.2) / 0.6)
    st["fpose"] = lambda s: pose(CAIO, "perfil", s, base=beira(CAIO, "perfil", 0.42), braco_d=-10 - 3 * sv((s - 0.2) / 0.6), antebraco_d=-64 - 3 * sv((s - 0.2) / 0.6),
                                 braco_e=-8 - 3 * sv((s - 0.3) / 0.6), antebraco_e=-62 - 3 * sv((s - 0.3) / 0.6), cabeca=-9 * sv((s - 0.2) / 0.6),
                                 tronco=1.5 * math.sin(s * 2.0))
    est = dict(placa="CASA_a", cam=cam(Pc, (p0[0], p0[1], 0.95), tl, d, 2.0, 1.6, curva=suave), atores=[st], hora="manha", seca=0.8,
               pos_final=[lambda img: G13.secar(img, 0.6)])
    balde_sob(est, 0, 0.42)
    suor(est, 0, ks, tl - 0.2)
    return est


# ============================================================ 11. A parte mais assustadora
def vinheta(img, k):
    """A luz cai e a vinheta fecha (P69)."""
    if k <= 0:
        return img
    h, w = img.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx - w / 2) / (w * 0.62)) ** 2 + ((yy - h * 0.42) / (h * 0.55)) ** 2)
    m = 1.0 - k * (0.25 + 0.6 * np.clip(r - 0.35, 0, 1))
    return np.clip(img.astype(np.float32) * m[..., None], 0, 255).astype(np.uint8)


def P69(tl, d):   # "E sabe qual seria a parte mais assustadora?": close olhando para a câmera ("preocupacao"); ×3,6; a luz cai
    Pc = placa("CASA13_sala"); v = vista_de(Pc, (0.75, 0.68))
    st = ator(tr(CAIO, Pc, SALA_FIM, v, direcao_tela(Pc, (1, 0, 0)), "preocupacao"), tl)
    st["fpose"] = lambda s: pose(CAIO, v, s, cabeca=-4 * sv((s - 0.8) / 0.6), braco_d=6, antebraco_d=10, braco_e=-6, antebraco_e=-10)
    olhar(st, 0.0, 0.0)
    kv = sv((tl - 0.4) / 2.0)
    return dict(placa="CASA13_sala", cam=cam(Pc, _cabeca_mundo(CAIO, SALA_FIM, -0.12), tl, d, 1.25, 3.6 * 1.25 / 1.3, curva=suave), atores=[st], hora="sala",
                seca=0.8, exp_extra=-0.5 * kv, pos_final=[lambda img: vinheta(img, kv)])


def P70(tl, d):   # "A água não é apenas algo que sai da torneira.": a torneira; uma gota sai e fica parada no ar
    return INS(lambda t_: G13.gota_rede(tl, zoom=1.0 + 0.9 * suave(min(1.0, tl / d)), torneira_k=1.0, gota_y=60 + 140 * sv((tl - 0.3) / 0.8)))


def P71(tl, d):   # "Ela está por trás de praticamente tudo…": a câmera atravessa a gota: canos se espalham como raízes
    return INS(lambda t_: G13.gota_rede(tl, zoom=3.2 + 0.6 * suave(min(1.0, tl / d)), k_raiz=sv((tl - 0.15) / 1.8)))


def P72(tl, d):   # "…que mantém nossa sociedade funcionando:": pull-out: os canos acendem e desenham uma cidade
    return INS(lambda t_: G13.gota_rede(tl, zoom=3.0 - 1.9 * suave(min(1.0, tl / d)), k_raiz=1.0, k_cidade=sv((tl - 0.1) / 1.3)))


def _icones(tl, ate):
    nomes = ["milho", "cruz", "energia", "fabrica"]; t0s = [INI[p] for p in ("P73", "P74", "P75", "P76")]
    tg = INI[ate] + tl
    return {n: sv((tg - t0 + 0.05) / 0.25) for n, t0 in zip(nomes, t0s)}


def P73(tl, d):   # rajada 1 ("…alimentos,")
    return INS(lambda t_: G13.gota_rede(tl, zoom=1.6, k_raiz=1.0, k_cidade=1.0, icones=_icones(tl, "P73")))


def P74(tl, d):   # rajada 2 ("…hospitais,")
    return INS(lambda t_: G13.gota_rede(tl, zoom=1.5, k_raiz=1.0, k_cidade=1.0, icones=_icones(tl, "P74")))


def P75(tl, d):   # rajada 3 ("…energia…")
    return INS(lambda t_: G13.gota_rede(tl, zoom=1.45, k_raiz=1.0, k_cidade=1.0, icones=_icones(tl, "P75")))


def P76(tl, d):   # rajada 4 ("…e indústria."): pull-out mostra os quatro ligados à gota
    return INS(lambda t_: G13.gota_rede(tl, zoom=1.4 - 0.4 * suave(min(1.0, tl / d)), k_raiz=1.0, k_cidade=1.0, icones=_icones(tl, "P76")))


def P77(tl, d):   # "Sem água, não é apenas o banho que acaba...": a gota esvazia; os canos e os ícones apagam
    ka = sv((tl - 0.3) / 2.6)
    ic = {n: 1.0 - sv((tl - 0.9 - 0.45 * i) / 0.4) for i, n in enumerate(["milho", "cruz", "energia", "fabrica"])}
    return INS(lambda t_: G13.gota_rede(tl, zoom=1.0 + 0.25 * suave(min(1.0, tl / d)), k_raiz=1.0, k_cidade=1.0, icones=ic, k_apaga=ka,
                                        k_vazia=sv((tl - 0.1) / 2.2)))


def _centro_seco(tl, d, t_cam, z0, z1):
    Pc = placa("CEN_faixa")
    it = [(FIG[1], -4.3, 21.0, 1, 0.95, 0.0), (FIG[6], -4.0, 25.5, -1, 1.05, 0.5), (FIG[9], -4.55, 19.5, 1, 0.85, 1.1),
          (FIG[3], 4.2, 26.0, -1, 0.9, 0.3), (FIG[10], 4.5, 21.5, 1, 1.0, 0.8), (FIG[2], -4.5, 27.0, -1, 0.8, 1.4)]
    at = passantes(Pc, tl, it, rosto="exausto", objetos={0: ("d", G13.galao_mao(0.0)), 4: ("e", G13.balde_mao(0xFFE0453A))})
    alvo = lambda s: (-1.0, 22.8 + 0.6 * s, 1.0)
    return Pc, dict(placa="CEN_faixa", cam=cam(Pc, alvo, t_cam, d, z0, z1), atores=at, hora="manha", seca=0.8, exp_extra=-0.25)


def P78(tl, d):   # "…é praticamente a vida como conhecemos…": o centro ainda em movimento (tudo em tom seco)
    Pc, est = _centro_seco(tl, d, tl, 1.2, 1.3)
    est["pos_final"] = [lambda img: G13.secar(img, 0.8)]
    fx(est, lambda cv, X: G13.poeira(cv, tl, 0.6, n=60, vento=1.2))
    return est


T_PARA = 1.25     # P79: os figurantes desaceleram e param; a imagem congela


def P79(tl, d):   # "…que começa a parar.": tudo para; a câmera desacelera até congelar
    d78 = DUR["P78"]
    tv = d78 + (min(tl, T_PARA) - 0.5 * min(tl, T_PARA) ** 2 / T_PARA)      # tempo que desacelera até parar
    Pc, est = _centro_seco(tv, d78, tv, 1.2, 1.3)        # v1: min(tv, d78) travava a câmera no fim do P78 (parada desde o início)
    ks = sv((tl - T_PARA) / 0.5)
    est["pos_final"] = [lambda img: G13.secar(img, 0.8 + 0.2 * ks), lambda img: vinheta(img, 0.5 * ks)]
    # v1: depois do congelamento a câmera ficava parada (QA camera_em_movimento). A cidade continua congelada; só a câmera
    # se aproxima devagar (+6 %), o que reforça o "parar".
    if tl > T_PARA:
        est["cam"] = dict(est["cam"]); est["cam"]["zoom"] = est["cam"]["zoom"] * (1.0 + 0.06 * suave(min(1.0, (tl - T_PARA) / max(0.1, d - T_PARA))))
    return est


# ============================================================ 12. O recado e a pergunta
def _agua_pia(est, k, t):
    """O fio de água saindo da bica da pia (2D), com brilho."""
    def f(cv, X):
        if k <= 0:
            return
        a = X.tela(BICA); b = X.tela((BICA[0], BICA[1] - 0.04, 0.86))
        G13.jato_mangueira(cv, a, b, t, k, larg=10)
    return obj(est, f)


def P80(tl, d):   # "Então, da próxima vez que tu abrir uma torneira…": luz normal; abre a torneira e a água sai ("sorriso")
    est, st, Pc = _na_pia(tl, rosto="sorriso" if tl > 0.9 else "curioso")
    st["fpose"] = lambda s: pose(CAIO, "costas", s, braco_d=22 * sv((s - 0.2) / 0.4), antebraco_d=-18 * sv((s - 0.2) / 0.4), braco_e=10, antebraco_e=6)
    est["cam"] = cam(Pc, (-0.05, 1.2, 1.45), tl, d, 1.25, 1.5, curva=suave)
    _agua_pia(est, sv((tl - 0.55) / 0.2), tl)
    return est


def P81(tl, d):   # "…e sair água normalmente,": macro: a água escorrendo pela mão, com brilho
    return INS(lambda t_: G13.torneira(0.6 * tl, "agua", zoom0=1.1, zoom1=1.22, dur=d, giro=1.0, agua=1.0, mao=0.0))   # v1: mão chapada mal lida


def P82(tl, d):   # "…lembra de uma coisa:": olha para a câmera e ergue um dedo (do próprio lado)
    Pc = placa("BAN13_porta")
    st = ator(tr(CAIO, Pc, FRENTE_PORTA, "frente", 1, "sereno"), tl)
    st["fpose"] = lambda s: maos_forma(CAIO, "frente", s, {"d": "ergue"}, sv((s - 0.25) / 0.35), mao="apontar", palma=True, cabeca=3)
    st["rosto"] = CAIO.A.rosto_com_piscada("sereno" if tl < 0.3 else "convencido", tl)
    return dict(placa="BAN13_porta", cam=cam(Pc, _cabeca_mundo(CAIO, FRENTE_PORTA, -0.08), tl, d, 1.35, 1.55, xf=0.57), atores=[st], hora="ban")   # v1: −0,25 e 1,8–2,15 cortavam a cabeça


def P83(tl, d):   # "Talvez tu esteja desperdiçando…": escovando com a torneira aberta; ele repara e para
    tp = 1.05
    est, st, Pc = _na_pia(tl, rosto="sereno" if tl < tp else "curioso", escova=True)
    st["fpose"] = lambda s: pose(CAIO, "costas", s, braco_d=40 - 18 * sv((s - tp) / 0.4), antebraco_d=-70 + 52 * sv((s - tp) / 0.4) + 6 * math.sin(s * 10) * (1 - sv((s - tp) / 0.2)), braco_e=10, antebraco_e=6,
                                 cabeca=-5 * sv((s - tp) / 0.3))
    est["cam"] = cam(Pc, (-0.05, 1.25, 1.45), tl, d, 1.4, 1.5)
    _agua_pia(est, 1.0, tl)
    return est


def P84(tl, d):   # "…justamente um dos recursos mais valiosos…": fecha a torneira; a última gota pendurada brilha como diamante
    return INS(lambda t_: G13.torneira(tl, "gota", zoom0=1.2, zoom1=1.6, dur=d, giro=1.0 - sv(tl / 0.4), diamante=sv((tl - 0.5) / 0.6)))


def P85(tl, d):   # "…que existem no planeta.": a Terra no espaço, azul
    return INS(lambda t_: G13.terra(tl, k=1.0, zoom=1.35 - 0.35 * suave(min(1.0, tl / d))))


def P86(tl, d):   # "Porque dinheiro pode acabar e ser recuperado...": a nota volta à carteira; o cofrinho enche
    return INS(lambda t_: G13.nota_voa(tl, tl / d))


def P87(tl, d):   # "Mas sem água, ninguém consegue sobreviver.": uma gota cai em câmera lenta sobre o barro rachado
    return INS(lambda t_: G13.barro_gota(tl, sv((tl - 0.2) / 2.4), zoom=1.0 + 0.2 * suave(min(1.0, tl / d))))


def P88(tl, d):   # "E aí, tu conseguiria passar 30 dias sem água encanada?": close ("curioso") + "30 DIAS?" até o fim
    Pc = placa("CASA13_sala"); v = vista_de(Pc, (0.75, 0.68))
    st = ator(tr(CAIO, Pc, SALA_FIM, v, direcao_tela(Pc, (1, 0, 0)), "sereno"), tl)
    st["fpose"] = lambda s: pose(CAIO, v, s, cabeca=5 * sv((s - 0.9) / 0.5), braco_d=6, antebraco_d=10, braco_e=-6, antebraco_e=-10)
    st["rosto"] = CAIO.A.rosto_com_piscada("sereno" if tl < 0.9 else "curioso", tl); st["fala"] = tl < 4.4
    olhar(st, 0.0, 0.0)
    est = dict(placa="CASA13_sala", cam=cam(Pc, _cabeca_mundo(CAIO, SALA_FIM, -0.12), min(tl, d - 2.0), d - 2.0, 2.4, 2.9, curva=suave), atores=[st],
               hora="sala")
    k30 = sv((tl - wl("P88", "30") + 0.05) / 0.3)
    fx(est, lambda cv, X: G13.selo_30(cv, OW * 0.27, OH * 0.62, k30, tl))
    est["fim"] = sv((tl - (d - 0.6)) / 0.6)
    return est


# ============================================================ lista de planos (inícios do planejamento autorizado, entre palavras)
import decupagem_ep13 as DEC      # noqa: E402
INICIOS = [it[0] for _, itens in DEC.SEQ for it in itens]
assert len(INICIOS) == 88
ENTRADAS = {"P06": "crash", "P23": "crash", "P36": "fusao", "P45": "chicote", "P53": "fusao", "P54": "corte", "P71": "mergulho", "P80": "fusao",
            "P85": "fusao", "P87": "fusao"}


def _planos():
    out = []
    for i, ini in enumerate(INICIOS):
        pid = f"P{i + 1:02d}"; fim = INICIOS[i + 1] if i + 1 < len(INICIOS) else FIM_TOTAL
        out.append((pid, ini, fim, globals()[pid], None if i == 0 else ENTRADAS.get(pid, "corte")))
    return out


PLANOS = _planos(); INI = {p[0]: p[1] for p in PLANOS}; DUR = {p[0]: p[2] - p[1] for p in PLANOS}; DUR_TOTAL = PLANOS[-1][2]
ANTERIOR = {PLANOS[i][0]: PLANOS[i - 1][0] for i in range(1, len(PLANOS))}

# mapa fala → imagem: a palavra-chave de cada plano e a ação que aparece nela
MAPA = [("imagina", "P01", "o olho abre"), ("acordar", "P01", "o olho abre (acordando)"), ("banheiro", "P03", "entra no banheiro"), ("torneira", "P04", "gira o registro"),
        ("escovar", "P05", "a escova debaixo da bica"), ("sair", "P06", "só um sopro de ar"), ("absolutamente", "P07", "o registro até o fim, o estalo"),
        ("nada", "P08", "o susto, a escova na boca"), ("manutenção", "P10", "os cones da manutenção"), ("bairro", "P10", "os cones; a mangueira seca"),
        ("celular", "P11", "ergue o celular"), ("notícia", "P12", "a manchete"), ("assustadora", "P13", "a luz da tela no rosto"),
        ("brasil", "P14", "o mapa secando"), ("abastecimento", "P15", "os canos param"), ("casas", "P16", "as caixas d'água"),
        ("milhões", "P17", "MILHÕES DE PESSOAS SEM ÁGUA"), ("primeiro", "P18", "DIA 1"), ("tranquilo", "P19", "vizinhos conversando"),
        ("logo", "P20", "dá de ombros no portão"), ("passam", "P21", "DIA 2, DIA 3"), ("três", "P22", "abre a torneira devagar"), ("nada", "P23", "a bica seca"),
        ("supermercado", "P24", "entra no supermercado"), ("garrafas", "P25", "o corredor da ÁGUA"), ("prateleiras", "P26", "as prateleiras vazias"),
        ("vazias", "P27", "o close preocupado"), ("ideia", "P28", "todos levando fardos"), ("quinto", "P29", "DIA 5"), ("banho", "P30", "o balde no box"),
        ("gota", "P31", "a gota da caneca"), ("restaurantes", "P32", "a porta de aço desce"), ("escolas", "P33", "AULAS SUSPENSAS"),
        ("hospitais", "P34", "o hospital"), ("dificuldades", "P35", "o funcionário com galões"), ("descarga", "P36", "a lembrança da descarga"),
        ("agora", "P37", "a mão parada no botão"), ("apertar", "P38", "o dedo encosta e recua"), ("semana", "P39", "DIA 7"),
        ("caminhões-pipa", "P40", "o caminhão-pipa"), ("abastecer", "P41", "a mangueira enche o balde"), ("filas", "P42", "a fila do alto"),
        ("formam", "P43", "chega ao fim da fila"), ("baldes", "P44", "mãos nos baldes"), ("galões", "P45", "o galão passa"),
        ("recipiente", "P46", "panela, banheirinha, vaso"), ("assustador", "P47", "olha o celular na fila"), ("importância", "P48", "a nota na sarjeta"),
        ("milhões", "P49", "R$ 1.000.000,00"), ("beber", "P50", "a garrafa vazia"), ("resolver", "P51", "o motorista nega"),
        ("quinze", "P52", "DIA 15"), ("pior", "P53", "a rua seca"), ("alimentos", "P54", "o campo seco"), ("plantações", "P55", "a rachadura"),
        ("animais", "P56", "o gado ao longe"), ("disparam", "P57", "o preço dispara"), ("potável", "P58", "a última garrafa"), ("ouro", "P59", "a vitrine dourada"),
        ("mês", "P60", "DIA 30"), ("brasil", "P61", "o mapa todo seco"), ("cidades", "P62", "o centro seco"), ("hábitos", "P63", "a sala com bacias"),
        ("lavar", "P64", "a roupa na bacia"), ("cozinhar", "P65", "a panela"), ("banho", "P66", "a caneca no balde"), ("escovar", "P67", "o copinho"),
        ("desafios", "P68", "senta exausto"), ("assustadora", "P69", "o close; a luz cai"), ("torneira", "P70", "a gota parada no ar"),
        ("tudo", "P71", "as raízes de cano"), ("sociedade", "P72", "a cidade dentro da gota"), ("alimentos", "P73", "o milho"), ("hospitais", "P74", "a cruz"),
        ("energia", "P75", "a barragem"), ("indústria", "P76", "a fábrica"), ("acaba", "P77", "tudo apaga"), ("vida", "P78", "o centro em movimento"),
        ("parar", "P79", "tudo para"), ("torneira", "P80", "a água sai"), ("normalmente", "P81", "a água na mão"), ("lembra", "P82", "ergue o dedo"),
        ("desperdiçando", "P83", "a água correndo à toa"), ("valiosos", "P84", "a gota diamante"), ("planeta", "P85", "a Terra"),
        ("dinheiro", "P86", "a nota volta"), ("sobreviver", "P87", "a gota no barro"), ("30", "P88", "30 DIAS?")]


# ============================================================ legendas
DESTAQUES = {"IMAGINA", "TORNEIRA", "NADA", "NOTÍCIA", "ASSUSTADORA", "BRASIL", "CRISE", "MILHÕES", "PRIMEIRO", "TRÊS", "SUPERMERCADO", "VAZIAS",
             "QUINTO", "LUXO", "GOTA", "RESTAURANTES", "ESCOLAS", "HOSPITAIS", "DESCARGA", "APERTAR", "SEMANA", "CAMINHÕES-PIPA", "FILAS", "BALDES",
             "GALÕES", "DINHEIRO", "QUINZE", "PIOR", "ALIMENTOS", "DISPARAM", "OURO", "MÊS", "HÁBITOS", "ASSUSTADORA", "ENERGIA", "INDÚSTRIA",
             "VIDA", "PARAR", "LEMBRA", "DESPERDIÇANDO", "VALIOSOS", "PLANETA", "SOBREVIVER", "30", "ENCANADA"}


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
    return est


def estado(t):
    pid, ini, fim, fn, ent = plano_em(t); tl = t - ini
    est = fn(tl, fim - ini); est.update(id=pid, tl=tl, entrada=ent, t=t, dur=fim - ini)
    pos_estado(est, tl, fim - ini)
    return est


_BASE = {}
_FOTO = {}


def foto(pid, tl):
    """Imagem de outro plano (a tela do celular por cima do ombro): renderizada uma vez por processo."""
    if (pid, tl) not in _FOTO:
        _FOTO[(pid, tl)] = quadro_base(INI[pid] + tl)
    return _FOTO[(pid, tl)]


def quadro_base(t, n=None):
    """Imagem do quadro sem legenda nem marca d'água (também usada nas transições e na tela do celular)."""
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
    elif ent == "mergulho" and tl < 0.25:
        img = GM.onda(img, 1 - tl / 0.25)
    elif ent == "crash" and tl < 0.2:
        img = V22.crash(img, tl / 0.2)
    elif ent == "chicote" and tl < 0.16:
        img = V22.chicote(img, tl / 0.16, 1 if zlib.crc32(est["id"].encode()) % 2 else -1)
    elif ent == "flash" and tl < 0.12:
        img = GM.clarao(img, 0.85 * (1 - tl / 0.12))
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
    simult = int(os.environ.get("TRABALHADORES", "2")); trab = int(os.environ.get("SEGMENTOS", "10"))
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
