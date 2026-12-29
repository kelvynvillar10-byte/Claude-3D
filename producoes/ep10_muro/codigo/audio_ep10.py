#!/usr/bin/env python3
"""EP10 "a cidade dividida por um muro" — áudio no padrão da narração expressiva.
- Voz: narracao/edicoes/ep10_narracao/voz_final.wav (ElevenLabs, voz do diretor), sem compressão e sem equalização.
- Trilha procedural, pedido do diretor: "um toque de fundo sem atrapalhar a narração, um toque que combine com o vídeo".
  É uma fábula: caixinha de música em Lá menor (76 BPM) sobre um pad quente e um baixo pizzicato, baixinha.
  - Escada de ouro (K26): sobe para Dó/Fá maior, com arpejo de harpa e brilho agudo.
  - Janela (N34 até "justamente…"): suspense, nota grave sustentada, trêmulo agudo e notas soltas descendo;
    na pausa dramática a música PARA.
  - O segredo (P39): um acorde suave com brilho; o convite (P40) volta leve, em Dó maior.
  - Abaixa 12 dB sob a voz (ducking), mais que no EP09 (10 dB): a trilha fica atrás da fala.
- Efeitos procedurais ligados às ações, baixos.
- Master SEM limitador: o ganho é o maior que deixa o pico verdadeiro em −1,0 dBTP (no máximo −14 LUFS).
- QA "expressividade_preservada" medido no master (±1 dB por frase)."""
import json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy import signal

P = Path(__file__).resolve().parents[1]; RAIZ = P.parents[1]
for sub in ("producoes/ep02_presente_videogame/codigo", "producoes/ep04_presidente_economico/codigo", "producoes/ep09_dias_de_vida/codigo", "narracao/pos"):
    sys.path.insert(0, str(RAIZ / sub))
import audio_ep02 as A2, audio_ep04 as A4                                      # noqa: E402
SR, db, env, bp, lp, ruido, tom = A2.SR, A2.db, A2.env, A2.bp, A2.lp, A2.ruido, A2.tom
PLANOS = json.loads((P / "saida" / "planos.json").read_text()); DUR = PLANOS[-1]["fim"]; N = int(round(DUR * SR))
INI = {p["id"]: p["ini"] for p in PLANOS}
NARR = RAIZ / "narracao/edicoes/ep10_narracao"
PAL = json.loads((NARR / "voz_palavras.json").read_text()); PAL = PAL["palavras"] if isinstance(PAL, dict) else PAL
FRASES = json.loads((NARR / "direcao_edicao.json").read_text())["frases"]
rng = np.random.default_rng(1010)


def w(pal, perto):
    c = [p for p in PAL if p["w"].lower().strip('.,!?…":') == pal.lower()]
    return min(c, key=lambda p: abs(p["ini"] - perto))


OURO = INI["K26"]                       # a escada de ouro: a trilha clareia
JANELA = INI["N34"]                     # suspense
PAUSA = w("justamente", 94.94)["fim"]   # fim de "justamente…": a música para
SEGREDO = INI["P39"]; CONVITE = INI["P40"]


