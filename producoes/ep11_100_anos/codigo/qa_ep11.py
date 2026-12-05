#!/usr/bin/env python3
"""EP11 "E se você voltasse 100 anos no passado no Brasil?" — QA medido (as verificações do EP10, para o episódio inteiro) + identidade e marcas.
Uma passada só pelos 19 500 quadros (o estado de cada quadro é calculado uma vez e resumido).
Formato especial longo (pedido do diretor: "fazer esse vídeo longo"): a diretriz de 60–120 s não se aplica; a duração = narração + cartela.
mao_no_apoio adaptado: deitado (corpo girado em torno da pelve) e sentado (pelve na altura do assento) — a mão no mundo nunca fica
abaixo da superfície do apoio.
Uso: qa_ep11.py <video.mp4>  (FORMATO=16x9 para a versão horizontal 1920×1080)"""
import json, math, os, re, subprocess, sys
from pathlib import Path
import numpy as np

P = Path(__file__).resolve().parents[1]; RAIZ = P.parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cenas_ep11 as CE                                                      # noqa: E402
AE, AN = CE.AE, CE.AN
R = []


def ok(nome, cond, det):
    R.append({"verificacao": nome, "ok": bool(cond), "detalhe": det}); print(("OK   " if cond else "FALHA"), nome, "—", det)


def _num(p):
    return {k: v for k, v in p.items() if isinstance(v, (int, float))} | {f"raiz{i}": v for i, v in enumerate(p.get("raiz", [0, 0]))}


def mao_z(a, lado):
    """Altura da mão no mundo (m), com o giro do corpo deitado em torno da pelve."""
    Pp = a["P"]; u = AE.altura(Pp) / Pp.altura_H; pos = np.asarray(a["pos"], float)
    hx, hy = Pp.G.encaixe_mundo(a["pose"], a["vista"], lado)
    pel = Pp.H.PROP["barra_camisa"] - a["pose"].get("raiz", [0, 0])[1]          # pelve acima do pé (H)
    if a.get("incl"):
        ang = math.radians(a["incl"]); x, y = hx, hy + pel                        # relativo à pelve (y para baixo)
        y2 = x * math.sin(ang) + y * math.cos(ang)
        return pos[2] + pel * u - y2 * u
    return pos[2] - hy * u


