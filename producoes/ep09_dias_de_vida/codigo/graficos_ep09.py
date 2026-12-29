#!/usr/bin/env python3
"""EP09 "E se você acordasse sabendo quantos dias ainda tem de vida?": grafismo 2D próprio.
- O NÚMERO vermelho flutuando sobre a cabeça (com brilho, contagem de segundos e dissolução em partículas).
- Sinais: interrogações girando, alerta, relógio de segundos, ampulheta, coração, raios de sol.
- Objetos: celular na mão, caixa de pertences, pipoca, garfo.
- Inserts de tela cheia: busca no celular, globo com números, comida (besteira × salada), calendário riscado,
  a pergunta final (SIM / NÃO) e a cartela final.
- A mensagem escrita no espelho (imagem que entra pelos 4 cantos do espelho) e a tela do filme na TV.
Nada de marca de terceiros. Marca do canal só em "MODO CURIOSO" (ID-004).
"""
import math, sys
from pathlib import Path
import numpy as np, skia

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / "producoes" / "ep02_presente_videogame" / "codigo"))
sys.path.insert(0, str(RAIZ / "producoes" / "ep08_clone" / "codigo"))
import graficos_ep02 as GF                                       # noqa: E402
import graficos_ep08 as G8                                       # noqa: E402
from graficos_ep02 import pt, borda, pop, ease, centro, texto_contorno, ROBOTO, NUNITO, AMARELO, BRANCO, ESCURO, OW, OH   # noqa: E402,F401
from graficos_ep08 import _blur, _rr, quad, coracao, icone, risco, silhueta_pessoa, _janela_navegador, CIANO, VERDE, PAPEL, TINTA   # noqa: E402,F401

VERMELHO = 0xFFFF2E3A; VERMELHO_ESC = 0xFF9A0F1A; ROSA_LUZ = 0xFFFF8A8F


def fmt(n):
    return f"{int(n):,}".replace(",", ".")


# ====================================================================== o número
def numero(cv, x, y, u, valor, k=1.0, t=0.0, sub=None, apaga=0.0, glitch=0.0, rotulo=False):
    """Número vermelho flutuando (x, y = centro do número; u = px por cabeça do personagem).
    valor: int ou texto; sub: linha pequena embaixo (contagem de segundos); apaga 0→1: dissolve em partículas;
    glitch: tremido digital (a primeira aparição)."""
    if k <= 0 or apaga >= 1:
        return
    s = pop(min(1.0, k)); txt = valor if isinstance(valor, str) else fmt(valor)
    tam = 0.62 * u * s; f = skia.Font(ROBOTO, tam); w = f.measureText(txt)
    a = 1.0 - apaga
    yb = y + tam * 0.36 + 0.04 * u * math.sin(t * 2.1)          # flutua devagar
    if glitch > 0 and int(t * 30) % 3 == 0:
        yb += glitch * 0.06 * u * math.sin(t * 77)
    # halo e brilho (desenhados sobre a imagem final: sem a borda do compositor)
    cv.drawRRect(_rr(x - w / 2 - 0.25 * u, yb - tam * 0.95, w + 0.5 * u, tam * 1.25, 0.3 * u), pt(VERMELHO, 0.18 * a, MaskFilter=_blur(0.25 * u)))
    if glitch > 0:
        for dx, cor in ((-0.05, 0xFF3AE0FF), (0.05, 0xFFFF3AE0)):
            cv.drawString(txt, x - w / 2 + dx * u * glitch, yb, f, pt(cor, 0.35 * a * glitch))
    cv.drawString(txt, x - w / 2, yb, f, pt(VERMELHO, 0.75 * a, MaskFilter=_blur(0.05 * u)))
    if apaga > 0:          # dissolvendo: as letras somem de baixo para cima e soltam partículas
        cv.save(); cl = skia.Path(); cl.addRect(skia.Rect.MakeLTRB(x - w, yb - tam * (1.0 - apaga) * 1.1 - 0.1 * tam, x + w, yb + 0.3 * tam)); cv.clipPath(cl, doAntiAlias=True)
    cv.drawString(txt, x - w / 2, yb, f, pt(0xFFFF6A72, a))
    cv.drawString(txt, x - w / 2, yb, f, borda(VERMELHO_ESC, 0.025 * u, a))
    if apaga > 0:
        cv.restore()
        rng = np.random.default_rng(5)
        for i in range(40):
            px = x + rng.uniform(-0.5, 0.5) * w; f_ = apaga + rng.uniform(-0.15, 0.15)
            if f_ <= 0:
                continue
            py = yb - rng.uniform(0, 1) * tam - f_ * 1.2 * u
            cv.drawCircle(px + 0.2 * u * math.sin(i + t * 3) * f_, py, 0.035 * u * (1 - min(1.0, f_)), pt(0xFFFF8A8F, max(0.0, 1 - f_)))
    if rotulo:
        fr = skia.Font(ROBOTO, 0.2 * u * s); wr = fr.measureText("DIAS")
        cv.drawString("DIAS", x - wr / 2, yb + 0.26 * u, fr, pt(0xFFFFC4C7, 0.9 * a))
    if sub:
        fs = skia.Font(ROBOTO, 0.24 * u * s); ws = fs.measureText(sub)
        cv.drawRRect(_rr(x - ws / 2 - 0.1 * u, yb + 0.1 * u, ws + 0.2 * u, 0.32 * u, 0.1 * u), pt(0xFF1A0508, 0.55 * a))
        cv.drawString(sub, x - ws / 2, yb + 0.35 * u, fs, pt(0xFFFFD0D3, a))