def sfx(tipo, d=0.0):
    if tipo == "rangido":         # porta de chapa abrindo
        n = int(0.9 * SR); t = np.arange(n) / SR; f = 420 + 160 * np.sin(2 * np.pi * 1.3 * t)
        return bp(signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * ruido(n)), 500, 3000) * env(n, 0.05, 0.3) * db(-30)
    if tipo == "porta":           # porta fechando (baque metálico abafado)
        n = int(0.5 * SR); t = np.arange(n) / SR
        return (lp(ruido(n), 500) * np.exp(-t / 0.06) + 0.4 * np.sin(2 * np.pi * 180 * t) * np.exp(-t / 0.12)) * db(-24)
    if tipo == "tique_rapido":    # o relógio girando depressa
        n = int(d * SR); x = np.zeros(n)
        for k in range(int(d * 8)):
            i = int(k / 8 * SR); m = min(n - i, int(0.02 * SR))
            if m > 0:
                x[i:i + m] += bp(ruido(m), 2500 if k % 2 else 1800, 7000) * env(m, 0.0005, 0.01)
        return x * db(-30)
    if tipo == "raspar":          # faca raspando a cenoura
        n = int(d * SR); t = np.arange(n) / SR
        return bp(ruido(n), 2500, 8000) * np.abs(np.sin(2 * np.pi * 3.5 * t)) ** 3 * env(n, 0.02, 0.1) * db(-30)
    if tipo == "toc":             # a ponta da cenoura cravando no muro (d segundos, ritmo da escalada)
        n = int(d * SR); x = np.zeros(n); f = 2.4
        for k in range(int(d * f)):
            i = int(k / f * SR); m = min(n - i, int(0.06 * SR))
            if m > 0:
                tt = np.arange(m) / SR; x[i:i + m] += (bp(ruido(m), 900, 4000) + 0.5 * np.sin(2 * np.pi * 320 * tt)) * np.exp(-tt / 0.015)
        return x * db(-28)
    if tipo == "cravada":         # a ponta da cenoura entrando no concreto: estalo seco + baque grave + lascas caindo
        n = int(0.45 * SR); t = np.arange(n) / SR; x = np.zeros(n)
        x += bp(ruido(n), 700, 5000) * np.exp(-t / 0.018) * 1.0
        x += 0.7 * np.sin(2 * np.pi * (140 - 60 * t) * t) * np.exp(-t / 0.05)
        for k in range(5):
            i = int((0.06 + 0.05 * k) * SR); m = min(n - i, int(0.02 * SR))
            if m > 0:
                x[i:i + m] += 0.25 * bp(ruido(m), 2500, 8000) * env(m, 0.001, 0.012)
        return x * db(-24)
    if tipo == "degraus":         # passos na escada de metal dourado (leve ressonância)
        n = int(d * SR); x = np.zeros(n); f = 1.9
        for k in range(int(d * f)):
            i = int(k / f * SR); m = min(n - i, int(0.25 * SR))
            if m > 0:
                tt = np.arange(m) / SR; x[i:i + m] += (lp(ruido(m), 1200) * np.exp(-tt / 0.02) + 0.25 * np.sin(2 * np.pi * 880 * tt) * np.exp(-tt / 0.12))
        return x * db(-30)
    if tipo == "harpa":           # glissando ascendente de harpa (a escada aparece)
        x = np.zeros(int(2.2 * SR))
        for j, f in enumerate([261.63, 329.63, 392.0, 523.25, 659.25, 783.99, 1046.5, 1318.5, 1568.0, 2093.0]):
            i = int(j * 0.09 * SR); m = len(x) - i; tt = np.arange(m) / SR
            x[i:] += (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt / 0.7) * 0.5
        return x * db(-26)
    if tipo == "coracao":
        n = int(d * SR); x = np.zeros(n)
        for k in range(int(d * 1.15)):
            for dd, a in ((0.0, 1.0), (0.22, 0.6)):
                i = int((k / 1.15 + dd) * SR); m = min(n - i, int(0.12 * SR))
                if m > 0:
                    tt = np.arange(m) / SR; x[i:i + m] += np.sin(2 * np.pi * 55 * tt) * np.exp(-tt / 0.04) * a
        return lp(x, 200) * db(-20)
    if tipo == "vassoura":
        n = int(d * SR); t = np.arange(n) / SR
        return bp(ruido(n), 2000, 7000) * np.abs(np.sin(2 * np.pi * 1.0 * t)) ** 2 * db(-32)
    if tipo == "carimbo":         # a placa de proibido batendo no muro
        n = int(0.4 * SR); t = np.arange(n) / SR
        return (lp(ruido(n), 700) * np.exp(-t / 0.05) + 0.5 * np.sin(2 * np.pi * 90 * t) * np.exp(-t / 0.1)) * db(-20)
    if tipo == "suspiro":         # o "hmm" de desânimo sem voz: um sopro grave
        n = int(0.8 * SR); return bp(ruido(n), 200, 900) * env(n, 0.2, 0.5) * db(-34)
    return A2.sfx(tipo, d) if tipo in ("pop", "whoosh", "impacto_grave", "riser", "passos", "brilho", "ding", "clique", "moedas", "motor",
                                      "relogio", "passaros", "boing", "baque") else A4.sfx(tipo, d)


