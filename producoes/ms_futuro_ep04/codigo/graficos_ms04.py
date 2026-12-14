#!/usr/bin/env python3
"""Minissérie "E se Matheus pudesse ver o futuro…", EP4 (final): grafismo 2D próprio, além da linguagem dos EPs 1–3
(graficos_ms01/02/03, reaproveitados sem mudança). Planejamento aprovado pelo diretor em 14/12/2026 ("Pode seguir").
- a LEMBRANÇA (passado): âmbar/sépia quente, grão leve, poeira, vinheta e um leve tremor de luz; quadro inteiro, sem
  moldura oval (a oval é do futuro);
- a noite do acidente: chuva (que CONGELA no ar), a bola, a luz ciano entrando na testa;
- o caminho até a máquina: o asfalto racha com luz ciano por baixo; o mergulho atravessando o chão (asfalto, terra, canos);
- a máquina: a energia subindo pelos cabos, o conteúdo das telas (molduras ovais com os futuros), faíscas, o núcleo
  rachando, o giroflex, a alavanca e o volante (2D sobre os pedestais da placa), a implosão;
- o perigo na rua: vapor do bueiro, faíscas no transformador, o apagão por bairros;
- a tampa de serviço com luz ciano nas frestas e abrindo;
- o poder sumindo: o brilho saindo do olho no reflexo da vitrine, o anel que tenta abrir e se desfaz, o relógio que vira um
  relógio comum (ponteiro dos segundos andando) e as partículas subindo para o céu;
- o cartão final "FIM DA MINISSÉRIE" com a marca do canal, exatamente "MODO CURIOSO".
Nada de marca de terceiros.
"""
import math, sys
from pathlib import Path
import numpy as np, cv2, skia

RAIZ = Path(__file__).resolve().parents[3]
for sub in ("ep02_presente_videogame", "ep08_clone", "ep12_muro_parte2", "ms_futuro_ep01", "ms_futuro_ep02", "ms_futuro_ep03"):
    sys.path.insert(0, str(RAIZ / "producoes" / sub / "codigo"))
import graficos_ep02 as GF                                       # noqa: E402
import graficos_ms01 as GM                                       # noqa: E402
import graficos_ms02 as G2                                       # noqa: E402
import graficos_ms03 as G3                                       # noqa: E402
from graficos_ep02 import pt, borda, OW, OH                       # noqa: E402,F401
from graficos_ep08 import _blur                                  # noqa: E402

CIANO = GM.CIANO
VERMELHO = 0xFFFF4A36
_cl, _sv, _hash, _surf = GM._cl, GM._sv, GM._hash, GM._surf


# ============================================================ lembrança em âmbar
_GRAO = {}


