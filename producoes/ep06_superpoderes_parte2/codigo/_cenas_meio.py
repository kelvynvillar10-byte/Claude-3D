# ======================================================================= ajudantes da Parte 2
def deitar(st, giro, Pc=None):
    """Personagem caído: o desenho gira em torno da pelve (giro em graus, + = cai para trás) e desce até o chão."""
    P = st["P"]; u = AE.altura(P) / P.altura_H
    st["incl"] = giro; k = abs(math.sin(math.radians(giro)))
    st["pos"] = V(st["pos"], float) - [0, 0, (P.H.PROP["barra_camisa"] - st["pose"].get("raiz", [0, 0])[1] - 0.32) * u * k]
    st["deitado"] = k; return st


def arremesso(P, Pc, ini, fim, t0, dur, tl, giro_fim=-90, altura=0.9, vista="perfil", direcao=1, rosto="medo"):
    """Arremessado: voo balístico de ini até fim, girando, e cai deitado (com quique)."""
    u = min(1.0, max(0.0, (tl - t0) / dur)); pos = lerp(V(ini, float), V(fim, float), saida(u))
    pos = pos + [0, 0, altura * 4 * u * (1 - u)]
    trj = tr(P, Pc, pos, vista, direcao, rosto)
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(P, v, t, braco_d=-120, antebraco_d=-30, braco_e=110, antebraco_e=30, coxa_d=-30, canela_d=40, coxa_e=10, canela_e=30), ease=0.05)
    st = ator(trj, tl)
    if tl >= t0:
        g = giro_fim * min(1.0, u * 1.1) + (8 * math.sin(math.pi * min(1.0, (tl - t0 - dur) / 0.25)) if tl > t0 + dur else 0.0)
        deitar(st, g)
    return st


def caido(P, Pc, pos, tl, giro=-90, rosto="dormindo", levanta=None, vista="perfil", direcao=1):
    """Deitado no chão; com 'levanta' (instante), apoia e se levanta em 0,6 s."""
    trj = tr(P, Pc, pos, vista, direcao, rosto)
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(P, v, t, braco_d=-150, antebraco_d=-20, braco_e=160, antebraco_e=10, coxa_d=-15, canela_d=20), ease=0.05)
    st = ator(trj, tl)
    k = 1.0 if levanta is None else 1.0 - suave((tl - levanta) / 0.6)
    if k > 0.01:
        deitar(st, giro * k)
    return st


def peito(X, i, r, k, t):
    """Luz vermelha no peito do ator i."""
    st, x, y, tam = X.ator_px(i); P = st["P"]; u = tam / P.altura_H
    yc = y - (P.H.PROP["ombro"] - 0.45) * u
    G6.luz_peito(X.cv, x + (0.05 * u if st["vista"] == "tres_quartos" else 0.0) * st["direcao"], yc, r * u / 60, k, t)


CEN_V = (0.3, 15.0, 0.0)
CEN_K = {"H": (-1.3, 9.0, 0.0), "J": (1.5, 9.2, 0.0), "D": (0.1, 8.4, 0.0)}
CHAO_K = {"H": (-1.6, 7.0, 0.0), "J": (1.8, 7.3, 0.0), "D": (0.2, 6.4, 0.0)}   # onde caem depois do 1º arremesso
LONGE_K = {"H": (-2.2, 4.0, 0.0), "J": (2.3, 4.4, 0.0), "D": (0.0, 3.4, 0.0)}  # depois da explosão roxa
PORTAL_T = (0.6, 42.0, 24.0)                                                    # o portal no céu (mundo)


def _vil(Pc, tl, rosto="sorriso_mau", vista="frente", direcao=1, fn=None, pos=CEN_V):
    trj = tr(VI, Pc, pos, vista, direcao, rosto)
    if fn:
        trj.faz(tipo="funcao", t0=0.0, fn=fn, ease=0.3)
    return trj


def _kids(Pc, tl, posd=CEN_K, rostos=("medo", "medo", "medo"), vista="costas", fns=None, direcoes=(1, 1, 1)):
    out = []
    for (P, k), r, dr in zip(((HE, "H"), (JU, "J"), (DA, "D")), rostos, direcoes):
        trj = tr(P, Pc, posd[k], vista, dr, r)
        if fns and fns.get(k):
            trj.faz(tipo="funcao", t0=0.0, fn=fns[k], ease=0.25)
        out.append(trj)
    return out


# ======================================================================= 1. presos e derrubados
def P00(tl, d):   # título "PARTE 2 — O VERDADEIRO DONO DOS PODERES" (cartela sobre a silhueta)
    return dict(insert=lambda t: G6.cartela_titulo(t, tl / d), sem_legenda=True)


def P01(tl, d):   # "A energia misteriosa envolveu Heitor, Jubileu e Davi.": os três na espiral, flutuando
    Pc = placa("CEN_a")
    kids = _kids(Pc, tl, rostos=("medo", "medo", "medo"), vista="frente", fns={
        k: (lambda v, t, tl_, P=P, i=i: pose(P, v, t, braco_d=75 + 25 * math.sin(tl_ * 9 + i), antebraco_d=40, braco_e=-75 - 25 * math.sin(tl_ * 8 + i), antebraco_e=-40))
        for i, (k, P) in enumerate((("H", HE), ("J", JU), ("D", DA)))})
    sts = []
    for x in kids:
        st = ator(x, tl); st["pos"] = st["pos"] + [0, 0, 0.35 + 0.05 * math.sin(tl * 2)]; sts.append(st)
    est = dict(placa="CEN_a", cam=cam(Pc, (0.1, 9.0, 1.1), tl, d, 1.3, 1.6, curva=suave), atores=sts, hora="escuro", luz_roxa=1.0)
    return fx(est, lambda cv, X: [X.espiral_ator(i, tl + 3, 1.0) for i in range(3)])


