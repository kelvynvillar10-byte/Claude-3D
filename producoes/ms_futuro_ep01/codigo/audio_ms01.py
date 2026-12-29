#!/usr/bin/env python3
"""Minissérie "E se Matheus pudesse ver o futuro de qualquer pessoa?", EP1: áudio no padrão da narração expressiva (motor do EP12).
- Voz: narracao/edicoes/ms_futuro_ep01_narracao/voz_final.wav (ElevenLabs, voz do diretor), sem compressão e sem equalização.
- Trilha procedural de suspense, por trechos:
  - abertura (P01–P07): mistério leve, caixinha de música em Lá menor, grave sustentado;
  - a manhã e o esbarrão (P08–P11): o mesmo mistério, com coração no toque das mãos;
  - a visão 1 (P12–P18): pulso grave tenso a 112 BPM, tensão subindo até o carro; pneu cantando, batida, clarão;
  - sem entender (P19–P21): piano em notas soltas;
  - a visão da mulher (P22–P26): caixinha de música em Dó maior, quente (a visão dourada);
  - a descoberta (P27–P34): leve e brincalhão, pulso em maior;
  - o reencontro e a visão do banco (P35–P42): suspense de volta, mais sombrio; coração;
  - o desespero e a noite (P43–P51): urgência, tique-taque do relógio;
  - o banco (P52–P58): suspense que se arrasta; a virada ("impedir um assalto") com um acorde que muda;
  - antes do grito (P59): a música PARA; o grito (P60) entra no silêncio;
  - o criminoso e a visão 3 (P60–P69): grave sombrio com trêmulo, vidro estilhaçando;
  - o gancho (P70): acorde suspenso e fade, toque final na cartela.
  Abaixa 12 dB sob a voz (ducking), como no EP10/EP12.
- Efeitos procedurais ligados às ações, baixos (cortes, toques com vidro cintilando, mergulho no olho, rebobinar).
- Master SEM limitador: o ganho é o maior que deixa o pico verdadeiro em −1,0 dBTP (no máximo −14 LUFS).
- QA "expressividade_preservada" medido no master (±1 dB por frase); a voz fica ≥ 10 dB acima da trilha onde soa."""
import json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy import signal

P = Path(__file__).resolve().parents[1]; RAIZ = P.parents[1]
for sub in ("producoes/ep02_presente_videogame/codigo", "producoes/ep04_presidente_economico/codigo", "producoes/ep09_dias_de_vida/codigo",
            "producoes/ep10_muro/codigo", "producoes/ep12_muro_parte2/codigo", "narracao/pos"):
    sys.path.insert(0, str(RAIZ / sub))
import audio_ep02 as A2, audio_ep04 as A4                                      # noqa: E402
SR, db, env, bp, lp, ruido = A2.SR, A2.db, A2.env, A2.bp, A2.lp, A2.ruido
PLANOS = json.loads((P / "saida" / "planos.json").read_text()); DUR = PLANOS[-1]["fim"]; N = int(round(DUR * SR))
INI = {p["id"]: p["ini"] for p in PLANOS}
NARR = RAIZ / "narracao/edicoes/ms_futuro_ep01_narracao"
PAL = json.loads((NARR / "voz_palavras.json").read_text()); PAL = PAL["palavras"] if isinstance(PAL, dict) else PAL
FRASES = json.loads((NARR / "direcao_edicao.json").read_text())["frases"]
rng = np.random.default_rng(101)


def w(pal, perto):
    c = [p for p in PAL if p["w"].lower().strip('.,!?…":') == pal.lower()]
    return min(c, key=lambda p: abs(p["ini"] - perto))


ESBARRA = INI["P08"]; VISAO1 = INI["P12"]; CONFUSO = INI["P19"]; MULHER = INI["P24"]; DESCOBRE = INI["P27"]
TARDE = INI["P35"]; BANCO_V = INI["P38"]; NOITE = INI["P43"]; SEGUE = INI["P52"]; VIRADA = w("impedir", 87.47)["ini"]
PARA = w("repente", 93.21)["fim"]; GRITO = INI["P60"]; VISAO3 = INI["P64"]; FINAL = INI["P70"]; CARTELA = w("continua", 110.39)["ini"]


