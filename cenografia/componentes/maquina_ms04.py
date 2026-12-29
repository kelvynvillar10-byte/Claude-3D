"""Cenografia — A MÁQUINA DEBAIXO DA CIDADE (minissérie "E se Matheus pudesse ver o futuro…", EP4, 14/12/2026).

Desenho nosso (nenhuma máquina de filme, jogo ou desenho de outro criador): uma câmara subterrânea de concreto, parte de um
túnel antigo abandonado (arcos, tijolo aparente nos pés das paredes, infiltração), com uma máquina vertical no centro:
- base circular de aço escuro com degraus e faixas de advertência;
- NÚCLEO: um cilindro de vidro com uma coluna de luz dentro (grupo de luz "efeito": o compositor faz ciano, vermelho ou
  apagado sem renderizar de novo) e uma gaiola de barras verticais;
- três ANÉIS inclinados em volta do núcleo (o movimento deles é desenhado no 2D, por cima da placa);
- cabos grossos subindo do topo da máquina para o teto (é por eles que a energia sobe para a cidade) e tubulação nas paredes;
- um CONSOLE inclinado de frente para a máquina, com telas (grupo "artificial") e um pedestal para a alavanca (a alavanca e o
  volante são desenhados no 2D, porque se mexem);
- passarela de grade metálica com guarda-corpo, escada em caracol que desce de um alçapão no teto (luz do dia entrando);
- luminárias de trabalho (sódio, quentes) e um giroflex de emergência (grupo "efeito").
Convenção: piso em z = 0; a câmara vai de x = −11 a 11, y = 0 a 32, teto em z = 14. A máquina fica em (0, 19).
Nenhum texto (só faixas de advertência).
"""
import math
import bpy
from cenografia.nucleo.registro import componente
from cenografia.nucleo import geometria as G, materiais as M, luz as LZ

TEXTOS = []
MX, MY = 0.0, 19.0          # centro da máquina
X0, X1, Y0, Y1, ZT = -11.0, 11.0, 0.0, 32.0, 14.0


def _s(o):
    o["suspenso"] = True
    return o


def _toro(nome, centro, R, r, rot, mat, col):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=64, minor_segments=12, location=centro)
    o = bpy.context.active_object; o.name = nome; o.data.materials.append(mat); o.rotation_euler = rot
    for cc in o.users_collection:
        cc.objects.unlink(o)
    col.objects.link(o)
    for f in o.data.polygons:
        f.use_smooth = True
    return _s(o)


def _listras(cor_a="#e0b23a", cor_b="#1d1e22"):
    return M.listrado(cor_a, cor_b, largura_m=0.18, desgaste=0.55)


