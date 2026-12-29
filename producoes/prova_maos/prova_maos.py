#!/usr/bin/env python3
"""PROVA "MÃOS NATURAIS" (10/12/2026) — PROPOSTA para aprovação do diretor. Pedidos:
  "coloque unhas nas mãos e que segure objetos de forma correta, os personagens podem ter movimentos mais naturais também sem
   parecer robô, se possível os dedos podem se mexer também durante as cenas sem fazer movimentos aleatórios"
  "os movimentos dos braços também suavizados, não quero personagens estáticos, analisar bem as referências quadro a quadro"

Mesma cena, mesma coreografia, lado a lado:
  A = padrão aprovado de hoje (rosto v24 chamativo, HD, lente; mão do rig; celular desenhado POR CIMA da mão, como no EP1);
  B = A + personagens/elenco_v2/maos_naturais.py: unhas, pega correta (polegar na frente da tela, dedos por trás com as pontas
      na borda), dedos vivos (leque, sequência, follow-through, respiração) e braço vivo (atraso por articulação, pose
      segurada que se mexe com a respiração e o peso).
Matheus (minissérie, próximo episódio) no cenário do EP1 (CEN_medio, manhã). Coreografia (9 s):
  0,0–2,6 fala: palma aberta ("então…") → mão no peito ("comigo"), a mão escorrega devagar no peito (pose segurada viva)
  2,6–3,4 a mão desce; a outra traz o celular
  3,4–6,0 olha o celular; o polegar rola a tela duas vezes
  6,0–7,2 vira a tela para a câmera e o polegar toca (unha visível); a outra mão apresenta, do próprio lado (sem cruzar)
  7,2–9,0 sorri; a mão volta e relaxa
Uso: prova_maos.py [--quadros] [--video]
"""
import os, sys, math, subprocess
from pathlib import Path
os.environ.setdefault("MAX_PLACAS", "1")
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[1]
sys.path.insert(0, str(RAIZ / "producoes/ms_futuro_ep01/codigo"))
import numpy as np, cv2, skia                      # noqa: E402
import cenas_ms01 as CE                            # noqa: E402
import motor_ms01 as M                             # noqa: E402
import maos_naturais as MN                         # noqa: E402

SAIDA = AQUI / "saida"; SAIDA.mkdir(exist_ok=True)
FPS = 30; DUR = 9.0
P = M.MT; MN.instalar(P)
V = "tres_quartos"; POS = (-5.05, 6.6, 0.15)
sv, cl, volta, janela = M.sv, M.cl, M.volta, M.janela
TEXTO = [(0.0, "ENTÃO FICA"), (1.05, "COMIGO!"), (2.7, "OLHA SÓ"), (4.4, "O QUE APARECEU"), (6.05, "BEM AQUI"), (7.3, "INCRÍVEL!")]


def peito_alvo(t):
    """Ponto da mão direita no peito (H), escorregando 0,12 H para baixo enquanto segura (a referência faz isso no 'comigo')."""
    return (0.36, -4.42 + 0.12 * sv((t - 1.3) / 1.3))


