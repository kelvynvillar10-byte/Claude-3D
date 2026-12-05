#!/usr/bin/env python3
"""EP11 — PLACAS (cenários no Blender) do "E se você voltasse 100 anos no passado no Brasil?".

Receitas (kits `cenografia/componentes/epoca_1926.py` e `interiores_1926.py`):
- CAPITAL: rua de paralelepípedo ao longo de y com trilho e fiação de bonde, calçada de pedra portuguesa, casarões
  ecléticos (porta do Dudu em y ≈ −0,95 na calçada da esquerda), lojas com toldo, café com mesas (y 5–12),
  palacete recuado na direita (y 12–36, portão em y = 24), lampiões, bonde ao fundo, automóveis.
- PRACA: praça com coreto no centro, bancos virados para o coreto, árvores, lampiões, casarões em volta e o CINEMA
  na face do fundo (y = 26).
- CIDADE: cidade pequena com rua de terra, casas térreas coloniais, casebres de pau a pique, a venda "SECOS E
  MOLHADOS" (esquerda, y 20–30) e a igreja no fim da rua (y = 100).
- CAMPO: campinho de terra com traves; FAZENDA: morros de café, terreiro e casa-sede; FABRICA: a rua da fábrica.
- Interiores: QUARTO, VENDA, CONSULTORIO, OFICINA (com a máquina do tempo), FABRICA_INT.
- Noite: as câmeras *_N usam o preset "noite" (lampiões e lamparinas acesos).
- Sprites: BONDE_SPR / AUTO_SPR (só o veículo, mesma câmera do plano) para o veículo atravessar o quadro no 2D.
Uso: placas_ep11.py [--previa] [--so=C_geral,Q_cama] [--fixar]  (--fixar grava saida/placas_chaves.json)
FORMATO=16x9: versão horizontal (1920×1080, pedido do diretor em 05/12/2026). Mesma câmera e mesma cena; a saída deita e a
lente é multiplicada por LENTE_16x9 (o sensor é ajustado na vertical: a lente igual mostraria a mesma altura e 3,2× a largura;
×LENTE_16x9 aproxima os personagens). Inclui as duas placas de hoje (HOJE_rua do EP08, HOJE_quarto do EP09) pelas receitas
gravadas no cache. Chaves em saida/placas_chaves_16x9.json."""
import copy, json, math, os, sys, time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(RAIZ))
from cenografia import construir as CO                                     # noqa: E402
from cenografia.nucleo import receita as R, cache as C                     # noqa: E402

AQUI = Path(__file__).resolve().parent
SAIDA = {"largura": 1080, "altura": 1920, "overscan": 0.25, "amostras": 64, "amostras_por_camada": {"ceu": 4, "longe": 16, "meio": 24, "perto": 24, "frente": 16}}
SAIDA_INT = {"largura": 1080, "altura": 1920, "overscan": 0.25, "amostras": 64, "amostras_por_camada": {"ceu": 2, "longe": 32, "meio": 40, "perto": 32}}
PORTA_DUDU = (-6.85, -0.95)
BANCO_PRACA = (-8.0, -2.6)         # banco virado para +x (para o coreto), no caminho entre os canteiros
TEXTOS = ["CAFÉ", "CHAPELARIA", "ALFAIATARIA", "CONFEITARIA", "ARMAZÉM", "BARBEARIA", "LIVRARIA", "TECIDOS", "SECOS E MOLHADOS", "CINEMA", "PRECISA-SE", "1926"]


def _L(est, w, **kw):
    return dict(estilo=est, largura=w, **kw)


def _rec(nome, comp, luz="manha", interior=False, camadas=None):
    return {"nome": nome, "descricao": f"EP11: {nome}", "semente": 1100 + len(nome), "saida": copy.deepcopy(SAIDA_INT if interior else SAIDA),
            "camera": {"pos": [0, -5, 1.6], "alvo": [0, 0, 1.5], "lente_mm": 22}, "luz": {"preset": luz},
            "camadas": camadas or (["ceu", "longe", "meio", "perto"] if interior else ["ceu", "longe", "meio", "perto", "frente"]),
            "ancoras": {}, "textos_permitidos": TEXTOS, "componentes": comp}


