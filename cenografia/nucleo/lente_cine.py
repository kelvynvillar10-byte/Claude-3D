"""Lente cinematográfica: profundidade de campo que cresce com a aproximação (APROVADA pelo diretor em 09/12/2026, "Aprovei assim":
padrão dos próximos episódios).

Pedido do diretor: "fazer exatamente como os vídeos de referência quando tem uma certa aproximação dos personagens o
desfoque do fundo; quero algo profissional e bem cinematográfico".

Medido nas referências (recortes só de fundo, desfoque equivalente a um gaussiano, em px numa tela de 1080 de largura;
ferramenta: razão de energia de gradiente calibrada com um fundo nosso nítido):
  - close com fundo visível: v24 4,9 / 5,4 / 5,3 px e v22 5,5 px;
  - plano geral: v22 1,4 px e v24 ~0,8 px (mediana de 11 planos), ou seja, praticamente nítido;
  - plano médio e americano no meio do caminho.
O desfoque cresce com o tamanho do personagem na tela: é o comportamento de uma lente de verdade.

Como funciona (lente fina, em espaço de tela):
  raio do círculo de confusão (px) = R_REF × (px_por_m / M_REF)² × |1 − foco_m / prof|
    px_por_m = quantos px da tela vale 1 m no plano de foco (focal da placa × zoom ÷ distância de foco).
  Quanto mais perto a câmera chega do personagem, maior o px_por_m e maior o desfoque do fundo (ao quadrado: no cinema o
  close usa lente mais longa); no plano geral ele quase some sozinho. O chão junto aos pés está quase na distância de foco e fica nítido; o céu e o fundo distante, borrados.
  - Bokeh de disco (não gaussiano), com a borda do disco levemente mais clara, feito em luz LINEAR, com a luz forte pesando mais na
    média: ponto de luz (janela, poste, neon) vira bola de bokeh sem desbotar a cor.
  - Sem halo: o fundo é borrado só com pixels de fundo (convolução normalizada pela máscara), então a cor do personagem não
    vaza para o fundo e a silhueta continua limpa.
  - Primeiro plano (mais perto que o foco, fora do personagem) espalha o próprio contorno por cima da cena (pré-multiplicado),
    como num plano por cima do ombro.
  - Rampa contínua: o raio vem do zoom do quadro, então a aproximação suave da câmera abre o desfoque suavemente, sem salto.
"""
import math
import numpy as np
import cv2

# Calibração (medida nas referências): num close em que 1 m no plano de foco vale M_REF px na tela (rosto enchendo ~1/4 da
# altura), o fundo no infinito ganha raio R_REF px. Numa parede 50 % mais longe que o foco (|1 − f/d| = 0,33), o raio fica
# ~8 px; somado ao amaciamento do zoom da placa, dá ~5,5 px de gaussiano equivalente no fundo do close (referências:
# 4,9–5,5 px; medido na prova: atual 4,3 → 6,2 px com R_REF 30, por isso 24). O raio cresce com o QUADRADO da aproximação
# (lente mais longa no close, como se faz no cinema): no plano geral (1/3 do px_por_m do close) o fundo fica quase nítido
# (~1 px), também como nas referências.
M_REF = 1650.0
R_REF = 24.0
NIVEIS = (0.0, 1.5, 3.0, 5.0, 7.5, 10.5, 14.0, 18.0)
RAIO_MAX = 18.0
_KER = {}


def _disco(r):
    """Disco com borda anti-serrilhada e anel um pouco mais claro (bokeh de lente real)."""
    k = _KER.get(r)
    if k is None:
        R = int(math.ceil(r)) + 1
        yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32)
        d = np.sqrt(xx * xx + yy * yy)
        k = np.clip(r + 0.5 - d, 0, 1) * (1.0 + 0.22 * np.clip(d / max(r, 1e-3), 0, 1) ** 4)
        k = (k / k.sum()).astype(np.float32)
        _KER[r] = k
    return k


def _lin(f):
    return np.power(np.clip(f, 0, 1), 2.2)


def _srgb(f):
    return np.power(np.clip(f, 0, 1), 1 / 2.2)


def raio(prof, foco_m, px_por_m, forca=1.0, maximo=RAIO_MAX):
    """Raio do círculo de confusão (px) por pixel: R_REF × força × (px_por_m / M_REF)² × |1 − foco/prof|."""
    p = np.maximum(prof, 0.05)
    k = R_REF * forca * (px_por_m / M_REF) ** 2
    return np.clip(k * np.abs(1.0 - foco_m / p), 0, maximo).astype(np.float32)


