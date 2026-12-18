#!/usr/bin/env python3
"""EP13 "E se o Brasil ficasse 30 dias sem água?" — gráficos 2D (desenho nosso, nada de marca de terceiros).

- contador de dias (calendário de parede que vira a folha: DIA 1 → DIA 30), o fio condutor do episódio;
- a torneira em macro (escova esperando, sopro de ar seco, a gota que não cai, a água voltando, a gota-diamante);
- a rede de canos sob a cidade, as caixas d'água em corte, o mapa do Brasil secando (o mapa 2.5D do EP03);
- o celular (app de notícias e app de banco GENÉRICOS; números ilustrativos), a nota de dinheiro genérica (sem efígie);
- a etiqueta de preço que dispara, a garrafa, a vitrine dourada, a porta de aço, os cartazes, o gado em silhueta;
- a gota com a rede que alimenta comida, hospitais, energia e indústria; a Terra azul; o selo final "30 DIAS?";
- objetos presos à mão (balde e galão pela ALÇA, garrafa, escova, panela, banheirinha, vaso de planta).
"""
import math, sys
from pathlib import Path
import numpy as np, cv2, skia

RAIZ = Path(__file__).resolve().parents[3]
for sub in ("producoes/ep02_presente_videogame/codigo", "producoes/ep03_brasil_cinco_paises/codigo", "producoes/ms_futuro_ep01/codigo"):
    sys.path.insert(0, str(RAIZ / sub))
import graficos_ep02 as GF          # noqa: E402
import mapa_ep03 as M3              # noqa: E402

OW, OH = GF.OW, GF.OH
pt, borda = GF.pt, GF.borda
ROBOTO, NUNITO = GF.ROBOTO, GF.NUNITO
AMARELO, BRANCO, ESCURO = GF.AMARELO, GF.BRANCO, GF.ESCURO
AZUL = 0xFF3F9BE0; AZUL_C = 0xFF9ED8FF; VERMELHO = 0xFFE5392F; VERDE = 0xFF3BB26A; OURO = 0xFFFFC94A
PELE_CAIO = (0xFFF0B07A, 0xFFD79361)


def cl(x):
    return min(1.0, max(0.0, x))


def sv(x):
    x = cl(x); return x * x * (3 - 2 * x)


def _h(i, s=0):
    return (math.sin(i * 12.9898 + s * 78.233) * 43758.5453) % 1.0


def _blur(s):
    return skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(0.1, s))


def _sup(img=None):
    s = skia.Surface(OW, OH); cv = s.getCanvas()
    if img is not None:
        cv.drawImage(GF.skimg(img), 0, 0)
    return s, cv


def _lin(x0, y0, x1, y1, cores, pos=None):
    return skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], cores, pos)


def _rr(x, y, w, h, r):
    return skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)


def _mix(a, b, k):
    k = cl(k); out = 0xFF000000
    for sh in (16, 8, 0):
        ca, cb = (a >> sh) & 255, (b >> sh) & 255
        out |= int(ca + (cb - ca) * k) << sh
    return out


def _txt(cv, txt, x, y, tam, cor, fonte=None, centro=True, a=1.0, contorno=None):
    f = skia.Font(fonte or ROBOTO, tam); w = f.measureText(txt); x0 = x - w / 2 if centro else x
    if contorno:
        cv.drawString(txt, x0, y, f, borda(contorno[0], contorno[1], a))
    cv.drawString(txt, x0, y, f, pt(cor, a)); return w


def fundo_marinho(cv, t, cor_a=0xFF071328, cor_b=0xFF15315C, n=30, semente=3):
    """Fundo dos inserts de explicação: azul-marinho com bokeh e partículas (padrão do canal)."""
    g = skia.GradientShader.MakeRadial((OW / 2, OH * 0.46), OH * 0.8, [cor_b, cor_a])
    cv.drawRect(skia.Rect.MakeWH(OW, OH), skia.Paint(Shader=g))
    for i in range(n):
        x = _h(i, semente) * OW + 26 * math.sin(t * 0.35 + i); y = (_h(i, semente + 1) * OH - t * 18 * (0.5 + _h(i, 9))) % OH
        r = 14 + 70 * _h(i, semente + 2)
        cv.drawCircle(x, y, r, pt([0xFF5FB8FF, 0xFF7FE3FF, 0xFFB7D8FF][i % 3], 0.08, MaskFilter=_blur(r * 0.45)))


# ============================================================ contador de dias (calendário de parede)
def _parede(cv, t, luz_tarde=0.0, seca=0.0):
    c0 = _mix(0xFFEADCC4, 0xFFE8C9A0, seca); c1 = _mix(0xFFCDB89A, 0xFFC09A6C, seca)
    cv.drawRect(skia.Rect.MakeWH(OW, OH), skia.Paint(Shader=_lin(0, 0, 0, OH, [c0, c1])))
    for i in range(160):     # reboco: manchas leves fixas
        x = _h(i, 2) * OW; y = _h(i, 3) * OH; r = 10 + 50 * _h(i, 4)
        cv.drawCircle(x, y, r, pt(0xFF8A6E52 if i % 2 else 0xFFFFF6E6, 0.05, MaskFilter=_blur(r * 0.6)))
    # faixa de sol da janela (a direção muda com a hora: manhã ↔ tarde)
    ang = -24 + 40 * luz_tarde; dx = 120 * math.sin(t * 0.25)
    cv.save(); cv.translate(OW * 0.5 + dx, OH * 0.4); cv.rotate(ang)
    cv.drawRect(skia.Rect.MakeXYWH(-OW * 0.9, -170, OW * 1.8, 340),
                pt(_mix(0xFFFFE6B0, 0xFFFFB56A, luz_tarde), 0.22 + 0.08 * seca, MaskFilter=_blur(60)))
    cv.restore()