def contagem(seg_total):
    """'23:59:58' — a contagem de horas, minutos e segundos que desce a cada segundo."""
    s = max(0, int(seg_total)); return f"{s // 3600:02d}:{(s // 60) % 60:02d}:{s % 60:02d}"


def menos_um(cv, x, y, u, f):
    """'−1' que sobe e some (cada segundo que passa)."""
    if not (0 <= f <= 1):
        return
    ft = skia.Font(ROBOTO, 0.3 * u); texto_contorno(cv, "−1", x - ft.measureText("−1") / 2, y - f * 0.5 * u, ft, VERMELHO, w=0.03 * u)


# ====================================================================== sinais
def interrogacoes_lados(cv, x, y, u, t, k=1.0):
    """Interrogações dos dois lados da cabeça (x, y = centro da cabeça), balançando: não passam na frente do rosto nem do número."""
    if k <= 0:
        return
    for i, (dx, dy, s) in enumerate(((-0.95, -0.25, 1.0), (0.95, -0.4, 0.9), (-1.1, 0.25, 0.7), (1.05, 0.2, 0.75))):
        ue = min(u, 0.2 * OW)       # cabeça muito grande no quadro: tamanho limitado e posição presa dentro da tela
        f = skia.Font(ROBOTO, 0.8 * ue * s * pop(min(1.0, k * 1.3 - i * 0.08)))
        xx = min(max(x + dx * u, 0.08 * OW), 0.92 * OW - 0.3 * ue)
        texto_contorno(cv, "?", xx - 0.1 * ue, y + dy * u + 0.06 * ue * math.sin(t * 5 + i * 1.7), f, AMARELO, w=0.03 * ue)


def interrogacoes(cv, x, y, u, t, k=1.0, n=4):
    if k <= 0:
        return
    for i in range(n):
        a = t * 2.4 + i * 2 * math.pi / n; r = 0.55 * u
        xx, yy = x + math.cos(a) * r, y + math.sin(a) * r * 0.35
        f = skia.Font(ROBOTO, 0.36 * u * pop(k)); texto_contorno(cv, "?", xx - 0.1 * u, yy, f, AMARELO, w=0.03 * u)


def alerta(cv, x, y, r, k, t=0.0):
    if k <= 0:
        return
    s = pop(k) * (1 + 0.05 * math.sin(t * 12)); r *= s
    p = skia.Path(); p.moveTo(x, y - r); p.lineTo(x + r * 1.05, y + r * 0.75); p.lineTo(x - r * 1.05, y + r * 0.75); p.close()
    cv.drawPath(p, pt(AMARELO)); cv.drawPath(p, borda(ESCURO, r * 0.12))
    centro(cv, "!", x, y + r * 0.6, r * 1.2, ESCURO)


