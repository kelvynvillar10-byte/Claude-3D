#!/usr/bin/env python3
"""EP12 (muro, Parte 2): grafismo 2D próprio.
- Objetos: a xícara de café com vapor (Seu Sebastião), moedas de ouro subindo da cidade para a mansão.
- Sinais: fios de marionete sobre os moradores, lágrimas, risada ("HA HA"), onda do grito, rachaduras no muro com luz,
  poeira da queda, confete da união.
- Acabamento de flashback: moldura oval escura com tom sépia (como a volta ao passado da referência v22).
- Inserts: o jornal do bairro (cabeçalho do canal "MODO CURIOSO", ID-004), o muro de "MENTIRAS" desmanchando, cartela final.
Nada de marca de terceiros.
"""
import math, sys
from pathlib import Path
import numpy as np, cv2, skia

RAIZ = Path(__file__).resolve().parents[3]
for sub in ("ep02_presente_videogame", "ep08_clone", "ep09_dias_de_vida", "ep10_muro"):
    sys.path.insert(0, str(RAIZ / "producoes" / sub / "codigo"))
import graficos_ep02 as GF                                       # noqa: E402
import graficos_ep08 as G8                                       # noqa: E402
import graficos_ep10 as G10                                      # noqa: E402
from graficos_ep02 import pt, borda, pop, centro, texto_contorno, ROBOTO, NUNITO, AMARELO, BRANCO, OW, OH   # noqa: E402,F401
from graficos_ep08 import _blur, _rr, VERMELHO                   # noqa: E402,F401

OURO, OURO_ESC, OURO_CLARO = G10.OURO, G10.OURO_ESC, G10.OURO_CLARO
TINTA = 0xFF2A2420


def _cl(x):
    return min(1.0, max(0.0, x))


# ====================================================================== objetos
def xicara(cv, x, y, u, t, k=1.0, vapor=1.0):
    """Xícara branca com pires (x, y = onde a mão segura a asa). u = px por cabeça."""
    if k <= 0:
        return
    s = 0.34 * u * k
    cv.save(); cv.translate(x, y)
    cv.drawOval(skia.Rect.MakeXYWH(-s * 0.95, s * 0.42, s * 1.9, s * 0.32), pt(0xFFF2EEE6)); cv.drawOval(skia.Rect.MakeXYWH(-s * 0.95, s * 0.42, s * 1.9, s * 0.32), borda(0xFFBDB3A3, 2))
    p = skia.Path(); p.moveTo(-s * 0.55, -s * 0.35); p.lineTo(s * 0.55, -s * 0.35); p.quadTo(s * 0.5, s * 0.5, 0, s * 0.52); p.quadTo(-s * 0.5, s * 0.5, -s * 0.55, -s * 0.35); p.close()
    cv.drawPath(p, pt(0xFFFBF8F2)); cv.drawPath(p, borda(0xFFC9BFAE, 2))
    cv.drawOval(skia.Rect.MakeXYWH(-s * 0.55, -s * 0.45, s * 1.1, s * 0.2), pt(0xFF5A3420))
    cv.drawArc(skia.Rect.MakeXYWH(s * 0.4, -s * 0.2, s * 0.42, s * 0.42), -80, 200, False, borda(0xFFF2EEE6, max(2, s * 0.11)))
    cv.drawRect(skia.Rect.MakeXYWH(-s * 0.4, -s * 0.12, s * 0.8, s * 0.07), pt(OURO, 0.9))
    cv.restore()
    if vapor > 0:
        GF.vapor(cv, x, y - s * 0.55, t, forca=vapor, esc=u / 160.0)


def moeda(cv, x, y, r, giro=0.0, a=1.0):
    w = max(1.0, r * abs(math.cos(giro)))
    cv.drawOval(skia.Rect.MakeXYWH(x - w, y - r, 2 * w, 2 * r), pt(OURO_ESC, a))
    cv.drawOval(skia.Rect.MakeXYWH(x - w * 0.86, y - r * 0.86, 1.72 * w, 1.72 * r), pt(OURO, a))
    cv.drawOval(skia.Rect.MakeXYWH(x - w * 0.5, y - r * 0.62, w * 0.45, r * 0.5), pt(OURO_CLARO, 0.8 * a))