def _folha(cv, x, y, w, h, dia, papel, riscos=0.0, t=0.0, mes="ESTE MÊS"):
    """Uma folha do calendário (sem o topo vermelho): 'DIA' e o número enormes; grade de dias riscados embaixo."""
    cv.drawRRect(_rr(x, y, w, h, 18), pt(papel))
    cv.drawRRect(_rr(x, y, w, h, 18), pt(0xFF000000, 0.06))
    _txt(cv, "DIA", x + w / 2, y + h * 0.22, h * 0.13, 0xFF31343D)
    num = "" if dia is None else str(dia)       # None = folha em branco (antes do DIA 1)
    f = skia.Font(ROBOTO, h * (0.46 if len(num) < 2 else 0.42)); wn = f.measureText(num)
    cv.drawString(num, x + w / 2 - wn / 2, y + h * 0.66, f, pt(0xFFD23A2E if (dia or 0) >= 15 else 0xFF1F2A44))
    if riscos > 0:      # grade com os dias anteriores riscados a caneta
        n = max(0, int(dia or 0) - 1); cols = 7; cw = w * 0.11; ch = h * 0.055; gx = x + w / 2 - cols * cw / 2; gy = y + h * 0.73
        for i in range(30):
            cx = gx + (i % cols) * cw; cy = gy + (i // cols) * ch
            cv.drawRect(skia.Rect.MakeXYWH(cx + 3, cy + 3, cw - 6, ch - 6), borda(0xFF9A8E7E, 2.0, 0.7))
            if i < n:
                kk = cl(riscos * 1.3 - i / 40.0)
                if kk > 0:
                    cv.drawLine(cx + 8, cy + 8, cx + 8 + (cw - 16) * kk, cy + 8 + (ch - 16) * kk, borda(0xFFC4352B, 5, 0.9))
                    if kk > 0.5:
                        cv.drawLine(cx + cw - 8, cy + 8, cx + cw - 8 - (cw - 16) * (kk - 0.5) * 2, cy + 8 + (ch - 16) * (kk - 0.5) * 2, borda(0xFFC4352B, 5, 0.9))


def contador(t, seq, riscos=0.0, velho=0.0, luz_tarde=0.0, zoom0=1.0, zoom1=1.12, dur=1.2, seca=0.0, sufixo=None):
    """Insert do calendário. seq = [(t_vira, dia), ...]: a folha de cima voa e revela o dia seguinte (a 1ª entrada é o
    dia já visível). velho: o papel amarelando (DIA 15); seca: parede mais quente; sufixo: texto sob o número (\"30 DIAS?\")."""
    s, cv = _sup()
    _parede(cv, t, luz_tarde, seca)
    z = zoom0 + (zoom1 - zoom0) * sv(t / max(0.1, dur))
    cv.save(); cv.translate(OW / 2, OH * 0.47); cv.scale(z, z); cv.translate(-OW / 2, -OH * 0.47)
    w, h = 640, 820; x, y = OW / 2 - w / 2, OH * 0.47 - h / 2 + 40
    cv.drawRRect(_rr(x + 16, y + 26, w, h + 30, 20), pt(0xFF000000, 0.28, MaskFilter=_blur(22)))     # sombra na parede
    papel = _mix(0xFFFBF7EE, 0xFFEBD9A6, velho)
    # dia atual e próximo
    atual = seq[0][1]; vira = None
    for i, (tv, dia) in enumerate(seq[1:], start=1):
        if t >= tv + 0.42:
            atual = dia
        elif t >= tv:
            vira = (seq[i - 1][1] if t >= tv else None, dia, (t - tv) / 0.42); break
    if vira:
        _folha(cv, x, y + 70, w, h - 70, vira[1], papel, riscos, t)
    else:
        _folha(cv, x, y + 70, w, h - 70, atual, papel, riscos, t)
    if vira:      # a folha de cima sobe girando pela borda de cima e sai voando
        de, _, k = vira; k = cl(k)
        cv.save(); cv.translate(x + w / 2, y + 70)
        sy = math.cos(math.pi * 0.95 * k); cv.translate(30 * k * k * 6, -260 * k * k); cv.rotate(-28 * k * k); cv.scale(1.0, max(-1.0, sy))
        if sy > 0:
            _folha(cv, -w / 2, 0, w, h - 70, de, papel, riscos, t)
            cv.drawRect(skia.Rect.MakeXYWH(-w / 2, 0, w, h - 70), pt(0xFF000000, 0.25 * k))
        else:
            cv.drawRRect(_rr(-w / 2, 0, w, h - 70, 18), pt(_mix(papel, 0xFFC8BCA8, 0.4)))
        cv.restore()
    # topo vermelho com espiral
    cv.drawRRect(_rr(x, y, w, 110, 18), pt(0xFFC8372D)); cv.drawRect(skia.Rect.MakeXYWH(x, y + 70, w, 40), pt(0xFFC8372D))
    for i in range(9):
        cx = x + 60 + i * (w - 120) / 8
        cv.drawCircle(cx, y + 18, 13, pt(0xFF33373F)); cv.drawRoundRect(skia.Rect.MakeXYWH(cx - 5, y + 2, 10, 44), 5, 5, pt(0xFFB9BEC6))
    cv.drawCircle(OW / 2, y - 40, 12, pt(0xFF55504A)); cv.drawLine(OW / 2, y - 40, x + w * 0.3, y + 6, borda(0xFF55504A, 3)); cv.drawLine(OW / 2, y - 40, x + w * 0.7, y + 6, borda(0xFF55504A, 3))
    if sufixo:
        k = sv((t - sufixo[1]) / 0.35)
        if k > 0:
            GF.texto_contorno(cv, sufixo[0], OW / 2 - skia.Font(ROBOTO, 150).measureText(sufixo[0]) / 2, y + h + 200, skia.Font(ROBOTO, 150 * GF.pop(k)), AMARELO, w=22)
    cv.restore()
    return GF.snap(s)


# ============================================================ a torneira em macro
def _azulejo(cv, t, ox=0.0, escuro=0.0):
    cv.drawRect(skia.Rect.MakeWH(OW, OH), pt(_mix(0xFFE9EEF0, 0xFFB9C2C6, escuro)))
    L = 230; off = ox % L
    for i in range(-1, OW // L + 2):
        cv.drawLine(i * L - off, 0, i * L - off, OH * 0.62, borda(0xFFB4BEC3, 5))
    for j in range(0, int(OH * 0.62 / L) + 1):
        cv.drawLine(0, j * L + 40, OW, j * L + 40, borda(0xFFB4BEC3, 5))
    for i in range(12):
        cv.drawCircle(_h(i, 5) * OW, _h(i, 6) * OH * 0.6, 120, pt(0xFFFFFFFF, 0.12, MaskFilter=_blur(60)))
    # bancada e cuba (embaixo)
    cv.drawRect(skia.Rect.MakeXYWH(0, OH * 0.62, OW, OH), pt(_mix(0xFFF3F1EC, 0xFFC9C3B8, escuro)))
    cv.drawOval(skia.Rect.MakeXYWH(OW * 0.06, OH * 0.66, OW * 0.88, OH * 0.4), pt(0xFFDCE2E5))
    cv.drawOval(skia.Rect.MakeXYWH(OW * 0.12, OH * 0.69, OW * 0.76, OH * 0.34), skia.Paint(AntiAlias=True, Shader=_lin(0, OH * 0.69, 0, OH, [0xFFB8C1C6, 0xFFF4F6F7])))
    cv.drawCircle(OW * 0.5, OH * 0.86, 34, pt(0xFF8E979C)); cv.drawCircle(OW * 0.5, OH * 0.86, 22, pt(0xFF51585C))


BICA = (OW * 0.56, OH * 0.47)     # ponta da bica no insert


def _torneira(cv, giro=0.0, pinga=0.0, tremor=0.0, t=0.0):
    """Bica cromada saindo da parede (esquerda) e descendo; registro em cruz em cima, girando."""
    bx, by = BICA[0] + tremor * math.sin(t * 90), BICA[1]
    p = skia.Path(); p.moveTo(-40, OH * 0.27); p.lineTo(OW * 0.36, OH * 0.27)
    p.cubicTo(OW * 0.52, OH * 0.27, bx, OH * 0.31, bx, by - 40)
    cv.drawPath(p, borda(0xFF5A6268, 120)); cv.drawPath(p, borda(0xFFAEB7BD, 100))
    cv.drawPath(p, borda(0xFFE9EEF1, 40, 0.8))
    cv.drawRRect(_rr(bx - 62, by - 60, 124, 70, 18), pt(0xFF8E989E)); cv.drawRRect(_rr(bx - 52, by - 6, 104, 22, 9), pt(0xFF454B50))
    cv.drawRRect(_rr(bx - 42, by - 52, 22, 46, 8), pt(0xFFFFFFFF, 0.5))
    # registro (cruz) sobre a base
    rx, ry = OW * 0.27, OH * 0.21
    cv.drawRect(skia.Rect.MakeXYWH(rx - 34, ry, 68, OH * 0.06), pt(0xFF9AA4AA))
    cv.save(); cv.translate(rx, ry); cv.scale(1.0, 0.42); cv.rotate(giro)
    for a in range(4):
        cv.save(); cv.rotate(a * 90); cv.drawRoundRect(skia.Rect.MakeXYWH(-20, -150, 40, 150), 20, 20, pt(0xFFC5CDD2))
        cv.drawRoundRect(skia.Rect.MakeXYWH(-10, -140, 14, 120), 7, 7, pt(0xFFFFFFFF, 0.5)); cv.restore()
    cv.drawCircle(0, 0, 46, pt(0xFFDDE3E6)); cv.drawCircle(0, 0, 28, pt(0xFF3F86C6))
    cv.restore()


def gota(cv, x, y, r, a=1.0, brilho=0.0, cor=0xFFBFE6FF):
    """Gota d'água (forma de lágrima), com reflexo; brilho > 0 = cintila como diamante."""
    p = skia.Path(); p.moveTo(x, y - 1.9 * r); p.cubicTo(x + 0.35 * r, y - 1.1 * r, x + r, y - 0.55 * r, x + r, y)
    p.arcTo(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), 0, 180, False); p.cubicTo(x - r, y - 0.55 * r, x - 0.35 * r, y - 1.1 * r, x, y - 1.9 * r)
    cv.drawPath(p, skia.Paint(AntiAlias=True, Shader=_lin(x - r, y - r, x + r, y + r, [cor, 0xFF5BA8E0]), Alphaf=a * 0.9))
    cv.drawPath(p, borda(0xFFFFFFFF, max(1.5, r * 0.08), 0.6 * a))
    cv.drawOval(skia.Rect.MakeXYWH(x - 0.55 * r, y - 0.55 * r, 0.35 * r, 0.5 * r), pt(0xFFFFFFFF, 0.85 * a))
    if brilho > 0:
        for i in range(4):
            ang = i * math.pi / 4 + 0.3 * math.sin(brilho * 3); L = r * (2.4 + 0.8 * math.sin(brilho * 5 + i))
            cv.drawLine(x - math.cos(ang) * L, y - 0.3 * r - math.sin(ang) * L, x + math.cos(ang) * L, y - 0.3 * r + math.sin(ang) * L,
                        borda(0xFFFFFFFF, max(2, r * 0.09), 0.75 * a * cl(brilho)))
        cv.drawCircle(x, y - 0.3 * r, r * 1.6, pt(0xFFFFFFFF, 0.35 * a * cl(brilho), MaskFilter=_blur(r * 0.8)))


def _escova(cv, x, y, s, ang=0.0, pasta=True):
    cv.save(); cv.translate(x, y); cv.rotate(ang); cv.scale(s, s)
    cv.drawRoundRect(skia.Rect.MakeXYWH(-520, -22, 480, 44), 22, 22, pt(0xFF2F9BD8))
    cv.drawRoundRect(skia.Rect.MakeXYWH(-500, -10, 380, 12), 6, 6, pt(0xFFFFFFFF, 0.45))
    cv.drawRoundRect(skia.Rect.MakeXYWH(-60, -26, 150, 40), 14, 14, pt(0xFF2F9BD8))
    for i in range(9):
        cv.drawRoundRect(skia.Rect.MakeXYWH(-44 + i * 14, -92, 11, 68), 4, 4, pt(0xFFF4F6F8 if i % 2 else 0xFF9BD7F5))
    if pasta:
        pp = skia.Path(); pp.moveTo(-50, -92)
        for i in range(7):
            pp.quadTo(-40 + i * 20, -130 - 12 * (i % 2), -30 + i * 20, -100)
        pp.lineTo(90, -92); pp.close()
        cv.drawPath(pp, pt(0xFFFFFFFF)); cv.drawPath(pp, borda(0xFF7FC3E8, 5, 0.7))
    cv.restore()


def _mao_concha(cv, x, y, s, pele=PELE_CAIO):
    """Mão em concha vista de lado (estilizada, sem dedos soltos): palma e quatro dedos juntos curvados."""
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    p = skia.Path(); p.moveTo(-230, -10); p.cubicTo(-170, 120, 150, 130, 220, -20); p.cubicTo(230, -60, 190, -70, 170, -30)
    p.cubicTo(110, 50, -110, 50, -170, -40); p.close()
    cv.drawPath(p, pt(pele[0])); cv.drawPath(p, borda(pele[1], 8, 0.8))
    for i in range(3):
        cv.drawArc(skia.Rect.MakeXYWH(60 + i * 40, -40, 60, 70), 200, 120, False, borda(pele[1], 5, 0.7))
    cv.drawRect(skia.Rect.MakeXYWH(-420, -60, 200, 120), pt(pele[0])); cv.drawRect(skia.Rect.MakeXYWH(-560, -70, 160, 140), pt(0xFF2F7A55))   # punho e manga
    cv.restore()


def torneira(t, modo="seca", k=1.0, zoom0=1.0, zoom1=1.15, dur=1.5, giro=0.0, escuro=0.0, poeira=0.0, agua=0.0, pinga=0.0, escova=False,
             diamante=0.0, mao=0.0):
    """Insert macro da torneira. modo: 'espera' (escova esperando), 'seca' (sopro de ar e gota que treme sem cair),
    'agua' (a água sai e escorre com brilho; mao = mão em concha), 'gota' (a última gota pendurada; diamante 0..1)."""
    s, cv = _sup()
    z = zoom0 + (zoom1 - zoom0) * sv(t / max(0.1, dur))
    cv.save(); cv.translate(BICA[0], BICA[1] + 80); cv.scale(z, z); cv.translate(-BICA[0], -BICA[1] - 80)
    _azulejo(cv, t, escuro=escuro)
    tremor = 6.0 if modo == "seca" and k > 0.5 and t < 0.5 else 0.0
    _torneira(cv, giro, t=t, tremor=tremor)
    bx, by = BICA
    if escova:
        _escova(cv, bx + 20, by + 330, 0.95, -4)
    if modo == "seca":
        # sopro: arcos claros saindo da bica e um fiapo de poeira
        for i in range(5):
            kk = ((t * 2.2 + i * 0.21) % 1.0)
            cv.drawArc(skia.Rect.MakeXYWH(bx - 50 - 70 * kk, by + 10 + 160 * kk, 100 + 140 * kk, 50), 20, 140, False, borda(0xFFFFFFFF, 6, 0.45 * (1 - kk) * k))
        for i in range(int(40 * poeira)):
            kk = ((t * 0.7 + _h(i, 2)) % 1.0)
            cv.drawCircle(bx + (_h(i, 3) - 0.5) * 220 + 60 * kk * math.sin(i), by + 30 + 420 * kk, 3 + 5 * _h(i, 4), pt(0xFFB79D7A, 0.6 * (1 - kk)))
        gy = by + 22 + 10 * math.sin(t * 22) * (1 if t < 1.2 else 0.3)
        gota(cv, bx + 3 * math.sin(t * 31), gy + 26, 22, a=k)
    if modo == "agua" and agua > 0:
        larg = 46 * agua
        p = skia.Path(); p.moveTo(bx - larg / 2, by + 10)
        for i in range(12):
            yy = by + 10 + i * 90; p.lineTo(bx - larg / 2 + 5 * math.sin(t * 20 + i), yy)
        p.lineTo(bx + larg / 2, by + 10 + 11 * 90); p.lineTo(bx + larg / 2, by + 10); p.close()
        cv.drawPath(p, skia.Paint(AntiAlias=True, Shader=_lin(bx - larg, 0, bx + larg, 0, [0xFF7FC3F0, 0xFFE8F7FF, 0xFF5AA6DE]), Alphaf=0.9))
        for i in range(10):     # brilhos correndo
            yy = by + 30 + ((t * 900 + i * 110) % 960)
            cv.drawRoundRect(skia.Rect.MakeXYWH(bx - larg * 0.2, yy, larg * 0.22, 46), 6, 6, pt(0xFFFFFFFF, 0.75))
        if mao > 0:
            _mao_concha(cv, bx + 40, by + 520, 1.0)
            for i in range(14):
                a_ = _h(i, 7) * math.pi; rr = 60 + 160 * ((t * 1.8 + _h(i, 8)) % 1.0)
                gota(cv, bx + math.cos(a_) * rr * 1.4, by + 470 - math.sin(a_) * rr * 0.6, 7 + 6 * _h(i, 9), a=0.8)
        else:
            for i in range(12):
                a_ = _h(i, 7) * math.pi; rr = 40 + 180 * ((t * 1.6 + _h(i, 8)) % 1.0)
                gota(cv, bx + math.cos(a_) * rr * 1.5, OH * 0.84 - math.sin(a_) * rr * 0.7, 6 + 6 * _h(i, 9), a=0.75)
    if modo == "gota":
        gota(cv, bx, by + 30 + 4 * math.sin(t * 3), 30, brilho=diamante * (1 + t))
    cv.restore()
    return GF.snap(s)


def estalo(cv, x, y, t, k=1.0):
    """O cano dá um estalo seco: linhas curtas de impacto em volta do ponto."""
    if k <= 0:
        return
    for i in range(10):
        a = i * 2 * math.pi / 10 + 0.2; r0 = 40 + 80 * k; r1 = r0 + 60 * (1 - k)
        cv.drawLine(x + math.cos(a) * r0, y + math.sin(a) * r0, x + math.cos(a) * r1, y + math.sin(a) * r1, borda(0xFFFFFFFF, 8, 0.9 * (1 - k)))
        cv.drawLine(x + math.cos(a) * r0, y + math.sin(a) * r0, x + math.cos(a) * r1, y + math.sin(a) * r1, borda(0xFF1F2A44, 3, 0.9 * (1 - k)))


# ============================================================ a rede de canos sob a cidade
_REDE = None


def _rede():
    """Rede de canos: tronco da estação (esquerda) e ramais para as casas; cada trecho com a ordem em que seca."""
    global _REDE
    if _REDE is None:
        tr = []
        y0 = OH * 0.62
        xs = [i * 260 for i in range(-2, 12)]
        for i in range(len(xs) - 1):          # tronco
            tr.append(((xs[i], y0), (xs[i + 1], y0), i / (len(xs) - 1), 48))
        for i, x in enumerate(xs[1:-1]):      # ramais subindo para as casas e descendo para outros bairros
            o = (i + 1) / (len(xs) - 1)
            tr.append(((x + 60, y0), (x + 60, OH * 0.36), o + 0.04, 26)); tr.append(((x + 60, OH * 0.36), (x + 160, OH * 0.36), o + 0.06, 22))
            tr.append(((x + 160, OH * 0.36), (x + 160, OH * 0.3), o + 0.08, 18))
            tr.append(((x + 130, y0), (x + 130, OH * 0.82), o + 0.05, 26)); tr.append(((x + 130, OH * 0.82), (x + 230, OH * 0.82), o + 0.07, 22))
        _REDE = tr
    return _REDE


def canos(t, k_para, desloc=0.0, cidade=True):
    """Insert azul-marinho: a rede de canos sob a cidade (silhueta das casas no alto). Trechos com ordem < k_para param
    (a água para de correr trecho a trecho, a partir da estação). desloc = travelling em px."""
    s, cv = _sup(); fundo_marinho(cv, t)
    cv.save(); cv.translate(-desloc, 0)
    if cidade:      # casas e prédios em silhueta, com caixas d'água
        for i in range(-2, 16):
            x = i * 210; w = 150 + 40 * _h(i, 1); hgt = 150 + 260 * _h(i, 2); yb = OH * 0.3
            cv.drawRect(skia.Rect.MakeXYWH(x, yb - hgt, w, hgt), pt(0xFF0F2446))
            for j in range(int(hgt / 60)):
                for m in range(2):
                    cv.drawRect(skia.Rect.MakeXYWH(x + 22 + m * 60, yb - hgt + 25 + j * 60, 30, 30), pt(0xFFFFD27A, 0.35 if (i + j + m) % 3 else 0.08))
            cv.drawRect(skia.Rect.MakeXYWH(x + w * 0.55, yb - hgt - 46, 56, 46), pt(0xFF2E5E9A))
        cv.drawRect(skia.Rect.MakeXYWH(-600, OH * 0.3, OW + 3600, 14), pt(0xFF3B2A1E))
        # terra em corte
        cv.drawRect(skia.Rect.MakeXYWH(-600, OH * 0.3 + 14, OW + 3600, OH), pt(0xFF2A1E18, 0.55))
    for (a, b, o, w) in _rede():
        cv.drawLine(a[0], a[1], b[0], b[1], borda(0xFF2F3A48, w + 14)); cv.drawLine(a[0], a[1], b[0], b[1], borda(0xFF6E7C8C, w))
        cv.drawLine(a[0], a[1] - w * 0.25, b[0], b[1] - w * 0.25, borda(0xFFB7C3CF, w * 0.2, 0.6))
    for (a, b, o, w) in _rede():
        corre = o >= k_para
        Lx, Ly = b[0] - a[0], b[1] - a[1]; L = math.hypot(Lx, Ly); n = max(1, int(L / 70))
        for i in range(n):
            f = ((i / n) + (t * 1.6 if corre else 0.0)) % 1.0
            x, y = a[0] + Lx * f, a[1] + Ly * f
            if corre:
                cv.drawCircle(x, y, w * 0.32, pt(0xFF7FE3FF, 0.9, MaskFilter=_blur(w * 0.15)))
        if not corre:   # cano seco: tom de ferrugem
            cv.drawLine(a[0], a[1], b[0], b[1], borda(0xFF8A5A3A, w * 0.5, 0.5))
    # estação de tratamento (à esquerda)
    cv.drawRoundRect(skia.Rect.MakeXYWH(-560, OH * 0.55, 300, 160), 20, 20, pt(0xFF1E4F86)); cv.drawCircle(-410, OH * 0.55 + 80, 50, pt(0xFF7FE3FF, 0.4 + 0.5 * (1 - k_para)))
    cv.restore()
    return GF.snap(s)


def caixas_dagua(t, nivel, tilt=0.0, seca=0.0):
    """Os telhados vistos do alto com caixas d'água azuis; a do meio em CORTE mostra o nível descendo (nivel 0..1)."""
    s, cv = _sup()
    cv.drawRect(skia.Rect.MakeWH(OW, OH), pt(_mix(0xFFBFD7E8, 0xFFE8C9A0, seca)))
    cv.save(); cv.translate(0, -tilt * 240)
    for j in range(6):                   # fileiras de telhados (perspectiva simples: as do fundo menores e mais claras)
        y = 200 + j * 330; esc = 0.55 + 0.11 * j; nh = 5 - j // 2
        for i in range(-1, nh + 1):
            w = OW / nh * 0.95; x = i * OW / nh + (j % 2) * w * 0.3
            hgt = 150 * esc
            p = skia.Path(); p.moveTo(x, y + hgt); p.lineTo(x + w * 0.5, y); p.lineTo(x + w, y + hgt); p.close()
            cv.drawPath(p, pt(_mix(0xFFC2623E, 0xFFB98A64, seca * 0.6)))
            for m in range(5):
                cv.drawLine(x + w * 0.1 * m + 10, y + hgt - m * hgt / 5, x + w - w * 0.1 * m - 10, y + hgt - m * hgt / 5, borda(0xFF8E3F25, 3, 0.55))
            cv.drawRect(skia.Rect.MakeXYWH(x, y + hgt, w, 160 * esc), pt(_mix(0xFFEDE3D2, 0xFFE0CDB0, seca)))
            if (i + j) % 2 == 0 and not (j == 3 and i == 1):
                cx = x + w * 0.62; cy = y + hgt * 0.35
                cv.drawRoundRect(skia.Rect.MakeXYWH(cx - 40 * esc, cy - 70 * esc, 80 * esc, 70 * esc), 10, 10, pt(0xFF2D6FB8))
                cv.drawOval(skia.Rect.MakeXYWH(cx - 44 * esc, cy - 82 * esc, 88 * esc, 22 * esc), pt(0xFF4A8BD0))
    # a caixa em corte (no meio do quadro, maior)
    cx, cy, w, h = OW * 0.5, 200 + 3 * 330 + 40, 360, 300
    cv.drawRoundRect(skia.Rect.MakeXYWH(cx - w / 2, cy - h, w, h), 26, 26, pt(0xFF2D6FB8))
    cv.drawRoundRect(skia.Rect.MakeXYWH(cx - w / 2 + 18, cy - h + 18, w - 36, h - 36), 18, 18, pt(0xFF102033))
    hh = (h - 36) * cl(nivel)
    if hh > 2:
        cv.drawRect(skia.Rect.MakeXYWH(cx - w / 2 + 18, cy - 18 - hh, w - 36, hh), skia.Paint(AntiAlias=True, Shader=_lin(0, cy - hh, 0, cy, [0xFF7FD0FF, 0xFF2D7FD0])))
        for i in range(6):
            cv.drawLine(cx - w / 2 + 30 + i * 50, cy - 18 - hh + 4 * math.sin(t * 4 + i), cx - w / 2 + 60 + i * 50, cy - 18 - hh + 4 * math.sin(t * 4 + i + 1), borda(0xFFFFFFFF, 3, 0.6))
    for i in range(5):   # marcas de nível
        yy = cy - 18 - (h - 36) * i / 4; cv.drawLine(cx + w / 2 - 50, yy, cx + w / 2 - 22, yy, borda(0xFFFFFFFF, 4, 0.7))
    cv.drawOval(skia.Rect.MakeXYWH(cx - w / 2 - 10, cy - h - 30, w + 20, 60), pt(0xFF4A8BD0))
    cv.restore()
    return GF.snap(s)


# ============================================================ o mapa do Brasil secando
_AZ = ("#3f86c6", "#24578f"); _SECO = ("#b8824e", "#7a5230")


def mapa_seco(t, ks, zoom=26.0, rachado=0.0, rotulo=None, k_rot=0.0):
    """O mapa 2.5D do EP03 (mesa inclinada): cada região vai do azul ao marrom-seco (ks: nome → 0..1)."""
    s, cv = _sup()
    M3.mar(cv, OW, OH, t, cor_a="#0b2742", cor_b="#18496e")
    antes = dict(M3.CORES)
    try:
        for n in M3.REG:
            k = cl(ks.get(n, 0.0))
            def mix(a, b):
                aa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]; bb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
                return "#%02x%02x%02x" % tuple(int(x + (y - x) * k) for x, y in zip(aa, bb))
            M3.CORES[n] = (mix(_AZ[0], _SECO[0]), mix(_AZ[1], _SECO[1]))
        regs = {n: dict(brilho=0.25 * math.sin(t * 3 + i) ** 2 * (1 - cl(ks.get(n, 0.0)))) for i, n in enumerate(M3.REG)}
        tela = M3.desenhar(cv, OW, OH, dict(zoom=zoom, centro=(M3.CB[0] + 1.5, M3.CB[1] + 1.0), inclinacao=0.35, regioes=regs, espessura=16), t)
    finally:
        M3.CORES.clear(); M3.CORES.update(antes)
    if rachado > 0:     # rachaduras escuras sobre o mapa
        for i in range(60):
            x = OW * (0.2 + 0.6 * _h(i, 1)); y = OH * (0.3 + 0.4 * _h(i, 2)); a = _h(i, 3) * 6.28; L = 30 + 60 * _h(i, 4)
            cv.drawLine(x, y, x + math.cos(a) * L * rachado, y + math.sin(a) * L * rachado, borda(0xFF3A2414, 3, 0.55 * rachado))
    if rotulo and k_rot > 0:
        GF.texto_contorno(cv, rotulo, OW / 2 - skia.Font(ROBOTO, 96).measureText(rotulo) / 2, OH * 0.18, skia.Font(ROBOTO, 96 * GF.pop(k_rot)), AMARELO, w=16)
    return GF.snap(s)