def relogio_seg(cv, x, y, r, t, k=1.0, cor=BRANCO):
    """Relógio de ponteiro com o ponteiro dos segundos pulando (tique) a cada segundo."""
    if k <= 0:
        return
    r *= pop(k)
    cv.drawCircle(x, y, r * 1.08, pt(ESCURO)); cv.drawCircle(x, y, r, pt(cor))
    for i in range(12):
        a = i * math.pi / 6; cv.drawLine(x + math.sin(a) * r * 0.82, y - math.cos(a) * r * 0.82, x + math.sin(a) * r * 0.93, y - math.cos(a) * r * 0.93, borda(ESCURO, r * 0.05))
    sec = math.floor(t) + ease(min(1.0, (t % 1.0) / 0.12))
    for ang, comp, w, c in ((-50, 0.5, 0.08, ESCURO), (40, 0.75, 0.05, ESCURO), (sec * 6, 0.85, 0.025, VERMELHO)):
        a = math.radians(ang); cv.drawLine(x, y, x + math.sin(a) * r * comp, y - math.cos(a) * r * comp, borda(c, r * w))
    cv.drawCircle(x, y, r * 0.06, pt(VERMELHO))


def ampulheta(cv, x, y, h, f, t, k=1.0):
    """Ampulheta (f = fração da areia que já desceu)."""
    if k <= 0:
        return
    h *= pop(k); w = h * 0.55
    cv.drawRRect(_rr(x - w * 0.65, y - h * 0.55, w * 1.3, h * 0.08, h * 0.03), pt(0xFF8A5A3B)); cv.drawRRect(_rr(x - w * 0.65, y + h * 0.47, w * 1.3, h * 0.08, h * 0.03), pt(0xFF8A5A3B))
    vid = skia.Path(); vid.moveTo(x - w / 2, y - h * 0.47); vid.lineTo(x + w / 2, y - h * 0.47); vid.quadTo(x + w * 0.45, y - h * 0.1, x + w * 0.06, y)
    vid.quadTo(x + w * 0.45, y + h * 0.1, x + w / 2, y + h * 0.47); vid.lineTo(x - w / 2, y + h * 0.47); vid.quadTo(x - w * 0.45, y + h * 0.1, x - w * 0.06, y)
    vid.quadTo(x - w * 0.45, y - h * 0.1, x - w / 2, y - h * 0.47); vid.close()
    cv.drawPath(vid, pt(0xFFDCEFF5, 0.85))
    cv.save(); cv.clipPath(vid, doAntiAlias=True)
    cv.drawRect(skia.Rect.MakeLTRB(x - w, y - h * 0.47 + h * 0.45 * f, x + w, y), pt(0xFFE8B04A))
    cv.drawRect(skia.Rect.MakeLTRB(x - w, y + h * 0.47 - h * 0.42 * f, x + w, y + h * 0.5), pt(0xFFE8B04A))
    cv.drawLine(x, y - h * 0.02, x, y + h * 0.47, borda(0xFFE8B04A, h * 0.012))
    cv.restore(); cv.drawPath(vid, borda(ESCURO, h * 0.02))


def raios_sol(cv, x, y, u, t, k=1.0):
    if k > 0:
        GF.raios(cv, x, y, t, cor=0xFFFFE6A0, n=14, r0=0.4 * u, r1=2.6 * u, a=0.22 * k)


def coracoes(cv, x, y, u, t, k=1.0, n=5):
    G8.coracoes(cv, x, y, u, t, k, n=n)


# ====================================================================== objetos
def celular(cv, x, y, u, luz=1.0, tela=None, giro=0.0, apagado=False):
    """Celular na mão (x, y = centro). luz: brilho da tela; apagado: tela preta."""
    cv.save(); cv.translate(x, y); cv.rotate(giro)
    w, h = 0.36 * u, 0.7 * u
    cv.drawRRect(_rr(-w / 2, -h / 2, w, h, 0.06 * u), pt(0xFF1C1F26))
    cor = 0xFF0A0C10 if apagado else 0xFF5FB4FF
    cv.drawRRect(_rr(-w / 2 + 0.025 * u, -h / 2 + 0.05 * u, w - 0.05 * u, h - 0.1 * u, 0.03 * u), pt(cor))
    if not apagado:
        for i in range(4):
            cv.drawRRect(_rr(-w / 2 + 0.05 * u, -h / 2 + (0.12 + i * 0.12) * u, w - 0.1 * u, 0.07 * u, 0.02 * u), pt(BRANCO, 0.8))
    cv.restore()
    if luz > 0 and not apagado:
        cv.drawCircle(x, y, 0.26 * u, pt(0xFF9FD8FF, 0.10 * luz, MaskFilter=_blur(0.12 * u)))   # brilho da tela, discreto


