#!/usr/bin/env python3
"""DEMONSTRAÇÃO DE ATUAÇÃO (09/12/2026, pedido do diretor: "direção de animação, atuação, movimentação corporal, expressões"
e "usar a v24 como referência … as expressões, os olhos") — PROPOSTA, nada entra na produção sem aprovação.

Personagem oficial: o Dudu (rig v2.1 intacto). Cenário existente: a calçada do bairro (placa MUR_calcada do EP12), LUZ=v22.
O mesmo texto falado (8 s, quatro emoções) feito de dois jeitos, lado a lado:
  A = como fazemos hoje: expressão trocada por nome no tempo da fala, pose de gesto, câmera em aproximação contínua.
  B = proposta: (1) rosto v24 (olho com branco, lágrimas, rubor, esforço "> <", suor);
                (2) boca acompanhando as sílabas e piscadas dirigidas;
                (3) cada ação com preparação → execução → passa do ponto → acomoda (peso e continuidade);
                (4) câmera dirigida por emoção: aproxima falando, mergulho rápido no susto, chega devagar no choro,
                    recua e treme no esforço.
Batidas: 0–2,2 s fala · 2,2–3,6 s susto · 3,6–5,6 s choro · 5,6–8,0 s esforço → decidido.
Uso: prova_atuacao.py [--video] [--quadros]
"""
import os, sys, math, json, subprocess
from pathlib import Path
os.environ.setdefault("LUZ", "v22")
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[1]
sys.path.insert(0, str(RAIZ / "producoes/ep12_muro_parte2/codigo"))
sys.path.insert(0, str(RAIZ / "personagens/elenco_v2"))
import numpy as np, cv2, skia                      # noqa: E402
import cenas_ep12 as C                             # noqa: E402
import rosto_v24 as R24                            # noqa: E402

SAIDA = AQUI / "saida"; SAIDA.mkdir(exist_ok=True)
DUR = 8.0; FPS = 30
DU = C.DU; R24.instalar(DU)
POS = (-5.1, 13.4, 0.15)
BATIDAS = [(0.0, "fala"), (2.2, "susto"), (3.6, "choro"), (5.6, "esforco")]
TEXTO = [(0.05, "DUDU OLHOU PRA RUA"), (1.1, "E FALOU BAIXINHO"), (2.25, "FOI AÍ QUE"), (2.9, "ELE VIU!"),
         (3.7, "TUDO O QUE"), (4.6, "ELE PERDEU"), (5.65, "MAS ELE"), (6.6, "NÃO DESISTIU")]


def cl(x): return max(0.0, min(1.0, x))
def sv(x): x = cl(x); return x * x * (3 - 2 * x)
def saida_(x): x = cl(x); return 1 - (1 - x) ** 3


def volta(x, s=1.9):          # ease-out que passa do ponto e volta (overshoot)
    x = cl(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def janela(t, a, b, ra=0.15, rb=0.2):
    return sv((t - a) / ra) * (1 - sv((t - b) / rb))


# ---------------------------------------------------------------- A: como fazemos hoje
def plano_A(tl):
    Pc = C.placa("MUR_calcada")
    trj = C.tr(DU, Pc, POS, "tres_quartos", 1, "falando")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: C.gesto_fala(DU, v, t, tl_, 0.8), ease=0.3)
    trj.faz(tipo="funcao", t0=2.2, fn=lambda v, t, tl_: C.pose(DU, v, t, braco_d=10, braco_e=-10), ease=0.3)
    trj.rosto(0.0, "falando", (0.0, 0.0)).rosto(2.2, "surpresa", (0.0, 0.0)).rosto(3.6, "triste", (0.0, 0.3)).rosto(5.6, "bravo", (0.0, 0.0)) \
       .rosto(6.9, "determinado", (0.2, 0.0))
    est = dict(placa="MUR_calcada", cam=C.cam(Pc, (POS[0], POS[1], 1.25), tl, DUR, 1.55, 1.85, curva=C.suave), atores=[C.ator(trj, tl)],
               hora="tarde", id="PROVA_A", t=tl, tl=tl, entrada="corte", dur=DUR)
    C._pos_estado(est, tl, DUR)
    return est