# ============================================================ o celular (apps genéricos)
def tela_noticia(cv, x, y, w, h, t, k=1.0):
    cv.drawRect(skia.Rect.MakeXYWH(x, y, w, h), pt(0xFFF6F7F9))
    cv.drawRect(skia.Rect.MakeXYWH(x, y, w, h * 0.09), pt(0xFF1F2A44))
    _txt(cv, "NOTÍCIAS", x + w * 0.06, y + h * 0.062, h * 0.04, BRANCO, centro=False)
    cv.drawRoundRect(skia.Rect.MakeXYWH(x + w * 0.06, y + h * 0.13, w * 0.3, h * 0.05), 8, 8, pt(VERMELHO))
    _txt(cv, "URGENTE", x + w * 0.21, y + h * 0.168, h * 0.032, BRANCO)
    tam = h * 0.075 * (0.9 + 0.1 * GF.pop(k)); tam = min(tam, tam * w * 0.88 / skia.Font(ROBOTO, tam).measureText("ABASTECIMENTO"))
    f = skia.Font(ROBOTO, tam)
    for i, l in enumerate(("CRISE DE", "ABASTECIMENTO")):
        cv.drawString(l, x + w * 0.06, y + h * (0.29 + i * 0.085), f, pt(0xFF15171C))
    _txt(cv, "Falta de água atinge o país", x + w * 0.06, y + h * 0.42, h * 0.03, 0xFF5A606B, fonte=NUNITO, centro=False)
    # foto da notícia: torneira seca (desenho)
    fx, fy, fw, fh = x + w * 0.06, y + h * 0.46, w * 0.88, h * 0.32
    cv.drawRoundRect(skia.Rect.MakeXYWH(fx, fy, fw, fh), 14, 14, skia.Paint(AntiAlias=True, Shader=_lin(fx, fy, fx, fy + fh, [0xFFE8C9A0, 0xFFB98A64])))
    cv.drawLine(fx + fw * 0.2, fy + fh * 0.3, fx + fw * 0.55, fy + fh * 0.3, borda(0xFF8E989E, fh * 0.12))
    cv.drawLine(fx + fw * 0.55, fy + fh * 0.3, fx + fw * 0.55, fy + fh * 0.5, borda(0xFF8E989E, fh * 0.12))
    gota(cv, fx + fw * 0.55, fy + fh * 0.66, fh * 0.06)
    for i in range(3):
        cv.drawRoundRect(skia.Rect.MakeXYWH(x + w * 0.06, y + h * (0.82 + i * 0.045), w * (0.88 - 0.2 * (i == 2)), h * 0.022), 6, 6, pt(0xFFD5D8DE))