def _grito(n):
    """Grito ao longe (sem palavras): voz sintética de formantes com vibrato, abafada pela distância."""
    t = np.arange(n) / SR; f0 = 520 + 140 * np.minimum(1, t / 0.25) - 90 * np.maximum(0, t - 0.6) + 12 * np.sin(2 * np.pi * 6.5 * t)
    fonte = signal.sawtooth(2 * np.pi * np.cumsum(f0) / SR) + 0.15 * ruido(n)
    x = sum(a * bp(fonte, f * 0.85, f * 1.15) for f, a in ((800, 1.0), (1150, 0.7), (2900, 0.25)))
    return lp(x, 3500) * env(n, 0.06, 0.45)


def sfx(tipo, d=0.0):
    if tipo == "cintila":         # o toque que abre a visão: vidro fino cintilando (sininhos agudos inarmônicos)
        n = int(1.2 * SR); t = np.arange(n) / SR; x = np.zeros(n)
        for k, f in enumerate((2637, 3520, 4186, 4699, 5274)):
            a = np.exp(-np.maximum(0, t - 0.04 * k) / 0.35) * (t >= 0.04 * k)
            x += np.sin(2 * np.pi * f * t + k) * a * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t))
        return x * db(-33)
    if tipo == "mergulho":        # câmera mergulhando no olho: whoosh que desce e some num grave
        n = int(max(0.6, d) * SR); t = np.arange(n) / SR; L = n / SR
        f = 3000 * (1 - t / L) + 200
        x = sum(bp(ruido(n), max(60, fc * 0.7), fc * 1.3) for fc in (f.mean(),)) * (t / L) ** 0.5
        x += 0.5 * np.sin(2 * np.pi * np.cumsum(90 - 50 * t / L) / SR) * (t / L) ** 2
        return x * env(n, 0.1, 0.12) * db(-27)
    if tipo == "vidro":           # estilhaço de vidro (transição): estalo + cacos tilintando
        n = int(1.4 * SR); t = np.arange(n) / SR
        x = bp(ruido(n), 2000, 9000) * np.exp(-t / 0.05) * 1.2
        for k in range(26):
            i = int(rng.uniform(0.02, 1.0) * SR); m = min(n - i, int(0.18 * SR))
            if m > 0:
                tt = np.arange(m) / SR; f = rng.uniform(3000, 7500)
                x[i:i + m] += 0.25 * np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.04) * np.exp(-i / SR / 0.6)
        return x * db(-28)
    if tipo == "pneu":            # pneu cantando (o carro perdendo o controle)
        n = int(max(0.6, d) * SR); t = np.arange(n) / SR
        f = 1150 + 180 * np.sin(2 * np.pi * 2.5 * t) + 120 * t
        x = bp(signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) * 0.5 + ruido(n), 900, 3200)
        return x * env(n, 0.08, 0.2) * db(-32)
    if tipo == "batida":          # batida do carro (na visão, abafada)
        n = int(1.6 * SR); t = np.arange(n) / SR
        x = lp(ruido(n), 250) * np.exp(-t / 0.35) * 1.6 + 0.7 * np.sin(2 * np.pi * (70 - 25 * t) * t) * np.exp(-t / 0.3)
        x += bp(ruido(n), 1500, 7000) * np.exp(-t / 0.12) * 0.5
        return x * db(-22)
    if tipo == "rebobinar":       # a visão voltando: fita rebobinando (chiado com tom subindo e tremendo)
        n = int(max(0.5, d) * SR); t = np.arange(n) / SR; L = n / SR
        f = 300 + 1700 * (t / L) ** 1.5
        x = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.04 * np.sin(2 * np.pi * 23 * t))) / SR) * 0.4 + bp(ruido(n), 1500, 6000) * 0.5
        return x * env(n, 0.05, 0.1) * db(-31)
    if tipo == "grito":
        return _grito(int(1.3 * SR)) * db(-20)
    if tipo == "tique":           # o relógio do Matheus: tique-taque seco
        n = int(d * SR); x = np.zeros(n)
        for k in range(int(d * 2)):
            i = int(k * 0.5 * SR); m = min(n - i, int(0.03 * SR))
            if m > 0:
                tt = np.arange(m) / SR; x[i:i + m] += bp(ruido(m), 2500 if k % 2 else 1800, 7000) * np.exp(-tt / 0.004)
        return x * db(-30)
    if tipo == "coracao":
        n = int(d * SR); x = np.zeros(n)
        for k in range(int(d * 1.3)):
            for dd, a in ((0.0, 1.0), (0.2, 0.6)):
                i = int((k / 1.3 + dd) * SR); m = min(n - i, int(0.12 * SR))
                if m > 0:
                    tt = np.arange(m) / SR; x[i:i + m] += np.sin(2 * np.pi * 55 * tt) * np.exp(-tt / 0.04) * a
        return lp(x, 200) * db(-20)
    if tipo == "corrida":         # passos rápidos na calçada
        n = int(d * SR); x = np.zeros(n); f = 3.2
        for k in range(int(d * f)):
            i = int(k / f * SR); m = min(n - i, int(0.12 * SR))
            if m > 0:
                tt = np.arange(m) / SR; x[i:i + m] += lp(ruido(m), 900) * np.exp(-tt / 0.025) * (1.0 if k % 2 else 0.8)
        return x * db(-30)
    if tipo == "murmurio":        # gente na rua / no banco (sem palavras)
        n = int(d * SR); t = np.arange(n) / SR
        x = sum(bp(ruido(n), 250 + 120 * k, 900 + 200 * k) * (0.6 + 0.4 * np.sin(2 * np.pi * (0.7 + 0.3 * k) * t + k)) for k in range(3))
        return x * env(n, 0.4, 0.6) * db(-38)
    if tipo == "transito":        # avenida: motores passando
        n = int(d * SR); t = np.arange(n) / SR
        x = lp(ruido(n), 300) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * t)) + 0.3 * bp(ruido(n), 400, 1200) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.2 * t + 1))
        return x * env(n, 0.5, 0.6) * db(-36)
    if tipo == "engatilha":       # a arma apontada (só o metal, sem tiro)
        n = int(0.35 * SR); t = np.arange(n) / SR; x = np.zeros(n)
        for t0 in (0.0, 0.12):
            i = int(t0 * SR); m = n - i; tt = np.arange(m) / SR
            x[i:] += bp(ruido(m), 2500, 8000) * np.exp(-tt / 0.006) + 0.3 * np.sin(2 * np.pi * 1800 * tt) * np.exp(-tt / 0.02)
        return x * db(-26)
    if tipo == "sting":           # golpe de suspense (corda grave + prato invertido)
        n = int(2.0 * SR); t = np.arange(n) / SR
        x = sum(np.sin(2 * np.pi * f * t) for f in (55.0, 82.4, 116.5)) * np.exp(-t / 0.8) * 0.5
        rev = bp(ruido(int(0.6 * SR)), 3000, 10000) * np.linspace(0, 1, int(0.6 * SR)) ** 2
        y = np.zeros(int(0.6 * SR) + n); y[:len(rev)] += rev * 0.5; y[int(0.6 * SR):] += x
        return y * db(-20)
    return A2.sfx(tipo, d) if tipo in ("pop", "whoosh", "impacto_grave", "riser", "passos", "brilho", "ding", "clique", "moedas", "motor",
                                      "relogio", "passaros", "boing", "baque") else A4.sfx(tipo, d)


