#!/usr/bin/env python3
"""MÃOS NATURAIS (10/12/2026) — PROPOSTA, pedido do diretor: "coloque unhas nas mãos e que segure objetos de forma correta,
os personagens podem ter movimentos mais naturais também sem parecer robô, se possível os dedos podem se mexer também durante
as cenas sem fazer movimentos aleatórios" + "os movimentos dos braços também suavizados, não quero personagens estáticos".

Fora do rig (o rig v2.2 continua intacto): na cópia do personagem do elenco v2, ligável e comparável (`ativar(False)` volta
exatamente ao desenho de antes).

1. MÃO DESENHADA DE NOVO (mesma geometria do rig, com mais detalhe), como na referência v24 (quadros 39,6 s, 13 s e 96 s):
   - UNHA em cada dedo: claro rosado sobre a pele, borda fina, um brilho; no dorso fica na ponta da última falange (encurta
     com o escorço do dedo dobrado); de lado fica na borda das costas do dedo; na palma não aparece.
   - vinco nas juntas dos dedos esticados (dorso) e linhas da palma (palma).
   - CAMADAS DA PEGA: cada objeto diz a ordem de desenho (o que fica atrás e o que fica na frente dele). Ex.: na pinça de
     palma o polegar fica NA FRENTE da moeda e os dedos atrás; no copo de lado o indicador e o polegar abraçam por fora.
2. PEGAS (`pega(nome, vista)`): ângulos de dedo que encostam no objeto (sem vão e sem atravessar), polegar em oposição.
3. DEDOS VIVOS, sempre motivados (nada de ruído):
   - repouso em leque: o indicador menos dobrado, o mínimo mais (cascata da referência);
   - troca de mão em sequência: o indicador chega primeiro, o mínimo por último (0,03–0,09 s), com acomodação;
   - os dedos seguem o pulso com atraso (follow-through): mão que sobe rápido deixa os dedos para trás e eles assentam;
   - respiração: os dedos relaxam e fecham até 3° no ritmo do peito; no gesto segurado eles relaxam aos poucos (5°).
4. BRAÇO VIVO (medido nas referências: braços e mãos quase nunca param — v24: 12 % dos quadros parados, maior parada 0,63 s,
   continuidade +0,47; o nosso EP1 da minissérie: 22 %, 0,73 s, +0,28; a prova HD: 29 %, +0,13):
   - suavização com atraso por articulação (braço 0,05 s, antebraço 0,08 s, punho 0,11 s): sem estalo de pose;
   - "pose segurada que se mexe": o braço afunda devagar com o peso (até 5°, antebraço até 7°) e acompanha a respiração
     (3,1 s) e a troca de peso (3,8 s) com atraso (braço ±2,6°+±2°, antebraço até ±11°, punho até ±17° no pico somado),
     nunca em sincronia entre os dois lados. 1ª calibração (±1,4°/±2,2°/±3°) ficou abaixo do que a tela mostra:
     medida no vídeo igual ao A (0,18 × 0,15 px/quadro; referência 0,42).
"""
import math
import skia

ATIVO = False


def ativar(on=True):
    global ATIVO
    ATIVO = bool(on)


# ============================================================================== cores
def _mix(a, b, k):
    ca = [(a >> s) & 255 for s in (16, 8, 0)]; cb = [(b >> s) & 255 for s in (16, 8, 0)]
    r = [int(round(x + (y - x) * k)) for x, y in zip(ca, cb)]
    return 0xFF000000 | (r[0] << 16) | (r[1] << 8) | r[2]


def _cores_unha(H):
    pele = H.C["pele"]; ps = H.C["pele_s"]
    return _mix(pele, 0xFFF6DED6, 0.50), _mix(ps, 0xFF8A5A4A, 0.30), _mix(pele, 0xFFFFFFFF, 0.70)


