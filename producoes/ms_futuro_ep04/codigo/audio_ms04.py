#!/usr/bin/env python3
"""Minissérie "E se Matheus pudesse ver o futuro de qualquer pessoa?", EP4 (final): áudio no padrão da narração expressiva.
- Voz: narracao/edicoes/ms_futuro_ep04_narracao/voz_final.wav (MiniMax Audio, voz do diretor), sem compressão e sem equalização.
- Trilha procedural (a mesma família dos EPs 1 a 3), pelos trechos do planejamento aprovado:
  - a pergunta e a revelação (P01–P10): pulso grave de suspense, burburinho da manhã;
  - as lembranças em âmbar (P11–P18 e P21–P28): caixinha de música suave e um pouco desafinada (memória);
    no acidente, chuva, motor e freada; no congelamento (P24) a caixinha some e fica só um tom suspenso;
  - "foi planejado?" (P29–P33): pulso grave;
  - a outra visão (P34–P46): suspense com trêmulo; fogo e sirene na cidade destruída;
  - a máquina (P39–P52): zumbido grave que SOBE de tom com a sobrecarga (P51), alarme;
  - a escolha e a descida (P53–P61): percussão crescente (110 → 150 BPM);
  - a implosão (P62): estrondo abafado e meio segundo de silêncio (só a voz);
  - "A cidade foi salva!" até o cartão (P63–P74): tema final quente em tom maior (piano e cordas procedurais), sem nota de
    suspense no fim; o tique-taque do relógio comum no P68.
  Abaixa 12 dB sob a voz (ducking).
- Master SEM limitador: o ganho é o maior que deixa o pico verdadeiro em −1,0 dBTP (no máximo −15,5 LUFS).
- QA "expressividade_preservada" medido no master (±1 dB por frase); a voz fica ≥ 10 dB acima da trilha onde soa."""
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
INI = {p["id"]: p["ini"] for p in PLANOS}
NARR = RAIZ / "narracao/edicoes/ms_futuro_ep04_narracao"
PAL = json.loads((NARR / "voz_palavras.json").read_text()); PAL = PAL["palavras"] if isinstance(PAL, dict) else PAL
FRASES = json.loads((NARR / "direcao_edicao.json").read_text())["frases"]
rng = np.random.default_rng(404)
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)


def w(pal, perto):
    c = [p for p in PAL if p["w"].lower().strip('.,!?…":') == pal.lower()]
    return min(c, key=lambda p: abs(p["ini"] - perto))


I = INI
MEM1, MEM1_FIM = I["P11"], I["P19"]; MEM2, CONGELA, MEM2_FIM = I["P21"], I["P24"], I["P28"]
VISAO, MAQUINA, SOBRE, ESCOLHA, CORRE, IMPLODE, SALVA = I["P34"], I["P39"], I["P51"], I["P53"], I["P56"], I["P62"], I["P63"]
BOOM = w("explosão", 124.6)["ini"] if any("explos" in p["w"].lower() for p in PAL) else IMPLODE + 0.3
BOOM = max(IMPLODE, min(BOOM, I["P63"] - 0.6))
SIL = (BOOM + 0.05, BOOM + 0.55)                     # o meio segundo de silêncio da implosão (só a voz)
CARTAO = I["P74"]


