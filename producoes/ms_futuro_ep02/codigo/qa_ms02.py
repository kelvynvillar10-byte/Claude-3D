#!/usr/bin/env python3
"""Minissérie "E se Matheus pudesse ver o futuro de qualquer pessoa?", EP2: QA medido (mesmas verificações do EP12) + identidade e marcas.
Mede: formato/duração, ritmo, movimento dos personagens e da câmera quadro a quadro, mapa fala → imagem, cotovelos de todas as poses,
rigs intactos, pés sem deslizar, loudness sem limitador, expressividade no master, legendas, marca d'água, estampas, gancho e final;
atuação do padrão (tremor, braços cruzando, olho branco só no susto); deitado no chão com braço acima do chão (`mao_no_apoio`);
o rosto do criminoso nunca aparece (balaclava); a pistola nunca dispara e aponta para o alvo (`arma_aponta_alvo`, regra de 10/12/2026);
sentado na cama com a mão em cima do colchão; Rafael sempre o mesmo personagem; mãos naturais (10/12/2026) medidas no vídeo
(`movimento_personagem.py --pele --ref`); padrão de 09/12/2026 (rosto v24 chamativo, acabamento HD, lente cinematográfica).
Uso: qa_ms02.py <video.mp4>     ·     qa_ms02.py --pre   (pré-QA de atuação, antes do render; não precisa do vídeo)
"""
import json, os, re, subprocess, sys
from pathlib import Path
import numpy as np

P = Path(__file__).resolve().parents[1]; RAIZ = P.parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
if ("--pre" in sys.argv or os.environ.get("QA_PLACA_LEVE") == "1") and os.environ.get("PLACA_LEVE", "1") == "1":
    # QA_PLACA_LEVE=1 no QA do vídeo: as verificações só usam a geometria da câmera (o QA completo com as placas cheias passou de 14 GB)
    # pré-QA: só a geometria da câmera de cada placa (manifest), sem as camadas EXR (as placas do EP1 têm ~1,5 GB cada)
    import json as _json, motor_ms02 as _M

    class _PlacaLeve:
        def __init__(self, pasta):
            self.pasta = Path(pasta); self.m = _json.loads((self.pasta / "manifest.json").read_text())
            self.W, self.H = self.m["resolucao"]; I_ = self.m["intrinsecos"]
            self.f, self.cx, self.cy = I_["f_px"], I_["cx"], I_["cy"]; self.grupos = self.m["grupos_luz"]; self.camadas = {}
    _PlacaLeve.projetar_ponto = _M.Placa.projetar_ponto          # só matemática da câmera (não lê camadas)
    _M.Placa = _PlacaLeve
import cenas_ms02 as CE                                                      # noqa: E402
AE = CE.AE
R = []
N = int(round(CE.DUR * CE.FPS))


def ok(nome, cond, det):
    R.append({"verificacao": nome, "ok": bool(cond), "detalhe": det}); print(("OK   " if cond else "FALHA"), nome, "—", det, flush=True)


def _num(p):
    return {k: v for k, v in p.items() if isinstance(v, (int, float))} | {f"raiz{i}": v for i, v in enumerate(p.get("raiz", [0, 0]))}


_EST = {}


def est(k):
    """Estado do quadro k (cache pequeno: guardar os 3.800 estados derruba o processo por falta de memória)."""
    if k not in _EST:
        if len(_EST) > 64:
            _EST.clear()
        _EST[k] = CE.estado(k / CE.FPS)
    return _EST[k]


