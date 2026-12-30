#!/usr/bin/env python3
"""EP14 "E se a Terra parasse de girar de repente?": áudio no padrão da narração expressiva (planejamento aprovado, seção "Som").
- Voz: narracao/edicoes/ep14_terra_parada_narracao/voz_final.wav (MiniMax Audio, voz do diretor), sem compressão e sem equalização.
- Trilha procedural de aventura científica, leve e curiosa (marimba e pizzicato em Ré maior):
  - corta seco no "PARA" (meio segundo de silêncio) e volta tensa (Ré menor, ostinato de pizzicato e drone grave);
  - no voo e no caos (P16–P29) o ostinato acelera, com tambor grave;
  - o mar e o peso (P30–P40): volta a marimba curiosa, mais leve;
  - fica mais grave e lenta no "o pior vem depois" (P41–P45);
  - volta leve no "Calma:" (P46–P52);
  - abre um acorde de suspense nos oceanos (P53) e segura até o fim.
- Silêncio (trilha, ambiente e efeitos zerados): meio segundo no "PARA" (P06) e no congelamento do "o chão para…" (P15).
- Efeitos baixos, por baixo da voz: gota de sorvete, passos, freio cartum, solavanco da Terra, whoosh do voo, estrondo sônico,
  batida do carro de teste (abafada), ventania, objetos passando, mar recuando, a balança, tique-taque, folhas de calendário.
- Ducking de −12 dB sob a voz; a voz fica ≥ 10 dB acima da trilha onde soa.
- Master SEM limitador: o ganho é o maior que deixa o pico verdadeiro em −1,0 dBTP (no máximo −16 LUFS).
- QA "expressividade_preservada" medido no master (±1 dB por frase)."""
import json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy import signal

P = Path(__file__).resolve().parents[1]; RAIZ = P.parents[1]
for sub in ("producoes/ep02_presente_videogame/codigo", "producoes/ep04_presidente_economico/codigo", "producoes/ep09_dias_de_vida/codigo",
            "producoes/ep10_muro/codigo", "producoes/ep12_muro_parte2/codigo", "producoes/ms_futuro_ep01/codigo",
            "producoes/ms_futuro_ep02/codigo", "producoes/ms_futuro_ep03/codigo", "producoes/ep13_sem_agua/codigo", "narracao/pos"):
    sys.path.insert(0, str(RAIZ / sub))
import audio_ep02 as A2                                                        # noqa: E402
import audio_ms01 as M1                                                        # noqa: E402
import audio_ms02 as M2                                                        # noqa: E402
import audio_ep13 as A13                                                       # noqa: E402  (sfx do EP13: folha, gota_lenta, desacelera)
SR, db, env, bp, lp, ruido = A2.SR, A2.db, A2.env, A2.bp, A2.lp, A2.ruido
_nota, _poe, _drone = M1._nota, M1._poe, M1._drone
PLANOS = json.loads((P / "saida" / "planos.json").read_text()); DUR = PLANOS[-1]["fim"]; N = int(round(DUR * SR))
I = {p["id"]: p["ini"] for p in PLANOS}
NARR = RAIZ / "narracao/edicoes/ep14_terra_parada_narracao"
PAL = json.loads((NARR / "voz_palavras.json").read_text()); PAL = PAL["palavras"] if isinstance(PAL, dict) else PAL
FRASES = json.loads((NARR / "direcao_edicao.json").read_text())["frases"]
rng = np.random.default_rng(1414)
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)


def w(pal, perto):
    c = [p for p in PAL if p["w"].lower().strip('.,!?…":') == pal.lower()]
    return min(c, key=lambda p: abs(p["ini"] - perto))


PARA1 = w("para", 5.35)["ini"]; PARA2 = w("para", 21.67)["ini"]
SIL = [(PARA1 - 0.03, PARA1 + 0.50), (PARA2 - 0.03, PARA2 + 0.50)]          # meio segundo: o "PARA" e o chão parando
TENSO, VOO, MAR, PIOR, CALMA, OCEANOS = PARA1 + 0.50, I["P16"], I["P30"], I["P41"], I["P46"], I["P53"]


