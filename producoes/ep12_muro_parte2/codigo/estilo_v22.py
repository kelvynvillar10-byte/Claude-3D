"""ESTILO v22 (05/12/2026): luz, volume nos personagens, foco raso e acabamento no padrão da referência v22.

Medido (docs/dados/referencias/v22/notes.md): a v22 tem fundo mais escuro e frio que o nosso (luma 0,53 × 0,70), cor mais
cheia (saturação 0,41 × 0,29), vinheta forte (0,57 × 0,78) e personagem com VOLUME (lado iluminado, lado na sombra, contorno
de luz). A nitidez geral é MENOR que a nossa (803 × 1010): fundo um pouco mais suave atrás do personagem.

Nada aqui mexe no rig: tudo é acabamento por cima do desenho e da placa.
- grade(grade_base)               grade do compositor para o LUZ=v22 (sem vinheta/grão: vão no acabamento)
- volume(fig, luz_dir, ...)        passe de volume no personagem (camada RGBA pré-multiplicada, na resolução da placa)
- foco(img, z, alfa, foco_m)       profundidade de campo pela profundidade de cada pixel (cenário + personagem)
- acabamento(img, semente)         vinheta forte, aberração cromática leve nas bordas, textura de papel e grão
- EfVazio                          "mesa de efeitos" vazia: faz o compositor devolver a profundidade e o alfa do personagem
"""
import math
import numpy as np, cv2

ATIVO = True


def grade(base):
    g = dict(base)
    g.update(bloom=0.38, bloom_limiar=0.85, vinheta=0.0, grao=0.0)
    g["exposicao"] = base.get("exposicao", 0.0) - 0.05
    g["saturacao"] = base.get("saturacao", 1.0) * 1.12
    g["sombra_tinta"] = 0.16
    g["luz_quente"] = base.get("luz_quente", 0.0) + 0.6
    return g


class EfVazio:
    def luzes(self, P, cam): return []
    def desenhar(self, P, cam, onde): return None
    def distorcao(self, P, cam): return None
    def impacto(self, P, alfa): return None


def _blur(a, s):
    return cv2.GaussianBlur(a, (0, 0), max(0.5, s))


def volume(fig, luz_dir=(-0.55, -0.45), forca=1.0, rim_cor=(1.0, 0.86, 0.62), rim=0.55, sombra_cor=(0.55, 0.6, 0.95)):
    """fig: RGBA float pré-multiplicado (H, W, 4). Normal aproximada pelo gradiente do alfa borrado (silhueta → volume),
    luz principal na direção luz_dir (tela; x para a direita, y para baixo, apontando DE ONDE vem a luz), lado oposto
    na sombra tingida de frio, contorno de luz quente na borda voltada para a luz e oclusão nas reentrâncias."""
    a = fig[..., 3]
    if a.max() < 0.01:
        return fig
    ys, xs = np.nonzero(a > 0.5)
    if len(ys) == 0:
        return fig
    alt = float(ys.max() - ys.min() + 1)
    y0, y1 = max(0, ys.min() - 40), min(a.shape[0], ys.max() + 40); x0, x1 = max(0, xs.min() - 40), min(a.shape[1], xs.max() + 40)
    sub = fig[y0:y1, x0:x1].copy(); aa = sub[..., 3]
    lx, ly = luz_dir; nrm = math.hypot(lx, ly) + 1e-6; lx, ly = lx / nrm, ly / nrm
    b = _blur(aa, 0.035 * alt)                                   # volume grande (tronco, cabeça)
    gy, gx = np.gradient(b)
    g = np.hypot(gx, gy) + 1e-6
    k = np.clip(g / (0.6 / (0.035 * alt)), 0, 1)                 # força do "rolamento" perto da borda
    nx, ny = -gx / g * k, -gy / g * k                            # normal na tela (para fora da silhueta)
    lam = nx * lx + ny * ly                                       # −1 (de costas para a luz) … +1 (de frente)
    fat = 1.0 + forca * (0.10 * np.clip(lam, 0, 1) - 0.22 * np.clip(-lam, 0, 1))
    oc = _blur(aa, 0.012 * alt)                                   # reentrâncias (braço junto ao corpo, axila, entre as pernas)
    fat = fat * (1.0 - forca * 0.18 * np.clip(1.0 - oc, 0, 1) * (aa > 0.5))
    rgb = sub[..., :3] * fat[..., None]
    somb = np.clip(-lam, 0, 1)[..., None] * forca * 0.12          # sombra levemente fria
    rgb = rgb * (1 - somb) + somb * rgb * np.array(sombra_cor, np.float32)
    borda = np.clip(aa - cv2.erode(aa, np.ones((3, 3), np.uint8), iterations=max(1, int(0.006 * alt))), 0, 1)
    borda = _blur(borda, 0.002 * alt + 0.6)
    rl = np.clip(lam, 0, 1) * borda * rim * forca
    rgb = rgb + rl[..., None] * np.array(rim_cor, np.float32) * aa[..., None]
    sub[..., :3] = np.minimum(rgb, aa[..., None])
    out = fig.copy(); out[y0:y1, x0:x1] = sub
    return out