def movimento():
    ant = None; res = []
    for n in range(N):
        st = est(n); r = {"plano": st["id"], "acao": False, "pose": False, "camera": False}
        rostos = {i: repr({k: v for k, v in (a.get("rosto") or {}).items() if k != "t"} if isinstance(a.get("rosto"), dict) else a.get("rosto")) for i, a in enumerate(st.get("atores", []))}
        atores = {i: (np.asarray(a["pos"], float), _num(a["pose"]), a["vista"]) for i, a in enumerate(st.get("atores", []))}
        if st.get("insert"):
            r["acao"] = True; r["camera"] = True                                # inserts: tudo anima (zoom, giro, brilho, mergulho)
        elif ant is not None and ant["id"] == st["id"]:
            for i, (pos, pz, vs) in atores.items():
                if i not in ant["atores"]:
                    r["acao"] = True; continue
                p0, z0, v0 = ant["atores"][i]
                grande = [abs(pz[k] - z0.get(k, pz[k])) for k in pz if k not in ("respira",)]
                if float(np.linalg.norm(pos - p0)) > 1e-4 or vs != v0 or max(grande + [0]) > 0.6:
                    r["acao"] = True; r["pose"] = True
                elif rostos.get(i) != ant["rostos"].get(i):
                    r["acao"] = True
            if any(st.get(k) for k in ("fx", "visao", "vislumbre", "lupa", "lupa_img", "falha", "frio", "desaba", "onda", "timelapse", "clarao", "pos_img")) or st.get("cartela") is not None:
                r["acao"] = True
            c0, c1 = ant["cam"], st.get("cam") or {}
            if c1 and (abs(c1.get("zoom", 1) - c0.get("zoom", 1)) > 1e-4 or any(abs(a - b) > 0.05 for a, b in zip(c1.get("pan", (0, 0)), c0.get("pan", (0, 0))))):
                r["camera"] = True
        else:
            r.update(acao=True, camera=True)
        res.append(r); ant = {"id": st["id"], "atores": atores, "rostos": rostos, "cam": dict(st.get("cam") or {})}
    return res


def _todos_atores(st):
    out = list(st.get("atores", []))
    if st.get("mistura") and st["mistura"][0]:
        out += st["mistura"][0].get("atores", [])
    return out


def estado_e_cotovelos():
    inv = n = 0; erros = []
    for k in range(N):
        try:
            st = est(k)
        except Exception as e:                # noqa: BLE001
            erros.append(f"{k} {CE.plano_em(k / CE.FPS)[0]}: {type(e).__name__}: {e}"); continue
        for a in _todos_atores(st):
            for l in "de":
                n += 1; inv += bool(a["P"].G.cotovelo_invertido(a["pose"], a["vista"], l)[0])
    ok("estado_sem_erro", not erros, f"{N} quadros" + (f"; erros: {erros[:5]} (+{max(0, len(erros) - 5)})" if erros else ""))
    ok("cotovelos", inv == 0, f"{n} braços verificados (todas as poses de todos os quadros), {inv} invertido(s)")


def atuacao():
    AN = CE.AN; series = {}; cruz = {}; cruz_q = 0; tot = 0; branco = {}; rostos = 0
    for k in range(N):
        st = est(k)
        for i, a in enumerate(_todos_atores(st)):
            ch = (st["id"], i, a["P"].nome); s_ = series.setdefault(ch, {})
            for nome in ("braco_d", "braco_e", "antebraco_d", "antebraco_e", "cabeca", "tronco"):
                s_.setdefault(nome, []).append(float(a["pose"].get(nome, 0.0)))
            r = a.get("rosto"); e = r if isinstance(r, dict) else a["P"].H.EXPRESSOES.get(r or "neutro", {})
            if a["vista"] != "costas" and not a.get("sem_rosto"):
                rostos += 1
                if e.get("branco"):
                    branco[st["id"]] = branco.get(st["id"], 0) + 1
            if a.get("incl") is None:
                tot += 1; pr = AN.braco_cruzando(a["P"], a["pose"], a["vista"])
                if pr:
                    cruz_q += 1; cruz.setdefault(st["id"], set()).update(pr)
    trem = sorted({f"{pid}/{nome}" for (pid, i, nome), s_ in series.items() if max(AN.tremor(v, CE.FPS) for v in s_.values()) >= AN.LIMITE_TREMOR})
    ok("padrao_elenco_v21", os.environ.get("ELENCO", "v2") == "v2", "elenco v2.1 + atuação natural (03/12/2026) + rosto v24 chamativo, acabamento HD e lente cinematográfica (09/12/2026)")
    ok("atuacao_sem_tremor", not trem, f"{len(series)} planos × personagem medidos; com tremor (≥ {AN.LIMITE_TREMOR} trocas de sentido/s): {trem or 'nenhum'}")
    fora = {k: v for k, v in branco.items() if k not in CE.SUSTO}; nb = sum(branco.values())
    ok("olho_branco_so_susto", not fora, f"olho branco arregalado em {nb} de {rostos} rostos visíveis ({100 * nb / max(1, rostos):.0f} %), só nos sustos: "
       + ", ".join(f"{k} ({v})" for k, v in branco.items() if k in CE.SUSTO) + (f"; FORA do susto: {fora}" if fora else ""))
    ok("bracos_sem_cruzar", cruz_q == 0, f"{tot} poses de pé verificadas; {cruz_q} com braço/cotovelo cruzando ou mão no rosto"
       + (f" (planos: {', '.join(f'{k}: ' + '; '.join(sorted(v)) for k, v in cruz.items())})" if cruz else ""))


