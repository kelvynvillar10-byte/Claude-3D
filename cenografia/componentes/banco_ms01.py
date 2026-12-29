"""Cenografia — AGÊNCIA BANCÁRIA genérica (minissérie "E se Matheus pudesse ver o futuro…", 09/12/2026).

Novo estilo de lote para `fachada_quadra` (lotes fixos: {"estilo": "agencia", "largura": 12.0}): mesma convenção do kit de
prédios (fachada no plano x = 0 voltada para −x, corpo de x = 0 a D, y de 0 a L, z para cima; calçada em Z0 = 0,15).

Por fora: térreo alto todo em VIDRO (transparente: a rua vê o salão aceso à noite), caixilhos de alumínio, rodapé de
granito, porta dupla de vidro com puxadores no meio, marquise verde-petróleo com spots embaixo (poça de luz na calçada) e
letreiro com a palavra comum "BANCO" (sem marca, sem símbolo de banco real; cores escolhidas para não lembrar nenhum).
Andares de cima em painéis com faixas de janela escura.
Por dentro (câmera pode entrar): piso polido, forro com painéis de luz, balcão dos caixas com divisórias de vidro e
monitores, relógio na parede do fundo, pedestais de fila com fita, cadeiras de espera, plantas, pilares e quadros genéricos;
sala dos caixas eletrônicos à esquerda da porta (2 terminais com tela acesa, virados para a rua).
"""
import math
import bpy
from cenografia.nucleo.registro import componente
from cenografia.nucleo import geometria as G, materiais as M, luz as LZ
from cenografia.componentes import predios as PR

Z0 = PR.Z0
TEXTOS = ["BANCO"]
COR = {"marca": "#1f6f6a", "marca_s": "#164f4c", "acento": "#e8b84a", "aluminio": "#c3c7cc", "granito": "#2a2c31",
       "parede": "#efece6", "forro": "#f5f3ef", "piso": "#d6d2ca", "madeira": "#8a6a4e", "cadeira": "#33414f"}


def _vidro_claro():
    """Vidro transparente (transmissão, IOR baixo: quase sem distorção, com um reflexo leve nas bordas)."""
    chave = ("vidro_claro_ms01",)
    if chave in M._CACHE:
        return M._CACHE[chave]
    t = M._NT("vidro_claro_ms01")
    b = t.b; b.inputs["Base Color"].default_value = (0.92, 0.97, 1.0, 1.0); b.inputs["Roughness"].default_value = 0.03
    b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = 1.12
    return M._guardar(chave, t.m)


def _s(o):
    o["suspenso"] = True
    return o


def _cx(nome, c0, c1, mat, col, ch=0.0):
    return _s(G.caixa(nome, c0, c1, mat, col, chanfro=ch))


def _cil(nome, base, r, h, mat, col, lados=20):
    return _s(G.cilindro(nome, base, r, h, mat, col, lados=lados))