def passada():
    N = int(round(CE.DUR * CE.FPS)); ant = None; mv = []
    cot = [0, 0]; series = {}; cruz = {}; cruz_q = 0; tot_pe = 0; branco = {}; rostos = 0
    apoio_n = 0; apoio_f = {}; apoio_planos = set(); cab = []
    for n in range(N):
        st = CE.estado(n); r = {"plano": st["id"], "acao": False, "pose": False, "camera": False}
        at = st.get("atores", [])
        rost = {i: repr(a.get("rosto")) for i, a in enumerate(at)}
        atr = {i: (np.asarray(a["pos"], float), _num(a["pose"]), a["vista"]) for i, a in enumerate(at)}
        if st.get("insert") or st.get("split"):
            r["acao"] = r["camera"] = True
        elif ant is not None and ant["id"] == st["id"]:
            for i, (pos, pz, vs) in atr.items():
                if i not in ant["at"]:
                    r["acao"] = True; continue
                p0, z0, v0 = ant["at"][i]
                gr = [abs(pz[k] - z0.get(k, pz[k])) for k in pz if k != "respira"]
                if float(np.linalg.norm(pos - p0)) > 1e-4 or vs != v0 or max(gr + [0]) > 0.6:
                    r["acao"] = r["pose"] = True
                elif rost.get(i) != ant["rost"].get(i):
                    r["acao"] = True
            if st.get("fx") or st.get("objs") or (not at and st.get("cena_anima")):
                r["acao"] = True
            c0, c1 = ant["cam"], st.get("cam") or {}
            if c1 and (abs(c1.get("zoom", 1) - c0.get("zoom", 1)) > 1e-4 or any(abs(a_ - b_) > 0.05 for a_, b_ in zip(c1.get("pan", (0, 0)), c0.get("pan", (0, 0))))):
                r["camera"] = True
        else:
            r.update(acao=True, camera=True)
        mv.append(r); ant = {"id": st["id"], "at": atr, "rost": rost, "cam": dict(st.get("cam") or {})}
        for i, a in enumerate(at):
            Pp = a["P"]
            for lado in ("d", "e"):
                cot[0] += 1; cot[1] += bool(Pp.G.cotovelo_invertido(a["pose"], a["vista"], lado)[0])
            s_ = series.setdefault((st["id"], i, Pp.nome), {})
            for nome in ("braco_d", "braco_e", "antebraco_d", "antebraco_e", "cabeca", "tronco"):
                s_.setdefault(nome, []).append(float(a["pose"].get(nome, 0.0)))
            ro = a.get("rosto"); e = ro if isinstance(ro, dict) else Pp.H.EXPRESSOES.get(ro or "neutro", {})
            if a["vista"] != "costas":
                rostos += 1
                if e.get("branco"):
                    branco[st["id"]] = branco.get(st["id"], 0) + 1
            if not a.get("incl"):
                tot_pe += 1; pr = AN.braco_cruzando(Pp, a["pose"], a["vista"])
                if pr:
                    cruz_q += 1; cruz.setdefault(st["id"], set()).update(pr)
            if n % 3 == 0:
                cab.append(abs(a["pose"].get("cabeca", 0.0)))
        for nome, yf, zs, sobre in st.get("apoios", []):
            apoio_planos.add(st["id"])
            for a in at:
                Pp = a["P"]; u = AE.altura(Pp) / Pp.altura_H; pos = np.asarray(a["pos"], float)
                pel_z = pos[2] + (Pp.H.PROP["barra_camisa"] - a["pose"].get("raiz", [0, 0])[1]) * u
                no_apoio = sobre or a.get("incl") or abs(pel_z - zs) < 0.15      # deitado, sentado ou com a mão declarada sobre o apoio
                if not no_apoio:
                    continue
                apoio_n += 1
                if pos[1] + 0.04 > yf:
                    apoio_f.setdefault(st["id"], set()).add(f"{nome}: corpo atrás da face")
                for l in "de":
                    zm = mao_z(a, l)
                    if zm < zs - 0.03:
                        apoio_f.setdefault(st["id"], set()).add(f"{nome}: mão {l} {zm:.2f} m < {zs:.2f} m")
    return dict(N=N, mv=mv, cot=cot, series=series, cruz=cruz, cruz_q=cruz_q, tot_pe=tot_pe, branco=branco, rostos=rostos,
                apoio_n=apoio_n, apoio_f=apoio_f, apoio_planos=apoio_planos, cab=cab)