def eventos():
    I = INI
    E = [(I["A01"] + 0.2, "passaros", 0), (I["B03"], "passos", I["B04"] - I["B03"]), (I["B05"], "passos", 1.2), (I["B06"] + 0.3, "suspiro", 0),
         (w("milionários", 14.68)["ini"], "moedas", 0), (w("mansões", 15.48)["ini"], "brilho", 0), (w("carros", 16.27)["ini"], "motor", 0.9),
         (w("ninguém", 19.61)["ini"] - 0.05, "carimbo", 0), (w("autorização", 22.8)["ini"] + 0.1, "ding", 0), (I["E10"], "passos", I["E11"] - I["E10"]),
         (w("sebastião", 24.82)["ini"], "pop", 0.2), (I["F12"], "passos", 1.8), (w("porta", 28.29)["ini"] - 0.25, "rangido", 0),
         (w("desaparecia", 28.94)["ini"] + 0.9, "porta", 0), (w("horas", 29.8)["ini"] - 0.1, "tique_rapido", 1.2),
         (I["G13"] + 0.6, "suspiro", 0), (w("decidiu", 34.0)["ini"], "impacto_grave", 0), (w("cenouras", 37.5)["ini"], "pop", 0.2),
         (I["H16"] + 0.05, "raspar", I["H17"] - I["H16"] - 0.1), (I["H16"] + 0.85, "brilho", 0), 
         (I["H19"] + 0.55, "boing", 0), (I["H19"] + 0.9, "ding", 0), (I["I21"] + 0.3, "pop", 0.2),
         (w("rica", 50.98)["ini"], "erro", 0), (w("mansões", 51.72)["ini"], "erro", 0), (w("carros", 52.68)["ini"], "erro", 0),
         (w("igual", 55.44)["ini"] - 0.1, "ding", 0), (I["J24"], "vassoura", I["K25"] - I["J24"]), (w("percebeu", 64.5)["ini"] + 0.2, "brilho", 0),
         (I["K26"] + 0.1, "riser", 1.6), (w("escada", 68.58)["ini"] - 0.1, "harpa", 0), (w("ouro", 70.36)["ini"], "brilho", 0),
         (I["K27"] + 0.1, "degraus", I["L30"] - I["K27"]), (I["L30"] + 0.2, "brilho", 0), (w("mármore", 81.48)["ini"], "brilho", 0),
         (w("ouro", 82.92)["ini"], "brilho", 0), (I["M33"], "passos", I["N34"] - I["M33"]), (I["N34"], "passos", 1.2),
         (I["N34"] + 1.0, "coracao", PAUSA - I["N34"] - 1.0), (w("perplexo", 90.98)["ini"], "impacto_grave", 0),
         (CONVITE + 0.3, "pop", 0.2), (w("quem", 99.61)["ini"] + 0.3, "ding", 0), (I["FIM"] + 0.1, "brilho", 0)]
    # v2 (pedido do diretor): uma cravada a cada golpe da cenoura, nos mesmos tempos do cenas_ep10 (Escalada de H17 e H18)
    t, f = w("começou", 39.56)["ini"] + 0.02, I["H18"]
    while t < f - 0.05:
        E.append((t, "cravada", 0)); t += 0.56
    t, f = I["H18"] + 0.12, I["H19"]
    while t < f - 0.05:
        E.append((t, "cravada", 0)); t += 0.46
    return E


