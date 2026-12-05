#!/usr/bin/env python3
"""EP11 "E se você voltasse 100 anos no passado no Brasil?" — áudio no padrão da narração expressiva.
- Voz: narracao/edicoes/ep11_narracao/voz_final.wav (MiniMax, voz do diretor "Kelvyn2"), sem compressão e sem equalização.
- Trilha procedural "de época", baixinha atrás da voz: clima de choro dos anos 1920 (violão de 7 cordas no baixo, cavaquinho
  no contratempo, flauta com um motivo curto), 92 BPM. Seções pelos blocos da narração:
  - viagem (A01–A04): pad misterioso, relógio, brilho subindo; no "1926" (A05) o choro começa;
  - época (A05–K07): choro em Ré maior; nas partes da cidade e do lazer a flauta aparece;
  - sombra (K08–L09: risco de vida, política, desigualdade): Ré menor, mais lento, sem flauta;
  - noite (M01–N06: a volta para casa, a falta, a reflexão): só violão dedilhado e pad;
  - virada (N07) e máquina (O02a–O04b): brilho, suspense; o final (O05 em diante) volta alegre e acaba no "segue".
- Ducking de −12 dB sob a voz; efeitos ligados às ações, baixos (os "pops" de corte quase inaudíveis).
- Master SEM limitador: ganho = o maior que deixa o pico verdadeiro em −1,0 dBTP (no máximo −14 LUFS).
- QA "expressividade_preservada" medido no master (±1 dB por frase)."""
import json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy import ndimage
from scipy import signal

P = Path(__file__).resolve().parents[1]; RAIZ = P.parents[1]
for sub in ("producoes/ep02_presente_videogame/codigo", "producoes/ep04_presidente_economico/codigo", "producoes/ep10_muro/codigo", "narracao/pos"):
    sys.path.insert(0, str(RAIZ / sub))
import audio_ep02 as A2, audio_ep04 as A4                                      # noqa: E402
SR, db, env, bp, lp, ruido = A2.SR, A2.db, A2.env, A2.bp, A2.lp, A2.ruido
PLANOS = json.loads((P / "saida" / "planos.json").read_text()); DUR = PLANOS[-1]["fim"]; N = int(round(DUR * SR))
INI = {p["id"]: p["ini"] for p in PLANOS}; FIMP = {p["id"]: p["fim"] for p in PLANOS}
NARR = RAIZ / "narracao/edicoes/ep11_narracao"
PAL = json.loads((NARR / "voz_palavras.json").read_text()); PAL = PAL["palavras"] if isinstance(PAL, dict) else PAL
FRASES = json.loads((NARR / "direcao_edicao.json").read_text())["frases"]
rng = np.random.default_rng(1111)


def _l(s):
    return s.lower().strip('.,!?…":;()')


def wp(pal, pid, k=1):
    """Início da k-ésima ocorrência de 'pal' a partir do início do plano 'pid' (None se não houver)."""
    c = sorted(p["ini"] for p in PAL if _l(p["w"]) == pal.lower() and p["ini"] >= INI[pid] - 0.1)
    return c[k - 1] if len(c) >= k else None


def _nota(f, d, dec=0.6, harm=((1, 1.0), (2, 0.25), (3, 0.08)), ataque=0.004):
    n = int(d * SR); t = np.arange(n) / SR
    return sum(a * np.sin(2 * np.pi * f * h * t) for h, a in harm) * np.exp(-t / dec) * np.minimum(1, t / ataque)


def _poe(x, y, t0):
    i = int(t0 * SR)
    if i >= len(x) or i < 0:
        return
    m = min(len(y), len(x) - i); x[i:i + m] += y[:m]