def _grao(n, semente):
    k = (n % 4, semente)
    if k not in _GRAO:
        rng = np.random.default_rng(1000 + 7 * n % 4 + semente)
        g = rng.normal(0, 1, (OH // 2, OW // 2)).astype(np.float32)
        _GRAO[k] = cv2.resize(cv2.GaussianBlur(g, (0, 0), 0.7), (OW, OH))[..., None]
    return _GRAO[k]


_VIN = None


def _vinheta():
    global _VIN
    if _VIN is None:
        y, x = np.mgrid[0:OH, 0:OW].astype(np.float32)
        r = np.sqrt(((x - OW / 2) / (OW * 0.62)) ** 2 + ((y - OH * 0.47) / (OH * 0.6)) ** 2)
        _VIN = np.clip(1.0 - 0.55 * np.clip(r - 0.55, 0, 1) ** 1.4, 0.3, 1.0)[..., None]
    return _VIN


def ambar(img, t, k=1.0, semente=0, noite=False):
    """A lembrança: tons de âmbar (o claro vira creme quente, o escuro vira marrom), 25 % da cor original, brilho suave,
    grão, poeira e vinheta marrom; a luz oscila ±2 % (projetor antigo)."""
    if k <= 0:
        return img
    f = img.astype(np.float32) / 255.0
    L = (0.3 * f[..., 0] + 0.59 * f[..., 1] + 0.11 * f[..., 2])[..., None]
    esc = np.array([0.16, 0.08, 0.04] if not noite else [0.09, 0.06, 0.05], np.float32)
    cla = np.array([1.0, 0.86, 0.62], np.float32)
    sep = esc * (1 - L) + cla * L
    sep = sep * 0.75 + f * 0.25
    glow = cv2.GaussianBlur(sep, (0, 0), 18) * np.array([1.0, 0.8, 0.5], np.float32)
    sep = 1 - (1 - sep) * (1 - 0.22 * glow)
    n = int(t * 24)
    sep = sep * (1.0 + 0.02 * math.sin(n * 2.3)) + 0.035 * _grao(n, semente)
    sep = sep * (_vinheta() * np.array([1.0, 0.94, 0.86], np.float32) + (1 - _vinheta()) * np.array([0.55, 0.35, 0.2], np.float32))
    out = f * (1 - k) + sep * k
    out = np.clip(out * 255, 0, 255).astype(np.uint8)
    s, cv = _surf(out)
    for i in range(10):                                        # poeira do filme (pontinhos claros que piscam)
        if _hash(n * 13 + i, semente + 5) < 0.55:
            continue
        x = _hash(n * 7 + i, semente + 1) * OW; y = _hash(n * 11 + i, semente + 2) * OH
        cv.drawCircle(x, y, 1.5 + 3 * _hash(i + n, 3), pt(0xFFFFF1D6, 0.35 * k))
    return GF.snap(s)


def rotulo_tempo(cv, txt, k):
    """'ALGUNS ANOS ANTES': etiqueta pequena no alto, como de documentário."""
    if k <= 0:
        return
    GM.rotulo_nome(cv, txt, OW * 0.5, OH * 0.17, k)


# ============================================================ a noite do acidente
def chuva(cv, t, k=1.0, parado=None, n=240, semente=3, vento=0.12):
    """Chuva na tela: riscos inclinados; com parado = instante do congelamento, as gotas ficam paradas no ar (pontos
    brilhantes, com um leve halo)."""
    if k <= 0:
        return
    tt = t if parado is None else parado
    for i in range(n):
        v = 1.8 + 1.4 * _hash(i, semente)
        y = ((_hash(i, semente + 1) + tt * v) % 1.2 - 0.1) * OH
        x = (_hash(i, semente + 2) * 1.2 - 0.1) * OW + y * vento
        L = 26 + 40 * _hash(i, semente + 3); a = (0.18 + 0.25 * _hash(i, semente + 4)) * k
        if parado is not None and t > parado:
            g = pt(0xFFEAF4FF, a * 1.5); cv.drawCircle(x, y, 2.2 + 1.5 * _hash(i, 9), g)
            h = pt(0xFFBFE6FF, a * 0.5); h.setMaskFilter(_blur(4)); cv.drawCircle(x, y, 5, h)
        else:
            cv.drawLine(x, y, x - L * vento, y - L, borda(0xFFDDEBFF, 2.0, a))


def respingos(cv, x, y, u, t, k=1.0, semente=4):
    """Respingos da chuva numa poça (círculos que se abrem)."""
    for i in range(8):
        f = (t * 1.3 + _hash(i, semente)) % 1.0
        px = x + (_hash(i, semente + 1) - 0.5) * u * 3; py = y + (_hash(i, semente + 2) - 0.5) * u * 0.6
        cv.drawOval(skia.Rect.MakeXYWH(px - u * 0.3 * f, py - u * 0.08 * f, u * 0.6 * f, u * 0.16 * f), borda(0xFFDDEBFF, 1.6, 0.5 * (1 - f) * k))


def bola(cv, x, y, r, giro=0.0, a=1.0):
    """Bola de borracha vermelha com uma faixa amarela (genérica)."""
    sh = pt(0xFF000000, 0.35 * a); sh.setMaskFilter(_blur(r * 0.3)); cv.drawOval(skia.Rect.MakeXYWH(x - r, y + r * 0.75, 2 * r, r * 0.4), sh)
    cv.drawCircle(x, y, r, pt(0xFFD23A2E, a))
    cv.save(); cv.clipPath(skia.Path().addCircle(x, y, r)); cv.translate(x, y); cv.rotate(giro)
    cv.drawRect(skia.Rect.MakeLTRB(-r * 1.2, -r * 0.18, r * 1.2, r * 0.18), pt(0xFFF2C230, a)); cv.restore()
    g = skia.GradientShader.MakeRadial((x - r * 0.35, y - r * 0.4), r * 1.3, [0x55FFFFFF, 0x00FFFFFF, 0x55000000], [0.0, 0.5, 1.0])
    cv.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Shader=g, Alphaf=a))


def luz_testa(cv, x, y, u, t, k):
    """A luz ciano entrando na testa da criança: um ponto que cresce, raios finos e o brilho sendo absorvido."""
    if k <= 0:
        return
    g = pt(CIANO, 0.75 * k * (1 - 0.6 * _cl((k - 0.7) / 0.3))); g.setMaskFilter(_blur(u * 0.5)); cv.drawCircle(x, y, u * (0.4 + 0.5 * k), g)
    cv.drawCircle(x, y, u * 0.12 * GF.pop(_cl(k * 2)), pt(0xFFFFFFFF, 0.9 * (1 - _cl((k - 0.8) / 0.2))))
    for i in range(14):
        a = 2 * math.pi * _hash(i, 21) + t * 0.6; r0 = u * (0.3 + 0.9 * (1 - k)); r1 = r0 + u * 0.35
        cv.drawLine(x + math.cos(a) * r1, y + math.sin(a) * r1, x + math.cos(a) * r0, y + math.sin(a) * r0, borda(CIANO, 2.2, 0.55 * k))