def eventos():
    I = INI
    E = [(w("tocando", 5.89)["ini"], "cintila", 0), (I["P03"], "passaros", 2.2),
         (w("esbarrou", 12.63)["ini"], "baque", 0), (w("tocaram", 16.27)["ini"], "cintila", 0), (I["P11"], "coracao", I["P12"] - I["P11"]),
         (I["P13"] + 0.6, "mergulho", 1.3), (I["P14"], "corrida", I["P15"] - I["P14"]), (I["P15"], "transito", I["P18"] - I["P15"]),
         (w("perdendo", 24.29)["ini"], "pneu", 1.0), (I["P17"] + 0.55, "batida", 0), (I["P18"], "vidro", 0),
         (I["P18"] + 0.4, "rebobinar", 0.9), (w("tocar", 33.07)["ini"], "cintila", 0), (I["P24"], "brilho", 0),
         (w("felicidade", 38.71)["ini"], "brilho", 0), (I["P26"], "vidro", 0), (w("futuro", 42.92)["ini"], "ding", 0),
         (I["P29"] + 0.5, "boing", 0)]
    for pid in ("P30", "P31", "P32"):
        E.append((I[pid] + 0.05, "cintila", 0))
    E += [(w("encostou", 55.95)["ini"], "cintila", 0), (I["P38"], "relogio", 1.6), (I["P39"], "vidro", 0),
          (w("arma", 61.23)["ini"], "engatilha", 0), (w("chão", 64.26)["ini"] - 0.4, "impacto_grave", 0),
          (I["P41"], "murmurio", I["P43"] - I["P41"]), (I["P43"], "vidro", 0), (I["P44"], "tique", I["P45"] - I["P44"]),
          (I["P46"], "corrida", I["P47"] - I["P46"]), (w("maluco", 75.75)["ini"], "impacto_grave", 0),
          (I["P51"], "passos", I["P52"] - I["P51"]), (I["P53"], "murmurio", I["P57"] - I["P53"]), (I["P55"], "whoosh", 0.3),
          (VIRADA, "sting", 0), (I["P58"], "rebobinar", I["P59"] - I["P58"]), (w("grito", 94.39)["ini"] - 0.45, "grito", 0),
          (w("arma", 98.07)["ini"], "engatilha", 0), (I["P62"], "coracao", I["P64"] - I["P62"]), (I["P64"], "relogio", 1.2),
          (I["P65"] + 0.3, "mergulho", 1.4), (I["P66"], "vidro", 0), (w("caído", 105.85)["ini"], "impacto_grave", 0),
          (I["P68"], "estilhaco_sting", 0), (FINAL + 0.2, "sting", 0), (CARTELA + 0.1, "brilho", 0)]
    return E