def moedas_subindo(cv, a, b, t, k=1.0, n=26, r=18.0, curva=-0.25, semente=3):
    """Fluxo de moedas de a (a cidade) até b (a mansão), em arco, com brilho."""
    if k <= 0:
        return
    rng = np.random.default_rng(semente); ax, ay = a; bx, by = b
    mx, my = (ax + bx) / 2 + curva * (by - ay), (ay + by) / 2 - curva * (bx - ax) * 0.0 - abs(curva) * abs(bx - ax)
    for i in range(n):
        f = ((t * 0.55 + i / n) % 1.0)
        if f > k:
            continue
        x = (1 - f) ** 2 * ax + 2 * (1 - f) * f * mx + f * f * bx + rng.normal(0, 8); y = (1 - f) ** 2 * ay + 2 * (1 - f) * f * my + f * f * by
        moeda(cv, x, y, r * (0.7 + 0.5 * rng.random()) * (1.1 - 0.4 * f), giro=t * 6 + i, a=min(1.0, 4 * f) * min(1.0, 4 * (1 - f)))
    G10.brilhos_ouro(cv, bx, by, 60, t, k)


def fios_marionete(cv, cruz, alvos, t, k=1.0, cor=0xFFF4F1EA):
    """A cruzeta de marionete lá no alto e um fio até cada morador (alvos = topo da cabeça/mãos na tela)."""
    if k <= 0:
        return
    cx, cy = cruz; L = 230
    ang = 6 * math.sin(t * 1.3)
    cv.save(); cv.translate(cx, cy); cv.rotate(ang)
    cv.drawRRect(_rr(-L, -10, 2 * L, 20, 8), pt(0xFF7A4A24)); cv.drawRRect(_rr(-12, -L * 0.5, 24, L, 8), pt(0xFF8B5A2B))
    cv.restore()
    for i, (x, y) in enumerate(alvos):
        ox = cx + (i - (len(alvos) - 1) / 2) * (2 * L / max(1, len(alvos) - 1)) * math.cos(math.radians(ang))
        yy = cy + (y - cy) * k
        cv.drawLine(ox, cy, x + 4 * math.sin(t * 2 + i), yy, borda(cor, 2.2, 0.85))


def lagrimas(cv, x, y, u, t, k=1.0, lado=(-1, 1)):
    """Duas trilhas de lágrima descendo do olho (x, y = centro da cabeça; u = px por cabeça)."""
    if k <= 0:
        return
    for s in lado:
        ex, ey = x + s * 0.17 * u, y + 0.02 * u
        comp = 0.28 * u * k
        cv.drawLine(ex, ey, ex + s * 0.02 * u, ey + comp, borda(0xFF8ED3FF, 0.035 * u, 0.85))
        f = (t * 1.6 + (0 if s < 0 else 0.5)) % 1.0
        gy = ey + comp * f
        cv.drawCircle(ex + s * 0.02 * u, gy, 0.035 * u, pt(0xFFBDE8FF, 0.95))


def risada(cv, x, y, u, t, k=1.0):
    if k <= 0:
        return
    for i, ch in enumerate(("HA", "HA", "HA")):
        ph = t * 7 + i * 1.1; e = pop(_cl(k * 3 - i * 0.6))
        if e <= 0:
            continue
        xx = x + (0.9 + 0.55 * i) * u; yy = y - (0.35 + 0.3 * i) * u + math.sin(ph) * 0.06 * u
        f = skia.Font(NUNITO, 0.42 * u * e); cv.save(); cv.translate(xx, yy); cv.rotate(-12 + 8 * math.sin(ph))
        texto_contorno(cv, ch, 0, 0, f, AMARELO, w=max(4, 0.05 * u)); cv.restore()


def onda_grito(cv, x, y, u, t, k=1.0, lado=1):
    """Arcos do grito saindo da boca, em pulsos (x, y = boca)."""
    if k <= 0:
        return
    for i in range(3):
        f = (t * 2.2 + i / 3) % 1.0; r = (0.3 + 1.6 * f) * u
        cv.drawArc(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), -35 if lado > 0 else 145, 70, False, borda(BRANCO, max(3, 0.06 * u * (1 - f)), (1 - f) * k))