def sfx(tipo, d=0.0):
    n = int(max(0.05, d) * SR); t = np.arange(n) / SR
    if tipo == "freio":             # freio cartum: chiado agudo que desce e um tom que range
        n = int(max(0.6, d) * SR); t = np.arange(n) / SR; L = n / SR
        f = 2400 - 900 * t / L
        x = bp(ruido(n), 1500, 6000) * 0.5 + np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25 * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t))
        return x * env(n, 0.02, 0.15) * db(-30)
    if tipo == "solavanco":         # a Terra trava: baque grave e um rangido curto
        n = int(0.9 * SR); t = np.arange(n) / SR
        x = np.sin(2 * np.pi * (55 * np.exp(-t * 2) + 30) * t) * np.exp(-t / 0.25) + lp(ruido(n), 400) * np.exp(-t / 0.08) * 0.8
        return x * db(-20)
    if tipo == "boom":              # estrondo sônico: dois estalos graves com cauda (o "bum-bum")
        n = int(1.4 * SR); x = np.zeros(n)
        for t0, a in ((0.0, 1.0), (0.11, 0.8)):
            i = int(t0 * SR); m = n - i; tt = np.arange(m) / SR
            x[i:] += (lp(ruido(m), 700) * np.exp(-tt / 0.12) + np.sin(2 * np.pi * 48 * tt) * np.exp(-tt / 0.35)) * a
        return x * db(-20)
    if tipo == "batida_abafada":    # carro de teste na barreira, ouvido de longe (câmera lenta): baque grave + metal abafado
        n = int(1.2 * SR); t = np.arange(n) / SR
        x = lp(ruido(n), 600) * np.exp(-t / 0.18) + np.sin(2 * np.pi * 70 * t) * np.exp(-t / 0.3) * 0.8 + lp(bp(ruido(n), 800, 3000), 2000) * np.exp(-t / 0.4) * 0.3
        return x * db(-22)
    if tipo == "mar":               # o mar recuando: onda grave que puxa e some
        x = lp(ruido(n), 900) * 0.7 + bp(ruido(n), 1500, 5000) * 0.15
        return x * np.sin(np.pi * np.clip(t / max(0.1, d), 0, 1)) ** 1.5 * db(-26)
    if tipo == "balanca":           # a balança: clique e bipes digitais que sobem até o "ding"
        n = int(max(1.0, d) * SR); x = np.zeros(n)
        for k in range(6):
            i = int((0.12 + k * 0.13) * SR); m = int(0.05 * SR); tt = np.arange(m) / SR
            x[i:i + m] += np.sin(2 * np.pi * (1400 + 120 * k) * tt) * np.exp(-tt / 0.02)
        return x * db(-32)
    if tipo == "derrete":           # sorvete pingando no chão quente: plic curtos
        x = np.zeros(n)
        for t0 in np.arange(0.2, d - 0.1, 0.42):
            i = int(t0 * SR); m = int(0.12 * SR); tt = np.arange(m) / SR
            x[i:i + m] += np.sin(2 * np.pi * (1200 * np.exp(-tt / 0.02) + 500) * tt) * np.exp(-tt / 0.04)
        return x * db(-34)
    if tipo == "frio":              # vento frio da noite longa
        return lp(bp(ruido(n), 300, 2500), 1600) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * t)) * env(n, 0.4, 0.4) * db(-36)
    if tipo == "giro":              # a Terra girando no espaço: zumbido grave e suave
        return (np.sin(2 * np.pi * 62 * t) * 0.6 + lp(ruido(n), 250) * 0.4) * env(n, 0.3, 0.3) * db(-40)
    if tipo in ("folha", "gota_lenta", "desacelera"):
        return A13.sfx(tipo, d)
    if tipo in ("sirene", "desliza", "vento"):
        return M2.sfx(tipo, d)
    if tipo in ("gota",):
        return A2.sfx(tipo, d or 1.0) * db(-4)
    return M1.sfx(tipo, d)