# ---------------------------------------------------------------- B: proposta
def boca_fala(e, t, ritmo=5.2, forca=1.0):
    """Sílabas: a boca abre e fecha com ritmo irregular; fechamentos curtos viram "linha"; vogais "o" de vez em quando."""
    f = ritmo * t + 0.35 * math.sin(1.7 * t) + 0.2 * math.sin(4.1 * t)
    ab = abs(math.sin(math.pi * f)) ** 0.8 * (0.62 if int(f) % 3 else 0.42) * forca
    if ab < 0.12:
        e.update(boca="linha", abertura=0.0, sorriso=0.1)
    elif int(f) % 4 == 2:
        e.update(boca="o", abertura=ab * 0.9, largura=0.75)
    else:
        e.update(boca="aberta", abertura=ab, sorriso=0.15, largura=0.95, dentes=ab > 0.45)
    return e


def piscar(t, tempos, dur=0.12):
    v = 0.0
    for tp in tempos:
        x = (t - tp) / dur
        if 0 <= x <= 1:
            v = max(v, 1 - abs(2 * x - 1))
    return v


def rosto_B(t):
    G = DU.G
    if t < 2.2:                                     # fala: ênfase nas sobrancelhas, olhar para a rua e para nós
        e = G.expr("falando"); e = boca_fala(e, t)
        enf = janela(t, 0.5, 0.8) + janela(t, 1.4, 1.7)
        e["sobr"] = (0.03 + 0.05 * enf, 0.02 + 0.05 * enf, 0.01 + 0.02 * enf)
        e["olhar"] = (0.55, 0.0) if t < 1.0 else (0.0, 0.0)
        e["palp_sup"] = max(0.08, piscar(t, [0.95, 1.95]))
    elif t < 3.6:                                   # susto: preparação (aperta os olhos), estouro, acomoda
        s = t - 2.2
        if s < 0.14:
            e = G.expr("falando"); e.update(boca="linha", abertura=0.0); e["palp_sup"] = 0.35 + 0.65 * sv(s / 0.1)
            e["sobr"] = (-0.02, -0.01, 0.0)
        else:
            e = G.expr("surpresa"); k = volta((s - 0.14) / 0.22)
            e["abertura"] = 0.7 + 0.25 * k - 0.15 * sv((s - 0.6) / 0.6)
            e["sobr"] = (0.09 + 0.03 * k, 0.08 + 0.03 * k, 0.06)
            e["pupila"] = 0.55 - 0.15 * cl(k)
            e["olhar"] = (0.15 * math.sin(s * 23) * (1 - sv(s / 0.7)), 0.0)          # olho tremendo, depois fixa
            e["palp_sup"] = piscar(t, [3.35])
    elif t < 5.6:                                   # choro: os olhos enchem, a boca treme, soluço
        s = t - 3.6
        e = G.expr("choro"); kk = sv(s / 0.6)
        e["lagrima"] = kk; e["rubor"] = 0.8 * kk; e["t"] = t
        e["abertura"] = 0.08 + 0.06 * abs(math.sin(s * 9)); e["sorriso"] = -0.6 - 0.15 * math.sin(s * 7)
        e["olhar"] = (0.0, 0.35)
        e["palp_sup"] = max(0.42 + 0.1 * janela(s, 0.8, 1.0, 0.05, 0.1) + 0.1 * janela(s, 1.4, 1.6, 0.05, 0.1), piscar(t, [4.9]))
    else:                                           # esforço: respira, espreme, solta, decidido
        s = t - 5.6
        if s < 0.3:
            e = G.expr("choro"); e.update(lagrima=1 - sv(s / 0.3), rubor=0.6, t=t, palp_sup=0.3, boca="o", abertura=0.35)
            e["sobr"] = (0.0, 0.02, 0.0)
        elif s < 1.25:
            e = G.expr("esforco"); e["t"] = t; e["rubor"] = 0.5
            e["abertura"] = 0.3 + 0.05 * math.sin(s * 30)
        else:
            e = G.expr("determinado"); e["t"] = t
            e["palp_sup"] = max(0.2, piscar(t, [7.45])); e["suor"] = 1 - sv((s - 1.25) / 1.0)
            e["olhar"] = (0.0, 0.0)
    for k, v in R24.EXTRAS.items():
        e.setdefault(k, v)
    return e