# ============================================================ a visão: o caminho até a máquina
def _racha_pts(n=9, semente=2):
    pts = [(0.0, 0.0)]
    for i in range(n):
        a = -math.pi / 2 + (_hash(i, semente) - 0.5) * 1.1; L = 0.18 + 0.12 * _hash(i, semente + 1)
        x, y = pts[-1]; pts.append((x + math.cos(a) * L * (1 if i % 2 else -1) * 0.6, y + math.sin(a) * L * -1))
    return pts


def racha_luz(cv, x, y, u, k, t, semente=2):
    """Rachaduras correndo pelo asfalto a partir de (x, y), com luz ciano saindo de dentro."""
    if k <= 0:
        return
    for r in range(5):
        pts = _racha_pts(8, semente + r * 3); ang = r * 1.25 + 0.3
        ca, sa = math.cos(ang), math.sin(ang)
        path = skia.Path(); m = max(2, int(len(pts) * _cl(k * 1.3 - r * 0.08)))
        for j, (px, py) in enumerate(pts[:m]):
            qx = x + (px * ca - py * sa) * u * 2.2; qy = y + (px * sa + py * ca) * u * 0.7
            (path.moveTo if j == 0 else path.lineTo)(qx, qy)
        gl = borda(CIANO, u * 0.22, 0.45 * k * (0.85 + 0.15 * math.sin(t * 11 + r))); gl.setMaskFilter(_blur(u * 0.12)); cv.drawPath(path, gl)
        cv.drawPath(path, borda(0xFF0A0C10, u * 0.06, 0.9 * k))
        cv.drawPath(path, borda(0xFFC8FBFF, u * 0.022, 0.95 * k))


def atravessa_chao(t, k):
    """Insert: a câmera mergulha pela rachadura e atravessa o chão (asfalto, terra com pedras, canos e cabos), até o escuro
    com a luz ciano da máquina crescendo lá embaixo. k 0..1 = profundidade."""
    s, cv = _surf()
    cv.drawPaint(pt(0xFF0B0907))
    prof = k * 3.2                                         # telas de altura percorridas
    camadas = [(0.0, 0.12, 0xFF2D2E33), (0.12, 0.6, 0xFF4A3424), (0.6, 1.4, 0xFF3A281C), (1.4, 2.4, 0xFF20160F), (2.4, 9.0, 0xFF0B0907)]
    for a, b, c in camadas:
        y0 = (a - prof) * OH + OH * 0.5; y1 = (b - prof) * OH + OH * 0.5
        if y1 < 0 or y0 > OH:
            continue
        cv.drawRect(skia.Rect.MakeLTRB(0, y0, OW, y1), pt(c))
    for i in range(90):                                    # pedras na terra
        yy = (0.2 + 2.2 * _hash(i, 1) - prof) * OH + OH * 0.5
        if -60 < yy < OH + 60:
            r = 10 + 34 * _hash(i, 2); cv.drawOval(skia.Rect.MakeXYWH(_hash(i, 3) * OW - r, yy - r * 0.6, 2 * r, 1.2 * r), pt(0xFF6A5444 if i % 3 else 0xFF57463A))
    for i, (yy0, cor, esp) in enumerate(((0.75, 0xFF6E747C, 46), (1.1, 0xFF3D6E52, 26), (1.7, 0xFF4E5258, 60), (2.05, 0xFF8A3B2E, 22))):
        yy = (yy0 - prof) * OH + OH * 0.5                    # canos e cabos atravessando
        if -80 < yy < OH + 80:
            cv.drawRect(skia.Rect.MakeLTRB(0, yy - esp, OW, yy + esp), pt(cor))
            cv.drawRect(skia.Rect.MakeLTRB(0, yy - esp, OW, yy - esp * 0.55), pt(0xFFFFFFFF, 0.18))
    gk = _cl((k - 0.45) / 0.55)                             # a luz da máquina lá embaixo
    if gk > 0:
        g = skia.GradientShader.MakeRadial((OW / 2, OH * 1.05), OH * (0.4 + 0.8 * gk), [0xFFBFF6FF, 0x8836C8E0, 0x00000000], [0.0, 0.35, 1.0])
        cv.drawPaint(skia.Paint(Shader=g, Alphaf=gk))
    for i in range(40):                                    # poeira passando (velocidade)
        yy = ((_hash(i, 8) - k * 3.5) % 1.0) * OH; x = _hash(i, 9) * OW
        cv.drawLine(x, yy, x, yy + 60 + 80 * _hash(i, 10), borda(0xFFE8D6BF, 3, 0.35))
    return GF.snap(s)