def _close_espiral(P, idx, nome):
    def f(tl, d):
        est = P01(tl + 0.5 * idx, d)
        pos = CEN_K["HJD"[idx]]
        est["cam"] = cam(placa("CEN_a"), (pos[0], pos[1], 1.3), tl, d, 2.4, 2.7)
        est["rotulo_ator_i"] = (idx, nome, (tl - 0.05) / 0.25)
        return est
    return f


P01h = _close_espiral(HE, 0, "HEITOR"); P01j = _close_espiral(JU, 1, "JUBILEU"); P01d = _close_espiral(DA, 2, "DAVI")


def P02(tl, d):   # "Em segundos, os três foram arremessados contra o chão!": caem com impacto (vista alta)
    Pc = placa("CEN_alto"); te = wl("P02", "arremessados")
    sts = []
    for i, (P, k, dr) in enumerate(((HE, "H", -1), (JU, "J", 1), (DA, "D", 1))):
        ini = V(CEN_K[k]) + [0, 0, 0.35]
        sts.append(arremesso(P, Pc, ini, CHAO_K[k], te + 0.05 * i, 0.45, tl, giro_fim=-90 * dr, altura=0.6, direcao=dr))
    est = dict(placa="CEN_alto", cam=cam(Pc, (0.0, 8.0, 0.0), tl, d, 1.25, 1.45, curva=saida), atores=sts, hora="escuro",
               tremida=(te + 0.45, te + 1.0), tremida_forca=1.6, impacto=(te + 0.45, tl))
    for k in "HJD":
        fx(est, lambda cv, X, k=k: X.poeira_mundo(CHAO_K[k], tl, max(0.0, 1 - (tl - te - 0.45) / 1.0) if tl > te + 0.45 else 0.0))
    return est


def P03(tl, d):   # "Heitor tentou lançar uma descarga elétrica, mas nada aconteceu.": a mão estende; só fumacinha
    Pc = placa("CEN_b"); pos = (-0.9, 11.0, 0.0); tn = wl("P03", "nada")
    trj = tr(HE, Pc, pos, "tres_quartos", 1, "bravo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(HE, v, t, braco_d=-90 * suave(tl_ / 0.4), antebraco_d=-10, mao_vista_d="palma", dedos_d=HE.G.mao("aberta"),
                                                             raiz=[0.0, 0.25 * (1 - suave(tl_ / 0.5))], tronco=10), ease=0.2)
    trj.faz(tipo="funcao", t0=tn + 0.2, fn=lambda v, t, tl_: pose(HE, v, t, braco_d=-40, antebraco_d=-110, mao_vista_d="palma", cabeca=10), ease=0.35)
    trj.rosto(0.0, "bravo").rosto(tn, "surpresa", (0.6, 0.4)).rosto(tn + 0.7, "preocupacao", (0.6, 0.4))
    est = dict(placa="CEN_b", cam=cam(Pc, (pos[0], pos[1], 0.95), tl, d, 1.7, 2.1), atores=[ator(trj, tl)], hora="escuro")
    fx(est, lambda cv, X: X.arcos_mao(0, "d", 30, tl, max(0.0, 0.6 - abs(tl - tn + 0.5) / 0.4)))
    return fx(est, lambda cv, X: X.falha_mao(0, "d", tl, 1.0 if tl > tn - 0.1 else 0.0))


def P04(tl, d):   # "Jubileu tentou levantar uma enorme rocha, mas a terra não respondeu.": força, a pedra treme e afunda
    Pc = placa("CEN_b"); pos = (-0.4, 11.6, 0.0); tn = wl("P04", "respondeu")
    trj = tr(JU, Pc, pos, "frente", 1, "bravo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(JU, v, t, braco_d=40 + 100 * suave(tl_ / 0.8), antebraco_d=30, braco_e=-40 - 100 * suave(tl_ / 0.8), antebraco_e=-30,
                                                             dedos_d=JU.G.mao("punho"), dedos_e=JU.G.mao("punho"), raiz=[0.0, 0.12], tremer=1.0), ease=0.2)
    trj.faz(tipo="funcao", t0=tn, fn=lambda v, t, tl_: pose(JU, v, t, braco_d=15, braco_e=-15, cabeca=12, tronco=6), ease=0.4)
    trj.rosto(0.0, "bravo").rosto(tn - 0.2, "surpresa").rosto(tn + 0.5, "triste")
    est = dict(placa="CEN_b", cam=cam(Pc, (pos[0], pos[1], 0.7), tl, d, 1.6, 1.9), atores=[ator(trj, tl)], hora="escuro")

    def pedra(cv, X):
        k = 0.25 * suave(tl / 0.9) * (1 - suave((tl - tn) / 0.4)); b = X.tela((pos[0] + 0.9, pos[1] - 0.4, 0.0))
        top = X.tela((pos[0] + 0.9, pos[1] - 0.4, 0.15 + k))
        hp = b[1] - top[1]; X.pedra(b[0] + 3 * math.sin(tl * 40), b[1], hp * 2.4, hp, semente=77)
    return chao(est, pedra)


