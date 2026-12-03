#!/usr/bin/env python3
"""EP08 "O clone do José" — áudio no padrão da narração expressiva (diretor, 03/12/2026).
- Voz: narracao/edicoes/ep08_narracao/voz_final.wav, sem compressão e sem equalização.
- Trilha procedural:
  - comédia leve em Dó maior, 104 BPM, baixo saltitante + pizzicato;
  - vira Lá menor, lenta, a partir das malas na calçada (o fim triste).
- Efeitos procedurais ligados às ações (todos baixos, por baixo da voz). Reaproveita os sintetizadores do EP01/EP02/EP04.
- Ducking da trilha sob a voz.
- Master SEM limitador (o limitador achatava o grito): o ganho é o maior que deixa o pico verdadeiro em −1,0 dBTP
  (no máximo −14 LUFS).
- QA "expressividade_preservada" medido no master: o nível de cada frase em relação à mediana, voz × master, ±1 dB."""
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
NARR = RAIZ / "narracao/edicoes/ep08_narracao"
PAL = json.loads((NARR / "voz_palavras.json").read_text())
FRASES = json.loads((NARR / "direcao_edicao.json").read_text())["frases"]
rng = np.random.default_rng(88)
VIRADA = INI["R46"]           # a trilha fica triste aqui (as malas na calçada)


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
    return A4.sfx(tipo, d)


def eventos():
    E = [(w("ideia", 4.4), "ding", 0), (INI["B03"] + w("clone", 7.0) - INI["B03"], "brilho", 0), (INI["C04"] + 0.3, "clique", 0), (INI["C04b"] + 0.2, "brilho", 0),
         (INI["C05"] + 0.86, "clique", 0), (INI["C05"] + 0.9, "registradora", 0), (INI["C05"] + 1.0, "moedas", 0), (INI["C06"], "relogio", 0),
         (INI["C07"] + 0.3, "caixa", 0), (INI["C07"] + 0.35, "boing", 0), (INI["D09"] + 0.1, "ding", 0), (INI["D11"], "passos", INI["E12"] - INI["D11"]),
         (INI["E12"] + 0.4, "papel", 0), (INI["E13"] + 0.6, "papel", 0), (INI["E14"] + 0.4, "passos", 1.5), (INI["F15"] + 0.1, "baque", 0),
         (INI["F16"] + 0.1, "ronco", 0), (INI["F17"], "bipes", INI["F18"] - INI["F17"]), (INI["F19"] + 0.3, "brilho", 0),
         (INI["G20"], "papel", 0), (INI["G20"] + 0.4, "papel", 0), (INI["G20"] + 0.8, "papel", 0), (INI["G21"] + 0.3, "progresso", 0),
         (INI["G22"], "aplausos", 1.6), (INI["H23"], "relogio", 0), (INI["H24"] + 0.3, "esfria", 0), (INI["I25"] + 0.6, "erro", 0),
         (w("organizado", 51.9), "ding", 0), (INI["I26"] + 0.2, "brilho", 0), (INI["I27"], "vassoura", INI["I28"] - INI["I27"]), (INI["I28"] + 0.2, "sacola", 0),
         (w("especial", 57.5), "brilho", 0), (INI["J30"], "bipes", INI["K31"] - INI["J30"]), (INI["K31"], "passos", INI["K32"] - INI["K31"]),
         (w("abraçada", 62.8), "risco_disco", 0), (w("abraçada", 62.8) + 0.2, "queda", 0), (INI["K32b"], "impacto_grave", 0), (INI["L33"] + 0.2, "vapor", 0),
         (INI["L34"], "impacto_grave", 0), (INI["L34b"] + 0.1, "baque", 0), (w("trabalha", 73.7), "pop", 0.2), (w("ajuda", 74.6), "pop", 0.2),
         (w("atenção", 76.0), "pop", 0.2), (INI["N37"] + 0.2, "trovao", 0), (INI["N37"] + 0.2, "fracasso", 0), (INI["O39"] + 0.2, "passaros", 0),
         (INI["O40"] + 0.2, "brilho", 0), (INI["O41"] + 0.2, "papel", 0), (INI["O41b"], "impacto_grave", 0), (INI["P42"], "esfria", 0),
         (INI["P43"], "corrida", INI["Q44"] - INI["P43"]), (w("promovido", 99.9), "fanfarra", 0), (w("promovido", 99.9), "aplausos", 1.5),
         (INI["Q44b"], "impacto_grave", 0), (INI["R45"], "passos", INI["R46"] - INI["R45"]), (INI["R46"], "impacto_grave", 0),
         (INI["S47"] + 0.1, "interruptor", 0), (w("escolhi", 109.1) + 0.6, "baque", 0), (INI["T49"], "vento_folha", INI["T50"] - INI["T49"]),
         (w("tranquilo", 118.5), "brilho", 0), (INI["T52b"] + 0.3, "trombone", 0), (w("melhorada", 133.5), "pisca", 0), (INI["FIM"] + 0.1, "brilho", 0)]
    return E