def sfx(tipo, d=0.0):
    t_ = lambda n: np.arange(n) / SR
    if tipo == "vibra":          # celular vibrando na mesa (hoje)
        n = int(1.0 * SR); t = t_(n); g = (np.sin(2 * np.pi * 2.5 * t) > 0).astype(float)
        return lp(np.sign(np.sin(2 * np.pi * 150 * t)) * 0.5 + ruido(n) * 0.2, 900) * g * env(n, 0.01, 0.05) * db(-26)
    if tipo == "sino_bonde":     # "dlim-dlim" do bonde
        x = np.zeros(int(1.4 * SR))
        for k in (0.0, 0.28):
            _poe(x, _nota(1320, 1.0, 0.35, ((1, 1.0), (2.76, 0.5), (5.4, 0.25))) + _nota(1980, 1.0, 0.25, ((1, 0.4),)), k)
        return x * db(-26)
    if tipo == "cascos":         # cavalo de carroça no paralelepípedo (d s)
        n = int(d * SR); x = np.zeros(n)
        for k in range(int(d * 4.2)):
            i = int((k / 4.2 + (0.04 if k % 2 else 0)) * SR); m = min(n - i, int(0.07 * SR))
            if m > 0:
                tt = t_(m); x[i:i + m] += (bp(ruido(m), 600, 3500) + 0.6 * np.sin(2 * np.pi * 420 * tt)) * np.exp(-tt / 0.012)
        return x * env(n, 0.3, 0.4) * db(-27)
    if tipo == "buzina_antiga":  # a buzina de pera do automóvel antigo ("fón-fón")
        x = np.zeros(int(0.9 * SR))
        for k in (0.0, 0.38):
            m = int(0.28 * SR); tt = t_(m); f = 330 + 30 * np.sin(2 * np.pi * 5 * tt)
            _poe(x, lp(signal.sawtooth(2 * np.pi * np.cumsum(f) / SR), 1800) * env(m, 0.02, 0.08), k)
        return x * db(-27)
    if tipo == "galinha":        # cacarejo curto
        x = np.zeros(int(0.8 * SR))
        for k, f0 in ((0.0, 700), (0.14, 760), (0.3, 980)):
            m = int(0.1 * SR); tt = t_(m); f = f0 + 400 * tt / 0.1
            _poe(x, bp(signal.sawtooth(2 * np.pi * np.cumsum(f) / SR), 500, 3000) * env(m, 0.005, 0.04), k)
        return x * db(-30)
    if tipo == "rangido":        # porta de madeira / cama
        n = int(0.8 * SR); t = t_(n); f = 300 + 120 * np.sin(2 * np.pi * 1.6 * t)
        return bp(signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * ruido(n)), 400, 2500) * env(n, 0.05, 0.3) * db(-32)
    if tipo == "pena":           # pena riscando o papel (d s)
        n = int(d * SR); t = t_(n)
        return bp(ruido(n), 3000, 9000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 2.7 * t))) ** 2 * env(n, 0.05, 0.1) * db(-32)
    if tipo == "campainha":      # telefone de manivela tocando (sino duplo)
        n = int(1.2 * SR); t = t_(n); g = (np.sin(2 * np.pi * 18 * t) > 0) * 1.0
        return (np.sin(2 * np.pi * 1800 * t) + 0.5 * np.sin(2 * np.pi * 2650 * t)) * g * env(n, 0.01, 0.2) * db(-30)
    if tipo == "tique":          # relógio de parede (d s)
        n = int(d * SR); x = np.zeros(n)
        for k in range(int(d * 2)):
            i = int(k / 2 * SR); m = min(n - i, int(0.03 * SR))
            if m > 0:
                x[i:i + m] += bp(ruido(m), 2000 if k % 2 else 1500, 6000) * env(m, 0.0005, 0.015)
        return x * db(-30)
    if tipo == "radio":          # chiado de rádio sintonizando
        n = int(1.2 * SR); t = t_(n); f = 600 + 500 * np.sin(2 * np.pi * 0.8 * t)
        return (bp(ruido(n), 800, 4000) * 0.6 + 0.3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(n, 0.1, 0.4) * db(-32)
    if tipo == "apito_fabrica":  # o apito a vapor da fábrica
        n = int(1.8 * SR); t = t_(n)
        x = sum(np.sin(2 * np.pi * f * t) for f in (466, 554, 698)) + 0.4 * bp(ruido(n), 400, 2000)
        return lp(x, 3000) * env(n, 0.15, 0.6) * db(-30)
    if tipo == "maquinas":       # teares batendo em ritmo (d s)
        n = int(d * SR); x = np.zeros(n)
        for k in range(int(d * 3)):
            i = int(k / 3 * SR); m = min(n - i, int(0.12 * SR))
            if m > 0:
                tt = t_(m); x[i:i + m] += (lp(ruido(m), 900) + 0.5 * np.sin(2 * np.pi * 110 * tt)) * np.exp(-tt / 0.03) * (1.0 if k % 2 else 0.6)
        return x * env(n, 0.3, 0.4) * db(-26)
    if tipo == "apito_juiz":
        n = int(0.6 * SR); t = t_(n); f = 2900 + 120 * np.sign(np.sin(2 * np.pi * 30 * t))
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.01, 0.1) * db(-30)
    if tipo == "torcida":        # gente torcendo no campinho (d s)
        n = int(d * SR); return bp(ruido(n), 500, 2500) * env(n, 0.4, 0.8) * db(-34)
    if tipo == "projetor":       # projetor de cinema (d s)
        n = int(d * SR); t = t_(n)
        return bp(ruido(n), 1500, 6000) * (0.5 + 0.5 * (np.sin(2 * np.pi * 18 * t) > 0.6)) * env(n, 0.2, 0.3) * db(-34)
    if tipo == "chiado_disco":   # gramofone (d s)
        n = int(d * SR); x = bp(ruido(n), 2000, 8000) * 0.15
        for k in rng.integers(0, max(1, n - 200), size=int(d * 6)):
            x[k:k + 60] += rng.uniform(-1, 1)
        return x * env(n, 0.2, 0.3) * db(-30)
    if tipo == "jornal":         # papel sendo aberto
        n = int(0.6 * SR); return bp(ruido(n), 1500, 7000) * np.abs(np.sin(2 * np.pi * 6 * t_(n))) * env(n, 0.02, 0.2) * db(-28)
    if tipo == "corrente":       # a corrente partindo
        n = int(1.0 * SR); t = t_(n)
        x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / 0.25) for f in (1210, 1687, 2390)) * 0.4 + bp(ruido(n), 2000, 8000) * np.exp(-t / 0.04)
        return x * db(-24)
    if tipo == "notificacoes":   # tempestade de notificações (d s)
        x = np.zeros(int(d * SR))
        for k in range(int(d * 7)):
            _poe(x, _nota(rng.choice([1318.5, 1568.0, 1760.0, 2093.0]), 0.25, 0.08, ((1, 1.0), (2, 0.3))) * 0.6, k / 7 + rng.uniform(0, 0.05))
        return x * env(len(x), 0.05, 0.3) * db(-28)
    if tipo == "suspiro":
        n = int(0.8 * SR); return bp(ruido(n), 200, 900) * env(n, 0.2, 0.5) * db(-34)
    if tipo == "carimbo":
        n = int(0.4 * SR); t = t_(n)
        return (lp(ruido(n), 700) * np.exp(-t / 0.05) + 0.5 * np.sin(2 * np.pi * 90 * t) * np.exp(-t / 0.1)) * db(-22)
    if tipo == "maquina_tempo":  # a máquina acendendo: zumbido que sobe + cintilação
        n = int(d * SR); t = t_(n); f = 80 + 220 * (t / max(d, 1e-3)) ** 2
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.6 + np.sin(2 * np.pi * np.cumsum(f * 3.01) / SR) * 0.2 + bp(ruido(n), 4000, 10000) * 0.15 * (t / d)
        return x * env(n, 0.3, 0.2) * db(-24)
    return A2.sfx(tipo, d) if tipo in ("pop", "whoosh", "impacto_grave", "riser", "passos", "brilho", "ding", "clique", "moedas", "motor",
                                      "relogio", "passaros", "boing", "baque") else A4.sfx(tipo, d)