def P05(tl, d):   # "E Davi tentou voar, mas perdeu completamente seus poderes!": pula, cai sentado
    Pc = placa("CEN_b"); pos = (0.1, 10.8, 0.0); tp = wl("P05", "perdeu")
    trj = tr(DA, Pc, pos, "frente", 1, "bravo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: voo("impulso", v, t), ease=0.2)
    trj.faz(tipo="pulo", t0=0.35, dur=0.55, altura=0.45, bracos=20)
    trj.faz(tipo="funcao", t0=0.95, fn=lambda v, t, tl_: dict(PO.sentado(DA, v), braco_d=40, antebraco_d=20, braco_e=-40, antebraco_e=-20), ease=0.12)
    trj.rosto(0.0, "bravo").rosto(0.8, "surpresa").rosto(tp, "triste")
    est = dict(placa="CEN_b", cam=cam(Pc, (pos[0], pos[1], 0.9), tl, d, 1.5, 1.75), atores=[ator(trj, tl)], hora="escuro", tremida=(0.95, 1.2))
    return fx(est, lambda cv, X: X.poeira_mundo(pos, tl, max(0.0, 1 - (tl - 0.95) / 0.8) if tl > 0.95 else 0.0))


# ======================================================================= 2. o vilão e o segredo
def V06(tl, d):   # "O homem da armadura começou a liberar uma energia roxa cada vez mais intensa."
    Pc = placa("CEN_b"); k = suave(tl / d)
    trj = _vil(Pc, tl, "ameaca", fn=lambda v, t, tl_: pose(VI, v, t, braco_d=35 + 20 * suave(tl_ / 1.5), antebraco_d=40, braco_e=-35 - 20 * suave(tl_ / 1.5), antebraco_e=-40,
                                                            dedos_d=VI.G.mao("aberta"), dedos_e=VI.G.mao("aberta")))
    est = dict(placa="CEN_b", cam=cam(Pc, (CEN_V[0], CEN_V[1], 1.4), tl, d, 1.35, 1.85, curva=suave), atores=[ator(trj, tl)], hora="escuro",
               brilho_armadura=1.0 + 2.0 * k, luz_roxa=0.4 + 0.8 * k, tremida=(d * 0.6, d), tremida_forca=0.4 * k)
    return fx(est, lambda cv, X: (X.aura_ator(0, tl, 0.4 + 0.8 * k), X.orbe_mao(0, "d", 30 + 30 * k, tl, k), X.orbe_mao(0, "e", 30 + 30 * k, tl + 0.3, k)))


def V07(tl, d):   # "Ele revelou que havia criado os poderes dos três": fala andando entre eles
    Pc = placa("CEN_alto"); ini = V(CEN_V); fim = V([0.1, 11.0, 0.0]); L = float(np.linalg.norm(fim - ini))
    trj = tr(VI, Pc, ini, "frente", 1, "sorriso_mau")
    trj.faz(tipo="andar", t0=0.0, dur=min(d, L / AE.vel(VI, "caminhada")), vista="frente", eixo_vet=(fim - ini) / L, sentido=1)
    kids = [caido(P, Pc, CHAO_K[k], tl, giro=-90 * dr, rosto="medo", levanta=0.2, vista="frente") for P, k, dr in ((HE, "H", -1), (JU, "J", 1), (DA, "D", 1))]
    return dict(placa="CEN_alto", cam=cam(Pc, lambda s: trj.estado(s)["pos"] + [0, 0, 1.0], tl, d, 1.35, 1.6, atraso=0.3), atores=[ator(trj, tl)] + kids, hora="escuro",
                brilho_armadura=1.5)


def V07b(tl, d):  # "como parte de um experimento": o holograma
    cab = [lambda cv, x, y, tam, P=P: P.H.desenhar(cv, x, y + tam * 3.0, tam * 4.0, vista="frente", rosto="surpresa") for P in (HE, JU, DA)]
    return dict(insert=lambda t: G6.insert_experimento(t, tl / (d * 0.7), cab))


def V08(tl, d):   # "Mas existia um segredo que eles ainda não conheciam...": os três se olham; câmera lenta aproximando
    Pc = placa("CEN_a")
    kids = _kids(Pc, tl, posd=CHAO_K, rostos=("preocupacao", "pensativo", "preocupacao"), vista="tres_quartos", direcoes=(1, -1, -1))
    for x, o in zip(kids, ((0.8, 0.0), (-0.8, 0.0), (-0.6, 0.0))):
        x.rosto(0.0, x.rostos[0][1], o)
    return dict(placa="CEN_a", cam=cam(Pc, (0.1, 6.9, 1.0), tl, d, 1.5, 1.95, curva=suave), atores=[ator(x, tl) for x in kids], hora="escuro", luz_roxa=0.4)


def V09(tl, d):   # "Os poderes estavam conectados!": as três esferas ligadas
    return dict(insert=lambda t: G6.insert_conexao(t, tl / d))


def V10(tl, d):   # "E quanto mais os três permanecessem juntos, mais fortes ficariam.": se aproximam; as mãos acendem
    Pc = placa("CEN_a"); k = suave(tl / d)
    posd = {kk: tuple(lerp(V(CHAO_K[kk]), V([0.0, 6.9, 0.0]) + V([{"H": -0.8, "J": 0.8, "D": 0.0}[kk], 0, 0]), 0.6 * k)) for kk in "HJD"}
    kids = _kids(Pc, tl, posd=posd, rostos=("bravo", "bravo", "bravo"), vista="frente", fns={
        "H": lambda v, t, tl_: pose(HE, v, t, braco_e=-60, antebraco_e=-60, dedos_e=HE.G.mao("punho")),
        "J": lambda v, t, tl_: pose(JU, v, t, braco_d=60, antebraco_d=60, dedos_d=JU.G.mao("punho")),
        "D": lambda v, t, tl_: pose(DA, v, t, braco_d=50, antebraco_d=40, braco_e=-50, antebraco_e=-40, dedos_d=DA.G.mao("punho"), dedos_e=DA.G.mao("punho"))})
    est = dict(placa="CEN_a", cam=cam(Pc, (0.0, 6.9, 0.95), tl, d, 1.3, 1.65), atores=[ator(x, tl) for x in kids], hora="escuro")
    return fx(est, lambda cv, X: (X.arcos_mao(0, "e", 24, tl, k), X.aura_ator(1, tl, 0.6 * k, 0xFFC08A4A), X.aura_ator(2, tl, 0.6 * k, 0xFFF4F7FF)))


# ======================================================================= 3. o contra-ataque
def K11(tl, d):   # "Heitor, determinado a não desistir, começou a liberar pequenas faíscas pelas mãos."
    Pc = placa("CEN_b"); pos = (-0.9, 11.0, 0.0); k = suave(tl / d)
    trj = tr(HE, Pc, pos, "frente", 1, "bravo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(HE, v, t, braco_d=-55, antebraco_d=-85, braco_e=55, antebraco_e=85, mao_vista_d="palma", mao_vista_e="palma",
                                                             dedos_d=HE.G.mao("aberta"), dedos_e=HE.G.mao("aberta"), raiz=[0.0, 0.1 * k]), ease=0.3)
    trj.rosto(0.0, "triste").rosto(0.6, "bravo")
    est = dict(placa="CEN_b", cam=cam(Pc, (pos[0], pos[1], 1.05), tl, d, 1.8, 2.4, curva=suave), atores=[ator(trj, tl)], hora="escuro", luz_raio=0.5 * k)
    return fx(est, lambda cv, X: (X.arcos_mao(0, "d", 18 + 28 * k, tl, 0.3 + 0.7 * k, n=2 + int(4 * k)), X.arcos_mao(0, "e", 18 + 28 * k, tl + 0.4, 0.3 + 0.7 * k, n=2 + int(4 * k))))


