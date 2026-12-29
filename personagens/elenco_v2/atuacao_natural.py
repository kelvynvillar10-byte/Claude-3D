#!/usr/bin/env python3
"""A4 — atuação natural (PROPOSTA, 02/12/2026), no lugar da tabela MOV do EP05/EP06.

Pedido do diretor: "que eles não fiquem mexendo loucamente, porque eles ficam tremendo sem parar; quero que eles se mexam
conforme as referências, de uma forma mais natural, sem movimentos equivocados, braços cruzando".

O que as referências mostram (docs/MANUAL_ANIMACAO.md, 2.1 e 2.4, medido/visto nos 13 MP4):
- POSE A POSE: o personagem troca de pose numa batida da fala e SEGURA a pose 1–2 s; quem se mexe nesse tempo é a câmera.
- Sempre vivo, mas de leve: respiração (~3 s) e quase nada de cabeça.
- Nas ações: antecipação → ação → passa um pouco do ponto → assenta.

Por isso a MOV (oscilação de 1,6 a 7 Hz somada à pose o plano inteiro) sai. Aqui cada plano de reação ganha no máximo
2 trocas de pose, presas às palavras da narração, com curva de ação de 0,42 s, e o resto é pose segurada.
Toda pose-alvo é conferida antes de entrar: cotovelo anatômico (regra do rig) e nenhum braço cruzando (mão passando do
meio do corpo para o outro lado, antebraços se cruzando ou mão tapando o rosto). Se falhar, o personagem fica na pose base.

Também traz as medidas do QA: tremor (trocas de sentido rápidas e repetidas) e braço cruzando, quadro a quadro.
"""
import copy, math

DUR_TROCA = 0.42          # s: antecipação + ação + assentamento
INTERVALO_MIN = 1.2       # s entre duas trocas de pose no mesmo plano (a pose fica segurada)
ANGULOS = ("braco_d", "antebraco_d", "mao_d", "braco_e", "antebraco_e", "mao_e", "tronco", "cabeca",
           "coxa_d", "canela_d", "coxa_e", "canela_e")