def capital(noite=False, so=None):
    comp = []; add = lambda t, c, **p: comp.append({"tipo": t, "camada": c, "params": p})
    ac = 0.5 if noite else 0.0
    if so == "bonde":
        add("bonde", "meio", x=0.0, y=33.0, comprimento=9.0, lado_fio=1)
        return _rec("ep11_bonde_spr", comp, camadas=["ceu", "meio"])
    if so == "auto":
        add("automovel_1926", "meio", nome="auto_spr", x=1.8, y=16.0, rot=0.0, cor="#1d2a22")
        return _rec("ep11_auto_spr", comp, camadas=["ceu", "meio"])
    add("rua_1926", "meio", nome="rua", y0=-16.0, y1=92.0, trilhos=True, manchas=10)
    add("linha_bonde", "meio", y0=-16.0, y1=92.0, x_poste=3.95, passo=24.0, fase=6.0)
    esq = [_L("casarao", 9.0, loja="ALFAIATARIA"), _L("casarao", 8.1, frontao=True, cor="#e8c9a0"), _L("casarao", 10.0, loja="CAFÉ"),
           _L("loja_1926", 7.0, loja="CHAPELARIA"), _L("casarao", 9.0), _L("loja_1926", 8.0, loja="CONFEITARIA"), _L("casarao", 10.0),
           _L("loja_1926", 8.0, loja="LIVRARIA"), _L("casarao", 9.0), _L("loja_1926", 8.0, loja="ARMAZÉM"), _L("casarao", 9.0), _L("casarao", 12.9)]
    dir_ = [_L("casarao", 9.0), _L("loja_1926", 8.0, loja="BARBEARIA"), _L("casarao", 9.0), _L("palacete", 24.0, recuo=7.0),
            _L("loja_1926", 8.0, loja="TECIDOS"), _L("casarao", 10.0), _L("casarao", 9.0), _L("loja_1926", 9.0, loja="CAFÉ"), _L("casarao", 9.0), _L("casarao", 13.0)]
    for lots in (esq, dir_):
        for l in lots:
            l["acesas"] = ac
    add("fachada_quadra", "meio", nome="qe", x_fachada=-6.85, lado=-1, y0=-14.0, y1=92.0, profundidade=14.0, lotes=esq)
    add("fachada_quadra", "meio", nome="qd", x_fachada=6.85, lado=1, y0=-14.0, y1=92.0, profundidade=14.0, lotes=dir_)
    add("fachada_quadra", "longe", nome="qf", y_fachada=92.0, lado=1, x0=-21.0, x1=21.0, profundidade=12.0,
        lotes=[_L("casarao", 10.0, acesas=ac), _L("casarao", 10.5, acesas=ac, frontao=True), _L("casarao", 10.5, acesas=ac), _L("casarao", 11.0, acesas=ac)])
    for (xa, xb) in ((-170.0, -21.5), (21.5, 170.0)):
        add("casario_1926", "longe", nome=f"cas{int(xa)}", x0=xa, x1=xb, y0=-170.0, y1=260.0, p_sobrado=0.45)
    add("casario_1926", "longe", nome="cas_fundo", x0=-21.0, x1=21.0, y0=105.0, y1=260.0, p_sobrado=0.45)
    add("casario_1926", "longe", nome="cas_tras", x0=-21.0, x1=21.0, y0=-170.0, y1=-17.0, p_sobrado=0.45)
    for y in (-9.0, 15.5, 27.5, 40.0, 51.0, 63.5, 75.5, 87.0):
        add("lampiao", "meio" if y < 50 else "longe", x=-4.2, y=y, forca=6.0)
    add("mesas_cafe", "meio", lista=[[-5.55, 5.3], [-5.55, 7.7], [-5.55, 10.1], [-5.55, 12.4]])
    add("bonde", "longe", nome="bonde_fundo", x=0.0, y=62.0, comprimento=9.0, lado_fio=1)
    add("automovel_1926", "meio", nome="auto_palacete", x=2.75, y=19.5, rot=0.0, cor="#16181c")
    add("automovel_1926", "longe", nome="auto_fundo", x=-2.75, y=74.0, rot=180.0, cor="#4a1e1e")
    return _rec("ep11_capital_noite" if noite else "ep11_capital", comp, "noite" if noite else "manha")