def corpo(t, modo):
    """Pose bruta (a mesma nos dois modos; no B ela passa pelo MN.vivo). Devolve a pose."""
    p = M.pose(P, V, t)
    # ---- braço direito: palma aberta → peito → desce → toca a tela → relaxa
    k_palma = sv((t - 0.25) / 0.3) * (1 - sv((t - 0.95) / 0.25))
    k_peito = sv((t - 0.98) / 0.42) * (1 - sv((t - 2.6) / 0.35))
    k_toque = sv((t - 6.0) / 0.45) * (1 - sv((t - 7.25) / 0.45))
    bd, ad = 8.0, 12.0
    if k_palma > 0:
        bd += (26 - 8) * k_palma; ad += (62 - 12) * k_palma
    if k_peito > 0:
        f = M.pose(P, V, t); P.G.ik_braco(f, V, "d", peito_alvo(t), cotovelo=None)
        bd += (f["braco_d"] - bd) * k_peito; ad += (f["antebraco_d"] - ad) * k_peito
    if k_toque > 0:    # "olha": palma aberta do próprio lado, apresentando (nunca cruza o corpo)
        bd += (20 - 8) * k_toque; ad += (48 - 12) * k_toque
    p["braco_d"] = bd; p["antebraco_d"] = ad
    if k_peito > 0.5:
        p["dedos_d"] = P.G.mao("aberta"); p["mao_vista_d"] = "dorso"
    elif k_toque > 0.3:
        p["dedos_d"] = P.G.mao("aberta"); p["mao_vista_d"] = "palma"
    elif k_palma > 0.3:
        p["dedos_d"] = P.G.mao("aberta"); p["mao_vista_d"] = "palma"
    else:
        p["dedos_d"] = P.G.mao("relaxada")
    # ---- braço esquerdo: celular
    ce = celular_pose(t)
    for j in ("braco_e", "antebraco_e", "mao_e"):
        p[j] = ce.get(j, p.get(j, 0.0))
    k_cel = sv((t - 2.75) / 0.6)
    if k_cel > 0.05:
        rol = janela(t, 3.95, 4.35, 0.12, 0.18) + janela(t, 4.95, 5.35, 0.12, 0.18) + 0.8 * janela(t, 6.5, 6.7, 0.08, 0.12)
        p["dedos_e"] = MN.pega_celular("palma", rol) if modo == "B" else P.G.mao("aberta")
        p["mao_e"] = p.get("mao_e", 0.0) - 22 * janela(t, 6.0, 7.3, 0.35, 0.4)     # vira a tela para a câmera
    else:
        p["dedos_e"] = P.G.mao("relaxada")
    # cabeça olha o celular
    p["cabeca"] = p.get("cabeca", 0.0) + 7 * sv((t - 3.1) / 0.4) * (1 - 0.6 * sv((t - 7.2) / 0.4))
    return p


def celular_pose(t):
    k = sv((t - 2.75) / 0.6)
    a = sv((t - 7.4) / 0.6)
    return M.celular_peito(P, V, t, k, cabeca=0.0, aperta=0.4 * a)


def estado(tl, modo):
    MN.ativar(modo == "B")
    Pc = M.placa("CEN_medio")
    trj = M.tr(P, Pc, POS, V, 1, "neutro")
    trj.rosto(0.0, "neutro", (0.0, 0.0)).rosto(0.35, "determinado", (0.0, 0.0)).rosto(1.0, "alegria", (0.0, 0.0)) \
       .rosto(2.7, "curioso", (0.35, 0.45)).rosto(4.4, "curioso", (0.45, 0.5)).rosto(7.25, "alegria", (0.2, 0.2))
    st = M.ator(trj, tl)
    if modo == "B":
        st["pose"] = MN.vivo(P, lambda s: corpo(s, "B"), tl)
    else:
        st["pose"] = corpo(tl, "A")
    st["fala"] = tl < 2.6 or 7.3 < tl < 8.4
    k_cel = sv((tl - 2.75) / 0.6)
    if k_cel > 0.05:
        if modo == "B":
            rol = janela(tl, 3.95, 4.35, 0.12, 0.18) + janela(tl, 4.95, 5.35, 0.12, 0.18)
            pol = janela(tl, 3.95, 4.35, 0.12, 0.18) + janela(tl, 4.95, 5.35, 0.12, 0.18) + 0.8 * janela(tl, 6.5, 6.7, 0.08, 0.12)
            cel = MN.Celular(P.H, larg=0.27, alt=0.52, luz=k_cel, giro=-8.0, toque=(0.62, 0.5), toque_k=cl((tl - 6.62) / 0.35) if tl > 6.62 else 0.0,
                             polegar=pol, rolagem=0.5 * sv((tl - 4.0) / 0.35) + 0.5 * sv((tl - 5.0) / 0.35))
            st["pose"] = dict(st["pose"]); st["pose"]["objeto_e"] = cel; st["pose"]["mao_vista_e"] = "palma"
        else:
            st["celular"] = "e"; st["celular_luz"] = k_cel
    for l in "de":     # trava de cotovelo, como no motor
        if P.G.cotovelo_invertido(st["pose"], V, l)[0]:
            st["pose"] = dict(st["pose"]); st["pose"][f"antebraco_{l}"] = 0.0
    z = 1.62 + 0.18 * sv(tl / 3.0) + 0.42 * sv((tl - 3.2) / 1.2) - 0.3 * sv((tl - 7.2) / 1.0)
    alvo = (POS[0] + 0.08 + 0.1 * sv((tl - 3.2) / 1.2), POS[1], 1.3 + 0.08 * sv((tl - 3.2) / 1.2))
    c = M.AT.seguir(Pc, lambda s: M.V(alvo, float), tl, 0.45, 0.42, z)
    est = dict(placa="CEN_medio", cam=c, atores=[st], hora="manha", id="PROVA_MAOS_" + modo, t=tl, tl=tl, entrada="corte", dur=DUR)
    CE.pos_estado(est, tl, DUR)
    return est