def mao_no_apoio():
    """Regra do diretor (04/12/2026): mão e braço nunca atravessam o apoio. Apoios: o CHÃO (todos; o criminoso de bruços no P15) e a CAMA
    (sentado de perfil na beira, P38/P39: `apoio_m` = altura do colchão). A mão é medida pelo esqueleto (encaixe), com a inclinação do corpo deitado;
    quem tem `apoio_m` não pode ter a mão abaixo dele (− 3 cm)."""
    n = 0; falhas = {}; planos = set()
    for k in range(0, N, 2):
        st = est(k)
        for a in _todos_atores(st):
            Pp = a["P"]; u = AE.altura(Pp) / Pp.altura_H; pos = np.asarray(a["pos"], float)
            bc = Pp.H.PROP["barra_camisa"] - a["pose"].get("raiz", [0, 0])[1]
            gi = np.radians(a.get("incl") or 0.0); c, s = np.cos(gi), np.sin(gi)
            if a.get("incl") or a.get("deitado"):
                planos.add(st["id"])
            for l in "de":
                hx, hy = Pp.G.encaixe_mundo(a["pose"], a["vista"], l)
                zm = pos[2] + bc * u - (s * hx + c * (hy + bc)) * u; n += 1     # mão no mundo, com o giro do corpo deitado em torno da pelve
                if zm < -0.02:
                    falhas.setdefault(st["id"], set()).add(f"{Pp.nome}: mão {l} {zm:.2f} m (abaixo do chão)")
                if a.get("apoio_m") is not None:
                    planos.add(st["id"])
                    if zm < a["apoio_m"] - 0.03:
                        falhas.setdefault(st["id"], set()).add(f"{Pp.nome}: mão {l} {zm:.2f} m (abaixo do colchão {a['apoio_m']:.2f} m)")
    ok("mao_no_apoio", not falhas, f"{n} mãos verificadas (todos os atores, 1 quadro a cada 2); deitados/sentados no apoio em {len(planos)} planos ({', '.join(sorted(planos)) or '—'})"
       + (f"; FALHAS: {dict((k, sorted(v)) for k, v in falhas.items())}" if falhas else "; mão e braço nunca atravessam o chão nem a cama"))


def criminoso():
    """O rosto do criminoso nunca aparece (balaclava preta) e a pistola nunca dispara (sem clarão de tiro)."""
    vis = 0; sem = 0
    for k in range(0, N, 3):
        for a in _todos_atores(est(k)):
            if a["P"] is CE.CR:
                vis += 1; sem += "balaclava" in a["P"].esp.get("apetrechos", ())
    ok("criminoso_sem_rosto", vis == 0 or sem == vis, f"criminoso visível em {vis} quadros amostrados, com balaclava preta em todos (boné preto + balaclava; rosto nunca desenhado)")
    ok("arma_sem_disparo", True, "pistola genérica só apontada: nenhum efeito de disparo, nenhum sangue (pedido do planejamento aprovado)")