def K12(tl, d):   # "Jubileu percebeu e colocou as mãos no chão,": ajoelha, mãos no asfalto
    Pc = placa("CEN_b"); pos = (-0.3, 11.4, 0.0); tc = wl("K12", "colocou")
    trj = tr(JU, Pc, pos, "frente", 1, "pensativo")
    trj.faz(tipo="funcao", t0=tc, fn=lambda v, t, tl_: pose(JU, v, t, braco_d=-20, antebraco_d=-30, braco_e=20, antebraco_e=30, raiz=[0.0, 0.55 * suave(tl_ / 0.4)],
                                                            coxa_d=20, canela_d=-40, coxa_e=-20, canela_e=40, tronco=0, cabeca=-8), ease=0.15)
    trj.rosto(0.0, "pensativo", (-0.6, 0.0)).rosto(tc, "bravo", (0.0, 0.8))
    est = dict(placa="CEN_b", cam=cam(Pc, (pos[0], pos[1], 0.6), tl, d, 1.7, 2.0), atores=[ator(trj, tl)], hora="escuro", tremida=(tc + 0.4, d), tremida_forca=0.5)
    return chao(est, lambda cv, X: X.rachaduras((pos[0], pos[1] + 0.3, 0.0), 1.2, suave((tl - tc - 0.3) / 0.5), 21))


def K13(tl, d):   # "fazendo uma enorme rachadura surgir debaixo dos pés do vilão.": a rachadura corre até ele; ele tropeça
    Pc = placa("CEN_alto"); te = wl("K13", "rachadura")
    vil = _vil(Pc, tl, "convencido")
    vil.faz(tipo="tropeco", t0=te + 0.4, dur=0.9, lado=-1) if hasattr(AE.Trajeto, "x") else None
    vil.faz(tipo="funcao", t0=te + 0.4, fn=lambda v, t, tl_: pose(VI, v, t, braco_d=70 + 50 * math.sin(tl_ * 9), antebraco_d=20, braco_e=-70 - 50 * math.sin(tl_ * 8),
                                                                  antebraco_e=-20, tronco=12 * math.sin(tl_ * 6), raiz=[0.05 * math.sin(tl_ * 7), 0.08]), ease=0.1)
    vil.rosto(0.0, "convencido").rosto(te + 0.45, "surpresa")
    ju = tr(JU, Pc, (-0.3, 11.4, 0.0), "costas", 1, None)
    ju.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(JU, v, t, raiz=[0.0, 0.55], coxa_d=20, canela_d=-40, coxa_e=-20, canela_e=40, braco_d=20, braco_e=-20), ease=0.05)
    est = dict(placa="CEN_alto", cam=cam(Pc, (0.0, 13.2, 0.3), tl, d, 1.45, 1.7), atores=[ator(vil, tl), ator(ju, tl)], hora="escuro", tremida=(te + 0.3, d), tremida_forca=0.7)
    k = suave((tl - te + 0.2) / 0.7)
    chao(est, lambda cv, X: X.rachadura_linha((-0.3, 11.8, 0.0), CEN_V, k, 31))
    return chao(est, lambda cv, X: X.rachaduras(CEN_V, 1.4, suave((tl - te - 0.3) / 0.4), 33))


def K14(tl, d):   # "Davi aproveitou a distração, recuperou sua capacidade de voar": decola; anel de vento
    Pc = placa("CEN_b"); pos = (0.1, 10.6, 0.0); tv = wl("K14", "voar")
    trj = tr(DA, Pc, pos, "frente", 1, "bravo")
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: voo("impulso", v, t) if tl_ > tv - 0.4 else AE.parado(DA, v, t), ease=0.2)
    trj.rosto(0.0, "pensativo").rosto(tv - 0.5, "bravo")
    h = max(0.0, tl - (tv - 0.3)) ** 1.5 * 2.2
    st = ator(trj, tl); st["pos"] = st["pos"] + [0, 0, h]
    est = dict(placa="CEN_b", cam=cam(Pc, lambda s: V(pos) + [0, 0, 1.0 + 0.7 * max(0.0, s - (tv - 0.3)) ** 1.5 * 2.2], tl, d, 1.5, 1.3, yf=0.42, atraso=0.15), atores=[st], hora="escuro")
    chao(est, lambda cv, X: X.anel(pos, 1.1, (tl - tv + 0.3) / 0.7))
    return fx(est, lambda cv, X: X.vento_ator(0, tl, (0, 1), min(1.0, h)))