# ============================================================================== dedo com unha
def _dedo(H, c, comp, angs, w0, cor, cor_s, lado_luz, proj=False, unha=None, vinco=False):
    """Igual ao _dedo_cadeia do rig (um contorno contínuo, escorço no dorso/palma) + unha e vinco.
    unha: None | "topo" (dorso: na ponta, vista de cima) | "lado" (borda das costas do dedo, +x)."""
    capsula = H.capsula
    formas, dobradas = [], []
    ponta = None
    if proj:
        y, cum = 0.0, 0.0
        for i, L in enumerate(comp):
            cum += angs[i]; pr = L * math.cos(math.radians(min(cum, 180))); w = w0 * (1 - 0.08 * i)
            if pr >= 0.003:
                f = capsula(pr, w, w * 0.96); f.offset(0, y); formas.append(f)
                if i == len(comp) - 1:
                    ponta = ("topo", y, pr, w * 0.96, L)
            elif pr <= -0.003:
                f = capsula(-pr, w, w); f.offset(0, y + pr); dobradas.append(f)
            y += pr
            if vinco and i == 1 and pr > L * 0.6:       # vinco da 2ª junta, só no dedo quase esticado
                ponta_v = y - pr * 0.02
                c.save(); c.drawLine(-w * 0.22, ponta_v, w * 0.22, ponta_v + 0.002, H.traco(_mix(cor_s, cor, 0.35), 0.006)); c.restore()
    else:
        m = skia.Matrix()
        for i, L in enumerate(comp):
            m = skia.Matrix.Concat(m, skia.Matrix.RotateDeg(angs[i]))
            w1 = w0 * (1 - 0.08 * (i + 1))
            f = capsula(L, w0 * (1 - 0.08 * i), w1); f.transform(m); formas.append(f)
            if i == len(comp) - 1:
                ponta = ("lado", m, L, w1)
            m = skia.Matrix.Concat(m, skia.Matrix.Translate(0, L))
    uni = None
    for f in formas:
        c.drawPath(f, H.tinta(cor)); H.sombra(c, f, cor_s, lado_luz, 0.3)
        uni = f if uni is None else (skia.Op(uni, f, skia.PathOp.kUnion_PathOp) or uni)
    if uni is not None and unha and ponta:
        _unha(H, c, uni, ponta, unha)
    if uni is not None:
        c.drawPath(uni, H.contorno())
    return dobradas


def _unha(H, c, uni, ponta, modo):
    cor, borda, brilho = _cores_unha(H)
    c.save(); c.clipPath(uni, doAntiAlias=True)
    if modo == "topo" and ponta[0] == "topo":
        _, y, pr, w1, L = ponta
        f = max(0.0, min(1.0, pr / L))
        ln = 0.46 * L * f
        if ln > 0.006:
            wn = 0.66 * w1; fim = y + pr + w1 * 0.34; ini = fim - ln
            r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-wn / 2, ini, wn / 2, fim), wn * 0.42, min(wn * 0.42, ln * 0.5))
            c.drawRRect(r, H.tinta(cor, 0.96))
            c.drawRRect(r, H.traco(borda, 0.0045))
            c.drawLine(-wn * 0.14, ini + ln * 0.3, -wn * 0.14, ini + ln * 0.6, H.traco(brilho, 0.005 * (0.5 + 0.5 * f)))
    elif modo == "lado" and ponta[0] == "lado":
        _, m, L, w1 = ponta
        c.concat(m)
        x0, x1 = w1 * 0.16, w1 * 0.56; y0, y1 = L * 0.55, L + w1 * 0.40
        r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y0, x1, y1), (x1 - x0) * 0.5, (x1 - x0) * 0.5)
        c.drawRRect(r, H.tinta(cor, 0.96))
        c.drawLine(x0 + 0.001, y0 + 0.004, x0 + 0.001, y1 - 0.004, H.traco(borda, 0.0045))
    c.restore()


# ============================================================================== mão completa (camadas)
_DEDOS = ["indicador", "medio", "anelar", "minimo"]


