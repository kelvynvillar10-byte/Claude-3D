#!/usr/bin/env python3
"""Folhas do elenco do EP2 (PROPOSTA): Rafael em 4 vistas e o elenco do episódio lado a lado (Matheus igual ao EP1)."""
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
    W, H, chao = 2400, 1500, 1330
    sup = skia.Surface(W, H); c = sup.getCanvas(); F1._fundo(c, W, H)
    for i, vista in enumerate(("frente", "tres_quartos", "perfil", "costas")):
        x = 330 + i * 560
        F1.boneco(c, "rafael", x, chao, 1.05 * H * 1.74 / 1.8, vista, rosto="sorriso" if vista != "costas" else None)
        F1._txt(c, vista.replace("_", " "), x - 60, chao + 70, 36)
    F1._txt(c, "Rafael (PROPOSTA): melhor amigo do Matheus, visual fixo nos EPs 2 a 4", 40, 70, 44)
    _salvar(sup, "elenco_rafael_vistas.jpg")
    nomes = ["matheus", "rafael", "criminoso", "homem", "apressado", "namorada", "namorado", "vigia"]
    W2 = 3080; sup = skia.Surface(W2, H); c = sup.getCanvas(); F1._fundo(c, W2, H)
    for i, n in enumerate(nomes):
        x = 210 + i * 380; P = MS.carregar(n)
        F1.boneco(c, n, x, chao, 1.05 * H * P.esp["altura_m"] / 1.8 * 0.9, "tres_quartos",
                  rosto={"criminoso": "bravo"}.get(n, "sorriso"))
        F1._txt(c, P.esp["nome"], x - 80, chao + 70, 36)
    F1._txt(c, "Elenco do EP2: Matheus, criminoso e o homem iguais ao EP1; novos: Rafael (aprovado), apressado, namorada, namorado, vigia", 40, 70, 38)
    _salvar(sup, "elenco_ep02.jpg")
    # closes de rosto dos figurantes novos (óculos, barba), de frente e de 3/4
    sup = skia.Surface(2400, 900); c = sup.getCanvas(); F1._fundo(c, 2400, 900)
    for i, (n, v) in enumerate((("apressado", "frente"), ("apressado", "tres_quartos"), ("namorado", "frente"), ("namorado", "tres_quartos"),
                                ("vigia", "frente"), ("vigia", "perfil"))):
        F1.boneco(c, n, 200 + i * 400, 2500, 3000, v, rosto="neutro")
    _salvar(sup, "elenco_ep02_rostos.jpg")
    figs = MS.figurantes(); W3 = 220 * len(figs) + 200
    sup = skia.Surface(W3, 1100); c = sup.getCanvas(); F1._fundo(c, W3, 1100)
    for i, P in enumerate(figs):
        F1.boneco(c, f"fig2_{i + 1}", 180 + i * 220, 1000, 700 * P.esp["altura_m"] / 1.8, "tres_quartos", rosto="sorriso")
    F1._txt(c, "Figurantes do EP2: cabelo, barba e óculos variados (moradores do EP12)", 40, 60, 36)
    _salvar(sup, "elenco_ep02_figurantes.jpg")


if __name__ == "__main__":
    folha(); print("ok")