def K15(tl, d):   # "e atacou por cima!": mergulha e acerta o vilão (quadro de impacto)
    Pc = placa("CEN_alto"); ti = min(d - 0.3, 0.9)
    ini = V([-3.5, 11.0, 6.0]); alvo = V([CEN_V[0] - 0.3, CEN_V[1], 1.4]); k = suave(min(1.0, tl / ti))
    posd = lerp(ini, alvo, k)
    dv = tr(DA, Pc, posd, "perfil", 1, "bravo")
    dv.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: voo("cruzeiro", v, t), ease=0.01)
    sd = ator(dv, tl); sd["incl"] = 40 + 30 * k
    if tl > ti:
        sd["pos"] = alvo + [-0.6 * suave((tl - ti) / 0.4), 0, 0.4 * math.sin(math.pi * min(1, (tl - ti) / 0.4))]
    vil = _vil(Pc, tl, "convencido")
    vil.rosto(0.0, "convencido", (-0.8, -0.6)).rosto(ti, "medo")
    sv = ator(vil, tl)
    if tl > ti:
        sv["pos"] = V(CEN_V) + [0.0, 0.5 * saida((tl - ti) / 0.5), 0.0]
    est = dict(placa="CEN_alto", cam=cam(Pc, (CEN_V[0] - 0.4, CEN_V[1], 1.4), tl, d, 1.5, 1.8, curva=saida), atores=[sv, sd], hora="escuro",
               tremida=(ti, ti + 0.5), tremida_forca=1.4, impacto=(ti, tl))
    return fx(est, lambda cv, X: X.vento_ator(1, tl, (-0.7, -0.7), 1.0 if tl < ti else 0.0))


def K16(tl, d):   # "Pela primeira vez, o homem da armadura foi obrigado a recuar.": cambaleia para trás
    Pc = placa("CEN_b"); ini = V(CEN_V) + [0, 0.5, 0]
    trj = tr(VI, Pc, ini, "frente", 1, "bravo")
    trj.faz(tipo="andar", t0=0.0, dur=min(d, 1.4), vista="frente", eixo="fundo", sentido=1, para_tras=False)
    trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(VI, v, t, braco_d=-60, antebraco_d=-90, mao_vista_d="palma", braco_e=40, antebraco_e=30, tronco=-8), ease=0.3)
    trj.rosto(0.0, "surpresa").rosto(0.8, "bravo")
    est = dict(placa="CEN_b", cam=cam(Pc, lambda s: trj.estado(s)["pos"] + [0, 0, 1.6], tl, d, 1.55, 1.8, atraso=0.3), atores=[ator(trj, tl)], hora="escuro",
               brilho_armadura=0.8)
    return fx(est, lambda cv, X: X.faiscas_ator(0, tl, 1.0))


def K17(tl, d):   # "Mas a vitória durou pouco.": comemoram... e a luz roxa sobe atrás deles
    Pc = placa("CEN_a")
    posd = {kk: tuple(V(CHAO_K[kk]) + [0, 0.5, 0]) for kk in "HJD"}
    kids = _kids(Pc, tl, posd=posd, rostos=("alegria", "alegria", "alegria"), vista="frente")
    for i, x in enumerate(kids):
        x.faz(tipo="pulo", t0=0.05 + 0.08 * i, dur=0.45, altura=0.3, punhos=True)
        x.rosto(0.0, "alegria").rosto(d * 0.65, "surpresa", (0.0, -0.4))
    k = suave((tl - d * 0.55) / (d * 0.4))
    return dict(placa="CEN_a", cam=cam(Pc, (0.0, 7.4, 1.0), tl, d, 1.45, 1.7), atores=[ator(x, tl) for x in kids], hora="escuro", luz_roxa=0.3 + 1.0 * k)


def K18(tl, d):   # "Ele levantou os braços e liberou uma gigantesca explosão de energia roxa": braços para o alto
    Pc = placa("CEN_b"); te = wl("K18", "explosão")
    trj = _vil(Pc, tl, "ameaca", fn=lambda v, t, tl_: pose(VI, v, t, braco_d=40 + 125 * suave((tl_ - 0.1) / 0.5), antebraco_d=20, braco_e=-40 - 125 * suave((tl_ - 0.1) / 0.5),
                                                            antebraco_e=-20, dedos_d=VI.G.mao("punho"), dedos_e=VI.G.mao("punho")))
    trj.rosto(0.0, "bravo").rosto(0.6, "ameaca", None, {"abertura": 0.8})
    est = dict(placa="CEN_b", cam=cam(Pc, (CEN_V[0], CEN_V[1] + 0.5, 1.8), tl, d, 1.4, 1.25, curva=saida), atores=[ator(trj, tl)], hora="escuro",
               brilho_armadura=3.0, luz_roxa=1.2, tremida=(te, d), tremida_forca=1.5)
    return fx(est, lambda cv, X: (X.orbe_mao(0, "d", 60, tl, suave(tl / 0.6)), X.orbe_mao(0, "e", 60, tl + 0.2, suave(tl / 0.6)),
                                  X.onda_ator(0, (tl - te) / 0.9)))


def K19(tl, d):   # "lançando os três amigos para longe.": voam para trás e caem (vista alta)
    Pc = placa("CEN_alto")
    sts = []
    for i, (P, k, dr) in enumerate(((HE, "H", -1), (JU, "J", 1), (DA, "D", 1))):
        ini = V(CHAO_K[k]) + [0, 0.5, 0]
        sts.append(arremesso(P, Pc, ini, LONGE_K[k], 0.0 + 0.06 * i, 0.7, tl, giro_fim=-90 * dr, altura=1.4, direcao=dr))
    est = dict(placa="CEN_alto", cam=cam(Pc, (0.0, 6.0, 0.0), tl, d, 1.15, 1.0, curva=saida), atores=sts, hora="escuro", luz_roxa=max(0.0, 1.0 - tl),
               tremida=(0.7, 1.2), tremida_forca=1.4, impacto=(0.0, tl))
    fx(est, lambda cv, X: G6.onda_roxa(cv, *X.tela((CEN_V[0], CEN_V[1], 1.2)), 140, 0.4 + tl / 1.2))
    for k in "HJD":
        fx(est, lambda cv, X, k=k: X.poeira_mundo(LONGE_K[k], tl, max(0.0, 1 - (tl - 0.75) / 1.0) if tl > 0.75 else 0.0))
    return est


