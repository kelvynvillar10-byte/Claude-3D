#!/usr/bin/env python3
"""Minissérie "E se Matheus pudesse ver o futuro de qualquer pessoa?", EP3: áudio no padrão da narração expressiva.
- Voz: narracao/edicoes/ms_futuro_ep03_narracao/voz_final.wav (ElevenLabs, voz do diretor), sem compressão e sem equalização.
- Trilha procedural de suspense (a mesma família dos EPs 1 e 2), por trechos do planejamento aprovado:
  - a visão não sai da cabeça (P01–P06): grave com trêmulo, pulso lento;
  - a procura e a pergunta (P07–P16): manhã no centro, pulso nervoso baixo e burburinho;
  - o toque diferente (P17–P21): tilintar de vidro mais agudo e frio (anel branco), golpe, mergulho; a visão azul com fogo e gritos;
  - o silêncio (P22 até "Era ele mesmo!"): a música e o fogo cortam de uma vez; só a voz, um tom agudo muito baixo,
    o vidro se recompondo ao contrário (P25), passos ecoando (P26) e o coração no "paralisado" (P27);
  - "Era ele mesmo!" (P28): golpe com vidro rasgando; depois um grave suspenso;
  - a conversa (P33–P48): tema triste e lento em piano procedural (Ré menor);
  - a volta (P49–P52): rachadura de vidro, clarão de saída; a trilha PARA no P53;
  - o sorriso (P55): volta só com uma nota grave e estranha (desafinada);
  - as perguntas e o gancho (P59–P65): grave sombrio, tique do relógio, acorde suspenso e toque final na cartela.
  Abaixa 12 dB sob a voz (ducking).
- Master SEM limitador: o ganho é o maior que deixa o pico verdadeiro em −1,0 dBTP (no máximo −14 LUFS).
- QA "expressividade_preservada" medido no master (±1 dB por frase); a voz fica ≥ 10 dB acima da trilha onde soa."""
import json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy import signal

P = Path(__file__).resolve().parents[1]; RAIZ = P.parents[1]
for sub in ("producoes/ep02_presente_videogame/codigo", "producoes/ep04_presidente_economico/codigo", "producoes/ep09_dias_de_vida/codigo",
            "producoes/ep10_muro/codigo", "producoes/ep12_muro_parte2/codigo", "producoes/ms_futuro_ep01/codigo", "narracao/pos"):
    sys.path.insert(0, str(RAIZ / sub))
import audio_ep02 as A2                                                        # noqa: E402
import audio_ms01 as M1                                                        # noqa: E402
SR, db, env, bp, lp, ruido = A2.SR, A2.db, A2.env, A2.bp, A2.lp, A2.ruido
_nota, _poe, _drone = M1._nota, M1._poe, M1._drone
PLANOS = json.loads((P / "saida" / "planos.json").read_text()); DUR = PLANOS[-1]["fim"]; N = int(round(DUR * SR))
INI = {p["id"]: p["ini"] for p in PLANOS}
NARR = RAIZ / "narracao/edicoes/ms_futuro_ep03_narracao"
PAL = json.loads((NARR / "voz_palavras.json").read_text()); PAL = PAL["palavras"] if isinstance(PAL, dict) else PAL
FRASES = json.loads((NARR / "direcao_edicao.json").read_text())["frases"]
rng = np.random.default_rng(303)


def w(pal, perto):
    c = [p for p in PAL if p["w"].lower().strip('.,!?…":') == pal.lower()]
    return min(c, key=lambda p: abs(p["ini"] - perto))


PROCURA = INI["P07"]; TOQUE = INI["P17"]; VISAO = INI["P20"]; SILENCIO = INI["P22"]; MESMO = INI["P28"]
CONVERSA = INI["P33"]; VOLTA = INI["P49"]; SAIDA = INI["P51"]; PARA = INI["P53"]; SORRISO = w("sorriso", 107.94)["ini"] - 0.1
PERGUNTAS = INI["P59"]; FINAL = INI["P65"]; CARTELA = w("continua", 130.55)["ini"]