def corpo_B(v, t):
    """Pose por batida, com preparação, passar do ponto e acomodação. Devolve (pose, dz) — dz = afundar/subir o corpo (m)."""
    P = DU
    if t < 2.2:
        b = math.sin(2 * math.pi * 0.9 * t)
        nod = -4 * janela(t, 0.5, 0.75, 0.08, 0.12) - 4 * janela(t, 1.4, 1.65, 0.08, 0.12)
        p = C.pose(P, v, t, braco_d=(22 + 10 * b), antebraco_d=(55 + 20 * max(0.0, b)), braco_e=-8, antebraco_e=-12,
                   cabeca=nod + 3 * math.sin(t * 1.3), tronco=2 * math.sin(t * 1.1))
        p["dedos_d"] = P.G.mao("aberta"); p["mao_vista_d"] = "palma"
        return p, 0.0
    if t < 3.6:
        s = t - 2.2
        prep = sv(s / 0.14) * (1 - sv((s - 0.14) / 0.08))           # antecipação: encolhe e inclina para a frente
        k = volta((s - 0.14) / 0.24) if s > 0.14 else 0.0            # estouro para trás, passa do ponto, acomoda
        rel = sv((s - 0.9) / 0.5)
        p = C.pose(P, v, t, tronco=4 * prep - 11 * k + 3 * rel, cabeca=5 * prep - 9 * k + 3 * rel,
                   braco_d=10 + 50 * k - 15 * rel, antebraco_d=20 + 85 * k - 20 * rel, braco_e=-10 - 50 * k + 15 * rel, antebraco_e=-20 - 85 * k + 20 * rel)
        p["dedos_d"] = P.G.mao("aberta"); p["dedos_e"] = P.G.mao("aberta")
        return p, -0.035 * prep + 0.025 * cl(k) * (1 - rel)
    if t < 5.6:
        s = t - 3.6
        cai = sv(s / 0.5)                                           # os ombros caem, a cabeça baixa
        sol = janela(s, 0.8, 0.95, 0.05, 0.12) + janela(s, 1.4, 1.55, 0.05, 0.12)   # soluço
        p = C.pose(P, v, t, tronco=6 * cai - 3 * sol, cabeca=10 * cai - 4 * sol, braco_d=4, antebraco_d=6, braco_e=-4, antebraco_e=-6)
        return p, -0.02 * cai + 0.012 * sol
    s = t - 5.6
    insp = sv(s / 0.3)                                              # inspira: peito sobe, para trás
    esf = sv((s - 0.3) / 0.15) * (1 - sv((s - 1.25) / 0.3))         # espreme: punhos, inclina para a frente
    dec = sv((s - 1.25) / 0.4)
    p = C.pose(P, v, t, tronco=-4 * insp * (1 - esf) + 7 * esf - 2 * dec, cabeca=-3 * insp + 4 * esf - 3 * dec + 1.5 * math.sin(s * 2) * dec,
               braco_d=12 - 4 * esf, antebraco_d=22 + 14 * esf, braco_e=-12 + 4 * esf, antebraco_e=-22 - 14 * esf)   # punhos cerrados junto ao corpo
    p["dedos_d"] = P.G.mao("punho"); p["dedos_e"] = P.G.mao("punho")
    return p, 0.015 * insp * (1 - esf) - 0.03 * esf + 0.004 * math.sin(s * 40) * esf


def zoom_B(t):
    if t < 2.2:
        return 1.5 + 0.12 * saida_(t / 2.2)
    if t < 3.6:
        s = t - 2.2
        return 1.62 + 0.75 * saida_((s - 0.14) / 0.2) if s > 0.14 else 1.62      # mergulho rápido no estouro
    if t < 5.6:
        return 2.37 + 0.18 * sv((t - 3.6) / 2.0)                              # chega devagar no choro
    s = t - 5.6
    return 2.55 - 0.75 * saida_((s - 0.25) / 0.5)                             # recua para ver o corpo no esforço