def praca(noite=False):
    comp = []; add = lambda t, c, **p: comp.append({"tipo": t, "camada": c, "params": p})
    ac = 0.5 if noite else 0.0
    add("piso_praca", "meio", x0=-18.0, x1=18.0, y0=-18.0, y1=18.0, rua=8.0)
    add("coreto", "meio", x=0.0, y=0.0, raio=3.2)
    add("chafariz", "meio", x=0.0, y=-11.0)
    for k, a in enumerate((30, 60, 120, 150, 210, 240, 300, 330)):
        r = 12.5; add("arvore", "meio" if a > 180 else "longe", nome=f"arv{k}", x=r * math.cos(math.radians(a)), y=r * math.sin(math.radians(a)), z=0.23,
                      especie="palmeira" if k % 4 == 0 else "frondosa", escala=1.1)
    for k, (x, y, rz) in enumerate(((-8.0, -2.6, 180), (-8.0, 2.6, 180), (8.0, -2.6, 0), (8.0, 2.6, 0), (-2.6, -8.0, 270), (2.6, -8.0, 270))):
        add("mobiliario", "meio", tipo="banco", nome=f"banco{k}", x=x, y=y, z=0.15, rot_graus=rz)
    for k, a in enumerate((22, 68, 112, 158, 202, 248, 292, 338)):
        add("lampiao", "meio", x=9.8 * math.cos(math.radians(a)), y=9.8 * math.sin(math.radians(a)), forca=6.0)
    lt = lambda: [_L("casarao", 10.0, acesas=ac), _L("casarao", 9.0, acesas=ac, frontao=True), _L("loja_1926", 9.0, acesas=ac), _L("casarao", 9.5, acesas=ac), _L("casarao", 14.5, acesas=ac)]
    add("fachada_quadra", "longe", nome="pq_n", y_fachada=26.0, lado=1, x0=-26.0, x1=26.0, profundidade=14.0,
        lotes=[_L("casarao", 10.0, acesas=ac), _L("casarao", 9.0, acesas=ac), _L("cinema_1926", 14.0), _L("casarao", 9.0, acesas=ac), _L("casarao", 10.0, acesas=ac)])
    add("fachada_quadra", "longe", nome="pq_s", y_fachada=-26.0, lado=-1, x0=-26.0, x1=26.0, profundidade=14.0, lotes=lt())
    add("fachada_quadra", "longe", nome="pq_o", x_fachada=-26.0, lado=-1, y0=-26.0, y1=26.0, profundidade=14.0, lotes=lt())
    add("fachada_quadra", "longe", nome="pq_l", x_fachada=26.0, lado=1, y0=-26.0, y1=26.0, profundidade=14.0, lotes=lt())
    for (xa, xb, ya, yb) in ((-170, -41, -170, 200), (41, 170, -170, 200), (-41, 41, 41, 200), (-41, 41, -170, -41)):
        add("casario_1926", "longe", nome=f"pcas{xa}_{ya}", x0=xa, x1=xb, y0=ya, y1=yb, p_sobrado=0.45)
    return _rec("ep11_praca_noite" if noite else "ep11_praca", comp, "noite" if noite else "tarde_dourada")


def cidade(noite=False):
    comp = []; add = lambda t, c, **p: comp.append({"tipo": t, "camada": c, "params": p})
    ac = 0.45 if noite else 0.0
    add("terra_batida", "meio", nome="rua_terra", area=[-60.0, -30.0, 60.0, 115.0], nx=90, ny=110, x_sulco=0.0, tufos=140, livre=4.5)
    cc = lambda w, **k: _L("casa_colonial", w, acesas=ac, **k)
    esq = [_L("casebre", 8.0), cc(7.5), cc(9.0), cc(8.0), _L("venda_1926", 10.0), cc(8.5), cc(7.0), cc(9.0), cc(8.0), cc(9.5), cc(8.0), cc(9.5)]
    dir_ = [cc(9.0), cc(8.0), cc(7.5), cc(9.0), cc(8.5), _L("casebre", 8.0), cc(9.0), cc(8.0), cc(9.0), cc(8.5), cc(10.5)]
    add("fachada_quadra", "meio", nome="ce", x_fachada=-6.0, lado=-1, y0=-12.0, y1=95.0, profundidade=9.0, lotes=esq)
    add("fachada_quadra", "meio", nome="cd", x_fachada=6.0, lado=1, y0=-12.0, y1=95.0, profundidade=9.0, lotes=dir_)
    add("igreja_colonial", "longe", x=0.0, y=101.0, cor="#3e6b8a")
    add("casario_1926", "longe", nome="cc_e", x0=-150.0, x1=-17.0, y0=-60.0, y1=200.0, p_sobrado=0.04, terra=True, quadra=30.0)
    add("casario_1926", "longe", nome="cc_d", x0=17.0, x1=150.0, y0=-60.0, y1=200.0, p_sobrado=0.04, terra=True, quadra=30.0)
    for k, (x, y, e) in enumerate(((-16.5, 4.0, "frondosa"), (16.0, 22.0, "palmeira"), (-17.0, 46.0, "palmeira"), (17.5, 63.0, "frondosa"), (-9.0, 108.0, "palmeira"), (10.0, 110.0, "frondosa"))):
        add("arvore", "longe", nome=f"carv{k}", x=x, y=y, z=0.0, especie=e, escala=1.2)
    if noite:
        for k, y in enumerate((8.0, 40.0, 72.0)):
            add("lampiao", "meio", x=-4.6, y=y, forca=3.0, z=0.0)
    return _rec("ep11_cidade_noite" if noite else "ep11_cidade", comp, "noite" if noite else "meio_dia")