def _desenhar(H, c, dedos, vista="dorso", espelho=False, lado_luz=1, objeto=None):
    C = H.C; OSS = H.OSS; BASE = H._BASE_DORSO
    c.save()
    if espelho:
        c.scale(-1, 1)
    ab = dedos.get("abertura", 0.0)
    PL = OSS["dedos"]["polegar"]
    partes = {}
    if vista in ("dorso", "palma"):
        sg = 1 if vista == "dorso" else -1
        palma = skia.Path()
        palma.moveTo(-0.082, 0.0); palma.quadTo(-0.1, 0.11, -0.088, 0.185)
        palma.quadTo(0.0, 0.212, 0.09, 0.19); palma.quadTo(0.102, 0.1, 0.082, 0.0); palma.close()
        if sg < 0:
            palma.transform(skia.Matrix.Scale(-1, 1))

        def polegar():
            c.save(); c.translate(0.078 * sg, 0.085)
            c.rotate(-sg * (38 + 22 * ab) + sg * dedos["polegar"][0] * 0.8)
            _dedo(H, c, PL, [0, sg * dedos["polegar"][1]], 0.064, C["pele"], C["pele_s"], lado_luz, unha="lado" if vista == "dorso" else None)
            c.restore()

        def mao_palma():
            c.drawPath(palma, H.tinta(C["pele"])); H.sombra(c, palma, C["pele_s"], lado_luz, 0.25); c.drawPath(palma, H.contorno())
            if vista == "palma":
                for (a0, a1, q) in (((-0.06, 0.09), (0.06, 0.11), (0.0, 0.075)), ((-0.05, 0.135), (0.055, 0.15), (0.0, 0.12))):
                    pth = skia.Path(); pth.moveTo(*a0); pth.quadTo(q[0], q[1], *a1); c.drawPath(pth, H.traco(C["pele_s"], 0.009))
            else:   # tendões suaves do dorso (referência: dorso com volume, sem linhas duras)
                for bx in (0.04, 0.0, -0.04):
                    pth = skia.Path(); pth.moveTo(bx * 0.5, 0.05); pth.quadTo(bx * 0.8, 0.11, bx * 1.05, 0.17)
                    c.drawPath(pth, H.traco(_mix(C["pele"], C["pele_s"], 0.45), 0.005))
        dob = []

        def dedo(n):
            def f():
                bx, by, w, sp = BASE[n]; bx *= sg
                c.save(); c.translate(bx, by); c.rotate(-sg * sp * (0.4 + 1.3 * ab))
                d = _dedo(H, c, OSS["dedos"][n], dedos[n], w * 1.28, C["pele"], C["pele_s"], lado_luz, proj=True,
                          unha="topo" if vista == "dorso" else None, vinco=(vista == "dorso"))
                if vista == "dorso" and dedos[n][0] < 60:   # nó do dedo
                    c.drawLine(-w * 0.3, 0.012, w * 0.3, 0.012, H.traco(C["pele_s"], 0.008))
                dob.extend([(c.getTotalMatrix(), q) for q in d])
                c.restore()
            return f

        def dobradas():
            for (m, f) in dob:
                c.save(); c.setMatrix(m); c.drawPath(f, H.tinta(C["pele_s"])); c.drawPath(f, H.contorno()); c.restore()
            dob.clear()
        partes.update(polegar=polegar, palma=mao_palma, dobradas=dobradas, **{n: dedo(n) for n in _DEDOS})
        ordem = (["obj", "palma", *_DEDOS, "dobradas", "polegar"] if vista == "dorso"
                 else ["polegar", "palma", *_DEDOS, "dobradas", "obj"])
    else:   # "lado"
        palma = skia.Path()
        palma.moveTo(-0.045, 0.0); palma.quadTo(-0.062, 0.1, -0.05, 0.2); palma.quadTo(0.0, 0.215, 0.05, 0.2)
        palma.quadTo(0.064, 0.1, 0.045, 0.0); palma.close()
        tras = [sum(dedos[n][i] for n in ("medio", "anelar", "minimo")) / 3 for i in range(3)]

        def bloco():
            c.save(); c.translate(-0.022, 0.18)
            _dedo(H, c, OSS["dedos"]["medio"], [a * 0.95 for a in tras], 0.068, C["pele_s"], C["pele_s"], lado_luz)
            c.restore()

        def indicador():
            c.save(); c.translate(0.014, 0.188)
            _dedo(H, c, OSS["dedos"]["indicador"], [a * 0.95 for a in dedos["indicador"]], 0.056, C["pele"], C["pele_s"], lado_luz, unha="lado")
            c.restore()

        def mao_palma():
            c.drawPath(palma, H.tinta(C["pele"])); H.sombra(c, palma, C["pele_s"], lado_luz, 0.25); c.drawPath(palma, H.contorno())

        def polegar():
            c.save(); c.translate(0.04, 0.05); c.rotate(-24 + dedos["polegar"][0] * 0.6)
            _dedo(H, c, PL, [0, dedos["polegar"][1] * 0.6], 0.06, C["pele"], C["pele_s"], lado_luz, unha="lado")
            c.restore()
        partes.update(bloco=bloco, indicador=indicador, palma=mao_palma, polegar=polegar)
        ordem = (["bloco", "palma", "obj", "indicador", "polegar"] if objeto else ["bloco", "indicador", "palma", "polegar"])
    if objeto is not None:
        partes["obj"] = lambda: objeto(c, vista)
        o = getattr(objeto, "ordem", None)
        o = o(vista) if callable(o) else None
        if o:
            ordem = list(o)
    for k in ordem:
        if k in partes:
            partes[k]()
    c.restore()


