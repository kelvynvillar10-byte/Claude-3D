#!/usr/bin/env python3
"""EP04 — áudio: narração do diretor (narracao/edicoes/ep04_narracao/voz_final.wav) + marchinha cômica procedural +
efeitos procedurais ligados às ações + ducking + master −14 LUFS / pico ≤ −1 dBTP. Reaproveita os sintetizadores do EP01/EP02."""
import json, math, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy import signal

P = Path(__file__).resolve().parents[1]; RAIZ = P.parents[1]
sys.path.insert(0, str(RAIZ / "producoes" / "ep02_presente_videogame" / "codigo"))
import audio_ep02 as A2                                                      # noqa: E402  (sintetizadores do EP01/EP02)
SR, db, env, bp, lp, ruido, tom = A2.SR, A2.db, A2.env, A2.bp, A2.lp, A2.ruido, A2.tom
PLANOS = json.loads((P / "saida" / "planos.json").read_text()); DUR = PLANOS[-1]["fim"]; N = int(round(DUR * SR))
rng = np.random.default_rng(41)


def sfx(tipo, d=0.0):
    if tipo == "rasgo":
        n = int(0.35 * SR); return bp(ruido(n), 1500, 7000) * env(n, 0.005, 0.12) * (1 + 0.5 * np.sin(np.arange(n) / SR * 2 * np.pi * 60)) * db(-24)
    if tipo == "buzina":
        n = int(0.7 * SR); t = np.arange(n) / SR
        x = signal.sawtooth(2 * np.pi * 330 * t) + signal.sawtooth(2 * np.pi * 415 * t)
        return lp(x, 2000) * np.minimum(1, t / 0.02) * np.minimum(1, (0.7 - t) / 0.05) * db(-30)
    if tipo == "interruptor":
        n = int(0.06 * SR); return bp(ruido(n), 2000, 6000) * env(n, 0.0005, 0.01) * db(-18)
    if tipo == "impressora":
        n = int(d * SR); t = np.arange(n) / SR
        return bp(ruido(n), 400, 2500) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 9 * t))) * db(-32)
    if tipo == "erro":
        n = int(0.45 * SR); t = np.arange(n) / SR; return signal.square(2 * np.pi * 180 * t) * env(n, 0.005, 0.3) * db(-32)
    if tipo == "descarga":
        n = int(1.2 * SR); t = np.arange(n) / SR
        return bp(ruido(n), 200, 1800) * np.sin(np.pi * t / 1.2) ** 2 * db(-24)
    if tipo == "gole":
        out = np.zeros(int(0.9 * SR))
        for k in range(3):
            x = tom(160 + 30 * k, 0.12, 0.005, 0.05); i = int(k * 0.25 * SR); out[i:i + len(x)] += x
        return out * db(-14)
    if tipo == "trovao":
        n = int(2.0 * SR); t = np.arange(n) / SR; return lp(ruido(n), 300) * env(n, 0.02, 0.8) * db(-12)
    if tipo == "obturador":
        out = np.zeros(int(d * SR))
        for _ in range(int(d * 4)):
            i = int(rng.uniform(0, max(0.01, d - 0.1)) * SR); x = bp(ruido(int(0.04 * SR)), 2500, 8000) * env(int(0.04 * SR), 0.0005, 0.008); out[i:i + len(x)] += x
        return out * db(-20)
    if tipo == "sirene":
        n = int(d * SR); t = np.arange(n) / SR; f = 600 + 250 * np.sign(np.sin(2 * np.pi * 1.2 * t))
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.3) * db(-34)
    if tipo == "registradora":
        return np.concatenate([tom(2100, 0.25, 0.001, 0.1, (1, 0.5)), np.zeros(int(0.05 * SR))]) * db(-20) + 0
    if tipo == "vapor":
        n = int(d * SR); return bp(ruido(n), 3000, 9000) * env(n, 0.05, d * 0.6) * db(-30)
    if tipo == "fanfarra":
        out = np.zeros(int(1.6 * SR))
        for k, (f, dd) in enumerate(((523, 0.18), (659, 0.18), (784, 0.18), (1047, 0.8))):
            n = int(dd * SR); tt = np.arange(n) / SR
            x = lp(signal.sawtooth(2 * np.pi * f * tt) + 0.5 * signal.sawtooth(2 * np.pi * f * 2 * tt), 3000) * env(n, 0.01, dd * 0.9)
            i = int(sum(x_[1] for x_ in ((523, 0.18), (659, 0.18), (784, 0.18))[:k]) * SR); out[i:i + n] += x
        return out * db(-26)
    return A2.sfx(tipo, d)