# ============================================================ a máquina
def energia(cv, pts, t, k=1.0, cor=CIANO, vel=1.6, n=4, larg=1.0):
    """Pulsos de energia correndo por uma linha (lista de pontos na tela), de baixo para cima."""
    if k <= 0 or len(pts) < 2:
        return
    path = skia.Path(); path.moveTo(*pts[0])
    for p in pts[1:]:
        path.lineTo(*p)
    gl = borda(cor, 10 * larg, 0.25 * k); gl.setMaskFilter(_blur(8 * larg)); cv.drawPath(path, gl)
    seg = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]; tot = sum(seg) + 1e-6
    for j in range(n):
        f = (t * vel + j / n) % 1.0; d = f * tot
        for i, L in enumerate(seg):
            if d <= L:
                q = d / max(L, 1e-6); x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * q; y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * q; break
            d -= L
        else:
            x, y = pts[-1]
        g = pt(cor, 0.9 * k); g.setMaskFilter(_blur(14 * larg)); cv.drawCircle(x, y, 18 * larg, g)
        cv.drawCircle(x, y, 6 * larg, pt(0xFFFFFFFF, 0.95 * k))


def faiscas(cv, x, y, u, t, k=1.0, semente=5, cor=0xFFFFD27A, n=26):
    """Faíscas saltando (arcos balísticos curtos que caem), em rajadas."""
    if k <= 0:
        return
    for i in range(n):
        ciclo = 0.55 + 0.4 * _hash(i, semente)
        f = ((t + _hash(i, semente + 1) * ciclo) % ciclo) / ciclo
        ang = -math.pi / 2 + (_hash(i, semente + 2) - 0.5) * 2.6 + 0.1 * math.floor((t + _hash(i, semente + 1) * ciclo) / ciclo)
        v = u * (1.2 + 2.0 * _hash(i, semente + 3))
        px = x + math.cos(ang) * v * f; py = y + math.sin(ang) * v * f + u * 2.6 * f * f
        qx = x + math.cos(ang) * v * max(0, f - 0.08); qy = y + math.sin(ang) * v * max(0, f - 0.08) + u * 2.6 * max(0, f - 0.08) ** 2
        cv.drawLine(qx, qy, px, py, borda(cor if i % 4 else 0xFFFFFFFF, max(1.5, u * 0.03), (1 - f) * k))
    g = pt(cor, 0.5 * k * (0.6 + 0.4 * math.sin(t * 37))); g.setMaskFilter(_blur(u * 0.4)); cv.drawCircle(x, y, u * 0.5, g)


def nucleo_racha(cv, x, y0, y1, w, k, t):
    """Rachaduras vermelho-brancas subindo pelo núcleo (sobrecarga)."""
    if k <= 0:
        return
    for r in range(6):
        path = skia.Path(); xx = x + (_hash(r, 41) - 0.5) * w * 0.8; yy = y0
        path.moveTo(xx, yy); m = int(10 * _cl(k * 1.4 - r * 0.07))
        for j in range(m):
            xx += (_hash(r * 17 + j, 42) - 0.5) * w * 0.5; yy -= (y0 - y1) / 10; path.lineTo(xx, yy)
        gl = borda(VERMELHO, w * 0.12, 0.6 * k); gl.setMaskFilter(_blur(w * 0.06)); cv.drawPath(path, gl)
        cv.drawPath(path, borda(0xFFFFF1E6, w * 0.025, 0.95 * k * (0.8 + 0.2 * math.sin(t * 23 + r))))


def giroflex(img, t, k):
    """A luz vermelha girando do alarme: a tela fica vermelha em pulsos."""
    if k <= 0:
        return img
    p = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 1.6)
    f = img.astype(np.float32); f = f * (1 - 0.22 * k * p) + np.array([255, 40, 30], np.float32) * 0.22 * k * p
    return np.clip(f, 0, 255).astype(np.uint8)


def alavanca(cv, x, y, u, ang, k_luz=0.0):
    """A alavanca sobre o pedestal (base em x, y; u = px por m). ang: 0 = em pé (ligada), 75 = puxada (desligada)."""
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 0.22 * u, y - 0.1 * u, 0.44 * u, 0.16 * u), 0.04 * u, 0.04 * u), pt(0xFF3A3F47))
    cv.save(); cv.translate(x, y - 0.02 * u); cv.rotate(-ang)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-0.04 * u, -0.85 * u, 0.08 * u, 0.85 * u), 0.03 * u, 0.03 * u), pt(0xFF8C939C))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-0.08 * u, -1.0 * u, 0.16 * u, 0.2 * u), 0.06 * u, 0.06 * u), pt(0xFFC8392C))
    cv.restore()
    if k_luz > 0:
        g = pt(VERMELHO, 0.6 * k_luz); g.setMaskFilter(_blur(0.15 * u)); cv.drawCircle(x, y - 0.05 * u, 0.12 * u, g)