def plano_B(tl):
    Pc = C.placa("MUR_calcada")
    trj = C.tr(DU, Pc, POS, "tres_quartos", 1, "falando")
    st = C.ator(trj, tl)
    p, dz = corpo_B("tres_quartos", tl)
    st["pose"] = p; st["pos"] = C.V((POS[0], POS[1], POS[2] + dz)); st["rosto"] = rosto_B(tl)
    alvo = (POS[0], POS[1], 1.25 + (0.18 if 2.36 < tl < 5.85 else 0.0) * sv(min(tl - 2.36, 5.85 - tl) / 0.25))
    c = C.AT.seguir(Pc, lambda s: C.V(alvo, float), tl, 0.5, 0.45, zoom_B(tl))
    tre = janela(tl, 2.34, 2.7, 0.02, 0.2) * 9 + janela(tl, 6.0, 6.85, 0.05, 0.2) * 4
    px, py = c.get("pan", (0.0, 0.0)); c = dict(c); c["pan"] = (px + tre * math.sin(tl * 71), py + tre * math.cos(tl * 57))
    est = dict(placa="MUR_calcada", cam=c, atores=[st], hora="tarde", id="PROVA_B", t=tl, tl=tl, entrada="corte", dur=DUR)
    C._pos_estado(est, tl, DUR)
    est["cam"] = c        # a câmera do B já é dirigida (sem a flutuação automática)
    if 2.36 <= tl <= 2.75:      # linhas de impacto no estouro do susto
        C.fx(est, lambda cv, X: C.GF.linhas_velocidade(cv, tl, C.OW, C.OH, 0.9 * (1 - sv((tl - 2.36) / 0.4))))
    return est


def quadro(modo, tl, n=0):
    C.LUZ_MODO = "v22"; C.FLUIDO = True
    R24.ativar(modo == "B")
    est = plano_B(tl) if modo == "B" else plano_A(tl)
    img, rosto_y = C.render_cena(est, n, tl, tl)
    img = C.V22.acabamento(img, n, vinheta=1.05)
    s = skia.Surface(C.OW, C.OH); cv = s.getCanvas(); cv.drawImage(C.GF.skimg(img), 0, 0); C.GF.marca_dagua(cv)
    txt = [x for x in TEXTO if x[0] <= tl][-1][1]
    leg = C.GF.Legendas([dict(ini=0.0, fim=99.0, txt=txt, dest=[w for w in txt.split() if w.strip("!") in ("RUA", "VIU", "PERDEU", "DESISTIU")])])
    leg.desenhar(cv, 1.0, rosto_y)
    R24.ativar(False)
    return C.GF.snap(s)


def rotulo(img, txt):
    t = cv2.resize(img, (540, 960)).copy()
    cv2.rectangle(t, (0, 0), (540, 40), (0, 0, 0), -1)
    cv2.putText(t, txt, (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2, cv2.LINE_AA)
    return t


def quadros():
    ts = [0.6, 2.28, 2.55, 3.2, 4.6, 5.75, 6.3, 7.4]
    linhas = []
    for modo, nome in (("A", "A hoje"), ("B", "B proposta")):
        linhas.append(np.hstack([cv2.resize(rotulo(quadro(modo, t, int(t * FPS)), f"{nome} {t:.2f}s"), (270, 480)) for t in ts]))
    cv2.imwrite(str(SAIDA / "folha_A_x_B.jpg"), cv2.cvtColor(np.vstack(linhas), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
    for t in (2.55, 4.6, 6.3):
        a = quadro("A", t, int(t * FPS)); b = quadro("B", t, int(t * FPS))
        cv2.imwrite(str(SAIDA / f"A_x_B_{t:.2f}s.jpg"), cv2.cvtColor(np.hstack([rotulo(a, "A hoje"), rotulo(b, "B proposta")]), cv2.COLOR_RGB2BGR),
                    [cv2.IMWRITE_JPEG_QUALITY, 92])


def video():
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x960", "-r", str(FPS), "-i", "pipe:0",
                           "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(SAIDA / "prova_atuacao_A_x_B.mp4")], stdin=subprocess.PIPE)
    for n in range(int(DUR * FPS)):
        tl = n / FPS
        a = quadro("A", tl, n); b = quadro("B", tl, n)
        ff.stdin.write(np.ascontiguousarray(np.hstack([rotulo(a, "A hoje"), rotulo(b, "B proposta")])).tobytes())
    ff.stdin.close(); ff.wait(); print("video ok")


if __name__ == "__main__":
    if "--quadros" in sys.argv or len(sys.argv) == 1:
        quadros(); print("quadros ok")
    if "--video" in sys.argv:
        video()
