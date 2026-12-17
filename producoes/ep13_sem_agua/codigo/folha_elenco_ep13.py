#!/usr/bin/env python3
"""Folha do elenco do EP13 "sem água" (PROPOSTA): o Dudu (o "tu" do episódio, o mesmo do EP10/EP11) no padrão aprovado
dos próximos episódios (rosto v24 chamativo, acabamento HD, manga de 70 %, camiseta maior, tênis de corrida com o raio),
nas 4 vistas, closes das expressões do episódio e os figurantes reaproveitados da minissérie (fila, supermercado)."""
import sys
from pathlib import Path
import cv2, skia
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[2]
sys.path.insert(0, str(RAIZ / "producoes/ms_futuro_ep01/codigo")); sys.path.insert(0, str(RAIZ / "personagens/elenco_v2"))
import elenco_ep10  # noqa: E402,F401  (registra o "dudu")
import folha_elenco as F1          # noqa: E402
import elenco_ms_futuro as MS      # noqa: E402
import atuacao_natural as AN       # noqa: E402
SAIDA = AQUI.parent / "planejamento"


def _salvar(sup, nome):
    cv2.imwrite(str(SAIDA / nome), sup.makeImageSnapshot().toarray()[:, :, :3], [cv2.IMWRITE_JPEG_QUALITY, 92])


def folha():
    AN.instalar_curioso(MS.carregar("dudu"))
    W, H, chao = 3000, 1500, 1330
    k = 1.05 * H / 1.8
    sup = skia.Surface(W, H); c = sup.getCanvas(); F1._fundo(c, W, H)
    for i, vista in enumerate(("frente", "tres_quartos", "perfil", "costas")):
        x = 330 + i * 700
        F1.boneco(c, "dudu", x, chao, k * 1.72, vista, rosto=None if vista == "costas" else "neutro")
        F1._txt(c, vista.replace("_", " "), x - 90, chao + 70, 36)
    F1._txt(c, "Dudu, o \"tu\" do episodio (o mesmo do EP10/EP11), no padrao HD aprovado: rosto v24, manga 70 %, tenis de corrida", 40, 70, 40)
    _salvar(sup, "elenco_dudu_vistas.jpg")
    exps = ("neutro", "curioso", "preocupacao", "surpresa", "aflito", "determinado")
    sup = skia.Surface(2400, 1000); c = sup.getCanvas(); F1._fundo(c, 2400, 1000)
    for i, r in enumerate(exps):
        F1.boneco(c, "dudu", 200 + i * 400, 2380, 3200, "tres_quartos" if i % 2 else "frente", rosto=r)
        F1._txt(c, r, 120 + i * 400, 960, 30)
    _salvar(sup, "elenco_dudu_rostos.jpg")
    figs = MS.figurantes()
    sup = skia.Surface(3600, 1300); c = sup.getCanvas(); F1._fundo(c, 3600, 1300)
    for i, P in enumerate(figs[:12]):
        nome = [n for n, v in MS._CACHE.items() if v is P][0]
        F1.boneco(c, nome, 160 + i * 290, 1180, 0.95 * 1300 / 1.8 * P.altura_m, ("frente", "tres_quartos")[i % 2], rosto="neutro")
    F1._txt(c, "Figurantes reaproveitados da minisserie (cabelo, barba e oculos variados): fila do caminhao-pipa, supermercado, rua", 40, 70, 40)
    _salvar(sup, "elenco_figurantes.jpg")


if __name__ == "__main__":
    folha(); print("ok")