# ============================================================================== instalação
def _novo(H, orig):
    def desenhar_mao(c, dedos, vista="dorso", espelho=False, lado_luz=1, objeto=None):
        if not ATIVO:
            return orig(c, dedos, vista, espelho, lado_luz, objeto)
        return _desenhar(H, c, dedos, vista, espelho, lado_luz, objeto)
    desenhar_mao._maos_naturais = True
    return desenhar_mao


def _celula_mao(f):
    """Célula do embrulho f que guarda a próxima função de mão (ou None se f é a função do próprio rig)."""
    for ce in (f.__closure__ or ()):
        try:
            v = ce.cell_contents
        except ValueError:
            continue
        if callable(v) and getattr(v, "__name__", "") == "desenhar_mao":
            return ce
    return None


def instalar(P):
    """Troca SÓ a mão base do rig dentro da cadeia de embrulhos da cópia (escala da mão adulta, relógio, pulseira,
    manopla… continuam por fora). Desligado (ATIVO=False) desenha com a função original."""
    H = P.H
    if getattr(H, "_maos_naturais", False):
        return P
    H._maos_naturais = True
    f = H.desenhar_mao; cel_pai = None
    while True:
        ce = _celula_mao(f)
        if ce is None:
            break
        cel_pai, f = ce, ce.cell_contents
    if cel_pai is None:
        H.desenhar_mao = _novo(H, f)
    else:
        cel_pai.cell_contents = _novo(H, f)
    return P




# ============================================================================== objetos com pega
_TODOS = ["indicador", "medio", "anelar", "minimo"]


def _falange(c, x0, y0, x1, y1, w, pele, pele_s, cont, lw, unha=True, unha_cor=None, lado_luz=1):
    """Ponta de dedo desenhada pelo objeto (pega): cápsula de (x0,y0) a (x1,y1), sombra de um lado, contorno e unha na ponta."""
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0)) - 90; L = math.hypot(x1 - x0, y1 - y0)
    c.save(); c.translate(x0, y0); c.rotate(ang)
    f = skia.Path(); f.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-w / 2, -w / 2, w / 2, L + w / 2), w / 2, w / 2))
    c.drawPath(f, skia.Paint(AntiAlias=True, Color=pele))
    c.save(); c.clipPath(f, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeLTRB(w * 0.18 * lado_luz, -w, w * 0.7 * lado_luz, L + w), skia.Paint(AntiAlias=True, Color=pele_s, Alphaf=0.55))
    if unha:
        wn = w * 0.6; ln = min(L * 0.55, w * 0.95)
        r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-wn / 2, L + w * 0.36 - ln, wn / 2, L + w * 0.36), wn * 0.45, wn * 0.45)
        c.drawRRect(r, skia.Paint(AntiAlias=True, Color=unha_cor or _mix(pele, 0xFFF6DED6, 0.5)))
        c.drawRRect(r, skia.Paint(AntiAlias=True, Color=_mix(pele_s, 0xFF8A5A4A, 0.3), Style=skia.Paint.kStroke_Style, StrokeWidth=w * 0.07))
    c.restore()
    c.drawPath(f, skia.Paint(AntiAlias=True, Color=cont, Style=skia.Paint.kStroke_Style, StrokeWidth=lw))
    c.restore()