def rachaduras(cv, cx, cy, s, k, semente=5, luz=0xFFFFD27A):
    """Rede de rachaduras que cresce a partir de (cx, cy) até o raio s (k 0→1), com brilho quente dentro."""
    if k <= 0:
        return
    rng = np.random.default_rng(semente)
    galhos = [(cx, cy, rng.uniform(0, 2 * math.pi), s, 0) for _ in range(7)]
    cam = skia.Path()
    while galhos:
        x, y, a, L, nv = galhos.pop()
        n = 6; px, py = x, y; cam.moveTo(px, py)
        for j in range(n):
            if (j + 1) / n > k * (1.6 - 0.25 * nv):
                break
            a += rng.normal(0, 0.35); px += math.cos(a) * L / n; py += math.sin(a) * L / n; cam.lineTo(px, py)
            if nv < 2 and rng.random() < 0.25:
                galhos.append((px, py, a + rng.choice([-1, 1]) * rng.uniform(0.5, 1.1), L * 0.5, nv + 1)); cam.moveTo(px, py)
    pb = borda(luz, max(4, s * 0.02), 0.65 * k); pb.setMaskFilter(_blur(max(4, s * 0.02))); cv.drawPath(cam, pb)
    cv.drawPath(cam, borda(0xFF1E1714, max(2.5, s * 0.008), 0.95))
    cv.drawPath(cam, borda(luz, max(1.0, s * 0.003), 0.9 * k))


def poeira_queda(cv, W, H, y_base, t, k=1.0, cor=0xFFD9CBB2, semente=11):
    """Nuvem de poeira levantando de uma linha (y_base) quando o muro cai."""
    if k <= 0:
        return
    rng = np.random.default_rng(semente)
    for i in range(46):
        x = rng.uniform(-0.1, 1.1) * W; r = rng.uniform(0.05, 0.16) * W * (0.4 + 0.9 * k)
        y = y_base - rng.uniform(0, 0.25) * H * k - 0.03 * H * math.sin(t + i)
        cv.drawCircle(x + 20 * math.sin(t * 0.7 + i), y, r, pt(cor, 0.22 * k, MaskFilter=_blur(r * 0.35)))


def confete(cv, t, k):
    G8.confete(cv, t, k)


def moldura_oval(img, k=1.0, sepia=0.6):
    """Flashback: tom sépia e moldura oval escura com borda suave (img uint8 RGB)."""
    if k <= 0:
        return img
    H, W = img.shape[:2]; f = img.astype(np.float32) / 255.0
    lum = (0.299 * f[..., 0] + 0.587 * f[..., 1] + 0.114 * f[..., 2])[..., None]
    sep = np.concatenate([lum * 1.07, lum * 0.92, lum * 0.72], 2)
    f = f * (1 - sepia * k) + sep * sepia * k
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W * 0.46)) ** 2 + ((yy - H * 0.47) / (H * 0.36)) ** 2)
    m = np.clip((r - 0.92) / 0.12, 0, 1)[..., None] * k
    f = f * (1 - m) + np.array([0.06, 0.04, 0.03], np.float32) * m
    anel = np.exp(-((r - 0.97) / 0.025) ** 2)[..., None] * k
    f = f + anel * np.array([0.55, 0.42, 0.25], np.float32) * 0.6
    return (np.clip(f, 0, 1) * 255).astype(np.uint8)