def foco(img, z, alfa, foco_m, forca=18.0, maximo=14.0):
    """Desfoque por pixel ∝ |1/z − 1/foco| (lente fina). O personagem em foco fica nítido; o fundo atrás dele é borrado
    SEM vazar a cor do personagem (borrão normalizado pela máscara do fundo)."""
    H, W = img.shape[:2]
    f = img.astype(np.float32) / 255.0
    coc = np.clip(forca * np.abs(1.0 / np.maximum(z, 0.05) - 1.0 / max(foco_m, 0.05)), 0, maximo)
    if alfa is not None:
        coc = coc * (1 - np.clip(alfa, 0, 1))
    if coc.max() < 0.8:
        return img
    m = (1 - np.clip(alfa, 0, 1))[..., None] if alfa is not None else np.ones((H, W, 1), np.float32)
    niveis = [0.0, 2.5, 5.5, 9.0, 14.0]; camadas = []
    for s in niveis:
        if s == 0:
            camadas.append(f); continue
        num = cv2.GaussianBlur(f * m, (0, 0), s); den = cv2.GaussianBlur(m, (0, 0), s)
        if den.ndim == 2:
            den = den[..., None]
        camadas.append(np.where(den > 1e-3, num / np.maximum(den, 1e-3), f))
    out = np.zeros_like(f); c = coc[..., None]
    for i in range(len(niveis) - 1):
        a, b = niveis[i], niveis[i + 1]
        w = np.clip((c - a) / (b - a), 0, 1)
        sel = (c >= a) & (c < b) if i < len(niveis) - 2 else (c >= a)
        out = np.where(sel, camadas[i] * (1 - w) + camadas[i + 1] * w, out)
    if alfa is not None:
        aa = np.clip(alfa, 0, 1)[..., None]; out = f * aa + out * (1 - aa)
    return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)


_PAPEL = {}


def _papel(H, W):
    if (H, W) not in _PAPEL:
        rng = np.random.default_rng(22)
        fino = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 0.8)
        fibra = cv2.GaussianBlur(rng.standard_normal((H // 4, W // 4)).astype(np.float32), (0, 0), 2.5)
        fibra = cv2.resize(fibra, (W, H))
        p = 0.6 * fino / (fino.std() + 1e-6) + 0.4 * fibra / (fibra.std() + 1e-6)
        _PAPEL[(H, W)] = (p / (p.std() + 1e-6)).astype(np.float32)
    return _PAPEL[(H, W)]


_VIN = {}


def acabamento(img, semente=0, vinheta=1.05, papel=0.018, grao=0.007, aberracao=1.6):
    H, W = img.shape[:2]
    f = img.astype(np.float32) / 255.0
    if (H, W) not in _VIN:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
        _VIN[(H, W)] = (r, xx, yy)
    r, xx, yy = _VIN[(H, W)]
    if aberracao > 0:                       # vermelho para fora, azul para dentro, só nas bordas
        k = aberracao * r ** 2
        for ch, s in ((0, 1.0), (2, -1.0)):
            mx = (xx + s * k * (xx - W / 2) / (W / 2)).astype(np.float32); my = (yy + s * k * (yy - H / 2) / (H / 2)).astype(np.float32)
            f[..., ch] = cv2.remap(f[..., ch], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    f = f * (1 - vinheta * np.clip(r, 0, 1) ** 2.2 * 0.62)[..., None]
    f = f * (1 + papel * _papel(H, W))[..., None]
    if grao > 0:
        g = np.random.default_rng(semente).standard_normal((H // 2, W // 2)).astype(np.float32)
        f = f + grao * cv2.resize(g, (W, H))[..., None]
    return (np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8)


def crash(img, k):
    """Crash-zoom: k 0→1 nos primeiros quadros do plano; começa mais aberto e entra com borrão radial."""
    if k >= 1:
        return img
    H, W = img.shape[:2]; e = 1 - (1 - k) ** 3
    z0 = 0.78 + 0.22 * e
    acc = np.zeros(img.shape, np.float32)
    for i, dz in enumerate((0.0, 0.03, 0.06)):
        z = z0 + dz * (1 - e)
        M = np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H / 2]])
        acc += cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    return (acc / 3).astype(np.uint8)


def chicote(img, k, sentido=1):
    """Chicote com giro (20–30° na v22): borrão horizontal forte + rotação que se desfaz."""
    if k >= 1:
        return img
    H, W = img.shape[:2]; r = (1 - k)
    M = cv2.getRotationMatrix2D((W / 2, H / 2), sentido * 22 * r ** 2, 1.0 + 0.12 * r)
    out = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    kx = int(160 * r) * 2 + 1
    return cv2.blur(out, (max(3, kx), 1)) if kx > 3 else out
