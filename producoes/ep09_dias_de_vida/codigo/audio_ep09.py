#!/usr/bin/env python3
"""EP09 "E se você acordasse sabendo quantos dias ainda tem de vida?" — áudio no padrão da narração expressiva.
- Voz: narracao/edicoes/ep09_narracao_eleven/voz_final.wav (ElevenLabs, voz do diretor), sem compressão e sem equalização.
- Trilha procedural:
  - suspense em Ré menor, 72 BPM: pad, pulso grave e um tique-taque de relógio por baixo;
  - fica calorosa (Fá maior, mais lenta, arpejo) a partir daquela noite (J32), quando o Lucas desliga o celular.
- Efeitos procedurais ligados às ações (baixos, por baixo da voz).
- Ducking da trilha sob a voz.
- Master SEM limitador: o ganho é o maior que deixa o pico verdadeiro em −1,0 dBTP (no máximo −14 LUFS).
- QA "expressividade_preservada" medido no master (±1 dB por frase)."""
import json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy import signal

P = Path(__file__).resolve().parents[1]; RAIZ = P.parents[1]
for sub in ("producoes/ep02_presente_videogame/codigo", "producoes/ep04_presidente_economico/codigo", "narracao/pos"):
    sys.path.insert(0, str(RAIZ / sub))
import audio_ep02 as A2, audio_ep04 as A4                                      # noqa: E402
import qa as QN                                                                 # noqa: E402  (narração: _nivel)
SR, db, env, bp, lp, ruido, tom = A2.SR, A2.db, A2.env, A2.bp, A2.lp, A2.ruido, A2.tom
PLANOS = json.loads((P / "saida" / "planos.json").read_text()); DUR = PLANOS[-1]["fim"]; N = int(round(DUR * SR))
INI = {p["id"]: p["ini"] for p in PLANOS}
NARR = RAIZ / "narracao/edicoes/ep09_narracao_eleven"
PAL = json.loads((NARR / "voz_palavras.json").read_text()); PAL = PAL["palavras"] if isinstance(PAL, dict) else PAL
FRASES = json.loads((NARR / "direcao_edicao.json").read_text())["frases"]
rng = np.random.default_rng(99)
VIRADA = INI["J32"]           # a trilha fica calorosa aqui (aquela noite)


def w(pal, perto):
    c = [p["ini"] for p in PAL if p["w"].lower().strip('.,!?…":') == pal.lower()]
    return min(c, key=lambda x: abs(x - perto))