class Celular:
    """Celular segurado com a pega certa (referência v24 e mão real): a palma e os dedos por TRÁS do aparelho, as pontas dos
    dedos aparecendo na borda de trás (com unha) e o POLEGAR NA FRENTE, por cima da borda da tela; ele desliza para rolar a
    tela (`rolagem` 0–1, `polegar` 0–1 = posição do polegar). O aparelho fica em pé na tela ('giro' de inclinação), seja qual
    for o ângulo da mão. `luz`: brilho da tela. `toque`: (x, y) 0–1 na tela onde o polegar encosta (anel)."""

    def __init__(self, H, larg=0.26, alt=0.5, luz=1.0, giro=-8.0, toque=None, toque_k=0.0, tela=0xFFE8F6FF, polegar=0.0, rolagem=0.0):
        self.enc = dict(H.ENCAIXE); self.larg = larg; self.alt = alt; self.luz = luz; self.giro = giro; self.toque = toque; self.toque_k = toque_k
        self.tela = tela; self.polegar = polegar; self.rolagem = rolagem
        self.em = self.enc["palma"][1] / 0.2
        self.pele = H.C["pele"]; self.pele_s = H.C["pele_s"]
        pc = H.contorno(); self.cont = pc.getColor(); self.lw = pc.getStrokeWidth()

    def __deepcopy__(self, memo):      # a pose é copiada a fundo pelo motor; o objeto é imutável durante o quadro
        return self

    def ordem(self, vista):
        if vista == "palma":            # a palma atrás; os dedos ficam atrás do aparelho (só as pontas aparecem) e o polegar na frente,
            return ["palma", "obj"]     # os dois desenhados pelo próprio objeto
        if vista == "lado":
            return ["bloco", "palma", "obj", "indicador", "polegar"]
        return ["obj", "palma", *_TODOS, "dobradas", "polegar"]

    def centro(self, vista):
        ex, ey = self.enc[vista]
        return (ex, ey + 0.01 * self.em)

    def __call__(self, c, vista):
        cx, cy = self.centro(vista); w, h = self.larg, self.alt
        c.save(); c.translate(cx, cy)
        m = c.getTotalMatrix(); v = m.mapVector(0, -1)
        alfa = math.degrees(math.atan2(v.x(), -v.y()))
        det = m.getScaleX() * m.getScaleY() - m.getSkewX() * m.getSkewY()
        th = (self.giro - alfa) * (1 if det > 0 else -1)
        # de que lado da tela fica o polegar: o polegar do rig nasce em x<0 na palma (x>0 no dorso), no sistema da mão
        tx = (-1 if vista == "palma" else 1)
        lado_pol = -1 if tx * math.cos(math.radians(th)) < 0 else 1
        c.rotate(th)
        e = self.em; fw = 0.052 * e
        if vista == "palma":
            # pontas dos dedos aparecendo na borda de trás (desenhadas ANTES do aparelho: só a ponta fica à mostra)
            xb = -lado_pol * w / 2
            for i, yy in enumerate((0.02, 0.11, 0.195, 0.27)):
                y = h * yy; sai = (0.03 - 0.004 * i) * e
                _falange(c, xb + lado_pol * 0.05 * e, y + 0.015 * e, xb - lado_pol * sai, y - 0.004 * e, fw * (1 - 0.06 * i),
                         self.pele, self.pele_s, self.cont, self.lw, lado_luz=-lado_pol)
        corpo = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-w / 2, -h / 2, w / 2, h / 2), w * 0.16, w * 0.16)
        c.drawRRect(corpo, skia.Paint(AntiAlias=True, Color=0xFF16171C))
        c.drawRRect(corpo, skia.Paint(AntiAlias=True, Color=0xFF3A3D47, Style=skia.Paint.kStroke_Style, StrokeWidth=0.008))
        if vista == "palma":       # a tela para quem segura (e para a câmera, nesta vista)
            mg = w * 0.07
            tela = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-w / 2 + mg, -h / 2 + mg * 1.4, w / 2 - mg, h / 2 - mg * 1.4), w * 0.09, w * 0.09)
            p = skia.Paint(AntiAlias=True, Color=self.tela); p.setAlphaf(0.35 + 0.6 * self.luz); c.drawRRect(tela, p)
            c.save(); c.clipRRect(tela, doAntiAlias=True)        # conteúdo genérico (sem texto legível) que rola
            off = -0.16 * h * self.rolagem
            for i in range(9):
                y = -h / 2 + mg * 2 + i * 0.1 * h + off
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-w / 2 + mg * 2, y, w / 2 - mg * 2, y + 0.065 * h), 0.01, 0.01),
                            skia.Paint(AntiAlias=True, Color=0xFF9FC4E8 if i % 3 else 0xFFFFC21F, Alphaf=0.55 * (0.4 + 0.6 * self.luz)))
            c.restore()
            if self.toque is not None and self.toque_k > 0:
                tqx = -w / 2 + mg + (w - 2 * mg) * self.toque[0]; tqy = -h / 2 + mg + (h - 2 * mg) * self.toque[1]
                c.drawCircle(tqx, tqy, 0.015 + 0.04 * self.toque_k, skia.Paint(AntiAlias=True, Color=0xFFFFFFFF, Style=skia.Paint.kStroke_Style,
                                                                                StrokeWidth=0.007, Alphaf=0.85 * (1 - self.toque_k)))
            # polegar por cima da borda da tela (de fora para dentro, um pouco para cima); 'polegar' o leva tela adentro
            xn = lado_pol * w / 2; k = self.polegar
            _falange(c, xn + lado_pol * 0.06 * e, h * 0.22, xn - lado_pol * (0.035 + 0.05 * k) * e, h * (0.06 - 0.1 * k), fw * 1.08,
                     self.pele, self.pele_s, self.cont, self.lw, lado_luz=lado_pol)
        else:                       # de costas para a câmera: só a traseira
            c.drawCircle(-w * 0.22, -h * 0.36, w * 0.09, skia.Paint(AntiAlias=True, Color=0xFF2A2C33))
            c.drawCircle(-w * 0.22, -h * 0.36, w * 0.05, skia.Paint(AntiAlias=True, Color=0xFF0B0C10))
        c.restore()


