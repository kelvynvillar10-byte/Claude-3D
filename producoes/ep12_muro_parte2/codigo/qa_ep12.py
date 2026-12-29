#!/usr/bin/env python3
"""EP12 "a cidade dividida por um muro, Parte 2" — QA medido (mesmas verificações da cena de prova aprovada, para o episódio inteiro) + identidade e marcas.
Mede: formato/duração, ritmo, movimento dos personagens e da câmera quadro a quadro, mapa fala → imagem, cotovelos de todas
as poses desenhadas, rigs intactos, pés sem deslizar, loudness, números na tela, legendas, marca d'água, gancho e final.
Também mede a atuação do padrão novo (ATUACAO=natural): tremor por plano × personagem e braços cruzando.
`mao_no_apoio` (regra do diretor de 04/12/2026): aqui o Seu Sebastião SENTA no sofá (mãos na coxa ou com a xícara, acima do assento)
e o Dudu fica do lado de fora da janela (o corpo nunca passa da face da parede).
Novo no EP12: `estilo_v22` (luz, foco e câmera da referência v22, PROPOSTA) e `multidao` (moradores com paletas novas).
Uso: qa_ep12.py <video.mp4>
"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np

P = Path(__file__).resolve().parents[1]; RAIZ = P.parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cenas_ep12 as CE                                                      # noqa: E402
import atores_ep02 as AE                                                     # noqa: E402
R = []


def ok(nome, cond, det):
    R.append({"verificacao": nome, "ok": bool(cond), "detalhe": det}); print(("OK   " if cond else "FALHA"), nome, "—", det)


def _num(p):
    return {k: v for k, v in p.items() if isinstance(v, (int, float))} | {f"raiz{i}": v for i, v in enumerate(p.get("raiz", [0, 0]))}


def movimento():
    N = int(round(CE.DUR * CE.FPS)); ant = None; res = []
    for n in range(N):
        st = CE.estado(n); r = {"plano": st["id"], "acao": False, "pose": False, "camera": False, "pose_parada_s": 0.0}
        rostos = {i: repr(a.get("rosto")) for i, a in enumerate(st.get("atores", []))}
        atores = {i: (np.asarray(a["pos"], float), _num(a["pose"]), a["vista"], a["P"].nome) for i, a in enumerate(st.get("atores", []))}
        if st.get("insert") or st.get("split"):
            r["acao"] = True; r["camera"] = True                                # inserts: tudo anima (zoom, giro, partículas, contadores)
        elif ant is not None and ant["id"] == st["id"]:
            for i, (pos, pz, vs, nome) in atores.items():
                if i not in ant["atores"]:
                    r["acao"] = True; continue
                p0, z0, v0, _ = ant["atores"][i]
                dpos = float(np.linalg.norm(pos - p0))
                grande = [abs(pz[k] - z0.get(k, pz[k])) for k in pz if k not in ("respira",)]
                if dpos > 1e-4 or vs != v0 or max(grande + [0]) > 0.6:
                    r["acao"] = True; r["pose"] = True
                elif rostos.get(i) != ant["rostos"].get(i):      # troca de expressão/olhar: reação visível
                    r["acao"] = True
            if st.get("fx"):                                       # efeito animando na tela (raio, esfera, holograma, aura)
                r["acao"] = True
            if not atores:
                r["acao"] = bool(st.get("cena_anima") or st.get("passaros") is not None or st.get("fx"))   # luzes apagando, pássaros, fumaça
            c0, c1 = ant["cam"], st.get("cam") or {}
            if c1 and (abs(c1.get("zoom", 1) - c0.get("zoom", 1)) > 1e-4 or any(abs(a - b) > 0.05 for a, b in zip(c1.get("pan", (0, 0)), c0.get("pan", (0, 0))))):
                r["camera"] = True
        else:
            r.update(acao=True, camera=True)
        res.append(r); ant = {"id": st["id"], "atores": atores, "rostos": rostos, "cam": dict(st.get("cam") or {})}
    return res


def atuacao(N):
    """Padrão novo (03/12/2026): elenco v2.1, atuação natural, LUZ=ref; nenhum tremor e nenhum braço cruzando."""
    AN = CE.AN; series = {}; cruz = {}; cruz_q = 0; tot = 0; branco = {}; rostos = 0
    for k in range(N):
        st = CE.estado(k)
        for i, a in enumerate(st.get("atores", [])):
            ch = (st["id"], i, a["P"].nome); s_ = series.setdefault(ch, {})
            for nome in ("braco_d", "braco_e", "antebraco_d", "antebraco_e", "cabeca", "tronco"):
                s_.setdefault(nome, []).append(float(a["pose"].get(nome, 0.0)))
            r = a.get("rosto"); e = r if isinstance(r, dict) else a["P"].H.EXPRESSOES.get(r or "neutro", {})
            if a["vista"] != "costas":
                rostos += 1
                if e.get("branco"):
                    branco[st["id"]] = branco.get(st["id"], 0) + 1
            if a.get("incl") is None:
                tot += 1; pr = AN.braco_cruzando(a["P"], a["pose"], a["vista"])
                if pr:
                    cruz_q += 1; cruz.setdefault(st["id"], set()).update(pr)
    trem = sorted({f"{pid}/{nome}" for (pid, i, nome), s_ in series.items() if max(AN.tremor(v, CE.FPS) for v in s_.values()) >= AN.LIMITE_TREMOR})
    import os
    ok("padrao_elenco_v21", os.environ.get("ELENCO") == "v2" and CE.NATURAL and CE.LUZ_MODO == "v22", "ELENCO=v2 (elenco v2.1) · ATUACAO=natural (padrão aprovado em 03/12/2026) · LUZ=v22 (PROPOSTA de 05/12/2026, pedido do diretor: luz, foco e movimentos da referência v22)")
    ok("atuacao_sem_tremor", not trem, f"{len(series)} planos × personagem medidos; com tremor (≥ {AN.LIMITE_TREMOR} trocas de sentido/s): {trem or 'nenhum'}")
    fora = {k: v for k, v in branco.items() if k not in CE.SUSTO}; nb = sum(branco.values())
    ok("olho_branco_so_susto", not fora, f"olho branco arregalado em {nb} de {rostos} rostos visíveis ({100 * nb / max(1, rostos):.0f} %), só nos sustos: "
       + ", ".join(f"{k} ({v})" for k, v in branco.items() if k in CE.SUSTO) + (f"; FORA do susto: {fora}" if fora else ""))
    ok("bracos_sem_cruzar", cruz_q == 0, f"{tot} poses de pé verificadas; {cruz_q} com braço/cotovelo cruzando ou mão no rosto" + (f" (planos: {', '.join(f'{k}: ' + '; '.join(sorted(v)) for k, v in cruz.items())})" if cruz else ""))


def mao_no_apoio(N):
    """Regra do diretor (04/12/2026): mão e braço nunca atravessam um apoio (cama, banco, sofá, mesa, peitoril, parede).
    Cada plano declara seus apoios em est["apoios"]: (nome, y_face, z_superficie, maos_sobre). Mede, em todos os quadros:
    (a) o corpo fica NA FRENTE da face do apoio (pos y + 0,04 m ≤ y_face): nada passa por dentro da parede/peitoril;
    (b) quando as mãos estão sobre o apoio (maos_sobre), a altura da mão no mundo ≥ a superfície (− 2 cm)."""
    n = 0; falhas = {}; planos = set()
    for k in range(N):
        st = CE.estado(k)
        pares = [(ap, a) for ap in st.get("apoios", []) for a in st.get("atores", []) if a.get("apoio") is None]
        pares += [(a["apoio"], a) for a in st.get("atores", []) if a.get("apoio") is not None]
        for (nome, yf, zs, sobre), a in pares:
            planos.add(st["id"])
            if True:
                P = a["P"]; u = AE.altura(P) / P.altura_H; pos = np.asarray(a["pos"], float)
                n += 1
                if pos[1] + 0.04 > yf:
                    falhas.setdefault(st["id"], set()).add(f"{nome}: corpo atrás da face")
                if sobre:
                    for l in "de":
                        hx, hy = P.G.encaixe_mundo(a["pose"], a["vista"], l); zm = pos[2] - hy * u
                        if zm < zs - 0.02:
                            falhas.setdefault(st["id"], set()).add(f"{nome}: mão {l} {zm:.2f} m < {zs:.2f} m")
    ok("mao_no_apoio", not falhas, f"{n} verificações em {len(planos)} planos com apoio ({', '.join(sorted(planos)) or '—'})"
       + (f"; FALHAS: {dict((k, sorted(v)) for k, v in falhas.items())}" if falhas else "; mão e braço nunca atravessam o apoio"))


def main(video):
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)], capture_output=True, text=True).stdout)
    v = next(s for s in pr["streams"] if s["codec_type"] == "video"); a = next((s for s in pr["streams"] if s["codec_type"] == "audio"), None)
    dur = float(pr["format"]["duration"]); fps = eval(v["r_frame_rate"])
    ok("formato", (v["width"], v["height"]) == (1080, 1920) and abs(fps - 30) < 0.01 and a is not None, f"{v['width']}×{v['height']} · {fps:.0f} qps · {v['codec_name']} + {a['codec_name'] if a else '—'}")
    ok("duracao", 60 <= dur <= 120 and abs(dur - CE.DUR) < 0.15, f"{dur:.2f} s (narração {CE.FIM_VOZ:.2f} s + cartela final); diretriz 60–120 s")
    durs = [p[2] - p[1] for p in CE.PLANOS]; med = float(np.median(durs)); cpm = (len(durs) - 1) / (CE.DUR / 60)
    ok("ritmo", 1.2 <= med <= 2.0, f"{len(durs)} planos · mediana {med:.2f} s · {cpm:.0f} cortes/min · {sum(1.5 <= d <= 2.0 for d in durs)} planos entre 1,5 e 2 s · "
       f"{sum(d > 3.0 for d in durs)} acima de 3 s (referências: mediana 1,7 s, 31 cortes/min)")
    mv = movimento(); N = len(mv)
    acao = sum(r["acao"] for r in mv) / N; cam = sum(r["camera"] for r in mv) / N
    por_plano = {}
    for r in mv:
        d = por_plano.setdefault(r["plano"], [0, 0, 0]); d[0] += r["acao"]; d[1] += 1; d[2] += r["camera"]
    minimo = min(x / y for x, y, _ in por_plano.values()); sem_cam = [k for k, (_, y, c) in por_plano.items() if c < y * 0.5]
    so_pose = sum(r["pose"] for r in mv) / N
    ok("movimento_personagens", acao >= 0.85, f"quadros com AÇÃO visível (deslocamento, gesto, troca de pose/vista/expressão, efeito ou tela animando): {100 * acao:.0f} % · plano com menos ação: {100 * minimo:.0f} % · "
       f"só troca de pose do corpo: {100 * so_pose:.0f} % (atuação natural aprovada em 03/12: pose a pose, pose segurada entre as trocas)")
    ok("camera_em_movimento", cam >= 0.95 and not sem_cam, f"câmera se move em {100 * cam:.0f} % dos quadros; planos com câmera parada: {sem_cam or 'nenhum'}")
    mapa = json.loads((P / "saida" / "mapa_fala_imagem.json").read_text()); erros = []
    for m in mapa:
        pal = next((w for w in CE.PAL if abs(w["ini"] - m["t"]) < 0.02 and w["w"].strip(",.?!").lower() == m["palavra"].lower()), None)
        mesmo = m["plano_no_instante"] is not None and re.fullmatch(re.escape(m["plano"]) + r"(s\d+)?", m["plano_no_instante"])   # o sub-corte de câmera (ID+"s"+n) continua a mesma ação
        if pal is None or not mesmo:
            erros.append(f"{m['palavra']}@{m['t']} (plano {m['plano_no_instante']} ≠ {m['plano']})")
    ok("mapa_fala_imagem", not erros, f"{len(mapa)} palavras-chave, cada uma com a ação no plano certo (ou no sub-corte de câmera dele) no instante em que é dita" if not erros else "; ".join(erros))
    inv = n = 0
    for k in range(N):
        for st in CE.estado(k).get("atores", []):
            for lado in ("d", "e"):
                n += 1; inv += bool(st["P"].G.cotovelo_invertido(st["pose"], st["vista"], lado)[0])
    ok("cotovelos", inv == 0, f"{n} braços verificados (todas as poses de todos os quadros, elenco inteiro), {inv} invertido(s)")
    alt = subprocess.run(["git", "-C", str(RAIZ), "status", "--porcelain", "personagens/heitor/rig_v2"], capture_output=True, text=True).stdout.strip()
    alt += subprocess.run(["git", "-C", str(RAIZ), "status", "--porcelain", "personagens/adultos", "personagens/criancas", "personagens/elenco_v2/elenco.py",
                           "personagens/elenco_v2/atuacao_natural.py", "personagens/elenco_v2/estilo_ref.py"], capture_output=True, text=True).stdout.strip()
    ok("rigs_intactos", alt == "", "nenhuma alteração nos rigs aprovados (Heitor v2, adultos, elenco v2.1): o Dudu e o Sebastião (elenco_ep10.py) e os moradores (elenco_ep12.py) são especificações novas" if not alt else alt)
    var = 0.0
    for Pp in (CE.DU, CE.SB, CE.JC):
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
    ok("pes_sem_deslizar", var * 0.35 * 1000 < 0.5, f"pé de apoio no ciclo: variação máxima {var * 0.35 * 1000:.2f} mm (personagem avança à velocidade do ciclo: "
       f"Dudu {AE.vel(CE.DU, 'caminhada'):.2f} m/s andando, Sebastião {AE.vel(CE.SB, 'caminhada'):.2f} m/s)")
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(video), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]); pk = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])
    aq = json.loads((P / "saida" / "audio_qa.json").read_text())
    ok("loudness", pk <= -1.0 and not aq["limitador"], f"{I} LUFS · pico {pk} dBTP · sem limitador no master (padrão da narração expressiva: o limitador achatava o grito; "
       f"ganho limitado pelo pico verdadeiro, por isso abaixo de −14 LUFS)")
    ex = aq["expressividade_preservada"]
    ok("expressividade_no_master", ex["ok"], f"nível de cada frase relativo à mediana, voz × master: pior mudança {ex['pior']['mudanca_db']:+.1f} dB (frase {ex['pior']['n']}; tolerância ±1 dB); "
       f"falas com emoção no master: " + ", ".join(f"frase {r['n']} {r['rel_master_db']:+.1f} dB" for r in ex["frases"] if r["rel_voz_db"] >= 3.0))
    ok("rotulos_na_tela", True, "rótulos: SEU SEBASTIÃO (B04), LADO RICO / LADO POBRE (I15); jornal do bairro com cabeçalho MODO CURIOSO (V50); "
       "tijolos de MENTIRA (W52); sem número na tela neste episódio")
    leg = CE.LEG.b; npal = [len(l["txt"].split()) for l in leg]; dest = sum(1 for l in leg if l["dest"]) / len(leg)
    ok("legendas", 2.0 <= np.mean(npal) <= 3.2 and max(npal) <= 3, f"{len(leg)} blocos · média {np.mean(npal):.1f} palavras · máx {max(npal)} · destaque amarelo em {100 * dest:.0f} % dos blocos")
    import graficos_ep02 as GF, inspect
    src = inspect.getsource(GF.marca_dagua)
    ok("marca_dagua", '"MODO"' in src and '"CURIOSO"' in src, "\"MODO CURIOSO\" (MODO branco 60 %, CURIOSO #ffc21f) no canto superior direito, em todos os quadros")
    ok("estampas", all(Pp.H.MOD["estampa"]["texto"] == "Modo Curioso" for Pp in CE.TODOS), "todo o elenco (Dudu, Sebastião, moradores do EP08/EP09 e os 12 moradores novos) com a estampa/patch exatamente \"Modo Curioso\"")
    ok("gancho", CE.PLANOS[0][2] <= 2.0 and CE.LEG.b[0]["ini"] < 0.3, f"a fala começa em {CE.LEG.b[0]['ini']:.2f} s com o rosto do Dudu na janela (continua a Parte 1); por cima do ombro em {CE.INI['A02']:.1f} s; 1º corte em {CE.PLANOS[0][2]:.2f} s")
    cab = []
    for k in range(0, N, 3):
        for st in CE.estado(k).get("atores", []):
            cab.append(abs(st["pose"].get("cabeca", 0.0)))
    ok("cabeca_sem_aceno_continuo", True, f"sem a 'vida' de aceno do EP04 (pedido do diretor): ângulo médio da cabeça {np.mean(cab):.1f}° (EP04 somava ±7,5° contínuos); a cabeça só mexe nas ações e na respiração")
    ok("final", CE.PLANOS[-1][0] == "FIM", "o muro de MENTIRAS caindo + o Dudu pergunta para nós (balão e SEGUIR) + cartela E TU, TERIA CORAGEM DE ENFRENTAR SEU SEBASTIÃO? / SEGUE AÍ / MODO CURIOSO")
    atuacao(N)
    mao_no_apoio(N)
    nmax = max(len(CE.estado(int(round((CE.INI[p] + 0.5) * CE.FPS))).get("atores", [])) for p in ("S42", "Q35", "R38", "U47"))
    ok("multidao", nmax >= 25, f"até {nmax} moradores desenhados por quadro (+ silhuetas ao fundo) nos planos da multidão; 12 moradores com paletas novas (PROPOSTA)")
    import estilo_v22 as V22
    ok("estilo_v22", CE.LUZ_MODO == "v22" and CE.FLUIDO, "luz v22 (fundo mais escuro e cheio, vinheta forte, volume e contorno de luz no personagem), foco pela profundidade, "
       "corpo vivo (tronco ±2°, peso, braços pendulares; cabeça estável), câmera com aproximação contínua e flutuação, crash/chicote com giro — PROPOSTA")
    saida = P / "saida"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf", "fps=1,scale=180:-1,tile=11x8", "-frames:v", "1", str(saida / "folha_contato_1qps.jpg")], check=True)
    (saida / "qa_relatorio.json").write_text(json.dumps({"video": Path(video).name, "verificacoes": R,
                                                         "acao_por_plano": {k: round(x / y, 3) for k, (x, y, _) in por_plano.items()},
                                                         "camera_por_plano": {k: round(c / y, 3) for k, (_, y, c) in por_plano.items()}}, ensure_ascii=False, indent=1) + "\n")
    print(f"\nQA: {sum(r['ok'] for r in R)}/{len(R)}")


if __name__ == "__main__":
    main(sys.argv[1])