def valvula(cv, x, y, u, giro):
    """O volante (válvula) sobre o pedestal: roda vista de frente, girando."""
    R = 0.42 * u
    cv.drawCircle(x, y, R, borda(0xFFB8402F, 0.07 * u))
    cv.save(); cv.translate(x, y); cv.rotate(giro)
    for i in range(4):
        cv.save(); cv.rotate(i * 45); cv.drawLine(-R, 0, R, 0, borda(0xFF9A3326, 0.045 * u)); cv.restore()
    cv.restore()
    cv.drawCircle(x, y, 0.08 * u, pt(0xFF5A5F67))


def tela_conteudo(cv, quad, t, i, k_red=0.0, img=None, k=1.0):
    """Conteúdo de uma tela do console (quad = 4 cantos na tela, em ordem): fundo, uma moldura oval com um futuro (img),
    linhas de varredura e, na sobrecarga, triângulos de alerta vermelhos piscando. Sem texto."""
    if k <= 0:
        return
    xs = [q[0] for q in quad]; ys = [q[1] for q in quad]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    w, h = x1 - x0, y1 - y0
    if w < 6 or h < 6:
        return
    path = skia.Path(); path.moveTo(*quad[0])
    for q in quad[1:]:
        path.lineTo(*q)
    path.close()
    cv.save(); cv.clipPath(path, doAntiAlias=True)
    base = 0xFF0F3442 if k_red < 0.5 else 0xFF3A0E0C
    cv.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), pt(base, k))
    pisca = 0.75 + 0.25 * math.sin(t * 7 + i * 1.7)
    if img is not None:
        ow_, oh_ = w * 0.7, h * 0.72; ox, oy = x0 + w / 2, y0 + h * 0.47
        oval = skia.Path().addOval(skia.Rect.MakeXYWH(ox - ow_ / 2, oy - oh_ / 2, ow_, oh_))
        cv.save(); cv.clipPath(oval, doAntiAlias=True)
        im = cv2.resize(img, (max(2, int(ow_)), max(2, int(ow_ * img.shape[0] / img.shape[1]))))
        if k_red > 0:
            im = (im.astype(np.float32) * (1 - 0.6 * k_red) + np.array([255, 60, 40]) * 0.6 * k_red * (im.mean(axis=2, keepdims=True) / 255)).astype(np.uint8)
        cv.drawImage(GF.skimg(np.ascontiguousarray(im)), ox - ow_ / 2, oy - im.shape[0] / 2, skia.SamplingOptions(), skia.Paint(Alphaf=k * pisca))
        cv.restore()
        cv.drawOval(skia.Rect.MakeXYWH(ox - ow_ / 2, oy - oh_ / 2, ow_, oh_), borda(CIANO if k_red < 0.5 else VERMELHO, max(1.5, w * 0.025), 0.9 * k))
    for j in range(int(h / 4)):                                # linhas de varredura
        cv.drawLine(x0, y0 + j * 4, x1, y0 + j * 4, borda(0xFF000000, 1, 0.18 * k))
    yv = y0 + ((t * 0.6 + i * 0.23) % 1.0) * h
    cv.drawRect(skia.Rect.MakeLTRB(x0, yv, x1, yv + h * 0.05), pt(0xFFFFFFFF, 0.08 * k))
    if k_red > 0.3 and (t * 3 + i) % 1.0 < 0.6:
        cx, cy, r = x0 + w * 0.82, y0 + h * 0.2, h * 0.13
        tri = skia.Path(); tri.moveTo(cx, cy - r); tri.lineTo(cx + r, cy + r * 0.8); tri.lineTo(cx - r, cy + r * 0.8); tri.close()
        cv.drawPath(tri, pt(0xFFFFD24A, k)); cv.drawLine(cx, cy - r * 0.3, cx, cy + r * 0.3, borda(0xFF000000, r * 0.18, k))
    cv.restore()


