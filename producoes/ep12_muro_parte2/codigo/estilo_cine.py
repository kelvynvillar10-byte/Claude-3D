"""ESTILO CINE (06/12/2026, PROPOSTA — pedido do diretor "3D cartoon cinematográfico"): acabamento de luz por cima do LUZ=v22.

Regra absoluta do diretor: NÃO recriar, substituir nem alterar os personagens oficiais (rosto, olhos, cabelo, roupa, proporção,
rig). Por isso tudo aqui é LUZ e COMPOSIÇÃO sobre a camada do personagem já desenhada pelo rig aprovado: a silhueta (alfa)
sai idêntica; só muda o quanto cada pixel recebe de luz.

Três luzes no personagem (cinema):
- principal (key): lado voltado para a luz da cena mais claro, terminador suave, lado oposto na sombra;
- preenchimento (fill): a sombra não fica cinza: recebe a cor do céu/ambiente (azul à noite, lilás à tarde);
- contraluz (back/rim): contorno de luz que segue a silhueta inteira, mais largo do lado oposto à principal (a luz vem de trás),
  com um brilho suave (glow) que vaza 1–2 % para fora da silhueta — sem borda dura de adesivo;
- luz rebatida do chão (bounce): a parte de baixo do corpo pega um pouco da cor do piso;
- oclusão nas reentrâncias (braço junto ao corpo, entre as pernas).
No quadro: luz volumétrica (raios suaves saindo das fontes de luz fortes: postes, janelas, sol), por trás do personagem.

Funções: volume_cine(fig, ...) → camada RGBA pré-multiplicada; volumetrica(img, alfa, ...) → imagem.
"""
import math
import numpy as np, cv2


def _blur(a, s):
    return cv2.GaussianBlur(a, (0, 0), max(0.5, s))


def volume_cine(fig, luz_dir=(-0.6, -0.45), key_cor=(1.0, 0.9, 0.75), fill_cor=(0.55, 0.62, 1.0), back_cor=(1.0, 0.85, 0.6),
                bounce_cor=(0.75, 0.7, 0.85), forca=1.0, rim=1.0, glow=0.3):
    """fig: RGBA float pré-multiplicado (H, W, 4) do personagem já desenhado. Devolve a mesma camada com as três luzes.
    O alfa dentro da silhueta não muda; o glow do contorno é somado fora dela com alfa 0 (soma de luz)."""
    a = fig[..., 3]
    if a.max() < 0.01:
        return fig
    ys, xs = np.nonzero(a > 0.5)
    if len(ys) == 0:
        return fig
    alt = float(ys.max() - ys.min() + 1)
    pad = int(0.06 * alt) + 40
    y0, y1 = max(0, ys.min() - pad), min(a.shape[0], ys.max() + pad); x0, x1 = max(0, xs.min() - pad), min(a.shape[1], xs.max() + pad)
    sub = fig[y0:y1, x0:x1].copy(); aa = sub[..., 3]
    lx, ly = luz_dir; nrm = math.hypot(lx, ly) + 1e-6; lx, ly = lx / nrm, ly / nrm
    # normal aproximada (silhueta → volume) em duas escalas: forma grande (tronco/cabeça) e detalhe (braços, pernas)
    nx = np.zeros_like(aa); ny = np.zeros_like(aa)
    for esc, peso in ((0.045, 0.65), (0.015, 0.35)):
        b = _blur(aa, esc * alt); gy, gx = np.gradient(b); g = np.hypot(gx, gy) + 1e-6
        k = np.clip(g / (0.6 / (esc * alt)), 0, 1)
        nx += peso * (-gx / g * k); ny += peso * (-gy / g * k)
    lam = nx * lx + ny * ly                                            # −1 … +1
    # principal + terminador suave
    key = np.clip(lam, 0, 1); somb = np.clip(-lam, 0, 1)
    rgb = sub[..., :3]
    lit = rgb * (1.0 + forca * (0.06 + 0.22 * key))[..., None] * (1 + (np.array(key_cor, np.float32) - 1) * (forca * 0.35 * key)[..., None])
    # preenchimento: a sombra pega a cor do ambiente (não escurece para cinza)
    s = (forca * 0.30 * somb)[..., None]
    lit = lit * (1 - s) + s * lit * np.array(fill_cor, np.float32) * 1.05
    # oclusão nas reentrâncias
    oc = _blur(aa, 0.012 * alt)
    lit = lit * (1.0 - forca * 0.16 * np.clip(1.0 - oc, 0, 1) * (aa > 0.5))[..., None]
    # rebatida do chão: o terço de baixo do corpo, voltado para baixo
    hh = np.linspace(0, 1, aa.shape[0], dtype=np.float32)[:, None]
    yb0 = (ys.min() - y0) / max(1, aa.shape[0]); yb1 = (ys.max() - y0) / max(1, aa.shape[0])
    rel = np.clip((hh - yb0) / max(1e-3, yb1 - yb0), 0, 1)
    bounce = (np.clip((rel - 0.6) / 0.4, 0, 1) * np.clip(-ny * 0.5 + 0.5, 0, 1) * forca * 0.18)[..., None]
    lit = lit + bounce * np.array(bounce_cor, np.float32) * aa[..., None]
    # contraluz: contorno que segue a silhueta EXTERNA (sem acender os vãos entre as pernas e entre braço e corpo)
    kf = max(3, int(0.05 * alt) | 1)
    fech = cv2.morphologyEx((aa > 0.5).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kf, kf))).astype(np.float32)
    fech = np.maximum(fech, aa)
    lar = max(1, int(0.009 * alt))
    er = cv2.erode(fech, np.ones((3, 3), np.uint8), iterations=lar)
    borda = _blur(np.clip(fech - er, 0, 1), 0.003 * alt + 0.6) * aa
    lado = 0.45 + 0.55 * np.clip(-lam * 0.8 + 0.2, 0, 1)               # mais forte do lado da contraluz
    topo = 0.75 + 0.25 * np.clip(-ny, 0, 1)                            # luz de trás e de cima: ombros e cabeça
    rl = borda * lado * topo * rim * forca * 0.85
    lit = lit + rl[..., None] * np.array(back_cor, np.float32) * aa[..., None]
    sub[..., :3] = np.minimum(lit, aa[..., None])
    # glow do contorno: vaza para fora da silhueta como luz somada (alfa 0 → soma no "over" pré-multiplicado)
    if glow > 0:
        halo = _blur(rl * aa, 0.008 * alt) * glow * 0.8
        fora = np.clip(1 - _blur(fech, 1.0), 0, 1)
        add = (halo * fora)[..., None] * np.array(back_cor, np.float32)
        sub[..., :3] = sub[..., :3] + add
    out = fig.copy(); out[y0:y1, x0:x1] = sub
    return out