def caixa_pertences(cv, x, y, u):
    """Caixa de papelão com os pertences (vasinho, porta-retrato, caneca) — quem sai do emprego."""
    w, h = 0.85 * u, 0.5 * u
    cv.drawRRect(_rr(x - w / 2 + 0.1 * u, y - h - 0.32 * u, 0.12 * u, 0.32 * u, 0.02 * u), pt(0xFF3F6DB0))
    cv.drawCircle(x + 0.15 * u, y - h - 0.12 * u, 0.13 * u, pt(0xFFD9733F)); cv.drawCircle(x + 0.15 * u, y - h - 0.3 * u, 0.13 * u, pt(0xFF4F8A3A))
    cv.drawRRect(_rr(x - 0.2 * u, y - h - 0.25 * u, 0.2 * u, 0.25 * u, 0.02 * u), pt(0xFFEFE6D0))
    quad(cv, [(x - w / 2, y - h), (x + w / 2, y - h), (x + w / 2 - 0.04 * u, y), (x - w / 2 + 0.04 * u, y)], 0xFFC4914E, contorno=0xFF5A3C1A, w=0.015 * u)


def pipoca(cv, x, y, u, t=0.0):
    w, h = 0.5 * u, 0.6 * u
    quad(cv, [(x - w / 2, y - h), (x + w / 2, y - h), (x + w * 0.38, y), (x - w * 0.38, y)], BRANCO, contorno=0xFFB02A2A, w=0.015 * u)
    for i in range(3):
        cv.drawRect(skia.Rect.MakeLTRB(x - w / 2 + (0.07 + i * 0.16) * u, y - h, x - w / 2 + (0.13 + i * 0.16) * u, y), pt(0xFFE53B3B))
    rng = np.random.default_rng(7)
    for i in range(14):
        cv.drawCircle(x + rng.uniform(-0.22, 0.22) * u, y - h - rng.uniform(0.0, 0.14) * u, rng.uniform(0.05, 0.08) * u, pt(0xFFFFF4D6))


# ====================================================================== mensagem do espelho / TV
MENSAGEM = ["Você nunca soube", "quantos dias tinha.", "Só precisava aprender", "a viver cada um deles."]


def mensagem_espelho(cv, caixa, ks, t, base=None):
    """A mensagem escrita no vapor do espelho, em letra de dedo, na parte VISÍVEL do vidro (caixa x0, y0, x1, y1 já recortada
    pelo espelho) e acima da cabeça do reflexo (base = y do topo da cabeça), para não cobrir o rosto. ks = k de cada linha."""
    W, H = OW, OH      # coordenadas de tela
    x0, y0 = max(caixa[0], 0.04 * W), max(caixa[1], 0.095 * H); x1 = min(caixa[2], 0.96 * W)
    y1 = min(caixa[3], H * 0.7) if base is None else min(caixa[3], base - 0.012 * H)
    if y1 - y0 < 0.14 * H:      # pouco vidro acima da cabeça: usa uma faixa mínima (as últimas linhas encostam no cabelo)
        y1 = y0 + 0.14 * H
    nev = max(ks) if ks else 0.0
    if nev > 0:
        cv.drawRect(skia.Rect.MakeLTRB(caixa[0], caixa[1], caixa[2], caixa[3]), pt(0xFFEEF3F5, 0.42 * min(1.0, nev * 2)))   # vapor
    passo = (y1 - y0) / len(MENSAGEM); f0 = skia.Font(NUNITO, 100); larg = max(f0.measureText(l) for l in MENSAGEM) / 100.0
    tam = min(passo * 0.78, 0.92 * (x1 - x0) / larg); f = skia.Font(NUNITO, tam); cx = (x0 + x1) / 2
    for i, (ln, k) in enumerate(zip(MENSAGEM, ks)):
        if k <= 0:
            continue
        n = max(1, int(len(ln) * min(1.0, k))); w = f.measureText(ln)
        y = y0 + passo * (i + 0.8)
        cv.save(); cv.translate(cx, y); cv.rotate(-2 + i * 1.2)
        # dedo no vapor: a letra é o vidro limpo (mais escuro e frio), com a borda do vapor acumulado em volta
        cv.drawString(ln[:n], -w / 2, 0, f, borda(0xFFFFFFFF, tam * 0.09, 0.8))
        cv.drawString(ln[:n], -w / 2, 0, f, pt(0xFF3E5866, 0.92))
        cv.drawString(ln[:n], -w / 2, -tam * 0.04, f, pt(0xFF6F8C9A, 0.35, MaskFilter=_blur(2)))
        cv.restore()


