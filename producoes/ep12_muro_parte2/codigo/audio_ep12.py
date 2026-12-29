#!/usr/bin/env python3
"""EP12 "a cidade dividida por um muro, Parte 2" — áudio no padrão da narração expressiva (motor do EP10).
- Voz: narracao/edicoes/ep12_narracao/voz_final.wav (ElevenLabs, voz do diretor), sem compressão e sem equalização.
- Trilha procedural de fundo (o diretor pediu no EP10 "um toque de fundo sem atrapalhar a narração"), por trechos:
  - a revelação na sala (A01–K19): suspense em Ré menor, grave sustentado, piano em notas soltas, coração no "paralisado";
  - o plano do Sebastião (H13–L24): o mesmo suspense, mais sombrio (meio tom abaixo no grave, trêmulo);
  - a fuga (M25–O31): pulso de corrida (graves a 128 BPM, caixa abafada), sem melodia;
  - a revelação na rua (P32–Q37): tensão que sobe (riser) até "VIDA";
  - o silêncio (R38–T43): a música PARA no "silêncio"; volta só um grave baixinho no medo do Sebastião;
  - o muro cai (U44–U45): estrondo; a união (U46–W51): Dó maior quente, caixinha de música em maior (o motivo do EP10);
  - a moral e o convite (W51–FIM): suave, leve.
  Abaixa 12 dB sob a voz (ducking), como no EP10.
- Efeitos procedurais ligados às ações, baixos.
- Master SEM limitador: o ganho é o maior que deixa o pico verdadeiro em −1,0 dBTP (no máximo −14 LUFS).
- QA "expressividade_preservada" medido no master (±1 dB por frase) e "emoção dirigida" já vem da narração tratada."""
import json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy import signal

P = Path(__file__).resolve().parents[1]; RAIZ = P.parents[1]
for sub in ("producoes/ep02_presente_videogame/codigo", "producoes/ep04_presidente_economico/codigo", "producoes/ep09_dias_de_vida/codigo",
            "producoes/ep10_muro/codigo", "narracao/pos"):
    sys.path.insert(0, str(RAIZ / sub))
import audio_ep02 as A2, audio_ep04 as A4                                      # noqa: E402
SR, db, env, bp, lp, ruido = A2.SR, A2.db, A2.env, A2.bp, A2.lp, A2.ruido
PLANOS = json.loads((P / "saida" / "planos.json").read_text()); DUR = PLANOS[-1]["fim"]; N = int(round(DUR * SR))
INI = {p["id"]: p["ini"] for p in PLANOS}
NARR = RAIZ / "narracao/edicoes/ep12_narracao"
PAL = json.loads((NARR / "voz_palavras.json").read_text()); PAL = PAL["palavras"] if isinstance(PAL, dict) else PAL
FRASES = json.loads((NARR / "direcao_edicao.json").read_text())["frases"]
rng = np.random.default_rng(1212)


def w(pal, perto):
    c = [p for p in PAL if p["w"].lower().strip('.,!?…":') == pal.lower()]
    return min(c, key=lambda p: abs(p["ini"] - perto))


VILAO = INI["H13"]; FUGA = INI["M25"]; RUA = INI["P32"]; VIDA = w("vida", 95.47)["fim"]
SILENCIO = w("silêncio", 98.41)["ini"]; MEDO = INI["T43"]; QUEDA = INI["U44"]; UNIAO = INI["U46"]; MORAL = INI["W51"]; CONVITE = INI["X53"]