# ====================================================================== inserts
def jornal_bairro(t, k, manchete=("DUDU REVELA", "A GRANDE MENTIRA"), sub="O muro caiu e a cidade se uniu"):
    s = skia.Surface(OW, OH); cv = s.getCanvas(); GF.fundo_insert(cv, t, 0xFF1E1A30, 0xFF3A2814)
    e = pop(min(1.0, k * 1.6)); w = 860 * e; h = w * 1.25
    cv.save(); cv.translate(OW / 2, OH * 0.48); cv.rotate(-3 + 2 * (1 - e) * 20)
    cv.drawRect(skia.Rect.MakeXYWH(-w / 2 + 14, -h / 2 + 20, w, h), pt(0xFF000000, 0.4, MaskFilter=_blur(20)))
    cv.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt(0xFFEFE8D6))
    f = skia.Font(ROBOTO, w * 0.12); tw = f.measureText("MODO CURIOSO"); cv.drawString("MODO CURIOSO", -tw / 2, -h / 2 + w * 0.15, f, pt(TINTA))
    cv.drawLine(-w * 0.45, -h / 2 + w * 0.19, w * 0.45, -h / 2 + w * 0.19, borda(TINTA, 4))
    f2 = skia.Font(ROBOTO, w * 0.095)
    for i, ln in enumerate(manchete):
        cv.drawString(ln, -f2.measureText(ln) / 2, -h / 2 + w * (0.33 + 0.11 * i), f2, pt(0xFFB3241D if i == 1 else TINTA))
    f3 = skia.Font(NUNITO, w * 0.042); cv.drawString(sub, -f3.measureText(sub) / 2, -h / 2 + w * 0.6, f3, pt(TINTA))
    # "foto": o muro em pedaços e duas pessoas se abraçando (silhuetas)
    fx0, fy0, fw, fh = -w * 0.4, -h / 2 + w * 0.66, w * 0.8, w * 0.42
    cv.drawRect(skia.Rect.MakeXYWH(fx0, fy0, fw, fh), pt(0xFFB8AE98))
    for j in range(9):
        bx = fx0 + fw * (0.05 + 0.1 * j); bh = fh * (0.12 + 0.18 * ((j * 37) % 5) / 5)
        cv.drawRect(skia.Rect.MakeXYWH(bx, fy0 + fh - bh, fw * 0.08, bh), pt(0xFF7D7462))
    G8.silhueta_pessoa(cv, fx0 + fw * 0.42, fy0 + fh, fh * 0.7, 0xFF3D3731); G8.silhueta_pessoa(cv, fx0 + fw * 0.56, fy0 + fh, fh * 0.66, 0xFF3D3731)
    for j in range(5):
        y = fy0 + fh + w * (0.06 + 0.05 * j)
        if y < h / 2 - 20:
            cv.drawRect(skia.Rect.MakeXYWH(-w * 0.4, y, w * (0.8 - 0.1 * (j % 2)), w * 0.014), pt(0xFF8A8270))
    cv.restore()
    return GF.snap(s)


def insert_muro_mentiras(t, k_cai, k_texto=1.0):
    """O muro de tijolos; alguns tijolos têm a palavra MENTIRA; com k_cai os tijolos caem e a luz atravessa."""
    s = skia.Surface(OW, OH); cv = s.getCanvas()
    g = skia.GradientShader.MakeLinear([(0, 0), (0, OH)], [0xFFFFE2A8, 0xFFF59A5A]); cv.drawPaint(skia.Paint(Shader=g))
    rng = np.random.default_rng(9); bw, bh = 180, 78; f = skia.Font(ROBOTO, 30)
    for r in range(int(OH / bh) + 1):
        off = (bw / 2) * (r % 2)
        for c in range(-1, int(OW / bw) + 2):
            x = c * bw - off; y = r * bh
            atraso = rng.uniform(0, 0.7); q = _cl((k_cai - atraso) / 0.3)
            dy = 900 * q ** 2; rot = rng.uniform(-40, 40) * q
            if y + dy > OH + 100:
                continue
            cv.save(); cv.translate(x + bw / 2, y + bh / 2 + dy); cv.rotate(rot)
            cor = [0xFFA4532F, 0xFF9A4A29, 0xFFB15E36][int(rng.integers(3))]
            cv.drawRect(skia.Rect.MakeXYWH(-bw / 2 + 4, -bh / 2 + 4, bw - 8, bh - 8), pt(cor))
            cv.drawRect(skia.Rect.MakeXYWH(-bw / 2 + 4, -bh / 2 + 4, bw - 8, 10), pt(0xFFC97A4E, 0.6))
            if (r * 7 + c * 3) % 5 == 0 and k_texto > 0:
                tw = f.measureText("MENTIRA"); cv.drawString("MENTIRA", -tw / 2, 11, f, pt(0xFFF6E7C8, k_texto))
            cv.restore()
    return GF.snap(s)