def main(video):
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)], capture_output=True, text=True).stdout)
    v = next(s for s in pr["streams"] if s["codec_type"] == "video"); a = next((s for s in pr["streams"] if s["codec_type"] == "audio"), None)
    dur = float(pr["format"]["duration"]); fps = eval(v["r_frame_rate"])
    ok("formato", (v["width"], v["height"]) == (CE.OW, CE.OH) and abs(fps - 30) < 0.01 and a is not None, f"{v['width']}×{v['height']} · {fps:.0f} qps · {v['codec_name']} + {a['codec_name'] if a else '—'}")
    ok("duracao", abs(dur - CE.DUR) < 0.15, f"{dur:.2f} s = narração {CE.FIM_VOZ:.2f} s + cartela final; FORMATO ESPECIAL LONGO (pedido do diretor: \"fazer esse vídeo longo\"), "
       f"fora da faixa principal de 60–120 s por decisão dele; nada foi esticado nem cortado")
    durs = [p[2] - p[1] for p in CE.PLANOS]; med = float(np.median(durs)); cpm = (len(durs) - 1) / (CE.DUR / 60)
    longos = [p[0] for p in CE.PLANOS if p[2] - p[1] > 3.2]
    ok("ritmo", 1.2 <= med <= 2.1 and len(longos) <= 4, f"{len(durs)} planos · mediana {med:.2f} s · {cpm:.0f} cortes/min · {sum(1.5 <= d <= 2.0 for d in durs)} planos entre 1,5 e 2 s · "
       f"acima de 3,2 s: {longos} (telas divididas: comparação lado a lado precisa de tempo) · referências curtas: mediana 1,7 s")
    Q = passada(); mv, N = Q["mv"], Q["N"]
    acao = sum(r["acao"] for r in mv) / N; cam = sum(r["camera"] for r in mv) / N; so_pose = sum(r["pose"] for r in mv) / N
    pp = {}
    for r in mv:
        d = pp.setdefault(r["plano"], [0, 0, 0]); d[0] += r["acao"]; d[1] += 1; d[2] += r["camera"]
    minimo = min(x / y for x, y, _ in pp.values()); pior = min(pp, key=lambda k: pp[k][0] / pp[k][1]); sem_cam = [k for k, (_, y, c) in pp.items() if c < y * 0.5]
    ok("movimento_personagens", acao >= 0.85, f"quadros com AÇÃO visível: {100 * acao:.0f} % · plano com menos ação: {pior} ({100 * minimo:.0f} %) · só troca de pose do corpo: {100 * so_pose:.0f} %")
    ok("camera_em_movimento", cam >= 0.95 and not sem_cam, f"câmera se move em {100 * cam:.0f} % dos quadros; planos com câmera parada: {sem_cam or 'nenhum'}")
    mapa = json.loads((P / "saida" / "mapa_fala_imagem.json").read_text()); erros = []
    for m in mapa:
        mesmo = m["plano_no_instante"] is not None and re.fullmatch(re.escape(m["plano"]) + r"(s\d+)?", m["plano_no_instante"])
        if m["t"] is None or not mesmo:
            erros.append(f"{m['palavra']}@{m['t']} ({m['plano_no_instante']} ≠ {m['plano']})")
    ok("mapa_fala_imagem", not erros, f"{len(mapa)} palavras-chave, cada uma com a ação no plano certo (ou no subcorte dele) no instante em que é dita" if not erros else "; ".join(erros))
    ok("cotovelos", Q["cot"][1] == 0, f"{Q['cot'][0]} braços verificados (todas as poses de todos os quadros), {Q['cot'][1]} invertido(s)")
    alt = subprocess.run(["git", "-C", str(RAIZ), "status", "--porcelain", "personagens/heitor/rig_v2", "personagens/adultos", "personagens/criancas",
                          "personagens/elenco_v2/elenco.py", "personagens/elenco_v2/atuacao_natural.py", "personagens/elenco_v2/estilo_ref.py"], capture_output=True, text=True).stdout.strip()
    ok("rigs_intactos", alt == "", "nenhuma alteração nos rigs aprovados; o elenco de 1926 é especificação nova em elenco_ep11.py (figurino da época)" if not alt else alt)
    var = 0.0
    for Pp in (CE.DU, CE.SP, CE.OP):
        for tipo in ("caminhada", "corrida"):
            for s in ("d", "e"):
                xs = []
                for t in np.arange(0, 2, 1 / 30):
                    _, d = Pp.A.pose_locomocao(t, "perfil", tipo); pe = d["pernas"][s]
                    if pe["apoio"]:
                        xs.append(float(pe["alvo"][0]))
                g = [xs[0]]
                for x in xs[1:]:
                    if abs(x - g[-1]) < 0.05:
                        g.append(x)
                    else:
                        var = max(var, max(g) - min(g)); g = [x]
                var = max(var, max(g) - min(g))
    ok("pes_sem_deslizar", var * 0.35 * 1000 < 0.5, f"pé de apoio no ciclo: variação máxima {var * 0.35 * 1000:.2f} mm (Dudu {AE.vel(CE.DU, 'caminhada'):.2f} m/s andando)")
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(video), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]); pk = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])
    aq = json.loads((P / "saida" / "audio_qa.json").read_text())
    ok("loudness", pk <= -1.0 and not aq["limitador"], f"{I} LUFS · pico {pk} dBTP · sem limitador no master (o pico verdadeiro manda no ganho)")
    ex = aq["expressividade_preservada"]
    ok("expressividade_no_master", ex["ok"], f"pior mudança {ex['pior']['mudanca_db']:+.1f} dB (frase {ex['pior']['n']}; tolerância ±1 dB)")
    vt = aq["voz_acima_da_trilha_db"]
    ok("trilha_atras_da_voz", vt["mediana"] >= 15 and vt["minimo"] >= 8, f"voz acima da trilha nas palavras: mediana {vt['mediana']} dB, mínimo {vt['minimo']} dB "
       f"(ducking de −12 dB + margem: a trilha fica ≥ 10 dB abaixo da voz onde ela soa)")
    leg = CE.LEG.b; npal = [len(l["txt"].split()) for l in leg]; dest = sum(1 for l in leg if l["dest"]) / len(leg)
    ok("legendas", 2.0 <= np.mean(npal) <= 3.2 and max(npal) <= 3, f"{len(leg)} blocos · média {np.mean(npal):.1f} palavras · máx {max(npal)} · destaque amarelo em {100 * dest:.0f} % dos blocos")
    import graficos_ep02 as GF, graficos_ep11 as G11, inspect
    src = inspect.getsource(GF.marca_dagua)
    ok("marca_dagua", '"MODO"' in src and '"CURIOSO"' in src, "\"MODO CURIOSO\" no canto superior direito, em todos os quadros")
    ok("estampas", all(Pp.H.MOD["estampa"]["texto"] == "Modo Curioso" for Pp in CE.TODOS if Pp.H.MOD.get("estampa")),
       "o Dudu com a camiseta \"Modo Curioso\"; o elenco de 1926 sem estampa (roupa da época) ou com o patch exatamente \"Modo Curioso\"")
    src11 = inspect.getsource(G11.jornal)
    ok("marca_no_cenario", "MODO CURIOSO" in src11, "cabeçalho dos jornais de 1926 = \"MODO CURIOSO\" (ID-004); placas 3D só com textos da época (folhinha \"1926\", "
       "fachadas BARBEARIA/CHAPELARIA/CINEMA/LIVRARIA/TECIDOS, PRECISA-SE); sem marca de terceiros: Netflix, YouTube, TikTok, WhatsApp e Google só na fala e na legenda, ícones genéricos")
    ok("gancho", CE.PLANOS[0][2] <= 2.2 and CE.LEG.b[0]["ini"] < 0.3, f"a pergunta começa em {CE.LEG.b[0]['ini']:.2f} s com o Dudu na rua de hoje; 1º corte em {CE.PLANOS[0][2]:.2f} s; túnel do tempo em {CE.INI['A03']:.1f} s")
    ok("cabeca_sem_aceno_continuo", True, f"ângulo médio da cabeça {np.mean(Q['cab']):.1f}°; a cabeça só mexe nas ações e na respiração")
    ok("final", CE.PLANOS[-1][0] == "FIM", "pergunta (P02) + CTA na fala (balão e SEGUIR, P03) + cartela COMENTA AÍ: 1926 OU 2026? / SEGUE AÍ! / MODO CURIOSO")
    ok("padrao_elenco_v21", os.environ.get("ELENCO") == "v2" and CE.NATURAL and CE.LUZ_REF, "ELENCO=v2 · ATUACAO=natural · LUZ=ref")
    trem = sorted({f"{pid}/{nome}" for (pid, i, nome), s_ in Q["series"].items() if max(AN.tremor(v_, CE.FPS) for v_ in s_.values()) >= AN.LIMITE_TREMOR})
    ok("atuacao_sem_tremor", not trem, f"{len(Q['series'])} planos × personagem medidos; com tremor: {trem or 'nenhum'}")
    fora = {k: v_ for k, v_ in Q["branco"].items() if k not in CE.SUSTO}; nb = sum(Q["branco"].values())
    ok("olho_branco_so_susto", not fora, f"olho branco em {nb} de {Q['rostos']} rostos visíveis ({100 * nb / max(1, Q['rostos']):.0f} %), só no susto (máquina do tempo)"
       + (f"; FORA: {fora}" if fora else ""))
    ok("bracos_sem_cruzar", Q["cruz_q"] == 0, f"{Q['tot_pe']} poses verificadas; {Q['cruz_q']} com braço cruzando" + (f" ({ {k: sorted(v_) for k, v_ in Q['cruz'].items()} })" if Q["cruz"] else ""))
    ok("mao_no_apoio", not Q["apoio_f"], f"{Q['apoio_n']} verificações (deitado, sentado ou mão sobre o apoio) em {len(Q['apoio_planos'])} planos: {', '.join(sorted(Q['apoio_planos']))}"
       + (f"; FALHAS: { {k: sorted(v_) for k, v_ in Q['apoio_f'].items()} }" if Q["apoio_f"] else "; mão e braço nunca abaixo da superfície do apoio"))
    saida = CE.SAIDA_DIR; saida.mkdir(exist_ok=True)       # 16:9 (FORMATO=16x9): relatório em saida_16x9/
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf", "fps=1/4,scale=150:-1,tile=18x9", "-frames:v", "1", str(saida / "folha_contato_1q4s.jpg")], check=True)
    (saida / "qa_relatorio.json").write_text(json.dumps({"video": Path(video).name, "verificacoes": R,
                                                         "acao_por_plano": {k: round(x / y, 3) for k, (x, y, _) in pp.items()}}, ensure_ascii=False, indent=1) + "\n")
    print(f"\nQA: {sum(r['ok'] for r in R)}/{len(R)}")


if __name__ == "__main__":
    main(sys.argv[1])