def sfx(tipo, d=0.0):
    if tipo == "rangido":         # porta de chapa abrindo
        n = int(0.9 * SR); t = np.arange(n) / SR; f = 420 + 160 * np.sin(2 * np.pi * 1.3 * t)
        return bp(signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * ruido(n)), 500, 3000) * env(n, 0.05, 0.3) * db(-30)
    if tipo == "cravada":         # a ponta da cenoura entrando no concreto
        n = int(0.45 * SR); t = np.arange(n) / SR; x = bp(ruido(n), 700, 5000) * np.exp(-t / 0.018)
        x += 0.7 * np.sin(2 * np.pi * (140 - 60 * t) * t) * np.exp(-t / 0.05)
        return x * db(-26)
    if tipo == "degraus":         # descendo a escada de ouro correndo
        n = int(d * SR); x = np.zeros(n); f = 3.4
        for k in range(int(d * f)):
            i = int(k / f * SR); m = min(n - i, int(0.2 * SR))
            if m > 0:
                tt = np.arange(m) / SR; x[i:i + m] += (lp(ruido(m), 1200) * np.exp(-tt / 0.02) + 0.25 * np.sin(2 * np.pi * 880 * tt) * np.exp(-tt / 0.1))
        return x * db(-30)
    if tipo == "corrida":         # passos rápidos (rua, nuvens)
        n = int(d * SR); x = np.zeros(n); f = 3.2
        for k in range(int(d * f)):
            i = int(k / f * SR); m = min(n - i, int(0.12 * SR))
            if m > 0:
                tt = np.arange(m) / SR; x[i:i + m] += lp(ruido(m), 900) * np.exp(-tt / 0.025) * (1.0 if k % 2 else 0.8)
        return x * db(-29)
    if tipo == "coracao":
        n = int(d * SR); x = np.zeros(n)
        for k in range(int(d * 1.3)):
            for dd, a in ((0.0, 1.0), (0.2, 0.6)):
                i = int((k / 1.3 + dd) * SR); m = min(n - i, int(0.12 * SR))
                if m > 0:
                    tt = np.arange(m) / SR; x[i:i + m] += np.sin(2 * np.pi * 55 * tt) * np.exp(-tt / 0.04) * a
        return lp(x, 200) * db(-20)
    if tipo == "murmurio":        # a multidão (sem palavras): ruído de vozes filtrado, ondulando
        n = int(d * SR); t = np.arange(n) / SR
        x = sum(bp(ruido(n), 250 + 120 * k, 900 + 200 * k) * (0.6 + 0.4 * np.sin(2 * np.pi * (0.7 + 0.3 * k) * t + k)) for k in range(3))
        return x * env(n, 0.4, 0.6) * db(-36)
    if tipo == "estrondo":        # o muro desabando: grave longo + entulho caindo
        n = int(3.2 * SR); t = np.arange(n) / SR
        x = lp(ruido(n), 160) * np.exp(-t / 1.1) * 2.0 + 0.8 * np.sin(2 * np.pi * (48 - 10 * t) * t) * np.exp(-t / 0.8)
        for k in range(40):
            i = int(rng.uniform(0.1, 2.6) * SR); m = min(n - i, int(0.05 * SR))
            if m > 0:
                x[i:i + m] += 0.3 * bp(ruido(m), 600, 4000) * env(m, 0.001, 0.03) * np.exp(-i / SR / 1.5)
        return x * db(-16)
    if tipo == "rachar":          # o concreto rachando (estalos)
        n = int(d * SR); x = np.zeros(n)
        for k in range(int(d * 9)):
            i = int(rng.uniform(0, d) * SR); m = min(n - i, int(0.03 * SR))
            if m > 0:
                x[i:i + m] += bp(ruido(m), 1200, 6000) * env(m, 0.0005, 0.02) * rng.uniform(0.4, 1.0)
        return (x + lp(ruido(n), 120) * 0.3 * np.linspace(0.2, 1, n)) * db(-24)
    if tipo == "aplausos":
        n = int(d * SR); x = np.zeros(n)
        for k in range(int(d * 60)):
            i = int(rng.uniform(0, d) * SR); m = min(n - i, int(0.015 * SR))
            if m > 0:
                x[i:i + m] += bp(ruido(m), 1000, 5000) * env(m, 0.0005, 0.01)
        return x * env(n, 0.3, 0.8) * db(-30)
    if tipo == "suspiro":
        n = int(0.8 * SR); return bp(ruido(n), 200, 900) * env(n, 0.2, 0.5) * db(-34)
    return A2.sfx(tipo, d) if tipo in ("pop", "whoosh", "impacto_grave", "riser", "passos", "brilho", "ding", "clique", "moedas", "motor",
                                      "relogio", "passaros", "boing", "baque") else A4.sfx(tipo, d)