def _peso_luz(L, limiar=0.5, ganho=6.0):
    """Peso maior para a luz forte (média ponderada): um ponto de luz pequeno vira disco de bokeh nítido e cheio, sem
    clarear a imagem nem mudar a cor (numa área clara grande o peso é igual em tudo e a média não muda)."""
    y = L @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    return 1.0 + ganho * np.clip((y - limiar) / (1 - limiar), 0, 1) ** 2


def aplicar(img, prof, alfa, foco_m, px_por_m, forca=1.0, maximo=RAIO_MAX, bokeh=True, frente=True):
    """img: RGB uint8 (tela). prof: profundidade por pixel (m) do cenário. alfa: cobertura dos personagens (0–1) ou None
    (personagens ficam nítidos). Retorna RGB uint8."""
    H, W = img.shape[:2]
    c = raio(prof, foco_m, px_por_m, forca, maximo)
    if prof.shape[:2] != (H, W):
        c = cv2.resize(c, (W, H), interpolation=cv2.INTER_LINEAR)
        prof = cv2.resize(prof, (W, H), interpolation=cv2.INTER_NEAREST)
    a = np.clip(alfa, 0, 1).astype(np.float32) if alfa is not None else np.zeros((H, W), np.float32)
    rmax = float(np.percentile(c[a < 0.5], 99.5)) if (a < 0.5).any() else 0.0
    if rmax < 0.75:
        return img
    f = img.astype(np.float32) / 255.0
    L = _lin(f)
    pl = _peso_luz(L) if bokeh else np.ones((H, W), np.float32)
    # máscaras: primeiro plano (mais perto que o foco) e fundo, ambos fora do personagem
    perto = ((prof < foco_m * 0.92) & (c > 1.0)).astype(np.float32) * (1 - a) if frente else np.zeros((H, W), np.float32)
    m_fundo = (1 - a) * (1 - perto)
    niv = [0.0]
    for r in NIVEIS[1:]:
        niv.append(r)
        if r >= rmax:
            break
    camadas = []
    for r in niv:
        if r == 0:
            camadas.append(L); continue
        k = _disco(r)
        w = m_fundo * pl
        num = cv2.filter2D(L * w[..., None], -1, k, borderType=cv2.BORDER_REFLECT)
        den = cv2.filter2D(w, -1, k, borderType=cv2.BORDER_REFLECT)[..., None]
        bl = np.where(den > 1e-3, num / np.maximum(den, 1e-3), L)
        camadas.append(bl)
    # mistura por pixel entre os dois níveis vizinhos (rampa contínua)
    out = np.zeros_like(L); cc = c[..., None]
    for i in range(len(niv) - 1):
        r0, r1 = niv[i], niv[i + 1]
        w = np.clip((cc - r0) / (r1 - r0), 0, 1)
        sel = (cc >= r0) & (cc < r1) if i < len(niv) - 2 else (cc >= r0)
        out = np.where(sel, camadas[i] * (1 - w) + camadas[i + 1] * w, out)
    # personagem nítido por cima do fundo borrado (a borda anti-serrilhada do personagem já traz a mistura certa)
    out = L * a[..., None] + out * (1 - a[..., None])
    # primeiro plano: espalha (pré-multiplicado) com o raio típico dele, por cima de tudo
    if frente and perto.any():
        rf = float(np.median(c[perto > 0.5])) if (perto > 0.5).any() else 0.0
        if rf >= 1.0:
            k = _disco(min(maximo, rf))
            pa = cv2.filter2D(perto, -1, k, borderType=cv2.BORDER_REFLECT)
            pc = cv2.filter2D(L * perto[..., None], -1, k, borderType=cv2.BORDER_REFLECT)
            out = pc + out * (1 - pa[..., None])
    return (np.clip(_srgb(out), 0, 1) * 255 + 0.5).astype(np.uint8)


def px_por_m_placa(f_placa_px, zoom, foco_m):
    """px da tela por metro no plano de foco, para as placas 2.5D (focal da placa em px × zoom digital ÷ distância)."""
    return float(f_placa_px) * float(zoom) / max(float(foco_m), 0.05)