def trilha(dur):
    """Comédia leve (Dó maior, 104 BPM): baixo saltitante + pizzicato + chimbal; a partir da VIRADA, Lá menor lenta e triste."""
    n = int(dur * SR); x = np.zeros(n); bt = 60 / 104
    alegre = [(130.81, 164.81, 196.0), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66), (130.81, 164.81, 196.0)]     # C F G C
    triste = [(110.0, 130.81, 164.81), (87.31, 110.0, 130.81), (98.0, 123.47, 146.83), (82.41, 103.83, 123.47)]       # Am F G E
    tt = 0.0; k = 0
    while tt < dur:
        trist = tt >= VIRADA - 0.5; ac = (triste if trist else alegre)[k % 4]; b_ = bt * (1.6 if trist else 1.0)
        for b in range(4):
            t0 = tt + b * b_; a0 = int(t0 * SR)
            if a0 >= n:
                break
            m = min(n - a0, int(0.35 * SR)); tm = np.arange(m) / SR
            fb = ac[0] / 2 * (1.5 if (b % 2 and not trist) else 1.0)
            x[a0:a0 + m] += lp(signal.sawtooth(2 * np.pi * fb * tm), 500) * np.exp(-tm / (0.25 if trist else 0.12)) * 0.7
            if not trist:      # pizzicato no contratempo + chimbal
                a1 = int((t0 + b_ / 2) * SR); m1 = min(n - a1, int(0.2 * SR))
                if m1 > 0:
                    t1 = np.arange(m1) / SR; f = ac[(b + 1) % 3] * 2
                    x[a1:a1 + m1] += np.sin(2 * np.pi * f * t1) * np.exp(-t1 / 0.06) * 0.5
                    mc = min(m1, int(0.05 * SR)); x[a1:a1 + mc] += bp(ruido(mc), 6000, 11000) * env(mc, 0.001, 0.02) * 0.2
        a0 = int(tt * SR); m = min(n - a0, int(4 * b_ * SR))
        if m > 0:
            tm = np.arange(m) / SR
            pad = sum(np.sin(2 * np.pi * f * 2 * tm) + 0.3 * np.sin(2 * np.pi * f * 4 * tm) for f in ac)
            x[a0:a0 + m] += pad * np.minimum(1, tm / 0.3) * np.minimum(1, (m / SR - tm) / 0.3) * (0.09 if trist else 0.05)
        tt += 4 * b_; k += 1
    t = np.arange(n) / SR
    g = np.interp(t, [0, 9, 30, 43.7, 60.3, 62, 65.3, 70, 77.3, 83.8, 93.8, 98, VIRADA - 0.5, VIRADA, 121.8, 135.4, dur],
                  [0.6, 0.7, 0.9, 0.8, 0.8, 0.0, 0.0, 0.5, 0.5, 0.6, 0.8, 0.9, 0.9, 0.55, 0.7, 0.8, 0.9])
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
