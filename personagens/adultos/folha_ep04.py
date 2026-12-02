#!/usr/bin/env python3
"""Folha do elenco do EP04 (Julius + apoio)."""
import sys
from pathlib import Path
import skia
AQUI = Path(__file__).resolve().parent; sys.path.insert(0, str(AQUI))
import rig_adulto as RA   # noqa: E402
nomes = [("presidente", 1.0), ("ministro_a", 0.92), ("ministra_b", 0.87), ("ministro_c", 0.9), ("medico", 0.92), ("medica", 0.87), ("jandira", 0.87)]
W, H = 2400, 1000; s = skia.Surface(W, H); c = s.getCanvas(); c.clear(0xFFEDEBE6)
f = skia.Font(RA.carregar("juca").H.NUNITO, 28)
for i, (n, e) in enumerate(nomes):
    P = RA.carregar(n); x = 170 + i * 340
    P.H.desenhar(c, x, 930, 860 * e, "frente", 1, None, "neutro")
    t = P.nome; w = f.measureText(t); c.drawString(t, x - w / 2, 975, f, skia.Paint(AntiAlias=True, Color=0xFF1F2A44))
s.makeImageSnapshot().save(str(AQUI / "folhas" / "folha_elenco_ep04.png"), skia.kPNG)