def sfx(tipo, d=0.0):
    if tipo == "tilintar_branco":   # o toque diferente: sininhos de vidro mais agudos e frios (anel branco)
        n = int(1.6 * SR); t = np.arange(n) / SR; x = np.zeros(n)
        for k, f in enumerate((3520, 4186, 4699, 5274, 6272)):
            i = int(k * 0.045 * SR); tt = t[:n - i]
            x[i:] += np.sin(2 * np.pi * f * tt * (1 + 0.002 * k)) * np.exp(-tt / (0.5 - 0.06 * k)) * (0.6 - 0.08 * k)
        return x * db(-24)
    if tipo == "vidro_reverso":     # os prédios voltando: estilhaço ao contrário (sobe até um estalo seco)
        a = M1.sfx("vidro", 0)[: int(1.8 * SR)][::-1].copy()
        return a * np.minimum(1, np.arange(len(a)) / (0.6 * SR)) * db(-3)
    if tipo == "passos_eco":        # passos lentos numa rua vazia, com eco (sem gente, sem trânsito)
        n = int(d * SR); x = np.zeros(n + int(1.2 * SR)); tk = 0.15
        while tk < d - 0.1:
            i = int(tk * SR); m = int(0.09 * SR); tt = np.arange(m) / SR
            p = lp(ruido(m), 1400) * np.exp(-tt / 0.02) + 0.3 * np.sin(2 * np.pi * 110 * tt) * np.exp(-tt / 0.03)
            for e_, g_ in ((0, 1.0), (0.21, 0.32), (0.43, 0.14), (0.66, 0.06)):
                j = i + int(e_ * SR); x[j:j + m] += lp(p, 2500 - 1500 * e_) * g_
            tk += 0.62
        return x[:n] * db(-24)
    if tipo == "racha":             # a visão rachando como vidro: estalos secos em sequência + rangido
        n = int(max(0.8, d) * SR); t = np.arange(n) / SR; x = bp(ruido(n), 300, 1200) * 0.15 * np.minimum(1, t / max(0.1, d))
        for k in range(7):
            i = int((0.08 + k * 0.11 * (0.85 ** k)) * SR)
            if i < n:
                m = min(n - i, int(0.05 * SR)); tt = np.arange(m) / SR
                x[i:i + m] += bp(ruido(m), 1500, 9000) * np.exp(-tt / 0.006) * (0.6 + 0.1 * k)
        return x * db(-24)
    if tipo == "tom_agudo":         # o silêncio da visão: um tom agudo muito baixo (sem música)
        n = int(d * SR); t = np.arange(n) / SR
        x = np.sin(2 * np.pi * 3150 * t) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.3 * t)) + 0.3 * np.sin(2 * np.pi * 4730 * t)
        return x * env(n, 1.2, 0.05) * db(-50)
    if tipo == "fogo":              # o fogo e o burburinho da visão azul (cortam de uma vez no congelamento)
        n = int(d * SR); t = np.arange(n) / SR
        x = lp(ruido(n), 500) * 0.5 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.6 * t))
        for k in range(int(d * 14)):
            i = int(rng.uniform(0, 1) * n); m = min(n - i, int(0.012 * SR))
            if m > 0:
                x[i:i + m] += bp(ruido(m), 1500, 7000) * rng.uniform(0.3, 1.2)
        return x * env(n, 0.4, 0.004) * db(-34)
    if tipo == "onibus":            # ônibus passando ao longe na manhã do centro
        n = int(2.6 * SR); t = np.arange(n) / SR; L = n / SR
        x = lp(signal.sawtooth(2 * np.pi * np.cumsum(70 * (1.1 - 0.15 * (t / L > 0.5))) / SR) * 0.5, 600) + bp(ruido(n), 200, 1800) * 0.6
        return x * np.exp(-((t - L * 0.5) / (L * 0.28)) ** 2) * db(-30)
    if tipo == "rasga":             # "Era ele mesmo!": a tela rasgando como vidro (vidro + golpe grave)
        a = M1.sfx("vidro", 0); b = M1.sfx("sting", 0); m = max(len(a), len(b)); y = np.zeros(m); y[:len(a)] += a; y[:len(b)] += b
        return y
    if tipo == "domino":            # peças de dominó: cliques de madeira em sequência que acelera
        n = int(max(0.5, d) * SR); x = np.zeros(n); tk = 0.0; k = 0
        while tk < d - 0.05:
            i = int(tk * SR); m = min(n - i, int(0.04 * SR)); tt = np.arange(m) / SR
            x[i:i + m] += bp(ruido(m), 1800, 5000) * np.exp(-tt / 0.006) + 0.4 * np.sin(2 * np.pi * 1300 * tt) * np.exp(-tt / 0.01)
            tk += max(0.06, 0.22 * 0.9 ** k); k += 1
        return x * db(-30)
    return M1.sfx(tipo, d)