def sfx(tipo, d=0.0):
    if tipo == "ronco":           # ronco cômico: ruído grave modulado, duas vezes
        n = int(2.4 * SR); t = np.arange(n) / SR
        x = lp(ruido(n), 300) * (np.sin(np.pi * (t % 1.2) / 1.2) ** 3) + 0.3 * np.sin(2 * np.pi * 90 * t) * (np.sin(np.pi * (t % 1.2) / 1.2) ** 4)
        return x * db(-22)
    if tipo == "bipes":           # videogame: bipes de 8 bits (sem música de terceiros)
        n = int(d * SR); x = np.zeros(n)
        for k in range(int(d * 6)):
            i = int(k / 6 * SR); m = min(n - i, int(0.07 * SR)); t = np.arange(m) / SR
            x[i:i + m] += signal.square(2 * np.pi * rng.choice([523, 659, 784, 988]) * t) * env(m, 0.002, 0.03) * 0.5
        return lp(x, 3000) * db(-28)
    if tipo == "caixa":           # papelão abrindo: rasgo + tampa
        return A4.sfx("rasgo", 0) * 0.6
    if tipo == "vassoura":        # varrendo: shhh-shhh
        n = int(d * SR); t = np.arange(n) / SR
        return bp(ruido(n), 2000, 7000) * np.abs(np.sin(2 * np.pi * 1.1 * t)) ** 2 * db(-30)
    if tipo == "sacola":
        n = int(0.35 * SR); return bp(ruido(n), 1500, 8000) * env(n, 0.01, 0.15) * db(-28)
    if tipo == "aplausos":
        n = int(d * SR); x = np.zeros(n)
        for _ in range(int(d * 40)):
            i = int(rng.uniform(0, max(0.01, d - 0.1)) * SR); m = int(0.03 * SR)
            x[i:i + m] += bp(ruido(m), 1000, 6000) * env(m, 0.0005, 0.02) * rng.uniform(0.4, 1)
        return x * env(n, 0.1, 0.4) * db(-24)
    if tipo == "queda":           # saquinho caindo no chão
        n = int(0.3 * SR); t = np.arange(n) / SR
        return (bp(ruido(n), 800, 5000) * np.exp(-t / 0.05) + lp(ruido(n), 300) * np.exp(-t / 0.08)) * db(-20)
    if tipo == "risco_disco":     # "arranhão" cômico (o flagra)
        n = int(0.45 * SR); t = np.arange(n) / SR; f = 900 * np.exp(-t * 5) + 120
        return bp(ruido(n), 600, 5000) * (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(n, 0.005, 0.2) * db(-20)
    if tipo == "corrida":         # passos rápidos na calçada
        n = int(d * SR); x = np.zeros(n)
        for k in range(int(d * 5.2)):
            i = int(k / 5.2 * SR); m = min(n - i, int(0.08 * SR)); t = np.arange(m) / SR
            x[i:i + m] += (lp(ruido(m), 900) + 0.4 * np.sin(2 * np.pi * 95 * t)) * np.exp(-t / 0.02)
        return x * db(-22)
    if tipo == "trombone":        # "uó uó uóóó" triste (lento)
        x = []
        for f, dd in ((233, 0.45), (220, 0.45), (208, 0.45), (196, 1.4)):
            n = int(dd * SR); t = np.arange(n) / SR; vib = 1 + 0.012 * np.sin(2 * np.pi * 5.5 * t) * (t > 0.3)
            x.append(lp(signal.sawtooth(2 * np.pi * np.cumsum(f * vib) / SR), 1400) * env(n, 0.03, 0.12))
        return np.concatenate(x) * db(-24)
    if tipo == "pisca":           # "ting" do brilho do clone
        return tom(2093, 0.4, 0.002, 0.35) * db(-24)
    if tipo == "vento_folha":
        n = int(d * SR); t = np.arange(n) / SR
        return bp(ruido(n), 250, 1500) * np.sin(np.pi * t / max(d, 1e-3)) ** 2 * db(-28)
    if tipo == "papel":
        n = int(0.25 * SR); return bp(ruido(n), 2500, 9000) * env(n, 0.005, 0.12) * db(-30)
    if tipo == "tique":           # tique-taque de relógio (d segundos)
        n = int(d * SR); x = np.zeros(n)
        for k in range(int(d)):
            i = int(k * SR); m = min(n - i, int(0.03 * SR))
            if m > 0:
                x[i:i + m] += bp(ruido(m), 2500 if k % 2 else 1800, 7000) * env(m, 0.0005, 0.012)
        return x * db(-26)
    if tipo == "coracao":         # batida de coração (d segundos, 1,2 Hz)
        n = int(d * SR); x = np.zeros(n)
        for k in range(int(d * 1.2)):
            for dd, a in ((0.0, 1.0), (0.22, 0.6)):
                i = int((k / 1.2 + dd) * SR); m = min(n - i, int(0.12 * SR))
                if m > 0:
                    t = np.arange(m) / SR; x[i:i + m] += np.sin(2 * np.pi * 55 * t) * np.exp(-t / 0.04) * a
        return lp(x, 200) * db(-18)
    if tipo == "buzina":
        n = int(0.6 * SR); t = np.arange(n) / SR
        return lp(signal.square(2 * np.pi * 415 * t) + signal.square(2 * np.pi * 523 * t), 2500) * env(n, 0.01, 0.08) * db(-24)
    if tipo == "glitch":          # o número aparecendo: zumbido digital curto
        n = int(0.5 * SR); t = np.arange(n) / SR
        return bp(signal.square(2 * np.pi * (180 + 800 * (t * 7 % 1)) * t), 300, 4000) * env(n, 0.005, 0.2) * db(-24)
    if tipo == "dissolve":        # o número se desfazendo: brilho que sobe
        n = int(1.4 * SR); t = np.arange(n) / SR; f = 600 + 1800 * t
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.05, 0.9) * 0.6 * db(-24) + bp(ruido(n), 4000, 11000) * env(n, 0.1, 0.8) * db(-34)
    if tipo == "agua":            # torneira e água no rosto
        n = int(d * SR); return bp(ruido(n), 800, 6000) * env(n, 0.05, 0.3) * db(-28)
    if tipo == "escrita":         # dedo no vidro embaçado
        n = int(d * SR); t = np.arange(n) / SR
        return bp(ruido(n), 3000, 9000) * (0.5 + 0.5 * np.sin(2 * np.pi * 3.0 * t)) ** 2 * env(n, 0.05, 0.2) * db(-32)
    if tipo == "risadas":
        return A4.sfx("aplausos", d) * 0.0 if False else sfx("aplausos", d) * 0.5
    return A4.sfx(tipo, d)