def _nota(f, d, dec=0.6, harm=((1, 1.0), (2, 0.25), (3, 0.08))):
    n = int(d * SR); t = np.arange(n) / SR
    return sum(a * np.sin(2 * np.pi * f * h * t) for h, a in harm) * np.exp(-t / dec) * np.minimum(1, t / 0.004)


def _poe(x, y, t0):
    i = int(t0 * SR)
    if i >= len(x) or i < 0:
        return
    m = min(len(y), len(x) - i); x[i:i + m] += y[:m]


def trilha(dur):
    n = int(dur * SR); x = np.zeros(n); bt = 60 / 76
    hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)
    fabula = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]             # Am F C G
    ouro = [(60, 64, 67), (65, 69, 72), (57, 60, 64), (55, 59, 62)]               # C F Am G
    leve = [(60, 64, 67), (57, 60, 64), (65, 69, 72), (55, 59, 62)]               # C Am F G
    motivo = [(76, 1), (72, 0.5), (69, 0.5), (71, 1), (72, 0.5), (71, 0.5), (67, 1), (69, 1)]   # caixinha de música (semínimas)
    tt = 0.0; k = 0
    while tt < dur:
        if JANELA - 0.2 <= tt < SEGREDO:      # o suspense é escrito à parte
            tt = SEGREDO if tt < SEGREDO else tt + 4 * bt; k = 0; continue
        sec = "ouro" if OURO - 0.3 <= tt < JANELA else ("leve" if tt >= CONVITE - 0.2 else "fabula")
        ac = {"fabula": fabula, "ouro": ouro, "leve": leve}[sec][k % 4]
        dur_c = 4 * bt
        a0 = int(tt * SR); m = min(n - a0, int(dur_c * SR))
        if m > 0:                                                       # pad quente
            tm = np.arange(m) / SR
            pad = sum(np.sin(2 * np.pi * hz(f) * tm) + 0.25 * np.sin(2 * np.pi * hz(f) * 2 * tm) for f in ac)
            x[a0:a0 + m] += pad * np.minimum(1, tm / 0.6) * np.minimum(1, (m / SR - tm) / 0.6) * (0.10 if sec != "ouro" else 0.13)
        for b in (0, 2):                                                # baixo pizzicato
            _poe(x, _nota(hz(ac[0] - 12), 0.7, 0.18, ((1, 1.0), (2, 0.4))) * 0.55, tt + b * bt)
        if sec == "fabula" and k % 2 == 0:                              # o motivo da caixinha (a cada 2 compassos)
            p = 0.0
            for (mi, dd) in motivo:
                _poe(x, _nota(hz(mi + 12), 1.2, 0.45, ((1, 1.0), (3, 0.12), (5.04, 0.05))) * 0.22, tt + p * bt); p += dd
        if sec == "ouro":                                               # arpejo de harpa subindo e brilho agudo
            for j in range(8):
                f = ac[j % 3] + 12 * (1 + j // 3)
                _poe(x, _nota(hz(f), 1.0, 0.5) * 0.18, tt + j * bt / 2)
            tm = np.arange(m) / SR
            if m > 0:
                x[a0:a0 + m] += np.sin(2 * np.pi * hz(ac[2] + 36) * tm) * (0.5 + 0.5 * np.sin(2 * np.pi * 6 * tm)) * 0.025
        if sec == "leve":                                               # o convite: pizzicato saltitante
            for j, f in enumerate((ac[0] + 12, ac[1] + 12, ac[2] + 12, ac[1] + 12)):
                _poe(x, _nota(hz(f), 0.4, 0.12, ((1, 1.0), (2, 0.5))) * 0.2, tt + j * bt)
        tt += dur_c; k += 1
    # suspense na janela: Lá grave sustentado, trêmulo agudo (Mi) e notas soltas descendo; corta na pausa
    a0, a1 = int((JANELA - 0.2) * SR), int(PAUSA * SR)
    tm = np.arange(a1 - a0) / SR; L = (a1 - a0) / SR
    sus = (np.sin(2 * np.pi * hz(45) * tm) + 0.4 * np.sin(2 * np.pi * hz(57) * tm)) * 0.35
    sus += np.sin(2 * np.pi * hz(76) * tm) * (0.5 + 0.5 * np.sin(2 * np.pi * 7 * tm)) * 0.06 * np.minimum(1, tm / 3)
    x[a0:a1] += sus * np.minimum(1, tm / 0.8) * np.minimum(1, (L - tm) / 0.12) * (0.7 + 0.3 * tm / L)
    for j, mi in enumerate((76, 74, 72, 71, 69, 68)):
        tj = JANELA + 0.4 + j * 1.45
        if tj < PAUSA - 0.4:
            _poe(x, _nota(hz(mi), 1.4, 0.5) * 0.18 * np.minimum(1, (PAUSA - tj) / 1.0), tj)
    x[a1:int(SEGREDO * SR)] = 0.0
    # o segredo: acorde suave com brilho (Lá menor com nona), entra e some antes do convite
    tm = np.arange(int((CONVITE - SEGREDO) * SR)) / SR; Lc = len(tm) / SR
    ch = sum(np.sin(2 * np.pi * hz(f) * tm) for f in (57, 64, 71, 72)) * 0.07 + np.sin(2 * np.pi * hz(88) * tm) * 0.03 * (0.5 + 0.5 * np.sin(2 * np.pi * 5 * tm))
    _poe(x, ch * np.minimum(1, tm / 0.15) * np.minimum(1, (Lc - tm) / 0.5), SEGREDO)
    t = np.arange(n) / SR
    g = np.interp(t, [0, 4, OURO - 0.5, OURO, JANELA - 0.5, JANELA, PAUSA, SEGREDO, CONVITE, dur], [0.75, 0.7, 0.7, 0.95, 0.85, 0.8, 1.0, 0.9, 0.85, 0.9])
    fade = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 1.2)
    return lp(x, 6000) / (np.abs(x).max() + 1e-9) * fade * g * db(-14)