def eventos():
    I, F = INI, FIMP
    E = [(I["A01"] + 0.2, "motor", 1.2), (I["A02"] + 0.5, "vibra", 0), (I["A03"], "riser", 2.0), (I["A03"] + 0.2, "relogio", 1.6),
         (I["A05"] + 0.6, "sino_bonde", 0), (I["A05"] + 1.0, "passaros", 0), (I["A07b"] + 0.2, "passos", 1.8), (wp("surpreendente", "A08b"), "sino_bonde", 0),
         (I["B01"] + 0.2, "passaros", 0), (I["B02"] + 0.3, "rangido", 0), (I["B07a"] + 0.2, "passos", 1.6), (wp("1926", "B07b"), "ding", 0),
         (I["C01"] + 0.1, "rangido", 0), (I["C02"] + 0.2, "passaros", 0), (wp("bondes", "C04a"), "sino_bonde", 0), (wp("carroças", "C04b") - 0.2, "cascos", 2.6),
         (wp("automóveis", "C04c"), "buzina_antiga", 0), (wp("animais", "D02"), "galinha", 0), (I["D02"] + 0.4, "cascos", 1.8), (I["E01"] + 0.1, "passos", 2.0),
         (wp("desigual", "E07"), "carimbo", 0), (I["E09"] + 0.1, "projetor", F["E09"] - I["E09"] - 0.2), (wp("venda", "G03"), "ding", 0),
         (wp("conversa", "G05") or I["G05"] + 1.0, "passos", 1.0), (wp("ovos", "G07"), "galinha", 0), (wp("sorte", "G13") + 0.75, "boing", 0),
         (wp("telefone", "H03c"), "campainha", 0), (I["H05"] + 0.3, "whoosh", 0.3), (I["H07a"] + 0.2, "pena", F["H07a"] - I["H07a"] - 0.3),
         (wp("caixas", "H07b") or I["H07b"] + 0.4, "baque", 0), (I["H07c"] + 0.1, "tique", F["H07c"] - I["H07c"] - 0.2), (I["H08"] + 0.6, "pena", 2.4),
         (I["H09"] + 0.3, "jornal", 0), (I["H14a"] + 0.2, "jornal", 0), (I["H14b"] + 0.2, "radio", 0), (I["I02"] + 0.3, "apito_fabrica", 0),
         (I["I05c"], "maquinas", F["I05d"] - I["I05c"]), (I["I08"] + 0.2, "relogio", 2.0), (wp("clt", "I10"), "carimbo", 0), (wp("1943", "I11"), "ding", 0),
         (I["J01"] + 0.4, "suspiro", 0), (wp("futebol", "J05"), "apito_juiz", 0), (I["J05"] + 0.6, "torcida", F["J05"] - I["J05"] - 0.6),
         (I["J06"] + 0.1, "projetor", F["J06"] - I["J06"] - 0.2), (I["J08"] + 0.2, "chiado_disco", F["J08"] - I["J08"] - 0.3), (I["J09"] + 0.2, "radio", 0),
         (wp("dinheiro", "J10"), "moedas", 0), (I["K01"] + 0.5, "suspiro", 0), (wp("risco", "K10"), "impacto_grave", 0), (I["L01b"] + 0.1, "jornal", 0),
         (I["L02"] + 0.1, "jornal", 0), (wp("sítio", "L03"), "carimbo", 0), (wp("1888", "L07a"), "corrente", 0), (I["M01"] + 0.2, "passos", 2.4),
         (I["M02"] + 0.4, "suspiro", 0), (I["M02"] + 0.2, "rangido", 0), (wp("funciona", "M04"), "boing", 0), (I["M13"] + 0.3, "notificacoes", F["M13"] - I["M13"] - 0.8),
         (I["N01"] + 0.3, "tique", 3.0), (I["N07"] + 0.1, "riser", 1.5), (wp("máquina", "O02a") - 0.3, "maquina_tempo", 2.5), (wp("2026", "O02b"), "brilho", 0),
         (I["O02b"] + 0.2, "relogio", 1.6), (I["O03"] + 0.4, "passos", 1.2), (wp("comenta", "P03"), "pop", 0.2), (I["FIM"] + 0.1, "brilho", 0)]
    for pal, pid in (("internet", "A06a"), ("celular", "A06b"), ("televisão", "A06c"), ("aplicativos", "A06d"), ("carros", "C03a"), ("motos", "C03b"),
                     ("aplicativo", "G04"), ("geladeiras", "G10"), ("refrigerante", "G14"), ("whatsapp", "H02"), ("videochamada", "I03"),
                     ("netflix", "J02"), ("youtube", "J02"), ("tiktok", "J02"), ("videogame", "J02"), ("mulheres", "L05a"),
                     ("ar-condicionado", "M08"), ("gps", "M09"), ("google", "M10")):
        t = wp(pal, pid)
        if t is not None:
            E.append((t + 0.05, "erro", 0))
    for pal in ("arroz", "feijão", "farinha", "milho"):
        t = wp(pal, "G06")
        if t is not None:
            E.append((t, "pop", 0.2))
    return [e for e in E if e[0] is not None]