@componente("camara_maquina")
def camara_maquina(ctx, p, rng, col):
    conc = M.concreto_aparente("#6f6c66", tabua_m=0.22, desgaste=0.85)
    conc_escuro = M.concreto_aparente("#4d4b47", tabua_m=0.3, desgaste=0.9)
    piso = M.concreto("#4a4845", placa_m=(2.0, 2.0), desgaste=0.85, sujeira=0.8, umidade=0.35, detalhe=0.8)
    tij = M.tijolo("#7a3f2c", desgaste=0.7, sujeira=0.7)
    aco = M.pintura("#2b2f36", rug=0.42, metal=0.8, desgaste=0.45)
    aco_claro = M.pintura("#596270", rug=0.35, metal=0.85, desgaste=0.35)
    ferrugem = M.metal_ferrugem("#3d4a52", ferrugem=0.55)
    tubo = M.pintura("#7a6a3a", rug=0.5, metal=0.5, desgaste=0.6)
    tubo2 = M.pintura("#3c5a62", rug=0.5, metal=0.5, desgaste=0.6)
    borr = M.borracha("#141416")
    # ------------------------------------------------------------ casca: piso, paredes, teto em arcos
    G.caixa("cam_piso", (X0, Y0, -0.3), (X1, Y1, 0.0), piso, col)
    G.caixa("cam_par_e", (X0 - 0.6, Y0, 0.0), (X0, Y1, ZT), conc, col)
    G.caixa("cam_par_d", (X1, Y0, 0.0), (X1 + 0.6, Y1, ZT), conc, col)
    G.caixa("cam_fundo", (X0, Y1, 0.0), (X1, Y1 + 0.6, ZT), conc, col)
    G.caixa("cam_frente", (X0, Y0 - 0.6, 0.0), (X1, Y0, ZT), conc, col)
    _s(G.caixa("cam_teto", (X0 - 0.6, Y0 - 0.6, ZT), (X1 + 0.6, Y1 + 0.6, ZT + 0.8), conc_escuro, col))
    for i, y in enumerate([2.0 + 4.0 * k for k in range(8)]):       # costelas do teto (arcos do túnel antigo) e pilares
        _s(G.caixa(f"cam_viga{i}", (X0, y - 0.35, ZT - 0.9), (X1, y + 0.35, ZT), conc_escuro, col))
        for x in (X0, X1 - 0.7):
            G.caixa(f"cam_pilar{i}_{x:.0f}", (x, y - 0.4, 0.0), (x + 0.7, y + 0.4, ZT), conc_escuro, col)
    for i, (x0, x1) in enumerate(((X0, X0 + 0.25), (X1 - 0.25, X1))):  # tijolo aparente onde o reboco caiu (pé das paredes)
        for k in range(6):
            y = rng.uniform(2, Y1 - 4); h = rng.uniform(1.2, 3.2); w = rng.uniform(1.5, 3.5)
            G.caixa(f"cam_tij{i}_{k}", (x0 - 0.02 if i == 1 else x0, y, 0.0), (x1 + 0.02 if i == 0 else x1, y + w, h), tij, col)
    # ------------------------------------------------------------ tubulação das paredes
    for i, (z, m, r) in enumerate(((2.4, tubo, 0.22), (3.1, tubo2, 0.16), (9.5, tubo, 0.3), (10.4, tubo2, 0.2))):
        for x in (X0 + 0.45, X1 - 0.45):
            _s(G.cilindro_eixo(f"cam_tubo{i}_{x:.0f}", (x, Y0, z), (x, Y1, z), r, m, col))
            for k in range(8):
                y = 1.0 + k * 4.0
                _s(G.cilindro_eixo(f"cam_brac{i}_{x:.0f}_{k}", (x - 0.25 if x < 0 else x + 0.25, y, z), (x, y, z), 0.05, aco, col, 8))
    # ------------------------------------------------------------ a máquina
    base = G.cilindro("maq_base", (MX, MY, 0.0), 4.2, 0.6, aco, col, lados=48)
    G.cilindro("maq_base2", (MX, MY, 0.6), 3.4, 0.6, aco_claro, col, lados=48)
    G.cilindro("maq_degrau", (MX, MY, 0.0), 4.6, 0.25, _listras(), col, lados=48)
    _s(G.cilindro("maq_cinta", (MX, MY, 1.2), 2.0, 0.9, aco, col, lados=40))
    # o núcleo fica à mostra dentro da gaiola (o vidro opaco do material de janela escondia a luz); não faz sombra,
    # para as luzes de dentro dele iluminarem a câmara
    nucleo = _s(G.cilindro("maq_nucleo", (MX, MY, 2.1), 0.62, 9.0, M.emissor("#bff6ff", 9.0), col, lados=24))
    nucleo.lightgroup = "efeito"; nucleo.visible_shadow = False
    for z in (2.1, 10.95):                                           # bocais de aço que seguram o núcleo
        _s(G.cilindro(f"maq_bocal{z:.0f}", (MX, MY, z), 0.95, 0.15, aco_claro, col, lados=32))
    for k in range(10):                                              # gaiola
        a = k / 10 * math.tau
        _s(G.cilindro_eixo(f"maq_barra{k}", (MX + 1.45 * math.cos(a), MY + 1.45 * math.sin(a), 2.1),
                           (MX + 1.45 * math.cos(a), MY + 1.45 * math.sin(a), 11.1), 0.07, aco_claro, col, 8))
    for z in (2.1, 4.5, 6.9, 9.3, 11.1):
        _toro(f"maq_aro{z}", (MX, MY, z), 1.45, 0.09, (0, 0, 0), aco, col)
    _s(G.cilindro("maq_tampa", (MX, MY, 11.1), 2.2, 0.7, aco, col, lados=40))
    _s(G.cilindro("maq_topo", (MX, MY, 11.8), 1.4, 0.9, ferrugem, col, lados=32, raio_topo=0.9))
    # anéis inclinados
    for k, (R, z, rx, ry) in enumerate(((2.9, 4.2, 18, -8), (3.5, 6.8, -12, 14), (2.6, 9.4, 8, 20))):
        _toro(f"maq_anel{k}", (MX, MY, z), R, 0.16, (math.radians(rx), math.radians(ry), 0), aco_claro, col)
        for j in range(6):                                           # luzes nos anéis
            a = j / 6 * math.tau
            pt = (MX + R * math.cos(a), MY + R * math.sin(a), z)
            lz = _s(G.esfera(f"maq_anel{k}_luz{j}", pt, 0.11, M.emissor("#9ff0ff", 6.0), col, sub=2)); lz.lightgroup = "efeito"
    # cabos grossos do topo para o teto (a energia sobe para a cidade)
    for k in range(7):
        a = k / 7 * math.tau + 0.3
        p0 = (MX + 1.1 * math.cos(a), MY + 1.1 * math.sin(a), 12.4)
        p1 = (MX + rng.uniform(3, 7) * math.cos(a), MY + rng.uniform(3, 6) * math.sin(a), ZT - 0.2)
        G.catenaria(f"maq_cabo{k}", p0, p1, rng.uniform(0.5, 1.4), 0.13, borr, col)
    for k in range(5):                                               # cabos no chão, da base às paredes
        a = math.radians(200 + k * 28)
        G.catenaria(f"maq_cabo_chao{k}", (MX + 3.6 * math.cos(a), MY + 3.6 * math.sin(a), 0.35),
                    (X0 + 0.5 if math.cos(a) < 0 else X1 - 0.5, MY + 6.5 * math.sin(a), 1.4), -0.05, 0.1, borr, col)
    # ------------------------------------------------------------ console (de frente para a máquina, operador em y ≈ 12)
    CY = 13.2
    G.caixa("con_pe", (-2.4, CY, 0.0), (2.4, CY + 0.8, 0.85), aco, col, chanfro=0.03)
    mesa = G.prisma("con_mesa", [(-2.6, CY - 0.25), (2.6, CY - 0.25), (2.6, CY + 0.9), (-2.6, CY + 0.9)], 0.85, 1.0, aco_claro, col)
    _s(G.caixa("con_painel", (-2.6, CY + 0.85, 1.0), (2.6, CY + 0.98, 2.7), aco, col))      # painel das telas, apoiado na mesa
    for k in range(6):                                               # telas (2 fileiras)
        x = -2.1 + k * 0.84
        _s(G.caixa(f"con_moldura{k}", (x - 0.38, CY + 0.6, 1.05), (x + 0.38, CY + 0.72, 1.75), aco, col))
        t = _s(G.caixa(f"con_tela{k}", (x - 0.33, CY + 0.58, 1.1), (x + 0.33, CY + 0.6, 1.7), M.emissor("#7fd8ff", 0.55), col))
        t.lightgroup = "artificial"
    for k in range(4):
        x = -1.6 + k * 1.05
        _s(G.caixa(f"con_moldura_alta{k}", (x - 0.46, CY + 0.75, 1.85), (x + 0.46, CY + 0.85, 2.6), aco, col))
        t = _s(G.caixa(f"con_tela_alta{k}", (x - 0.41, CY + 0.73, 1.9), (x + 0.41, CY + 0.75, 2.55), M.emissor("#a8e6ff", 0.5), col))
        t.lightgroup = "artificial"
    for k in range(14):                                              # botões no tampo
        b = _s(G.cilindro(f"con_botao{k}", (-2.2 + k * 0.33, CY + 0.15, 1.02), 0.05, 0.03,
                          M.emissor(("#ff5a4a", "#ffd24a", "#7fe0ff")[k % 3], 3.0), col, lados=10))
        b.lightgroup = "artificial"
    G.cilindro("con_pedestal", (2.95, CY - 0.1, 0.0), 0.28, 1.0, aco, col, lados=16)   # base da alavanca (a alavanca é 2D)
    G.cilindro("con_pedestal_v", (-2.95, CY - 0.1, 0.0), 0.24, 1.2, aco, col, lados=16)  # base do volante (o volante é 2D)
    # ------------------------------------------------------------ passarela, guarda-corpo, escada em caracol e alçapão
    grade = M.chapa_ondulada("#5a6068", passo_m=0.04, desgaste=0.6, metal=0.8)
    SX, SY = -8.0, 4.0
    _s(G.caixa("pas_piso", (SX + 1.2, 2.6, 0.0), (SX + 2.6, CY - 0.6, 0.08), grade, col))
    for k in range(int((CY - 3.2) / 1.2) + 1):
        y = 2.6 + k * 1.2
        _s(G.cilindro_eixo(f"pas_poste{k}", (SX + 1.2, y, 0.08), (SX + 1.2, y, 1.1), 0.03, aco, col, 8))
    _s(G.cilindro_eixo("pas_corrimao", (SX + 1.2, 2.6, 1.1), (SX + 1.2, CY - 0.6, 1.1), 0.035, M.pintura("#d9b23a", rug=0.4, desgaste=0.6), col, 10))
    G.cilindro("esc_mastro", (SX, SY, 0.0), 0.12, ZT, aco, col, lados=12)
    n = 34
    for k in range(n):                                               # degraus em caracol até o alçapão
        a = k / n * 3.2 * math.pi; z = 0.3 + k * (ZT - 0.6) / n
        pts = [(SX + 0.1 * math.cos(a - 0.12), SY + 0.1 * math.sin(a - 0.12)), (SX + 1.3 * math.cos(a - 0.2), SY + 1.3 * math.sin(a - 0.2)),
               (SX + 1.3 * math.cos(a + 0.2), SY + 1.3 * math.sin(a + 0.2)), (SX + 0.1 * math.cos(a + 0.12), SY + 0.1 * math.sin(a + 0.12))]
        _s(G.prisma(f"esc_degrau{k}", pts, z - 0.05, z, grade, col))
    _s(G.caixa("esc_alcapao_luz", (SX - 0.7, SY - 0.7, ZT + 0.75), (SX + 0.7, SY + 0.7, ZT + 0.8), M.emissor("#fff4dc", 14.0), col)).lightgroup = "artificial"
    _s(G.caixa("esc_vao_e", (SX - 0.75, SY - 0.75, ZT), (SX - 0.7, SY + 0.75, ZT + 0.8), aco, col))
    LZ.luz_ponto("esc_luz_dia", (SX, SY, ZT - 0.4), 380, "#fff1d8", "artificial", raio=0.6, tipo="SPOT", alvo=(SX, SY, 0.0), angulo=70)
    # ------------------------------------------------------------ luminárias de trabalho e giroflex
    for k, (x, y) in enumerate(((X0 + 0.9, 6.0), (X1 - 0.9, 8.0), (X0 + 0.9, 18.0), (X1 - 0.9, 22.0), (X0 + 0.9, 28.0), (X1 - 0.9, 30.0))):
        lm = _s(G.caixa(f"lum{k}", (x - 0.15, y - 0.3, 6.2), (x + 0.15, y + 0.3, 6.45), M.emissor("#ffb15a", 8.0), col)); lm.lightgroup = "artificial"
        LZ.luz_ponto(f"lumL{k}", (x + (0.4 if x < 0 else -0.4), y, 6.0), 420, "#ffb466", "artificial", raio=0.3)
    for k, z in enumerate((3.0, 6.5, 10.0)):                       # o núcleo ilumina a câmara (luz entre o núcleo e a gaiola)
        for j in range(3):
            a = j / 3 * math.tau + k
            LZ.luz_ponto(f"maq_luz_nucleo{k}_{j}", (MX + 1.0 * math.cos(a), MY + 1.0 * math.sin(a), z), 900, "#bff6ff", "efeito", raio=0.4)
    LZ.luz_ponto("con_luz_telas", (0.0, CY + 0.2, 1.6), 60, "#9adfff", "artificial", raio=0.8)
    gf = _s(G.cilindro("giroflex", (X1 - 1.2, 2.5, 7.2), 0.16, 0.25, M.emissor("#ff3b2a", 10.0), col, lados=12)); gf.lightgroup = "efeito"
    # entulho e poças no chão
    for k in range(18):
        x = rng.uniform(X0 + 1, X1 - 1); y = rng.uniform(2, Y1 - 2)
        if abs(x - MX) < 5 and abs(y - MY) < 5:
            continue
        G.caixa(f"ent{k}", (x, y, 0.0), (x + rng.uniform(0.2, 0.6), y + rng.uniform(0.2, 0.5), rng.uniform(0.08, 0.3)), conc_escuro, col)