def tela_banco(cv, x, y, w, h, t, k=1.0, saldo="R$ 1.000.000,00"):
    cv.drawRect(skia.Rect.MakeXYWH(x, y, w, h), skia.Paint(AntiAlias=True, Shader=_lin(x, y, x, y + h * 0.45, [0xFF2C2E8C, 0xFF5B3FC4])))
    cv.drawRect(skia.Rect.MakeXYWH(x, y + h * 0.45, w, h * 0.55), pt(0xFFF6F7F9))
    cv.drawCircle(x + w * 0.12, y + h * 0.07, h * 0.03, pt(BRANCO, 0.9))
    _txt(cv, "Olá!", x + w * 0.2, y + h * 0.08, h * 0.035, BRANCO, fonte=NUNITO, centro=False)
    _txt(cv, "Saldo disponível", x + w * 0.08, y + h * 0.22, h * 0.035, 0xFFD9D6FF, fonte=NUNITO, centro=False)
    f = skia.Font(ROBOTO, h * 0.085 * GF.pop(k)); ws = f.measureText(saldo); sc = min(1.0, w * 0.86 / max(1.0, ws))
    cv.save(); cv.translate(x + w * 0.08, y + h * 0.33); cv.scale(sc, sc); cv.drawString(saldo, 0, 0, f, pt(BRANCO)); cv.restore()
    for i, (nome, cor) in enumerate((("Pix", 0xFF3BB26A), ("Pagar", 0xFF3F9BE0), ("Cartões", 0xFFE5A02F), ("Extrato", 0xFF8E6BD8))):
        cx = x + w * (0.15 + i * 0.235); cy = y + h * 0.54
        cv.drawCircle(cx, cy, h * 0.04, pt(cor)); _txt(cv, nome, cx, cy + h * 0.08, h * 0.026, 0xFF33363D, fonte=NUNITO)
    for i in range(3):
        cv.drawRoundRect(skia.Rect.MakeXYWH(x + w * 0.06, y + h * (0.7 + i * 0.08), w * 0.88, h * 0.06), 10, 10, pt(0xFFE4E6EB))


def celular_insert(t, fundo, tipo="noticia", k=1.0, zoom0=1.0, zoom1=1.35, dur=1.0, crash=None, pele=PELE_CAIO, manga=0xFF2F7A55):
    """O celular erguido na mão, de frente para a câmera, sobre o fundo desfocado (a cena de onde ele veio).
    crash = (t0, fator): crash-zoom no meio da tela."""
    s, cv = _sup(cv2.GaussianBlur(fundo, (0, 0), 14) if fundo is not None else None)
    if fundo is None:
        fundo_marinho(cv, t)
    z = zoom0 + (zoom1 - zoom0) * sv(t / max(0.1, dur))
    if crash is not None and t >= crash[0]:
        z *= 1 + (crash[1] - 1) * GF.ease((t - crash[0]) / 0.18)
    cx, cy = OW * 0.5, OH * 0.5
    cv.save(); cv.translate(cx, cy + 40 * math.sin(t * 1.3)); cv.rotate(-4 + 1.5 * math.sin(t * 0.9)); cv.scale(z, z)
    w, h = 560, 1120
    # mão segurando por baixo: palma atrás da metade de baixo do aparelho, punho e manga saindo pela base do quadro
    cv.drawRect(skia.Rect.MakeXYWH(-w * 0.3, h * 0.62, w * 0.62, h * 0.9), pt(manga))
    cv.drawRoundRect(skia.Rect.MakeXYWH(-w * 0.34, h * 0.42, w * 0.68, h * 0.34), 90, 90, pt(pele[0]))
    cv.drawRoundRect(skia.Rect.MakeXYWH(-w * 0.52, h * 0.16, w * 1.04, h * 0.4), 110, 110, pt(pele[0]))
    cv.drawRoundRect(skia.Rect.MakeXYWH(-w * 0.52, h * 0.16, w * 1.04, h * 0.4), 110, 110, borda(pele[1], 6, 0.5))
    cv.drawRoundRect(_rr(-w / 2 - 14, -h / 2 - 14, w + 28, h + 28, 62).rect(), 62, 62, pt(0xFF15161A))
    cv.save(); cv.clipRRect(_rr(-w / 2, -h / 2, w, h, 50))
    (tela_noticia if tipo == "noticia" else tela_banco)(cv, -w / 2, -h / 2, w, h, t, k)
    cv.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w * 0.35, h), pt(0xFFFFFFFF, 0.06))
    cv.restore()
    cv.drawRoundRect(skia.Rect.MakeXYWH(-w * 0.6, h * 0.08, w * 0.16, h * 0.26), 46, 46, pt(pele[0]))     # polegar na lateral
    cv.drawRoundRect(skia.Rect.MakeXYWH(-w * 0.6, h * 0.08, w * 0.16, h * 0.26), 46, 46, borda(pele[1], 5, 0.6))
    for i in range(3):     # pontas dos dedos do outro lado
        cv.drawRoundRect(skia.Rect.MakeXYWH(w * 0.47, h * (0.12 + i * 0.1), w * 0.12, h * 0.085), 34, 34, pt(pele[0]))
        cv.drawRoundRect(skia.Rect.MakeXYWH(w * 0.47, h * (0.12 + i * 0.1), w * 0.12, h * 0.085), 34, 34, borda(pele[1], 4, 0.6))
    cv.restore()
    return GF.snap(s)


# ============================================================ dinheiro, preço, garrafa
def nota(cv, x, y, s, ang=0.0, a=1.0, dobra=0.0):
    """Nota de dinheiro GENÉRICA (desenho nosso): verde-azulada, '100', guilhoché abstrato, sem efígie nem texto oficial."""
    cv.save(); cv.translate(x, y); cv.rotate(ang); cv.scale(s, s * (1 - 0.35 * dobra))
    w, h = 300, 140
    cv.drawRoundRect(skia.Rect.MakeXYWH(-w / 2 + 6, -h / 2 + 8, w, h), 10, 10, pt(0xFF000000, 0.25 * a, MaskFilter=_blur(6)))
    cv.drawRoundRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), 10, 10, skia.Paint(AntiAlias=True, Shader=_lin(-w / 2, 0, w / 2, 0, [0xFF7FBFA4, 0xFF4E9C8C, 0xFF8BC7B0]), Alphaf=a))
    cv.drawRoundRect(skia.Rect.MakeXYWH(-w / 2 + 10, -h / 2 + 10, w - 20, h - 20), 6, 6, borda(0xFF2E6B5E, 3, a))
    for i in range(7):
        cv.drawOval(skia.Rect.MakeXYWH(-40 - i * 6, -40 - i * 4, 80 + i * 12, 80 + i * 8), borda(0xFF2E6B5E, 1.5, 0.5 * a))
    _txt(cv, "100", -w / 2 + 52, -h / 2 + 48, 34, 0xFF1F4A42, a=a); _txt(cv, "100", w / 2 - 52, h / 2 - 20, 34, 0xFF1F4A42, a=a)
    cv.drawCircle(70, 0, 26, pt(0xFFFFFFFF, 0.25 * a))
    cv.restore()


def etiqueta_preco(cv, x, y, s, t, seq, seta=0.0):
    """Etiqueta amarela de gôndola; seq = [(t_troca, 'R$ 4,99'), ...]: o preço vira para cima e troca; seta vermelha subindo."""
    atual, k = seq[0][1], 1.0
    for tv, v in seq[1:]:
        if t >= tv:
            atual = v; k = cl((t - tv) / 0.22)
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    w, h = 420, 220
    cv.drawRoundRect(skia.Rect.MakeXYWH(-w / 2 + 8, -h / 2 + 12, w, h), 18, 18, pt(0xFF000000, 0.3, MaskFilter=_blur(10)))
    cv.drawRoundRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), 18, 18, pt(0xFFFFD43B))
    cv.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, 46), pt(0xFFE5392F))
    _txt(cv, "OFERTA", 0, -h / 2 + 36, 34, BRANCO)
    cv.save(); cv.translate(0, 40); cv.scale(1.0, max(0.05, abs(math.cos(math.pi * (1 - k)))) if k < 1 else 1.0)
    _txt(cv, atual, 0, 30, 96 if len(atual) < 8 else 86, 0xFF1F2A44 if "4,99" in atual else 0xFFC4231B)
    cv.restore()
    cv.restore()
    if seta > 0:
        L = 260 * sv(seta); bx = x + 240 * s
        cv.drawLine(bx, y + 120 * s, bx, y + 120 * s - L, borda(0xFFE5392F, 34 * s))
        p = skia.Path(); p.moveTo(bx - 60 * s, y + 120 * s - L + 10); p.lineTo(bx, y + 120 * s - L - 80 * s); p.lineTo(bx + 60 * s, y + 120 * s - L + 10); p.close()
        cv.drawPath(p, pt(0xFFE5392F))


def garrafa(cv, x, y, h, cheia=1.0, a=1.0, ouro=0.0, ang=0.0, rotulo=True):
    """Garrafa PET de água (desenho nosso): (x, y) = base; h = altura em px."""
    cv.save(); cv.translate(x, y); cv.rotate(ang); u = h / 100.0
    corpo = skia.Path(); corpo.moveTo(-14 * u, 0); corpo.lineTo(-14 * u, -62 * u); corpo.cubicTo(-14 * u, -74 * u, -6 * u, -80 * u, -5 * u, -88 * u)
    corpo.lineTo(5 * u, -88 * u); corpo.cubicTo(6 * u, -80 * u, 14 * u, -74 * u, 14 * u, -62 * u); corpo.lineTo(14 * u, 0); corpo.close()
    cv.drawPath(corpo, pt(_mix(0xFFCFE9FA, 0xFFFFE6A0, ouro), 0.55 * a))
    if cheia > 0:
        cv.save(); cv.clipPath(corpo, doAntiAlias=True)
        cv.drawRect(skia.Rect.MakeXYWH(-15 * u, -86 * u * cheia, 30 * u, 86 * u * cheia), pt(_mix(0xFF6FB8EC, 0xFFFFC94A, ouro), 0.7 * a))
        cv.restore()
    cv.drawPath(corpo, borda(_mix(0xFF8FB8D0, 0xFFE0A83A, ouro), 1.8 * u, a))
    cv.drawRoundRect(skia.Rect.MakeXYWH(-6 * u, -98 * u, 12 * u, 10 * u), 2 * u, 2 * u, pt(_mix(0xFF2F6FD0, 0xFFE0A83A, ouro), a))
    if rotulo:
        cv.drawRect(skia.Rect.MakeXYWH(-14 * u, -46 * u, 28 * u, 18 * u), pt(_mix(0xFF2F6FD0, 0xFFE0A83A, ouro), a))
        gota(cv, 0, -36 * u, 3.2 * u, a=a, cor=0xFFFFFFFF)
    cv.drawRoundRect(skia.Rect.MakeXYWH(-10 * u, -60 * u, 4 * u, 52 * u), 2 * u, 2 * u, pt(0xFFFFFFFF, 0.55 * a))
    if ouro > 0:
        cv.drawCircle(0, -44 * u, 60 * u, pt(0xFFFFD27A, 0.35 * ouro * a, MaskFilter=_blur(30 * u)))
    cv.restore()