# ------------------------------------------------------------------ trilha
def secao(t):
    if t < INI["A05"] - 0.1:
        return "viagem"
    if t < INI["K08"] - 0.1:
        return "epoca"
    if t < INI["M01"] - 0.1:
        return "sombra"
    if t < INI["N07"] - 0.1:
        return "noite"
    if t < INI["O05"] - 0.1:
        return "maquina"
    return "final"


def trilha(dur):
    n = int(dur * SR); x = np.zeros(n); bt = 60 / 92
    hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)
    maior = [(62, 66, 69), (59, 62, 66), (64, 67, 71), (57, 61, 64)]        # D Bm Em A
    menor = [(62, 65, 69), (58, 62, 65), (55, 58, 62), (57, 61, 64)]        # Dm Bb Gm A
    noite = [(62, 66, 69, 73), (55, 59, 62, 66), (59, 62, 66, 69), (57, 62, 64)]   # Dmaj7 Gmaj7 Bm7 Asus
    flauta = [(81, 0.5), (78, 0.5), (76, 0.5), (74, 0.5), (76, 1), (78, 1), (74, 0.5), (73, 0.5), (71, 0.5), (73, 0.5), (74, 2)]
    tt = INI["A05"] - 0.05; k = 0
    while tt < dur - 0.5:
        sec = secao(tt + 0.01)
        if sec == "maquina":
            tt = INI["O05"] - 0.05; k = 0; continue
        lento = sec in ("sombra", "noite"); b = bt * (1.25 if lento else 1.0); dc = 4 * b
        ac = {"epoca": maior, "final": maior, "sombra": menor, "noite": noite}[sec][k % 4]
        a0 = int(tt * SR); m = min(n - a0, int(dc * SR))
        if m <= 0:
            break
        tm = np.arange(m) / SR
        pad = sum(np.sin(2 * np.pi * hz(f) * tm) + 0.2 * np.sin(2 * np.pi * hz(f) * 2 * tm) for f in ac[:3])
        x[a0:a0 + m] += pad * np.minimum(1, tm / 0.5) * np.minimum(1, (m / SR - tm) / 0.5) * (0.05 if sec != "noite" else 0.08)
        violao = ((1, 1.0), (2, 0.5), (3, 0.25), (4, 0.12))
        if sec in ("epoca", "final", "sombra"):
            # baixaria do 7 cordas: fundamental no tempo 1, quinta no 3, passagem nas colcheias do 4
            _poe(x, _nota(hz(ac[0] - 24), 0.9, 0.35, violao) * 0.5, tt)
            _poe(x, _nota(hz(ac[2] - 24), 0.9, 0.35, violao) * 0.45, tt + 2 * b)
            if sec != "sombra":
                nxt = {"epoca": maior, "final": maior}[sec][(k + 1) % 4][0] - 24
                for j, mi in enumerate((ac[0] - 24 + 2, nxt - 1)):
                    _poe(x, _nota(hz(mi), 0.4, 0.2, violao) * 0.35, tt + 3 * b + j * b / 2)
                # cavaquinho no contratempo (acorde agudo, abafado)
                for j in range(4):
                    _poe(x, sum(_nota(hz(f + 12), 0.18, 0.05, ((1, 1.0), (2, 0.6), (3, 0.3))) for f in ac[:3]) * 0.1, tt + j * b + b / 2)
            else:
                for j in range(4):    # na sombra: só o violão dedilhando, sem contratempo
                    _poe(x, _nota(hz(ac[j % 3]), 0.9, 0.4, violao) * 0.16, tt + j * b)
        if sec == "noite":            # dedilhado lento em arpejo
            for j in range(8):
                _poe(x, _nota(hz(ac[j % len(ac)] - (12 if j % 4 == 0 else 0)), 1.2, 0.6, violao) * 0.18, tt + j * b / 2)
        if sec in ("epoca", "final") and k % 4 == 0 and (sec == "final" or (INI["C01"] <= tt < INI["E06"]) or (INI["J01"] <= tt < INI["J10"]) or tt < INI["B01"]):
            p = 0.0                   # a flauta: só na rua, no lazer e no final
            for mi, dd in flauta:
                _poe(x, _nota(hz(mi), dd * b + 0.15, 0.6 + dd * 0.3, ((1, 1.0), (2, 0.12), (3, 0.04)), ataque=0.04) * 0.13, tt + p * b); p += dd
        tt += dc; k += 1
    # viagem: pad misterioso (Ré com nona) e brilho subindo; o "1926" corta para o choro
    a1 = int((INI["A05"] - 0.05) * SR); tm = np.arange(a1) / SR; L = a1 / SR
    via = sum(np.sin(2 * np.pi * hz(f) * tm) for f in (50, 57, 64, 76)) * 0.06
    via += np.sin(2 * np.pi * hz(88) * tm) * (0.5 + 0.5 * np.sin(2 * np.pi * 6 * tm)) * 0.03 * np.clip((tm - INI["A03"]) / 3, 0, 1)
    x[:a1] += via * np.minimum(1, tm / 1.0) * np.minimum(1, (L - tm) / 0.1)
    # máquina (N07 → O05): suspense crescendo, brilho na máquina; cai no silêncio curto antes do "porque"
    a0, a1 = int((INI["N07"] - 0.05) * SR), int((INI["O05"] - 0.1) * SR); tm = np.arange(a1 - a0) / SR; L = len(tm) / SR
    sus = (np.sin(2 * np.pi * hz(38) * tm) + 0.5 * np.sin(2 * np.pi * hz(50) * tm)) * 0.25
    sus += np.sin(2 * np.pi * hz(81) * tm) * (0.5 + 0.5 * np.sin(2 * np.pi * 7 * tm)) * 0.05 * np.minimum(1, tm / 4)
    tm_m = INI["O02a"] - INI["N07"]
    sus += sum(np.sin(2 * np.pi * hz(f) * tm) for f in (74, 78, 81, 86)) * 0.04 * np.clip((tm - tm_m) / 1.5, 0, 1)
    x[a0:a1] += sus * np.minimum(1, tm / 1.0) * np.minimum(1, (L - tm) / 0.25)
    t = np.arange(n) / SR
    g = np.interp(t, [0, INI["A05"], INI["K08"], INI["M01"], INI["N07"], INI["O05"], dur], [0.8, 0.9, 0.85, 0.8, 0.9, 0.95, 0.95])
    fade = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 1.5)
    return lp(x, 7000) / (np.abs(x).max() + 1e-9) * fade * g * db(-14)