def eventos():
    I = INI
    E = [(w("xícara", 9.33)["ini"] + 0.3, "gole", 0), (w("sebastião", 11.23)["ini"], "impacto_grave", 0),
         (w("porta", 15.81)["ini"] + 0.1, "rangido", 0), (I["D07"], "coracao", I["E08"] - I["D07"]),
         (w("risada", 36.51)["ini"], "brilho", 0), (w("rico", 43.41)["ini"], "moedas", 0), (w("pobre", 44.42)["ini"], "baque", 0),
         (w("controlava", 47.65)["ini"], "riser", 1.2), (w("mansão", 53.41)["ini"], "brilho", 0), (w("escada", 54.17)["ini"], "brilho", 0),
         (w("sustentados", 56.67)["ini"], "moedas", 0), (w("moradores", 60.35)["ini"], "moedas", 0),
         (w("revoltado", 61.40)["ini"], "impacto_grave", 0), (I["M26"] + 0.4, "corrida", I["N27"] - I["M26"] - 0.4),
         (I["N27"], "degraus", I["N28"] - I["N27"]), (I["N28"], "corrida", I["N29"] - I["N28"]), (I["O30"], "corrida", I["O31"] - I["O30"]),
         (w("acordem", 76.44)["ini"] - 0.05, "impacto_grave", 0), (I["P32"], "murmurio", I["R38"] - I["P32"]),
         (w("sebastião", 87.13)["ini"], "impacto_grave", 0), (w("iguais", 91.15)["ini"], "ding", 0), (w("vida", 95.47)["ini"], "rasgo", 0),
         (w("chorar", 100.39)["ini"], "suspiro", 0), (w("apareceu", 104.25)["ini"] - 0.2, "rangido", 0),
         (I["S42"], "murmurio", I["T43"] - I["S42"]), (I["T43"], "coracao", I["U44"] - I["T43"]),
         (w("derrubar", 113.73)["ini"] - 0.3, "rachar", I["U45"] - w("derrubar", 113.73)["ini"] + 0.3), (I["U45"], "estrondo", 0),
         (I["U46"] + 0.3, "aplausos", I["V48"] - I["U46"]), (I["U47"], "pop", 0.2), (I["V49"], "aplausos", I["V50"] - I["V49"]),
         (I["V50"] + 0.05, "whoosh", 0.3), (I["W52"] + 0.6, "baque", 0), (CONVITE + 0.3, "pop", 0.2), (I["FIM"] + 0.1, "brilho", 0)]
    t, f = I["N29"] + 0.1, I["O30"]          # uma cravada a cada golpe da cenoura (Escalada do N29: t0 0,1 s, a cada 0,34 s)
    while t < f - 0.05:
        E.append((t, "cravada", 0)); t += 0.34
    return E


def _nota(f, d, dec=0.6, harm=((1, 1.0), (2, 0.25), (3, 0.08))):
    n = int(d * SR); t = np.arange(n) / SR
    return sum(a * np.sin(2 * np.pi * f * h * t) for h, a in harm) * np.exp(-t / dec) * np.minimum(1, t / 0.004)


def _poe(x, y, t0):
    i = int(t0 * SR)
    if i >= len(x) or i < 0:
        return
    m = min(len(y), len(x) - i); x[i:i + m] += y[:m]


def _sec(t):
    if t < VILAO:
        return "sala"
    if t < FUGA:
        return "vilao"
    if t < RUA:
        return "fuga"
    if t < SILENCIO:
        return "rua"
    if t < QUEDA:
        return "silencio"
    if t < UNIAO:
        return "queda"
    if t < MORAL:
        return "uniao"
    return "moral" if t < CONVITE - 0.2 else "leve"