def expressividade_master(voz, mix):
    """A medida do QA da narração (nível = mediana da energia nos quadros com voz, relativo à mediana das frases), feita no master.
    Os quadros com voz são escolhidos na VOZ. Mudança ≤ ±1 dB = expressividade preservada."""
    import audio as AU
    mono = mix.mean(1); o, f_ = [], []
    for fr in FRASES:
        i, j = fr["palavras"]; a, b = int(PAL[i]["ini"] * SR), int(PAL[j]["fim"] * SR)
        ev, em = AU.energia_db(voz[a:b], SR), AU.energia_db(mono[a:b], SR)
        if not len(ev):
            o.append(None); f_.append(None); continue
        sel = ev > ev.max() - 30
        o.append(float(np.median(ev[sel]))); f_.append(float(np.median(em[sel])))
    ok = [k for k in range(len(FRASES)) if o[k] is not None and f_[k] is not None]
    mo = float(np.median([o[k] for k in ok])); mf = float(np.median([f_[k] for k in ok]))
    out = [dict(n=FRASES[k]["n"], rel_voz_db=round(o[k] - mo, 1), rel_master_db=round(f_[k] - mf, 1), mudanca_db=round((f_[k] - mf) - (o[k] - mo), 1)) for k in ok]
    pior = max(out, key=lambda r: abs(r["mudanca_db"]))
    return dict(ok=abs(pior["mudanca_db"]) <= 1.0, pior=pior, frases=out)