def campo():
    comp = []; add = lambda t, c, **p: comp.append({"tipo": t, "camada": c, "params": p})
    add("terra_batida", "meio", nome="campo_terra", area=[-60.0, -40.0, 60.0, 90.0], nx=80, ny=80, x_sulco=99.0, tufos=180, livre=12.0, cor="#a07a52")
    add("traves", "meio", x=0.0, y0=0.0, y1=32.0)
    add("fachada_quadra", "longe", nome="cpq", y_fachada=48.0, lado=1, x0=-34.0, x1=34.0, profundidade=9.0,
        lotes=[_L("casa_colonial", w) for w in (8.0, 9.0, 7.5, 8.5, 9.0, 8.0, 9.0, 9.0)])
    add("igreja_colonial", "longe", x=-22.0, y=62.0, cor="#7a3a2a")
    for k, (x, y, e) in enumerate(((-14.0, 40.0, "palmeira"), (16.0, 41.0, "frondosa"), (22.0, 12.0, "frondosa"), (-20.0, 20.0, "palmeira"), (25.0, -10.0, "palmeira"))):
        add("arvore", "longe", nome=f"campo_arv{k}", x=x, y=y, z=0.0, especie=e, escala=1.25)
    add("casario_1926", "longe", nome="campo_cas", x0=-120.0, x1=120.0, y0=60.0, y1=220.0, p_sobrado=0.03, terra=True, quadra=30.0)
    return _rec("ep11_campo", comp, "tarde_dourada")


def fazenda():
    comp = []; add = lambda t, c, **p: comp.append({"tipo": t, "camada": c, "params": p})
    add("cafezal", "meio", area=[-140.0, -20.0, 140.0, 240.0], morros=[[-45, 85, 18, 42], [50, 110, 22, 46], [0, 170, 30, 60], [-90, 40, 14, 40]],
        plano=[16.0, 20.0, 20.0], passo=2.4, espaco=1.15, livres=[[-4.0, -20.0, 38.0, 42.0], [-3.0, -20.0, 3.0, 240.0]])
    add("fachada_quadra", "meio", nome="sede", x_fachada=14.0, lado=1, y0=12.0, y1=30.0, profundidade=9.0,
        lotes=[_L("casa_colonial", 18.0, altura=4.3, cor="#f2ece0")])
    for k, (x, y, e) in enumerate(((10.0, 33.0, "palmeira"), (11.5, 9.0, "palmeira"), (30.0, 36.0, "frondosa"), (2.0, 38.0, "frondosa"))):
        add("arvore", "meio", nome=f"faz_arv{k}", x=x, y=y, z=0.0, especie=e, escala=1.3)
    return _rec("ep11_fazenda", comp, "meio_dia")


def fabrica_ext():
    comp = []; add = lambda t, c, **p: comp.append({"tipo": t, "camada": c, "params": p})
    add("rua_1926", "meio", nome="rua_fab", y0=-14.0, y1=70.0, trilhos=False, calcada="lajota", manchas=12)
    add("fachada_quadra", "meio", nome="fab_e", x_fachada=-6.85, lado=-1, y0=-10.0, y1=70.0, profundidade=24.0,
        lotes=[_L("casarao", 9.0), _L("fabrica_1926", 36.0), _L("casarao", 9.0), _L("casarao", 9.0), _L("casarao", 17.0)])
    add("fachada_quadra", "meio", nome="fab_d", x_fachada=6.85, lado=1, y0=-10.0, y1=70.0, profundidade=9.0,
        lotes=[_L("casa_colonial", w) for w in (8.0, 7.0, 7.5, 8.0, 7.0, 7.5, 8.0, 7.0, 7.5, 12.5)])
    add("casario_1926", "longe", nome="fab_cas_e", x0=-170.0, x1=-31.5, y0=-120.0, y1=220.0, p_sobrado=0.3)
    add("casario_1926", "longe", nome="fab_cas_d", x0=16.5, x1=170.0, y0=-120.0, y1=220.0, p_sobrado=0.2)
    add("casario_1926", "longe", nome="fab_cas_f", x0=-31.0, x1=16.0, y0=76.0, y1=220.0, p_sobrado=0.3)
    for y in (-4.0, 12.0, 28.0, 44.0, 60.0):
        add("lampiao", "meio", x=4.2, y=y, forca=6.0)
    return _rec("ep11_fabrica", comp, "manha")


