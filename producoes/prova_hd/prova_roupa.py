#!/usr/bin/env python3
"""Prova de figurino (09/12/2026), PROPOSTA. Pedido do diretor: "pode fazer a camiseta maior também, dá impressão que a camiseta
é curta para o personagem; pode pôr alguns tênis diferentes nos personagens com marcas neles".

Fileira do elenco de camiseta (Heitor, Jubileu, Davi, Lucas, Esposa, Mãe, Dudu) de frente e em 3/4, antes (acabamento HD aprovado)
e depois (camiseta comprida + tênis por personagem), e um close dos pés. Marcas dos tênis: só símbolos próprios do canal.

Uso: .venv/bin/python producoes/prova_hd/prova_roupa.py
"""
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import prova_hd as PH                              # noqa: E402  (configura os caminhos do elenco e do rosto v24)
import numpy as np, cv2, skia                      # noqa: E402
import acabamento_hd as HD                         # noqa: E402
import elenco as EL                                # noqa: E402
import elenco_ep08 as E8                           # noqa: E402
import elenco_ep09 as E9                           # noqa: E402
import elenco_ep10 as E10                          # noqa: E402

R24 = PH.PA.R24
SAIDA = AQUI / "saida"
ELENCO = [(EL, "heitor_v2e"), (EL, "jubileu_v2e"), (EL, "davi_v2e"), (E9, "lucas"), (E8, "esposa"), (E9, "mae"), (E10, "dudu")]
FONTE = skia.Typeface.MakeFromFile(str(AQUI.parents[1] / "assets/fontes/RobotoCondensed-ExtraBold.ttf"))


def _fundo(c, W, H):
    p = skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, H)], [0xFFE9E2D6, 0xFFD8CFC2, 0xFFB9B0A6], [0, 0.72, 1.0]))
    c.drawRect(skia.Rect.MakeWH(W, H), p)


def _texto(c, s, x, y, tam=34, cor=0xFF2B2B33):
    c.drawString(s, x, y, skia.Font(FONTE, tam), skia.Paint(AntiAlias=True, Color=cor))


def fileira(novo, vista, W=2160, H=1250, chao=1150, escala=1.0, x0=None):
    sup = skia.Surface(W, H); c = sup.getCanvas(); _fundo(c, W, H)
    HD.CAMISA["ext"] = HD._CAMISA_EXT if novo else 0.0
    n = len(ELENCO); passo = W / (n + 0.2)
    for i, (mod, nome) in enumerate(ELENCO):
        P = mod.carregar(nome)
        HD.instalar(P)
        if not getattr(P.H, "_r24", False):
            try:
                R24.instalar(P)
            except Exception:
                pass
            P.H._r24 = True
        tab = HD.TENIS_ELENCO
        if not novo:
            HD.TENIS_ELENCO = {}
        esp = P.esp; topo = esp.get("proporcoes_H", {}).get("topo_cabeca", 6.0)
        alt = 1.05 * escala * H * esp.get("altura_m", 1.6) / 1.8
        x = (x0 or passo * 0.6) + i * passo
        HD.ativar(True); R24.ativar(True, chamativo=True)
        try:
            P.H.desenhar(c, x, chao, alt * 4 / topo, vista=vista, direcao=1, rosto="feliz" if "feliz" in P.H.EXPRESSOES else None)
        finally:
            HD.ativar(False); R24.ativar(False, chamativo=False); HD.TENIS_ELENCO = tab
        _texto(c, esp.get("nome", nome), x - 45 * W / 2160, chao + 60 * H / 1250, 34 * H / 1250)
    return sup.makeImageSnapshot().toarray()[:, :, :3].copy()


def main():
    HD._CAMISA_EXT = HD.CAMISA["ext"]
    for vista in ("frente", "tres_quartos"):
        a = fileira(False, vista); b = fileira(True, vista)
        for img, txt in ((a, "ANTES"), (b, "DEPOIS: camiseta comprida + tenis por personagem")):
            cv2.putText(img, txt, (30, 60), cv2.FONT_HERSHEY_DUPLEX, 1.4, (40, 40, 50), 2, cv2.LINE_AA)
        cv2.imwrite(str(SAIDA / f"roupa_{vista}_antes_x_depois.jpg"), np.vstack([a, b]), [cv2.IMWRITE_JPEG_QUALITY, 92])
        print("ok", vista, flush=True)
    # close dos tênis: cada personagem desenhado grande (vetorial), recortado nos pés; 3/4 em cima, frente embaixo
    linhas = []
    for vista in ("tres_quartos", "perfil", "frente"):
        tiles = []
        for mod, nome in ELENCO:
            P = mod.carregar(nome); sup = skia.Surface(560, 380); c = sup.getCanvas(); _fundo(c, 560, 380)
            HD.ativar(True)
            try:
                P.H.desenhar(c, 280 if vista != "perfil" else 230, 330, 1500, vista=vista, direcao=1)
            finally:
                HD.ativar(False)
            _texto(c, f"{P.esp.get('nome', nome)} - {HD.TENIS_ELENCO.get(P.esp.get('nome'), ('-',))[0].replace('_', ' ')}", 14, 368, 26)
            tiles.append(sup.makeImageSnapshot().toarray()[:, :, :3].copy())
        linhas.append(np.hstack(tiles[:4])); linhas.append(np.hstack(tiles[4:] + [np.full_like(tiles[0], 230)]))
    cv2.imwrite(str(SAIDA / "tenis_close.jpg"), np.vstack(linhas), [cv2.IMWRITE_JPEG_QUALITY, 92])
    HD.CAMISA["ext"] = HD._CAMISA_EXT


if __name__ == "__main__":
    main()