def cartela_final(t, k):
    s = skia.Surface(OW, OH); cv = s.getCanvas(); GF.fundo_insert(cv, t, 0xFF1A1030, 0xFF3A2A10)
    e = pop(min(1, k * 2.0))
    for i, (ln, cor) in enumerate((("E TU,", AMARELO), ("TERIA CORAGEM", BRANCO), ("DE ENFRENTAR", BRANCO), ("SEU SEBASTIÃO?", AMARELO))):
        centro(cv, ln, OW / 2, OH * 0.26 + i * 140, 112 * e, cor)
    for j in range(6):            # o muro em pedaços embaixo
        bh = 120 + 60 * ((j * 37) % 4); cv.drawRect(skia.Rect.MakeXYWH(OW * 0.08 + j * OW * 0.145, OH * 0.7 - bh, OW * 0.12, bh), pt(0xFFB9B2A5))
    if k > 0.25:
        e2 = pop((k - 0.25) * 2.5); centro(cv, "SEGUE AÍ!", OW / 2, OH * 0.82, 140 * e2, BRANCO)
        f = skia.Font(ROBOTO, 64 * e2); w1, w2, esp = f.measureText("MODO"), f.measureText("CURIOSO"), f.measureText(" ")
        x = OW / 2 - (w1 + esp + w2) / 2; y = OH * 0.88
        texto_contorno(cv, "MODO", x, y, f, BRANCO, w=8); texto_contorno(cv, "CURIOSO", x + w1 + esp, y, f, AMARELO, w=8)
    return GF.snap(s)


# ====================================================================== edição da referência v23
def etiqueta(cv, txt, x, y, k=1.0, tam=46.0, cor=BRANCO, traco=None):
    """Etiqueta de dado (v23): texto pequeno branco com a unidade, sem caixa, junto do objeto; aparece com pop.
    traco=(x0, y0): fio fino do objeto até a etiqueta."""
    if k <= 0:
        return
    e = pop(_cl(k))
    if traco is not None:
        cv.drawLine(traco[0], traco[1], x, y + tam * 0.15, borda(cor, 3.0, 0.85 * _cl(k * 2)))
        cv.drawCircle(traco[0], traco[1], 6.0, pt(cor, 0.9 * _cl(k * 2)))
    f = skia.Font(NUNITO, tam * e)
    sh = pt(0xFF000000, 0.55 * _cl(k)); sh.setMaskFilter(_blur(5))
    w = f.measureText(txt)
    cv.drawString(txt, x - w / 2 + 2, y + 3, f, sh)
    cv.drawString(txt, x - w / 2, y, f, pt(cor, _cl(k * 1.5)))


def aneis(cv, x, y, r, t, k=1.0, cor=BRANCO):
    """Anéis de mira/impacto em volta do personagem (v23): dois círculos finos, o de fora tracejado girando."""
    if k <= 0:
        return
    e = pop(_cl(k))
    cv.drawCircle(x, y, r * e, borda(cor, 3.0, 0.55 * _cl(k)))
    p = borda(cor, 2.5, 0.4 * _cl(k)); p.setPathEffect(skia.DashPathEffect.Make([28.0, 18.0], t * 60.0))
    cv.drawCircle(x, y, r * 1.28 * e, p)
    for a in (0, 90, 180, 270):
        ca, sa = math.cos(math.radians(a + t * 25)), math.sin(math.radians(a + t * 25))
        cv.drawLine(x + ca * r * 0.88 * e, y + sa * r * 0.88 * e, x + ca * r * 1.12 * e, y + sa * r * 1.12 * e, borda(cor, 3.0, 0.6 * _cl(k)))