# ------------------------------------------------------------------ interiores
def quarto(noite=False):
    comp = [{"tipo": "camera_macro", "camada": "meio", "params": {"clip_inicio_m": 0.02}}]
    add = lambda t, c, **p: comp.append({"tipo": t, "camada": c, "params": p})
    add("comodo_1926", "longe", nome="qto", x0=-1.9, x1=1.9, y0=-2.1, y1=2.1, h=3.0, piso="tabua", cor="#efe9dc", barra="#6f8a9a", altura_barra=0.85, luz_teto=25.0 if noite else 90.0, grupo_teto="artificial" if noite else "ceu", cor_teto="#ffb070" if noite else "#fff1dc",
        aberturas=[{"parede": "y0", "a0": -1.3, "a1": -0.3, "z0": 0.95, "z1": 2.15, "tipo": "janela", "luz": 60.0 if noite else 220.0,
                    "cor_luz": "#7f95c8" if noite else "#e6eeff"}])
    add("cama_ferro", "meio", x0=0.75, x1=1.75, y0=-0.7, y1=1.3)
    add("criado_1926", "meio", x=1.25, y=1.72, watts=14.0)
    add("lavatorio", "meio", x=-1.6, y=1.2, rot=90.0)
    add("bau", "meio", x0=-1.86, y0=-1.6, x1=-1.36, y1=-0.7)
    add("folhinha", "longe", x=-0.4, y_parede=2.1, z=1.65)
    add("cadeira_1926", "meio", x=-0.55, y=1.78, rot=0.0)
    add("cabide_chapeu", "longe", x=0.35, y_parede=2.1, z=1.85)
    return _rec("ep11_quarto_noite" if noite else "ep11_quarto", comp, "noite" if noite else "manha", interior=True)


def venda():
    comp = [{"tipo": "camera_macro", "camada": "meio", "params": {"clip_inicio_m": 0.02}}]
    add = lambda t, c, **p: comp.append({"tipo": t, "camada": c, "params": p})
    add("comodo_1926", "longe", nome="vda", x0=-3.0, x1=3.0, y0=-2.6, y1=3.0, h=3.4, piso="tijolo", cor="#ece2c8", barra="#7a3a2a", altura_barra=1.0, luz_teto=120.0,
        aberturas=[{"parede": "y0", "a0": -2.4, "a1": -1.1, "z0": 0.0, "z1": 2.6, "tipo": "porta", "luz": 260.0},
                   {"parede": "y0", "a0": 1.1, "a1": 2.4, "z0": 0.0, "z1": 2.6, "tipo": "porta", "luz": 260.0}])
    add("balcao", "meio", x0=-2.3, x1=2.3, y=0.9, prof=0.6, altura=1.0)
    add("prateleiras", "longe", x0=-2.7, x1=2.7, y_parede=3.0, z0=0.45, z1=2.55, niveis=5)
    add("sacos_graos", "meio", lista=[[-2.3, 0.42, "arroz"], [-1.7, 0.42, "feijao"], [-1.1, 0.42, "farinha"], [-0.5, 0.42, "milho"]])
    add("balanca", "meio", x=0.9, y=1.15, z=1.0)
    add("carne_seca", "longe", x0=1.0, x1=2.6, y=2.35, z=3.15)
    add("barril", "meio", x=2.55, y=0.25, conteudo="sal")
    add("barril", "meio", x=-2.6, y=-1.9, conteudo="feijao")
    add("lampiao_teto", "meio", x=0.0, y=0.4, z=2.55, z_teto=3.4, watts=30.0)
    return _rec("ep11_venda", comp, "manha", interior=True)


def consultorio():
    comp = [{"tipo": "camera_macro", "camada": "meio", "params": {"clip_inicio_m": 0.02}}]
    add = lambda t, c, **p: comp.append({"tipo": t, "camada": c, "params": p})
    add("comodo_1926", "longe", nome="cons", x0=-2.2, x1=2.2, y0=-2.0, y1=2.0, h=3.2, piso="ladrilho", cor="#e6ece4", barra="#5a7a6a", altura_barra=1.1, luz_teto=110.0,
        aberturas=[{"parede": "x0", "a0": -0.9, "a1": 0.4, "z0": 1.0, "z1": 2.3, "tipo": "janela", "luz": 240.0}])
    add("armario_vidros", "longe", x0=-0.5, x1=1.15, y_parede=2.0, altura=2.1)
    add("maca", "meio", x0=1.35, x1=2.05, y0=-0.7, y1=1.25)
    add("diploma", "longe", x=1.7, y_parede=2.0, z=1.85)
    add("mesa_1926", "meio", x=-1.3, y=-0.9, w=1.1, d=0.7, toalha="#2f4f5a")
    add("cadeira_1926", "meio", x=-1.3, y=-1.5, rot=180.0, nome="cad_med")
    return _rec("ep11_consultorio", comp, "manha", interior=True)


