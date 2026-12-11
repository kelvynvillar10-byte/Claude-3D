#!/usr/bin/env python3
"""Minissérie "E se Matheus pudesse ver o futuro de qualquer pessoa?", EP2: áudio no padrão da narração expressiva.
- Voz: narracao/edicoes/ms_futuro_ep02_narracao/voz_final.wav (ElevenLabs, voz do diretor), sem compressão e sem equalização.
- Trilha procedural de suspense, por trechos (mesma linguagem do EP1):
  - o impasse (P01–P07): grave com trêmulo e coração; a visão abre com o cintilar do vidro;
  - a decisão (P08–P11c): subida de tensão até o grito;
  - a confusão (P12–P17): pulso de ação a 128 BPM; a pistola deslizando no chão molhado;
  - mudou o futuro (P18–P23): Dó maior quente, caixinha de música (vitória);
  - os dias seguintes (P24–P28): leve, pizzicato em Fá maior;
  - as consequências (P29–P39): a caixinha desafina e cai para o menor; dominós; carro passando; porta de vidro;
  - o amigo (P40–P44): manhã quente em Dó maior; em "quando Matheus" (P44) a música PARA;
  - a visão (P45–P59): o toque cintila, golpe de suspense, mergulho; o centro em silêncio só com vento; a EXPLOSÃO
    (estrondo grave, estalo, vidros, destroços); fogo crepitando, sirenes ao longe; coração; o bipe vermelho do objeto;
    no congelamento (P58) a música PARA de novo; "Era ele mesmo!" entra com o golpe;
  - o depois (P60–P69): grave sombrio com trêmulo, coração, eco distante da explosão no reflexo do olho;
  - o gancho (P70): acorde suspenso e fade, toque final na cartela.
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
NARR = RAIZ / "narracao/edicoes/ms_futuro_ep02_narracao"
PAL = json.loads((NARR / "voz_palavras.json").read_text()); PAL = PAL["palavras"] if isinstance(PAL, dict) else PAL
FRASES = json.loads((NARR / "direcao_edicao.json").read_text())["frases"]
rng = np.random.default_rng(202)


def w(pal, perto):
    c = [p for p in PAL if p["w"].lower().strip('.,!?…":') == pal.lower()]
    return min(c, key=lambda p: abs(p["ini"] - perto))


DECIDE = INI["P08"]; CONFUSAO = INI["P12"]; VITORIA = INI["P18"]; DIAS = INI["P24"]; ESTRANHO = INI["P29"]
NOITE = INI["P38"]; AMIGO = INI["P40"]; PARA1 = INI["P44"] + 0.25; TOQUE = INI["P45"]; CENTRO = INI["P48"]
EXPLODE = w("explosão", 84.0)["ini"]; FUMACA = INI["P52"]; PESSOA = INI["P55"]; CONGELA = INI["P58"] + 0.35; MESMO = INI["P59"]
DEPOIS = INI["P60"]; FINAL = INI["P70"]; CARTELA = w("continua", 122.27)["ini"]


def sfx(tipo, d=0.0):
    if tipo == "explosao":        # estrondo: estalo seco + grave que rola por segundos + chiado de ar
        n = int(4.5 * SR); t = np.arange(n) / SR
        x = bp(ruido(n), 1200, 9000) * np.exp(-t / 0.06) * 1.4                       # estalo
        x += lp(ruido(n), 180) * (np.exp(-t / 1.4) * 2.4) * (1 + 0.3 * np.sin(2 * np.pi * 3.1 * t))   # rolagem grave
        x += 1.1 * np.sin(2 * np.pi * np.cumsum(48 - 22 * np.minimum(1, t / 1.5)) / SR) * np.exp(-t / 0.9)
        x += bp(ruido(n), 300, 1500) * np.exp(-t / 0.7) * 0.6
        return x * np.minimum(1, t / 0.004) * db(-12)
    if tipo == "destrocos":       # pedaços caindo depois da explosão (batidas abafadas espalhadas)
        n = int(max(1.0, d) * SR); x = np.zeros(n)
        for k in range(int(d * 9)):
            i = int(rng.uniform(0, 0.9) * n); m = min(n - i, int(0.15 * SR)); tt = np.arange(m) / SR
            x[i:i + m] += lp(ruido(m), rng.uniform(400, 1500)) * np.exp(-tt / 0.03) * rng.uniform(0.3, 1.0)
        return x * env(n, 0.05, 0.5) * db(-30)
    if tipo == "fogo":            # fogo crepitando (estalos curtos sobre um chiado grave)
        n = int(d * SR); t = np.arange(n) / SR
        x = lp(ruido(n), 500) * 0.5 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.6 * t))
        for k in range(int(d * 14)):
            i = int(rng.uniform(0, 1) * n); m = min(n - i, int(0.012 * SR))
            if m > 0:
                x[i:i + m] += bp(ruido(m), 1500, 7000) * rng.uniform(0.3, 1.2)
        return x * env(n, 0.4, 0.6) * db(-34)
    if tipo == "sirene":          # sirene ao longe (duas notas alternando, abafada)
        n = int(d * SR); t = np.arange(n) / SR
        f = np.where((t % 1.3) < 0.65, 740, 600)
        x = lp(signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) * 0.6, 1800)
        return x * env(n, 1.0, 1.0) * db(-42)
    if tipo == "bipe":            # a luz vermelha piscando no objeto: bipe curto e agudo
        n = int(d * SR); x = np.zeros(n)
        for k in range(int(d / 0.5)):
            i = int(k * 0.5 * SR); m = min(n - i, int(0.06 * SR)); tt = np.arange(m) / SR
            x[i:i + m] += np.sin(2 * np.pi * 2900 * tt) * np.minimum(1, (0.06 - tt) / 0.01)
        return x * db(-34)
    if tipo == "falha":           # a imagem falhando: chiado digital com cortes
        n = int(max(0.4, d) * SR); t = np.arange(n) / SR
        x = bp(ruido(n), 2000, 8000) * (np.sin(2 * np.pi * 37 * t) > 0) * 0.7 + 0.3 * signal.square(2 * np.pi * 180 * t)
        return x * env(n, 0.01, 0.05) * db(-33)
    if tipo == "domino":          # peças de dominó: cliques de madeira em sequência que acelera
        n = int(max(0.5, d) * SR); x = np.zeros(n); tk = 0.0; k = 0
        while tk < d - 0.05:
            i = int(tk * SR); m = min(n - i, int(0.04 * SR)); tt = np.arange(m) / SR
            x[i:i + m] += bp(ruido(m), 1800, 5000) * np.exp(-tt / 0.006) + 0.4 * np.sin(2 * np.pi * 1300 * tt) * np.exp(-tt / 0.01)
            tk += max(0.06, 0.22 * 0.9 ** k); k += 1
        return x * db(-30)
    if tipo == "carro":           # carro passando raspando (motor + vento, Doppler)
        n = int(1.4 * SR); t = np.arange(n) / SR; L = n / SR
        f = 120 * (1.15 - 0.3 * (t / L > 0.45))
        x = lp(signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) * 0.4, 900) + bp(ruido(n), 400, 4000) * 0.8
        return x * np.exp(-((t - L * 0.45) / (L * 0.2)) ** 2) * db(-20)
    if tipo == "porta":           # porta de vidro fechando (deslize + batida macia)
        n = int(0.8 * SR); t = np.arange(n) / SR
        x = bp(ruido(n), 600, 3000) * (t < 0.5) * 0.3 * t / 0.5
        i = int(0.5 * SR); tt = np.arange(n - i) / SR
        x[i:] += lp(ruido(n - i), 900) * np.exp(-tt / 0.05) + 0.3 * np.sin(2 * np.pi * 2400 * tt) * np.exp(-tt / 0.08)
        return x * db(-27)
    if tipo == "desliza":         # a pistola caindo e deslizando no chão molhado (metal + respingo)
        n = int(1.0 * SR); t = np.arange(n) / SR
        x = bp(ruido(n), 2500, 8000) * np.exp(-t / 0.01) + 0.4 * np.sin(2 * np.pi * 1900 * t) * np.exp(-t / 0.05)
        x += bp(ruido(n), 1000, 5000) * (t > 0.08) * np.exp(-np.maximum(0, t - 0.08) / 0.35) * 0.45
        return x * db(-26)
    if tipo == "vento":           # vento no alto dos telhados (o silêncio antes da explosão)
        n = int(d * SR); t = np.arange(n) / SR
        x = bp(ruido(n), 200, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.4 * t))
        return x * env(n, 0.3, 0.1) * db(-36)
    if tipo == "respira":         # respiração curta e ofegante (sem voz: só o ar)
        n = int(d * SR); x = np.zeros(n)
        for k in range(int(d / 0.55)):
            i = int(k * 0.55 * SR); m = min(n - i, int(0.3 * SR)); tt = np.arange(m) / SR
            x[i:i + m] += bp(ruido(m), 500, 2500) * np.sin(np.pi * tt / 0.3) * (1.0 if k % 2 else 0.7)
        return x * db(-36)
    if tipo == "eco":             # eco distante da explosão (no reflexo do olho)
        return lp(sfx("explosao"), 400) * db(-10)
    if tipo == "estilhaco_sting":
        a = M1.sfx("vidro"); b = M1.sfx("impacto_grave", 0); m = max(len(a), len(b)); y = np.zeros(m); y[:len(a)] += a; y[:len(b)] += b
        return y
    return M1.sfx(tipo, d)


def eventos():
    I = INI
    E = [(I["P01"], "coracao", I["P04"]), (I["P02"] + 0.4, "engatilha", 0), (I["P04"], "cintila", 0), (I["P05"] + 0.8, "mergulho", 1.3),
         (I["P06"], "sting", 0), (I["P07"], "vidro", 0), (I["P08"] + 0.4, "riser", I["P09"] - I["P08"] - 0.4),
         (w("gritou", 15.18)["ini"], "impacto_grave", 0), (I["P10"], "murmurio", I["P12"] - I["P10"]),
         (I["P12"], "corrida", I["P13"] - I["P12"]), (I["P13"] + 0.3, "baque", 0), (I["P14"] + 0.25, "desliza", 0),
         (I["P15"] + 0.2, "baque", 0), (I["P17"], "corrida", 1.1), (I["P18"], "sirene", I["P21"] - I["P18"]),
         (I["P19"], "cintila", 0), (I["P19"] + 0.25, "brilho", 0), (I["P23"], "brilho", 0)]
    for pid in ("P25", "P26"):
        E.append((I[pid] + 0.05, "cintila", 0))
    E += [(I["P29"] + 0.4, "falha", 0.5), (I["P30"] + 0.5, "domino", 1.2), (I["P31"] + 0.3, "domino", 2.0),
          (I["P32"], "passos", 1.4), (I["P33"], "carro", 0), (I["P34"], "porta", 0), (I["P34"] + 1.0, "baque", 0),
          (I["P36"] + 0.5, "clique", 0), (I["P38"], "tique", I["P39"] - I["P38"]), (I["P39"], "vidro", 0),
          (I["P40"], "passaros", 2.0), (I["P41"], "passos", I["P42"] - I["P41"]), (I["P43"] + 0.3, "clique", 0),
          (w("tocou", 78.24)["ini"], "cintila", 0), (I["P45"] + 0.5, "sting", 0), (I["P46"], "whoosh", 0.3),
          (I["P47"] + 0.4, "mergulho", 1.4), (I["P48"], "vento", EXPLODE - I["P48"]),
          (EXPLODE, "explosao", 0), (EXPLODE + 0.35, "vidro", 0), (EXPLODE + 0.6, "destrocos", 3.0),
          (I["P50"], "corrida", I["P52"] - I["P50"]), (I["P50"], "fogo", CONGELA - I["P50"]), (I["P50"], "sirene", I["P55"] - I["P50"]),
          (I["P51"] + 0.35, "destrocos", 1.6), (I["P52"], "respira", I["P54"] - I["P52"]),
          (I["P55"], "coracao", I["P58"] - I["P55"]), (I["P57"], "bipe", I["P58"] - I["P57"]),
          (MESMO, "sting", 0), (I["P60"], "vidro", 0), (I["P60"] + 0.2, "respira", I["P64"] - I["P60"] - 0.2),
          (I["P62"], "coracao", I["P64"] - I["P62"]), (I["P65"], "cintila", 0), (I["P67"] + 0.45, "cintila", 0),
          (I["P68"] + 0.2, "eco", 0), (FINAL + 0.2, "sting", 0), (CARTELA + 0.1, "brilho", 0)]
    return E


def trilha(dur):
    n = int(dur * SR); x = np.zeros(n); tt_ = np.arange(n) / SR
    hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)
    caixinha = lambda m, a=0.16: _nota(hz(m), 1.3, 0.5, ((1, 1.0), (3, 0.12), (5.04, 0.05))) * a
    # 1) o impasse: grave sombrio com trêmulo; 2) a decisão: subida
    _drone(x, 0.0, DECIDE, (34, 41), 0.11, trem=6.0, entra=0.6)
    a0, a1 = int(DECIDE * SR), int(CONFUSAO * SR); tm = np.arange(a1 - a0) / SR; L = len(tm) / SR
    x[a0:a1] += sum(np.sin(2 * np.pi * hz(f) * tm * (1 + 0.05 * tm / L)) for f in (40, 47, 52, 53)) * 0.08 * (0.3 + 0.7 * (tm / L) ** 2)
    # 3) a confusão: pulso de ação a 128 BPM
    bt = 60 / 128; t = CONFUSAO
    while t < VITORIA - 0.2:
        _poe(x, _nota(hz(38), 0.3, 0.1, ((1, 1.0), (2, 0.3))) * 0.45, t)
        _poe(x, lp(ruido(int(0.1 * SR)), 2200) * np.exp(-np.arange(int(0.1 * SR)) / SR / 0.025) * 0.14, t + bt)
        t += 2 * bt
    # 4) mudou o futuro: Dó maior quente, caixinha
    _drone(x, VITORIA, DIAS, (48, 55, 64), 0.07, entra=1.0)
    mot = [(76, 1), (79, 0.5), (77, 0.5), (76, 1), (74, 0.5), (72, 0.5), (74, 1), (76, 1)]; bt = 60 / 92; t = VITORIA + 0.4; p = 0
    while t < DIAS - 0.4:
        mi, dd = mot[p % len(mot)]; _poe(x, caixinha(mi + 12, 0.17), t); t += dd * bt; p += 1
    # 5) dias seguintes: pizzicato leve em Fá maior
    bt = 60 / 120; t = DIAS; k = 0; prog = [(53, 57, 60), (48, 52, 55), (50, 53, 57), (46, 50, 53)]
    while t < ESTRANHO - 0.2:
        ac = prog[(k // 4) % 4]
        _poe(x, _nota(hz(ac[0] - 12), 0.4, 0.12, ((1, 1.0), (2, 0.3))) * 0.33, t)
        _poe(x, _nota(hz(ac[k % 3] + 12), 0.25, 0.08, ((1, 1.0), (2, 0.5))) * 0.15, t + bt / 2)
        t += bt; k += 1
    # 6) as consequências: a caixinha desafina (Lá menor), grave baixo, piano solto à noite
    _drone(x, ESTRANHO, AMIGO, (45, 52), 0.08, entra=1.0)
    mot = [76, 72, 69, 71, 72, 69, 64, 68]; t = ESTRANHO + 0.3; j = 0
    while t < NOITE - 0.6:
        m = mot[j % len(mot)]; _poe(x, _nota(hz(m) * (1 - 0.012 * (j % 3 == 2)), 1.3, 0.5, ((1, 1.0), (3, 0.12))) * 0.14, t); t += 0.85; j += 1
    for k, m in enumerate((69, 67, 64, 65, 64, 60)):
        tk = NOITE + 0.3 + k * 0.7
        if tk < AMIGO - 0.4:
            _poe(x, _nota(hz(m), 1.6, 0.7) * 0.10, tk)
    # 7) o amigo: manhã quente; para em "quando Matheus"
    _drone(x, AMIGO, PARA1, (48, 55, 60), 0.065, entra=0.8, sai=0.15)
    t = AMIGO + 0.3; p = 0
    while t < PARA1 - 0.5:
        _poe(x, caixinha([72, 76, 79, 76][p % 4] + 12, 0.14), t); t += 0.62; p += 1
    # 8) a visão: suspense grave sob o toque e o mergulho; no centro só vento (sem música); depois da explosão, sombrio
    _drone(x, TOQUE, CENTRO, (34, 41, 46), 0.09, trem=7.0, entra=0.3)
    _drone(x, EXPLODE + 1.0, PESSOA, (33, 40), 0.10, entra=1.5)
    _drone(x, PESSOA, CONGELA, (35, 42, 47), 0.09, trem=5.0, entra=0.6, sai=0.05)
    _drone(x, MESMO + 0.1, DEPOIS, (34, 41, 46), 0.11, entra=0.2)
    # 9) o depois: grave sombrio com trêmulo agudo
    _drone(x, DEPOIS, FINAL, (34, 41), 0.10, entra=0.8)
    _drone(x, INI["P64"], FINAL, (70, 71), 0.028, trem=8.0)
    # 10) gancho: acorde suspenso que cresce e some
    _drone(x, FINAL, dur, (38, 45, 52, 57), 0.08, entra=0.6, sai=1.4)
    x[int(PARA1 * SR):int(TOQUE * SR)] = 0.0                 # o silêncio é silêncio (P44)
    x[int(CENTRO * SR):int((EXPLODE + 1.0) * SR)] = 0.0      # o centro em silêncio antes da explosão
    x[int(CONGELA * SR):int(MESMO * SR)] = 0.0               # o congelamento
    g = np.interp(tt_, [0, DECIDE, CONFUSAO, VITORIA, DIAS, ESTRANHO, AMIGO, TOQUE, FUMACA, DEPOIS, FINAL, dur],
                  [0.9, 1.0, 1.0, 0.9, 0.85, 0.9, 0.85, 1.0, 1.0, 0.95, 1.0, 0.9])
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
    proprios = {"vidro", "estilhaco", "mergulho"}           # transições que já têm som próprio nos eventos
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
        if CONGELA <= t0 < MESMO and tipo not in ("coracao",):      # no congelamento só o coração
            continue
        x = x[:N - i]; pan = {"whoosh": (1.0, 0.7), "passos": (0.9, 1.0), "corrida": (0.9, 1.0), "sirene": (0.7, 1.0), "carro": (1.0, 0.6)}.get(tipo, (1.0, 1.0))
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
               silencios_s=[[round(PARA1, 2), round(TOQUE, 2)], [round(CENTRO, 2), round(EXPLODE + 1.0, 2)], [round(CONGELA, 2), round(MESMO, 2)]])
    (saida / "audio_qa.json").write_text(json.dumps(rel, ensure_ascii=False, indent=1) + "\n")
    (saida / "sfx.json").write_text(json.dumps([dict(t=round(a, 3), tipo=b, dur=c) for a, b, c in sorted(ev)], ensure_ascii=False, indent=1) + "\n")
    print(f"master: {I} LUFS · pico {pico} dBTP · LRA {lra} LU · {len(ev)} efeitos · expressividade {'OK' if ex['ok'] else 'FALHA'} (pior {ex['pior']}) · "
          f"voz acima da trilha: mediana {rel['voz_acima_da_trilha_db']['mediana']} dB, mínimo {rel['voz_acima_da_trilha_db']['minimo']} dB")