def tv_filme(t, W=960, H=540):
    """Filme genérico na TV: pôr do sol na estrada, um carrinho e montanhas (sem marca)."""
    s = skia.Surface(W, H); cv = s.getCanvas()
    g = skia.GradientShader.MakeLinear([(0, 0), (0, H)], [0xFFFF9A5A, 0xFFFFD08A, 0xFF7A5AA0])
    cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=g))
    cv.drawCircle(W * 0.62, H * 0.52, 80, pt(0xFFFFF0B0))
    for i, (cor, alt) in enumerate(((0xFF6A4A8A, 0.45), (0xFF4A3A6A, 0.6))):
        p = skia.Path(); p.moveTo(0, H)
        for j in range(9):
            p.lineTo(j * W / 8 + (t * 20 * (i + 1)) % (W / 8), H * (alt + 0.12 * math.sin(j * 1.7 + i)))
        p.lineTo(W, H); p.close(); cv.drawPath(p, pt(cor))
    cv.drawRect(skia.Rect.MakeLTRB(0, H * 0.82, W, H), pt(0xFF2A2430))
    x = W * 0.4 + 30 * math.sin(t * 0.7)
    cv.drawRRect(_rr(x - 70, H * 0.74, 140, 50, 14), pt(0xFFE53B3B)); cv.drawCircle(x - 40, H * 0.84, 16, pt(ESCURO)); cv.drawCircle(x + 40, H * 0.84, 16, pt(ESCURO))
    return GF.snap(s)


# ====================================================================== inserts de tela cheia
def insert_busca(t, k):
    """'Ele pesquisou na internet e descobriu que não era o único': a busca no celular e as manchetes (genéricas)."""
    s = skia.Surface(OW, OH); cv = s.getCanvas(); GF.fundo_insert(cv, t, 0xFF0E1A30, 0xFF2A1430)
    x, y, w, h = 150, 150, OW - 300, 1560
    cv.drawRRect(_rr(x - 30, y - 30, w + 60, h + 60, 90), pt(0xFF1C1F26)); cv.drawRRect(_rr(x, y, w, h, 64), pt(0xFFF4F6FA))
    cv.drawRRect(_rr(x + 40, y + 90, w - 80, 100, 50), pt(BRANCO)); cv.drawRRect(_rr(x + 40, y + 90, w - 80, 100, 50), borda(0xFFC9D0DC, 4))
    q = "número vermelho na cabeça"; n = max(0, int(len(q) * min(1.0, k * 3)))
    f = skia.Font(NUNITO, 44); cv.drawString(q[:n] + ("|" if k < 0.33 and int(t * 4) % 2 == 0 else ""), x + 110, y + 156, f, pt(ESCURO))
    cv.drawCircle(x + 80, y + 140, 18, borda(0xFF8A93A5, 5))
    manchetes = [("MILHÕES DE PESSOAS", "acordam com um número"), ("NO MUNDO INTEIRO", "o mesmo número vermelho"), ("NINGUÉM SABE", "de onde ele veio")]
    for i, (a, b) in enumerate(manchetes):
        ki = min(1.0, max(0.0, (k - 0.3 - i * 0.14) * 4))
        if ki <= 0:
            continue
        yy = y + 230 + i * 250; e = pop(ki)
        cv.drawRRect(_rr(x + 40, yy, w - 80, 220 * e, 30), pt(BRANCO)); cv.drawRRect(_rr(x + 40, yy, w - 80, 220 * e, 30), borda(0xFFDCE1EA, 4))
        cv.drawRRect(_rr(x + 65, yy + 25, 200, 170 * e, 20), pt(0xFF2A3550))
        silhueta_pessoa(cv, x + 165, yy + 190 * e, 130 * e, 0xFF8FA3B8); centro(cv, ["27.394", "15.110", "8.902"][i], x + 165, yy + 70 * e, 40 * e, VERMELHO)
        tx = x + 290; larg = (x + w - 60) - tx   # o texto cabe no cartão (encolhe se precisar)
        f1 = skia.Font(ROBOTO, 46 * e); f2 = skia.Font(NUNITO, 34 * e)
        s1 = min(1.0, larg / max(1.0, f1.measureText(a))); s2 = min(1.0, larg / max(1.0, f2.measureText(b)))
        f1 = skia.Font(ROBOTO, 46 * e * s1); f2 = skia.Font(NUNITO, 34 * e * s2)
        cv.drawString(a, tx, yy + 95 * e, f1, pt(ESCURO)); cv.drawString(b, tx, yy + 150 * e, f2, pt(0xFF5A6478))
    if k > 0.75:
        e = pop((k - 0.75) * 4); cv.drawRRect(_rr(OW / 2 - 300 * e, y + 980, 600 * e, 100, 50), pt(VERMELHO)); centro(cv, "VOCÊ NÃO É O ÚNICO", OW / 2, y + 1048, 50 * e, BRANCO)
    return GF.snap(s)