def agencia(nome, col, rng, L, D, p):
    n_sup = p.get("andares", 2); H_t = 4.3; ZT = Z0 + H_t; H = ZT + n_sup * PR.H_ANDAR
    m_marca = M.pintura(COR["marca"], rug=0.35, desgaste=0.1); m_marca_s = M.pintura(COR["marca_s"], rug=0.4, desgaste=0.1)
    m_alu = M.pintura(COR["aluminio"], rug=0.28, metal=0.85, desgaste=0.05); m_gran = M.pintura(COR["granito"], rug=0.18, desgaste=0.05)
    m_par = M.pintura(COR["parede"], rug=0.7, desgaste=0.08); m_forro = M.pintura(COR["forro"], rug=0.8, desgaste=0.02)
    m_piso = M.azulejo(COR["piso"], tam_m=0.6); m_vidro = _vidro_claro(); m_escuro = M.vidro("#1b2733", 0.06)
    m_luz = M.emissor("#f4f8ff", 3.2); m_acento = M.pintura(COR["acento"], rug=0.4)
    yc = L / 2
    # ---------------------------------------------------------------- casca: piso, paredes, forro, laje, andares
    _cx(f"{nome}_piso", (0.0, 0.0, 0.0), (D, L, Z0), m_piso, col)
    _cx(f"{nome}_pared_e", (0.0, 0.0, 0.0), (D, 0.25, H), m_par, col)
    _cx(f"{nome}_pared_d", (0.0, L - 0.25, 0.0), (D, L, H), m_par, col)
    _cx(f"{nome}_fundo", (D - 0.25, 0.0, 0.0), (D, L, H), m_par, col)
    _cx(f"{nome}_forro", (0.0, 0.25, ZT - 0.35), (D - 0.25, L - 0.25, ZT - 0.3), m_forro, col)
    _cx(f"{nome}_laje", (-0.05, 0.0, ZT - 0.3), (D, L, ZT + 0.05), m_marca_s, col)
    _cx(f"{nome}_corpo", (0.0, 0.0, ZT + 0.05), (D, L, H), M.pintura("#e9e6df", rug=0.5, desgaste=0.12), col, 0.02)
    for k in range(n_sup):                                     # andares: faixa de janela escura + painel verde
        z = ZT + 0.05 + k * PR.H_ANDAR
        _cx(f"{nome}_faixa{k}", (-0.06, 0.4, z + 0.85), (0.0, L - 0.4, z + 2.25), m_escuro, col)
        for j in range(1, int(L / 1.5)):
            _cx(f"{nome}_mont{k}_{j}", (-0.09, j * 1.5 - 0.03, z + 0.85), (-0.04, j * 1.5 + 0.03, z + 2.25), m_alu, col)
        _cx(f"{nome}_painel{k}", (-0.08, 0.0, z + 2.25), (0.0, L, z + 2.6), m_marca, col)
    _cx(f"{nome}_platib", (-0.1, 0.0, H - 0.05), (0.3, L, H + 0.6), m_marca_s, col)
    # ---------------------------------------------------------------- fachada do térreo: vidro, caixilhos, porta
    _cx(f"{nome}_rodape", (-0.06, 0.0, 0.0), (0.12, yc - 1.15, Z0 + 0.45), m_gran, col)
    _cx(f"{nome}_rodape2", (-0.06, yc + 1.15, 0.0), (0.12, L, Z0 + 0.45), m_gran, col)
    _cx(f"{nome}_vidro_e", (0.03, 0.25, Z0 + 0.45), (0.05, yc - 1.15, ZT - 0.65), m_vidro, col)
    _cx(f"{nome}_vidro_d", (0.03, yc + 1.15, Z0 + 0.45), (0.05, L - 0.25, ZT - 0.65), m_vidro, col)
    _cx(f"{nome}_bandeira", (0.03, yc - 1.15, Z0 + 2.45), (0.05, yc + 1.15, ZT - 0.65), m_vidro, col)
    ys = [0.25] + [y for y in [0.25 + 1.6 * i for i in range(1, 20)] if y < yc - 1.3] + [yc - 1.15, yc + 1.15]
    ys += [y for y in [yc + 1.15 + 1.6 * i for i in range(1, 20)] if y < L - 0.4] + [L - 0.25]
    for i, y in enumerate(ys):                                # montantes
        _cx(f"{nome}_mont_t{i}", (-0.04, y - 0.045, Z0), (0.1, y + 0.045, ZT - 0.6), m_alu, col)
    for i, (y0, y1) in enumerate(((0.25, yc - 1.15), (yc + 1.15, L - 0.25), (yc - 1.15, yc + 1.15))):
        _cx(f"{nome}_trav_a{i}", (-0.04, y0, ZT - 0.7), (0.1, y1, ZT - 0.6), m_alu, col)       # travessa de cima
        _cx(f"{nome}_trav_b{i}", (-0.04, y0, Z0 + 0.42 if i < 2 else Z0 + 2.4), (0.1, y1, Z0 + 0.5 if i < 2 else Z0 + 2.48), m_alu, col)
    for s, (ya, yb) in enumerate(((yc - 1.12, yc - 0.02), (yc + 0.02, yc + 1.12))):          # porta dupla de vidro
        _cx(f"{nome}_folha{s}", (0.02, ya, Z0 + 0.02), (0.06, yb, Z0 + 2.38), m_vidro, col)
        for (a, b) in ((ya, ya + 0.06), (yb - 0.06, yb)):
            _cx(f"{nome}_folha{s}_m{a:.2f}", (0.0, a, Z0 + 0.02), (0.08, b, Z0 + 2.38), m_alu, col)
        _cx(f"{nome}_folha{s}_r", (0.0, ya, Z0 + 0.02), (0.08, yb, Z0 + 0.16), m_alu, col)
        yp = yb - 0.16 if s == 0 else ya + 0.16                                                # puxador vertical
        _s(G.cilindro_eixo(f"{nome}_pux{s}", (-0.06, yp, Z0 + 0.8), (-0.06, yp, Z0 + 1.6), 0.018, m_alu, col, lados=12))
    _cx(f"{nome}_tapete", (0.1, yc - 1.0, Z0), (1.3, yc + 1.0, Z0 + 0.012), M.borracha("#262a2f"), col)
    # ---------------------------------------------------------------- marquise e letreiro
    _cx(f"{nome}_marquise", (-1.4, 0.0, ZT - 0.62), (0.1, L, ZT - 0.42), m_marca, col, 0.02)
    _cx(f"{nome}_marq_borda", (-1.46, 0.0, ZT - 0.66), (-1.38, L, ZT - 0.38), m_acento, col)
    for i in range(int(L / 2.0)):
        y = 1.0 + i * 2.0
        sp = _cil(f"{nome}_spot{i}", (-0.7, y, ZT - 0.64), 0.07, 0.02, M.emissor("#fff4e0", 6.0), col, 16); sp.lightgroup = "artificial"
        LZ.luz_ponto(f"{nome}_spotL{i}", (-0.7, y, ZT - 0.7), p.get("watts_spot", 45), "#ffeccc", "artificial", raio=0.1, tipo="SPOT",
                     alvo=(-1.0, y, 0.0), angulo=95)
    _cx(f"{nome}_letreiro", (-0.16, 1.2, ZT - 0.38), (-0.02, L - 1.2, ZT + 0.62), m_marca_s, col, 0.02)
    let = G.texto(f"{nome}_txt", "BANCO", (-0.175, yc, ZT + 0.12), 0.72, M.emissor("#ffffff", 2.6), col,
                  rot=(math.radians(90), 0, math.radians(-90)), extrusao=0.02)
    let.lightgroup = "artificial"
    _cx(f"{nome}_let_acento", (-0.18, yc - 1.6, ZT - 0.25), (-0.15, yc + 1.6, ZT - 0.17), m_acento, col)
    # ---------------------------------------------------------------- sala dos caixas eletrônicos (à esquerda: y < 3)
    _cx(f"{nome}_div_atm", (0.3, 3.0, Z0), (4.2, 3.12, ZT - 0.35), m_par, col)
    for i, y in enumerate((0.95, 2.1)):
        x = 3.7
        _cx(f"{nome}_atm{i}", (x, y - 0.38, Z0), (x + 0.5, y + 0.38, Z0 + 1.6), M.pintura("#d9dde2", rug=0.4, metal=0.3), col, 0.02)
        _cx(f"{nome}_atm{i}_faixa", (x - 0.01, y - 0.38, Z0 + 1.6), (x + 0.5, y + 0.38, Z0 + 1.85), m_marca, col)
        tela = _cx(f"{nome}_atm{i}_tela", (x - 0.012, y - 0.2, Z0 + 1.12), (x, y + 0.2, Z0 + 1.42), M.emissor("#8fd7ff", 2.4), col)
        tela.lightgroup = "artificial"
        _cx(f"{nome}_atm{i}_tecl", (x - 0.16, y - 0.22, Z0 + 0.92), (x, y + 0.22, Z0 + 1.0), M.pintura("#3a3f46", rug=0.5), col)
    _cx(f"{nome}_lixo_atm", (2.6, 2.75, Z0), (2.9, 2.95, Z0 + 0.55), M.pintura("#7c858f", rug=0.5, metal=0.4), col)
    # ---------------------------------------------------------------- salão: balcão dos caixas, divisórias, monitores
    xb0, xb1 = D - 3.4, D - 2.6; yb0, yb1 = 3.8, L - 0.9
    _cx(f"{nome}_balcao", (xb0, yb0, Z0), (xb1, yb1, Z0 + 1.1), M.pintura(COR["madeira"], rug=0.45, desgaste=0.1), col, 0.02)
    _cx(f"{nome}_balcao_tampo", (xb0 - 0.08, yb0, Z0 + 1.1), (xb1, yb1, Z0 + 1.15), m_gran, col)
    _cx(f"{nome}_balcao_faixa", (xb0 - 0.01, yb0, Z0 + 0.82), (xb0, yb1, Z0 + 0.92), m_marca, col)
    n_cx = max(3, int((yb1 - yb0) / 1.7)); passo = (yb1 - yb0) / n_cx
    for i in range(n_cx + 1):
        y = yb0 + i * passo
        _cx(f"{nome}_div_cx{i}", (xb0 + 0.05, y - 0.03, Z0 + 1.15), (xb1, y + 0.03, Z0 + 2.0), m_alu, col)
    _cx(f"{nome}_vidro_cx", (xb0 + 0.12, yb0, Z0 + 1.15), (xb0 + 0.14, yb1, Z0 + 2.0), m_vidro, col)
    _cx(f"{nome}_trav_cx", (xb0 + 0.08, yb0, Z0 + 1.98), (xb0 + 0.18, yb1, Z0 + 2.04), m_alu, col)
    for i in range(n_cx):
        y = yb0 + (i + 0.5) * passo
        _cx(f"{nome}_mon{i}", (xb1 - 0.35, y - 0.25, Z0 + 1.2), (xb1 - 0.32, y + 0.25, Z0 + 1.52), M.pintura("#1d2024", rug=0.3), col)
        tl = _cx(f"{nome}_mon{i}_t", (xb1 - 0.36, y - 0.22, Z0 + 1.23), (xb1 - 0.355, y + 0.22, Z0 + 1.49), M.emissor("#bfe3ff", 1.4), col)
        tl.lightgroup = "artificial"
        _cx(f"{nome}_cad_cx{i}", (xb1 + 0.25, y - 0.25, Z0), (xb1 + 0.75, y + 0.25, Z0 + 0.5), M.pintura(COR["cadeira"], rug=0.6), col)
        _cx(f"{nome}_cad_cx{i}_e", (xb1 + 0.7, y - 0.25, Z0 + 0.5), (xb1 + 0.8, y + 0.25, Z0 + 1.15), M.pintura(COR["cadeira"], rug=0.6), col)
        _cx(f"{nome}_num{i}", (xb0 - 0.02, y - 0.12, Z0 + 2.12), (xb0 + 0.02, y + 0.12, Z0 + 2.36), M.emissor("#ffd27a", 1.8), col).lightgroup = "artificial"
    _cx(f"{nome}_faixa_fundo", (D - 0.27, 0.25, Z0 + 2.6), (D - 0.25, L - 0.25, Z0 + 3.0), m_marca, col)
    rx, rz = D - 0.27, Z0 + 3.35                                    # relógio na parede do fundo (virado para −x)
    _s(G.cilindro_eixo(f"{nome}_rel_aro", (rx, yc, rz), (rx - 0.04, yc, rz), 0.26, M.pintura("#2b2b2e", rug=0.4), col, lados=48))
    _s(G.cilindro_eixo(f"{nome}_rel_most", (rx - 0.04, yc, rz), (rx - 0.045, yc, rz), 0.23, M.pintura("#f4f1ea", rug=0.5), col, lados=48))
    for k in range(12):
        a = k * math.pi / 6
        cy, cz = yc + math.sin(a) * 0.19, rz + math.cos(a) * 0.19
        _cx(f"{nome}_rel_m{k}", (rx - 0.052, cy - 0.008, cz - 0.016), (rx - 0.045, cy + 0.008, cz + 0.016), M.pintura("#2b2b2e"), col)
    for nm, ang, comp in (("h", 240, 0.5), ("m", 0, 0.75)):          # ~20h: a noite do assalto
        a = math.radians(ang)
        _s(G.cilindro_eixo(f"{nome}_rel_{nm}", (rx - 0.055, yc, rz), (rx - 0.055, yc + math.sin(a) * 0.23 * comp, rz + math.cos(a) * 0.23 * comp),
                           0.008, M.pintura("#2b2b2e"), col, lados=8))
    # ---------------------------------------------------------------- fila, cadeiras, plantas, pilares, quadros
    m_crom = M.pintura("#d5d8dc", rug=0.15, metal=0.95); m_fita = M.pintura("#1d3d5c", rug=0.6)
    fila = [(xb0 - 1.3, yb0 + 0.6 + 1.3 * j) for j in range(4)] + [(xb0 - 2.3, yb0 + 0.6 + 1.3 * j) for j in range(4)]
    for i, (x, y) in enumerate(fila):
        _cil(f"{nome}_ped{i}", (x, y, Z0), 0.16, 0.03, m_crom, col, 20)
        _cil(f"{nome}_ped{i}_h", (x, y, Z0 + 0.03), 0.025, 0.95, m_crom, col, 12)
        _cil(f"{nome}_ped{i}_t", (x, y, Z0 + 0.95), 0.04, 0.06, m_crom, col, 12)
    for i in range(3):
        for r in (0, 1):
            x = fila[r * 4][0]; y0 = fila[r * 4 + i][1]; y1 = fila[r * 4 + i + 1][1]
            _cx(f"{nome}_fita{r}{i}", (x - 0.01, y0, Z0 + 0.86), (x + 0.01, y1, Z0 + 0.93), m_fita, col)
    for i in range(4):                                             # cadeiras de espera junto à parede da direita
        x = 1.6 + i * 0.62; y = L - 0.75
        _cx(f"{nome}_esp{i}", (x - 0.25, y - 0.22, Z0 + 0.42), (x + 0.25, y + 0.25, Z0 + 0.48), M.pintura(COR["cadeira"], rug=0.6), col)
        _cx(f"{nome}_esp{i}_e", (x - 0.25, y + 0.2, Z0 + 0.48), (x + 0.25, y + 0.26, Z0 + 0.95), M.pintura(COR["cadeira"], rug=0.6), col)
    _cx(f"{nome}_esp_base", (1.3, L - 0.95, Z0), (1.4 + 4 * 0.62, L - 0.55, Z0 + 0.42), m_crom, col)
    for i, (x, y) in enumerate(((1.0, 3.5), (D - 1.0, 0.7), (D - 1.0, L - 0.7), (xb0 - 3.4, L - 0.8))):
        _cil(f"{nome}_vaso{i}", (x, y, Z0), 0.24, 0.55, M.pintura("#d9d3c7", rug=0.5), col, 24)
        f = _s(G.esfera(f"{nome}_planta{i}", (x, y, Z0 + 1.05), 0.45, M.folhagem("#3e7a3c"), col, sub=3))
        G.deformar_ruido(f, forca=0.18, escala=2.5, semente=11 + i); f.scale = (1.0, 1.0, 1.35)
    for i, y in enumerate((yc - 2.6, yc + 2.6)):
        _cx(f"{nome}_pilar{i}", (D * 0.45 - 0.22, y - 0.22, Z0), (D * 0.45 + 0.22, y + 0.22, ZT - 0.35), m_par, col)
        _cx(f"{nome}_pilar{i}_r", (D * 0.45 - 0.23, y - 0.23, Z0), (D * 0.45 + 0.23, y + 0.23, Z0 + 0.15), m_gran, col)
    for i, (y, cor) in enumerate(((L - 0.27, "#e8b84a"), (0.27, "#5aa0c8"))):
        s = 1 if i == 0 else -1
        for j in range(2):
            x0 = 2.0 + j * 3.2
            _cx(f"{nome}_quadro{i}{j}", (x0, y - 0.02 * s, Z0 + 1.6), (x0 + 1.6, y, Z0 + 2.6), M.pintura("#f7f5f0", rug=0.6), col)
            _cx(f"{nome}_quadro{i}{j}_c", (x0 + 0.15, y - 0.03 * s, Z0 + 1.75), (x0 + 1.45, y - 0.02 * s, Z0 + 2.45), M.pintura(cor, rug=0.6), col)
    # ---------------------------------------------------------------- luz do forro (painéis + luzes de área)
    for i in range(int((D - 1.0) / 2.2)):
        for j in range(int((L - 1.0) / 2.4)):
            x = 1.2 + i * 2.2; y = 1.0 + j * 2.4
            pn = _cx(f"{nome}_painel_l{i}_{j}", (x - 0.3, y - 0.3, ZT - 0.37), (x + 0.3, y + 0.3, ZT - 0.35), m_luz, col)
            pn.lightgroup = "artificial"
    for i in range(3):
        for j in range(2):
            LZ.luz_ponto(f"{nome}_luzint{i}{j}", (1.8 + i * (D - 3.0) / 2, L * (0.3 + 0.4 * j), ZT - 0.55), p.get("watts_int", 160),
                         "#f6f4ef", "artificial", raio=0.6)
    return H


PR.ESTILOS["agencia"] = agencia
PR.TEXTOS_KIT.extend(t for t in TEXTOS if t not in PR.TEXTOS_KIT)


@componente("agencia_banco")
def agencia_banco(ctx, p, rng, col):
    """Agência isolada (cenas montadas à mão): fachada no plano x = x_fachada voltada para −x, de y0 a y1."""
    PR.construir_lote("agencia", p.get("nome", "agencia"), col, rng, p["x_fachada"], p.get("lado", 1), p["y0"], p["y1"],
                      p.get("profundidade", 12.0), dict(p))
