#!/usr/bin/env python3
"""PROVA DE ACABAMENTO HD (09/12/2026) — pedido do diretor: roupas detalhadas como na referência, imagem com cara de HD,
cor, silhueta, cabelo encaixado, movimento fluido e sombra que acompanha o gesto ("se for necessário alterar pode alterar").

Mesma cena e mesma atuação da demonstração aprovada (rosto v24, producoes/prova_atuacao_v24), lado a lado:
  B = aprovado (rosto v24 + atuação), como está hoje;
  C = B + acabamento HD: (1) tecido (malha na camiseta, sarja no jeans, lona no tênis), gola canelada, pespontos, costuras
      de contraste, vincos (personagens/elenco_v2/acabamento_hd.py); (2) cabelo com cachos/mechas em dois tons;
      (3) sombra PROJETADA da silhueta real (braço levanta → a sombra do braço levanta) + sombra de contato sob os pés,
      atrás do personagem (hoje é uma elipse fixa por cima da imagem); (4) atraso das articulações (antebraço, mão e cabeça
      seguem o movimento com 2–3 quadros de atraso: continuidade, sem estalo); (5) desfoque de movimento (3 subquadros);
      (6) nitidez final (máscara de nitidez leve) e codificação de alta qualidade.
Uso: prova_hd.py [--quadros] [--video]
"""
import os, sys, math, subprocess
from pathlib import Path
os.environ.setdefault("LUZ", "v22")
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[1]
sys.path.insert(0, str(RAIZ / "producoes/prova_atuacao_v24"))
import numpy as np, cv2, skia                      # noqa: E402
import prova_atuacao as PA                         # noqa: E402
import acabamento_hd as HD                         # noqa: E402
C = PA.C; DU = PA.DU; HD.instalar(DU)
SAIDA = AQUI / "saida"; SAIDA.mkdir(exist_ok=True)
FPS = PA.FPS; DUR = PA.DUR
_CORPO_B = PA.corpo_B


SS = HD.SombraSilhueta()


def sombra_projetada(Pc, est, t):
    """Na camada dos personagens: não desenha nada nela; grava a máscara da sombra da silhueta (aplicada no fundo)."""
    def f(cv, X):
        px = []
        for st in est["atores"]:
            pe, tp = C.proj_ator(Pc, st); x, y, _ = X.proj(*pe); _, yt, _ = X.proj(*tp); px.append((st, x, y, y - yt))
        SS.desenhar(Pc.W, Pc.H, px, lambda c_, st, x, y, tam: C.desenhar_ator(c_, dict(st), x, y, tam, t), C.LUZ_DIR["tarde"][0])
    return f


_TOM = C._tom
_LUZ = C.luz


def _luz_hd(est, Pc, t):
    pesos, grade = _LUZ(est, Pc, t); grade = dict(grade); grade["grao"] = 0.0     # imagem limpa (a referência não tem grão)
    return pesos, grade


def _tom_hd(st0, h):
    t = _TOM(st0, h)

    def f(fig, d, P, cam):
        SS.aplicar(d); return t(fig, d, P, cam)
    return f


def corpo_C(v, t):
    """Pose do B com atraso das articulações (follow-through): o antebraço segue o braço 2 quadros depois, a mão 3, a cabeça 1,5."""
    p, dz = _CORPO_B(v, t)
    pa, _ = _CORPO_B(v, max(0.0, t - 0.066)); pm, _ = _CORPO_B(v, max(0.0, t - 0.1)); pc, _ = _CORPO_B(v, max(0.0, t - 0.05))
    for l in "de":
        p[f"antebraco_{l}"] = pa.get(f"antebraco_{l}", p.get(f"antebraco_{l}", 0.0))
        if f"dedos_{l}" in pm:
            p[f"dedos_{l}"] = pm[f"dedos_{l}"]
    p["cabeca"] = 0.6 * pc.get("cabeca", 0.0) + 0.4 * p.get("cabeca", 0.0)
    return p, dz