def oficina():
    comp = [{"tipo": "camera_macro", "camada": "meio", "params": {"clip_inicio_m": 0.02}}]
    add = lambda t, c, **p: comp.append({"tipo": t, "camada": c, "params": p})
    add("comodo_1926", "longe", nome="ofi", x0=-2.8, x1=3.4, y0=-2.3, y1=2.6, h=3.3, piso="tabua", cor="#d9cfb8", sujeira=0.7, barra="#4a3a2a", altura_barra=0.9, luz_teto=35.0, grupo_teto="artificial", cor_teto="#ffb070",
        aberturas=[{"parede": "x0", "a0": -1.4, "a1": -0.5, "z0": 1.1, "z1": 2.1, "tipo": "janela", "luz": 25.0, "cor_luz": "#7f95c8", "abre": 60.0}])
    add("bancada", "meio", x0=-2.6, x1=-0.7, y_parede=2.6, watts=45.0)
    add("relogio_pendulo", "longe", x=-0.25, y_parede=2.6)
    for k, (x, z, r) in enumerate(((-2.3, 1.95, 0.14), (-1.75, 2.35, 0.17), (-1.15, 1.9, 0.2), (-1.85, 1.55, 0.11), (-0.95, 2.5, 0.12), (-2.45, 2.55, 0.12),
                                   (0.45, 2.3, 0.16), (0.95, 2.6, 0.12), (1.4, 2.25, 0.14))):
        add("relogio_parede", "longe", x=x, y_parede=2.6, z=z, raio=r)
    add("maquina_tempo", "meio", x=0.9, y=0.7, raio=1.05, watts=150.0)
    add("lampiao_teto", "meio", x=-1.6, y=1.2, z=2.45, z_teto=3.3, watts=60.0, forca=1.0)
    return _rec("ep11_oficina", comp, "noite", interior=True)


def fabrica_int():
    comp = [{"tipo": "camera_macro", "camada": "meio", "params": {"clip_inicio_m": 0.02}}]
    add = lambda t, c, **p: comp.append({"tipo": t, "camada": c, "params": p})
    ab = []
    for k in range(6):
        y = 1.0 + k * 5.0
        ab += [{"parede": "x0", "a0": y, "a1": y + 2.2, "z0": 2.4, "z1": 5.6, "tipo": "vao", "luz": 380.0},
               {"parede": "x1", "a0": y, "a1": y + 2.2, "z0": 2.4, "z1": 5.6, "tipo": "vao", "luz": 260.0}]
    add("comodo_1926", "longe", nome="fab", x0=-7.0, x1=7.0, y0=-3.0, y1=33.0, h=7.5, piso="cimento", parede="tijolo", cor="#9a4a32", forro=False, aberturas=ab)
    add("maquinas_fabrica", "meio", y0=1.5, y1=28.0, passo=2.6, fileiras=[-4.4, -1.4, 3.4, 6.0], z_eixo=4.4)
    return _rec("ep11_fabrica_int", comp, "manha", interior=True)


REC = {"capital": capital, "praca": praca, "cidade": cidade, "campo": campo, "fazenda": fazenda, "fabrica": fabrica_ext,
       "quarto": quarto, "venda": venda, "consultorio": consultorio, "oficina": oficina, "fabrica_int": fabrica_int}