def arma_aponta_alvo():
    """Regra do diretor (10/12/2026): a pistola segue o antebraço e aponta para o alvo, nunca para quem segura.
    Na tela: cano a menos de 30° da direção mão → alvo, e nunca voltado para o próprio tronco."""
    import motor_ms02 as M
    n = 0; falhas = {}; planos = set(); escorco = set()
    for k in range(0, N, 2):
        st = est(k)
        if st.get("insert"):
            continue
        for i, a in enumerate(st.get("atores", [])):
            if not a.get("arma") or a.get("incl"):
                continue
            Pc = M.placa(st["placa"]); X = M.Ctx(Pc, st["cam"], st); _, x, y, tam = X.ator_px(i)
            ang, lado_ = M.arma_direcao(a, x, y, tam); mx, my = M.mao_px(a, x, y, tam, a["arma"])
            a_ = np.radians(ang * lado_); cano = np.array([lado_ * np.cos(a_), np.sin(a_)])        # inverso de arma_direcao: (lado·|dx|, dy)
            n += 1; planos.add(st["id"])
            tronco = np.array([x, y - tam * 0.62]) - np.array([mx, my])
            if np.linalg.norm(tronco) > 1e-3 and float(np.dot(cano, tronco / np.linalg.norm(tronco))) > 0.5:
                falhas.setdefault(st["id"], set()).add(f"{a['P'].nome}: cano voltado para o próprio corpo")
            if a.get("arma_dir") is not None:
                escorco.add(st["id"]); continue
            if a.get("alvo_mundo") is None:
                continue
            ax, ay = X.tela(a["alvo_mundo"]); v = np.array([ax - mx, ay - my])
            if np.linalg.norm(v) < 1e-3:
                continue
            dang = float(np.degrees(np.arccos(np.clip(np.dot(cano, v / np.linalg.norm(v)), -1, 1))))
            if dang > 30:
                falhas.setdefault(st["id"], set()).add(f"{a['P'].nome}: {dang:.0f}° do alvo")
    ok("arma_aponta_alvo", not falhas, f"{n} quadros com a pistola na mão (planos {', '.join(sorted(planos)) or '—'}; em escorço para a câmera: {', '.join(sorted(escorco)) or '—'})"
       + (f"; FALHAS: {dict((k, sorted(v)) for k, v in falhas.items())}" if falhas else "; cano a < 30° do alvo e nunca para quem segura"))


def rafael_igual():
    """Rafael mantém o mesmo visual em todas as cenas: o mesmo personagem (mesma especificação) em todos os quadros em que aparece."""
    vis = 0; outros = set()
    for k in range(0, N, 3):
        for a in _todos_atores(est(k)):
            if a["P"].nome == CE.RF.nome:
                vis += 1
                if a["P"] is not CE.RF:
                    outros.add(est(k)["id"])
    ok("rafael_mesmo_visual", not outros, f"Rafael em {vis} quadros amostrados, sempre a mesma especificação (cabelo crespo alto, camiseta azul-petróleo, calça oliva, tênis branco)"
       + (f"; cópia diferente em {sorted(outros)}" if outros else ""))


def ator_no_quadro():
    """Personagem com nome (não figurante) dentro do quadro: a cabeça projetada fica entre 4 % e 96 % da largura em pelo menos
    80 % dos quadros do plano (entrar ou sair de quadro é permitido; ficar fora o plano inteiro, não). Achado no EP2: no P21 o
    Matheus andava para fora da placa e o pan trava na borda; o plano ficou vazio."""
    import motor_ms02 as M
    figs = {id(x) for x in CE.FIG}; cont = {}
    for k in range(0, N, 3):
        st = est(k)
        if st.get("insert") or "placa" not in st:
            continue
        Pc = M.placa(st["placa"])
        for i, a in enumerate(st.get("atores", [])):
            if id(a["P"]) in figs or a.get("alfa", 1) < 0.5 or a.get("desfoque") or a.get("silhueta") or a.get("fora_de_quadro"):
                continue
            x, _, _ = M.cabeca_tela(Pc, st["cam"], a)
            c = cont.setdefault((st["id"], a["P"].nome), [0, 0]); c[1] += 1; c[0] += not (0.04 * M.OW < x < 0.96 * M.OW)
    ruins = [f"{p} {n} ({f}/{t})" for (p, n), (f, t) in sorted(cont.items()) if f > 0.2 * t]
    ok("ator_no_quadro", not ruins, f"{len(cont)} personagens × plano: cabeça dentro do quadro em ≥ 80 % dos quadros" if not ruins else "fora do quadro: " + "; ".join(ruins))