# ======================================================================= 4. o plano e o portal
def L20(tl, d):   # "Foi então que revelou seu verdadeiro plano.": anda até eles, imponente (câmera baixa)
    Pc = placa("CEN_a"); ini = V([0.3, 12.0, 0.0]); fim = V([0.3, 9.6, 0.0])
    trj = tr(VI, Pc, ini, "frente", 1, "sorriso_mau")
    trj.faz(tipo="andar", t0=0.0, dur=min(d, 2.4 / AE.vel(VI, "caminhada")), vista="frente", eixo_vet=(fim - ini) / 2.4, sentido=1)
    kids = [caido(P, Pc, LONGE_K[k], tl, giro=-90 * dr, rosto="medo", levanta=None, vista="perfil", direcao=dr) for P, k, dr in ((HE, "H", -1), (JU, "J", 1), (DA, "D", 1))]
    return dict(placa="CEN_a", cam=cam(Pc, lambda s: trj.estado(s)["pos"] + [0, 0, 1.5], tl, d, 1.25, 1.5, atraso=0.4), atores=[ator(trj, tl)] + kids, hora="escuro",
                brilho_armadura=1.5)


def L21(tl, d):   # "Ele precisava dos poderes de Heitor, Jubileu e Davi para abrir um portal": suga a energia dos três
    Pc = placa("CEN_alto"); k = suave(tl / d)
    vil = _vil(Pc, tl, "ameaca", pos=(0.3, 9.6, 0.0), fn=lambda v, t, tl_: pose(VI, v, t, braco_d=-150, antebraco_d=-10, mao_vista_d="palma", dedos_d=VI.G.mao("aberta")))
    kids = [caido(P, Pc, LONGE_K[kk], tl, giro=-90 * dr, rosto="medo", vista="perfil", direcao=dr) for P, kk, dr in ((HE, "H", -1), (JU, "J", 1), (DA, "D", 1))]
    est = dict(placa="CEN_alto", cam=cam(Pc, (0.2, 7.0, 0.5), tl, d, 1.2, 1.4), atores=[ator(vil, tl)] + kids, hora="escuro", brilho_armadura=2.0)
    return fx(est, lambda cv, X: X.drenar(0, [1, 2, 3], tl, k))


def L22(tl, d):   # "e libertar uma criatura que estava presa há milhares de anos.": o insert da criatura presa
    return dict(insert=lambda t: G6.insert_prisao(t, tl / d))


def L23(tl, d):   # "De repente, o céu começou a escurecer.": câmera baixa olhando o céu, que fica preto
    Pc = placa("CEN_ceu"); k = suave(tl / (d * 0.8))
    return dict(placa="CEN_ceu", cam=cam(Pc, (0.6, 40.0, 24.0), tl, d, 1.0, 1.2, yf=0.35), atores=[], hora="escuro", ceu_escuro=k, cena_anima=True,
                relampago=(tl * 1.7) % 1.0)


def L24(tl, d):   # "Uma enorme rachadura roxa surgiu entre as nuvens,": a fenda abre
    Pc = placa("CEN_ceu"); k = saida(tl / (d * 0.7))
    est = dict(placa="CEN_ceu", cam=cam(Pc, (0.6, 40.0, 24.0), tl, d, 1.2, 1.45, yf=0.35), atores=[], hora="escuro", ceu_escuro=1.0, cena_anima=True,
               tremida=(0.0, 0.6), tremida_forca=0.6)
    return fx(est, lambda cv, X: X.portal(k, tl))


def L24b(tl, d):  # "iluminando toda a cidade.": a cidade inteira tingida de roxo
    Pc = placa("CEN_longe")
    est = dict(placa="CEN_longe", cam=cam(Pc, (2.0, 70.0, 16.0), tl, d, 1.0, 1.2, curva=suave), atores=[], hora="escuro", cena_anima=True, ceu_escuro=1.0,
               luz_roxa=1.4)
    return fx(est, lambda cv, X: X.portal_mundo((2.0, 85.0, 60.0), 0.8, tl, escala=0.7))


def L25(tl, d):   # "E uma sombra gigantesca começou a aparecer do outro lado do portal.": a silhueta surge na fenda
    Pc = placa("CEN_ceu"); k = suave(tl / (d * 0.8))
    est = dict(placa="CEN_ceu", cam=cam(Pc, (0.6, 40.0, 26.0), tl, d, 1.5, 2.0, yf=0.35, curva=suave), atores=[], hora="escuro", ceu_escuro=1.0, cena_anima=True)
    return fx(est, lambda cv, X: X.portal(1.0, tl, sombra=k))


def L26(tl, d):   # "O vilão parecia finalmente ter conseguido o que queria.": braços abertos, rindo, contra a luz do portal
    Pc = placa("CEN_b")
    trj = _vil(Pc, tl, "ameaca", fn=lambda v, t, tl_: pose(VI, v, t, braco_d=110, antebraco_d=10, braco_e=-110, antebraco_e=-10, dedos_d=VI.G.mao("aberta"),
                                                            dedos_e=VI.G.mao("aberta"), cabeca=-10 + 4 * math.sin(tl_ * 10), raiz=[0.0, 0.03 * abs(math.sin(tl_ * 10))]), pos=(0.3, 12.5, 0.0))
    trj.rosto(0.0, "ameaca", None, {"abertura": 0.9})
    est = dict(placa="CEN_b", cam=cam(Pc, (0.3, 12.5, 1.6), tl, d, 1.35, 1.6, curva=suave), atores=[ator(trj, tl)], hora="escuro", brilho_armadura=2.0, luz_roxa=0.8,
               ceu_escuro=1.0, rolo=4.0)
    return fx(est, lambda cv, X: X.portal_mundo(PORTAL_T, 1.0, tl, sombra=1.0, escala=0.6))


