#!/usr/bin/env python3
"""EP07 (Parte 3) — áudio: narração do diretor (narracao/edicoes/ep07_narracao/voz_final.wav) + trilha de aventura procedural
(Ré menor, 112 BPM, a mesma da Parte 2: tensão → criatura → batalha no máximo → vitória → mistério → gancho) +
rugido da criatura (procedural, novo) +
efeitos procedurais ligados às ações (estalos elétricos, raio, tremor, pedras, vento do voo, explosão, energia roxa,
vibração do celular) + ducking + master −14 LUFS / pico ≤ −1 dBTP. Reaproveita os sintetizadores do EP01/EP02/EP04.
Todos os efeitos ficam BAIXOS, por baixo da voz (regra do canal)."""
import json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy import signal

P = Path(__file__).resolve().parents[1]; RAIZ = P.parents[1]
sys.path.insert(0, str(RAIZ / "producoes" / "ep02_presente_videogame" / "codigo"))
sys.path.insert(0, str(RAIZ / "producoes" / "ep04_presidente_economico" / "codigo"))
sys.path.insert(0, str(RAIZ / "producoes" / "ep05_superpoderes" / "codigo"))
import audio_ep02 as A2, audio_ep04 as A4                                      # noqa: E402
SR, db, env, bp, lp, ruido, tom = A2.SR, A2.db, A2.env, A2.bp, A2.lp, A2.ruido, A2.tom
PLANOS = json.loads((P / "saida" / "planos.json").read_text()); DUR = PLANOS[-1]["fim"]; N = int(round(DUR * SR))
INI = {p["id"]: p["ini"] for p in PLANOS}
PAL = json.loads((RAIZ / "narracao/edicoes/ep07_narracao/voz_palavras.json").read_text())
rng = np.random.default_rng(55)


def w(pal, perto):
    c = [p["ini"] for p in PAL if p["w"].lower().strip('.,!?…":') == pal.lower()]
    return min(c, key=lambda x: abs(x - perto))


def sfx(tipo, d=0.0):
    if tipo == "zap":            # estalo elétrico curto
        n = int(0.18 * SR); t = np.arange(n) / SR
        x = bp(ruido(n), 2500, 9000) * (np.sign(np.sin(2 * np.pi * 47 * t)) * 0.5 + 0.5) * env(n, 0.001, 0.08)
        return x * db(-24)
    if tipo == "crepitar":       # arcos elétricos contínuos
        n = int(d * SR); x = np.zeros(n)
        for _ in range(int(d * 22)):
            i = int(rng.uniform(0, max(0.01, d - 0.05)) * SR); m = int(0.02 * SR)
            x[i:i + m] += bp(ruido(m), 3000, 10000) * env(m, 0.0005, 0.01) * rng.uniform(0.4, 1.0)
        return x * env(n, 0.05, 0.2) * db(-26)
    if tipo == "raio":           # descarga: estalo forte + zumbido grave
        n = int(0.8 * SR); t = np.arange(n) / SR
        x = bp(ruido(n), 800, 9000) * np.exp(-t / 0.12) + 0.6 * np.sin(2 * np.pi * 60 * t) * np.exp(-t / 0.4)
        return x * db(-17)
    if tipo == "apaga":          # transformador desligando: zumbido que cai + clique
        n = int(1.2 * SR); t = np.arange(n) / SR
        f = 120 * np.exp(-t * 1.8); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.6) + bp(ruido(n), 1000, 4000) * env(n, 0.001, 0.03)
        return x * db(-22)
    if tipo == "tremor":         # rumor grave do chão
        n = int(d * SR); return lp(ruido(n), 120) * env(n, 0.15, min(0.6, d * 0.4)) * db(-10)
    if tipo == "pedra":          # rocha rachando e subindo
        n = int(0.6 * SR); t = np.arange(n) / SR
        x = lp(ruido(n), 500) * np.exp(-t / 0.25) + bp(ruido(n), 1500, 5000) * env(n, 0.002, 0.05) * 0.6
        return x * db(-16)
    if tipo == "vento":          # voo: sopro que sobe e desce
        n = int(d * SR); t = np.arange(n) / SR
        return bp(ruido(n), 300, 2200) * np.sin(np.pi * t / max(d, 1e-3)) ** 2 * db(-24)
    if tipo == "decola":
        n = int(0.9 * SR); t = np.arange(n) / SR; f = 200 + 900 * t
        return (bp(ruido(n), 400, 4000) * 0.7 + 0.3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(n, 0.02, 0.5) * db(-24)
    if tipo == "explosao":
        n = int(3.0 * SR); t = np.arange(n) / SR
        return (lp(ruido(n), 180) * np.exp(-t / 0.9) * 1.4 + bp(ruido(n), 300, 3000) * np.exp(-t / 0.2)) * db(-9)
    if tipo == "energia":        # zumbido roxo que cresce (riser)
        n = int(d * SR); t = np.arange(n) / SR; f = 90 + 160 * t / max(d, 1e-3)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR) + 0.2 * bp(ruido(n), 2000, 6000)
        return x * np.minimum(1, t / (d * 0.8 + 1e-3)) * np.minimum(1, (d - t) / 0.2) * db(-24)
    if tipo == "vibra":          # celular vibrando
        n = int(d * SR); t = np.arange(n) / SR
        return lp(np.sin(2 * np.pi * 180 * t) * (np.sin(2 * np.pi * 3.0 * t) > 0), 400) * db(-22)
    if tipo == "notifica":
        return np.concatenate([tom(1320, 0.12, 0.002, 0.08), tom(990, 0.25, 0.002, 0.2)]) * db(-22)
    if tipo == "pancada":        # cabeça no teto
        n = int(0.25 * SR); t = np.arange(n) / SR; return (lp(ruido(n), 400) + np.sin(2 * np.pi * 110 * t)) * np.exp(-t / 0.06) * db(-14)
    if tipo == "palmas":
        n = int(0.12 * SR); return bp(ruido(n), 1200, 6000) * env(n, 0.0005, 0.04) * db(-16)
    if tipo == "drone":          # tela preta: grave sustentado
        n = int(d * SR); t = np.arange(n) / SR
        return (np.sin(2 * np.pi * 46 * t) + 0.4 * np.sin(2 * np.pi * 69.3 * t)) * np.minimum(1, t / 0.8) * np.minimum(1, (d - t) / 0.6) * db(-20)
    if tipo == "rugido":         # rugido da criatura: grave com vibrato + ruído filtrado (sintetizado aqui)
        n = int(max(d, 1.2) * SR); t = np.arange(n) / SR; dd = n / SR
        f = 62 + 10 * np.sin(2 * np.pi * 7 * t) + 18 * np.exp(-t / 0.3)
        x = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) * 0.6 + bp(ruido(n), 120, 900) * 0.9
        return lp(x, 1200) * np.minimum(1, t / 0.12) * np.minimum(1, (dd - t) / 0.5) * db(-15)
    return A4.sfx(tipo, d)


