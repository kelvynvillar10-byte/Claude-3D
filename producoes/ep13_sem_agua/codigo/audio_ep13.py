#!/usr/bin/env python3
"""EP13 "sem água": áudio no padrão da narração expressiva (planejamento aprovado, seção "Som").
- Voz: narracao/edicoes/ep13_sem_agua_narracao/voz_final.wav (MiniMax Audio, voz do diretor), sem compressão e sem equalização.
- Trilha procedural de tensão crescente:
  - pulso grave e leve, tipo relógio, que acelera a cada salto do contador (DIA 1 → 3 → 5 → 7 → 15 → 30);
  - os instrumentos somem conforme a água some: o arpejo "de água" sai no dia 5, o pad sai no dia 7, o drone fica cada vez mais seco;
  - "a parte mais assustadora" (P69–P79): drone grave com trêmulo; no congelamento (P79) tudo desacelera e para;
  - volta a tocar, em Dó maior suave (piano e cordas procedurais), quando a água volta (P80);
  - para na gota final (P87) e silencia na pergunta (P88): só a voz e o ambiente.
- Silêncio (trilha e efeitos zerados): meio segundo antes do "nada!" (P08) e na pausa de "três dias... e nada!".
- Efeitos baixos, por baixo da voz: registro rangendo, sopro de ar no cano, estalo seco, folha do calendário, porta de aço,
  motor e mangueira do caminhão-pipa, água no balde, murmúrio da fila, gota, ventania seca.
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
            "producoes/ms_futuro_ep02/codigo", "producoes/ms_futuro_ep03/codigo", "narracao/pos"):
    sys.path.insert(0, str(RAIZ / sub))
import audio_ep02 as A2                                                        # noqa: E402
import audio_ms01 as M1                                                        # noqa: E402
import audio_ms02 as M2                                                        # noqa: E402
import audio_ms03 as M3                                                        # noqa: E402
SR, db, env, bp, lp, ruido = A2.SR, A2.db, A2.env, A2.bp, A2.lp, A2.ruido
_nota, _poe, _drone = M1._nota, M1._poe, M1._drone
PLANOS = json.loads((P / "saida" / "planos.json").read_text()); DUR = PLANOS[-1]["fim"]; N = int(round(DUR * SR))
I = {p["id"]: p["ini"] for p in PLANOS}
NARR = RAIZ / "narracao/edicoes/ep13_sem_agua_narracao"
PAL = json.loads((NARR / "voz_palavras.json").read_text()); PAL = PAL["palavras"] if isinstance(PAL, dict) else PAL
FRASES = json.loads((NARR / "direcao_edicao.json").read_text())["frases"]
rng = np.random.default_rng(1313)
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)


def w(pal, perto):
    c = [p for p in PAL if p["w"].lower().strip('.,!?…":') == pal.lower()]
    return min(c, key=lambda p: abs(p["ini"] - perto))


NADA1 = w("nada", 6.5)["ini"]; DIAS3 = w("dias", 29.3)["fim"]; NADA2 = w("nada", 30.8)["ini"]
SIL = [(NADA1 - 0.52, NADA1 - 0.02), (DIAS3 + 0.05, NADA2 - 0.03)]          # silêncios dramáticos (só a voz)
DIA = {"1": I["P18"], "3": I["P21"], "5": I["P29"], "7": I["P39"], "15": I["P52"], "30": I["P60"]}
ASSUSTA, CONGELA, VOLTA, GOTA_FIM, PERGUNTA = I["P69"], I["P79"], I["P80"], I["P87"], I["P88"]
TRILHA_FIM = GOTA_FIM + 0.1                                                    # a trilha para na gota final


def _batidas(d, passo, f, desvio=0.03):
    n = int(max(0.05, d) * SR); x = np.zeros(n); tk = 0.03
    while tk < d - 0.05:
        i = int(tk * SR); y = f()[:n - i]; x[i:i + len(y)] += y; tk += passo * rng.uniform(1 - desvio, 1 + desvio)
    return x


def sfx(tipo, d=0.0):
    n = int(max(0.05, d) * SR); t = np.arange(n) / SR
    if tipo == "registro":          # registro da torneira girando: rangido metálico em pulsos curtos
        n = int(0.55 * SR); t = np.arange(n) / SR
        return bp(ruido(n), 700, 3200) * (0.5 + 0.5 * np.sin(2 * np.pi * 7 * t)) ** 4 * env(n, 0.03, 0.08) * db(-30)
    if tipo == "sopro":             # só ar saindo do cano: chiado que sobe e morre
        n = int(0.7 * SR); t = np.arange(n) / SR
        return bp(ruido(n), 1800, 7000) * np.sin(np.pi * t / 0.7) ** 2 * db(-32)
    if tipo == "estalo":            # o cano dá um estalo seco
        n = int(0.25 * SR); t = np.arange(n) / SR
        x = (np.sin(2 * np.pi * 240 * t) + 0.5 * np.sin(2 * np.pi * 710 * t)) * np.exp(-t / 0.03) + lp(ruido(n), 2500) * np.exp(-t / 0.008)
        return x * db(-24)
    if tipo == "folha":             # folha do calendário virando: papel que desliza e estala
        n = int(0.35 * SR); t = np.arange(n) / SR
        return bp(ruido(n), 2500, 9000) * np.exp(-((t - 0.12) / 0.07) ** 2) * db(-28)
    if tipo == "porta_aco":         # porta de aço de enrolar descendo e batendo no chão
        x = bp(ruido(n), 300, 2500) * (0.6 + 0.4 * np.sin(2 * np.pi * 26 * t)) * 0.4 * np.minimum(1, t / 0.1)
        i = int(max(0.0, d - 0.3) * SR); m = n - i; tt = np.arange(m) / SR
        x[i:] += (lp(ruido(m), 900) * np.exp(-tt / 0.05) + np.sin(2 * np.pi * 95 * tt) * np.exp(-tt / 0.1)) * 1.2
        return x * db(-26)
    if tipo == "corrente":          # corrente no portão: elos tilintando
        return _batidas(d, 0.09, lambda: bp(ruido(int(0.04 * SR)), 2500, 9000) * np.exp(-np.arange(int(0.04 * SR)) / SR / 0.008), 0.4) * db(-30)
    if tipo == "descarga":          # a descarga: água despencando e gorgolejando (abafada, lembrança)
        x = lp(ruido(n), 1200) * (0.7 + 0.3 * np.sin(2 * np.pi * 5 * t)) * np.exp(-t / max(0.3, d * 0.5))
        return x * env(n, 0.05, 0.4) * db(-28)
    if tipo == "agua":              # água corrente (mangueira, torneira): ruído de banda larga com bolhas
        x = bp(ruido(n), 400, 6000) * 0.6 + lp(ruido(n), 500) * 0.4
        return x * env(n, 0.08, 0.2) * db(-30)
    if tipo == "balde":             # água caindo no balde: ruído que vai ficando grave (o balde enche)
        f = 2600 - 1400 * t / max(0.1, d)
        x = bp(ruido(n), 300, 5000) * 0.5 + np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.03
        return lp(x, 4000) * env(n, 0.1, 0.3) * db(-30)
    if tipo == "panela":            # panela: tinido de metal
        n = int(0.8 * SR); t = np.arange(n) / SR
        return sum(np.sin(2 * np.pi * f * t) * a for f, a in ((880, 1.0), (2217, 0.5), (3951, 0.25))) * np.exp(-t / 0.18) * db(-32)
    if tipo == "escova":            # escovando os dentes: atrito curto, em vaivém
        return bp(ruido(n), 2500, 8000) * (0.5 + 0.5 * np.sin(2 * np.pi * 1.6 * t)) ** 2 * env(n, 0.05, 0.1) * db(-36)
    if tipo == "plastico":          # garrafa vazia sacudida: plástico estalando
        return _batidas(d, 0.16, lambda: bp(ruido(int(0.05 * SR)), 1500, 6000) * np.exp(-np.arange(int(0.05 * SR)) / SR / 0.012), 0.3) * db(-30)
    if tipo == "cadeado":           # cadeado fechando: dois cliques metálicos
        n = int(0.4 * SR); t = np.arange(n) / SR; x = np.zeros(n)
        for t0 in (0.0, 0.12):
            i = int(t0 * SR); m = n - i; tt = np.arange(m) / SR
            x[i:] += (np.sin(2 * np.pi * 2900 * tt) + 0.6 * np.sin(2 * np.pi * 4700 * tt)) * np.exp(-tt / 0.02)
        return x * db(-30)
    if tipo == "gota_lenta":        # a gota em câmera lenta: plic grave com cauda longa
        n = int(1.6 * SR); t = np.arange(n) / SR
        f = 900 * np.exp(-t / 0.05) + 380
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.35)
        for k, a in ((0.18, 0.35), (0.38, 0.18), (0.62, 0.08)):             # eco
            i = int(k * SR); x[i:] += x[:n - i] * a
        return x * db(-24)
    if tipo == "seca":              # ventania seca: vento com areia
        return (A2.sfx("vento", d)[:n] if d > 0 else np.zeros(n)) * 0.8 + bp(ruido(n), 3000, 9000) * env(n, 0.4, 0.4) * db(-44)
    if tipo == "desacelera":        # tudo para: um tom que desce e some (o mundo desacelerando)
        f = 420 * np.exp(-t * 1.8) + 30
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (0.5 * max(0.2, d))) * db(-30)
    if tipo == "acende":            # os canos acendendo: brilho elétrico suave que sobe
        f = 300 + 900 * t / max(0.1, d)
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 + bp(ruido(n), 4000, 10000) * 0.2) * env(n, 0.1, 0.3) * db(-34)
    if tipo == "apaga":             # os canos e os ícones apagando: tom que desce + estalo grave
        f = 900 * np.exp(-t * 2.0) + 60
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.8) + lp(ruido(n), 200) * np.exp(-t / 0.2) * 0.4) * db(-28)
    if tipo == "fila":              # murmúrio da fila: vozes sem palavras, cansadas
        return lp(bp(ruido(n), 250, 2200), 1800) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.4 * t + 1.3)) * env(n, 0.5, 0.5) * db(-36)
    if tipo in ("racha", "tom_agudo"):
        return M3.sfx(tipo, d)
    if tipo in ("sirene", "desliza", "vento"):
        return M2.sfx(tipo, d)
    if tipo in ("gota",):
        return A2.sfx(tipo, d or 1.0) * db(-4)
    return M1.sfx(tipo, d)


def eventos():
    E = [(0.0, "passaros", I["P03"]), (I["P03"] + 0.1, "passos", I["P04"] - I["P03"] - 0.1),
         # 1. a torneira seca
         (I["P04"] + 0.15, "registro", 0), (I["P05"] + 0.3, "gota", 0.6), (I["P06"] + 0.05, "sopro", 0),
         (I["P07"] + 0.05, "registro", 0), (I["P07"] + 0.38, "estalo", 0), (NADA1, "impacto_grave", 0), (NADA1 + 0.02, "sting", 0),
         # 2. a notícia
         (I["P10"] + 0.3, "registro", 0), (I["P10"] + 0.7, "sopro", 0), (I["P11"] + 0.6, "clique", 0), (I["P12"] + 0.1, "ding", 0),
         (I["P14"] + 0.2, "esfria", I["P15"] - I["P14"]), (I["P15"] + 0.1, "agua", 1.0), (I["P16"] + 0.3, "descarga", 1.4),
         (I["P17"], "transito", I["P18"] - I["P17"]),
         # 3. dia 1 e dia 3
         (DIA["1"] + 0.15, "folha", 0), (I["P19"], "murmurio", I["P21"] - I["P19"]), (DIA["3"] + 0.1, "folha", 0),
         (DIA["3"] + 0.5, "folha", 0), (I["P22"] + 0.5, "registro", 0), (NADA2, "sopro", 0), (NADA2 + 0.05, "impacto_grave", 0),
         # 4. o supermercado
         (I["P24"], "desliza", 0.8), (I["P24"] + 0.4, "murmurio", I["P29"] - I["P24"] - 0.4), (I["P26"] + 0.1, "sting", 0),
         (I["P28"] + 0.2, "passos", 1.6),
         # 5. dia 5: cada gota
         (DIA["5"] + 0.15, "folha", 0), (I["P30"] + 0.5, "gota", 0.6), (I["P31"] + 0.4, "gota_lenta", 0),
         (I["P32"] + 0.05, "porta_aco", I["P33"] - I["P32"]), (I["P33"] + 0.1, "corrente", 1.0), (I["P34"] + 0.1, "sirene", I["P35"] - I["P34"]),
         (I["P35"] + 0.2, "passos", 2.4),
         # 6. a descarga
         (I["P36"] + 0.9, "clique", 0), (I["P36"] + 1.0, "descarga", 1.6), (I["P37"] + 0.2, "coracao", I["P38"] - I["P37"]),
         (I["P38"] + 0.35, "clique", 0),
         # 7. dia 7: caminhões-pipa e filas
         (DIA["7"] + 0.15, "folha", 0), (I["P40"], "motor", I["P42"] - I["P40"]), (I["P40"] + 0.2, "seca", 1.6),
         (I["P41"] + 0.1, "registro", 0), (I["P41"] + 0.4, "balde", I["P42"] - I["P41"] - 0.4),
         (I["P42"], "fila", I["P47"] - I["P42"]), (I["P46"] + 0.2, "panela", 0), (I["P46"] + 1.0, "pop", 0.25), (I["P46"] + 1.8, "pop", 0.25),
         # 8. o dinheiro
         (I["P47"] + 0.2, "seca", I["P48"] - I["P47"]), (I["P48"] + 0.3, "folha", 0), (I["P49"] + 0.2, "moedas", 1.2),
         (I["P50"] + 0.4, "plastico", 1.4), (I["P51"], "fila", I["P52"] - I["P51"]),
         # 9. dia 15: a comida
         (DIA["15"] + 0.15, "folha", 0), (I["P53"], "seca", I["P54"] - I["P53"] + 0.6), (I["P54"] + 0.3, "vento", I["P56"] - I["P54"]),
         (I["P55"] + 0.2, "racha", 0.9), (I["P57"] + 0.55, "ding", 0), (I["P57"] + 1.25, "ding", 0), (I["P58"] + 0.2, "tom_agudo", 1.4),
         (I["P59"] + 0.3, "cadeado", 0), (I["P59"] + 0.6, "brilho", 0),
         # 10. dia 30: o Brasil
         (DIA["30"] + 0.15, "folha", 0), (I["P61"] + 0.3, "racha", 1.0), (I["P62"], "seca", I["P63"] - I["P62"]),
         (I["P62"] + 0.3, "fila", I["P63"] - I["P62"] - 0.3), (I["P63"] + 0.3, "passos", 1.8),
         (I["P64"] + 0.2, "balde", 0.9), (I["P65"] + 0.15, "panela", 0), (I["P66"] + 0.2, "gota", 0.6), (I["P67"] + 0.1, "escova", 1.1),
         (I["P68"] + 0.35, "baque", 0),
         # 11. a parte mais assustadora
         (ASSUSTA + 0.1, "impacto_grave", 0), (I["P70"] + 0.5, "gota", 0.6), (I["P70"] + 0.9, "tom_agudo", 1.6),
         (I["P71"] + 0.05, "mergulho", 1.4), (I["P72"] + 0.1, "acende", I["P73"] - I["P72"]),
         (I["P73"] + 0.05, "pop", 0.25), (I["P74"] + 0.05, "pop", 0.25), (I["P75"] + 0.05, "pop", 0.25), (I["P76"] + 0.05, "pop", 0.25),
         (I["P77"] + 0.4, "apaga", 1.6), (I["P78"], "transito", CONGELA - I["P78"]), (CONGELA + 0.05, "desacelera", VOLTA - CONGELA),
         # 12. o recado e a pergunta
         (VOLTA + 0.25, "registro", 0), (VOLTA + 0.55, "agua", I["P82"] - VOLTA - 0.55), (I["P83"], "agua", I["P84"] - I["P83"]),
         (I["P83"] + 0.1, "escova", 1.0), (I["P84"] + 0.1, "registro", 0), (I["P84"] + 0.7, "brilho", 0),
         (I["P86"] + 0.4, "moedas", 1.4), (GOTA_FIM + 0.6, "gota_lenta", 0)]
    return E


def trilha(dur):
    n = int(dur * SR); x = np.zeros(n); tt_ = np.arange(n) / SR
    piano = lambda m, a=0.12, L=2.2: _nota(hz(m), L, 0.9, ((1, 1.0), (2, 0.35), (3, 0.12), (4.02, 0.05))) * a
    # pulso tipo relógio: acelera a cada salto do contador; no "assustador" vira batida lenta e para no congelamento
    marcas = [0.0, DIA["1"], DIA["3"], DIA["5"], DIA["7"], DIA["15"], DIA["30"], ASSUSTA, CONGELA]
    passos = [1.20, 1.05, 0.95, 0.85, 0.75, 0.64, 0.54, 0.90, 0.90]
    t = 0.4; k = 0
    while t < CONGELA - 0.2:
        _poe(x, _nota(hz(33), 0.45, 0.16, ((1, 1.0), (2, 0.25))) * 0.32, t)
        tk = int(0.02 * SR); _poe(x, bp(ruido(tk), 3000, 9000) * np.exp(-np.arange(tk) / SR / 0.004) * 0.05, t + 0.005)
        t += float(np.interp(t, marcas, passos)); k += 1
    # drone grave (Lá menor): do começo até o congelamento, cada vez mais seco (o filtro fecha nos saltos do contador)
    d = np.zeros(n); _drone(d, 0.0, CONGELA, (45, 52), 0.06, entra=1.2, sai=0.05)
    sec = np.interp(tt_, [0, DIA["5"], DIA["15"], DIA["30"], ASSUSTA], [1.0, 0.8, 0.6, 0.45, 0.45])
    x += lp(d, 1800) * sec + lp(d, 300) * (1 - sec)
    # pad (cordas procedurais) até o dia 7
    _drone(x, 0.0, DIA["7"] + 0.4, (57, 60, 64), 0.025, entra=1.5, sai=1.4)
    # arpejo "de água" (agudo, como gotas) até o dia 5
    t = 0.6; k = 0; notas = [76, 79, 83, 79, 76, 72, 74, 79]
    while t < DIA["5"] - 0.3:
        a = 0.045 * float(np.interp(t, [0, DIA["3"], DIA["5"]], [1.0, 0.75, 0.0]))
        _poe(x, _nota(hz(notas[k % len(notas)]), 1.0, 0.3, ((1, 1.0), (3.0, 0.1), (4.2, 0.05))) * a, t); t += 0.6; k += 1
    # a parte mais assustadora: drone com trêmulo que desacelera e para no congelamento
    _drone(x, ASSUSTA, CONGELA + 0.6, (33, 40, 45), 0.08, trem=6.0, entra=0.6, sai=0.6)
    # a água volta: Dó maior suave (piano + cordas), termina na gota final
    prog = [(48, (60, 64, 67)), (53, (60, 65, 69)), (45, (60, 64, 69)), (55, (59, 62, 67))]
    mot = [(72, 1.0), (76, 0.5), (79, 0.5), (77, 1.0), (76, 1.0), (74, 1.0), (72, 0.5), (74, 0.5), (76, 2.0),
           (79, 1.0), (77, 0.5), (76, 0.5), (74, 1.0), (72, 1.0), (71, 1.0), (72, 2.0)]
    bt = 60 / 76; t = VOLTA + 0.35; p = 0; c = 0.0; ac = 0
    while t < TRILHA_FIM - 1.2:
        m, dd = mot[p % len(mot)]; _poe(x, piano(m, 0.09), t)
        if c <= 0:
            b_, acorde = prog[ac % 4]
            _poe(x, piano(b_ - 12, 0.07, 3.4), t)
            _drone(x, t, min(TRILHA_FIM, t + 4 * bt + 0.4), acorde, 0.016, entra=0.6, sai=0.5)
            c = 4 * bt; ac += 1
        t += dd * bt; c -= dd * bt; p += 1
    for m in (48, 60, 64, 67):
        _poe(x, piano(m, 0.07, 2.0), TRILHA_FIM - 1.2)
    g = np.interp(tt_, [0, DIA["1"], DIA["7"], DIA["30"], ASSUSTA, CONGELA, VOLTA, TRILHA_FIM], [0.85, 0.9, 0.95, 1.0, 1.05, 1.0, 0.9, 0.9])
    fade = np.minimum(1, tt_ / 0.4) * np.clip((TRILHA_FIM - tt_) / 0.35, 0, 1)
    y = lp(x, 6500) / (np.abs(x).max() + 1e-9) * fade * g * db(-16.5)
    y[int(TRILHA_FIM * SR):] = 0.0
    for a, b in SIL:
        y[int(a * SR):int(b * SR)] = 0.0
    return y


def _expressividade(voz, mix):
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
    proprios = {"mergulho"}                                     # transições que já têm som próprio nos eventos
    for p in PLANOS[1:]:
        if p["entrada"] in proprios:
            continue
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
        pan = {"whoosh": (1.0, 0.7), "passos": (0.9, 1.0), "motor": (0.75, 1.0), "sirene": (0.7, 1.0), "registro": (1.0, 0.85),
               "porta_aco": (0.85, 1.0), "panela": (1.0, 0.8)}.get(tipo, (1.0, 1.0))
        ef[i:i + len(x), 0] += x * pan[0]; ef[i:i + len(x), 1] += x * pan[1]; usados.append((t0, tipo, d))
    for a, b in SIL:                                            # nada soa no silêncio além da voz
        ef[int(a * SR):int(b * SR)] = 0.0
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
    nz = np.nonzero(np.abs(tr) > 1e-6)[0]; tf = round(float(nz[-1] / SR), 2) if len(nz) else 0.0
    sil = [dict(ini=round(a, 2), fim=round(b, 2), nivel_db=round(float(20 * np.log10(np.sqrt(np.mean((m[int(a * SR):int(b * SR)] ** 2).mean(1))) + 1e-12)), 1))
           for a, b in SIL]
    rel = dict(master_lufs=Im, pico_dbtp=pico, lra_lu=lra, ganho_db=round(ganho, 2), limitador=False, expressividade_preservada=ex,
               voz_acima_da_trilha_db=dict(mediana=round(float(np.median(dif)), 1), minimo=round(float(np.min(dif)), 1)),
               trilha_fim=tf, silencios=sil, nota_silencios="só a voz soa nesses trechos (o nível inclui a voz, se houver fala)")
    (saida / "audio_qa.json").write_text(json.dumps(rel, ensure_ascii=False, indent=1) + "\n")
    (saida / "sfx.json").write_text(json.dumps([dict(t=round(a, 3), tipo=b, dur=c) for a, b, c in sorted(usados, key=lambda r: r[0])], ensure_ascii=False, indent=1) + "\n")
    print(f"master: {Im} LUFS · pico {pico} dBTP · LRA {lra} LU · {len(usados)} efeitos · expressividade {'OK' if ex['ok'] else 'FALHA'} (pior {ex['pior']}) · "
          f"voz acima da trilha: mediana {rel['voz_acima_da_trilha_db']['mediana']} dB, mínimo {rel['voz_acima_da_trilha_db']['minimo']} dB · "
          f"trilha até {tf} s (P87 em {GOTA_FIM:.2f} s) · silêncios {sil}")