def trilha(dur):
    n = int(dur * SR); x = np.zeros(n); tt_ = np.arange(n) / SR
    hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)
    # 1) suspense (sala + vilão): grave de Ré sustentado, quinta, trêmulo agudo; piano em notas soltas
    a1 = int(FUGA * SR); tm = tt_[:a1]
    gr = np.where(tm < VILAO, hz(38), hz(37))
    fase = 2 * np.pi * np.cumsum(gr) / SR
    sus = (np.sin(fase) + 0.4 * np.sin(1.5 * fase)) * 0.3
    sus += np.sin(2 * np.pi * hz(74) * tm) * (0.5 + 0.5 * np.sin(2 * np.pi * np.where(tm < VILAO, 5, 8) * tm)) * 0.05 * np.minimum(1, tm / 4)
    x[:a1] += sus * np.minimum(1, tm / 1.2) * np.minimum(1, (FUGA - tm) / 0.3)
    notas = [74, 72, 69, 70, 69, 65, 67, 62]; tj = 1.0; j = 0
    while tj < FUGA - 1.0:
        _poe(x, _nota(hz(notas[j % len(notas)] - (1 if tj > VILAO else 0)), 1.6, 0.7) * 0.09, tj); tj += 1.85; j += 1
    # 2) fuga: pulso grave a 128 BPM e caixa abafada
    bt = 60 / 128; t = FUGA
    while t < RUA - 0.1:
        _poe(x, _nota(hz(38), 0.3, 0.1, ((1, 1.0), (2, 0.3))) * 0.5, t)
        _poe(x, lp(ruido(int(0.12 * SR)), 2500) * np.exp(-np.arange(int(0.12 * SR)) / SR / 0.03) * 0.18, t + bt)
        _poe(x, _nota(hz(50), 0.2, 0.06) * 0.2, t + bt / 2)
        t += 2 * bt
    # 3) a rua: tensão subindo até "VIDA" (cluster que cresce) e corte seco
    a0, a1 = int(RUA * SR), int(VIDA * SR); tm = np.arange(a1 - a0) / SR; L = len(tm) / SR
    cl_ = sum(np.sin(2 * np.pi * hz(f) * tm * (1 + 0.04 * tm / L)) for f in (50, 57, 62, 63)) * 0.08
    x[a0:a1] += cl_ * (0.2 + 0.8 * (tm / L) ** 2) * np.minimum(1, tm / 0.5)
    # 4) silêncio: nada; no medo do Sebastião, só um grave baixinho
    a0, a1 = int(MEDO * SR), int(QUEDA * SR); tm = np.arange(a1 - a0) / SR
    x[a0:a1] += np.sin(2 * np.pi * hz(33) * tm) * 0.25 * np.minimum(1, tm / 0.6)
    # 5) a queda: tensão curta subindo
    a0, a1 = int(QUEDA * SR), int(UNIAO * SR); tm = np.arange(a1 - a0) / SR; L = max(0.1, len(tm) / SR)
    x[a0:a1] += np.sin(2 * np.pi * hz(45) * tm * (1 + 0.5 * tm / L)) * 0.2 * (tm / L)
    # 6) união e moral: Dó maior quente (C F Am G), caixinha em maior; o convite leve
    bt = 60 / 84; t = UNIAO; k = 0
    prog = [(60, 64, 67), (65, 69, 72), (57, 60, 64), (55, 59, 62)]
    motivo = [(76, 1), (79, 0.5), (77, 0.5), (76, 1), (74, 0.5), (72, 0.5), (74, 1), (76, 1)]
    while t < dur:
        sec = _sec(t); ac = prog[k % 4]; dur_c = 4 * bt
        b0 = int(t * SR); m = min(n - b0, int(dur_c * SR))
        if m > 0:
            tm = np.arange(m) / SR
            pad = sum(np.sin(2 * np.pi * hz(f) * tm) + 0.25 * np.sin(2 * np.pi * hz(f) * 2 * tm) for f in ac)
            x[b0:b0 + m] += pad * np.minimum(1, tm / 0.5) * np.minimum(1, (m / SR - tm) / 0.5) * (0.12 if sec == "uniao" else 0.08)
        for b in (0, 2):
            _poe(x, _nota(hz(ac[0] - 12), 0.7, 0.18, ((1, 1.0), (2, 0.4))) * 0.5, t + b * bt)
        if sec == "uniao" or (sec == "moral" and k % 2 == 0):
            p = 0.0
            for (mi, dd) in motivo:
                _poe(x, _nota(hz(mi + 12), 1.2, 0.45, ((1, 1.0), (3, 0.12), (5.04, 0.05))) * 0.2, t + p * bt); p += dd
        if sec == "leve":
            for j, f in enumerate((ac[0] + 12, ac[1] + 12, ac[2] + 12, ac[1] + 12)):
                _poe(x, _nota(hz(f), 0.4, 0.12, ((1, 1.0), (2, 0.5))) * 0.2, t + j * bt)
        t += dur_c; k += 1
    x[int(VIDA * SR):int(MEDO * SR)] = 0.0          # o silêncio é silêncio
    g = np.interp(tt_, [0, VILAO, FUGA, RUA, VIDA, UNIAO, MORAL, CONVITE, dur], [0.8, 0.9, 1.0, 0.9, 1.0, 1.0, 0.75, 0.85, 0.9])
    fade = np.minimum(1, tt_ / 0.8) * np.minimum(1, (dur - tt_) / 1.2)
    return lp(x, 6000) / (np.abs(x).max() + 1e-9) * fade * g * db(-16.5)