def eventos():
    I = INI
    E = [(I["P01"], "tique", I["P02"] - I["P01"]), (I["P03"] + 0.1, "cintila", 0), (I["P04"] + 0.2, "fogo", I["P05"] - I["P04"] - 0.2),
         (I["P06"] + 0.5, "cintila", 0),
         (PROCURA, "murmurio", TOQUE - PROCURA), (PROCURA, "corrida", I["P08"] - PROCURA), (I["P09"] + 0.2, "onibus", 0),
         (I["P10"] + 0.3, "clique", 0), (I["P17"] + 0.2, "murmurio", 1.6),
         (w("tocar", 31.13)["ini"] + 0.35, "tilintar_branco", 0), (I["P18"] + 0.1, "tilintar_branco", 0), (I["P18"] + 0.9, "sting", 0),
         (I["P19"] + 0.3, "mergulho", 1.4), (VISAO, "fogo", SILENCIO - VISAO), (VISAO + 0.2, "murmurio", SILENCIO - VISAO - 0.2),
         (SILENCIO, "tom_agudo", MESMO - SILENCIO), (I["P25"] + 0.3, "vidro_reverso", 0), (I["P26"], "passos_eco", I["P27"] - I["P26"] + 0.6),
         (I["P27"] + 0.2, "coracao", MESMO - I["P27"] - 0.2), (MESMO, "rasga", 0), (I["P30"] + 0.4, "tique", 1.2),
         (I["P37"] + 0.2, "coracao", I["P38"] - I["P37"]), (I["P40"] + 0.2, "cintila", 0), (I["P41"] + 0.4, "racha", 0.6),
         (I["P42"] + 0.2, "domino", 1.2), (I["P44"] + 0.15, "vidro", 0), (I["P46"] + 0.2, "passos_eco", 1.4),
         (I["P49"] + 0.4, "racha", I["P50"] - I["P49"]), (I["P50"] + 0.2, "vidro", 0), (SAIDA, "impacto_grave", 0),
         (SAIDA + 0.1, "murmurio", I["P60"] - SAIDA - 0.1), (I["P52"], "coracao", PARA - I["P52"] + 1.5),
         (I["P59"] + 0.15, "cintila", 0), (I["P60"] + 0.2, "vidro", 0), (I["P62"] + 0.1, "passos", I["P63"] - I["P62"]),
         (I["P64"], "tique", FINAL - I["P64"]), (FINAL + 0.2, "sting", 0), (CARTELA + 0.1, "brilho", 0)]
    return E