def sfx(tipo, d=0.0):
    n = int(max(0.05, d) * SR); t = np.arange(n) / SR
    if tipo == "chuva":             # chuva constante na calçada (lembrança): ruído filtrado + gotas
        x = bp(ruido(n), 900, 7000) * 0.5 + lp(ruido(n), 400) * 0.3
        for k in range(int(d * 60)):
            i = int(rng.uniform(0, 1) * n); m = min(n - i, int(0.01 * SR))
            if m > 0:
                x[i:i + m] += bp(ruido(m), 2500, 9000) * np.exp(-np.arange(m) / SR / 0.002) * rng.uniform(0.2, 0.8)
        return x * env(n, 0.3, 0.004) * db(-36)
    if tipo == "bola":              # bola de borracha quicando no chão molhado
        x = np.zeros(n); tk = 0.05
        while tk < d - 0.05:
            i = int(tk * SR); m = min(n - i, int(0.08 * SR)); tt = np.arange(m) / SR
            x[i:i + m] += np.sin(2 * np.pi * 140 * tt * (1 - 0.3 * tt / 0.08)) * np.exp(-tt / 0.025) + bp(ruido(m), 600, 3000) * np.exp(-tt / 0.006) * 0.3
            tk += 0.62
        return x * db(-26)
    if tipo == "motor":             # carro chegando na chuva (motor que cresce + chiado do pneu na água)
        f = 55 + 25 * t / max(0.1, d)
        x = lp(signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) * 0.5, 500) + bp(ruido(n), 1500, 6000) * 0.4 * t / max(0.1, d)
        return x * np.minimum(1, (t / max(0.1, d)) ** 1.5) * db(-26)
    if tipo == "tom_suspenso":      # o tempo congelado: um tom agudo e fino, quase parado
        x = np.sin(2 * np.pi * 2093 * t) + 0.4 * np.sin(2 * np.pi * 3136 * t * 1.002)
        return x * env(n, 0.3, 0.3) * db(-44)
    if tipo == "eletrico":          # energia subindo pelos cabos: zumbido elétrico + estalos
        x = signal.square(2 * np.pi * 120 * t) * 0.2 + bp(ruido(n), 2000, 8000) * 0.3 * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * t))
        return x * env(n, 0.05, 0.1) * db(-30)
    if tipo == "faiscas":           # faíscas no console / no transformador: estalos secos em rajada
        x = np.zeros(n)
        for k in range(int(max(0.3, d) * 22)):
            i = int(rng.uniform(0, 0.95) * n); m = min(n - i, int(0.02 * SR))
            if m > 0:
                x[i:i + m] += bp(ruido(m), 3000, 11000) * np.exp(-np.arange(m) / SR / 0.003) * rng.uniform(0.4, 1.2)
        return x * db(-24)
    if tipo == "alarme":            # alarme da sobrecarga: duas notas graves alternando, abafado
        f = np.where((t * 2.2) % 1 < 0.5, 660, 520)
        x = signal.square(2 * np.pi * np.cumsum(f) / SR) * 0.3
        return lp(x, 1800) * env(n, 0.05, 0.2) * db(-34)
    if tipo == "apagao":            # a cidade apagando: queda de energia (tom que desce + baque grave)
        f = 300 * np.exp(-t * 2.5) + 40
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.9) + lp(ruido(n), 200) * np.exp(-t / 0.3) * 0.5
        return x * db(-24)
    if tipo == "alavanca":          # alavanca de metal travando: raspão + clanque
        x = bp(ruido(n), 800, 4000) * 0.2 * np.minimum(1, t / 0.15)
        i = int(min(0.25, d * 0.6) * SR); m = min(n - i, int(0.4 * SR)); tt = np.arange(m) / SR
        x[i:i + m] += sum(np.sin(2 * np.pi * f * tt) * a for f, a in ((420, 1.0), (1130, 0.5), (2710, 0.25))) * np.exp(-tt / 0.08)
        return x * db(-22)
    if tipo == "valvula":           # válvula girando: rangido metálico em pulsos
        x = bp(ruido(n), 500, 2500) * (0.5 + 0.5 * np.sin(2 * np.pi * 3.5 * t)) ** 3
        return x * env(n, 0.1, 0.15) * db(-26)
    if tipo == "tampa":             # tampa de ferro: arrasta, solta e bate na calçada
        x = bp(ruido(n), 300, 2000) * 0.3 * np.minimum(1, t / 0.3)
        i = int(d * 0.7 * SR); m = min(n - i, int(0.5 * SR)); tt = np.arange(m) / SR
        if m > 0:
            x[i:i + m] += (np.sin(2 * np.pi * 180 * tt) + 0.6 * np.sin(2 * np.pi * 517 * tt)) * np.exp(-tt / 0.12) + lp(ruido(m), 1500) * np.exp(-tt / 0.03)
        return x * db(-22)
    if tipo == "passos_metal":      # passos descendo a escada de metal
        x = np.zeros(n); tk = 0.05
        while tk < d - 0.05:
            i = int(tk * SR); m = min(n - i, int(0.15 * SR)); tt = np.arange(m) / SR
            x[i:i + m] += (np.sin(2 * np.pi * 330 * tt) + 0.5 * np.sin(2 * np.pi * 870 * tt)) * np.exp(-tt / 0.04) + bp(ruido(m), 1000, 5000) * np.exp(-tt / 0.01)
            tk += rng.uniform(0.27, 0.33)
        return x * db(-30)
    if tipo == "tremor":            # o chão tremendo na cidade: rumor grave
        x = lp(ruido(n), 90) * (0.6 + 0.4 * np.sin(2 * np.pi * 1.3 * t))
        return x * env(n, 0.4, 0.4) * db(-16)
    if tipo == "vapor":             # vapor saindo do bueiro: chiado
        return bp(ruido(n), 1500, 9000) * env(n, 0.2, 0.4) * db(-34)
    if tipo == "implosao":          # o núcleo implode: sucção ao contrário que sobe até um estrondo abafado (corta seco)
        m = int(0.9 * SR); tt = np.arange(m) / SR
        suc = bp(ruido(m), 300, 4000) * (tt / 0.9) ** 3
        bo = int(1.2 * SR); tb = np.arange(bo) / SR
        boom = lp(ruido(bo), 160) * np.exp(-tb / 0.18) * 2.0 + np.sin(2 * np.pi * 45 * tb) * np.exp(-tb / 0.25)
        y = np.concatenate([suc * 0.5, boom]); return lp(y, 900) * db(-10)
    if tipo == "comemora":          # gente comemorando ao longe: vozes sem palavras crescendo + palmas
        x = lp(bp(ruido(n), 300, 2500), 2200) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.9 * t + 1)) * 0.6
        for k in range(int(d * 18)):
            i = int(rng.uniform(0.1, 0.95) * n); m = min(n - i, int(0.03 * SR))
            if m > 0:
                x[i:i + m] += bp(ruido(m), 1000, 6000) * np.exp(-np.arange(m) / SR / 0.006) * rng.uniform(0.3, 0.9)
        return x * env(n, 0.5, 0.5) * db(-30)
    if tipo == "desfaz":            # o anel tentando abrir e se desfazendo: cintilar que desafina e some
        a = M1.sfx("cintila", 0)
        tt = np.arange(len(a)) / SR
        return a * np.exp(-tt / 0.35) * db(-4)
    if tipo == "brilho_sai":        # o último brilho saindo do olho: arpejo agudo descendo e sumindo
        x = np.zeros(int(1.4 * SR))
        for k, f in enumerate((3136, 2637, 2093, 1568)):
            i = int(k * 0.12 * SR); m = len(x) - i; tt = np.arange(m) / SR
            x[i:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.35) * (0.6 - 0.1 * k)
        return x * db(-30)
    if tipo in ("tilintar_branco", "vidro_reverso", "passos_eco", "racha", "tom_agudo", "fogo", "onibus", "domino"):
        return M3.sfx(tipo, d)
    if tipo in ("explosao", "sirene", "carro", "falha", "vento", "bipe", "destrocos"):
        return M2.sfx(tipo, d)
    return M1.sfx(tipo, d)