def plano_C(tl):
    _cb = PA.corpo_B
    try:
        PA.corpo_B = corpo_C
        est = PA.plano_B(tl)
    finally:
        PA.corpo_B = _cb
    Pc = C.placa("MUR_calcada")
    for st in est["atores"]:
        st["sem_sombra"] = True
    est.setdefault("objs", []).insert(0, sombra_projetada(Pc, est, tl))
    est["prof_objs"] = None
    return est


def nitidez(img, forca=0.45, sig=1.1):
    f = img.astype(np.float32); b = cv2.GaussianBlur(f, (0, 0), sig)
    return np.clip(f + forca * (f - b), 0, 255).astype(np.uint8)


def _quadro_C(tl, n):
    C.LUZ_MODO = "v22"; C.FLUIDO = True
    PA.R24.ativar(True); HD.ativar(True)
    est = plano_C(tl)
    C._tom = _tom_hd; C.luz = _luz_hd
    try:
        img, rosto_y = C.render_cena(est, n, tl, tl)
    finally:
        C._tom = _TOM; C.luz = _LUZ
    img = C.V22.acabamento(img, n, vinheta=1.05, papel=0.0, grao=0.0)
    HD.ativar(False); PA.R24.ativar(False)
    return img, rosto_y


def quadro(modo, tl, n=0, borrao=False):
    if modo == "B":
        return PA.quadro("B", tl, n)
    if borrao:      # desfoque de movimento vetorial: fluxo entre t e t + 1/60 s (obturador de 180°), sem cópias fantasma
        img, rosto_y = _quadro_C(tl, n); img1, _ = _quadro_C(tl + 1 / (2 * FPS), n)
        img = HD.desfoque_movimento(img, img1)
    else:
        img, rosto_y = _quadro_C(tl, n)
    img = HD.final_hd(img)
    s = skia.Surface(C.OW, C.OH); cv = s.getCanvas(); cv.drawImage(C.GF.skimg(img), 0, 0); C.GF.marca_dagua(cv)
    txt = [x for x in PA.TEXTO if x[0] <= tl][-1][1]
    leg = C.GF.Legendas([dict(ini=0.0, fim=99.0, txt=txt, dest=[w for w in txt.split() if w.strip("!") in ("RUA", "VIU", "PERDEU", "DESISTIU")])])
    leg.desenhar(cv, 1.0, rosto_y)
    return C.GF.snap(s)


def rot(img, txt, w=540, h=960):
    t = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA).copy()
    cv2.rectangle(t, (0, 0), (w, 40), (0, 0, 0), -1)
    cv2.putText(t, txt, (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2, cv2.LINE_AA)
    return t


def quadros(ts=(0.6, 2.55, 4.6, 6.3)):
    for t in ts:
        n = int(t * FPS); b = quadro("B", t, n); c = quadro("C", t, n)
        cv2.imwrite(str(SAIDA / f"B_x_C_{t:.2f}s.jpg"), cv2.cvtColor(np.hstack([rot(b, "B aprovado"), rot(c, "C acabamento HD")]), cv2.COLOR_RGB2BGR),
                    [cv2.IMWRITE_JPEG_QUALITY, 93])
        cv2.imwrite(str(SAIDA / f"C_{t:.2f}s.png"), cv2.cvtColor(c, cv2.COLOR_RGB2BGR))
        cv2.imwrite(str(SAIDA / f"B_{t:.2f}s.png"), cv2.cvtColor(b, cv2.COLOR_RGB2BGR))
        print("quadro", t, flush=True)


def video(de=0, ate=None, suf=""):
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x960", "-r", str(FPS), "-i", "pipe:0",
                           "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-tune", "animation", "-pix_fmt", "yuv420p",
                           str(SAIDA / f"prova_hd_B_x_C{suf}.mp4")], stdin=subprocess.PIPE)
    ff2 = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "pipe:0",
                            "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-tune", "animation", "-pix_fmt", "yuv420p",
                            str(SAIDA / f"prova_hd_C_tela_cheia{suf}.mp4")], stdin=subprocess.PIPE)
    for n in range(de, ate if ate is not None else int(DUR * FPS)):
        tl = n / FPS
        b = quadro("B", tl, n); c = quadro("C", tl, n, borrao=True)
        ff.stdin.write(np.ascontiguousarray(np.hstack([rot(b, "B aprovado"), rot(c, "C acabamento HD")])).tobytes())
        ff2.stdin.write(np.ascontiguousarray(c).tobytes())
        if n % 30 == 0:
            print("video", n, flush=True)
    for f in (ff, ff2):
        f.stdin.close(); f.wait()
    print("video ok")