def eventos():
    E = [(INI["A01"] + 0.2, "passaros", 0), (INI["A02"] + w("exatamente", 2.9) - INI["A02"], "glitch", 0), (INI["B03"] + 0.3, "brilho", 0),
         (w("pior", 8.8), "impacto_grave", 0), (INI["C05"] + 0.1, "passaros", 0), (INI["C06"], "passos", INI["C07"] - INI["C06"]),
         (INI["C07"], "agua", 1.0), (w("número", 17.3), "glitch", 0), (w("vermelho", 17.6), "impacto_grave", 0),
         (w("27", 22.1), "impacto_grave", 0), (w("394", 22.6), "impacto_grave", 0), (INI["D11"], "tique", INI["E12"] - INI["D11"]),
         (INI["E12"] + 0.2, "clique", 0), (INI["E12b"] + 0.2, "clique", 0), (INI["E12b"] + 1.0, "pop", 0.2), (INI["E13"], "passos", 2.0),
         (INI["E13b"] + 0.2, "brilho", 0), (INI["E14b"] + 0.2, "relogio", 0), (INI["F15"], "coracao", INI["F16"] - INI["F15"]),
         (w("trânsito", 45.4), "buzina", 0), (w("besteiras", 46.7), "erro", 0), (INI["F17"] + 1.0, "ding", 0), (INI["F18"], "corrida", INI["F19"] - INI["F18"]),
         (INI["F19"], "passos", INI["F20"] - INI["F19"]), (INI["F20"] + 0.2, "brilho", 0), (INI["G21"], "esfria", 0),
         (INI["G22"], "papel", 0), (INI["G22"] + 1.0, "papel", 0), (INI["G22"] + 2.0, "papel", 0), (INI["G23"], "tique", INI["G24"] - INI["G23"]),
         (INI["H25"], "passos", INI["H26"] - INI["H25"]), (w("3", 64.6), "ding", 0), (INI["H27"] + 0.2, "passaros", 0),
         (w("morrer", 73.3), "impacto_grave", 0), (INI["I30"], "relogio", 0), (INI["J32"] + w("desligou", 87.1) - INI["J32"] + 0.25, "clique", 0),
         (INI["J33"] + 0.2, "brilho", 0), (INI["J35"] + 0.4, "risadas", 1.8), (INI["K36"] + 0.1, "passaros", 0),
         (w("desaparecido", 102.1) - 1.2, "dissolve", 0), (INI["K39"] + 1.5, "escrita", 1.2), (w("quantos", 107.7), "escrita", 1.0),
         (INI["K40"], "escrita", 1.0), (w("viver", 110.5), "escrita", 1.0), (INI["L42"] + 0.2, "glitch", 0), (INI["L43"] + 0.3, "pop", 0.2),
         (INI["L43"] + 0.8, "ding", 0), (INI["FIM"] + 0.1, "brilho", 0)]
    return E