def pega_celular(vista="palma", rolar=0.0):
    """Dedos que abraçam o celular: no palma as pontas passam da borda por trás; o polegar cruza a borda da tela pela frente.
    rolar (0–1): o polegar desliza sobre a tela (rolagem), sem soltar o aparelho."""
    d = {"indicador": [40, 46, 26], "medio": [44, 50, 28], "anelar": [50, 54, 30], "minimo": [56, 58, 32],
         "polegar": [18 + 14 * rolar, 30 - 22 * rolar], "abertura": 0.12}
    return d


# ============================================================================== dedos vivos e braço vivo
RESP = 3.1          # período da respiração do AE.parado (s)
_FALANGES = {"polegar": 2, "indicador": 3, "medio": 3, "anelar": 3, "minimo": 3}
ATRASO_DEDO = {"polegar": 0.04, "indicador": 0.03, "medio": 0.05, "anelar": 0.07, "minimo": 0.09}
CASCATA = {"indicador": (0, 0), "medio": (3, 3), "anelar": (6, 5), "minimo": (9, 7)}   # leque da referência (1ª e 2ª juntas)


def _mola(s, f=4.2, zeta=0.55):
    """Resposta ao impulso de um sistema de 2ª ordem (passa um pouco do ponto e assenta)."""
    w = 2 * math.pi * f; wd = w * math.sqrt(1 - zeta * zeta)
    return math.exp(-zeta * w * s) * math.sin(wd * s)


def _gama(s, tau):
    return (s / (tau * tau)) * math.exp(-s / tau)


def _pesos(kern, n, dt):
    w = [max(0.0, kern(k * dt)) if kern is not _mola else kern(k * dt) for k in range(n)]
    tot = sum(w) or 1.0
    return [x / tot for x in w]


DT = 1 / 60; N = 22
W_BRACO = _pesos(lambda s: _gama(s, 0.025), N, DT)
W_ANTE = _pesos(lambda s: _gama(s, 0.04), N, DT)
W_MAO = _pesos(lambda s: _mola(s, 3.6, 0.62), N, DT)
W_DEDO = {n: _pesos((lambda a: (lambda s: _mola(max(0.0, s - a), 4.4, 0.55)))(a), N, DT) for n, a in ATRASO_DEDO.items()}