# ================================================================ D (09/12/2026, retorno do diretor sobre o C)
# "os olhos da referência parecem ser mais chamativos e a aproximação da câmera em diversos momentos dá um destaque, eles não
#  usam esse tremor nos personagens, são movimentos mais naturais de acordo com a história"
# D = C + olho chamativo (rosto_v24._olho_chamativo) + NENHUM tremor (câmera, olho, boca, corpo) + câmera que se aproxima
#     suave nos momentos de destaque (ease-in-out; avanço rápido mas liso no susto e na decisão).
def _sv(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def _ease_out(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3


def zoom_D(t):
    z = 1.5 + 0.14 * _sv(t / 2.2)                                   # fala: aproxima devagar (plano médio)
    z += 1.85 * _ease_out((t - 2.34) / 0.4)                         # "ELE VIU!": avanço rápido e liso até o rosto
    z += 0.1 * _sv((t - 2.74) / 0.9)                                # assenta chegando mais um pouco
    z += 1.0 * _sv((t - 3.6) / 1.9)                                # choro: chega devagar até o close (lágrimas)
    z -= 2.0 * _sv((t - 5.6) / 0.6)                                 # esforço: abre para ver o corpo inteiro reagindo
    z += 1.4 * _ease_out((t - 6.75) / 0.55)                        # "NÃO DESISTIU": avança no rosto decidido
    return z


def rosto_D(t):
    e = PA.rosto_B(t)
    if 2.2 <= t < 3.6:
        e["olhar"] = (0.0, 0.0)                                      # olho firme (sem tremer)
    elif 3.6 <= t < 5.6:
        s = t - 3.6
        e["abertura"] = 0.1; e["sorriso"] = -0.62 - 0.05 * math.sin(s * 2.2)   # boca triste parada, só um respiro lento
    elif t >= 5.6:
        s = t - 5.6
        if 0.3 <= s < 1.25:
            e["abertura"] = 0.32                                     # dentes cerrados sem vibrar
    return e


def corpo_D(v, t):
    p, dz = corpo_C(v, t)
    if t >= 5.6:                                                     # tira a vibração do esforço (40 Hz)
        s = t - 5.6; esf = _sv((s - 0.3) / 0.15) * (1 - _sv((s - 1.25) / 0.3))
        dz -= 0.004 * math.sin(s * 40) * esf
    return p, dz


def plano_D(tl):
    Pc = C.placa("MUR_calcada")
    trj = C.tr(DU, Pc, PA.POS, "tres_quartos", 1, "falando")
    st = C.ator(trj, tl)
    p, dz = corpo_D("tres_quartos", tl)
    st["pose"] = p; st["pos"] = C.V((PA.POS[0], PA.POS[1], PA.POS[2] + dz)); st["rosto"] = rosto_D(tl); st["sem_sombra"] = True
    z = zoom_D(tl)
    alvo = (PA.POS[0], PA.POS[1], 1.2 + 0.5 * _sv((z - 1.55) / 2.0))      # quanto mais perto, mais o quadro sobe para o rosto
    c = C.AT.seguir(Pc, lambda s_: C.V(alvo, float), tl, 0.5, 0.42, z)
    est = dict(placa="MUR_calcada", cam=c, atores=[st], hora="tarde", id="PROVA_D", t=tl, tl=tl, entrada="corte", dur=DUR)
    C._pos_estado(est, tl, DUR)
    est["cam"] = c                                                   # câmera dirigida, sem flutuação nem tremor
    est.setdefault("objs", []).insert(0, sombra_projetada(Pc, est, tl))
    return est


def _quadro_D(tl, n):
    C.LUZ_MODO = "v22"; C.FLUIDO = True
    PA.R24.ativar(True, chamativo=True); HD.ativar(True)
    est = plano_D(tl)
    C._tom = _tom_hd; C.luz = _luz_hd
    try:
        img, rosto_y = C.render_cena(est, n, tl, tl)
    finally:
        C._tom = _TOM; C.luz = _LUZ
        HD.ativar(False); PA.R24.ativar(False, chamativo=False)
    img = C.V22.acabamento(img, n, vinheta=1.05, papel=0.0, grao=0.0)
    return img, rosto_y


def quadro_D(tl, n=0, borrao=False):
    img, rosto_y = _quadro_D(tl, n)
    if borrao:
        img1, _ = _quadro_D(tl + 1 / (2 * FPS), n); img = HD.desfoque_movimento(img, img1)
    img = HD.final_hd(img)
    s = skia.Surface(C.OW, C.OH); cv = s.getCanvas(); cv.drawImage(C.GF.skimg(img), 0, 0); C.GF.marca_dagua(cv)
    txt = [x for x in PA.TEXTO if x[0] <= tl][-1][1]
    leg = C.GF.Legendas([dict(ini=0.0, fim=99.0, txt=txt, dest=[w for w in txt.split() if w.strip("!") in ("RUA", "VIU", "PERDEU", "DESISTIU")])])
    leg.desenhar(cv, 1.0, rosto_y)
    return C.GF.snap(s)


def quadros_D(ts=(0.6, 2.55, 4.6, 6.3, 7.4)):
    for t in ts:
        n = int(t * FPS); b = quadro("B", t, n); d = quadro_D(t, n)
        cv2.imwrite(str(SAIDA / f"B_x_D_{t:.2f}s.jpg"), cv2.cvtColor(np.hstack([rot(b, "B aprovado"), rot(d, "D proposta")]), cv2.COLOR_RGB2BGR),
                    [cv2.IMWRITE_JPEG_QUALITY, 93])
        cv2.imwrite(str(SAIDA / f"D_{t:.2f}s.png"), cv2.cvtColor(d, cv2.COLOR_RGB2BGR))
        print("quadro D", t, flush=True)


def video_D(de=0, ate=None, suf=""):
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x960", "-r", str(FPS), "-i", "pipe:0",
                           "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-tune", "animation", "-pix_fmt", "yuv420p",
                           str(SAIDA / f"prova_hd_B_x_D{suf}.mp4")], stdin=subprocess.PIPE)
    ff2 = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "pipe:0",
                            "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-tune", "animation", "-pix_fmt", "yuv420p",
                            str(SAIDA / f"prova_hd_D_tela_cheia{suf}.mp4")], stdin=subprocess.PIPE)
    for n in range(de, ate if ate is not None else int(DUR * FPS)):
        tl = n / FPS
        b = quadro("B", tl, n); d = quadro_D(tl, n, borrao=True)
        ff.stdin.write(np.ascontiguousarray(np.hstack([rot(b, "B aprovado"), rot(d, "D proposta")])).tobytes())
        ff2.stdin.write(np.ascontiguousarray(d).tobytes())
        if n % 30 == 0:
            print("video", n, flush=True)
    for f in (ff, ff2):
        f.stdin.close(); f.wait()
    print("video ok")