def parede_telas(t, imgs, k_red=0.0, zoom=1.0, troca=None):
    """Insert: as telas do console de perto, cada uma com uma moldura oval e um futuro (as cenas dos EPs 1–3) piscando.
    troca = (índice, k): uma oval muda de cor (o destino mudado)."""
    s, cv = _surf(); cv.drawPaint(pt(0xFF06080C))
    cv.save(); cv.translate(OW / 2, OH / 2); cv.scale(zoom, zoom); cv.translate(-OW / 2, -OH / 2)
    W, H = OW * 0.44, OH * 0.2; gx, gy = OW * 0.04, OH * 0.025
    i = 0
    for r in range(4):
        for c in range(2):
            x0 = OW * 0.05 + c * (W + gx); y0 = OH * 0.08 + r * (H + gy)
            cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0 - 14, y0 - 14, W + 28, H + 28), 12, 12), pt(0xFF2A2F37))
            kr = k_red
            if troca is not None and troca[0] == i:
                kr = max(kr, troca[1])
            tela_conteudo(cv, [(x0, y0), (x0 + W, y0), (x0 + W, y0 + H), (x0, y0 + H)], t, i, kr, imgs[i % len(imgs)] if imgs else None)
            i += 1
    cv.restore()
    g = skia.GradientShader.MakeRadial((OW / 2, OH / 2), OH * 0.8, [0x00000000, 0xAA000000]); cv.drawPaint(skia.Paint(Shader=g))
    return GF.snap(s)