def vitrine_ouro(t, k=1.0, arco=0.0):
    """Insert: a última garrafa numa vitrine com cadeado, luz dourada de joia; câmera em arco lento."""
    s, cv = _sup()
    g = skia.GradientShader.MakeRadial((OW / 2, OH * 0.45), OH * 0.7, [0xFF3A2A12, 0xFF0B0805])
    cv.drawRect(skia.Rect.MakeWH(OW, OH), skia.Paint(Shader=g))
    dx = -90 * (arco - 0.5)
    cv.drawRect(skia.Rect.MakeXYWH(OW * 0.5 - 300 + dx * 0.3, 0, 600, OH * 0.7), pt(0xFFFFE2A0, 0.12, MaskFilter=_blur(60)))   # feixe
    cx, cy = OW / 2 + dx, OH * 0.62
    cv.drawRoundRect(skia.Rect.MakeXYWH(cx - 330, cy, 660, 260), 20, 20, pt(0xFF5A1E22))             # pedestal de veludo
    cv.drawOval(skia.Rect.MakeXYWH(cx - 230, cy - 40, 460, 90), pt(0xFF8E2F35))
    garrafa(cv, cx, cy + 10, 620, cheia=0.95, ouro=0.85 * k)
    GF.brilhos(cv, cx, cy - 300, 300, t, n=16, cor=0xFFFFE6A0, forca=k)
    # vidro da vitrine
    vx, vy, vw, vh = cx - 360, cy - 760, 720, 800
    cv.drawRect(skia.Rect.MakeXYWH(vx, vy, vw, vh), pt(0xFFE8F4FF, 0.06)); cv.drawRect(skia.Rect.MakeXYWH(vx, vy, vw, vh), borda(0xFFE0B860, 10, 0.9))
    for i in range(3):
        cv.drawLine(vx + 60 + i * 50 + dx * 0.5, vy + 40, vx + 220 + i * 50 + dx * 0.5, vy + vh - 40, borda(0xFFFFFFFF, 8 - 2 * i, 0.12))
    # cadeado
    lx, ly = cx + 300, cy + 20
    cv.drawArc(skia.Rect.MakeXYWH(lx - 45, ly - 70, 90, 100), 180, 180, False, borda(0xFFB8BEC6, 16))
    cv.drawRoundRect(skia.Rect.MakeXYWH(lx - 62, ly - 20, 124, 110), 16, 16, pt(0xFFE0B860)); cv.drawCircle(lx, ly + 28, 12, pt(0xFF3A2A12))
    return GF.snap(s)


# ============================================================ porta de aço, cartazes, gado, poeira
def _quad(X, nomes):
    return [X.tela(p) for p in nomes]


def porta_aco(cv, cantos, k, t=0.0, placa_txt=0.0):
    """Porta de aço de enrolar descendo: cantos = [sup_esq, sup_dir, inf_dir, inf_esq] na tela; k = quanto desceu (0..1)."""
    (ax, ay), (bx, by), (cx_, cy_), (dx, dy) = cantos
    k = cl(k)
    ex, ey = ax + (dx - ax) * k, ay + (dy - ay) * k; fx, fy = bx + (cx_ - bx) * k, by + (cy_ - by) * k
    p = skia.Path(); p.moveTo(ax, ay); p.lineTo(bx, by); p.lineTo(fx, fy); p.lineTo(ex, ey); p.close()
    cv.drawPath(p, pt(0xFF8D949A))
    n = max(2, int(28 * k))
    for i in range(n):
        f = (i + 0.5) / n
        x0, y0 = ax + (ex - ax) * f, ay + (ey - ay) * f; x1, y1 = bx + (fx - bx) * f, by + (fy - by) * f
        cv.drawLine(x0, y0, x1, y1, borda(0xFF5F666C, 3)); cv.drawLine(x0, y0 + 4, x1, y1 + 4, borda(0xFFC3C9CE, 2, 0.6))
    cv.drawLine(ex, ey, fx, fy, borda(0xFF3D4246, 10))
    if placa_txt > 0:      # cartaz FECHADO colado na porta
        mx, my = (ax + bx + ex + fx) / 4, (ay + by + ey + fy) / 4; w = abs(bx - ax) * 0.42
        cv.save(); cv.translate(mx, my); cv.rotate(-3); sc = GF.pop(placa_txt)
        cv.scale(sc, sc)
        cv.drawRect(skia.Rect.MakeXYWH(-w / 2, -w * 0.28, w, w * 0.56), pt(0xFFFBF6EA)); cv.drawRect(skia.Rect.MakeXYWH(-w / 2, -w * 0.28, w, w * 0.56), borda(0xFFC4231B, w * 0.03))
        f = skia.Font(ROBOTO, w * 0.2); tw = f.measureText("FECHADO"); cv.drawString("FECHADO", -tw / 2, w * 0.07, f, pt(0xFFC4231B))
        cv.restore()


def cartaz(cv, cantos, linhas, k=1.0, fundo=0xFFFBF6EA, cor=0xFFC4231B, a=1.0):
    """Cartaz de papel preso num quadrilátero da tela (escola, hospital), com o texto em perspectiva simples."""
    if k <= 0:
        return
    src = [skia.Point(0, 0), skia.Point(400, 0), skia.Point(400, 260), skia.Point(0, 260)]
    dst = [skia.Point(*c) for c in cantos]
    m = skia.Matrix(); m.setPolyToPoly(src, dst)
    cv.save(); cv.concat(m)
    cv.drawRect(skia.Rect.MakeXYWH(0, 0, 400, 260), pt(fundo, a * cl(k * 2)))
    cv.drawRect(skia.Rect.MakeXYWH(8, 8, 384, 244), borda(cor, 6, a * cl(k * 2)))
    for i, l in enumerate(linhas):
        f = skia.Font(ROBOTO, 74 if len(l) < 9 else 54); tw = f.measureText(l)
        cv.drawString(l, 200 - tw / 2, 110 + i * 92 - (len(linhas) - 2) * 40, f, pt(cor, a * cl(k * 2 - 0.4)))
    for xx in (18, 382):
        cv.drawCircle(xx, 18, 7, pt(0xFF888888, a))
    cv.restore()


def boi(cv, x, y, h, t=0.0, fase=0.0, cor=0xFF3A2F28, a=1.0, lado=1):
    """Silhueta de boi magro (ao longe, tom sério): (x, y) = chão; h = altura do lombo em px; a cabeça baixa e sobe devagar."""
    u = h / 100.0; cv.save(); cv.translate(x, y); cv.scale(lado, 1)
    p = pt(cor, a)
    cab = 10 * math.sin(t * 0.8 + fase)
    corpo = skia.Path(); corpo.moveTo(-60 * u, -96 * u); corpo.cubicTo(-30 * u, -110 * u, 30 * u, -106 * u, 56 * u, -98 * u)
    corpo.cubicTo(66 * u, -80 * u, 62 * u, -58 * u, 52 * u, -52 * u); corpo.lineTo(-56 * u, -54 * u); corpo.cubicTo(-70 * u, -64 * u, -70 * u, -88 * u, -60 * u, -96 * u); corpo.close()
    cv.drawPath(corpo, p)
    for i, lx in enumerate((-50, -38, 38, 50)):
        cv.drawLine(lx * u, -58 * u, (lx + 2 * math.sin(t + i)) * u, 0, borda(cor, 7 * u, a))
    cv.save(); cv.translate(56 * u, -94 * u); cv.rotate(30 + cab)
    cv.drawRoundRect(skia.Rect.MakeXYWH(0, -10 * u, 40 * u, 22 * u), 8 * u, 8 * u, p)
    cv.drawRoundRect(skia.Rect.MakeXYWH(30 * u, -8 * u, 22 * u, 30 * u), 8 * u, 8 * u, p)
    cv.drawLine(36 * u, -8 * u, 46 * u, -22 * u, borda(cor, 4 * u, a))
    cv.restore()
    cv.drawLine(-62 * u, -90 * u, -70 * u, -50 * u, borda(cor, 3 * u, a))
    cv.restore()


def poeira(cv, t, k=1.0, n=70, semente=5, cor=0xFFE8D2A8, vento=1.0):
    """Poeira seca no ar, pegando a luz (cenário vivo do calor)."""
    if k <= 0:
        return
    for i in range(n):
        x = (_h(i, semente) * OW + t * 40 * vento * (0.4 + _h(i, semente + 1))) % OW
        y = (_h(i, semente + 2) * OH + 18 * math.sin(t * 0.7 + i)) % OH
        r = 1.5 + 4 * _h(i, semente + 3)
        cv.drawCircle(x, y, r, pt(cor, 0.35 * k * (0.4 + 0.6 * _h(i, 9)), MaskFilter=_blur(r * 0.8)))


def calor(img, t, k=1.0):
    """Ar tremendo de calor perto do chão (refração leve)."""
    if k <= 0:
        return img
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    amp = 3.0 * k * np.clip((yy / h - 0.45) / 0.55, 0, 1)
    mx = xx + amp * np.sin(yy * 0.05 + t * 6.0); my = yy + 0.5 * amp * np.sin(xx * 0.03 + t * 4.0)
    return cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def lembranca(img, k=1.0):
    """A lembrança da descarga: mais clara e saturada, borda suave clara (diferente do âmbar da minissérie)."""
    if k <= 0:
        return img
    f = img.astype(np.float32) / 255.0
    g = f.mean(axis=2, keepdims=True); f = g + (f - g) * (1 + 0.35 * k); f = f * (1 + 0.12 * k) + 0.04 * k
    h, w = f.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    m = np.clip((r - 0.75) / 0.35, 0, 1)[..., None] * k
    f = f * (1 - 0.8 * m) + 0.97 * 0.8 * m
    return (np.clip(f, 0, 1) * 255).astype(np.uint8)


def secar(img, k):
    """Tom seco: menos cor, mais quente (DIA 15 → DIA 30)."""
    if k <= 0:
        return img
    f = img.astype(np.float32); g = f.mean(axis=2, keepdims=True); f = g + (f - g) * (1 - 0.35 * k)
    f[..., 0] *= 1 + 0.06 * k; f[..., 2] *= 1 - 0.08 * k
    return np.clip(f, 0, 255).astype(np.uint8)


def faixa(cv, linhas, k, y=0.2, cor=AMARELO, tam=104):
    """Título grande no alto (MILHÕES DE PESSOAS SEM ÁGUA)."""
    if k <= 0:
        return
    s = GF.pop(k)
    for i, l in enumerate(linhas):
        f = skia.Font(ROBOTO, tam * s); w = f.measureText(l)
        GF.texto_contorno(cv, l, OW / 2 - w / 2, OH * y + i * tam * 1.05 * s, f, cor if i == 0 else BRANCO, w=tam * 0.16)


def selo_30(cv, x, y, k, t=0.0):
    """Selo final '30 DIAS?' ao lado do rosto: mini calendário com o número e o ponto de interrogação."""
    if k <= 0:
        return
    s = GF.pop(k) * (1 + 0.02 * math.sin(t * 3))
    cv.save(); cv.translate(x, y); cv.scale(s, s); cv.rotate(4)
    cv.drawRoundRect(skia.Rect.MakeXYWH(-170 + 8, -150 + 12, 340, 320), 26, 26, pt(0xFF000000, 0.35, MaskFilter=_blur(12)))
    cv.drawRoundRect(skia.Rect.MakeXYWH(-170, -150, 340, 320), 26, 26, pt(0xFFFBF7EE))
    cv.drawRoundRect(skia.Rect.MakeXYWH(-170, -150, 340, 80), 26, 26, pt(0xFFC8372D)); cv.drawRect(skia.Rect.MakeXYWH(-170, -100, 340, 30), pt(0xFFC8372D))
    _txt(cv, "DIAS", 0, -88, 50, BRANCO)
    _txt(cv, "30", 0, 110, 190, 0xFFD23A2E)
    cv.restore()
    f = skia.Font(ROBOTO, 260 * s); GF.texto_contorno(cv, "?", x + 170 * s, y + 120 * s, f, AMARELO, w=30 * s)


# ============================================================ a gota que mantém a sociedade
ICONES = ("milho", "cruz", "energia", "fabrica")


