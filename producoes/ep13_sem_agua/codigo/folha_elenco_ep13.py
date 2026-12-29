#!/usr/bin/env python3
"""Folhas do elenco do EP13 "sem água" (PROPOSTA, 18/12/2026). O diretor pediu outro personagem principal (não o Dudu):
duas opções novas, Bia e Caio (`personagens/elenco_v2/elenco_ep13.py`), no padrão aprovado dos próximos episódios
(rosto v24 chamativo, acabamento HD, manga de 70 %, camiseta maior, tênis por personagem): 4 vistas, closes das
expressões do episódio e os dois lado a lado com os figurantes da minissérie (escala e contraste)."""
import sys
from pathlib import Path
import cv2, skia
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[2]
sys.path.insert(0, str(RAIZ / "producoes/ms_futuro_ep01/codigo")); sys.path.insert(0, str(RAIZ / "personagens/elenco_v2"))
import elenco_ep13  # noqa: E402,F401  (registra "bia" e "caio")
import folha_elenco as F1          # noqa: E402
import elenco_ms_futuro as MS      # noqa: E402
import atuacao_natural as AN       # noqa: E402
SAIDA = AQUI.parent / "planejamento"
EXPS = ("neutro", "curioso", "preocupacao", "surpresa", "aflito", "sorriso")


def _salvar(sup, nome):
    cv2.imwrite(str(SAIDA / nome), sup.makeImageSnapshot().toarray()[:, :, :3], [cv2.IMWRITE_JPEG_QUALITY, 92])


def folha():
    W, H, chao = 3000, 1500, 1330
    k = 1.05 * H / 1.8
    for nome, rot in (("bia", "Opcao A: Bia (~18 anos, 1,64 m): rabo de cavalo alto, camiseta azul-agua, calca preta, tenis cano alto"),
                      ("caio", "Opcao B: Caio (~17 anos, 1,73 m): cabelo ondulado com franja, camiseta verde-garrafa, jeans, tenis de skate")):
        P = MS.carregar(nome); AN.instalar_curioso(P)
        sup = skia.Surface(W, H); c = sup.getCanvas(); F1._fundo(c, W, H)
        for i, vista in enumerate(("frente", "tres_quartos", "perfil", "costas")):
            x = 330 + i * 700
            F1.boneco(c, nome, x, chao, k * P.altura_m, vista, rosto=None if vista == "costas" else "neutro")
            F1._txt(c, vista.replace("_", " "), x - 90, chao + 70, 36)
        F1._txt(c, rot, 40, 70, 40)
        _salvar(sup, f"elenco_{nome}_vistas.jpg")
        sup = skia.Surface(2400, 1000); c = sup.getCanvas(); F1._fundo(c, 2400, 1000)
        for i, r in enumerate(EXPS):
            F1.boneco(c, nome, 200 + i * 400, 2380, 3200 * P.altura_m / 1.72, "tres_quartos" if i % 2 else "frente", rosto=r)
            F1._txt(c, r, 120 + i * 400, 960, 30)
        _salvar(sup, f"elenco_{nome}_rostos.jpg")
    figs = MS.figurantes()
    sup = skia.Surface(3000, 1300); c = sup.getCanvas(); F1._fundo(c, 3000, 1300)
    kk = 0.95 * 1300 / 1.8
    lin = [("bia", None), ("caio", None)] + [(None, P) for P in figs[:6]]
    for i, (n, P) in enumerate(lin):
        if P is not None:
            n = [m for m, v in MS._CACHE.items() if v is P][0]
        PP = MS.carregar(n)
        F1.boneco(c, n, 200 + i * 360, 1180, kk * PP.altura_m, "tres_quartos", rosto="neutro")
    F1._txt(c, "Escala: Bia e Caio (as duas opcoes) ao lado dos figurantes da minisserie", 40, 70, 40)
    _salvar(sup, "elenco_escala.jpg")


if __name__ == "__main__":
    folha(); print("ok")