def implosao(img, k, cx=OW / 2, cy=OH * 0.45):
    """O núcleo se apaga: a imagem é puxada para o centro (0–0,5), clarão branco (≈0,5) e tudo escurece (0,5–1)."""
    if k <= 0:
        return img
    if k < 0.5:
        a = _sv(k / 0.5); h, w = img.shape[:2]
        y, x = np.mgrid[0:h, 0:w].astype(np.float32); dx, dy = x - cx, y - cy; r = np.sqrt(dx * dx + dy * dy) + 1e-3
        f = 1 + 0.35 * a * np.exp(-r / (OW * 0.6))
        out = cv2.remap(img, (cx + dx * f).astype(np.float32), (cy + dy * f).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return GM.clarao(out, 0.9 * _sv((k - 0.3) / 0.2))
    a = _sv((k - 0.5) / 0.5)
    out = GM.clarao(img, 0.95 * (1 - _sv((k - 0.5) / 0.15)))
    return (out.astype(np.float32) * (1 - 0.82 * a)).astype(np.uint8)


# ============================================================ a cidade em perigo
def vapor(cv, x, y, u, t, k=1.0, semente=6):
    """Vapor subindo do bueiro (coluna branca que se espalha)."""
    if k <= 0:
        return
    for i in range(18):
        f = (t * 0.7 + _hash(i, semente)) % 1.0; r = u * (0.15 + 0.6 * f)
        px = x + (_hash(i, semente + 1) - 0.5) * u * 0.4 + f * u * 0.3 * math.sin(i); py = y - f * u * 2.6
        p = pt(0xFFF2F2EE, 0.22 * (1 - f) * k); p.setMaskFilter(_blur(r * 0.6)); cv.drawCircle(px, py, r, p)


def mascara_bairros(k, semente=7, nx=5, ny=9, dir_=1):
    """Máscara 0..1 (1 = apagado) por blocos de bairro, apagando em ordem (de um lado da tela ao outro, com sorte)."""
    m = np.zeros((ny, nx), np.float32)
    for j in range(ny):
        for i in range(nx):
            lim = 0.08 + 0.75 * ((i if dir_ > 0 else nx - 1 - i) / (nx - 1)) * 0.6 + 0.35 * _hash(i * 31 + j, semente)
            m[j, i] = _cl((k - lim) / 0.06)
    return cv2.GaussianBlur(cv2.resize(m, (OW, OH), interpolation=cv2.INTER_NEAREST), (0, 0), 18)


def tampa_luz(cv, quad, t, k):
    """A luz ciano vazando pelas frestas da tampa (quad = 4 cantos na tela)."""
    if k <= 0:
        return
    path = skia.Path(); path.moveTo(*quad[0])
    for q in quad[1:]:
        path.lineTo(*q)
    path.close()
    pul = 0.8 + 0.2 * math.sin(t * 9)
    g = borda(CIANO, 18, 0.45 * k * pul); g.setMaskFilter(_blur(12)); cv.drawPath(path, g)
    cv.drawPath(path, borda(0xFFD6FDFF, 3, 0.95 * k * pul))


def buraco_tampa(cv, quad, k, t):
    """O vão aberto da tampa: escuro com a luz ciano subindo lá de baixo."""
    if k <= 0:
        return
    path = skia.Path(); path.moveTo(*quad[0])
    for q in quad[1:]:
        path.lineTo(*q)
    path.close()
    cv.drawPath(path, pt(0xFF05080B, k))
    cx = sum(q[0] for q in quad) / 4; cy = sum(q[1] for q in quad) / 4; w = max(q[0] for q in quad) - min(q[0] for q in quad)
    cv.save(); cv.clipPath(path, doAntiAlias=True)
    g = pt(CIANO, 0.7 * k * (0.85 + 0.15 * math.sin(t * 6))); g.setMaskFilter(_blur(w * 0.25)); cv.drawCircle(cx, cy + w * 0.1, w * 0.4, g)
    for j in range(3):                                         # os primeiros degraus da escada em caracol
        y = cy - w * 0.05 + j * w * 0.12; cv.drawLine(cx - w * 0.3 + j * w * 0.1, y, cx + w * 0.1 + j * w * 0.1, y, borda(0xFF6A727C, w * 0.04, 0.8 * k))
    cv.restore()
    g2 = pt(CIANO, 0.3 * k); g2.setMaskFilter(_blur(w * 0.4)); cv.drawCircle(cx, cy - w * 0.4, w * 0.6, g2)


def chapa(cv, quad, a=1.0):
    """A tampa de chapa xadrez (para desenhar a tampa levantando: quad = 4 cantos na tela)."""
    path = skia.Path(); path.moveTo(*quad[0])
    for q in quad[1:]:
        path.lineTo(*q)
    path.close()
    cv.drawPath(path, pt(0xFF4C5056, a)); cv.drawPath(path, borda(0xFF2A2D31, 3, a))
    cv.save(); cv.clipPath(path, doAntiAlias=True)
    (x0, y0), (x1, y1), (x2, y2) = quad[0], quad[1], quad[3]
    for i in range(1, 9):
        for j in range(1, 9):
            u_, v_ = i / 9, j / 9; px = x0 + (x1 - x0) * u_ + (x2 - x0) * v_; py = y0 + (y1 - y0) * u_ + (y2 - y0) * v_
            cv.drawLine(px - 4, py - 2, px + 4, py + 2, borda(0xFF7A8088, 2, 0.7 * a))
    cv.restore()


# ============================================================ o poder sumindo
def vitrine(img, t, k=1.0):
    """O close visto como REFLEXO numa vitrine: azulado, menos contraste, faixas de luz diagonais e o caixilho."""
    if k <= 0:
        return img
    f = img.astype(np.float32)
    f = f * 0.82 + np.array([30, 40, 52], np.float32) * k
    s, cv = _surf(np.clip(f, 0, 255).astype(np.uint8))
    for i, (x, w) in enumerate(((0.18, 0.09), (0.32, 0.04), (0.71, 0.12))):
        p = skia.Path(); xx = (x + 0.02 * math.sin(t * 0.4 + i)) * OW
        p.moveTo(xx, 0); p.lineTo(xx + w * OW, 0); p.lineTo(xx + w * OW - OW * 0.35, OH); p.lineTo(xx - OW * 0.35, OH); p.close()
        g = pt(0xFFFFFFFF, 0.07 * k); g.setMaskFilter(_blur(10)); cv.drawPath(p, g)
    cv.drawRect(skia.Rect.MakeLTRB(OW * 0.9, 0, OW, OH), pt(0xFF23262B, 0.85 * k))
    cv.drawRect(skia.Rect.MakeLTRB(0, OH * 0.93, OW, OH), pt(0xFF23262B, 0.85 * k))
    return GF.snap(s)


def brilho_olho(cv, x, y, u, k_sai):
    """O último brilho ciano do olho: aceso (0), saindo do olho e subindo, e apagando (1)."""
    if k_sai >= 1:
        return
    a = 1 - _sv(k_sai); dy = -u * 1.5 * _sv(k_sai); dx = u * 0.4 * _sv(k_sai)
    g = pt(CIANO, 0.75 * a); g.setMaskFilter(_blur(u * 0.25)); cv.drawCircle(x + dx, y + dy, u * (0.28 - 0.12 * k_sai), g)
    cv.drawCircle(x + dx, y + dy, u * 0.06 * a, pt(0xFFFFFFFF, a))


def anel_falha(cv, x, y, u, t, k):
    """O anel do toque TENTA abrir: arcos ciano incompletos que piscam (0–0,5) e se desfazem em partículas que caem (0,5–1)."""
    if k <= 0:
        return
    if k < 0.55:
        kk = k / 0.55
        for i in range(3):
            if (t * 9 + i * 0.4) % 1.0 < 0.3:
                continue
            r = u * (0.2 + 0.7 * kk * (1 - 0.25 * i)); a0 = 360 * _hash(i, 61) + t * 40
            cv.drawArc(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), a0, 140 + 60 * _hash(i, 62), False, borda(CIANO, max(2.0, u * 0.04), 0.7 * (1 - 0.3 * i)))
        g = pt(CIANO, 0.35 * kk); g.setMaskFilter(_blur(u * 0.2)); cv.drawCircle(x, y, u * 0.25, g)
    else:
        f = (k - 0.55) / 0.45
        for i in range(30):
            a = 2 * math.pi * _hash(i, 63); r = u * (0.3 + 0.6 * _hash(i, 64))
            px = x + math.cos(a) * r * (1 + 0.3 * f); py = y + math.sin(a) * r * (1 + 0.2 * f) + u * 1.1 * f * f
            cv.drawCircle(px, py, max(1.5, u * 0.03 * (1 - f)), pt(CIANO, 0.8 * (1 - f)))