def eventos():
    vb = lambda pid, k: I[pid] + k
    E = [(0.0, "passaros", I["P03"]), (vb("P02", 0.0), "passos", I["P03"] - I["P02"]), (vb("P03", 0.85), "gota", 0.6),
         (vb("P04", 0.05), "passos", I["P05"] - I["P04"]), (vb("P05", 0.0), "giro", I["P06"] - I["P05"]),
         (PARA1 - 0.02, "solavanco", 0), (PARA1 - 0.01, "impacto_grave", 0),
         (vb("P07", 0.08), "sting", 0), (vb("P09", 0.0), "giro", I["P10"] - I["P09"]),
         (vb("P10", 1.1), "pop", 0.25), (vb("P11", 0.0), "passos", I["P12"] - I["P11"]), (vb("P12", 0.3), "riser", 2.4),
         (vb("P13", 0.0), "passos", I["P14"] - I["P13"]),
         (vb("P14", 0.7), "freio", 1.3), (PARA2 - 0.05, "baque", 0),
         (vb("P16", 0.1), "whoosh", 0), (vb("P16", 0.3), "vento", I["P18"] - I["P16"]), (vb("P17", 0.0), "whoosh", 0),
         (vb("P18", 1.0), "boom", 0), (vb("P19", 1.0), "batida_abafada", 0), (vb("P21", 0.05), "vidro", 0),
         (vb("P22", 0.0), "vento", I["P23"] - I["P22"] + 0.3),
         (vb("P23", 0.05), "whoosh", 0), (vb("P24", 0.05), "whoosh", 0), (vb("P25", 0.05), "whoosh", 0), (vb("P26", 0.2), "whoosh", 0),
         (vb("P26", 1.2), "whoosh", 0), (vb("P26", 0.0), "vento", I["P27"] - I["P26"]),
         (vb("P27", 0.0), "vento", I["P30"] - I["P27"] + 0.4), (vb("P28", 0.3), "whoosh", 0),
         (vb("P30", 0.1), "mar", 1.6), (vb("P32", 0.1), "mar", I["P34"] - I["P32"]),
         (vb("P34", 0.9), "desliza", 0.8), (vb("P34", 3.3), "clique", 0), (vb("P35", 0.1), "balanca", 1.2), (vb("P35", 1.2), "ding", 0),
         (vb("P38", 0.1), "giro", I["P40"] - I["P38"]), (vb("P40", 0.3), "brilho", 0),
         (vb("P41", 0.2), "esfria", 1.6), (vb("P42", 0.0), "relogio", I["P43"] - I["P42"]),
         (vb("P43", 0.05), "folha", 0), (vb("P43", 0.25), "folha", 0), (vb("P43", 0.45), "folha", 0), (vb("P43", 0.7), "folha", 0),
         (vb("P44", 0.4), "derrete", I["P45"] - I["P44"] - 0.4), (vb("P45", 0.1), "frio", I["P46"] - I["P45"]), (vb("P45", 0.15), "clique", 0),
         (vb("P47", 0.2), "freio", 0.7), (vb("P48", 0.0), "tique", I["P49"] - I["P48"]), (vb("P49", 0.2), "progresso", 1.6),
         (vb("P50", 1.4), "pop", 0.25), (vb("P50", 1.75), "pop", 0.25), (vb("P50", 2.1), "pop", 0.25),
         (vb("P51", 0.1), "pop", 0.25), (vb("P52", 2.0), "brilho", 0), (vb("P53", 0.3), "mar", 2.6), (vb("P53", 0.2), "giro", 3.4)]
    return E