def insert_mundo(t, k):
    """'Todas as pessoas do mundo estavam vendo a mesma coisa': o globo girando, números vermelhos pipocando."""
    s = skia.Surface(OW, OH); cv = s.getCanvas(); GF.fundo_insert(cv, t, 0xFF060A1C, 0xFF12204A)
    rng = np.random.default_rng(3)
    for i in range(80):
        cv.drawCircle(rng.uniform(0, OW), rng.uniform(0, OH), rng.uniform(1, 3), pt(BRANCO, rng.uniform(0.3, 0.9)))
    cx, cy, R = OW / 2, OH * 0.47, 400
    cv.drawCircle(cx, cy, R * 1.08, pt(0xFF5FB4FF, 0.25, MaskFilter=_blur(40)))
    cv.drawCircle(cx, cy, R, pt(0xFF2F78C8))
    cv.save(); cl = skia.Path(); cl.addCircle(cx, cy, R); cv.clipPath(cl, doAntiAlias=True)
    rot = t * 0.25
    for j, (lon, lat, rx, ry) in enumerate(((0.0, -0.3, 0.35, 0.32), (1.4, -0.2, 0.3, 0.38), (2.6, 0.25, 0.28, 0.25), (3.9, -0.35, 0.42, 0.25), (5.0, 0.35, 0.22, 0.3))):
        a = lon + rot; xx = cx + math.sin(a) * R * 0.8; vis = math.cos(a)
        if vis > -0.2:
            cv.drawOval(skia.Rect.MakeXYWH(xx - rx * R * max(0.2, vis), cy + lat * R - ry * R, 2 * rx * R * max(0.2, vis), 2 * ry * R), pt(0xFF4FA35A))
    cv.restore()
    cv.drawCircle(cx - R * 0.35, cy - R * 0.4, R * 0.25, pt(BRANCO, 0.18, MaskFilter=_blur(30)))
    for i in range(14):
        ki = min(1.0, max(0.0, (k - i * 0.05) * 5))
        if ki <= 0:
            continue
        a = rng.uniform(0, 2 * math.pi); d = rng.uniform(0.2, 0.95) * R
        px, py = cx + math.cos(a) * d, cy + math.sin(a) * d * 0.9
        f = skia.Font(ROBOTO, 46 * pop(ki)); txt = fmt(rng.integers(300, 32000)); w = f.measureText(txt)
        cv.drawRRect(_rr(px - w / 2 - 12, py - 46, w + 24, 60, 14), pt(0xFF1A0508, 0.6)); cv.drawString(txt, px - w / 2, py, f, pt(0xFFFF6A72))
    centro(cv, "O MUNDO INTEIRO", OW / 2, OH * 0.82, 96 * pop(min(1.0, k * 2)), BRANCO)
    return GF.snap(s)


def insert_dias(t, k):
    """'quantos dias cada pessoa ainda tinha de vida': a ampulheta e o rótulo DIAS DE VIDA."""
    s = skia.Surface(OW, OH); cv = s.getCanvas(); GF.fundo_insert(cv, t, 0xFF1A0A14, 0xFF3A1020)
    ampulheta(cv, OW / 2, OH * 0.46, 720, 0.25 + 0.5 * k, t, min(1.0, k * 3))
    e = pop(min(1.0, max(0.0, (k - 0.2) * 3)))
    centro(cv, "DIAS DE VIDA", OW / 2, OH * 0.15, 120 * e, VERMELHO)   # no alto: a legenda fica embaixo
    return GF.snap(s)