def particulas_sobem(cv, t, k, x0=OW * 0.5, y0=OH * 0.62, larg=OW * 0.5, n=60):
    """Partículas ciano subindo e sumindo no céu."""
    if k <= 0:
        return
    for i in range(n):
        f = _cl((k * 1.3 - _hash(i, 71) * 0.3)) if k < 1 else 1.0
        f = (f + 0.15 * ((t * 0.4 + _hash(i, 72)) % 1.0)) % 1.0
        px = x0 + (_hash(i, 73) - 0.5) * larg + math.sin(t * 1.5 + i) * 18; py = y0 - f * OH * 0.6
        a = (1 - f) * min(1.0, k * 2)
        g = pt(CIANO, 0.55 * a); g.setMaskFilter(_blur(6)); cv.drawCircle(px, py, 7, g); cv.drawCircle(px, py, 2.5, pt(0xFFFFFFFF, a))


def relogio_comum(t, k_luz, zoom=1.0, k_part=0.0, fundo=None, segundos_t=0.0):
    """Insert do pulso: a luz escorre do mostrador (k_luz 1 → 0) e ele fica um relógio comum, com o ponteiro dos segundos
    (vermelho, fino) andando em passos de 1 s; partículas ciano saem do vidro e sobem."""
    img = G3.relogio_close(t, k_aceso=k_luz, branco=0.0, zoom=zoom, fundo=fundo)
    s, cv = _surf(img)
    a = math.radians(-28); cx = OW / 2 + 35 * zoom * math.cos(a); cy = OH * 0.5 + 35 * zoom * math.sin(a); ri = 205 * 0.8 * zoom
    if k_luz < 0.6:
        seg = math.floor(segundos_t); ang = math.radians(-90 + 6 * (seg + 14) - 28 + 0) + math.radians(28)
        av = 1 - k_luz / 0.6
        cv.drawLine(cx, cy, cx + math.cos(ang) * ri * 0.78, cy + math.sin(ang) * ri * 0.78, borda(0xFFD23A2E, ri * 0.025, av))
        cv.drawCircle(cx, cy, ri * 0.05, pt(0xFFD23A2E, av))
    if k_part > 0:
        particulas_sobem(cv, t, k_part, cx, cy, ri * 1.4, 40)
    return GF.snap(s)


# ============================================================ o fim
def cartela_fim(img, t, k):
    """Cartão final: 'FIM DA' + 'MINISSÉRIE' e a marca do canal, exatamente "MODO CURIOSO". Sem gancho."""
    if k <= 0:
        return img
    f = img.astype(np.float32) * (1 - 0.6 * _cl(k * 1.5)); s, cv = _surf(f.astype(np.uint8))
    e = GF.pop(_cl(k * 1.8))
    GF.centro(cv, "FIM DA", OW / 2, OH * 0.40, 96 * e, GF.BRANCO)
    fo = skia.Font(GF.ROBOTO, 160 * e); txt = "MINISSÉRIE"; w = fo.measureText(txt)
    GF.texto_contorno(cv, txt, OW / 2 - w / 2, OH * 0.40 + 170 * e, fo, GF.AMARELO, w=20 * e)
    g = borda(0xFFFFC870, 8, 0.8 * _cl(k * 2)); g.setMaskFilter(_blur(6))
    cv.drawLine(OW * 0.18, OH * 0.40 + 220, OW * 0.18 + OW * 0.64 * _sv(k * 1.5), OH * 0.40 + 220, g)
    if k > 0.35:
        e2 = GF.pop((k - 0.35) * 2.5); fo = skia.Font(GF.ROBOTO, 84 * e2); w1, w2, esp = fo.measureText("MODO"), fo.measureText("CURIOSO"), fo.measureText(" ")
        x = OW / 2 - (w1 + esp + w2) / 2; y = OH * 0.62
        GF.texto_contorno(cv, "MODO", x, y, fo, GF.BRANCO, w=10); GF.texto_contorno(cv, "CURIOSO", x + w1 + esp, y, fo, GF.AMARELO, w=10)
    return GF.snap(s)