# ---------------------------------------------------------------- LENTE CINEMATOGRÁFICA (PROPOSTA 09/12/2026)
# Pedido do diretor: "quando tem uma certa aproximação dos personagens, o desfoque do fundo, profissional e bem cinematográfico".
# Troca o foco do v22 (borrão gaussiano de força fixa, igual no geral e no close) pela lente de cenografia/nucleo/lente_cine.py:
# o desfoque do fundo cresce com o tamanho do personagem na tela (zoom), em disco de bokeh, em luz linear, sem halo.
sys.path.insert(0, str(RAIZ / "cenografia/nucleo"))
import lente_cine as LC                            # noqa: E402
_FOCO_V22 = C.V22.foco
_LENTE = {"zoom": 1.0, "ligada": False, "forca": 1.0}


def _foco_lente(img, z, al, fm, forca=16.0, maximo=14.0):
    if not _LENTE["ligada"]:
        return _FOCO_V22(img, z, al, fm, forca=forca, maximo=maximo)
    Pc = C.placa("MUR_calcada")
    return LC.aplicar(img, z, al, fm, LC.px_por_m_placa(Pc.f, _LENTE["zoom"], fm), forca=_LENTE["forca"])


C.V22.foco = _foco_lente


def quadro_L(tl, n=0, borrao=False):
    _LENTE.update(ligada=True, zoom=zoom_D(tl))
    try:
        return quadro_D(tl, n, borrao)
    finally:
        _LENTE["ligada"] = False