def eventos():
    E = []
    D = lambda a, b: INI[b] - INI[a]
    E += [(INI["A01"], "energia", 4.8), (INI["A02h"] + 0.1, "apaga", 0), (INI["A02j"] + 0.1, "apaga", 0), (INI["A03"], "explosao", 0), (INI["A03"] + 0.6, "baque", 0),
          (w("eletricidade", 7.3) + 0.5, "zap", 0), (w("eletricidade", 7.3) + 0.6, "fracasso", 0), (INI["P04"] + 0.3, "tremor", 1.4), (w("terra", 9.9) + 0.3, "fracasso", 0),
          (INI["P05"] + 0.35, "decola", 0), (INI["P05"] + 0.95, "baque", 0), (INI["L21"], "energia", 2.6), (INI["L22"], "drone", 3.2),
          (INI["L22"] + 0.45 * D("L22", "L22b"), "pancada", 0), (INI["L23"], "trovao", 0), (INI["L24"] + 0.1, "raio", 0), (INI["L24"] + 0.2, "tremor", 2.5),
          (INI["L26"] + 0.3, "riser", 2.5), (INI["L27"] + 0.25, "impacto_grave", 0), (INI["C28"], "tremor", 2.4), (w("saiu", 34.65), "rugido", 1.5),
          (w("agarrou", 36.2), "pancada", 0), (w("agarrou", 36.2), "impacto_grave", 0), (INI["G29"], "crepitar", 1.6), (INI["G29"], "energia", 1.6), (INI["G29"] + 0.4, "pedra", 0),
          (INI["C29c"], "brilho", 0), (INI["C30b"], "rugido", 1.4), (INI["C30b"], "tremor", 1.2), (INI["H31b"] + 0.4, "brilho", 0), (INI["H31b"] + 0.4, "crepitar", 1.5),
          (INI["B32"] + 0.3, "raio", 0), (INI["B32"] + 0.3, "crepitar", 1.6), (INI["B32b"], "raio", 0), (INI["B32b"], "impacto_grave", 0),
          (INI["B33"] + 0.65, "pancada", 0), (INI["B33"] + 0.65, "tremor", 1.2), (INI["B33b"], "tremor", 1.5), (INI["B33b"] + 0.1, "pedra", 0), (INI["B33b"] + 0.4, "pedra", 0),
          (INI["B33b"] + 0.7, "pedra", 0), (INI["B34"], "vento", 2.4), (INI["B34b"], "rugido", 1.2), (INI["E35"] + 0.3, "energia", 2.8), (INI["E35b"], "brilho", 0),
          (INI["E36"], "decola", 0), (w("derrotar", 63.8), "explosao", 0), (w("derrotar", 63.8), "impacto_grave", 0), (INI["E36b"], "riser", 1.0), (INI["E36b"] + 0.9, "impacto_grave", 0),
          (INI["E37"] + 0.1, "palmas", 0), (INI["E37"] + 0.35, "palmas", 0), (INI["D38b"], "brilho", 0), (w("ativá-lo", 73.8), "notifica", 0), (INI["D40"], "brilho", 0),
          (INI["D41"], "drone", 3.2), (w("primeira", 90.7) - 0.3, "vibra", 0), (INI["F44"], "impacto_grave", 0)]
    return E