def L27(tl, d):   # "Mas algo deu terrivelmente errado.": crash-zoom: os olhos vermelhos acendem na fenda
    Pc = placa("CEN_ceu"); k = saida(tl / 0.35)
    est = dict(placa="CEN_ceu", cam=cam(Pc, (0.6, 40.0, 25.0), tl, d, 1.6, 2.6, yf=0.35, curva=saida), atores=[], hora="escuro", ceu_escuro=1.0, cena_anima=True,
               tremida=(0.3, 0.8), tremida_forca=0.8)
    return fx(est, lambda cv, X: X.portal(1.0, tl, sombra=1.0, olhos=suave((tl - 0.3) / 0.3)))


# ======================================================================= 5. a mão gigante
def G28(tl, d):   # "Uma mão gigantesca atravessou o portal e agarrou o próprio homem da armadura!"
    Pc = placa("CEN_b"); ta = wl("G28", "agarrou")
    trj = _vil(Pc, tl, "ameaca", pos=(0.3, 12.5, 0.0), fn=lambda v, t, tl_: pose(VI, v, t, braco_d=110, antebraco_d=10, braco_e=-110, antebraco_e=-10))
    trj.rosto(0.0, "ameaca").rosto(ta - 0.4, "surpresa", (0.0, -1.0)).rosto(ta, "medo", (0.0, -1.0))
    sv = ator(trj, tl)
    if tl > ta:
        sv["pos"] = sv["pos"] + [0, 0, 0.5 * suave((tl - ta) / 0.6)]
    est = dict(placa="CEN_b", cam=cam(Pc, (0.3, 12.5, 2.0), tl, d, 1.2, 1.45, curva=saida), atores=[sv], hora="escuro", ceu_escuro=1.0, luz_roxa=0.8,
               tremida=(ta, ta + 0.6), tremida_forca=1.3, impacto=(ta, tl))
    k = saida(tl / max(0.1, ta))
    return fx(est, lambda cv, X: X.mao_sobre(0, k, suave((tl - ta + 0.15) / 0.3), tl))


def G29(tl, d):   # "Sua armadura começou a rachar": close, rachaduras brilhando, o núcleo falhando
    Pc = placa("CEN_b"); k = suave(tl / d)
    trj = _vil(Pc, tl, "medo", pos=(0.3, 12.5, 0.0), fn=lambda v, t, tl_: pose(VI, v, t, braco_d=80 + 30 * math.sin(tl_ * 11), antebraco_d=40, braco_e=-80 - 30 * math.sin(tl_ * 10),
                                                                                antebraco_e=-40, tremer=1.0))
    sv = ator(trj, tl); sv["pos"] = sv["pos"] + [0, 0, 0.5 + 0.3 * k]
    est = dict(placa="CEN_b", cam=cam(Pc, (0.3, 12.5, 2.4), tl, d, 1.7, 2.0), atores=[sv], hora="escuro", ceu_escuro=1.0, luz_roxa=0.6,
               brilho_armadura=1.0 - 0.8 * k + 0.6 * (int(tl * 12) % 2), tremida=(0.0, d), tremida_forca=0.5)
    return fx(est, lambda cv, X: (X.mao_sobre(0, 1.0, 1.0, tl), X.rachar(0, k)))


def G29b(tl, d):  # "enquanto ele era arrastado para dentro da abertura.": puxado para o céu, some na fenda
    Pc = placa("CEN_ceu"); k = suave(tl / (d * 0.85))
    est = dict(placa="CEN_ceu", cam=cam(Pc, (0.6, 40.0, 22.0), tl, d, 1.1, 1.35, yf=0.35), atores=[], hora="escuro", ceu_escuro=1.0, cena_anima=True)
    return fx(est, lambda cv, X: X.arrastado(k, tl))


# ======================================================================= 6. a criatura e a luz vermelha
def Z30(tl, d):   # "Heitor, Jubileu e Davi ficaram completamente paralisados diante daquela criatura."
    Pc = placa("CEN_a")
    posd = {kk: tuple(V(LONGE_K[kk]) + [0, 2.0, 0]) for kk in "HJD"}
    kids = _kids(Pc, tl, posd=posd, rostos=("medo", "medo", "medo"), vista="frente")
    for x in kids:
        x.rosto(0.0, "medo", (0.0, -1.0))
    est = dict(placa="CEN_a", cam=cam(Pc, (0.0, 6.0, 1.0), tl, d, 1.35, 1.75, curva=suave), atores=[ator(x, tl) for x in kids], hora="escuro", luz_roxa=0.7)
    return est


def Z30x(idx, nome):
    def f(tl, d):
        est = Z30(tl + 0.3 * idx, d); k = "HJD"[idx]; p = V(LONGE_K[k]) + [0, 2.0, 0]
        est["cam"] = cam(placa("CEN_a"), (p[0], p[1], 1.25), tl, d, 2.5, 2.8)
        return est
    return f


Z30h = Z30x(0, "HEITOR"); Z30j = Z30x(1, "JUBILEU"); Z30d = Z30x(2, "DAVI")


def Z31(tl, d):   # "Então, ela olhou diretamente para os três": os olhos descem o olhar (crash zoom)
    Pc = placa("CEN_ceu")
    est = dict(placa="CEN_ceu", cam=cam(Pc, (0.6, 40.0, 25.0), tl, d, 2.2, 2.9, yf=0.38, curva=saida), atores=[], hora="escuro", ceu_escuro=1.0, cena_anima=True)
    return fx(est, lambda cv, X: X.portal(1.0, tl, sombra=1.0, olhos=1.0, olhar_baixo=suave(tl / 0.6)))


