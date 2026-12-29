#!/usr/bin/env python3
"""Folha do elenco proposto da minissérie (Matheus, o homem, a mulher, o criminoso) + close do relógio do Matheus."""
import sys
from pathlib import Path
import numpy as np, cv2, skia
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[2]
sys.path.insert(0, str(RAIZ / "personagens/elenco_v2"))
import elenco_ms_futuro as MS      # noqa: E402
import acabamento_hd as HD         # noqa: E402
import rosto_v24 as R24            # noqa: E402
SAIDA = AQUI.parent / "planejamento"; FONTE = str(RAIZ / "assets/fontes/Nunito-ExtraBold.ttf")
NOMES = ["matheus", "homem", "mulher", "criminoso"]


def _fundo(c, W, H):
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, H)], [0xFFEDE8F2, 0xFFD6D0DE])))


def _txt(c, s, x, y, tam):
    f = skia.Font(skia.Typeface.MakeFromFile(FONTE), tam); c.drawString(s, x, y, f, skia.Paint(AntiAlias=True, Color=0xFF2A2440))


def boneco(c, nome, x, chao, alt, vista, rosto=None, direcao=1, aceso=0.0):
    P = MS.carregar(nome)
    if not getattr(P.H, "_r24", False):
        R24.instalar(P); P.H._r24 = True
    topo = P.esp["proporcoes_H"]["topo_cabeca"]
    HD.ativar(True); R24.ativar(True, chamativo=True); MS.relogio_aceso(aceso)
    try:
        P.H.desenhar(c, x, chao, alt * 4 / topo, vista=vista, direcao=direcao, rosto=rosto)
    finally:
        HD.ativar(False); R24.ativar(False, chamativo=False); MS.relogio_aceso(0.0)


def folha():
    W, H, chao = 2400, 1500, 1330
    sup = skia.Surface(W, H); c = sup.getCanvas(); _fundo(c, W, H)
    for i, vista in enumerate(("frente", "tres_quartos", "perfil", "costas")):
        x = 330 + i * 560
        boneco(c, "matheus", x, chao, 1.05 * H * 1.70 / 1.8, vista, rosto="sorriso" if vista != "costas" else None)
        _txt(c, vista.replace("_", " "), x - 60, chao + 70, 36)
    _txt(c, "Matheus (PROPOSTA): relogio no pulso esquerdo, pulseira de cordao no direito", 40, 70, 44)
    cv2.imwrite(str(SAIDA / "elenco_matheus_vistas.jpg"), sup.makeImageSnapshot().toarray()[:, :, :3], [cv2.IMWRITE_JPEG_QUALITY, 92])
    sup = skia.Surface(W, H); c = sup.getCanvas(); _fundo(c, W, H)
    for i, n in enumerate(NOMES):
        x = 330 + i * 560; P = MS.carregar(n)
        boneco(c, n, x, chao, 1.05 * H * P.esp["altura_m"] / 1.8 * 0.95, "tres_quartos", rosto="sorriso" if n != "criminoso" else "bravo")
        _txt(c, P.esp["nome"], x - 70, chao + 70, 40)
    _txt(c, "Elenco da minisserie (PROPOSTA)", 40, 70, 48)
    cv2.imwrite(str(SAIDA / "elenco_minisserie.jpg"), sup.makeImageSnapshot().toarray()[:, :, :3], [cv2.IMWRITE_JPEG_QUALITY, 92])
    # criminoso: 4 vistas + close do rosto (boné e balaclava preta)
    sup = skia.Surface(W, H); c = sup.getCanvas(); _fundo(c, W, H)
    for i, vista in enumerate(("frente", "tres_quartos", "perfil", "costas")):
        x = 260 + i * 470
        boneco(c, "criminoso", x, chao, 1.05 * H * 1.82 / 1.8 * 0.95, vista, rosto="bravo" if vista != "costas" else None)
        _txt(c, vista.replace("_", " "), x - 60, chao + 70, 36)
    c.save(); c.clipRect(skia.Rect.MakeXYWH(1860, 120, 520, 620))
    c.drawRect(skia.Rect.MakeXYWH(1860, 120, 520, 620), skia.Paint(Color=0xFF2A2F3E))
    boneco(c, "criminoso", 2120, 120 + 2950, 4700, "tres_quartos", rosto="bravo")
    c.restore()
    _txt(c, "close", 1880, 790, 36)
    _txt(c, "Criminoso (PROPOSTA): bone preto liso + balaclava preta, so os olhos a mostra", 40, 70, 44)
    cv2.imwrite(str(SAIDA / "elenco_criminoso_vistas.jpg"), sup.makeImageSnapshot().toarray()[:, :, :3], [cv2.IMWRITE_JPEG_QUALITY, 92])
    # close do braço com o relógio: normal x aceso
    W2, H2 = 1600, 900
    sup = skia.Surface(W2, H2); c = sup.getCanvas(); _fundo(c, W2, H2)
    for i, k in enumerate((0.0, 1.0)):
        c.save(); c.clipRect(skia.Rect.MakeXYWH(i * 800, 0, 800, H2))
        P = MS.carregar("matheus"); pose = P.H.pose_base("frente")
        boneco(c, "matheus", 400 + i * 800 - 330, 1850, 4200, "frente", rosto="sorriso", aceso=k)
        c.restore()
        _txt(c, "relogio normal" if k == 0 else "relogio aceso (visao)", i * 800 + 30, 60, 40)
    cv2.imwrite(str(SAIDA / "elenco_relogio_close.jpg"), sup.makeImageSnapshot().toarray()[:, :, :3], [cv2.IMWRITE_JPEG_QUALITY, 92])


if __name__ == "__main__":
    folha(); print("ok")