def trilha(dur):
    n = int(dur * SR); x = np.zeros(n); tt_ = np.arange(n) / SR
    hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)
    piano = lambda m, a=0.12, L=1.8: _nota(hz(m), L, 0.7, ((1, 1.0), (2, 0.35), (3, 0.12), (4.02, 0.05))) * a
    # 1) a visão não sai da cabeça: grave com trêmulo + pulso lento
    _drone(x, 0.0, PROCURA, (34, 41), 0.11, trem=6.0, entra=0.6)
    t = 0.4
    while t < PROCURA - 0.5:
        _poe(x, _nota(hz(29), 0.5, 0.2, ((1, 1.0), (2, 0.3))) * 0.4, t); t += 1.1
    # 2) a procura e a pergunta: pulso nervoso baixo a 104 BPM
    _drone(x, PROCURA, TOQUE, (38, 45), 0.06, entra=0.8)
    bt = 60 / 104; t = PROCURA
    while t < TOQUE - 0.3:
        _poe(x, _nota(hz(38), 0.25, 0.08, ((1, 1.0), (2, 0.3))) * 0.32, t)
        _poe(x, lp(ruido(int(0.08 * SR)), 2400) * np.exp(-np.arange(int(0.08 * SR)) / SR / 0.02) * 0.08, t + bt)
        t += 2 * bt
    # 3) o toque e a visão azul: suspense com trêmulo, sobe na visão
    _drone(x, TOQUE, VISAO, (36, 43, 48), 0.08, trem=7.0, entra=0.4)
    _drone(x, VISAO, SILENCIO, (33, 40, 45), 0.10, trem=5.0, entra=0.3, sai=0.004)
    # 4) o silêncio: nada (só o tom agudo nos efeitos)
    # 5) "Era ele mesmo!": grave suspenso até a conversa
    _drone(x, MESMO + 0.15, CONVERSA, (33, 45, 52), 0.08, entra=0.4)
    # 6) a conversa: tema triste e lento (Ré menor), piano procedural
    _drone(x, CONVERSA, VOLTA, (38, 45), 0.05, entra=1.2)
    mot = [(74, 1.5), (72, 0.75), (70, 0.75), (69, 1.5), (65, 1.5), (67, 1.0), (69, 0.5), (70, 1.5), (69, 1.5),
           (74, 1.5), (77, 0.75), (76, 0.75), (74, 1.5), (69, 1.5), (70, 1.0), (69, 0.5), (65, 1.5), (62, 1.5)]
    baixo = [50, 46, 43, 45]; bt = 60 / 66; t = CONVERSA + 0.5; p = 0; c = 0.0
    while t < VOLTA - 0.6:
        m, dd = mot[p % len(mot)]; _poe(x, piano(m, 0.11), t)
        if c <= 0:
            _poe(x, piano(baixo[(p // 4) % 4] - 12, 0.09, 3.0), t); c = 4 * bt
        t += dd * bt; c -= dd * bt; p += 1
    # 7) a volta: tremor agudo crescendo até o clarão; depois PARA no P53
    _drone(x, VOLTA, SAIDA, (70, 71, 46), 0.05, trem=9.0, entra=0.3, sai=0.01)
    _drone(x, SAIDA + 0.3, PARA, (34, 41), 0.08, entra=0.4, sai=0.6)
    # 8) o sorriso: uma nota grave e estranha (desafinada, com batimento)
    _drone(x, SORRISO, PERGUNTAS, (31, 31.35), 0.12, entra=0.5)
    # 9) as perguntas e o gancho: grave sombrio com trêmulo; acorde suspenso que cresce e some
    _drone(x, PERGUNTAS, FINAL, (34, 41, 46), 0.09, trem=5.0, entra=0.6)
    _drone(x, INI["P63"], FINAL, (70, 71), 0.025, trem=8.0)
    _drone(x, FINAL, dur, (38, 45, 52, 57), 0.08, entra=0.6, sai=1.4)
    x[int(SILENCIO * SR):int(MESMO * SR)] = 0.0              # o silêncio é silêncio (P22–P27)
    x[int(PARA * SR):int(SORRISO * SR)] = 0.0                # a trilha para no P53
    g = np.interp(tt_, [0, PROCURA, TOQUE, VISAO, MESMO, CONVERSA, VOLTA, SAIDA, PERGUNTAS, FINAL, dur],
                  [0.9, 0.85, 1.0, 1.0, 1.0, 0.9, 1.0, 0.95, 0.95, 1.0, 0.9])
    fade = np.minimum(1, tt_ / 0.5) * np.minimum(1, (dur - tt_) / 1.2)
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
    proprios = {"vidro", "estilhaco", "mergulho", "crash"}           # transições que já têm som próprio nos eventos
    for p in PLANOS[1:]:
        if p["entrada"] in proprios:
            continue
        tp = {"chicote": "whoosh", "flash": "impacto_grave", "flash_ciano": "cintila", "crash": "whoosh"}.get(p["entrada"], "pop")
        ev.append((max(0.0, p["ini"] - (0.12 if p["entrada"] in ("chicote", "crash") else 0.0)), tp, 0.25))
    for t0, tipo, d in ev:
        x = sfx(tipo, d) * (db(-6) if tipo in ("pop", "whoosh") and d == 0.25 else 1.0)
        i = int(t0 * SR)
        if i >= N or x is None:
            continue
        if SILENCIO <= t0 < MESMO and tipo not in ("coracao", "tom_agudo", "vidro_reverso", "passos_eco"):   # no silêncio só estes
            continue
        x = x[:N - i]; pan = {"whoosh": (1.0, 0.7), "passos": (0.9, 1.0), "corrida": (0.9, 1.0), "sirene": (0.7, 1.0), "carro": (1.0, 0.6)}.get(tipo, (1.0, 1.0))
        ef[i:i + len(x), 0] += x * pan[0]; ef[i:i + len(x), 1] += x * pan[1]
    amb = A2.ns["ambiente"](DUR); amb = np.pad(amb, (0, max(0, N - len(amb))))[:N]
    amb[int(SILENCIO * SR):int(SAIDA * SR)] = 0.0             # a visão branca não tem ambiente (rua vazia, silêncio)
    musica = trilha(DUR)[:N] + amb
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
        sel = e[a:b] > 0.01
        if b - a >= int(0.1 * SR) and sel.sum() >= int(0.05 * SR):
            dif.append(10 * np.log10((np.mean(pista[a:b][sel] ** 2) + 1e-12) / (np.mean(mus[a:b][sel] ** 2) + 1e-12)))
    rel = dict(master_lufs=I, pico_dbtp=pico, lra_lu=lra, ganho_db=round(ganho, 2), limitador=False, expressividade_preservada=ex,
               voz_acima_da_trilha_db=dict(mediana=round(float(np.median(dif)), 1), minimo=round(float(np.min(dif)), 1)),
               silencios_s=[[round(SILENCIO, 2), round(MESMO, 2)], [round(PARA, 2), round(SORRISO, 2)]])
    (saida / "audio_qa.json").write_text(json.dumps(rel, ensure_ascii=False, indent=1) + "\n")
    (saida / "sfx.json").write_text(json.dumps([dict(t=round(a, 3), tipo=b, dur=c) for a, b, c in sorted(ev)], ensure_ascii=False, indent=1) + "\n")
    print(f"master: {I} LUFS · pico {pico} dBTP · LRA {lra} LU · {len(ev)} efeitos · expressividade {'OK' if ex['ok'] else 'FALHA'} (pior {ex['pior']}) · "
          f"voz acima da trilha: mediana {rel['voz_acima_da_trilha_db']['mediana']} dB, mínimo {rel['voz_acima_da_trilha_db']['minimo']} dB")
