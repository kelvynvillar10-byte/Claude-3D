#!/usr/bin/env python3
"""Folhas do elenco do EP4 (PROPOSTA): o Matheus criança ao lado do Matheus de agora e do Matheus do futuro (4 vistas),
closes do rosto e a pessoa misteriosa (capuz, rosto sempre na sombra), normal e em contraluz."""
import sys
from pathlib import Path
import cv2, skia
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[2]
sys.path.insert(0, str(RAIZ / "producoes/ms_futuro_ep01/codigo"))
import folha_elenco as F1          # noqa: E402
import elenco_ms_futuro as MS      # noqa: E402
SAIDA = AQUI.parent / "planejamento"


def _salvar(sup, nome):
    cv2.imwrite(str(SAIDA / nome), sup.makeImageSnapshot().toarray()[:, :, :3], [cv2.IMWRITE_JPEG_QUALITY, 92])


def folha():
    W, H, chao = 3600, 1500, 1330
    k = 1.05 * H / 1.8
    sup = skia.Surface(W, H); c = sup.getCanvas(); F1._fundo(c, W, H)
    for i, vista in enumerate(("frente", "tres_quartos", "perfil", "costas")):
        x = 230 + i * 880
        rosto = None if vista == "costas" else "neutro"
        F1.boneco(c, "matheus_crianca", x, chao, k * 1.28, vista, rosto=None if vista == "costas" else "sorriso")
        F1.boneco(c, "matheus", x + 260, chao, k * 1.70, vista, rosto=rosto)
        F1.boneco(c, "matheus_velho", x + 560, chao, k * 1.68, vista, rosto=None if vista == "costas" else "perdeu_tudo")
        F1._txt(c, vista.replace("_", " "), x + 120, chao + 70, 36)
    F1._txt(c, "Matheus crianca (PROPOSTA, ~8 anos), o Matheus de agora e o Matheus do futuro: o mesmo topete, o mesmo rosto", 40, 70, 40)
    _salvar(sup, "elenco_matheus_crianca_vistas.jpg")
    sup = skia.Surface(2400, 1000); c = sup.getCanvas(); F1._fundo(c, 2400, 1000)
    for i, (n, v, r) in enumerate((("matheus_crianca", "tres_quartos", "sorriso"), ("matheus_crianca", "frente", "surpresa"),
                                   ("matheus_crianca", "perfil", "neutro"), ("matheus", "tres_quartos", "neutro"),
                                   ("matheus_crianca", "tres_quartos", "pensativo"), ("matheus_crianca", "frente", "neutro"))):
        F1.boneco(c, n, 200 + i * 400, 2380 if n == "matheus" else 2200, 3200 if n == "matheus" else 2470, v, rosto=r)
        F1._txt(c, (n.replace("matheus_crianca", "crianca") + " " + r), 90 + i * 400, 960, 28)
    _salvar(sup, "elenco_ep04_rostos.jpg")
    sup = skia.Surface(3000, 1500); c = sup.getCanvas(); F1._fundo(c, 3000, 1500)
    for i, vista in enumerate(("frente", "tres_quartos", "perfil", "costas")):
        F1.boneco(c, "misterio", 300 + i * 620, chao, k * 1.82, vista, rosto="neutro" if vista != "costas" else None)
        F1._txt(c, vista.replace("_", " "), 230 + i * 620, chao + 70, 36)
    F1._txt(c, "Pessoa misteriosa (PROPOSTA): capuz, roupa escura, o rosto nunca aparece; em cena, quase sempre em contraluz", 40, 70, 40)
    _salvar(sup, "elenco_misterio_vistas.jpg")


if __name__ == "__main__":
    folha(); print("ok")