X, Y = PORTA_DUDU
BX, BY = BANCO_PRACA
CAMS = {   # nome: (receita, opções, câmera)
    "C_porta": ("capital", {}, {"pos": [-2.2, -6.2, 1.5], "alvo": [-6.85, -0.6, 1.7], "lente_mm": 22}),
    "C_geral": ("capital", {}, {"pos": [2.4, -12.0, 2.0], "alvo": [-0.6, 20.0, 2.6], "lente_mm": 20}),
    "C_calcada": ("capital", {}, {"pos": [-0.6, 16.0, 1.45], "alvo": [-5.4, 16.6, 1.55], "lente_mm": 22}),
    "C_bonde": ("capital", {}, {"pos": [5.6, 23.5, 1.5], "alvo": [-0.8, 34.0, 2.3], "lente_mm": 24}),
    "C_cafe": ("capital", {}, {"pos": [-2.6, 5.4, 1.35], "alvo": [-6.0, 9.4, 1.15], "lente_mm": 22}),
    "C_alto": ("capital", {}, {"pos": [6.5, -24.0, 15.0], "alvo": [-1.0, 26.0, 0.0], "lente_mm": 20}),
    "C_palacete": ("capital", {}, {"pos": [0.6, 15.5, 1.6], "alvo": [8.5, 24.0, 2.8], "lente_mm": 20}),
    "C_noite": ("capital", {"noite": True}, {"pos": [-1.4, -8.0, 1.6], "alvo": [-3.2, 20.0, 2.4], "lente_mm": 22}),
    "BONDE_SPR": ("capital", {"so": "bonde"}, {"pos": [5.6, 23.5, 1.5], "alvo": [-0.8, 34.0, 2.3], "lente_mm": 24}),
    "AUTO_SPR": ("capital", {"so": "auto"}, {"pos": [2.4, -12.0, 2.0], "alvo": [-0.6, 20.0, 2.6], "lente_mm": 20}),
    "C_praca": ("praca", {}, {"pos": [-2.6, -16.5, 1.8], "alvo": [0.0, 0.0, 2.4], "lente_mm": 20}),
    "C_banco": ("praca", {}, {"pos": [BX + 0.25, BY - 3.4, 1.25], "alvo": [BX - 0.1, BY, 0.85], "lente_mm": 24}),
    "C_cinema": ("praca", {}, {"pos": [3.0, 13.0, 1.6], "alvo": [0.0, 26.0, 4.2], "lente_mm": 20}),
    "C_cinema_n": ("praca", {"noite": True}, {"pos": [3.0, 13.0, 1.6], "alvo": [0.0, 26.0, 4.2], "lente_mm": 20}),
    "P_geral": ("cidade", {}, {"pos": [1.5, -18.0, 3.4], "alvo": [0.0, 40.0, 3.2], "lente_mm": 22}),
    "P_rua": ("cidade", {}, {"pos": [4.6, 12.0, 1.5], "alvo": [-3.0, 13.2, 1.5], "lente_mm": 24}),
    "P_baixo": ("cidade", {}, {"pos": [1.0, 2.0, 0.45], "alvo": [-1.0, 14.0, 0.7], "lente_mm": 20}),
    "P_alto": ("cidade", {}, {"pos": [14.0, -12.0, 22.0], "alvo": [0.0, 32.0, 0.0], "lente_mm": 22}),
    "P_casebre": ("cidade", {}, {"pos": [1.6, -15.0, 1.6], "alvo": [-6.0, -8.0, 1.6], "lente_mm": 22}),
    "P_venda": ("cidade", {}, {"pos": [2.6, 17.0, 1.6], "alvo": [-6.0, 25.0, 2.3], "lente_mm": 22}),
    "P_noite": ("cidade", {"noite": True}, {"pos": [2.0, 0.0, 1.7], "alvo": [-1.0, 40.0, 2.6], "lente_mm": 22}),
    "P_campo": ("campo", {}, {"pos": [8.0, 20.0, 1.6], "alvo": [0.0, 31.0, 1.2], "lente_mm": 20}),
    "F_geral": ("fazenda", {}, {"pos": [-8.0, -8.0, 8.0], "alvo": [4.0, 60.0, 6.0], "lente_mm": 22}),
    "F_perto": ("fazenda", {}, {"pos": [-1.5, 19.0, 1.35], "alvo": [-9.0, 23.5, 1.1], "lente_mm": 22}),
    "I_ext": ("fabrica", {}, {"pos": [2.5, 4.0, 1.6], "alvo": [-6.85, 18.0, 7.0], "lente_mm": 20}),
    "Q_cama": ("quarto", {}, {"pos": [-1.2, 0.3, 1.15], "alvo": [1.25, 0.3, 0.62], "lente_mm": 22}),
    "Q_geral": ("quarto", {}, {"pos": [1.5, -1.8, 1.7], "alvo": [-1.2, 1.0, 1.0], "lente_mm": 18}),
    "Q_janela": ("quarto", {}, {"pos": [0.9, 0.6, 1.5], "alvo": [-0.8, -2.1, 1.5], "lente_mm": 20}),
    "Q_parede": ("quarto", {}, {"pos": [0.35, -1.8, 1.2], "alvo": [0.4, 1.5, 1.0], "lente_mm": 22}),
    "Q_criado": ("quarto", {}, {"pos": [0.35, 1.62, 1.1], "alvo": [1.25, 1.75, 0.74], "lente_mm": 24}),
    "Q_cama_n": ("quarto", {"noite": True}, {"pos": [-1.2, 0.3, 1.15], "alvo": [1.25, 0.3, 0.62], "lente_mm": 22}),
    "Q_janela_n": ("quarto", {"noite": True}, {"pos": [0.9, 0.6, 1.5], "alvo": [-0.8, -2.1, 1.5], "lente_mm": 20}),
    "Q_parede_n": ("quarto", {"noite": True}, {"pos": [0.35, -1.8, 1.2], "alvo": [0.4, 1.5, 1.0], "lente_mm": 22}),
    "V_balcao": ("venda", {}, {"pos": [0.6, -2.3, 1.6], "alvo": [0.3, 1.8, 1.3], "lente_mm": 22}),
    "V_sacos": ("venda", {}, {"pos": [-1.4, -1.2, 1.75], "alvo": [-1.4, 0.42, 0.5], "lente_mm": 22}),
    "V_geral": ("venda", {}, {"pos": [-2.4, -2.3, 1.7], "alvo": [1.8, 2.2, 1.9], "lente_mm": 20}),
    "K_consult": ("consultorio", {}, {"pos": [0.95, -1.85, 1.45], "alvo": [1.4, 1.5, 1.0], "lente_mm": 22}),
    "K_armario": ("consultorio", {}, {"pos": [0.35, -0.4, 1.6], "alvo": [0.35, 2.0, 1.45], "lente_mm": 24}),
    "O_oficina": ("oficina", {}, {"pos": [-0.4, -2.1, 1.6], "alvo": [-1.0, 2.6, 1.6], "lente_mm": 20}),
    "O_maquina": ("oficina", {}, {"pos": [-1.6, -2.1, 1.5], "alvo": [1.0, 0.7, 1.6], "lente_mm": 20}),
    "I_int": ("fabrica_int", {}, {"pos": [1.0, -2.0, 1.7], "alvo": [0.6, 20.0, 1.5], "lente_mm": 20}),
}