@componente("alcapao_calcada")
def alcapao_calcada(ctx, p, rng, col):
    """A entrada secreta: tampa de serviço de chapa xadrez (0,9 × 0,9 m) na calçada, com alça embutida e a moldura de ferro
    gasto; parece uma tampa comum (a luz ciano vazando pelas frestas é desenhada no 2D)."""
    x, y, z = p["x"], p["y"], p.get("z", 0.15); L = p.get("lado", 0.9)
    moldura = M.metal_ferrugem("#3a3d40", ferrugem=0.6)
    chapa = M.chapa_ondulada("#5c6066", passo_m=0.03, desgaste=0.7, metal=0.85)
    G.caixa("alc_moldura", (x - L / 2 - 0.06, y - L / 2 - 0.06, z - 0.02), (x + L / 2 + 0.06, y + L / 2 + 0.06, z + 0.004), moldura, col)
    G.caixa("alc_tampa", (x - L / 2, y - L / 2, z - 0.01), (x + L / 2, y + L / 2, z + 0.008), chapa, col)
    G.caixa("alc_alca", (x - 0.12, y + L / 2 - 0.12, z + 0.008), (x + 0.12, y + L / 2 - 0.08, z + 0.02), moldura, col)
    for k in range(4):
        cx = x + (L / 2 - 0.06) * (1 if k % 2 else -1); cy = y + (L / 2 - 0.06) * (1 if k // 2 else -1)
        G.cilindro(f"alc_parafuso{k}", (cx, cy, z + 0.008), 0.018, 0.01, moldura, col, lados=8)