def trilha(dur):
    """Aventura em Ré menor, 112 BPM: baixo pulsando em colcheias, acordes de sintetizador e caixa; intensidade por trecho."""
    n = int(dur * SR); x = np.zeros(n); bt = 60 / 112
    acordes = [(73.42, 87.31, 110.0), (58.27, 73.42, 87.31), (65.41, 82.41, 98.0), (55.0, 69.3, 82.41)]   # Dm  B♭  C  A
    tt = 0.0; k = 0
    while tt < dur:
        ac = acordes[k % 4]
        for b in range(8):   # colcheias
            t0 = tt + b * bt / 2; a0 = int(t0 * SR)
            if a0 >= n:
                break
            m = min(n - a0, int(0.2 * SR)); tm = np.arange(m) / SR
            x[a0:a0 + m] += lp(signal.sawtooth(2 * np.pi * ac[0] * tm), 400) * np.exp(-tm / 0.12) * 0.8
            if b % 4 == 2:
                mc = min(n - a0, int(0.08 * SR)); x[a0:a0 + mc] += bp(ruido(mc), 1500, 7000) * env(mc, 0.001, 0.03) * 0.35
            if b == 0:
                mk = min(n - a0, int(0.25 * SR)); tk = np.arange(mk) / SR
                x[a0:a0 + mk] += np.sin(2 * np.pi * (50 + 60 * np.exp(-tk / 0.04)) * tk) * np.exp(-tk / 0.12) * 0.9
        a0 = int(tt * SR); m = min(n - a0, int(4 * bt * SR))
        if m > 0:
            tm = np.arange(m) / SR
            pad = sum(lp(signal.sawtooth(2 * np.pi * f * 2 * tm) + signal.sawtooth(2 * np.pi * f * 2.006 * tm), 1800) for f in ac)
            x[a0:a0 + m] += pad * np.minimum(1, tm / 0.3) * np.minimum(1, (m / SR - tm) / 0.3) * 0.07
        tt += 4 * bt; k += 1
    t = np.arange(n) / SR
    g = np.interp(t, [0, 4.9, 6, 13.8, 21, 33, 44.4, 49.4, 66, 68, 80.4, 84.3, 89.5, 92, dur], [0.5, 0.6, 0.7, 0.55, 0.7, 1.0, 0.6, 1.0, 0.9, 0.5, 0.6, 0.7, 0.85, 1.0, 1.0])
    fade = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 1.2)
    return lp(x, 4500) / (np.abs(x).max() + 1e-9) * fade * g * db(-20)


if __name__ == "__main__":
    voz, sr_v = sf.read(RAIZ / "narracao/edicoes/ep07_narracao/voz_final.wav", dtype="float64"); assert sr_v == SR
    voz = voz.mean(1) if voz.ndim > 1 else voz
    pista = np.zeros(N); pista[:min(N, len(voz))] = voz[:N]
    ef = np.zeros((N, 2)); ev = eventos()
    for p in PLANOS[1:]:
        ev.append((max(0.0, p["ini"] - (0.12 if p["entrada"] == "chicote" else 0.0)), {"chicote": "whoosh", "flash": "impacto_grave"}.get(p["entrada"], "pop"), 0.25))
    for t0, tipo, d in ev:
        x = sfx(tipo, d); i = int(t0 * SR)
        if i >= N or x is None:
            continue
        x = x[:N - i]; pan = {"whoosh": (1.0, 0.7), "vento": (0.7, 1.0), "passos": (0.9, 1.0)}.get(tipo, (1.0, 1.0))
        ef[i:i + len(x), 0] += x * pan[0]; ef[i:i + len(x), 1] += x * pan[1]
    musica = trilha(DUR) + A2.ns["ambiente"](DUR)
    e = np.sqrt(np.convolve(pista ** 2, np.ones(int(0.05 * SR)) / int(0.05 * SR), "same"))
    b_, a_ = signal.butter(1, 4.0 / (SR / 2)); g = signal.filtfilt(b_, a_, np.where(e > 0.01, db(-9), 1.0))
    ge = signal.filtfilt(b_, a_, np.where(e > 0.01, db(-4), 1.0))   # efeitos também abaixam um pouco sob a voz
    mix = np.stack([pista] * 2, 1) + np.stack([musica * g] * 2, 1) + ef * ge[:, None]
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
    (saida / "sfx.json").write_text(json.dumps([dict(t=round(a, 3), tipo=b, dur=c) for a, b, c in sorted(ev)], ensure_ascii=False, indent=1) + "\n")
    print(f"master: {I} LUFS · pico {pico} dBTP · LRA {lra} LU · {len(ev)} efeitos")