def insert_comida(t, k):
    """'parou de comer besteiras': o hambúrguer e a batata riscados; a salada e a fruta com ✓."""
    s = skia.Surface(OW, OH); cv = s.getCanvas(); GF.fundo_insert(cv, t, 0xFF13261A, 0xFF1F3A2A)
    e = pop(min(1.0, k * 3)); y1, y2 = OH * 0.3, OH * 0.68
    # hambúrguer
    x = OW / 2
    cv.drawRRect(_rr(x - 230 * e, y1 - 150 * e, 460 * e, 140 * e, 70 * e), pt(0xFFE0A44A))
    cv.drawRect(skia.Rect.MakeXYWH(x - 240 * e, y1 - 20 * e, 480 * e, 40 * e), pt(0xFF4FA35A))
    cv.drawRect(skia.Rect.MakeXYWH(x - 230 * e, y1 + 15 * e, 460 * e, 60 * e), pt(0xFF6A3A22))
    cv.drawRRect(_rr(x - 230 * e, y1 + 70 * e, 460 * e, 80 * e, 30 * e), pt(0xFFE0A44A))
    if k > 0.25:
        G8.risco(cv, x, y1, 330, min(1.0, (k - 0.25) * 4))
    if k > 0.45:
        e2 = pop(min(1.0, (k - 0.45) * 3))
        cv.drawOval(skia.Rect.MakeXYWH(x - 300 * e2, y2 - 60 * e2, 600 * e2, 200 * e2), pt(BRANCO))
        rng = np.random.default_rng(4)
        for i in range(22):
            cv.drawCircle(x + rng.uniform(-220, 220) * e2, y2 + rng.uniform(-60, 50) * e2, rng.uniform(40, 70) * e2, pt([0xFF4FA35A, 0xFF7ACB5A, 0xFF3A8A3A][i % 3]))
        for i in range(5):
            cv.drawCircle(x + rng.uniform(-200, 200) * e2, y2 + rng.uniform(-40, 30) * e2, 30 * e2, pt(0xFFE53B3B))
        icone(cv, x + 300, y2 - 150, 70, "ok", e2)
    return GF.snap(s)