def trilha(dur):
    n = int(dur * SR); x = np.zeros(n); tt_ = np.arange(n) / SR
    marimba = lambda m, a=0.12, L=0.9: _nota(hz(m), L, 0.32, ((1, 1.0), (3.95, 0.28), (9.9, 0.05))) * a
    pizz = lambda m, a=0.1, L=0.5: _nota(hz(m), L, 0.16, ((1, 1.0), (2, 0.45), (3, 0.2), (4, 0.08))) * a
    tambor = lambda a=0.2: _nota(62.0, 0.5, 0.14, ((1, 1.0), (1.6, 0.3))) * a
    # A. leve e curiosa (Ré maior): marimba + pizzicato no baixo
    mot = [(74, 1), (69, 0.5), (66, 0.5), (69, 1), (71, 0.5), (73, 0.5), (74, 1), (76, 0.5), (74, 0.5), (71, 1), (69, 1)]
    baixo = [50, 50, 55, 57]

    def leve(a, b, amp=1.0, bpm=112):
        bt = 60 / bpm; t = a + 0.05; p = 0; c = 0.0; k = 0
        while t < b - 0.2:
            m, d = mot[p % len(mot)]; _poe(x, marimba(m, 0.1 * amp), t)
            if c <= 0:
                _poe(x, pizz(baixo[k % 4] - 12, 0.12 * amp), t); _poe(x, pizz(baixo[k % 4], 0.07 * amp), t + 2 * bt); c = 4 * bt; k += 1
            t += d * bt; c -= d * bt; p += 1

    # B. tensa (Ré menor): ostinato de pizzicato em colcheias + drone grave; "rapido" acelera e soma tambor
    ost = [50, 62, 57, 62, 53, 62, 57, 62]

    def tensa(a, b, bpm=124, amp=1.0, tamb=False):
        bt = 60 / bpm / 2; t = a; k = 0
        while t < b - 0.1:
            _poe(x, pizz(ost[k % 8], 0.085 * amp, 0.3), t)
            if tamb and k % 4 == 0:
                _poe(x, tambor(0.22 * amp), t)
            t += bt; k += 1
        _drone(x, a, b, (38, 45), 0.05 * amp, entra=0.3, sai=0.15)

    leve(0.0, SIL[0][0])
    tensa(TENSO, SIL[1][0], bpm=118, amp=0.9)
    tensa(SIL[1][1], MAR, bpm=148, amp=1.0, tamb=True)
    leve(MAR, PIOR, amp=0.8, bpm=104)
    # C. o pior: grave e lento (Ré menor, metade do andamento), drone e pizzicato espaçado
    t = PIOR + 0.1; k = 0
    while t < CALMA - 0.3:
        _poe(x, pizz([38, 45, 41, 45][k % 4], 0.12, 1.2), t); t += 60 / 60; k += 1
    _drone(x, PIOR, CALMA, (38, 45, 50), 0.05, trem=3.0, entra=0.8, sai=0.3)
    # D. calma: leve de novo
    leve(CALMA, OCEANOS, amp=0.85, bpm=108)
    # E. suspense nos oceanos: acorde aberto (Si bemol maior com nona sobre Ré) com trêmulo, segura até o fim
    _drone(x, OCEANOS, dur, (38, 46, 53, 58, 60), 0.035, trem=5.0, entra=0.9, sai=1.2)
    _poe(x, marimba(74, 0.08, 2.5), OCEANOS + 0.05); _poe(x, marimba(70, 0.06, 2.5), OCEANOS + 0.6)
    g = np.interp(tt_, [0, TENSO, VOO, MAR, PIOR, CALMA, OCEANOS, dur], [0.85, 0.95, 1.0, 0.85, 0.95, 0.85, 0.9, 0.9])
    fade = np.minimum(1, tt_ / 0.3) * np.clip((dur - tt_) / 1.2, 0, 1)
    y = lp(x, 7000) / (np.abs(x).max() + 1e-9) * fade * g * db(-16.5)
    for a, b in SIL:
        y[int(a * SR):int(b * SR)] = 0.0
    return y


_expressividade = A13._expressividade