def expressividade_master(voz, mix):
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
        x = sfx(tipo, d) * (db(-8) if (tipo == "pop" and d == 0.25) else (db(-4) if tipo in ("whoosh", "impacto_grave") and d == 0.25 else 1.0))
        i = int(t0 * SR)
        if i >= N or x is None:
            continue
        x = x[:N - i]; pan = {"whoosh": (1.0, 0.7), "passos": (0.9, 1.0), "cascos": (0.7, 1.0), "sino_bonde": (1.0, 0.75)}.get(tipo, (1.0, 1.0))
        ef[i:i + len(x), 0] += x * pan[0]; ef[i:i + len(x), 1] += x * pan[1]
    musica = trilha(DUR) + A2.ns["ambiente"](DUR)
    e = np.sqrt(np.convolve(pista ** 2, np.ones(int(0.05 * SR)) / int(0.05 * SR), "same"))
    b_, a_ = signal.butter(1, 4.0 / (SR / 2)); g = signal.filtfilt(b_, a_, np.where(e > 0.004, db(-12), 1.0))
    ge = signal.filtfilt(b_, a_, np.where(e > 0.004, db(-5), 1.0))
    # margem mínima: onde a voz soa, a trilha fica ≥ 10 dB abaixo dela (finais de frase ditos baixinho ficavam a 5 dB);
    # o ganho extra segue o mínimo numa janela de 0,3 s e é suavizado (4 Hz) para não "bombear"
    w = int(0.05 * SR); em = np.sqrt(np.convolve((musica * g) ** 2, np.ones(w) / w, "same"))
    ext = np.where(e > 0.004, np.minimum(1.0, e * db(-10) / (em + 1e-9)), 1.0)
    ext = ndimage.minimum_filter1d(ext, int(0.3 * SR)); g = g * np.clip(signal.filtfilt(b_, a_, ext), 0.05, 1.0)
    mix = np.stack([pista] * 2, 1) + np.stack([musica * g] * 2, 1) + ef * ge[:, None]
    saida = P / "saida"; saida.mkdir(exist_ok=True); bruto = P / "_cache" / "mix_bruto.wav"; bruto.parent.mkdir(exist_ok=True)
    sf.write(bruto, mix.astype(np.float32), SR, subtype="FLOAT")
    sf.write(P / "_cache" / "musica_so.wav", (musica * g).astype(np.float32), SR, subtype="FLOAT")
    I0, pico0, _ = A2.ns["medir"](bruto)
    ganho = min(-14.0 - I0, -1.0 - pico0)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(bruto), "-af", f"volume={ganho:.3f}dB", "-c:a", "pcm_s24le", str(saida / "mix.wav")], check=True)
    I, pico, lra = A2.ns["medir"](saida / "mix.wav")
    m, _ = sf.read(saida / "mix.wav", dtype="float64")
    ex = expressividade_master(pista, m)
    mus = musica * g; dif = []
    for p in PAL:
        a, b = int(p["ini"] * SR), int(p["fim"] * SR)
        if b - a >= int(0.1 * SR):
            dif.append(10 * np.log10((np.mean(pista[a:b] ** 2) + 1e-12) / (np.mean(mus[a:b] ** 2) + 1e-12)))
    rel = dict(master_lufs=I, pico_dbtp=pico, lra_lu=lra, ganho_db=round(ganho, 2), limitador=False, expressividade_preservada=ex,
               voz_acima_da_trilha_db=dict(mediana=round(float(np.median(dif)), 1), minimo=round(float(np.min(dif)), 1)))
    (saida / "audio_qa.json").write_text(json.dumps(rel, ensure_ascii=False, indent=1) + "\n")
    (saida / "sfx.json").write_text(json.dumps([dict(t=round(a, 3), tipo=b, dur=c) for a, b, c in sorted(ev)], ensure_ascii=False, indent=1) + "\n")
    print(f"master: {I} LUFS · pico {pico} dBTP · LRA {lra} LU · {len(ev)} efeitos · expressividade {'OK' if ex['ok'] else 'FALHA'} (pior {ex['pior']}) · "
          f"voz acima da trilha: mediana {rel['voz_acima_da_trilha_db']['mediana']} dB, mínimo {rel['voz_acima_da_trilha_db']['minimo']} dB")