def _icone(cv, tipo, x, y, r, k, t):
    if k <= 0.01:
        cv.drawCircle(x, y, r, pt(0xFF1B2B44)); cv.drawCircle(x, y, r, borda(0xFF3C5476, 5)); a = 0.35
    else:
        cv.drawCircle(x, y, r * 1.5, pt(0xFF7FE3FF, 0.35 * k, MaskFilter=_blur(r * 0.6)))
        cv.drawCircle(x, y, r, pt(_mix(0xFF1B2B44, 0xFFF4FBFF, k))); cv.drawCircle(x, y, r, borda(0xFF7FE3FF, 6, 0.8 + 0.2 * k)); a = 1.0
    c = _mix(0xFF3C5476, 0xFF1F2A44, k)
    if tipo == "milho":
        cv.drawOval(skia.Rect.MakeXYWH(x - r * 0.22, y - r * 0.6, r * 0.44, r * 1.1), pt(_mix(0xFF4A5A72, 0xFFF2C14E, k), a))
        for i in range(5):
            cv.drawLine(x - r * 0.18, y - r * 0.45 + i * r * 0.2, x + r * 0.18, y - r * 0.45 + i * r * 0.2, borda(c, 3, a * 0.6))
        cv.drawLine(x, y + r * 0.5, x - r * 0.35, y - r * 0.1, borda(_mix(0xFF3C5476, 0xFF3BB26A, k), r * 0.12, a))
        cv.drawLine(x, y + r * 0.5, x + r * 0.35, y - r * 0.05, borda(_mix(0xFF3C5476, 0xFF3BB26A, k), r * 0.12, a))
    elif tipo == "cruz":
        cc = _mix(0xFF3C5476, 0xFF2FB36A, k)
        cv.drawRect(skia.Rect.MakeXYWH(x - r * 0.18, y - r * 0.55, r * 0.36, r * 1.1), pt(cc, a)); cv.drawRect(skia.Rect.MakeXYWH(x - r * 0.55, y - r * 0.18, r * 1.1, r * 0.36), pt(cc, a))
    elif tipo == "energia":
        cv.drawRect(skia.Rect.MakeXYWH(x - r * 0.6, y + r * 0.05, r * 1.2, r * 0.45), pt(c, a))   # barragem
        for i in range(3):
            cv.drawLine(x - r * 0.4 + i * r * 0.4, y + r * 0.1, x - r * 0.4 + i * r * 0.4, y + r * 0.45, borda(_mix(0xFF3C5476, 0xFF7FE3FF, k), 4, a))
        p = skia.Path(); p.moveTo(x + r * 0.1, y - r * 0.7); p.lineTo(x - r * 0.22, y - r * 0.05); p.lineTo(x + r * 0.02, y - r * 0.05); p.lineTo(x - r * 0.12, y + r * 0.02)
        p.lineTo(x + r * 0.3, y - r * 0.35); p.lineTo(x + r * 0.05, y - r * 0.35); p.close(); cv.drawPath(p, pt(_mix(0xFF3C5476, 0xFFFFC21F, k), a))
    elif tipo == "fabrica":
        cv.drawRect(skia.Rect.MakeXYWH(x - r * 0.6, y - r * 0.05, r * 1.1, r * 0.55), pt(c, a)); cv.drawRect(skia.Rect.MakeXYWH(x + r * 0.25, y - r * 0.6, r * 0.2, r * 0.6), pt(c, a))
        cv.save(); cv.translate(x - r * 0.1, y - r * 0.25); cv.rotate(t * 90 * k)
        for i in range(8):
            cv.rotate(45); cv.drawRect(skia.Rect.MakeXYWH(-r * 0.06, -r * 0.33, r * 0.12, r * 0.12), pt(_mix(0xFF3C5476, 0xFFE5A02F, k), a))
        cv.drawCircle(0, 0, r * 0.24, pt(_mix(0xFF3C5476, 0xFFE5A02F, k), a)); cv.drawCircle(0, 0, r * 0.1, pt(0xFF1B2B44, a)); cv.restore()


_GOTA_REDE = None


def _gota_raizes():
    global _GOTA_REDE
    if _GOTA_REDE is None:
        rng = np.random.default_rng(13); seg = []

        def ramo(x, y, ang, L, n, o):
            if n == 0 or L < 20:
                return
            x2, y2 = x + math.cos(ang) * L, y + math.sin(ang) * L; seg.append((x, y, x2, y2, o, max(3, n * 3)))
            for _ in range(2):
                ramo(x2, y2, ang + rng.uniform(-0.8, 0.8), L * rng.uniform(0.6, 0.8), n - 1, o + 0.12)
        for i in range(6):
            ramo(0, 0, i * math.pi / 3 + 0.4, 160, 5, 0.0)
        _GOTA_REDE = seg
    return _GOTA_REDE


ICONE_POS = {"milho": (-330, -330), "cruz": (330, -330), "energia": (-330, 330), "fabrica": (330, 330)}


def gota_rede(t, zoom=1.0, k_raiz=0.0, k_cidade=0.0, icones=None, k_apaga=0.0, k_vazia=0.0, torneira_k=0.0, gota_y=0.0, fio=0.0):
    """Insert azul-marinho. torneira_k: a torneira no alto e a gota saindo (gota_y px abaixo da bica, parada no ar).
    zoom: aproximação até a gota (mergulho > 3 = estamos dentro dela). k_raiz: canos se espalham como raízes; k_cidade: os
    canos acendem e desenham prédios; icones: {nome: k}; k_apaga: canos apagando de dentro para fora; k_vazia: a gota esvazia."""
    s, cv = _sup(); fundo_marinho(cv, t, n=26)
    icones = icones or {}
    cx, cy = OW / 2, OH * 0.47
    cv.save(); cv.translate(cx, cy); cv.scale(zoom, zoom)
    if torneira_k > 0:
        cv.save(); cv.translate(0, -560 - gota_y)
        p = skia.Path(); p.moveTo(-700, -260); p.lineTo(-180, -260); p.cubicTo(-40, -260, 0, -200, 0, -60)
        cv.drawPath(p, borda(0xFF5A6268, 110, torneira_k)); cv.drawPath(p, borda(0xFFAEB7BD, 90, torneira_k)); cv.drawPath(p, borda(0xFFE9EEF1, 30, 0.7 * torneira_k))
        cv.drawRRect(_rr(-58, -80, 116, 64, 16), pt(0xFF8E989E, torneira_k))
        cv.restore()
    R = 300.0
    # a gota grande (contorno com brilho)
    p = skia.Path(); p.moveTo(0, -R * 1.85); p.cubicTo(R * 0.35, -R * 1.1, R, -R * 0.55, R, 0); p.arcTo(skia.Rect.MakeXYWH(-R, -R, 2 * R, 2 * R), 0, 180, False)
    p.cubicTo(-R, -R * 0.55, -R * 0.35, -R * 1.1, 0, -R * 1.85)
    cv.drawPath(p, pt(0xFF7FE3FF, 0.18 * (1 - k_vazia), MaskFilter=_blur(40)))
    cv.save(); cv.clipPath(p, doAntiAlias=True)
    cv.drawRect(skia.Rect.MakeXYWH(-R, -R * 1.9 + 2.9 * R * k_vazia, 2 * R, 2.9 * R), skia.Paint(AntiAlias=True, Shader=_lin(-R, -R, R, R, [0xFF4BA3E6, 0xFF1C5DA8]), Alphaf=0.85))
    cv.restore()
    cv.drawPath(p, borda(0xFFBFE9FF, 8, 0.9)); cv.drawOval(skia.Rect.MakeXYWH(-R * 0.6, -R * 0.6, R * 0.35, R * 0.5), pt(0xFFFFFFFF, 0.6 * (1 - k_vazia)))
    # raízes / canos (do centro da gota para fora); apagam de dentro para fora
    if k_raiz > 0:
        for (x0, y0, x1, y1, o, w) in _gota_raizes():
            if o > k_raiz * 0.75:
                continue
            f = cl((k_raiz * 0.75 - o) / 0.12)
            xa, ya = x0 * 1.5, y0 * 1.5; xb, yb = xa + (x1 - x0) * 1.5 * f, ya + (y1 - y0) * 1.5 * f
            aceso = k_cidade * (1 if o / 0.75 >= k_apaga else 0)
            cv.drawLine(xa, ya, xb, yb, borda(_mix(0xFF3C6E9E, 0xFF7FE3FF, aceso), w * 1.6 + 3))
            if aceso > 0:
                cv.drawLine(xa, ya, xb, yb, borda(0xFFFFFFFF, w * 0.5, 0.6 * aceso))
        if k_cidade > 0:     # prédios desenhados pelos canos acesos (contornos)
            for i in range(9):
                bx = -520 + i * 130; hgt = 160 + 220 * _h(i, 4); a = k_cidade * (1 - cl(k_apaga * 1.4 - i / 12))
                cv.drawRect(skia.Rect.MakeXYWH(bx, 520 - hgt, 100, hgt), borda(0xFF7FE3FF, 4, 0.55 * a))
                for j in range(int(hgt / 50)):
                    cv.drawRect(skia.Rect.MakeXYWH(bx + 20, 520 - hgt + 15 + j * 50, 22, 22), pt(0xFFFFE6A0, 0.4 * a))
        for nome, (ix, iy) in ICONE_POS.items():
            k_ = icones.get(nome)
            if k_ is None:
                continue
            cv.drawLine(ix * 0.45, iy * 0.45, ix, iy, borda(_mix(0xFF3C6E9E, 0xFF7FE3FF, k_), 10))
            _icone(cv, nome, ix, iy, 92 * (0.9 + 0.1 * GF.pop(cl(k_ * 2))), k_, t)
    if fio > 0:
        pass
    cv.restore()
    return GF.snap(s)


def terra(t, k=1.0, zoom=1.0):
    """A Terra no espaço, azul: oceano com nuvens em espiral e a América do Sul em destaque (o contorno do Brasil do EP03)."""
    s, cv = _sup()
    cv.drawRect(skia.Rect.MakeWH(OW, OH), pt(0xFF02040A))
    for i in range(220):
        cv.drawCircle(_h(i, 1) * OW, _h(i, 2) * OH, 0.8 + 1.8 * _h(i, 3), pt(0xFFFFFFFF, 0.3 + 0.6 * _h(i, 4)))
    R = 420 * zoom; cx, cy = OW / 2, OH * 0.48
    cv.drawCircle(cx, cy, R * 1.08, pt(0xFF5FB8FF, 0.35, MaskFilter=_blur(R * 0.08)))
    cv.save(); cv.clipPath(skia.Path().addCircle(cx, cy, R), doAntiAlias=True)
    cv.drawCircle(cx, cy, R, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((cx - R * 0.35, cy - R * 0.35), R * 1.5, [0xFF3F9BE0, 0xFF1A4F9A, 0xFF071A3A])))
    # o Brasil (e um continente sugerido em volta) girando devagar
    b = M3.BRASIL.computeTightBounds(); bw = b.width(); bh = b.height()
    cv.save(); cv.translate(cx - R * 0.05 + 40 * math.sin(t * 0.1) - t * 8, cy + R * 0.12); sc = R * 0.75 / max(bw, bh); cv.scale(sc, sc); cv.translate(-b.centerX(), -b.centerY())
    cv.drawPath(M3.BRASIL, pt(0xFF4E9A5A)); cv.drawPath(M3.BRASIL, borda(0xFF2F6B3A, 0.12))
    cv.restore()
    for i in range(16):    # nuvens
        a = _h(i, 5) * 6.28 + t * 0.03; rr = R * (0.2 + 0.75 * _h(i, 6))
        x = cx + math.cos(a) * rr; y = cy + math.sin(a) * rr * 0.9
        cv.drawOval(skia.Rect.MakeXYWH(x - 90, y - 18, 180 + 100 * _h(i, 7), 36), pt(0xFFFFFFFF, 0.55, MaskFilter=_blur(10)))
    cv.drawCircle(cx + R * 0.35, cy + R * 0.3, R * 1.05, pt(0xFF000000, 0.45, MaskFilter=_blur(R * 0.3)))     # terminador (noite)
    cv.restore()
    return GF.snap(s)


def cofrinho(cv, x, y, s, t, k_moedas=0.0):
    """Cofrinho de porquinho genérico com moedas caindo pela fenda."""
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    cv.drawOval(skia.Rect.MakeXYWH(-160, -110, 320, 220), pt(0xFFF39AB0)); cv.drawOval(skia.Rect.MakeXYWH(-160, -110, 320, 220), borda(0xFFC9627E, 8))
    cv.drawOval(skia.Rect.MakeXYWH(130, -40, 70, 60), pt(0xFFF7B2C4)); cv.drawCircle(152, -12, 7, pt(0xFFC9627E)); cv.drawCircle(178, -12, 7, pt(0xFFC9627E))
    cv.drawCircle(80, -50, 9, pt(0xFF3A2A2A))
    for lx in (-100, -40, 40, 100):
        cv.drawRoundRect(skia.Rect.MakeXYWH(lx - 18, 90, 36, 50), 10, 10, pt(0xFFF39AB0))
    cv.drawRoundRect(skia.Rect.MakeXYWH(-50, -118, 100, 16), 8, 8, pt(0xFF8E3A50))
    cv.restore()
    for i in range(6):
        f = (k_moedas * 3 - i * 0.4)
        if 0 < f < 1:
            yy = y - 420 * s * (1 - f) - 118 * s
            cv.drawOval(skia.Rect.MakeXYWH(x - 30 * s, yy - 30 * s, 60 * s, 60 * s * abs(math.cos(t * 8 + i)) + 4), pt(0xFFFFC94A))
            cv.drawOval(skia.Rect.MakeXYWH(x - 30 * s, yy - 30 * s, 60 * s, 60 * s * abs(math.cos(t * 8 + i)) + 4), borda(0xFFB8862A, 4))