def quadro(modo, tl, n=0):
    est = estado(tl, modo)
    img, rosto_y = M.render_cena(est, n, tl, tl)
    MN.ativar(False)
    s = skia.Surface(M.OW, M.OH); cv = s.getCanvas(); cv.drawImage(M.GF.skimg(img), 0, 0); M.GF.marca_dagua(cv)
    txt = [x for x in TEXTO if x[0] <= tl][-1][1]
    leg = M.GF.Legendas([dict(ini=0.0, fim=99.0, txt=txt, dest=[w for w in txt.split() if w.strip("!") in ("COMIGO", "APARECEU", "INCRÍVEL")])])
    leg.desenhar(cv, 1.0, rosto_y)
    return M.GF.snap(s)


def rotulo(img, txt):
    t = cv2.resize(img, (540, 960)).copy()
    cv2.rectangle(t, (0, 0), (540, 40), (0, 0, 0), -1)
    cv2.putText(t, txt, (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2, cv2.LINE_AA)
    return t


TS = [0.6, 1.6, 2.4, 4.1, 5.2, 6.7, 8.2]


def quadros(ts=None):
    ts = ts or TS
    for t in ts:
        a = quadro("A", t, int(t * FPS)); b = quadro("B", t, int(t * FPS))
        cv2.imwrite(str(SAIDA / f"A_x_B_{t:.2f}s.jpg"), cv2.cvtColor(np.hstack([rotulo(a, "A hoje"), rotulo(b, "B maos naturais")]), cv2.COLOR_RGB2BGR),
                    [cv2.IMWRITE_JPEG_QUALITY, 92])
        cv2.imwrite(str(SAIDA / f"B_{t:.2f}s.png"), cv2.cvtColor(b, cv2.COLOR_RGB2BGR))


def video(n0=0, n1=None, sufixo=""):
    n1 = n1 or int(DUR * FPS)
    lado = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x960", "-r", str(FPS), "-i", "pipe:0",
                             "-c:v", "libx264", "-crf", "16", "-tune", "animation", "-pix_fmt", "yuv420p", str(SAIDA / f"prova_maos_A_x_B{sufixo}.mp4")],
                            stdin=subprocess.PIPE)
    cheia = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "pipe:0",
                              "-c:v", "libx264", "-crf", "14", "-tune", "animation", "-pix_fmt", "yuv420p", str(SAIDA / f"prova_maos_B_tela_cheia{sufixo}.mp4")],
                             stdin=subprocess.PIPE)
    for n in range(n0, n1):
        tl = n / FPS
        a = quadro("A", tl, n); b = quadro("B", tl, n)
        lado.stdin.write(np.ascontiguousarray(np.hstack([rotulo(a, "A hoje"), rotulo(b, "B maos naturais")])).tobytes())
        cheia.stdin.write(np.ascontiguousarray(b).tobytes())
        if n % 30 == 0:
            print("quadro", n, flush=True)
    for f in (lado, cheia):
        f.stdin.close(); f.wait()
    print("video ok", n0, n1)


if __name__ == "__main__":
    if "--video" in sys.argv:
        i = sys.argv.index("--video")
        if len(sys.argv) > i + 2 and sys.argv[i + 1].isdigit():
            video(int(sys.argv[i + 1]), int(sys.argv[i + 2]), sys.argv[i + 3] if len(sys.argv) > i + 3 else "")
        else:
            video()
    elif "--t" in sys.argv:
        quadros([float(x) for x in sys.argv[sys.argv.index("--t") + 1].split(",")])
    else:
        quadros(); print("quadros ok")