FORMATO = os.environ.get("FORMATO", "9x16")
H16 = FORMATO == "16x9"
LENTE_16x9 = float(os.environ.get("LENTE_16x9", "1.4"))
MODERNAS = {"HOJE_rua": "2158dfb98c90f32ef958c64a2216784076ab07abbe68214d3c955b4513da9e43",
            "HOJE_quarto": "595e9a68332eba1457281a5b2e82fe7424874ca1428839ab069e5fe9161ce536"}


def deitar(r):
    """Receita vertical → horizontal (mesma câmera; saída 1920×1080; lente ×LENTE_16x9)."""
    s = r["saida"]; s["largura"], s["altura"] = s["altura"], s["largura"]
    r["camera"]["lente_mm"] = round(r["camera"].get("lente_mm", 35.0) * LENTE_16x9, 3)
    return r


def specs(previa=False):
    S = {}
    for nome, (rec, op, cam) in CAMS.items():
        r = REC[rec](**op); r["camera"] = copy.deepcopy(cam); r["nome"] = f"ep11_{nome.lower()}"
        S[nome] = dict(receita=r)
    if H16:
        for nome, k in MODERNAS.items():
            S[nome] = dict(receita=json.loads((C.pasta(k) / "manifest.json").read_text())["receita"])
        for sp in S.values():
            deitar(sp["receita"])
    if previa:
        for sp in S.values():
            r = sp["receita"]; w, h = (480, 270) if H16 else (270, 480)
            r["saida"].update(largura=w, altura=h, amostras=8, amostras_por_camada={k: 2 for k in r["saida"].get("amostras_por_camada", {"ceu": 1})})
    return S


def pasta(nome, S):
    return C.pasta(R.chave(S[nome]["receita"]))


if __name__ == "__main__":
    previa = "--previa" in sys.argv
    so = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--so=")), None)
    S = specs(previa); chaves = {}
    for nome, sp in S.items():
        if so and nome not in so:
            continue
        t = time.time(); k, m, hit = CO.construir(sp["receita"])
        qa = m.get("qa_cena", {}); chaves[nome] = k
        print(nome, k[:12], "cache" if hit else f"{time.time() - t:.0f} s", "flutuando:", qa.get("nada_flutuando", {}).get("flutuando"),
              "textos:", qa.get("textos"), C.pasta(k), flush=True)
    if "--fixar" in sys.argv and not previa:
        arq = AQUI.parent / "saida" / ("placas_chaves_16x9.json" if H16 else "placas_chaves.json"); arq.parent.mkdir(parents=True, exist_ok=True)
        antigo = json.loads(arq.read_text()) if arq.exists() else {}
        antigo.update(chaves); arq.write_text(json.dumps(antigo, indent=1, ensure_ascii=False))
        print("chaves fixadas:", arq)
    print("FIM", flush=True)