def lupa(img, cx, cy, r, fator=2.0, k=1.0, ox=None, oy=None):
    """Lupa circular (v23): o detalhe em (cx, cy) ampliado dentro de um círculo de borda branca fina, desenhado em (ox, oy)."""
    if k <= 0:
        return img
    H, W = img.shape[:2]; ox = cx if ox is None else ox; oy = cy if oy is None else oy
    rr = max(4, int(r * pop(_cl(k)))); s = r / fator
    x0, y0 = int(cx - s), int(cy - s); x1, y1 = int(cx + s), int(cy + s)
    if x1 <= 0 or y1 <= 0 or x0 >= W or y0 >= H:
        return img
    src = img[max(0, y0):min(H, y1), max(0, x0):min(W, x1)]
    src = cv2.copyMakeBorder(src, max(0, -y0), max(0, y1 - H), max(0, -x0), max(0, x1 - W), cv2.BORDER_REPLICATE)
    zoom = cv2.resize(src, (2 * rr, 2 * rr), interpolation=cv2.INTER_CUBIC)
    zoom = cv2.convertScaleAbs(zoom, alpha=1.3, beta=14)          # o detalhe "acende" dentro da lupa
    m = np.zeros((2 * rr, 2 * rr), np.float32); cv2.circle(m, (rr, rr), rr, 1.0, -1, cv2.LINE_AA)
    a0, b0 = int(oy - rr), int(ox - rr)
    ya, yb = max(0, a0), min(H, a0 + 2 * rr); xa, xb = max(0, b0), min(W, b0 + 2 * rr)
    if yb <= ya or xb <= xa:
        return img
    out = img.copy(); mm = m[ya - a0:yb - a0, xa - b0:xb - b0, None] * _cl(k * 2)
    out[ya:yb, xa:xb] = (out[ya:yb, xa:xb] * (1 - mm) + zoom[ya - a0:yb - a0, xa - b0:xb - b0] * mm).astype(out.dtype)
    cv2.circle(out, (int(ox), int(oy)), rr, (255, 255, 255) if out.shape[2] == 3 else (255, 255, 255, 255), 4, cv2.LINE_AA)
    return out


def nuvens_passando(cv, t, W, H, k=1.0, sentido=1, semente=7, cor=0xFFFFF4E6, sombra=0xFF8A7FA8):
    """Nuvens de primeiro plano passando rápido (paralaxe de velocidade; v22/v23): blocos fofos com a base sombreada."""
    if k <= 0:
        return
    rng = np.random.default_rng(semente)
    for i in range(9):
        camada = i % 3; vel = (0.55 + 0.35 * camada) * W; esc = 0.7 + 0.45 * camada
        y = H * (0.80 + 0.07 * camada + rng.uniform(-0.03, 0.03)) if i < 6 else H * rng.uniform(0.08, 0.2)
        x = ((rng.uniform(0, 1) * W * 2.2 - sentido * vel * t) % (W * 2.2)) - W * 0.6
        r = W * 0.13 * esc * (1.0 if i < 6 else 0.55)
        sh = pt(sombra, 0.45 * k); sh.setMaskFilter(_blur(r * 0.25))
        p = pt(cor, 0.96 * k); p.setMaskFilter(_blur(r * 0.035))
        bolas = [(dx * r, dy * r, rr * r) for dx, dy, rr in ((0, 0, 1.0), (0.9, 0.15, 0.8), (-0.85, 0.2, 0.75), (0.35, -0.45, 0.7), (-0.4, -0.35, 0.6))]
        for dx, dy, rr in bolas:
            cv.drawCircle(x + dx, y + dy + rr * 0.35, rr, sh)
        for dx, dy, rr in bolas:
            cv.drawCircle(x + dx, y + dy, rr, p)


def ceu_gradiente(cv, W, y_horiz, k=1.0, topo=0xFF2C3E86, meio=0xFFE9A27A):
    """Céu de fim de tarde por cima de um céu de placa muito claro: azul no alto, laranja perto do horizonte (multiplica)."""
    if k <= 0:
        return
    p = skia.Paint(BlendMode=skia.BlendMode.kMultiply)
    p.setShader(skia.GradientShader.MakeLinear([(0, 0), (0, y_horiz)], [topo, meio, 0x00FFFFFF], [0.0, 0.75, 1.0]))
    p.setAlphaf(k); cv.drawRect(skia.Rect.MakeLTRB(0, 0, W, y_horiz), p)