def _nota(f, d, dec=0.6, harm=((1, 1.0), (2, 0.25), (3, 0.08))):
    n = int(d * SR); t = np.arange(n) / SR
    return sum(a * np.sin(2 * np.pi * f * h * t) for h, a in harm) * np.exp(-t / dec) * np.minimum(1, t / 0.004)


def _poe(x, y, t0):
    i = int(t0 * SR)
    if i >= len(x) or i < 0:
        return
    m = min(len(y), len(x) - i); x[i:i + m] += y[:m]


def _drone(x, a, b, notas, amp, trem=0.0, entra=1.0, sai=0.4):
    a0, a1 = int(a * SR), int(min(b, len(x) / SR) * SR); tm = np.arange(a1 - a0) / SR; L = max(0.05, len(tm) / SR)
    hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)
    y = sum(np.sin(2 * np.pi * hz(m) * tm) + 0.3 * np.sin(2 * np.pi * hz(m) * 2 * tm) for m in notas)
    if trem:
        y *= 0.7 + 0.3 * np.sin(2 * np.pi * trem * tm)
    x[a0:a1] += y * amp * np.minimum(1, tm / entra) * np.minimum(1, (L - tm) / sai)


def trilha(dur):
    n = int(dur * SR); x = np.zeros(n); tt_ = np.arange(n) / SR
    hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)
    caixinha = lambda m, a=0.16: _nota(hz(m), 1.3, 0.5, ((1, 1.0), (3, 0.12), (5.04, 0.05))) * a
    # 1) abertura + manhã: Lá menor, grave sustentado, caixinha de música em notas espaçadas
    _drone(x, 0.0, VISAO1, (45, 52), 0.10, entra=1.5)
    mot = [76, 72, 69, 71, 72, 69, 64, 68]; t = 0.4; j = 0
    while t < VISAO1 - 0.8:
        _poe(x, caixinha(mot[j % len(mot)]), t); t += 0.92 if t < ESBARRA else 0.7; j += 1
    # 2) visão 1: pulso grave a 112 BPM + tensão subindo até o carro, corte seco no clarão
    bt = 60 / 112; t = VISAO1; fim1 = INI["P17"] + 0.55
    while t < fim1:
        _poe(x, _nota(hz(33), 0.35, 0.12, ((1, 1.0), (2, 0.4))) * 0.55, t)
        _poe(x, lp(ruido(int(0.1 * SR)), 2200) * np.exp(-np.arange(int(0.1 * SR)) / SR / 0.025) * 0.14, t + bt)
        t += 2 * bt
    a0, a1 = int(INI["P15"] * SR), int(fim1 * SR); tm = np.arange(a1 - a0) / SR; L = len(tm) / SR
    x[a0:a1] += sum(np.sin(2 * np.pi * hz(f) * tm * (1 + 0.06 * tm / L)) for f in (45, 52, 57, 58)) * 0.07 * (0.2 + 0.8 * (tm / L) ** 2)
    # 3) sem entender: piano em notas soltas
    for k, m in enumerate((69, 67, 64, 65, 64, 60)):
        tk = CONFUSO + 0.3 + k * 0.95
        if tk < MULHER - 0.5:
            _poe(x, _nota(hz(m), 1.6, 0.7) * 0.10, tk)
    _drone(x, CONFUSO, MULHER, (45,), 0.06)
    # 4) visão da mulher: Dó maior quente, caixinha em maior
    _drone(x, MULHER, DESCOBRE, (48, 55, 64), 0.07, entra=0.8)
    mot = [(76, 1), (79, 0.5), (77, 0.5), (76, 1), (74, 0.5), (72, 0.5), (74, 1), (76, 1)]; bt = 60 / 92; t = MULHER; p = 0
    while t < DESCOBRE - 0.4:
        mi, dd = mot[p % len(mot)]; _poe(x, caixinha(mi + 12, 0.18), t); t += dd * bt; p += 1
    # 5) descoberta: leve e brincalhão (Fá maior, pizzicato no tempo)
    bt = 60 / 120; t = DESCOBRE; k = 0; prog = [(53, 57, 60), (48, 52, 55), (50, 53, 57), (46, 50, 53)]
    while t < TARDE - 0.2:
        ac = prog[(k // 4) % 4]
        _poe(x, _nota(hz(ac[0] - 12), 0.4, 0.12, ((1, 1.0), (2, 0.3))) * 0.35, t)
        _poe(x, _nota(hz(ac[k % 3] + 12), 0.25, 0.08, ((1, 1.0), (2, 0.5))) * 0.16, t + bt / 2)
        t += bt; k += 1
    # 6) reencontro + visão do banco: suspense sombrio (Ré menor, meio tom que desce), trêmulo
    _drone(x, TARDE, NOITE, (38, 45), 0.10, trem=0.0, entra=1.2)
    _drone(x, BANCO_V, NOITE, (74, 75), 0.035, trem=7.0)
    # 7) desespero e noite: pulso de urgência a 128 BPM até ele ir embora
    bt = 60 / 128; t = NOITE; fim7 = INI["P51"]
    while t < fim7:
        _poe(x, _nota(hz(38), 0.3, 0.1, ((1, 1.0), (2, 0.3))) * 0.42, t)
        _poe(x, _nota(hz(50), 0.2, 0.06) * 0.16, t + bt)
        t += 2 * bt
    _drone(x, INI["P51"], SEGUE, (38,), 0.08)
    # 8) o banco: suspense que se arrasta; na virada o acorde muda (menor → suspenso)
    _drone(x, SEGUE, VIRADA, (40, 47, 52), 0.07, trem=5.0)
    _drone(x, VIRADA, PARA, (40, 47, 54), 0.075)
    # 9) silêncio antes do grito (a música para em "de repente"); 10) criminoso + visão 3: grave sombrio com trêmulo
    _drone(x, GRITO + 0.6, FINAL, (34, 41), 0.11, trem=0.0, entra=0.8)
    _drone(x, VISAO3, FINAL, (70, 71), 0.03, trem=8.0)
    # 11) gancho: acorde suspenso que cresce e some
    _drone(x, FINAL, dur, (38, 45, 52, 57), 0.08, entra=0.6, sai=1.4)
    x[int(PARA * SR):int((GRITO + 0.6) * SR)] = 0.0          # o silêncio é silêncio
    g = np.interp(tt_, [0, VISAO1, CONFUSO, MULHER, DESCOBRE, TARDE, NOITE, SEGUE, GRITO, FINAL, dur],
                  [0.8, 1.0, 0.75, 0.9, 0.9, 0.95, 1.0, 0.9, 1.0, 1.0, 0.9])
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


def _som(tipo, d):
    if tipo == "estilhaco_sting":
        a = sfx("vidro"); b = sfx("impacto_grave", 0); m = max(len(a), len(b)); y = np.zeros(m); y[:len(a)] += a; y[:len(b)] += b; return y
    return sfx(tipo, d)


if __name__ == "__main__":
    voz, sr_v = sf.read(NARR / "voz_final.wav", dtype="float64"); assert sr_v == SR
    voz = voz.mean(1) if voz.ndim > 1 else voz
    pista = np.zeros(N); pista[:min(N, len(voz))] = voz[:N]
    ef = np.zeros((N, 2)); ev = eventos()
    proprios = {"vidro", "estilhaco", "estilhaco_dourado", "mergulho"}       # transições que já têm som próprio nos eventos
    for p in PLANOS[1:]:
        if p["entrada"] in proprios:
            continue
        tp = {"chicote": "whoosh", "flash": "impacto_grave", "flash_ciano": "cintila", "flash_dourado": "brilho", "crash": "whoosh"}.get(p["entrada"], "pop")
        ev.append((max(0.0, p["ini"] - (0.12 if p["entrada"] in ("chicote", "crash") else 0.0)), tp, 0.25))
    for t0, tipo, d in ev:
        x = _som(tipo, d) * (db(-6) if (tipo == "pop" and d == 0.25) or (tipo == "whoosh" and d == 0.25) else 1.0)
        i = int(t0 * SR)
        if i >= N or x is None:
            continue
        x = x[:N - i]; pan = {"whoosh": (1.0, 0.7), "passos": (0.9, 1.0), "corrida": (0.9, 1.0), "grito": (0.75, 1.0)}.get(tipo, (1.0, 1.0))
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
        sel = e[a:b] > 0.01
        if b - a >= int(0.1 * SR) and sel.sum() >= int(0.05 * SR):
            dif.append(10 * np.log10((np.mean(pista[a:b][sel] ** 2) + 1e-12) / (np.mean(mus[a:b][sel] ** 2) + 1e-12)))
    rel = dict(master_lufs=I, pico_dbtp=pico, lra_lu=lra, ganho_db=round(ganho, 2), limitador=False, expressividade_preservada=ex,
               voz_acima_da_trilha_db=dict(mediana=round(float(np.median(dif)), 1), minimo=round(float(np.min(dif)), 1)),
               silencio_antes_do_grito_s=[round(PARA, 2), round(GRITO + 0.6, 2)])
    (saida / "audio_qa.json").write_text(json.dumps(rel, ensure_ascii=False, indent=1) + "\n")
    (saida / "sfx.json").write_text(json.dumps([dict(t=round(a, 3), tipo=b, dur=c) for a, b, c in sorted(ev)], ensure_ascii=False, indent=1) + "\n")
    print(f"master: {I} LUFS · pico {pico} dBTP · LRA {lra} LU · {len(ev)} efeitos · expressividade {'OK' if ex['ok'] else 'FALHA'} (pior {ex['pior']}) · "
          f"voz acima da trilha: mediana {rel['voz_acima_da_trilha_db']['mediana']} dB, mínimo {rel['voz_acima_da_trilha_db']['minimo']} dB")