def carteira(cv, x, y, s, abre=1.0):
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    cv.drawRoundRect(skia.Rect.MakeXYWH(-180, -90, 360, 180), 20, 20, pt(0xFF6B3E23)); cv.drawRoundRect(skia.Rect.MakeXYWH(-180, -90, 360, 180), 20, 20, borda(0xFF4A2A16, 6))
    cv.drawLine(-170, -60 * abre, 170, -60 * abre, borda(0xFF8A5634, 5)); cv.restore()


# ============================================================ objetos presos à mão (pega pela ALÇA)
def balde_mao(cor=0xFF3F86C6, agua=0.0, esc=1.0):
    """Balde pendurado pela alça: a mão segura o meio da alça; o balde fica embaixo, balançando de leve."""
    def f(cv, mx, my, u, dr):
        h = 0.32 * u * esc; w = 0.3 * u * esc
        cv.drawArc(skia.Rect.MakeXYWH(mx - w * 0.55, my - 0.02 * u, w * 1.1, h * 0.75), 180, -180, False, borda(0xFF5A5F66, 0.018 * u))
        top = my + h * 0.32
        p = skia.Path(); p.moveTo(mx - w / 2, top); p.lineTo(mx + w / 2, top); p.lineTo(mx + w * 0.38, top + h); p.lineTo(mx - w * 0.38, top + h); p.close()
        cv.drawPath(p, pt(cor)); cv.drawPath(p, borda(_mix(cor, 0xFF000000, 0.35), 0.012 * u))
        cv.drawOval(skia.Rect.MakeXYWH(mx - w / 2, top - 0.03 * u, w, 0.06 * u), pt(_mix(cor, 0xFF000000, 0.25)))
        if agua > 0:
            cv.drawOval(skia.Rect.MakeXYWH(mx - w * 0.44, top - 0.02 * u + h * (1 - agua) * 0.3, w * 0.88, 0.045 * u), pt(0xFF7FC3F0, 0.9))
        cv.drawRect(skia.Rect.MakeXYWH(mx - w * 0.42, top + h * 0.35, w * 0.12, h * 0.5), pt(0xFFFFFFFF, 0.25))
    return f


def galao_mao(cheio=0.0, esc=1.0):
    """Galão de 20 L azul segurado pela alça de cima."""
    def f(cv, mx, my, u, dr):
        w, h = 0.3 * u * esc, 0.42 * u * esc; x0 = mx - w / 2; y0 = my + 0.04 * u
        cv.drawRoundRect(skia.Rect.MakeXYWH(x0, y0, w, h), 0.05 * u, 0.05 * u, pt(0xFF3E7FC1, 0.92))
        if cheio > 0:
            cv.drawRect(skia.Rect.MakeXYWH(x0 + 0.02 * u, y0 + h * (1 - cheio * 0.9), w - 0.04 * u, h * cheio * 0.9 - 0.02 * u), pt(0xFF9ED8FF, 0.45))
        cv.drawRoundRect(skia.Rect.MakeXYWH(x0, y0, w, h), 0.05 * u, 0.05 * u, borda(0xFF2A5E94, 0.012 * u))
        cv.drawRoundRect(skia.Rect.MakeXYWH(mx - 0.06 * u, my - 0.03 * u, 0.12 * u, 0.09 * u), 0.03 * u, 0.03 * u, borda(0xFF2A5E94, 0.022 * u))
        cv.drawRoundRect(skia.Rect.MakeXYWH(x0 + w * 0.65, y0 - 0.04 * u, 0.06 * u, 0.05 * u), 0.01 * u, 0.01 * u, pt(0xFF1E3F66))
        cv.drawRect(skia.Rect.MakeXYWH(x0 + w * 0.12, y0 + h * 0.15, w * 0.1, h * 0.7), pt(0xFFFFFFFF, 0.2))
    return f


def garrafa_mao(cheia=0.0, ang=0.0, esc=1.0):
    """Garrafa PET segurada pelo meio (a mão cobre a cintura da garrafa)."""
    def f(cv, mx, my, u, dr):
        garrafa(cv, mx, my + 0.12 * u * esc, 0.3 * u * esc, cheia=cheia, ang=ang * dr)
    return f


def escova_mao(ang=-60.0, esc=1.0):
    def f(cv, mx, my, u, dr):
        _escova(cv, mx, my, 0.0003 * u * esc, ang * dr, pasta=True)      # escova de ~18 cm (u = px por metro)
    return f


def panela_mao(esc=1.0):
    def f(cv, mx, my, u, dr):
        w = 0.34 * u * esc; h = 0.18 * u * esc
        cv.drawLine(mx, my, mx + dr * 0.16 * u, my + 0.06 * u, borda(0xFF2B2D33, 0.03 * u))
        x0 = mx + dr * 0.16 * u - (w if dr < 0 else 0)
        cv.drawRoundRect(skia.Rect.MakeXYWH(x0, my + 0.03 * u, w, h), 0.03 * u, 0.03 * u, pt(0xFFA9B0B6))
        cv.drawOval(skia.Rect.MakeXYWH(x0, my + 0.01 * u, w, 0.05 * u), pt(0xFF6E757B))
    return f


def banheirinha(cv, x, y, u):
    """Banheirinha de bebê (plástico rosa), carregada no colo (desenhada diante do peito, as mãos nas bordas)."""
    w, h = 0.62 * u, 0.24 * u
    p = skia.Path(); p.moveTo(x - w / 2, y - h / 2); p.lineTo(x + w / 2, y - h / 2); p.lineTo(x + w * 0.42, y + h / 2); p.lineTo(x - w * 0.42, y + h / 2); p.close()
    cv.drawPath(p, pt(0xFFF3A6C2)); cv.drawOval(skia.Rect.MakeXYWH(x - w / 2, y - h / 2 - 0.03 * u, w, 0.07 * u), pt(0xFFD9809F))


def vaso_planta(cv, x, y, u):
    w, h = 0.22 * u, 0.22 * u
    p = skia.Path(); p.moveTo(x - w / 2, y - h); p.lineTo(x + w / 2, y - h); p.lineTo(x + w * 0.36, y); p.lineTo(x - w * 0.36, y); p.close()
    cv.drawPath(p, pt(0xFFB8613A)); cv.drawRect(skia.Rect.MakeXYWH(x - w * 0.55, y - h - 0.03 * u, w * 1.1, 0.04 * u), pt(0xFFA0522D))


def jato_mangueira(cv, a, b, t, k=1.0, larg=10.0):
    """Jato d'água da mangueira de a até b (tela), com brilho e respingos."""
    if k <= 0:
        return
    mx, my = (a[0] + b[0]) / 2, min(a[1], b[1]) - 30
    p = skia.Path(); p.moveTo(*a); p.quadTo(mx, my, b[0], b[1])
    cv.drawPath(p, borda(0xFF7FC3F0, larg * k, 0.85)); cv.drawPath(p, borda(0xFFFFFFFF, larg * 0.35 * k, 0.8))
    for i in range(16):
        aa = _h(i, 3) * math.pi; rr = 10 + 70 * ((t * 2.2 + _h(i, 4)) % 1.0)
        gota(cv, b[0] + math.cos(aa) * rr, b[1] - math.sin(aa) * rr * 0.8, 3 + 3 * _h(i, 5), a=0.8 * k)
    GF.brilhos(cv, b[0], b[1] - 20, 60, t, n=6, cor=0xFFFFFFFF, forca=0.8 * k)


# ============================================================ inserts macro do dia a dia
def _fundo_ban(cv, t, desfoque=True):
    """Azulejo do banheiro desfocado ao fundo (os inserts de perto)."""
    s2 = skia.Surface(OW, OH); c2 = s2.getCanvas(); _azulejo(c2, t)
    img = GF.snap(s2)
    if desfoque:
        img = cv2.GaussianBlur(img, (0, 0), 18)
    cv.drawImage(GF.skimg(img), 0, 0)


def _caneca(cv, x, y, s, ang=0.0, cor=0xFFE5A02F):
    cv.save(); cv.translate(x, y); cv.rotate(ang); cv.scale(s, s)
    cv.drawRoundRect(skia.Rect.MakeXYWH(-110, -150, 220, 300), 24, 24, pt(cor)); cv.drawRoundRect(skia.Rect.MakeXYWH(-110, -150, 220, 300), 24, 24, borda(_mix(cor, 0xFF000000, 0.3), 6))
    cv.drawOval(skia.Rect.MakeXYWH(-110, -172, 220, 46), pt(_mix(cor, 0xFF000000, 0.35)))
    cv.drawArc(skia.Rect.MakeXYWH(90, -90, 110, 150), -90, 180, False, borda(cor, 26))
    cv.drawRoundRect(skia.Rect.MakeXYWH(-90, -120, 26, 230), 12, 12, pt(0xFFFFFFFF, 0.3))
    cv.restore()


def _agua_sup(cv, x, y, w, h, t, ondas=0.0):
    cv.drawOval(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), skia.Paint(AntiAlias=True, Shader=_lin(x - w / 2, y, x + w / 2, y, [0xFF4C9BD8, 0xFF9ED8FF, 0xFF3F86C6])))
    for i in range(3):
        k = (ondas - i * 0.3)
        if 0 < k < 1.2:
            cv.drawOval(skia.Rect.MakeXYWH(x - w * 0.4 * k, y - h * 0.4 * k, w * 0.8 * k, h * 0.8 * k), borda(0xFFFFFFFF, 5, 0.7 * (1 - k / 1.2)))


def macro_caneca(t, k_gota, zoom0=1.0, zoom1=1.2, dur=3.0):
    """Macro: a caneca inclinada deixa escorrer UMA gota até a bacia; a gota desacelera (câmera lenta) e faz o anel na água."""
    s, cv = _sup(); _fundo_ban(cv, t)
    z = zoom0 + (zoom1 - zoom0) * sv(t / dur)
    cv.save(); cv.translate(OW / 2, OH * 0.55); cv.scale(z, z); cv.translate(-OW / 2, -OH * 0.55)
    # bacia embaixo (vista de cima, em perspectiva)
    cv.drawOval(skia.Rect.MakeXYWH(OW * 0.08, OH * 0.66, OW * 0.84, OH * 0.26), pt(0xFFE8A33A)); cv.drawOval(skia.Rect.MakeXYWH(OW * 0.13, OH * 0.69, OW * 0.74, OH * 0.2), pt(0xFFB8761E))
    _agua_sup(cv, OW * 0.5, OH * 0.81, OW * 0.5, OH * 0.07, t, ondas=max(0.0, (k_gota - 1.0) * 2.2))
    _caneca(cv, OW * 0.42, OH * 0.3, 1.3, ang=-58)
    bx, by = OW * 0.58, OH * 0.37
    if k_gota < 1.0:
        yy = by + (OH * 0.8 - by) * (k_gota ** 1.6)
        gota(cv, bx, yy, 26 * (0.9 + 0.2 * min(1, k_gota * 4)), brilho=0.4)
    cv.restore()
    return GF.snap(s)


def caixa_acoplada(t, k_dedo, nivel=0.12):
    """Gag da descarga: a caixa acoplada em corte quase sem água; o dedo encosta no botão e recua."""
    s, cv = _sup(); _fundo_ban(cv, t)
    x, y, w, h = OW * 0.18, OH * 0.3, OW * 0.64, OH * 0.38
    cv.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), 40, 40, pt(0xFFF6F6F2)); cv.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), 40, 40, borda(0xFFC9CDD0, 8))
    cv.drawRoundRect(skia.Rect.MakeXYWH(x + 40, y + 70, w - 80, h - 110), 26, 26, pt(0xFF27313C))      # corte
    hh = (h - 110) * nivel
    cv.drawRect(skia.Rect.MakeXYWH(x + 40, y + h - 40 - hh, w - 80, hh), skia.Paint(AntiAlias=True, Shader=_lin(0, y + h - 40 - hh, 0, y + h - 40, [0xFF7FD0FF, 0xFF2D7FD0])))
    cv.drawLine(x + w * 0.7, y + 70, x + w * 0.7, y + h - 80, borda(0xFF9AA4AA, 16)); cv.drawCircle(x + w * 0.7, y + h * 0.45, 46, pt(0xFFE8E8E8))   # boia
    cv.drawRoundRect(skia.Rect.MakeXYWH(x - 10, y - 50, w + 20, 70), 26, 26, pt(0xFFFFFFFF))     # tampa
    bxx, byy = OW * 0.5, y - 50
    cv.drawOval(skia.Rect.MakeXYWH(bxx - 90, byy - 22, 180, 44), pt(0xFFC9CDD0)); cv.drawOval(skia.Rect.MakeXYWH(bxx - 76, byy - 26 + 8 * k_dedo, 152, 36), pt(0xFFE9ECEE))
    # o dedo indicador vindo de cima
    dy = -260 + 240 * k_dedo
    cv.drawRoundRect(skia.Rect.MakeXYWH(bxx - 46, byy - 560 + dy, 92, 560), 46, 46, pt(PELE_CAIO[0])); cv.drawRoundRect(skia.Rect.MakeXYWH(bxx - 46, byy - 560 + dy, 92, 560), 46, 46, borda(PELE_CAIO[1], 6, 0.6))
    cv.drawRoundRect(skia.Rect.MakeXYWH(bxx - 30, byy - 70 + dy, 60, 46), 18, 18, pt(0xFFF7D2B4))    # unha
    _txt(cv, "?", OW * 0.84, OH * 0.27, 160 * cl(k_dedo * 3 - 1.5), AMARELO, contorno=(ESCURO, 14), a=cl(k_dedo * 3 - 1.5))
    return GF.snap(s)