def quadros_L(ts=(0.6, 2.55, 4.6, 6.3, 7.4)):
    for t in ts:
        n = int(t * FPS); a = quadro_D(t, n); b = quadro_L(t, n)
        cv2.imwrite(str(SAIDA / f"lente_antes_x_depois_{t:.2f}s.jpg"), cv2.cvtColor(np.hstack([rot(a, "atual"), rot(b, "lente nova")]), cv2.COLOR_RGB2BGR),
                    [cv2.IMWRITE_JPEG_QUALITY, 93])
        cv2.imwrite(str(SAIDA / f"L_{t:.2f}s.png"), cv2.cvtColor(b, cv2.COLOR_RGB2BGR))
        cv2.imwrite(str(SAIDA / f"Lantes_{t:.2f}s.png"), cv2.cvtColor(a, cv2.COLOR_RGB2BGR))
        print("quadro L", t, "zoom", round(zoom_D(t), 2), flush=True)


def video_L(de=0, ate=None, suf=""):
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "pipe:0",
                           "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-tune", "animation", "-pix_fmt", "yuv420p",
                           str(SAIDA / f"prova_hd_lente_tela_cheia{suf}.mp4")], stdin=subprocess.PIPE)
    for n in range(de, ate if ate is not None else int(DUR * FPS)):
        ff.stdin.write(np.ascontiguousarray(quadro_L(n / FPS, n, borrao=True)).tobytes())
        if n % 30 == 0:
            print("video L", n, flush=True)
    ff.stdin.close(); ff.wait()
    print("video L ok")

if __name__ == "__main__":
    if "--quadros" in sys.argv:
        quadros()
    if "--quadros-d" in sys.argv:
        quadros_D()
    if "--quadros-l" in sys.argv:
        quadros_L()
    if "--video-l" in sys.argv:
        a = sys.argv; video_L(int(a[a.index("--de") + 1]), int(a[a.index("--ate") + 1]), a[a.index("--suf") + 1])
    if "--video-d" in sys.argv:
        a = sys.argv; video_D(int(a[a.index("--de") + 1]), int(a[a.index("--ate") + 1]), a[a.index("--suf") + 1])
    if "--video" in sys.argv:
        if "--de" in sys.argv:      # metade do vídeo (para 2 processos): --de N --ate M --suf _a
            a = sys.argv; video(int(a[a.index("--de") + 1]), int(a[a.index("--ate") + 1]), a[a.index("--suf") + 1])
        else:
            video()