if __name__ == "__main__":
    A13.FRASES, A13.PAL = FRASES, PAL                              # a medida do EP13 com as frases e palavras do EP14
    voz, sr_v = sf.read(NARR / "voz_final.wav", dtype="float64"); assert sr_v == SR
    voz = voz.mean(1) if voz.ndim > 1 else voz
    pista = np.zeros(N); pista[:min(N, len(voz))] = voz[:N]
    ef = np.zeros((N, 2)); ev = eventos()
    for p in PLANOS[1:]:
        tp = {"chicote": "whoosh", "crash": "whoosh", "flash": "impacto_grave", "fusao": None, "corte": None}.get(p["entrada"], None)
        if tp:
            ev.append((max(0.0, p["ini"] - 0.12), tp, 0.25))
    usados = []
    for t0, tipo, d in ev:
        if any(a <= t0 < b for a, b in SIL) or t0 >= DUR:
            continue
        x = sfx(tipo, d)
        if x is None:
            continue
        x = x * (db(-6) if tipo in ("pop", "whoosh") and d == 0.25 else 1.0)
        i = int(t0 * SR); x = x[:N - i]
        pan = {"whoosh": (0.7, 1.0), "passos": (0.9, 1.0), "vento": (0.8, 1.0), "freio": (1.0, 0.8), "mar": (1.0, 0.75)}.get(tipo, (1.0, 1.0))
        ef[i:i + len(x), 0] += x * pan[0]; ef[i:i + len(x), 1] += x * pan[1]; usados.append((t0, tipo, d))
    for k, (a, b) in enumerate(SIL):                            # nada soa no silêncio além da voz (no "PARA", só a cauda de 0,25 s do impacto)
        ef[int((a + (0.25 if k == 0 else 0.0)) * SR):int(b * SR)] = 0.0
    amb = A2.ns["ambiente"](DUR); amb = np.pad(amb, (0, max(0, N - len(amb))))[:N]
    for a, b in SIL:
        amb[int(a * SR):int(b * SR)] = 0.0
    tr = trilha(DUR)[:N]
    musica = np.pad(tr, (0, max(0, N - len(tr))))[:N] + amb
    e = np.sqrt(np.convolve(pista ** 2, np.ones(int(0.05 * SR)) / int(0.05 * SR), "same"))
    b_, a_ = signal.butter(1, 4.0 / (SR / 2)); g = signal.filtfilt(b_, a_, np.where(e > 0.01, db(-12), 1.0))
    ge = signal.filtfilt(b_, a_, np.where(e > 0.01, db(-5), 1.0))
    mix = np.stack([pista] * 2, 1) + np.stack([musica * g] * 2, 1) + ef * ge[:, None]
    saida = P / "saida"; saida.mkdir(exist_ok=True); bruto = P / "_cache" / "mix_bruto.wav"; bruto.parent.mkdir(exist_ok=True)
    sf.write(bruto, mix.astype(np.float32), SR, subtype="FLOAT")
    I0, pico0, _ = A2.ns["medir"](bruto)
    ganho = min(-16.0 - I0, -1.0 - pico0)              # sem limitador: o pico verdadeiro manda
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(bruto), "-af", f"volume={ganho:.3f}dB", "-c:a", "pcm_s24le", str(saida / "mix.wav")], check=True)
    Im, pico, lra = A2.ns["medir"](saida / "mix.wav")
    m, _ = sf.read(saida / "mix.wav", dtype="float64")
    ex = _expressividade(pista, m)
    mus = tr * g[:len(tr)]; dif = []
    for p in PAL:
        a, b = int(p["ini"] * SR), int(p["fim"] * SR)
        sel = e[a:b] > 0.01
        if b - a >= int(0.1 * SR) and sel.sum() >= int(0.05 * SR) and np.mean(mus[a:b][sel] ** 2) > 1e-12:
            dif.append(10 * np.log10((np.mean(pista[a:b][sel] ** 2) + 1e-12) / (np.mean(mus[a:b][sel] ** 2) + 1e-12)))
    tr_sil = [dict(ini=round(a, 2), fim=round(b, 2), trilha_max=float(np.abs(tr[int(a * SR):int(b * SR)]).max())) for a, b in SIL]
    rel = dict(master_lufs=Im, pico_dbtp=pico, lra_lu=lra, ganho_db=round(ganho, 2), limitador=False, expressividade_preservada=ex,
               voz_acima_da_trilha_db=dict(mediana=round(float(np.median(dif)), 1), minimo=round(float(np.min(dif)), 1)),
               silencios=[[round(a, 2), round(b, 2)] for a, b in SIL], silencios_trilha=tr_sil,
               nota_silencios="trilha, ambiente e efeitos zerados nesses trechos; só a voz (e, no 1º, a cauda do impacto do \"PARA\")")
    (saida / "audio_qa.json").write_text(json.dumps(rel, ensure_ascii=False, indent=1) + "\n")
    (saida / "sfx.json").write_text(json.dumps([dict(t=round(a, 3), tipo=b, dur=c) for a, b, c in sorted(usados, key=lambda r: r[0])], ensure_ascii=False, indent=1) + "\n")
    print(f"master: {Im} LUFS · pico {pico} dBTP · LRA {lra} LU · {len(usados)} efeitos · expressividade {'OK' if ex['ok'] else 'FALHA'} (pior {ex['pior']}) · "
          f"voz acima da trilha: mediana {rel['voz_acima_da_trilha_db']['mediana']} dB, mínimo {rel['voz_acima_da_trilha_db']['minimo']} dB · silêncios {tr_sil}")