def vivo(P, fpose, t, forca=1.0, fase=0.0):
    """Pose viva a partir de uma função de pose bruta fpose(t) (determinística; avaliada no passado, sem estado):
    braço com atraso por articulação e acomodação, pose segurada que se mexe com a respiração e o peso, dedos em leque,
    em sequência e com follow-through. forca=0 devolve a pose bruta."""
    cache = {}

    def raw(s):
        k = round(s * 240)
        if k not in cache:
            cache[k] = fpose(max(0.0, s))
        return cache[k]
    p0 = raw(t)
    if not ATIVO or forca <= 0:
        return p0
    p = dict(p0)
    amostras = [raw(t - k * DT) for k in range(N)]
    br = math.sin(2 * math.pi * t / RESP)
    for l, ph in (("d", 0.0), ("e", 0.9)):          # os dois lados nunca em sincronia
        def ang(q, j):
            return q.get(f"{j}_{l}", 0.0)
        b = sum(w * ang(q, "braco") for w, q in zip(W_BRACO, amostras))
        ab = sum(w * (ang(q, "braco") + ang(q, "antebraco")) for w, q in zip(W_ANTE, amostras))
        m = sum(w * (ang(q, "braco") + ang(q, "antebraco") + ang(q, "mao")) for w, q in zip(W_MAO, amostras))
        # pose segurada que se mexe: há quanto tempo o braço está parado (busca para trás, 0,15 s por passo, até 2,1 s);
        # média em 5 instantes (0,24 s) para o afundar não estalar quando um gesto novo começa
        def segurado(t0):
            q0 = raw(t0); a0 = ang(q0, "braco") + ang(q0, "antebraco")
            for k in range(1, 15):
                q = raw(t0 - 0.15 * k)
                if abs(ang(q, "braco") + ang(q, "antebraco") - a0) > 2.5 or abs(ang(q, "braco") - ang(q0, "braco")) > 2.5:
                    return 0.15 * (k - 1)
            return 2.1
        sink = sum(1 - math.exp(-segurado(t - 0.06 * k) / 0.9) for k in range(5)) / 5 * forca
        sb = -math.copysign(min(5.0, abs(ang(p0, "braco")) * 0.14), ang(p0, "braco")) * sink
        sa = -math.copysign(min(7.0, abs(ang(p0, "antebraco")) * 0.12), ang(p0, "antebraco")) * sink
        s1 = math.sin(2 * math.pi * (t - 0.12 - 0.1 * ph) / RESP + fase + ph)
        s2 = math.sin(2 * math.pi * (t - 0.3 - 0.1 * ph) / RESP + fase + ph)
        s3 = math.sin(2 * math.pi * (t - 0.45 - 0.1 * ph) / RESP + fase + ph)
        amp = forca * (1.0 if l == "d" else 0.8)
        sg = 1.0 if l == "d" else -1.0          # espelhado: o mesmo gesto de respiração nos dois braços
        # peso trocando de pé (3,8 s, como o corpo vivo do motor) somado à respiração; o antebraço e o punho chegam depois
        w1 = math.sin(2 * math.pi * (t - 0.2 - 0.15 * ph) / 3.8 + fase + 2 * ph)
        w2 = math.sin(2 * math.pi * (t - 0.45 - 0.15 * ph) / 3.8 + fase + 2 * ph)
        b2 = b + sb + (2.6 * s1 + 2.0 * w1) * amp * sg
        ab2 = ab + sb + sa + (2.6 * s1 + 4.0 * s2 + 2.0 * w1 + 3.0 * w2) * amp * sg
        m2 = m + sb + sa + (2.6 * s1 + 4.0 * s2 + 5.0 * s3 + 2.0 * w1 + 3.0 * w2) * amp * sg
        p[f"braco_{l}"] = b2; p[f"antebraco_{l}"] = ab2 - b2; p[f"mao_{l}"] = m2 - ab2
        # dedos
        dd = p0.get(f"dedos_{l}")
        if isinstance(dd, dict):
            nd = {"abertura": sum(w * q.get(f"dedos_{l}", dd).get("abertura", 0.0) for w, q in zip(W_DEDO["medio"], amostras))}
            relax = 3.0 * (0.5 + 0.5 * math.sin(2 * math.pi * (t - 0.5) / RESP + fase + ph)) + 5.0 * sink
            for n, nf in _FALANGES.items():
                ws = W_DEDO[n]; base = []
                for j in range(nf):
                    v = sum(w * (q.get(f"dedos_{l}", dd).get(n, [0] * nf)[j]) for w, q in zip(ws, amostras))
                    if n in CASCATA and j < 2:
                        v += CASCATA[n][j] * max(0.0, 1 - v / 90.0)
                    if n != "polegar":
                        v += relax * max(0.0, 1 - v / 80.0) * (1.0 if j else 0.6)
                    base.append(v)
                nd[n] = base
            p[f"dedos_{l}"] = nd
    return p