def ceu_janela(img, alfa, t, deriva=14.0, semente=7):
    """Céu de dia com mar de nuvens na abertura da janela (a mansão fica sobre as nuvens).
    Troca só a área clara e sem cor do fundo (o vidro estourado), atrás do personagem; a moldura (saturada) fica.
    img: RGB uint8 (tela); alfa: alfa do personagem na tela (0–1) ou None; t: tempo do vídeo (nuvens andam devagar)."""
    H, W = img.shape[:2]
    f = img.astype(np.float32) / 255.0
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
    L = f.max(axis=2); S = hsv[..., 1].astype(np.float32) / 255.0
    m = np.clip((L - 0.78) / 0.08, 0, 1) * np.clip((0.32 - S) / 0.12, 0, 1)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((15, 15), np.uint8))
    m = cv2.GaussianBlur(m, (0, 0), 4)
    if alfa is not None:
        m = m * (1 - np.clip(alfa, 0, 1))
    if m.max() < 0.05:
        return img
    ys, xs = np.nonzero(m > 0.5)
    if len(ys) < 50:
        return img
    y0, y1 = float(ys.min()), float(ys.max())
    rel = np.clip((np.arange(H, dtype=np.float32) - y0) / max(1.0, y1 - y0), 0, 1)[:, None, None]
    topo = np.array([0.42, 0.62, 0.93], np.float32); horiz = np.array([0.97, 0.88, 0.78], np.float32)
    ceu = np.broadcast_to(topo * (1 - rel) + horiz * rel, (H, W, 3)).copy()
    # nuvens: mar de nuvens no terço de baixo da abertura + alguns tufos soltos, andando devagar
    k = 4; h4, w4 = H // k, W // k
    nv = np.zeros((h4, w4), np.float32)
    rng = np.random.default_rng(semente)
    yb = (y0 + 0.62 * (y1 - y0)) / k
    for i in range(26):
        vel = rng.uniform(0.6, 1.4) * deriva / k
        cx = (rng.uniform(0, 1.4) * w4 + t * vel) % (1.4 * w4) - 0.2 * w4
        cy = yb + rng.uniform(-0.05, 0.45) * (y1 - y0) / k
        r = rng.uniform(0.06, 0.16) * w4
        for j in range(4):
            cv2.ellipse(nv, (int(cx + rng.uniform(-1.2, 1.2) * r), int(cy + rng.uniform(-0.35, 0.2) * r)),
                        (int(r * rng.uniform(0.7, 1.2)), int(r * rng.uniform(0.45, 0.7))), 0, 0, 360, 1.0, -1)
    for i in range(5):
        cx = (rng.uniform(0, 1.4) * w4 + t * deriva * 0.5 / k) % (1.4 * w4) - 0.2 * w4
        cy = (y0 + rng.uniform(0.12, 0.45) * (y1 - y0)) / k; r = rng.uniform(0.04, 0.08) * w4
        for j in range(3):
            cv2.ellipse(nv, (int(cx + rng.uniform(-1.5, 1.5) * r), int(cy + rng.uniform(-0.3, 0.3) * r)),
                        (int(r * 1.3), int(r * 0.55)), 0, 0, 360, 0.85, -1)
    nv = cv2.GaussianBlur(nv, (0, 0), 2.2)
    sombra = np.clip(cv2.GaussianBlur(np.roll(nv, -3, axis=0), (0, 0), 3.0) - nv, 0, 1) + 0.35 * np.clip(1 - cv2.GaussianBlur(nv, (0, 0), 1.2) / np.maximum(nv, 1e-3), 0, 1) * (nv > 0.05)
    nv = cv2.resize(nv, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    sombra = cv2.resize(sombra.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    branco = np.array([1.0, 0.99, 0.97], np.float32); base = np.array([0.78, 0.79, 0.90], np.float32)
    cor_nv = branco * (1 - sombra) + base * sombra
    ceu = ceu * (1 - np.clip(nv, 0, 1)) + cor_nv * np.clip(nv, 0, 1)
    out = f * (1 - m[..., None]) + ceu * m[..., None]
    return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)