def eventos():
    E = [(0.0, "murmurio", MEM1 - 0.1), (I["P02"] + 0.4, "cintila", 0), (I["P08"] + 0.2, "onibus", 0),
         # lembrança 1 (âmbar)
         (MEM1 + 0.1, "rebobinar", 0), (I["P13"] + 0.55, "cintila", 0), (I["P16"] + 0.2, "whoosh", 0.25), (I["P17"] + 0.3, "fogo", 2.4),
         (I["P18"], "whoosh", 0.25), (I["P20"] + 0.5, "cintila", 0),
         # lembrança 2: o acidente na chuva
         (MEM2, "rebobinar", 0), (MEM2, "chuva", CONGELA - MEM2), (MEM2 + 0.1, "bola", I["P22"] - MEM2 + 0.3),
         (I["P22"] + 0.1, "motor", CONGELA - I["P22"] - 0.1), (I["P23"] + 0.35, "pneu", 0), (I["P23"] + 0.2, "sting", 0),
         (CONGELA, "tom_suspenso", I["P25"] - CONGELA + 0.2), (I["P25"], "chuva", MEM2_FIM - I["P25"]), (I["P25"] + 0.1, "carro", 0),
         (I["P26"] + 0.6, "cintila", 0), (I["P27"] + 0.1, "mergulho", 1.2),
         # "foi planejado?"
         (I["P28"], "murmurio", VISAO - I["P28"]), (I["P29"] + 0.1, "coracao", I["P30"] - I["P29"]),
         # a outra visão
         (VISAO, "cintila", 0), (VISAO + 0.15, "sting", 0), (I["P35"] + 0.3, "mergulho", 1.4), (I["P36"], "fogo", I["P39"] - I["P36"]),
         (I["P36"] + 0.2, "sirene", I["P38"] - I["P36"]), (I["P37"] + 0.6, "racha", 0.7), (I["P38"] + 0.1, "mergulho", 1.6),
         (I["P41"], "eletrico", I["P42"] - I["P41"]), (I["P42"] + 0.05, "explosao", 0), (I["P43"] + 0.1, "apagao", 0),
         (I["P45"] + 0.05, "whoosh", 0.25), (I["P46"] + 0.1, "coracao", I["P47"] - I["P46"]),
         (I["P47"] + 0.3, "bipe", 0), (I["P48"] + 0.2, "bipe", 0), (I["P49"] + 0.5, "alavanca", 0.6),
         (SOBRE + 0.3, "faiscas", 1.6), (SOBRE + 0.6, "alarme", I["P53"] - SOBRE - 0.6), (I["P52"] + 0.2, "whoosh", 0.25),
         # a escolha e a descida
         (ESCOLHA, "impacto_grave", 0), (ESCOLHA + 0.2, "murmurio", CORRE - ESCOLHA), (I["P54"] + 0.25, "cintila", 0),
         (CORRE, "corrida", I["P57"] - CORRE), (CORRE, "tremor", I["P59"] - CORRE), (CORRE + 0.4, "faiscas", 0.8),
         (CORRE + 0.3, "vapor", 1.5), (CORRE + 0.2, "sirene", 1.7),
         (I["P57"] + 0.1, "tampa", I["P58"] - I["P57"] + 0.3), (I["P58"] + 0.5, "passos_metal", I["P59"] - I["P58"] - 0.5),
         (I["P59"] + 0.05, "alavanca", 0.5), (I["P59"] + 0.2, "valvula", I["P60"] - I["P59"]), (I["P60"] + 0.05, "racha", 0.8),
         (I["P59"], "alarme", BOOM - I["P59"]), (I["P60"], "faiscas", 0.9), (I["P61"] + 0.05, "alavanca", 0.4),
         (BOOM - 0.9, "implosao", 0),
         # a cidade salva e o fim
         (SALVA + 0.2, "comemora", I["P64"] - SALVA + 0.8), (I["P64"], "passos", I["P65"] - I["P64"]),
         (I["P65"] + 0.8, "brilho_sai", 0), (I["P66"] + 0.9, "desfaz", 0), (I["P68"], "tique", I["P69"] - I["P68"]),
         (I["P70"], "passos", I["P71"] - I["P70"]), (CARTAO + 0.2, "brilho", 0)]
    return E