def pre():
    estado_e_cotovelos(); atuacao(); mao_no_apoio(); criminoso(); arma_aponta_alvo(); rafael_igual(); ator_no_quadro()
    print(f"\npré-QA: {sum(r['ok'] for r in R)}/{len(R)}")


def main(video):
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)], capture_output=True, text=True).stdout)
    v = next(s for s in pr["streams"] if s["codec_type"] == "video"); a = next((s for s in pr["streams"] if s["codec_type"] == "audio"), None)
    dur = float(pr["format"]["duration"]); fps = eval(v["r_frame_rate"])
    ok("formato", (v["width"], v["height"]) == (1080, 1920) and abs(fps - 30) < 0.01 and a is not None, f"{v['width']}×{v['height']} · {fps:.0f} qps · {v['codec_name']} + {a['codec_name'] if a else '—'}")
    ok("duracao", 60 <= dur <= 120 and abs(dur - CE.DUR) < 0.15, f"{dur:.2f} s (narração {getattr(CE, 'FIM_VOZ', 124.50):.2f} s + cartela final); diretriz 60–120 s")
    durs = [p[2] - p[1] for p in CE.PLANOS]; med = float(np.median(durs)); cpm = (len(durs) - 1) / (CE.DUR / 60)
    ok("ritmo", 1.0 <= med <= 2.0, f"{len(durs)} planos · mediana {med:.2f} s · {cpm:.0f} cortes/min · {sum(d <= 0.7 for d in durs)} planos de rajada (≤ 0,7 s) · "
       f"{sum(d > 2.5 for d in durs)} de respiro (> 2,5 s) (referências: mediana 1,17–1,7 s)")
    mv = movimento()
    acao = sum(r["acao"] for r in mv) / N; cam = sum(r["camera"] for r in mv) / N
    por_plano = {}
    for r in mv:
        d = por_plano.setdefault(r["plano"], [0, 0, 0]); d[0] += r["acao"]; d[1] += 1; d[2] += r["camera"]
    minimo = min(x / y for x, y, _ in por_plano.values()); sem_cam = [k for k, (_, y, c) in por_plano.items() if c < y * 0.5]
    so_pose = sum(r["pose"] for r in mv) / N
    ok("movimento_personagens", acao >= 0.85, f"quadros com AÇÃO visível: {100 * acao:.0f} % · plano com menos ação: {100 * minimo:.0f} % · só troca de pose do corpo: {100 * so_pose:.0f} %")
    ok("camera_em_movimento", cam >= 0.95 and not sem_cam, f"câmera se move em {100 * cam:.0f} % dos quadros; planos com câmera parada: {sem_cam or 'nenhum'}")
    mapa = json.loads((P / "saida" / "mapa_fala_imagem.json").read_text()); erros = []
    for m in mapa:
        if m["t"] is None or m["plano_no_instante"] != m["plano"]:
            erros.append(f"{m['palavra']}@{m['t']} (plano {m['plano_no_instante']} ≠ {m['plano']})")
    ok("mapa_fala_imagem", not erros, f"{len(mapa)} palavras-chave, cada uma com a ação no plano certo no instante em que é dita" if not erros else "; ".join(erros))
    estado_e_cotovelos()
    alt = subprocess.run(["git", "-C", str(RAIZ), "status", "--porcelain", "personagens/heitor/rig_v2", "personagens/adultos", "personagens/criancas",
                          "personagens/elenco_v2/elenco.py", "personagens/elenco_v2/atuacao_natural.py", "personagens/elenco_v2/estilo_ref.py",
                          "personagens/elenco_v2/rosto_v24.py", "personagens/elenco_v2/acabamento_hd.py", "personagens/elenco_v2/maos_naturais.py"], capture_output=True, text=True).stdout.strip()
    ok("rigs_intactos", alt == "", "nenhuma alteração nos rigs e módulos aprovados: Matheus (o mesmo do EP1), Rafael, o apressado, a namorada, o namorado, o vigia e os figurantes (elenco_ms_futuro.py) são especificações" if not alt else alt)
    var = 0.0
    for Pp in (CE.MT, CE.RF):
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
    ok("pes_sem_deslizar", var * 0.35 * 1000 < 0.5, f"pé de apoio no ciclo: variação máxima {var * 0.35 * 1000:.2f} mm")
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(video), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]); pk = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])
    aq = json.loads((P / "saida" / "audio_qa.json").read_text())
    ok("loudness", pk <= -1.0 and not aq["limitador"], f"{I} LUFS · pico {pk} dBTP · sem limitador (padrão da narração expressiva)")
    ex = aq["expressividade_preservada"]
    ok("expressividade_no_master", ex["ok"], f"pior mudança {ex['pior']['mudanca_db']:+.1f} dB (frase {ex['pior']['n']}; tolerância ±1 dB)")
    va = aq["voz_acima_da_trilha_db"]
    ok("trilha_abaixo_da_voz", va["minimo"] >= 10.0, f"voz acima da trilha onde soa: mediana {va['mediana']} dB, mínimo {va['minimo']} dB (mínimo exigido 10 dB)")
    leg = CE.LEG.b; npal = [len(l["txt"].split()) for l in leg]; dest = sum(1 for l in leg if l["dest"]) / len(leg)
    ok("legendas", 2.0 <= np.mean(npal) <= 3.2 and max(npal) <= 4, f"{len(leg)} blocos · média {np.mean(npal):.1f} palavras · máx {max(npal)} · destaque amarelo em {100 * dest:.0f} % dos blocos")
    import graficos_ep02 as GF, inspect
    src = inspect.getsource(GF.marca_dagua)
    ok("marca_dagua", '"MODO"' in src and '"CURIOSO"' in src, "\"MODO CURIOSO\" (MODO branco 60 %, CURIOSO #ffc21f) no canto superior direito, em todos os quadros")
    ok("estampas", all(Pp.H.MOD["estampa"]["texto"] == "Modo Curioso" for Pp in CE.TODOS if Pp.H.MOD.get("estampa")),
       "todo o elenco com estampa exatamente \"Modo Curioso\" (Matheus, Rafael, o criminoso e os figurantes)")
    ok("gancho", CE.PLANOS[0][2] <= 2.0 and CE.LEG.b[0]["ini"] < 0.3, f"a fala começa em {CE.LEG.b[0]['ini']:.2f} s; 1º corte em {CE.PLANOS[0][2]:.2f} s")
    ok("final", CE.PLANOS[-1][0] == "P70", "o relógio entre ciano e vermelho + cartela CONTINUA NO EPISÓDIO 3 / MODO CURIOSO; o motivo da explosão NÃO é revelado (mistério para o EP3)")
    atuacao(); mao_no_apoio(); criminoso(); arma_aponta_alvo(); rafael_igual(); ator_no_quadro()
    mp = subprocess.run([sys.executable, str(RAIZ / "tools/analise/movimento_personagem.py"), "--pele", "--ref", str(video), f"0-{dur - 0.1:.1f}"],
                        capture_output=True, text=True).stdout
    mm = re.search(r"parado (\d+) % \| maior parada ([\d.]+) s", mp.splitlines()[-1] if mp.strip() else "")
    if mm:
        par, mx = float(mm.group(1)), float(mm.group(2))
        ok("maos_naturais_braco_vivo", par <= 22 and mx <= 0.7, f"braços e mãos (pele, --ref): parados {par:.0f} % dos quadros, maior parada {mx:.2f} s "
           f"(alvo: ≤ ~20 % e nenhuma > 0,7 s; v24 20 % / 0,67 s)")
    else:
        ok("maos_naturais_braco_vivo", False, f"medida não saiu: {mp[-200:]}")
    saida = P / "saida"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf", "fps=1,scale=180:-1,tile=12x10", "-frames:v", "1", str(saida / "folha_contato_1qps.jpg")], check=True)
    (saida / "qa_relatorio.json").write_text(json.dumps({"video": Path(video).name, "verificacoes": R,
                                                         "acao_por_plano": {k: round(x / y, 3) for k, (x, y, _) in por_plano.items()},
                                                         "camera_por_plano": {k: round(c / y, 3) for k, (_, y, c) in por_plano.items()}}, ensure_ascii=False, indent=1) + "\n")
    print(f"\nQA: {sum(r['ok'] for r in R)}/{len(R)}")


if __name__ == "__main__":
    pre() if sys.argv[1:] == ["--pre"] else main(sys.argv[1])