def insert_calendario(t, k):
    """'Ele começou a contar os dias em vez de viver': o calendário sendo riscado, X por X, e o número descendo."""
    s = skia.Surface(OW, OH); cv = s.getCanvas(); GF.fundo_insert(cv, t, 0xFF1A1420, 0xFF2A1A30)
    x, y, w, h = 110, 380, OW - 220, 1040
    cv.drawRRect(_rr(x + 12, y + 18, w, h, 30), pt(0xFF000000, 0.35, MaskFilter=_blur(18)))
    cv.drawRRect(_rr(x, y, w, h, 30), pt(PAPEL)); cv.drawRRect(_rr(x, y, w, 170, 30), pt(VERMELHO)); cv.drawRect(skia.Rect.MakeXYWH(x, y + 120, w, 50), pt(VERMELHO))
    centro(cv, "DIAS", OW / 2, y + 120, 90, BRANCO)
    cw, chh = w / 7, (h - 200) / 5; n_x = int(35 * min(1.0, k * 1.15))
    for i in range(35):
        cx, cy = x + (i % 7 + 0.5) * cw, y + 200 + (i // 7 + 0.5) * chh
        cv.drawRect(skia.Rect.MakeXYWH(cx - cw / 2, cy - chh / 2, cw, chh), borda(0xFFD8CDB8, 3))
        centro(cv, str(i + 1), cx, cy + 20, 50, 0xFF8A7A66)
        if i < n_x:
            kk = 1.0 if i < n_x - 1 else min(1.0, (k * 1.15 * 35) % 1.0 * 2)
            r = min(cw, chh) * 0.36
            cv.drawLine(cx - r, cy - r, cx - r + 2 * r * min(1.0, kk * 2), cy - r + 2 * r * min(1.0, kk * 2), borda(VERMELHO, 12))
            if kk > 0.5:
                cv.drawLine(cx + r, cy - r, cx + r - 2 * r * (kk - 0.5) * 2, cy - r + 2 * r * (kk - 0.5) * 2, borda(VERMELHO, 12))
    numero(cv, OW / 2, OH * 0.12, 260, 27394 - n_x, 1.0, t)
    return GF.snap(s)


def insert_pergunta(t, k):
    """'Se pudesse descobrir quantos dias ainda tem de vida, gostaria de saber?': o seu número (???), SIM ou NÃO."""
    s = skia.Surface(OW, OH); cv = s.getCanvas(); GF.fundo_insert(cv, t, 0xFF1A0A14, 0xFF2A1040)
    silhueta_pessoa(cv, OW / 2, OH * 0.66, 760 * pop(min(1.0, k * 3)), 0xFF2A2F45)
    dig = "".join("0123456789"[(int(t * 18) + i * 3) % 10] for i in range(5))
    txt = (dig[:2] + "." + dig[2:]) if k < 0.6 else "?????"
    numero(cv, OW / 2, OH * 0.24, 330, txt, min(1.0, k * 3), t, glitch=0.6 if k < 0.6 else 0.0)
    if k > 0.55:
        e = pop(min(1.0, (k - 0.55) * 3))
        for sx, rot, cor in ((-1, "SIM", VERDE), (1, "NÃO", VERMELHO)):
            bx = OW / 2 + sx * 230
            cv.drawRRect(_rr(bx - 190 * e, OH * 0.78, 380 * e, 150 * e, 75 * e), pt(cor)); centro(cv, rot, bx, OH * 0.78 + 105 * e, 90 * e, BRANCO)
    return GF.snap(s)


def cartela_final(t, k):
    s = skia.Surface(OW, OH); cv = s.getCanvas(); GF.fundo_insert(cv, t)
    e = pop(min(1, k * 2.0))
    for i, (ln, cor) in enumerate((("COMENTA AÍ:", AMARELO), ("VOCÊ GOSTARIA", BRANCO), ("DE SABER?", BRANCO))):
        centro(cv, ln, OW / 2, OH * 0.27 + i * 150, 118 * e, cor)
    ampulheta(cv, OW / 2, OH * 0.6, 420, 0.5, t, e)
    if k > 0.25:
        e2 = pop((k - 0.25) * 2.5); centro(cv, "SEGUE AÍ!", OW / 2, OH * 0.82, 140 * e2, BRANCO)
        f = skia.Font(ROBOTO, 64 * e2); w1, w2, esp = f.measureText("MODO"), f.measureText("CURIOSO"), f.measureText(" ")
        x = OW / 2 - (w1 + esp + w2) / 2; y = OH * 0.88
        texto_contorno(cv, "MODO", x, y, f, BRANCO, w=8); texto_contorno(cv, "CURIOSO", x + w1 + esp, y, f, AMARELO, w=8)
    return GF.snap(s)


def cta(cv, k, t):
    """'Comenta aqui e segue o Modo Curioso': balão de comentário e botão SEGUIR (sem marca de rede social)."""
    if k <= 0:
        return
    e = pop(min(1.0, k))
    x, y = OW * 0.72, OH * 0.135   # acima e à direita da cabeça (a mão que acena fica à esquerda)
    cv.drawRRect(_rr(x - 230 * e, y - 75 * e, 460 * e, 150 * e, 45 * e), pt(BRANCO))
    p = skia.Path(); p.moveTo(x - 140 * e, y + 70 * e); p.lineTo(x - 200 * e, y + 130 * e); p.lineTo(x - 70 * e, y + 70 * e); p.close(); cv.drawPath(p, pt(BRANCO))
    for i in range(3):
        cv.drawCircle(x - 70 * e + i * 70 * e, y, 22 * e, pt(0xFF8A93A5, 0.5 + 0.5 * math.sin(t * 6 - i)))
    if k > 0.4:
        e2 = pop(min(1.0, (k - 0.4) * 2.5)); bx, by = OW * 0.78, OH * 0.5
        cv.drawRRect(_rr(bx - 170 * e2, by, 340 * e2, 110 * e2, 55 * e2), pt(VERMELHO)); centro(cv, "SEGUIR", bx, by + 78 * e2, 62 * e2, BRANCO)