def trilha(dur):
    """Suspense em Ré menor (72 BPM): pad, pulso grave em colcheias lentas e um sino agudo raro; a partir da VIRADA, Fá maior
    mais lenta com arpejo quente (a esperança)."""
    n = int(dur * SR); x = np.zeros(n); bt = 60 / 72
    tenso = [(146.83, 174.61, 220.0), (116.54, 146.83, 174.61), (130.81, 164.81, 196.0), (110.0, 138.59, 164.81)]     # Dm Bb C A
    calor = [(174.61, 220.0, 261.63), (130.81, 164.81, 196.0), (146.83, 174.61, 220.0), (116.54, 146.83, 174.61)]    # F C Dm Bb
    tt = 0.0; k = 0
    while tt < dur:
        cal = tt >= VIRADA - 0.5; ac = (calor if cal else tenso)[k % 4]; b_ = bt * (1.25 if cal else 1.0)
        for b in range(4):
            t0 = tt + b * b_; a0 = int(t0 * SR)
            if a0 >= n:
                break
            m = min(n - a0, int(0.6 * SR)); tm = np.arange(m) / SR
            x[a0:a0 + m] += lp(signal.sawtooth(2 * np.pi * ac[0] / 2 * tm), 300) * np.exp(-tm / 0.3) * (0.4 if cal else 0.6)
            if cal:            # arpejo quente (como um piano)
                for j, f in enumerate(ac):
                    a1 = int((t0 + j * b_ / 3) * SR); m1 = min(n - a1, int(0.9 * SR))
                    if m1 > 0:
                        t1 = np.arange(m1) / SR; x[a1:a1 + m1] += (np.sin(2 * np.pi * f * 2 * t1) + 0.3 * np.sin(2 * np.pi * f * 4 * t1)) * np.exp(-t1 / 0.35) * 0.35
            elif b == 3 and k % 2 == 0:   # sino agudo raro
                a1 = int((t0 + b_ / 2) * SR); m1 = min(n - a1, int(1.2 * SR))
                if m1 > 0:
                    t1 = np.arange(m1) / SR; x[a1:a1 + m1] += np.sin(2 * np.pi * ac[2] * 4 * t1) * np.exp(-t1 / 0.5) * 0.18
        a0 = int(tt * SR); m = min(n - a0, int(4 * b_ * SR))
        if m > 0:
            tm = np.arange(m) / SR
            pad = sum(np.sin(2 * np.pi * f * 2 * tm) + 0.3 * np.sin(2 * np.pi * f * 3 * tm) for f in ac)
            x[a0:a0 + m] += pad * np.minimum(1, tm / 0.5) * np.minimum(1, (m / SR - tm) / 0.5) * (0.12 if cal else 0.1)
        tt += 4 * b_; k += 1
    t = np.arange(n) / SR
    g = np.interp(t, [0, 6, 11.5, INI["C08"], INI["C08"] + 0.5, INI["D10"], 42.7, 52.3, 62.0, 74.2, 83.5, VIRADA - 0.5, VIRADA, INI["K38"], INI["L42"], dur],
                  [0.7, 0.8, 0.6, 0.6, 0.25, 0.7, 0.85, 0.6, 0.75, 0.7, 0.6, 0.5, 0.75, 0.9, 0.8, 0.9])
    fade = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 1.2)
    return lp(x, 5000) / (np.abs(x).max() + 1e-9) * fade * g * db(-20)


def expressividade_master(voz, mix):
    """A medida do QA da narração (nível = mediana da energia nos quadros com voz, relativo à mediana das frases), feita no master.
    Os quadros com voz são escolhidos na VOZ (> máx. − 30 dB da frase): no master, a trilha enche as pausas e a escolha pelo
    próprio master contaria quadros de música como fala. Mudança ≤ ±1 dB = expressividade preservada."""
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
        x = sfx(tipo, d); i = int(t0 * SR)
        if i >= N or x is None:
            continue
        x = x[:N - i]; pan = {"whoosh": (1.0, 0.7), "passos": (0.9, 1.0), "corrida": (1.0, 0.8)}.get(tipo, (1.0, 1.0))
        ef[i:i + len(x), 0] += x * pan[0]; ef[i:i + len(x), 1] += x * pan[1]
    musica = trilha(DUR) + A2.ns["ambiente"](DUR)
    e = np.sqrt(np.convolve(pista ** 2, np.ones(int(0.05 * SR)) / int(0.05 * SR), "same"))
    b_, a_ = signal.butter(1, 4.0 / (SR / 2)); g = signal.filtfilt(b_, a_, np.where(e > 0.01, db(-10), 1.0))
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
    rel = dict(master_lufs=I, pico_dbtp=pico, lra_lu=lra, ganho_db=round(ganho, 2), limitador=False, expressividade_preservada=ex)
    (saida / "audio_qa.json").write_text(json.dumps(rel, ensure_ascii=False, indent=1) + "\n")
    (saida / "sfx.json").write_text(json.dumps([dict(t=round(a, 3), tipo=b, dur=c) for a, b, c in sorted(ev)], ensure_ascii=False, indent=1) + "\n")
    print(f"master: {I} LUFS · pico {pico} dBTP · LRA {lra} LU · {len(ev)} efeitos · expressividade {'OK' if ex['ok'] else 'FALHA'} (pior {ex['pior']})")