def suave(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def curva_acao(u):
    """0→1 com antecipação (−7 %), passa do ponto (+6 %) e assenta. u = tempo normalizado na troca."""
    if u <= 0:
        return 0.0
    if u >= 1:
        return 1.0
    if u < 0.2:
        return -0.07 * suave(u / 0.2)
    if u < 0.72:
        return -0.07 + 1.13 * suave((u - 0.2) / 0.52)
    return 1.06 - 0.06 * suave((u - 0.72) / 0.28)


def misturar(a, b, k):
    p = dict(a)
    for n in ANGULOS:
        if n in a or n in b:
            x0, x1 = a.get(n, 0.0), b.get(n, 0.0)
            p[n] = x0 + (x1 - x0) * k
    r0, r1 = a.get("raiz", [0.0, 0.0]), b.get("raiz", [0.0, 0.0])
    p["raiz"] = [r0[0] + (r1[0] - r0[0]) * k, r0[1] + (r1[1] - r0[1]) * k]
    if k >= 0.5:      # mão (dedos, vista da palma) troca no meio da ação
        for n in b:
            if n.startswith("dedos_") or n.startswith("mao_vista_"):
                p[n] = b[n]
    return p


# ------------------------------------------------------------------ verificações (pose e QA)
def _seg_cruza(a, b, c, d):
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def braco_cruzando(P, pose, vista, mao_no_rosto=False):
    """Lista de problemas: mão passando do meio do corpo para o outro lado (> 0,12 H), cotovelo atravessando o corpo,
    antebraços ou braços (ombro→cotovelo) se cruzando, mão tapando o rosto. De perfil os braços se sobrepõem naturalmente: não se mede."""
    if vista == "perfil":
        return []
    H, G = P.H, P.G
    M = H.esqueleto(pose, vista); cx = M["tronco"].mapXY(0, 0).x()
    cab = M["cabeca"].mapXY(0, -0.58); prob = []; seg = {}; sup = {}
    for l in "de":
        S = M[f"braco_{l}"].mapXY(0, 0); E = M[f"antebraco_{l}"].mapXY(0, 0)
        mx, my = G.encaixe_mundo(pose, vista, l)
        lado = 1 if S.x() >= cx else -1
        if (mx - cx) * lado < -0.12 and my > cab.y() - 0.3:    # mão erguida acima da cabeça não "cruza o corpo"
            prob.append(f"mão {l} cruza o corpo")
        if not mao_no_rosto and math.hypot(mx - cab.x(), my - (cab.y() + 0.1)) < 0.42:
            prob.append(f"mão {l} no rosto")
        if (E.x() - cx) * lado < MARGEM_COTOVELO and my > cab.y() - 0.3:
            prob.append(f"cotovelo {l} atravessa o corpo")
        seg[l] = ((E.x(), E.y()), (mx, my)); sup[l] = ((S.x(), S.y()), (E.x(), E.y()))
    if vista == "costas":
        prob += mao_nas_costas(P, pose)
    if _seg_cruza(*seg["d"], *seg["e"]):
        prob.append("antebraços cruzados")
    if _seg_cruza(*sup["d"], *sup["e"]) or _seg_cruza(*sup["d"], *seg["e"]) or _seg_cruza(*sup["e"], *seg["d"]):
        prob.append("braços cruzados")
    return prob


def _dang(a, b):
    return (a - b + 180.0) % 360.0 - 180.0


MARGEM_LADO = 0.16    # H: a mão fica pelo menos isso do meio do corpo, do próprio lado
MARGEM_COTOVELO = 0.10    # H: o cotovelo fica pelo menos isso do meio do corpo, do próprio lado
DIST_ROSTO = 0.75    # H: mão de gesto (alvo da atuação) pelo menos isso do centro do rosto (o QA reprova abaixo de 0,42)


def _faixa_tronco(P, pose, vista="costas"):
    """Centro, meia largura (ombro até o meio, + folga) e faixa vertical do tronco, em H do desenho."""
    M = P.H.esqueleto(pose, vista); cx = M["tronco"].mapXY(0, 0).x()
    om = [M[f"braco_{l}"].mapXY(0, 0) for l in "de"]
    meia = max(abs(o.x() - cx) for o in om) + FOLGA_COSTAS
    y0 = min(o.y() for o in om); y1 = y0 + 1.25 * P.H.OSS["braco"]
    return cx, meia, y0, y1


FOLGA_COSTAS = 0.06    # H: a mão de costas fica pelo menos isso para fora da linha do ombro


def mao_nas_costas(P, pose):
    """De COSTAS, a mão que deveria estar à frente do corpo (peito, barriga) é desenhada por cima das costas e parece dobrada
    para trás (pedido do diretor, 03/12/2026). Problema: mão dentro da faixa do tronco, entre o ombro e o quadril."""
    cx, meia, y0, y1 = _faixa_tronco(P, pose)
    out = []
    for l in "de":
        mx, my = P.G.encaixe_mundo(pose, "costas", l)
        if abs(mx - cx) < meia - 0.02 and y0 < my < y1:
            out.append(f"mão {l} nas costas")
            continue
        M = P.H.esqueleto(pose, "costas"); S = M[f"braco_{l}"].mapXY(0, 0); E = M[f"antebraco_{l}"].mapXY(0, 0)
        lado = 1 if S.x() >= cx else -1
        if (E.x() - cx) * lado < (S.x() - cx) * lado - COTOVELO_DENTRO and E.y() > S.y():
            out.append(f"cotovelo {l} para dentro nas costas")     # o antebraço desenhado por cima das costas
    return out


COTOVELO_DENTRO = 0.15   # H: de costas, cotovelo mais que isso para dentro da linha do ombro = braço dobrado nas costas


def _fora_das_costas(P, pose, alvo, lado):
    """Alvo de mão de costas levado para fora do tronco, do próprio lado (contínuo)."""
    cx, meia, y0, y1 = _faixa_tronco(P, pose)
    if y0 < alvo[1] < y1 and (alvo[0] - cx) * lado < meia:
        return (cx + lado * meia, alvo[1])
    return alvo


def locomocao(P, orig, t, vista="perfil", tipo="caminhada"):
    """Caminhada/corrida mais natural (pedido do diretor, 03/12/2026), sem mexer no rig aprovado:
    - perfil: o ciclo do rig (IK real, pé plantado, braço oposto à perna);
    - 3/4: o ciclo do rig (a versão com o perfil em escorço foi testada e reprovada: joelho dobrando de lado, braço
      cruzando o corpo). Para caminhada que se lê como passo de verdade, as cenas usam o PERFIL;
    - frente/costas: o ciclo do rig, mas o braço que vai à frente dobra o cotovelo para o meio do corpo e o que vai atrás
      fica solto (antes os dois balançavam juntos para o mesmo lado, como um pêndulo)."""
    if vista == "perfil":
        return orig(t, vista=vista, tipo=tipo)
    if vista == "tres_quartos":       # testado com o perfil em escorço (joelho dobrando de lado, braço cruzando): fica o do rig
        return orig(t, vista=vista, tipo=tipo)
    p, diag = orig(t, vista=vista, tipo=tipo)
    Pc = P.A.CAMINHADA if tipo == "caminhada" else P.A.CORRIDA
    c = math.cos(2 * math.pi * ((t / Pc["T"]) % 1.0))
    for s, sinal in (("d", 1), ("e", -1)):
        lado_tela = (1 if s == "d" else -1) * (1 if vista == "frente" else -1)
        frente = max(0.0, -c * sinal)                     # 0 → 1: o braço vai à frente
        p[f"braco_{s}"] = lado_tela * (3.0 + 3.0 * (c * sinal))      # balanço lateral pequeno, para FORA quando vai atrás
        p[f"antebraco_{s}"] = -lado_tela * 16.0 * frente               # cotovelo dobra para o meio do corpo quando vai à frente
    return p, diag


def corrigir_cruzamento(P, pose, vista):
    """Mão que chega perto do meio do corpo (ou passa dele) fica do próprio lado, na mesma altura, a MARGEM_LADO do
    centro (a intenção do gesto fica: mão no peito, mão à frente), com a IK do rig e o cotovelo anatômico.
    O limite é CONTÍNUO (não liga e desliga num limiar), para não criar tremor quadro a quadro."""
    if vista == "perfil":
        return pose
    H, G = P.H, P.G
    p = None; M = H.esqueleto(pose, vista); cx = M["tronco"].mapXY(0, 0).x(); cab = M["cabeca"].mapXY(0, -0.58)
    for l in "de":
        S = M[f"braco_{l}"].mapXY(0, 0); lado = 1 if S.x() >= cx else -1
        mx, my = G.encaixe_mundo(pose if p is None else p, vista, l)
        if vista != "perfil":
            rx, ry = _longe_do_rosto(P, pose, vista, (mx, my))
            if ry > my + 1e-3:     # mão no rosto: desce do próprio lado, com o cotovelo mais próximo do original (sem salto)
                q = _ik_continuo(P, pose if p is None else p, vista, l, (rx, ry), pose)
                if q is not None:
                    p = q; mx, my = G.encaixe_mundo(p, vista, l)
        if vista == "costas":       # de costas a mão à frente do corpo aparece por cima das costas: leva para fora do tronco
            alvo = _fora_das_costas(P, pose, (mx, my), lado)
            if alvo[0] != mx:
                q = _ik_continuo(P, pose if p is None else p, vista, l, alvo, pose)
                if q is not None:
                    p = q
            continue
        if (mx - cx) * lado < MARGEM_LADO and my > cab.y() - 0.3:
            p = copy.deepcopy(pose) if p is None else p
            melhor = None
            for cv in (1, -1):     # a solução de cotovelo mais próxima da pose original (continuidade: sem pular de uma para outra)
                q = copy.deepcopy(p); G.ik_braco(q, vista, l, _longe_do_rosto(P, pose, vista, (cx + lado * MARGEM_LADO, my)), cotovelo=cv)
                if G.cotovelo_invertido(q, vista, l)[0]:
                    continue
                dist = abs(_dang(q[f"braco_{l}"], pose[f"braco_{l}"])) + abs(_dang(q[f"antebraco_{l}"], pose[f"antebraco_{l}"]))
                if melhor is None or dist < melhor[0]:
                    melhor = (dist, q)
            if melhor is not None:
                p = melhor[1]
    if p is None or any(G.cotovelo_invertido(p, vista, l)[0] for l in "de"):
        return pose
    return p


def pose_valida(P, pose, vista, mao_no_rosto=False):
    G = P.G
    if any(G.cotovelo_invertido(pose, vista, l)[0] for l in "de"):
        return False
    return not braco_cruzando(P, pose, vista, mao_no_rosto)


LIMITE_TREMOR = 5


def tremor(serie, fps, limiar_graus=0.8):
    """Trocas de sentido por segundo de um ângulo (só as de amplitude > limiar). Tremor = 5 ou mais por segundo (2,5 Hz ou mais):
    acima do ciclo de corrida (≈1,5 Hz → 3/s) e da curva de ação (2 trocas por troca de pose)."""
    trocas = []; ult = None; ext = serie[0] if serie else 0.0; sentido = 0
    for i in range(1, len(serie)):
        d = serie[i] - serie[i - 1]
        s = 1 if d > 1e-6 else (-1 if d < -1e-6 else 0)
        if s and sentido and s != sentido:
            if abs(serie[i - 1] - ext) > limiar_graus:
                trocas.append(i)
            ext = serie[i - 1]
        if s:
            sentido = s
    if not trocas:
        return 0.0
    pior = 0
    for i in trocas:     # janela de 1 s
        pior = max(pior, sum(1 for j in trocas if i <= j < i + fps))
    return float(pior)


# ------------------------------------------------------------------ biblioteca de poses de reação (com IK)
def _ombros(P, pose, vista):
    M = P.H.esqueleto(pose, vista); cx = M["tronco"].mapXY(0, 0).x()
    out = {}
    for l in "de":
        S = M[f"braco_{l}"].mapXY(0, 0); out[l] = (S.x(), S.y(), 1 if S.x() >= cx else -1)
    return out, cx


def _cotovelo_cruza(P, pose, vista, l, margem=MARGEM_COTOVELO):
    """O cotovelo passou do meio do corpo (ou ficou a menos de 'margem' dele), do lado errado: o braço atravessa o peito."""
    if vista == "perfil":
        return False
    M = P.H.esqueleto(pose, vista); cx = M["tronco"].mapXY(0, 0).x()
    S = M[f"braco_{l}"].mapXY(0, 0); E = M[f"antebraco_{l}"].mapXY(0, 0)
    lado = 1 if S.x() >= cx else -1
    return (E.x() - cx) * lado < margem


def _longe_do_rosto(P, pose, vista, alvo):
    """A mão do gesto não tapa o rosto: se o alvo fica a menos de DIST_ROSTO do centro do rosto, desce na mesma vertical
    até essa distância (contínuo: não liga e desliga num limiar). Mão erguida acima da cabeça não muda."""
    M = P.H.esqueleto(pose, vista); cab = M["cabeca"].mapXY(0, -0.58); fx, fy = cab.x(), cab.y() + 0.1
    dx, dy = alvo[0] - fx, alvo[1] - fy
    if math.hypot(dx, dy) < DIST_ROSTO and alvo[1] > fy - 0.3:
        return (alvo[0], max(alvo[1], fy + math.sqrt(max(DIST_ROSTO ** 2 - dx * dx, 0.0))))
    return alvo


def _ik_continuo(P, p, vista, l, alvo, ref):
    """IK do braço 'l' de uma cópia de p, com a solução de cotovelo (válida) mais próxima da pose 'ref' — continuidade
    quadro a quadro, sem trocar de solução num limiar. None se nenhuma for válida."""
    G = P.G; melhor = None
    for cv in (1, -1):
        q = copy.deepcopy(p); G.ik_braco(q, vista, l, alvo, cotovelo=cv)
        if G.cotovelo_invertido(q, vista, l)[0] or _cotovelo_cruza(P, q, vista, l):
            continue
        dist = abs(_dang(q[f"braco_{l}"], ref[f"braco_{l}"])) + abs(_dang(q[f"antebraco_{l}"], ref[f"antebraco_{l}"]))
        if melhor is None or dist < melhor[0]:
            melhor = (dist, q)
    return None if melhor is None else melhor[1]


def _ik_lado(P, p, vista, l, alvo, cotovelo="auto"):
    """IK do braço sem cotovelo invertido e sem cotovelo atravessando o corpo. cotovelo="baixo": entre as soluções
    válidas, a do cotovelo mais baixo (braço solto, junto do corpo). Sem solução válida: a escolha do rig."""
    G = P.G; boas = []; alvo = _longe_do_rosto(P, p, vista, alvo)
    for cv in (1, -1):
        q = copy.deepcopy(p); G.ik_braco(q, vista, l, alvo, cotovelo=cv)
        if G.cotovelo_invertido(q, vista, l)[0] or _cotovelo_cruza(P, q, vista, l):
            continue
        E = P.H.esqueleto(q, vista)[f"antebraco_{l}"].mapXY(0, 0)
        boas.append((E.y(), cv))
    if not boas:
        G.ik_braco(p, vista, l, alvo, cotovelo=None); return
    if cotovelo == "baixo" or len(boas) == 1:
        cv = max(boas)[1]
    else:
        q = copy.deepcopy(p); G.ik_braco(q, vista, l, alvo, cotovelo=None)
        cv = None if not _cotovelo_cruza(P, q, vista, l) else boas[0][1]
    G.ik_braco(p, vista, l, alvo, cotovelo=cv)


def _ik2(P, p, vista, alvos, mao="aberta", palma=False, cotovelo="auto"):
    G = P.G
    for l, (x, y) in alvos.items():
        _ik_lado(P, p, vista, l, (x, y), cotovelo)
        p[f"dedos_{l}"] = G.mao(mao)
        if palma:
            p[f"mao_vista_{l}"] = "palma"
    return p


def alvo(P, base, vista, tipo, n, frente=1):
    """Pose-alvo da n-ésima troca (n = 1 ou 2) para a intenção 'tipo'. Retorna None se não houver troca."""
    p = copy.deepcopy(base); H = P.H; Lb, La = H.OSS["braco"], H.OSS["antebraco"]
    om, cx = _ombros(P, p, vista); r = list(p.get("raiz", [0.0, 0.0]))
    perfil = vista == "perfil"

    def fora(l, k):      # x a k·braço para fora do ombro (de perfil: para a frente)
        return om[l][0] + (frente * k * Lb if perfil else om[l][2] * k * Lb)
    if vista == "costas" and tipo in ("medo", "guarda", "fala"):
        # de costas não se vê a mão à frente do peito (ela seria desenhada por cima das costas): a tensão fica nos ombros
        # que sobem, nos braços um pouco abertos e nos punhos/mãos fora do tronco
        if n == 1:
            # ângulos diretos (sem IK: de costas a IK escolhia o cotovelo para dentro e a mão parecia dobrada nas costas).
            # Convenção do desenho de costas: braço d aberto = ângulo negativo, braço e aberto = positivo; o antebraço
            # continua abrindo (mão longe do corpo, cotovelo junto do corpo, sem "mão na cintura")
            for l, sg in (("d", -1), ("e", 1)):
                p[f"braco_{l}"] = sg * 16.0; p[f"antebraco_{l}"] = sg * 10.0
                p[f"dedos_{l}"] = P.G.mao("punho" if tipo == "guarda" else "aberta")
            r[1] += 0.04; p["cabeca"] = p.get("cabeca", 0.0) - 3.0
        else:
            r[0] += 0.04; p["tronco"] = p.get("tronco", 0.0) + 2.0
        p["raiz"] = r
        return p
    if tipo == "medo":
        if n == 1:      # recua: mãos à frente do peito, palmas para fora, tronco para trás
            ys = om["d"][1] + 0.55 * Lb
            if perfil:
                _ik2(P, p, vista, {"d": (om["d"][0] + frente * 0.75 * Lb, ys), "e": (om["e"][0] + frente * 0.6 * Lb, ys + 0.1)}, palma=True)
            else:
                _ik2(P, p, vista, {l: (cx + om[l][2] * 0.22, ys) for l in "de"}, palma=True)
            p["tronco"] = p.get("tronco", 0.0) - 4.0 * frente; p["cabeca"] = p.get("cabeca", 0.0) - 3.0; r[1] += 0.04
        else:           # segura o susto: uma mão desce para o lado do corpo, olha de lado
            if perfil:
                _ik2(P, p, vista, {"d": (om["d"][0] + frente * 0.3 * Lb, om["d"][1] + 1.5 * Lb)})
            else:
                _ik2(P, p, vista, {"d": (om["d"][0] + om["d"][2] * 0.12, om["d"][1] + 1.55 * Lb)})
            p["cabeca"] = p.get("cabeca", 0.0) + 5.0
    elif tipo == "guarda":
        if n == 1:      # guarda de luta: punhos à frente do queixo, joelhos levemente dobrados
            ys = om["d"][1] + 0.25 * Lb
            if perfil:
                _ik2(P, p, vista, {"d": (om["d"][0] + frente * 0.65 * Lb, ys), "e": (om["e"][0] + frente * 0.85 * Lb, ys - 0.05)}, mao="punho")
            else:
                _ik2(P, p, vista, {l: (cx + om[l][2] * 0.3, ys) for l in "de"}, mao="punho")
            r[1] += 0.07; p["tronco"] = p.get("tronco", 0.0) + 3.0 * frente
        else:           # passa o peso para o outro pé
            r[0] += 0.05 * frente; p["tronco"] = p.get("tronco", 0.0) - 2.0 * frente
    elif tipo == "fala":
        if n == 1:      # gesto aberto de uma mão, na palavra forte
            _ik2(P, p, vista, {"d": (fora("d", 0.75), om["d"][1] + 0.95 * Lb)}, palma=True)
            p["tronco"] = p.get("tronco", 0.0) + 2.0
        else:           # a mão volta; inclina o tronco
            p["tronco"] = p.get("tronco", 0.0) - 2.0; p["cabeca"] = p.get("cabeca", 0.0) + 3.0
    elif tipo == "poder":
        if n == 1:      # concentra: braços à frente, palmas abertas, base firme
            if perfil:
                ys = om["d"][1] + 0.6 * Lb
                _ik2(P, p, vista, {"d": (om["d"][0] + frente * 0.95 * Lb, ys), "e": (om["e"][0] + frente * 0.8 * Lb, ys + 0.08)}, palma=True)
            else:       # braços abertos para baixo, palmas para fora (com a mão perto do ombro o cotovelo cruzava o peito)
                ys = om["d"][1] + 1.75 * Lb
                _ik2(P, p, vista, {l: (fora(l, 0.9), ys) for l in "de"}, palma=True, cotovelo="baixo")
            r[1] += 0.05
        else:
            r[1] += 0.02; p["cabeca"] = p.get("cabeca", 0.0) - 3.0
    elif tipo == "inquieto":
        r[0] += (0.05 if n == 1 else -0.05) * frente; p["tronco"] = p.get("tronco", 0.0) + (2.5 if n == 1 else -2.5)
    elif tipo == "debate":   # caído: uma tentativa de levantar, devagar
        k = 1 if n == 1 else 0
        if not k:
            return None
        p["braco_d"] = p.get("braco_d", 0.0) + 25.0; p["coxa_d"] = p.get("coxa_d", 0.0) + 18.0; p["cabeca"] = p.get("cabeca", 0.0) + 8.0
    else:
        return None
    p["raiz"] = r
    return p


def batidas(palavras, ini, fim, deslocamento=0.0):
    """Até 2 instantes de troca dentro do plano, presos ao início das palavras (respeitando INTERVALO_MIN)."""
    ts = [w for w in palavras if ini + 0.12 <= w <= fim - 0.5]
    b1 = (ts[0] if ts else ini + 0.25) + deslocamento
    b2 = next((w + deslocamento for w in ts if w >= b1 + INTERVALO_MIN), None)
    if b2 is not None and b2 > fim - 0.5:
        b2 = None
    return b1, b2


def atuar(P, base, vista, tipo, t, ini, fim, palavras, i=0, frente=1, cache=None):
    """Pose do personagem i no instante t (absoluto) de um plano [ini, fim) com intenção 'tipo'."""
    if tipo == "voo":      # no ar: flutuação lenta (0,45 Hz), sem tremor
        p = dict(base); r = list(p.get("raiz", [0.0, 0.0])); ph = i * 1.9
        r[1] += 0.03 * math.sin(2 * math.pi * 0.45 * t + ph); p["raiz"] = r
        p["coxa_d"] = p.get("coxa_d", 0.0) + 4 * math.sin(2 * math.pi * 0.4 * t + ph)
        p["coxa_e"] = p.get("coxa_e", 0.0) - 4 * math.sin(2 * math.pi * 0.4 * t + ph + 0.8)
        return p
    b1, b2 = batidas(palavras, ini, fim, 0.07 * i)      # os três não se mexem no mesmo quadro
    p = base
    a1 = alvo(P, base, vista, tipo, 1, frente)
    if a1 is not None and pose_valida(P, a1, vista):
        p = misturar(base, a1, curva_acao((t - b1) / DUR_TROCA))
        if b2 is not None:
            a2 = alvo(P, a1, vista, tipo, 2, frente)      # a 2ª troca parte da 1ª pose (que fica segurada)
            if a2 is not None:
                if pose_valida(P, a2, vista):
                    p = misturar(p, a2, curva_acao((t - b2) / DUR_TROCA))
    return p


# ------------------------------------------------------------------ olho branco só no susto (diretor, 03/12/2026)
def instalar_curioso(P):
    """Expressão "curioso": a surpresa SEM o olho branco arregalado (sobrancelha erguida, boca em "o", olho normal).
    Pedido do diretor: o olho branco ("surpresa", "medo") só em susto ou espanto de verdade; descoberta, dúvida, o poder
    que falha e o holograma usam "curioso". Não altera o rig: acrescenta a chave ao dicionário de expressões carregado."""
    E = P.H.EXPRESSOES
    if "curioso" not in E:
        e = copy.deepcopy(E["surpresa"])
        e.update(branco=False, pupila=1.0, palp_sup=0.0, abertura=0.4, sobr=(0.08, 0.07, 0.05))
        E["curioso"] = e
    return P