def caixinha(x, a, b, notas, amp=0.05, bt=0.42, desafina=0.006):
    """Caixinha de música: notas agudas com decaimento rápido, um pouco desafinadas (memória)."""
    t = a; k = 0
    while t < b - 0.3:
        m = notas[k % len(notas)]; f = hz(m) * (1 + desafina * np.sin(k * 1.7))
        _poe(x, _nota(f, 1.4, 0.45, ((1, 1.0), (2.0, 0.2), (3.01, 0.15), (5.4, 0.06))) * amp, t)
        t += bt * (1.0 if k % 4 != 3 else 2.0); k += 1


def trilha(dur):
    n = int(dur * SR); x = np.zeros(n); tt_ = np.arange(n) / SR
    piano = lambda m, a=0.12, L=2.2: _nota(hz(m), L, 0.9, ((1, 1.0), (2, 0.35), (3, 0.12), (4.02, 0.05))) * a
    # 1) a pergunta e a revelação: pulso grave
    _drone(x, 0.0, MEM1, (36, 43), 0.08, trem=5.0, entra=0.8)
    t = 0.5
    while t < MEM1 - 0.4:
        _poe(x, _nota(hz(31), 0.5, 0.2, ((1, 1.0), (2, 0.3))) * 0.35, t); t += 1.15
    # 2) lembrança 1: caixinha de música (Lá menor), cordas graves
    _drone(x, MEM1, MEM1_FIM, (45, 52), 0.04, entra=0.6)
    caixinha(x, MEM1 + 0.3, MEM1_FIM, [81, 76, 72, 76, 79, 77, 76, 74, 72, 76, 74, 69], amp=0.06)
    # 3) o segredo: suspense grave
    _drone(x, MEM1_FIM, MEM2, (34, 41), 0.07, trem=4.0, entra=0.5)
    # 4) lembrança 2: caixinha mais escura; no congelamento ela some (só o tom suspenso nos efeitos)
    _drone(x, MEM2, CONGELA, (40, 47), 0.05, entra=0.3, sai=0.05)
    caixinha(x, MEM2 + 0.1, CONGELA, [76, 72, 69, 72, 75, 74, 72, 71], amp=0.05, bt=0.36, desafina=0.01)
    caixinha(x, I["P25"] + 0.2, MEM2_FIM, [69, 72, 76, 81, 79, 76], amp=0.045, bt=0.45, desafina=0.008)
    _drone(x, I["P25"], MEM2_FIM + 0.4, (45, 52, 57), 0.04, entra=0.4)
    # 5) "foi planejado?": pulso grave
    _drone(x, MEM2_FIM, VISAO, (34, 41, 46), 0.07, trem=4.5, entra=0.6)
    t = I["P29"]
    while t < VISAO - 0.3:
        _poe(x, _nota(hz(29), 0.5, 0.2, ((1, 1.0), (2, 0.3))) * 0.35, t); t += 0.95
    # 6) a visão: suspense com trêmulo
    _drone(x, VISAO, MAQUINA, (33, 40, 45), 0.09, trem=6.0, entra=0.3)
    # 7) a máquina: zumbido grave que sobe de tom com a sobrecarga
    a0, a1 = int(MAQUINA * SR), int(ESCOLHA * SR); tm = np.arange(a1 - a0) / SR; tg = tm + MAQUINA
    f = np.interp(tg, [MAQUINA, SOBRE, I["P52"], ESCOLHA], [55, 58, 82, 70])
    ph = 2 * np.pi * np.cumsum(f) / SR
    hum = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * signal.sawtooth(3 * ph)) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.8 * tm))
    hum *= np.minimum(1, tm / 0.6) * np.interp(tg, [MAQUINA, SOBRE, I["P52"], ESCOLHA - 0.2, ESCOLHA], [0.10, 0.12, 0.2, 0.18, 0.0])
    x[a0:a1] += lp(hum, 1200)
    _drone(x, MAQUINA, SOBRE, (38, 45, 50), 0.05, trem=3.0, entra=0.5)
    _drone(x, SOBRE, ESCOLHA, (38, 39, 45), 0.06, trem=9.0, entra=0.2, sai=0.02)
    # 8) a escolha e a descida: percussão crescente (110 → 150 BPM) com drone de tensão
    _drone(x, ESCOLHA, BOOM, (36, 43, 48), 0.07, trem=5.0, entra=0.5, sai=0.02)
    t = ESCOLHA + 0.4
    while t < BOOM - 0.15:
        bpm = float(np.interp(t, [ESCOLHA, CORRE, I["P59"], BOOM], [96, 112, 140, 158])); bt = 60 / bpm
        kick = _nota(55, 0.3, 0.09, ((1, 1.0), (1.5, 0.3))) * 0.45
        _poe(x, kick, t)
        sn = int(0.12 * SR); _poe(x, bp(ruido(sn), 800, 6000) * np.exp(-np.arange(sn) / SR / 0.03) * 0.12, t + bt)
        if t > CORRE:
            hh = int(0.05 * SR); _poe(x, bp(ruido(hh), 6000, 12000) * np.exp(-np.arange(hh) / SR / 0.01) * 0.06, t + bt / 2)
            _poe(x, bp(ruido(hh), 6000, 12000) * np.exp(-np.arange(hh) / SR / 0.01) * 0.06, t + 1.5 * bt)
        t += 2 * bt
    # 9) depois da implosão: grave que se acomoda até "A cidade foi salva!"
    _drone(x, SIL[1], SALVA + 0.3, (36, 43), 0.05, entra=0.3, sai=0.3)
    # 10) tema final quente (Dó maior), piano + cordas; termina em acorde maior
    prog = [(48, (60, 64, 67)), (53, (60, 65, 69)), (45, (60, 64, 69)), (55, (59, 62, 67))]
    mot = [(76, 1.0), (79, 0.5), (77, 0.5), (76, 1.0), (72, 1.0), (74, 1.0), (76, 0.5), (74, 0.5), (72, 2.0),
           (69, 1.0), (72, 0.5), (74, 0.5), (76, 1.0), (79, 1.0), (77, 1.0), (76, 0.5), (74, 0.5), (76, 2.0)]
    bt = 60 / 72; t = SALVA + 0.15; p = 0; c = 0.0; ac = 0
    fim_tema = dur - 2.6
    while t < fim_tema:
        m, dd = mot[p % len(mot)]; _poe(x, piano(m, 0.10), t)
        if c <= 0:
            b_, acorde = prog[ac % 4]
            _poe(x, piano(b_ - 12, 0.08, 3.6), t)
            _drone(x, t, min(dur, t + 4 * bt + 0.4), acorde, 0.018, entra=0.6, sai=0.5)
            c = 4 * bt; ac += 1
        t += dd * bt; c -= dd * bt; p += 1
    for m in (48, 60, 64, 67, 72):                       # o acorde final de Dó maior (sem suspense)
        _poe(x, piano(m, 0.08, 4.0), fim_tema)
    _drone(x, fim_tema, dur, (48, 55, 60, 64), 0.03, entra=0.3, sai=1.6)
    x[int(SIL[0] * SR):int(SIL[1] * SR)] = 0.0         # o meio segundo de silêncio da implosão
    g = np.interp(tt_, [0, MEM1, VISAO, MAQUINA, SOBRE, ESCOLHA, BOOM, SALVA, dur], [0.85, 0.9, 1.0, 1.0, 1.05, 1.0, 1.1, 0.95, 0.9])
    fade = np.minimum(1, tt_ / 0.5) * np.minimum(1, (dur - tt_) / 1.6)
    return lp(x, 6500) / (np.abs(x).max() + 1e-9) * fade * g * db(-16.5)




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
        tp = {"chicote": "whoosh", "flash": "impacto_grave", "flash_ciano": "cintila", "crash": "whoosh", "fusao": None}.get(p["entrada"], "pop")
        if tp:
            ev.append((max(0.0, p["ini"] - (0.12 if p["entrada"] in ("chicote", "crash") else 0.0)), tp, 0.25))
    for t0, tipo, d in ev:
        x = sfx(tipo, d)
        if x is None:
            continue
        x = x * (db(-6) if tipo in ("pop", "whoosh") and d == 0.25 else 1.0)
        i = int(t0 * SR)
        if i >= N:
            continue
        if SIL[0] <= t0 < SIL[1]:
            continue
        x = x[:N - i]; pan = {"whoosh": (1.0, 0.7), "passos": (0.9, 1.0), "corrida": (0.9, 1.0), "sirene": (0.7, 1.0), "carro": (1.0, 0.6),
                              "motor": (0.75, 1.0), "valvula": (1.0, 0.75), "alavanca": (0.8, 1.0)}.get(tipo, (1.0, 1.0))
        ef[i:i + len(x), 0] += x * pan[0]; ef[i:i + len(x), 1] += x * pan[1]
    s0, s1 = int(SIL[0] * SR), int(SIL[1] * SR)
    ef[s0:s1] *= np.linspace(1, 0, s1 - s0)[:, None] ** 4      # o estrondo corta para o silêncio
    amb = A2.ns["ambiente"](DUR); amb = np.pad(amb, (0, max(0, N - len(amb))))[:N]
    amb[int(VISAO * SR):int(ESCOLHA * SR)] *= 0.0              # dentro da visão e da máquina, sem ambiente de rua
    amb[s0:int(SALVA * SR)] = 0.0
    musica = trilha(DUR)[:N] + amb
    musica = np.pad(musica, (0, max(0, N - len(musica))))[:N]
    e = np.sqrt(np.convolve(pista ** 2, np.ones(int(0.05 * SR)) / int(0.05 * SR), "same"))
    b_, a_ = signal.butter(1, 4.0 / (SR / 2)); g = signal.filtfilt(b_, a_, np.where(e > 0.01, db(-12), 1.0))
    ge = signal.filtfilt(b_, a_, np.where(e > 0.01, db(-5), 1.0))
    mix = np.stack([pista] * 2, 1) + np.stack([musica * g] * 2, 1) + ef * ge[:, None]
    saida = P / "saida"; saida.mkdir(exist_ok=True); bruto = P / "_cache" / "mix_bruto.wav"; bruto.parent.mkdir(exist_ok=True)
    sf.write(bruto, mix.astype(np.float32), SR, subtype="FLOAT")
    I0, pico0, _ = A2.ns["medir"](bruto)
    ganho = min(-15.5 - I0, -1.0 - pico0)              # sem limitador: o pico verdadeiro manda
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(bruto), "-af", f"volume={ganho:.3f}dB", "-c:a", "pcm_s24le", str(saida / "mix.wav")], check=True)
    Im, pico, lra = A2.ns["medir"](saida / "mix.wav")
    m, _ = sf.read(saida / "mix.wav", dtype="float64")
    ex = _expressividade(pista, m)
    mus = musica * g; dif = []
    for p in PAL:
        a, b = int(p["ini"] * SR), int(p["fim"] * SR)
        sel = e[a:b] > 0.01
        if b - a >= int(0.1 * SR) and sel.sum() >= int(0.05 * SR):
            dif.append(10 * np.log10((np.mean(pista[a:b][sel] ** 2) + 1e-12) / (np.mean(mus[a:b][sel] ** 2) + 1e-12)))
    sil_rms = float(20 * np.log10(np.sqrt(np.mean((m[s0:s1] ** 2).mean(1)) + 1e-12) + 1e-12))
    rel = dict(master_lufs=Im, pico_dbtp=pico, lra_lu=lra, ganho_db=round(ganho, 2), limitador=False, expressividade_preservada=ex,
               voz_acima_da_trilha_db=dict(mediana=round(float(np.median(dif)), 1), minimo=round(float(np.min(dif)), 1)),
               silencio_implosao=dict(ini=round(SIL[0], 2), fim=round(SIL[1], 2), nivel_db=round(sil_rms, 1),
                                      nota="só a voz soa nesse meio segundo (o nível inclui a voz, se houver fala)"))
    (saida / "audio_qa.json").write_text(json.dumps(rel, ensure_ascii=False, indent=1) + "\n")
    (saida / "sfx.json").write_text(json.dumps([dict(t=round(a, 3), tipo=b, dur=c) for a, b, c in sorted(ev, key=lambda r: r[0])], ensure_ascii=False, indent=1) + "\n")
    print(f"master: {Im} LUFS · pico {pico} dBTP · LRA {lra} LU · {len(ev)} efeitos · expressividade {'OK' if ex['ok'] else 'FALHA'} (pior {ex['pior']}) · "
          f"voz acima da trilha: mediana {rel['voz_acima_da_trilha_db']['mediana']} dB, mínimo {rel['voz_acima_da_trilha_db']['minimo']} dB · "
          f"silêncio da implosão {SIL[0]:.2f}–{SIL[1]:.2f} s")
