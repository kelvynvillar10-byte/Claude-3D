#!/usr/bin/env python3
"""Folha do protagonista do EP14 "a Terra parando" (29/12/2026): o Heitor (elenco v2.1) no padrão aprovado dos
próximos episódios (rosto v24 chamativo, acabamento HD, manga de 70 %, camiseta maior, tênis cano alto com a lupa),
para o diretor conferir antes do render. Nenhum rig aprovado é alterado (cópia via `elenco_ms_futuro.carregar`)."""
import sys
from pathlib import Path
import cv2, skia
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[2]
sys.path.insert(0, str(RAIZ / "producoes/ms_futuro_ep01/codigo")); sys.path.insert(0, str(RAIZ / "personagens/elenco_v2"))
import folha_elenco as F1          # noqa: E402
import elenco_ms_futuro as MS      # noqa: E402
import atuacao_natural as AN       # noqa: E402
SAIDA = AQUI.parent / "planejamento"
EXPS = ("neutro", "curioso", "surpresa", "preocupacao", "aflito", "sorriso")


def _salvar(sup, nome):
    cv2.imwrite(str(SAIDA / nome), sup.makeImageSnapshot().toarray()[:, :, :3], [cv2.IMWRITE_JPEG_QUALITY, 92])


def folha():
    W, H, chao = 3000, 1500, 1330
    k = 1.05 * H / 1.8
    P = MS.carregar("heitor"); AN.instalar_curioso(P)
    sup = skia.Surface(W, H); c = sup.getCanvas(); F1._fundo(c, W, H)
    for i, vista in enumerate(("frente", "tres_quartos", "perfil", "costas")):
        x = 330 + i * 700
        F1.boneco(c, "heitor", x, chao, k * P.altura_m, vista, rosto=None if vista == "costas" else "neutro")
        F1._txt(c, vista.replace("_", " "), x - 90, chao + 70, 36)
    F1._txt(c, f"Heitor (elenco v2.1, {P.altura_m:.2f} m) no padrao novo: rosto v24 chamativo, acabamento HD, tenis cano alto com a lupa", 40, 70, 40)
    _salvar(sup, "elenco_heitor_vistas.jpg")
    sup = skia.Surface(2400, 1000); c = sup.getCanvas(); F1._fundo(c, 2400, 1000)
    for i, r in enumerate(EXPS):
        F1.boneco(c, "heitor", 200 + i * 400, 2380, 3200 * P.altura_m / 1.72, "tres_quartos" if i % 2 else "frente", rosto=r)
        F1._txt(c, r, 120 + i * 400, 960, 30)
    _salvar(sup, "elenco_heitor_rostos.jpg")


if __name__ == "__main__":
    folha(); print("ok")