def expressividade_master(voz, mix):
    """Medida do QA da narração (nível = mediana da energia nos quadros com voz, relativo à mediana das frases), no master."""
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
        tp = {"chicote": "whoosh", "flash": "impacto_grave", "crash": "whoosh"}.get(p["entrada"], "pop")
        ev.append((max(0.0, p["ini"] - (0.12 if p["entrada"] in ("chicote", "crash") else 0.0)), tp, 0.25))
    for t0, tipo, d in ev:
        x = sfx(tipo, d) * (db(-6) if (tipo == "pop" and d == 0.25) or (tipo == "whoosh" and d == 0.25) else 1.0)
        i = int(t0 * SR)
        if i >= N or x is None:
            continue
        x = x[:N - i]; pan = {"whoosh": (1.0, 0.7), "passos": (0.9, 1.0), "corrida": (0.9, 1.0)}.get(tipo, (1.0, 1.0))
        ef[i:i + len(x), 0] += x * pan[0]; ef[i:i + len(x), 1] += x * pan[1]
    musica = trilha(DUR) + A2.ns["ambiente"](DUR)
    musica = np.pad(musica, (0, max(0, N - len(musica))))[:N]
    e = np.sqrt(np.convolve(pista ** 2, np.ones(int(0.05 * SR)) / int(0.05 * SR), "same"))
    b_, a_ = signal.butter(1, 4.0 / (SR / 2)); g = signal.filtfilt(b_, a_, np.where(e > 0.01, db(-12), 1.0))
    ge = signal.filtfilt(b_, a_, np.where(e > 0.01, db(-5), 1.0))
    mix = np.stack([pista] * 2, 1) + np.stack([musica * g] * 2, 1) + ef * ge[:, None]
    saida = P / "saida"; saida.mkdir(exist_ok=True); bruto = P / "_cache" / "mix_bruto.wav"; bruto.parent.mkdir(exist_ok=True)
    sf.write(bruto, mix.astype(np.float32), SR, subtype="FLOAT")
    I0, pico0, _ = A2.ns["medir"](bruto)
    ganho = min(-14.0 - I0, -1.0 - pico0)              # sem limitador: o pico verdadeiro manda
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(bruto), "-af", f"volume={ganho:.3f}dB", "-c:a", "pcm_s24le", str(saida / "mix.wav")], check=True)
    I, pico, lra = A2.ns["medir"](saida / "mix.wav")
    m, _ = sf.read(saida / "mix.wav", dtype="float64")
    ex = expressividade_master(pista, m)
    mus = musica * g; dif = []
    for p in PAL:
        a, b = int(p["ini"] * SR), int(p["fim"] * SR)
        sel = e[a:b] > 0.01           # só onde a voz soa (o alinhamento estica palavras curtas sobre a pausa seguinte)
        if b - a >= int(0.1 * SR) and sel.sum() >= int(0.05 * SR):
            dif.append(10 * np.log10((np.mean(pista[a:b][sel] ** 2) + 1e-12) / (np.mean(mus[a:b][sel] ** 2) + 1e-12)))
    rel = dict(master_lufs=I, pico_dbtp=pico, lra_lu=lra, ganho_db=round(ganho, 2), limitador=False, expressividade_preservada=ex,
               voz_acima_da_trilha_db=dict(mediana=round(float(np.median(dif)), 1), minimo=round(float(np.min(dif)), 1)))
    (saida / "audio_qa.json").write_text(json.dumps(rel, ensure_ascii=False, indent=1) + "\n")
    (saida / "sfx.json").write_text(json.dumps([dict(t=round(a, 3), tipo=b, dur=c) for a, b, c in sorted(ev)], ensure_ascii=False, indent=1) + "\n")
    print(f"master: {I} LUFS · pico {pico} dBTP · LRA {lra} LU · {len(ev)} efeitos · expressividade {'OK' if ex['ok'] else 'FALHA'} (pior {ex['pior']}) · "
          f"voz acima da trilha: mediana {rel['voz_acima_da_trilha_db']['mediana']} dB, mínimo {rel['voz_acima_da_trilha_db']['minimo']} dB")