if __name__ == "__main__":
    voz, sr_v = sf.read(NARR / "voz_final.wav", dtype="float64"); assert sr_v == SR
    voz = voz.mean(1) if voz.ndim > 1 else voz
    pista = np.zeros(N); pista[:min(N, len(voz))] = voz[:N]
    ef = np.zeros((N, 2)); ev = eventos()
    for p in PLANOS[1:]:
        ev.append((max(0.0, p["ini"] - (0.12 if p["entrada"] == "chicote" else 0.0)), {"chicote": "whoosh", "flash": "impacto_grave"}.get(p["entrada"], "pop"), 0.25))
    for t0, tipo, d in ev:
        if tipo == "pop" and d == 0.25:      # os "pops" de corte ficam bem baixinhos (o diretor pediu fundo que não atrapalhe)
            x = sfx(tipo, d) * db(-6)
        else:
            x = sfx(tipo, d)
        i = int(t0 * SR)
        if i >= N or x is None:
            continue
        x = x[:N - i]; pan = {"whoosh": (1.0, 0.7), "passos": (0.9, 1.0)}.get(tipo, (1.0, 1.0))
        ef[i:i + len(x), 0] += x * pan[0]; ef[i:i + len(x), 1] += x * pan[1]
    musica = trilha(DUR) + A2.ns["ambiente"](DUR)
    e = np.sqrt(np.convolve(pista ** 2, np.ones(int(0.05 * SR)) / int(0.05 * SR), "same"))
    b_, a_ = signal.butter(1, 4.0 / (SR / 2)); g = signal.filtfilt(b_, a_, np.where(e > 0.01, db(-12), 1.0))
    ge = signal.filtfilt(b_, a_, np.where(e > 0.01, db(-5), 1.0))
    mix = np.stack([pista] * 2, 1) + np.stack([musica * g] * 2, 1) + ef * ge[:, None]
    saida = P / "saida"; saida.mkdir(exist_ok=True); bruto = P / "_cache" / "mix_bruto.wav"; bruto.parent.mkdir(exist_ok=True)
    sf.write(bruto, mix.astype(np.float32), SR, subtype="FLOAT")
    sf.write(P / "_cache" / "musica_so.wav", (musica * g).astype(np.float32), SR, subtype="FLOAT")
    I0, pico0, _ = A2.ns["medir"](bruto)
    ganho = min(-14.0 - I0, -1.0 - pico0)              # sem limitador: o pico verdadeiro manda
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(bruto), "-af", f"volume={ganho:.3f}dB", "-c:a", "pcm_s24le", str(saida / "mix.wav")], check=True)
    I, pico, lra = A2.ns["medir"](saida / "mix.wav")
    m, _ = sf.read(saida / "mix.wav", dtype="float64")
    ex = expressividade_master(pista, m)
    # trilha × voz: quanto a música fica abaixo da voz enquanto ele fala (medido nas palavras)
    mus = musica * g; dif = []
    for p in PAL:
        a, b = int(p["ini"] * SR), int(p["fim"] * SR)
        if b - a >= int(0.1 * SR):   # trechos < 0,1 s do alinhamento caem no silêncio entre palavras (−40 dBFS): não medem a fala
            dif.append(10 * np.log10((np.mean(pista[a:b] ** 2) + 1e-12) / (np.mean(mus[a:b] ** 2) + 1e-12)))
    rel = dict(master_lufs=I, pico_dbtp=pico, lra_lu=lra, ganho_db=round(ganho, 2), limitador=False, expressividade_preservada=ex,
               voz_acima_da_trilha_db=dict(mediana=round(float(np.median(dif)), 1), minimo=round(float(np.min(dif)), 1)))
    (saida / "audio_qa.json").write_text(json.dumps(rel, ensure_ascii=False, indent=1) + "\n")
    (saida / "sfx.json").write_text(json.dumps([dict(t=round(a, 3), tipo=b, dur=c) for a, b, c in sorted(ev)], ensure_ascii=False, indent=1) + "\n")
    print(f"master: {I} LUFS · pico {pico} dBTP · LRA {lra} LU · {len(ev)} efeitos · expressividade {'OK' if ex['ok'] else 'FALHA'} (pior {ex['pior']}) · "
          f"voz acima da trilha: mediana {rel['voz_acima_da_trilha_db']['mediana']} dB, mínimo {rel['voz_acima_da_trilha_db']['minimo']} dB")