EVENTOS = [(0.05, "fanfarra", 0), (7.0, "boing", 0), (8.9, "fanfarra", 0), (9.1, "brilho", 0), (14.95, "baque", 0), (15.0, "impacto_grave", 0),
           (17.5, "ding", 0), (21.6, "interruptor", 0), (21.7, "esfria", 1.2), (26.4, "riser", 0.6), (32.1, "moedas", 2.0), (34.8, "vapor", 1.3),
           (36.4, "rasgo", 0), (36.8, "rasgo", 0), (37.2, "rasgo", 0), (40.3, "buzina", 0), (41.9, "boing", 0), (45.6, "interruptor", 0), (46.2, "interruptor", 0),
           (46.8, "interruptor", 0), (47.4, "interruptor", 0), (48.5, "impressora", 1.0), (49.8, "erro", 0), (53.4, "boing", 0), (55.9, "ding", 0),
           (57.9, "brilho", 0), (58.2, "moedas", 0.8), (63.0, "ding", 0), (66.8, "descarga", 0), (67.2, "clique", 0), (73.0, "clique", 0), (74.2, "baque", 0),
           (76.4, "baque", 0), (76.9, "baque", 0), (80.8, "boing", 0), (82.9, "gole", 0), (84.5, "fracasso", 0), (86.6, "trovao", 0), (88.0, "obturador", 1.5),
           (94.9, "whoosh", 0), (95.6, "riser", 2.2), (99.6, "ding", 0), (99.9, "ding", 0), (100.2, "ding", 0), (102.2, "brilho", 0), (105.1, "whoosh", 0),
           (105.6, "whoosh", 0), (106.1, "whoosh", 0), (111.2, "impacto_grave", 0), (112.0, "esfria", 1.0), (115.8, "impacto_grave", 0), (118.0, "sirene", 3.0),
           (123.5, "impacto_grave", 0), (123.7, "fracasso", 0), (125.4, "obturador", 2.0), (132.7, "registradora", 0), (132.8, "moedas", 0.8),
           (135.2, "interruptor", 0), (135.4, "fracasso", 0), (136.8, "brilho", 0)]