def volumetrica(img, alfa=None, forca=0.35, limiar=0.93, comprimento=0.22, passos=14, cor=(1.0, 0.86, 0.62), max_fontes=6):
    """Raios de luz suaves (god rays) a partir das fontes mais fortes da imagem (postes, janelas, sol), por trás do personagem.
    Acha as fontes pelo brilho (os pontos acima do quantil `limiar`), faz um borrão radial de cada uma e soma."""
    H, W = img.shape[:2]
    f = img.astype(np.float32) / 255.0
    L = f.mean(axis=2)
    q = float(np.quantile(L, 0.995))
    if q < 0.6:
        return img
    br = np.clip((L - max(limiar * q, 0.55)) / max(1e-3, 1 - max(limiar * q, 0.55)), 0, 1)
    if alfa is not None:
        br = br * (1 - np.clip(alfa, 0, 1))
    pequeno = cv2.resize(br, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    n, lab, st, cen = cv2.connectedComponentsWithStats((pequeno > 0.2).astype(np.uint8))
    ordem = sorted(range(1, n), key=lambda k: -st[k, cv2.CC_STAT_AREA])[:max_fontes]
    if not ordem:
        return img
    acc = np.zeros((H // 4, W // 4), np.float32)
    for k in ordem:
        cx, cy = cen[k]
        src = pequeno * (lab == k)
        src = _blur(src, 1.5)
        s = np.zeros_like(src)
        for i in range(passos):
            z = 1.0 + comprimento * (i + 1) / passos
            M = np.float32([[z, 0, (1 - z) * cx], [0, z, (1 - z) * cy]])
            s += cv2.warpAffine(src, M, (src.shape[1], src.shape[0])) * (1 - i / passos)
        acc += s / passos
    acc = cv2.resize(_blur(acc, 2.0), (W, H), interpolation=cv2.INTER_LINEAR)
    if alfa is not None:
        acc = acc * (1 - 0.85 * np.clip(alfa, 0, 1))
    out = f + (acc * forca)[..., None] * np.array(cor, np.float32)
    return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)