def roupa_bacia(t, k=1.0):
    """Rajada: as mãos esfregam a camiseta numa bacia rasa, com espuma (vista de cima)."""
    s, cv = _sup()
    cv.drawRect(skia.Rect.MakeWH(OW, OH), skia.Paint(Shader=_lin(0, 0, 0, OH, [0xFFC9A57E, 0xFFAE8A66])))
    for i in range(14):
        cv.drawLine(0, i * 150, OW, i * 150 + 20, borda(0xFF9C7A58, 4, 0.5))
    cx, cy = OW / 2, OH * 0.55
    cv.drawOval(skia.Rect.MakeXYWH(cx - 470, cy - 360, 940, 720), pt(0xFF3F86C6)); cv.drawOval(skia.Rect.MakeXYWH(cx - 420, cy - 320, 840, 640), pt(0xFF2D6FB8))
    _agua_sup(cv, cx, cy, 760, 560, t)
    off = 40 * math.sin(t * 9)
    p = skia.Path(); p.moveTo(cx - 300, cy - 120); p.cubicTo(cx - 100, cy - 220 + off, cx + 150, cy - 60, cx + 320, cy - 150); p.lineTo(cx + 280, cy + 170)
    p.cubicTo(cx + 60, cy + 80 - off, cx - 150, cy + 240, cx - 320, cy + 140); p.close()
    cv.drawPath(p, pt(0xFFE85A4F)); cv.drawPath(p, borda(0xFFB8352C, 8))
    for i in range(26):
        rr = 16 + 30 * _h(i, 3); cv.drawCircle(cx + (_h(i, 1) - 0.5) * 520, cy + (_h(i, 2) - 0.5) * 300, rr, pt(0xFFFFFFFF, 0.85))
    for sgn, fase in ((-1, 0.0), (1, 1.3)):
        hx = cx + sgn * 150 + 60 * math.sin(t * 9 + fase); hy = cy + 30 * math.cos(t * 9 + fase)
        cv.drawRect(skia.Rect.MakeXYWH(hx - 80, hy + 140, 160, 700), pt(0xFFD79361))
        cv.drawRect(skia.Rect.MakeXYWH(hx - 95, hy + 520, 190, 500), pt(0xFF2F7A55))
        cv.drawRoundRect(skia.Rect.MakeXYWH(hx - 105, hy - 70, 210, 250), 90, 90, pt(0xFFF0B07A)); cv.drawRoundRect(skia.Rect.MakeXYWH(hx - 105, hy - 70, 210, 250), 90, 90, borda(0xFFD79361, 6))
    return GF.snap(s)


def panela_fogao(t, k=1.0):
    """Rajada: uma panela com um dedo de água no fogão; a chama azul embaixo e um fiapo de vapor."""
    s, cv = _sup()
    cv.drawRect(skia.Rect.MakeWH(OW, OH), skia.Paint(Shader=_lin(0, 0, 0, OH, [0xFFE9E1D4, 0xFFBFB3A2])))
    cv.drawRect(skia.Rect.MakeXYWH(0, OH * 0.62, OW, OH), pt(0xFF2B2D33))
    for i in range(10):
        a = i * math.pi / 5; L = 70 + 14 * math.sin(t * 18 + i)
        cv.drawLine(OW / 2 + math.cos(a) * 60, OH * 0.66, OW / 2 + math.cos(a) * (60 + L * 0.4), OH * 0.66 - L * 0.5, borda(0xFF4FA8FF, 18, 0.85))
    cx, cy = OW / 2, OH * 0.47
    cv.drawRoundRect(skia.Rect.MakeXYWH(cx - 360, cy - 40, 720, 260), 40, 40, pt(0xFFA9B0B6)); cv.drawOval(skia.Rect.MakeXYWH(cx - 360, cy - 100, 720, 140), pt(0xFF6E757B))
    cv.drawOval(skia.Rect.MakeXYWH(cx - 330, cy - 78, 660, 110), pt(0xFF3B4045))
    _agua_sup(cv, cx, cy - 10, 380, 50, t)
    cv.drawRect(skia.Rect.MakeXYWH(cx + 360, cy, 300, 44), pt(0xFF2B2D33))
    GF.vapor(cv, cx, cy - 140, t, forca=0.5)
    return GF.snap(s)


def barro_gota(t, k_gota, zoom=1.0):
    """Uma gota cai em câmera lenta sobre o barro rachado e faz uma mancha escura que some."""
    s, cv = _sup()
    cv.drawRect(skia.Rect.MakeWH(OW, OH), skia.Paint(Shader=_lin(0, 0, 0, OH, [0xFFF1D7A8, 0xFFC99A64])))
    cv.save(); cv.translate(OW / 2, OH * 0.7); cv.scale(zoom, zoom); cv.translate(-OW / 2, -OH * 0.7)
    cv.drawRect(skia.Rect.MakeXYWH(-200, OH * 0.48, OW + 400, OH), pt(0xFFB98A56))
    rng = np.random.default_rng(21)
    for i in range(90):     # rachaduras em polígonos
        x = rng.uniform(-100, OW + 100); y = OH * 0.5 + rng.uniform(0, OH * 0.55) ** 1.0
        p = skia.Path(); p.moveTo(x, y)
        for j in range(4):
            x += rng.uniform(-90, 90); y += rng.uniform(-30, 40); p.lineTo(x, y)
        cv.drawPath(p, borda(0xFF5A3A20, 4 + 6 * (y - OH * 0.5) / OH, 0.85))
    cx, cy = OW / 2, OH * 0.74
    if k_gota < 1.0:
        gota(cv, cx, OH * 0.1 + (cy - OH * 0.1) * k_gota ** 1.8, 34, brilho=0.3)
    else:
        kk = cl((k_gota - 1.0) * 1.5)
        cv.drawOval(skia.Rect.MakeXYWH(cx - 120 * (0.4 + kk), cy - 30 * (0.4 + kk), 240 * (0.4 + kk), 60 * (0.4 + kk)), pt(0xFF6B4527, 0.7 * (1 - 0.6 * kk)))
        for i in range(8):
            a = math.pi * (i + 0.5) / 8; rr = 140 * kk
            gota(cv, cx + math.cos(a) * rr * 1.6, cy - math.sin(a) * rr * (1 - kk) * 1.2, 8, a=1 - kk)
    cv.restore()
    return GF.snap(s)


def mao_entra(cv, x0, y0, x1, y1, k, pele=PELE_CAIO, manga=0xFF2F7A55, larg=120):
    """Antebraço e mão entrando pela borda do quadro até (x1, y1) com cuidado (k 0..1)."""
    if k <= 0:
        return
    hx, hy = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k; ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    cv.save(); cv.translate(hx, hy); cv.rotate(ang)
    cv.drawRect(skia.Rect.MakeXYWH(-1400, -larg * 0.6, 1100, larg * 1.2), pt(manga))
    cv.drawRoundRect(skia.Rect.MakeXYWH(-320, -larg * 0.45, 260, larg * 0.9), larg * 0.4, larg * 0.4, pt(pele[0]))
    cv.drawRoundRect(skia.Rect.MakeXYWH(-90, -larg * 0.55, 150, larg * 1.1), larg * 0.45, larg * 0.45, pt(pele[0]))
    for i in range(4):
        cv.drawRoundRect(skia.Rect.MakeXYWH(30, -larg * 0.5 + i * larg * 0.27, 90 - 10 * abs(i - 1.5), larg * 0.22), larg * 0.1, larg * 0.1, pt(pele[0]))
        cv.drawRoundRect(skia.Rect.MakeXYWH(30, -larg * 0.5 + i * larg * 0.27, 90 - 10 * abs(i - 1.5), larg * 0.22), larg * 0.1, larg * 0.1, borda(pele[1], 3, 0.6))
    cv.drawRoundRect(skia.Rect.MakeXYWH(-60, larg * 0.35, 110, larg * 0.28), larg * 0.13, larg * 0.13, pt(pele[0]))      # polegar
    cv.restore()


def fardo_mao(esc=1.0):
    """Fardo de 6 garrafas (plástico transparente com alça) carregado pela alça."""
    def f(cv, mx, my, u, dr):
        w = 0.34 * u * esc; h = 0.3 * u * esc; x0 = mx - w / 2; y0 = my + 0.05 * u
        for i in range(3):
            garrafa(cv, x0 + w * (0.18 + 0.32 * i), y0 + h, h * 1.0, cheia=0.9, rotulo=True)
        cv.drawRect(skia.Rect.MakeXYWH(x0, y0 + h * 0.15, w, h * 0.85), pt(0xFFE8F4FF, 0.25))
        cv.drawLine(mx - 0.05 * u, my, mx + 0.05 * u, my, borda(0xFFE8F4FF, 0.03 * u, 0.8))
    return f


def balde_chao(cv, x, y, h, cor=0xFF3F86C6, agua=0.0):
    """Balde parado no chão (x, y = centro da base na tela; h = altura em px)."""
    w = h * 0.95
    p = skia.Path(); p.moveTo(x - w / 2, y - h); p.lineTo(x + w / 2, y - h); p.lineTo(x + w * 0.38, y); p.lineTo(x - w * 0.38, y); p.close()
    cv.drawPath(p, pt(cor)); cv.drawPath(p, borda(_mix(cor, 0xFF000000, 0.35), h * 0.03))
    cv.drawOval(skia.Rect.MakeXYWH(x - w / 2, y - h - h * 0.09, w, h * 0.18), pt(_mix(cor, 0xFF000000, 0.3)))
    if agua > 0:
        cv.drawOval(skia.Rect.MakeXYWH(x - w * 0.44, y - h - h * 0.06 + h * (1 - agua) * 0.2, w * 0.88, h * 0.13), pt(0xFF7FC3F0, 0.9))
    cv.drawArc(skia.Rect.MakeXYWH(x - w * 0.5, y - h * 1.45, w, h * 0.8), 180, 180, False, borda(0xFF5A5F66, h * 0.03))


def nota_voa(t, k):
    """A nota da sarjeta sobe ao vento e volta para a carteira; o cofrinho enche de moedas (recuperar)."""
    s, cv = _sup()
    cv.drawRect(skia.Rect.MakeWH(OW, OH), skia.Paint(Shader=_lin(0, 0, 0, OH, [0xFFFFE9C4, 0xFFF2C28A])))
    GF.raios(cv, OW / 2, OH * 0.42, t, n=14, a=0.18)
    carteira(cv, OW * 0.5, OH * 0.42, 1.4, abre=1.0)
    k1 = cl(k * 1.6)
    x = OW * 0.15 + (OW * 0.5 - OW * 0.15) * GF.ease(k1); y = OH * 0.85 - (OH * 0.85 - OH * 0.36) * GF.ease(k1) - 160 * math.sin(math.pi * k1)
    nota(cv, x, y, 1.2 * (1 - 0.3 * k1), ang=200 * (1 - k1) + 12 * math.sin(t * 6), dobra=0.3 * math.sin(t * 7) ** 2)
    cofrinho(cv, OW * 0.5, OH * 0.76, 1.3, t, cl((k - 0.4) / 0.6))
    return GF.snap(s)