def trilha_ep04(dur):
    """Marchinha cômica (Fá maior, 104 BPM): tuba no tempo forte, metais curtos no contratempo, caixa leve."""
    n = int(dur * SR); x = np.zeros(n); bt = 60 / 104
    acordes = [(87.31, 110.0, 130.81), (65.41, 82.41, 98.0), (73.42, 87.31, 110.0), (65.41, 82.41, 98.0)]
    k = 0; tt = 0.0
    while tt < dur:
        ac = acordes[k % 4]
        for b in range(4):
            t0 = tt + b * bt; a0 = int(t0 * SR)
            if a0 >= n:
                break
            m = min(n - a0, int(0.3 * SR)); tm = np.arange(m) / SR
            if b % 2 == 0:   # tuba
                f = ac[0] if b == 0 else ac[0] * 1.5
                x[a0:a0 + m] += lp(signal.sawtooth(2 * np.pi * f * tm), 600) * np.exp(-tm / 0.15) * 0.9
            a1 = int((t0 + bt / 2) * SR); m2 = min(n - a1, int(0.12 * SR))
            if m2 > 0:   # metais no contratempo
                tm2 = np.arange(m2) / SR
                x[a1:a1 + m2] += sum(lp(signal.sawtooth(2 * np.pi * f * 2 * tm2), 2500) for f in ac) * np.exp(-tm2 / 0.06) * 0.18
            mc = min(n - a0, int(0.05 * SR))
            if b in (1, 3) and mc > 0:   # caixa
                x[a0:a0 + mc] += bp(ruido(mc), 1500, 6000) * env(mc, 0.001, 0.02) * 0.25
        tt += 4 * bt; k += 1
    t = np.arange(n) / SR
    g = np.ones(n); g[(t > 104.6) & (t < 117.5)] = 0.6; g[(t > 117.5) & (t < 133.4)] = 0.45   # mais contida na crise e na renúncia
    g = signal.filtfilt(*signal.butter(1, 1.0 / (SR / 2)), g)
    fade = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 1.5)
    return lp(x, 3500) / (np.abs(x).max() + 1e-9) * fade * g * db(-21)


if __name__ == "__main__":
    voz, sr_v = sf.read(RAIZ / "narracao/edicoes/ep04_narracao/voz_final.wav", dtype="float64"); assert sr_v == SR
    voz = voz.mean(1) if voz.ndim > 1 else voz
    pista = np.zeros(N); pista[:min(N, len(voz))] = voz[:N]
    ef = np.zeros((N, 2)); eventos = list(EVENTOS)
    for p in PLANOS[1:]:
        eventos.append((max(0.0, p["ini"] - (0.12 if p["entrada"] == "chicote" else 0.0)), {"chicote": "whoosh", "flash": "impacto_grave"}.get(p["entrada"], "pop"), 0.25))
    for t0, tipo, d in eventos:
        x = sfx(tipo, d); i = int(t0 * SR)
        if i >= N or x is None:
            continue
        x = x[:N - i]; pan = {"whoosh": (1.0, 0.7), "buzina": (0.7, 1.0), "obturador": (0.9, 1.0)}.get(tipo, (1.0, 1.0))
        ef[i:i + len(x), 0] += x * pan[0]; ef[i:i + len(x), 1] += x * pan[1]
    musica = trilha_ep04(DUR) + A2.ns["ambiente"](DUR)
    e = np.sqrt(np.convolve(pista ** 2, np.ones(int(0.05 * SR)) / int(0.05 * SR), "same"))
    b_, a_ = signal.butter(1, 4.0 / (SR / 2)); g = signal.filtfilt(b_, a_, np.where(e > 0.01, db(-9), 1.0))
    mix = np.stack([pista] * 2, 1) + np.stack([musica * g] * 2, 1) + ef
    saida = P / "saida"; saida.mkdir(exist_ok=True); bruto = P / "_cache" / "mix_bruto.wav"; bruto.parent.mkdir(exist_ok=True)
    sf.write(bruto, mix.astype(np.float32), SR, subtype="FLOAT")
    ganho = -14.0 - A2.ns["medir"](bruto)[0]
    for _ in range(4):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(bruto), "-af",
                        f"volume={ganho:.3f}dB,aresample=192000:resampler=soxr,alimiter=limit=0.84:attack=3:release=60:level=disabled:latency=1,aresample=48000:resampler=soxr",
                        "-c:a", "pcm_s24le", str(saida / "mix.wav")], check=True)
        I, pico, lra = A2.ns["medir"](saida / "mix.wav")
        if abs(I + 14.0) < 0.15:
            break
        ganho += -14.0 - I
    (saida / "sfx.json").write_text(json.dumps([dict(t=round(a, 3), tipo=b, dur=c) for a, b, c in sorted(eventos)], ensure_ascii=False, indent=1) + "\n")
    print(f"master: {I} LUFS · pico {pico} dBTP · LRA {lra} LU · {len(eventos)} efeitos")