def Z31b(tl, d):  # "e revelou que estava procurando por eles há muito tempo.": os três de costas, o portal enorme no alto
    Pc = placa("CEN_a")
    posd = {kk: tuple(V(LONGE_K[kk]) + [0, 2.0, 0]) for kk in "HJD"}
    kids = _kids(Pc, tl, posd=posd, rostos=(None, None, None), vista="costas")
    est = dict(placa="CEN_a", cam=cam(Pc, (0.0, 12.0, 4.0), tl, d, 1.0, 1.2, yf=0.5, curva=suave), atores=[ator(x, tl) for x in kids], hora="escuro", luz_roxa=0.8,
               ceu_escuro=1.0)
    return fx(est, lambda cv, X: X.portal_mundo(PORTAL_T, 1.0, tl, sombra=1.0, olhos=1.0, escala=0.9))


def _luz(idx, rosto_seq, olhar_peito=True):
    def f(tl, d):
        Pc = placa("CEN_a"); k = "HJD"[idx]; P = (HE, JU, DA)[idx]; p = V(LONGE_K[k]) + [0, 2.0, 0]
        trj = tr(P, Pc, p, "frente", 1, rosto_seq[0][1])
        trj.faz(tipo="funcao", t0=0.0, fn=lambda v, t, tl_: pose(P, v, t, braco_d=-60 * suave(tl_ / 0.6), antebraco_d=-70 * suave(tl_ / 0.6), mao_vista_d="palma",
                                                                 cabeca=14 * suave(tl_ / 0.5)), ease=0.3)
        for t0, r, o in rosto_seq:
            trj.rosto(t0, r, o)
        kk = suave((tl - 0.15) / 0.8)
        est = dict(placa="CEN_a", cam=cam(Pc, (p[0], p[1], 0.95), tl, d, 2.3, 2.8, curva=suave), atores=[ator(trj, tl)], hora="escuro", luz_vermelha=0.5 * kk)
        return fx(est, lambda cv, X: peito(X, 0, 34, kk, tl))
    return f


Z32 = _luz(0, [(0.0, "surpresa", (0.0, 0.9)), (1.2, "medo", (0.0, 0.9))])          # "uma misteriosa luz vermelha começou a surgir no peito de Heitor"


def Z33(tl, d):   # "E o mais assustador...": Jubileu e Davi olham para o Heitor; a câmera gira devagar
    Pc = placa("CEN_a")
    posd = {kk: tuple(V(LONGE_K[kk]) + [0, 2.0, 0]) for kk in "HJD"}
    kids = _kids(Pc, tl, posd=posd, rostos=("medo", "surpresa", "surpresa"), vista="tres_quartos", direcoes=(1, -1, -1))
    kids[1].rosto(0.0, "surpresa", (-0.9, 0.2)); kids[2].rosto(0.0, "surpresa", (-0.9, 0.2))
    est = dict(placa="CEN_a", cam=cam(Pc, (0.0, 6.0, 1.0), tl, d, 1.6, 1.85, curva=suave), atores=[ator(x, tl) for x in kids], hora="escuro", rolo=-5 * suave(tl / d))
    return fx(est, lambda cv, X: peito(X, 0, 26, 1.0, tl))


Z34j = _luz(1, [(0.0, "surpresa", (0.0, 0.9)), (0.9, "medo", (0.0, 0.9))])
Z34d = _luz(2, [(0.0, "surpresa", (0.0, 0.9)), (0.9, "medo", (0.0, 0.9))])


def Z35(tl, d):   # "Parece que os três amigos tinham um segredo muito maior do que imaginavam.": recuo, o portal no alto
    Pc = placa("CEN_a")
    posd = {kk: tuple(V(LONGE_K[kk]) + [0, 2.0, 0]) for kk in "HJD"}
    kids = _kids(Pc, tl, posd=posd, rostos=("bravo", "bravo", "bravo"), vista="frente", fns={
        "H": lambda v, t, tl_: pose(HE, v, t, braco_e=-30, antebraco_e=-20), "J": lambda v, t, tl_: pose(JU, v, t, braco_d=30, antebraco_d=20, braco_e=-30, antebraco_e=-20),
        "D": lambda v, t, tl_: pose(DA, v, t, braco_d=30, antebraco_d=20)})
    for x in kids:
        x.rosto(0.0, "medo", (0.0, -0.6)).rosto(1.2, "bravo", (0.0, -0.8))
    est = dict(placa="CEN_a", cam=cam(Pc, (0.0, 6.0, 1.4), tl, d, 1.9, 1.15, curva=saida), atores=[ator(x, tl) for x in kids], hora="escuro", luz_vermelha=0.4,
               ceu_escuro=1.0)
    fx(est, lambda cv, X: X.portal_mundo(PORTAL_T, 1.0, tl, sombra=1.0, olhos=1.0, escala=0.9))
    return fx(est, lambda cv, X: [peito(X, i, 30, 1.0, tl + i * 0.2) for i in range(3)])


def Z36(tl, d):   # "CONTINUA NA PARTE 3! Segue o Modo Curioso…"
    def tres(cv, k):
        for i, P in enumerate((HE, JU, DA)):
            x = OW * (0.25 + 0.25 * i); y = OH * 0.66
            P.H.desenhar(cv, x, y, 420 if P is not DA else 440, vista="frente", rosto="bravo")
            G6.luz_peito(cv, x, y - 420 * (P.H.PROP["ombro"] - 0.45) / 4.0, 18, 1.0, tl + i)
    return dict(insert=lambda t: G6.cartela_continua(t, tl / 1.6, tres))
