#!/usr/bin/env python3
"""Folhas do elenco do EP3 (PROPOSTA): o Matheus do futuro ao lado do Matheus de agora (4 vistas), closes do rosto, o relógio
rachado × o relógio de agora e o "sorriso estranho" do Rafael."""
import sys
from pathlib import Path
import cv2, skia
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[2]
sys.path.insert(0, str(RAIZ / "producoes/ms_futuro_ep01/codigo"))
import folha_elenco as F1          # noqa: E402  (boneco, fundo e texto iguais aos do EP1)
import elenco_ms_futuro as MS      # noqa: E402
SAIDA = AQUI.parent / "planejamento"


def _salvar(sup, nome):
    cv2.imwrite(str(SAIDA / nome), sup.makeImageSnapshot().toarray()[:, :, :3], [cv2.IMWRITE_JPEG_QUALITY, 92])


def folha():
    W, H, chao = 3200, 1500, 1330
    sup = skia.Surface(W, H); c = sup.getCanvas(); F1._fundo(c, W, H)
    for i, vista in enumerate(("frente", "tres_quartos", "perfil", "costas")):
        x = 260 + i * 780
        F1.boneco(c, "matheus", x, chao, 1.05 * H * 1.70 / 1.8, vista, rosto="neutro" if vista != "costas" else None)
        F1.boneco(c, "matheus_velho", x + 330, chao, 1.05 * H * 1.68 / 1.8, vista, rosto="perdeu_tudo" if vista != "costas" else None)
        F1._txt(c, vista.replace("_", " "), x + 60, chao + 70, 36)
    F1._txt(c, "Matheus de agora (esquerda) e o Matheus do futuro (PROPOSTA, ~55 anos): grisalho, barba, rugas, relogio rachado", 40, 70, 40)
    _salvar(sup, "elenco_matheus_futuro_vistas.jpg")
    # closes: o Matheus do futuro em 3 vistas e 3 expressões, o Matheus de agora para comparar
    sup = skia.Surface(2800, 1000); c = sup.getCanvas(); F1._fundo(c, 2800, 1000)
    for i, (n, v, r) in enumerate((("matheus", "tres_quartos", "neutro"), ("matheus_velho", "frente", "perdeu_tudo"),
                                   ("matheus_velho", "tres_quartos", "exausto"), ("matheus_velho", "tres_quartos", "velho_fala"),
                                   ("matheus_velho", "perfil", "perdeu_tudo"), ("rafael", "tres_quartos", "sorriso_estranho"),
                                   ("rafael", "frente", "sorriso_estranho"))):
        F1.boneco(c, n, 200 + i * 400, 2380, 3200, v, rosto=r)
        F1._txt(c, r.replace("_", " "), 110 + i * 400, 960, 30)
    _salvar(sup, "elenco_ep03_rostos.jpg")
    # relógio de agora (aceso na visão) × relógio do futuro (rachado, apagado): close do pulso, desenhado direto
    sup = skia.Surface(1600, 900); c = sup.getCanvas(); F1._fundo(c, 1600, 900)
    for i, (rach, pele, ac) in enumerate(((False, "#c98a5e", 1.0), (True, "#b98463", 0.0))):
        c.save(); c.translate(400 + i * 800, 560); c.scale(1700, 1700)
        larg = 0.215
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-larg / 2, -0.45, larg / 2, 0.08), 0.05, 0.05), MS._p(MS._rgb(pele)))
        MS.relogio_aceso(ac); MS._relogio(c, larg, frente=True, rachado=rach); MS.relogio_aceso(0.0)
        c.restore()
    F1._txt(c, "relogio de agora (aceso na visao)          relogio do futuro (rachado, apagado)", 40, 60, 34)
    _salvar(sup, "elenco_ep03_relogios.jpg")


if __name__ == "__main__":
    folha(); print("ok")
