#!/usr/bin/env python3
"""EP11 "E se você voltasse 100 anos no passado no Brasil?": grafismo 2D próprio.
- Ícones de HOJE (genéricos, sem logotipo de nenhuma empresa): rede sem fio, celular, TV, entrega, moto, carro, telas,
  streaming, vídeo, vídeo curto, videogame, mensagem, busca, GPS, geladeira, lata, micro-ondas, liquidificador, ar-condicionado…
  Cada "não existe…" vira um ícone que é riscado.
- Objetos de 1926 (em tom sépia): envelope com selo, telefone de manivela, rádio de madeira, gramofone, pena, caixa de correio,
  folhinha, carta escrita à mão, jornal com cabeçalho "MODO CURIOSO", fogão a lenha, lampião, placa de Petri, seringa…
- Mapas do Brasil (contorno simplificado desenhado aqui), linhas do tempo só com as datas faladas, balança, cartelas.
- Objetos na cena: carroça com cavalo, galinhas, fumaça de chaminé, faísca do bonde, pombos, notas musicais.
Nada de marca de terceiros. Marca do canal só em "MODO CURIOSO" (ID-004).
"""
import math, sys
from pathlib import Path
import numpy as np, skia

RAIZ = Path(__file__).resolve().parents[3]
for sub in ("ep02_presente_videogame", "ep08_clone", "ep09_dias_de_vida", "ep10_muro"):
    sys.path.insert(0, str(RAIZ / "producoes" / sub / "codigo"))
import graficos_ep02 as GF                                       # noqa: E402
import graficos_ep08 as G8                                       # noqa: E402
import graficos_ep09 as G9                                       # noqa: E402
import graficos_ep10 as G10                                      # noqa: E402
from graficos_ep02 import pt, borda, pop, ease, centro, texto_contorno, ROBOTO, NUNITO, AMARELO, BRANCO, ESCURO, OW, OH   # noqa: E402,F401
from graficos_ep08 import _blur, _rr, silhueta_pessoa, VERDE, VERMELHO   # noqa: E402,F401

SEPIA = 0xFFE9D3A8; SEPIA_ESC = 0xFF6A4A2A; PAPEL = 0xFFF3E6C4; TINTA = 0xFF2A1E14; MADEIRA = 0xFF8A5A32; MADEIRA_ESC = 0xFF4A2E18
LATAO = 0xFFD9A84A; AZUL = 0xFF3FA7F0; CIANO = 0xFF5FE0FF; CINZA = 0xFF8A93A5; ROSA = 0xFFFF6FA0; VERDE_C = 0xFF4CC46A
TERRA = 0xFF9A7650; CAFE = 0xFF3A2414


def _cl(x):
    return min(1.0, max(0.0, x))


def _sup(t, sepia=False, cores=None):
    s = skia.Surface(OW, OH); cv = s.getCanvas()
    if cores:
        GF.fundo_insert(cv, t, *cores)
    elif sepia:
        GF.fundo_insert(cv, t, 0xFF24160C, 0xFF5A3A1E)
    else:
        GF.fundo_insert(cv, t)
    return s, cv


def titulo(cv, txt, k, y=0.16, tam=104, cor=AMARELO):
    if k > 0 and txt:
        centro(cv, txt, OW / 2, OH * y, tam * pop(k), cor)


def sombra_circ(cv, x, y, r):
    cv.drawCircle(x, y + r * 0.1, r, pt(0xFF000000, 0.35, MaskFilter=_blur(r * 0.12)))


# ====================================================================== ícones de hoje (2026)
def _celular(cv, x, y, h, tela=0xFF1E2A44, cor=0xFF222831):
    w = h * 0.52
    cv.drawRRect(_rr(x - w / 2, y - h / 2, w, h, w * 0.18), pt(cor))
    cv.drawRRect(_rr(x - w / 2 + w * 0.07, y - h / 2 + h * 0.06, w * 0.86, h * 0.86, w * 0.1), pt(tela))
    return x - w / 2 + w * 0.07, y - h / 2 + h * 0.06, w * 0.86, h * 0.86


def _wifi(cv, x, y, r, cor):
    for i in range(3):
        rr = r * (0.35 + 0.3 * i); p = skia.Path(); p.addArc(skia.Rect.MakeXYWH(x - rr, y - rr, 2 * rr, 2 * rr), 225, 90)
        cv.drawPath(p, borda(cor, r * 0.12))
    cv.drawCircle(x, y, r * 0.11, pt(cor))


def _tv(cv, x, y, r):
    cv.drawRRect(_rr(x - r * 0.75, y - r * 0.5, r * 1.5, r * 0.95, r * 0.08), pt(0xFF222831))
    cv.drawRect(skia.Rect.MakeXYWH(x - r * 0.66, y - r * 0.42, r * 1.32, r * 0.78), pt(0xFF3F7FD0))
    p = skia.Path(); p.moveTo(x - r * 0.12, y - r * 0.18); p.lineTo(x + r * 0.2, y - r * 0.03); p.lineTo(x - r * 0.12, y + r * 0.12); p.close()
    cv.drawPath(p, pt(BRANCO))
    cv.drawRect(skia.Rect.MakeXYWH(x - r * 0.3, y + r * 0.47, r * 0.6, r * 0.07), pt(0xFF222831))


def _moto(cv, x, y, r, cor=0xFFE53B3B):
    for dx in (-0.45, 0.45):
        cv.drawCircle(x + dx * r, y + r * 0.25, r * 0.22, borda(0xFF222831, r * 0.09))
    p = skia.Path(); p.moveTo(x - r * 0.45, y + r * 0.2); p.lineTo(x - r * 0.1, y - r * 0.05); p.lineTo(x + r * 0.3, y - r * 0.05); p.lineTo(x + r * 0.45, y + r * 0.2)
    cv.drawPath(p, borda(cor, r * 0.13))
    cv.drawLine(x + r * 0.25, y - r * 0.05, x + r * 0.15, y - r * 0.32, borda(0xFF222831, r * 0.08))
    cv.drawRRect(_rr(x - r * 0.5, y - r * 0.45, r * 0.32, r * 0.3, r * 0.04), pt(0xFFF0A020))


def _carro(cv, x, y, r, cor=0xFF3F7FD0):
    cv.drawRRect(_rr(x - r * 0.75, y - r * 0.12, r * 1.5, r * 0.38, r * 0.12), pt(cor))
    p = skia.Path(); p.moveTo(x - r * 0.45, y - r * 0.12); p.lineTo(x - r * 0.25, y - r * 0.42); p.lineTo(x + r * 0.3, y - r * 0.42); p.lineTo(x + r * 0.5, y - r * 0.12); p.close()
    cv.drawPath(p, pt(cor)); cv.drawRect(skia.Rect.MakeXYWH(x - r * 0.2, y - r * 0.36, r * 0.42, r * 0.2), pt(0xFFBFE3FF))
    for dx in (-0.45, 0.45):
        cv.drawCircle(x + dx * r, y + r * 0.27, r * 0.17, pt(0xFF222831))


def _sacola(cv, x, y, r, cor=0xFFE8A53A):
    cv.drawRRect(_rr(x - r * 0.35, y - r * 0.2, r * 0.7, r * 0.6, r * 0.06), pt(cor))
    p = skia.Path(); p.addArc(skia.Rect.MakeXYWH(x - r * 0.18, y - r * 0.42, r * 0.36, r * 0.4), 180, 180); cv.drawPath(p, borda(0xFF7A4A10, r * 0.06))


def _geladeira(cv, x, y, r, aberta=0.0):
    cv.drawRRect(_rr(x - r * 0.42, y - r * 0.8, r * 0.84, r * 1.6, r * 0.1), pt(0xFFE9EEF2))
    cv.drawRRect(_rr(x - r * 0.42, y - r * 0.8, r * 0.84, r * 1.6, r * 0.1), borda(0xFF8A93A5, r * 0.05))
    cv.drawLine(x - r * 0.42, y - r * 0.25, x + r * 0.42, y - r * 0.25, borda(0xFF8A93A5, r * 0.05))
    for yy in (-0.55, 0.1):
        cv.drawLine(x + r * 0.28, y + yy * r, x + r * 0.28, y + (yy + 0.25) * r, borda(0xFF8A93A5, r * 0.06))


def _microondas(cv, x, y, r):
    cv.drawRRect(_rr(x - r * 0.75, y - r * 0.42, r * 1.5, r * 0.84, r * 0.08), pt(0xFFD9DEE4))
    cv.drawRRect(_rr(x - r * 0.65, y - r * 0.32, r * 0.95, r * 0.64, r * 0.06), pt(0xFF2A3440))
    for i in range(3):
        cv.drawCircle(x + r * 0.5, y - r * 0.18 + i * r * 0.18, r * 0.05, pt(0xFF5A6470))


def _liquidificador(cv, x, y, r):
    p = skia.Path(); p.moveTo(x - r * 0.3, y - r * 0.7); p.lineTo(x + r * 0.3, y - r * 0.7); p.lineTo(x + r * 0.2, y + r * 0.2); p.lineTo(x - r * 0.2, y + r * 0.2); p.close()
    cv.drawPath(p, pt(0xFFBFE3FF, 0.8)); cv.drawPath(p, borda(0xFF5A6470, r * 0.05))
    cv.drawRRect(_rr(x - r * 0.32, y + r * 0.2, r * 0.64, r * 0.45, r * 0.08), pt(0xFF3A4450))


def _torneira(cv, x, y, r, gota=True):
    cv.drawRRect(_rr(x - r * 0.6, y - r * 0.35, r * 0.75, r * 0.2, r * 0.08), pt(0xFFB8C2CC))
    cv.drawRRect(_rr(x + r * 0.05, y - r * 0.35, r * 0.2, r * 0.4, r * 0.06), pt(0xFFB8C2CC))
    cv.drawRect(skia.Rect.MakeXYWH(x - r * 0.35, y - r * 0.5, r * 0.12, r * 0.18), pt(0xFF8A93A5))
    if gota:
        cv.drawCircle(x + r * 0.15, y + r * 0.2, r * 0.06, pt(AZUL))


def _controle(cv, x, y, r):
    p = skia.Path(); p.addRRect(_rr(x - r * 0.7, y - r * 0.28, r * 1.4, r * 0.56, r * 0.28)); cv.drawPath(p, pt(0xFF2A2F3A))
    cv.drawRect(skia.Rect.MakeXYWH(x - r * 0.48, y - r * 0.05, r * 0.3, r * 0.1), pt(BRANCO)); cv.drawRect(skia.Rect.MakeXYWH(x - r * 0.38, y - r * 0.15, r * 0.1, r * 0.3), pt(BRANCO))
    for dx, dy, c in ((0.38, -0.1, 0xFF4CC46A), (0.5, 0.02, 0xFFE53B3B), (0.26, 0.02, 0xFF3FA7F0), (0.38, 0.14, AMARELO)):
        cv.drawCircle(x + dx * r, y + dy * r, r * 0.06, pt(c))


def _play(cv, x, y, r, cor=0xFFE53B3B, fundo=None):
    if fundo:
        cv.drawRRect(_rr(x - r * 0.62, y - r * 0.42, r * 1.24, r * 0.84, r * 0.2), pt(fundo))
    p = skia.Path(); p.moveTo(x - r * 0.18, y - r * 0.25); p.lineTo(x + r * 0.28, y); p.lineTo(x - r * 0.18, y + r * 0.25); p.close(); cv.drawPath(p, pt(cor))


def _balao(cv, x, y, r, cor=VERDE_C, pontos=True):
    cv.drawRRect(_rr(x - r * 0.6, y - r * 0.4, r * 1.2, r * 0.75, r * 0.3), pt(cor))
    p = skia.Path(); p.moveTo(x - r * 0.35, y + r * 0.3); p.lineTo(x - r * 0.5, y + r * 0.6); p.lineTo(x - r * 0.1, y + r * 0.33); p.close(); cv.drawPath(p, pt(cor))
    if pontos:
        for i in range(3):
            cv.drawCircle(x - r * 0.28 + i * r * 0.28, y - r * 0.03, r * 0.08, pt(BRANCO))


def _lupa(cv, x, y, r, cor=0xFF3A4450):
    cv.drawRRect(_rr(x - r * 0.8, y - r * 0.22, r * 1.6, r * 0.44, r * 0.22), pt(BRANCO)); cv.drawRRect(_rr(x - r * 0.8, y - r * 0.22, r * 1.6, r * 0.44, r * 0.22), borda(CINZA, r * 0.05))
    cv.drawCircle(x - r * 0.55, y - r * 0.02, r * 0.1, borda(cor, r * 0.05)); cv.drawLine(x - r * 0.48, y + r * 0.06, x - r * 0.4, y + r * 0.13, borda(cor, r * 0.05))


def _pin(cv, x, y, r, cor=0xFFE53B3B):
    p = skia.Path(); p.moveTo(x, y + r * 0.6); p.quadTo(x - r * 0.45, y + r * 0.05, x - r * 0.42, y - r * 0.18)
    p.addArc(skia.Rect.MakeXYWH(x - r * 0.42, y - r * 0.6, r * 0.84, r * 0.84), 180, 180); p.quadTo(x + r * 0.45, y + r * 0.05, x, y + r * 0.6)
    cv.drawPath(p, pt(cor)); cv.drawCircle(x, y - r * 0.18, r * 0.15, pt(BRANCO))


def _ar_cond(cv, x, y, r):
    cv.drawRRect(_rr(x - r * 0.8, y - r * 0.3, r * 1.6, r * 0.5, r * 0.12), pt(0xFFF1F4F6)); cv.drawRRect(_rr(x - r * 0.8, y - r * 0.3, r * 1.6, r * 0.5, r * 0.12), borda(CINZA, r * 0.04))
    cv.drawLine(x - r * 0.65, y + r * 0.08, x + r * 0.65, y + r * 0.08, borda(CINZA, r * 0.04))
    for i in range(3):
        xx = x - r * 0.4 + i * r * 0.4
        p = skia.Path(); p.moveTo(xx, y + r * 0.3); p.quadTo(xx + r * 0.1, y + r * 0.45, xx, y + r * 0.6); cv.drawPath(p, borda(CIANO, r * 0.05))


def _chuveiro(cv, x, y, r):
    cv.drawLine(x - r * 0.4, y - r * 0.6, x + r * 0.1, y - r * 0.6, borda(0xFFB8C2CC, r * 0.08))
    cv.drawRRect(_rr(x - r * 0.05, y - r * 0.65, r * 0.4, r * 0.18, r * 0.06), pt(0xFFB8C2CC))
    for i in range(5):
        xx = x + r * 0.0 + i * r * 0.08
        cv.drawLine(xx, y - r * 0.4, xx - r * 0.05, y + r * 0.35, borda(CIANO, r * 0.035))
    p = skia.Path(); p.moveTo(x + r * 0.5, y + r * 0.2); p.quadTo(x + r * 0.6, y - r * 0.05, x + r * 0.5, y - r * 0.3); cv.drawPath(p, borda(0xFFFF9A6A, r * 0.04))


def _sino(cv, x, y, r, cor=AMARELO):
    p = skia.Path(); p.moveTo(x - r * 0.45, y + r * 0.3); p.quadTo(x - r * 0.35, y - r * 0.5, x, y - r * 0.5); p.quadTo(x + r * 0.35, y - r * 0.5, x + r * 0.45, y + r * 0.3); p.close()
    cv.drawPath(p, pt(cor)); cv.drawCircle(x, y + r * 0.4, r * 0.1, pt(cor))


def _coracao(cv, x, y, r, cor=ROSA):
    G8.coracao(cv, x, y, r * 0.5, cor)


def _documento(cv, x, y, r, cor=BRANCO, linhas=5, foto=False):
    cv.drawRRect(_rr(x - r * 0.45, y - r * 0.6, r * 0.9, r * 1.2, r * 0.06), pt(cor))
    for i in range(linhas):
        cv.drawLine(x - r * 0.3 + (0.25 * r if foto and i < 2 else 0), y - r * 0.38 + i * r * 0.2, x + r * 0.3, y - r * 0.38 + i * r * 0.2, borda(CINZA, r * 0.05))
    if foto:
        cv.drawRect(skia.Rect.MakeXYWH(x - r * 0.33, y - r * 0.48, r * 0.22, r * 0.28), pt(0xFF9AB8D8))


def _cartao(cv, x, y, r):
    cv.drawRRect(_rr(x - r * 0.65, y - r * 0.4, r * 1.3, r * 0.8, r * 0.1), pt(0xFF3A4FA0))
    cv.drawRect(skia.Rect.MakeXYWH(x - r * 0.45, y - r * 0.15, r * 0.25, r * 0.18), pt(LATAO))
    for i in range(3):
        rr = r * (0.15 + 0.12 * i); p = skia.Path(); p.addArc(skia.Rect.MakeXYWH(x + r * 0.25 - rr, y - rr, 2 * rr, 2 * rr), -45, 90); cv.drawPath(p, borda(BRANCO, r * 0.05))


def _video_chamada(cv, x, y, r):
    cv.drawRRect(_rr(x - r * 0.6, y - r * 0.4, r * 0.9, r * 0.8, r * 0.12), pt(0xFF3FA7F0))
    p = skia.Path(); p.moveTo(x + r * 0.32, y - r * 0.12); p.lineTo(x + r * 0.62, y - r * 0.32); p.lineTo(x + r * 0.62, y + r * 0.32); p.lineTo(x + r * 0.32, y + r * 0.12); p.close()
    cv.drawPath(p, pt(0xFF3FA7F0)); silhueta_pessoa(cv, x - r * 0.15, y + r * 0.35, r * 0.6, BRANCO)


def _lata(cv, x, y, r, cor=0xFF2E9A6A):
    # lata genérica: verde com faixa reta clara (vermelho com onda branca lembrava a identidade de uma marca de refrigerante)
    cv.drawRRect(_rr(x - r * 0.28, y - r * 0.5, r * 0.56, r * 1.0, r * 0.08), pt(cor))
    cv.drawRect(skia.Rect.MakeXYWH(x - r * 0.28, y - r * 0.5, r * 0.56, r * 0.08), pt(0xFFC8CDD2))
    cv.drawRect(skia.Rect.MakeXYWH(x - r * 0.28, y - r * 0.06, r * 0.56, r * 0.16), pt(0xFFF2E6B0))


def _prato(cv, x, y, r):
    cv.drawOval(skia.Rect.MakeXYWH(x - r * 0.7, y - r * 0.25, r * 1.4, r * 0.55), pt(BRANCO)); cv.drawOval(skia.Rect.MakeXYWH(x - r * 0.45, y - r * 0.13, r * 0.9, r * 0.32), pt(0xFFF0B04A))
    for i in range(3):
        xx = x - r * 0.2 + i * r * 0.2; p = skia.Path(); p.moveTo(xx, y - r * 0.3); p.quadTo(xx + r * 0.1, y - r * 0.45, xx, y - r * 0.62); cv.drawPath(p, borda(0xFFDDDDDD, r * 0.04))


def _amigos(cv, x, y, r):
    for dx, c in ((-0.28, 0xFF3FA7F0), (0.28, 0xFFFF9A3A)):
        silhueta_pessoa(cv, x + dx * r, y + r * 0.55, r * 1.0, c)


ICONES = {
    "wifi": lambda cv, x, y, r: _wifi(cv, x, y + r * 0.2, r, AZUL),
    "celular": lambda cv, x, y, r: _celular(cv, x, y, r * 1.2),
    "sem_sinal": lambda cv, x, y, r: (_celular(cv, x, y, r * 1.2), _wifi(cv, x, y + r * 0.1, r * 0.4, CINZA)),
    "tv": _tv, "moto": _moto, "carro": _carro,
    "entrega": lambda cv, x, y, r: (_celular(cv, x - r * 0.35, y, r * 1.0), _sacola(cv, x - r * 0.35, y + r * 0.05, r * 0.5), _moto(cv, x + r * 0.45, y + r * 0.3, r * 0.6)),
    "telas": lambda cv, x, y, r: (silhueta_pessoa(cv, x - r * 0.1, y + r * 0.7, r * 1.4, 0xFF5A6470), _celular(cv, x + r * 0.25, y - r * 0.15, r * 0.45, tela=CIANO)),
    "moedas": lambda cv, x, y, r: [cv.drawCircle(x + dx * r, y + dy * r, r * 0.3, pt(LATAO)) or cv.drawCircle(x + dx * r, y + dy * r, r * 0.3, borda(0xFF8A6A1A, r * 0.05))
                                   for dx, dy in ((-0.3, 0.15), (0.3, 0.15), (0.0, -0.2))],
    "geladeira": _geladeira, "lata": _lata, "microondas": _microondas, "liquidificador": _liquidificador, "torneira": _torneira,
    "controle": _controle, "streaming": lambda cv, x, y, r: _play(cv, x, y, r, BRANCO, 0xFF5B3FB0),
    "video": lambda cv, x, y, r: _play(cv, x, y, r, BRANCO, 0xFF1F8A8C),
    "video_curto": lambda cv, x, y, r: (_celular(cv, x, y, r * 1.2, tela=0xFF101018), G8.ondas_voz(cv, x, y, r * 0.3, 0.3, 1.0) if False else None,
                                        [cv.drawCircle(x + (i - 1) * r * 0.16, y - r * 0.1, r * 0.06, pt([ROSA, CIANO, BRANCO][i])) for i in range(3)],
                                        _play(cv, x, y + r * 0.2, r * 0.5, BRANCO)),
    "mensagem": lambda cv, x, y, r: _balao(cv, x, y, r), "busca": _lupa, "gps": _pin, "ar_condicionado": _ar_cond, "chuveiro": _chuveiro,
    "notificacao": _sino, "curtida": _coracao, "curriculo": lambda cv, x, y, r: _documento(cv, x, y, r, foto=True), "videochamada": _video_chamada,
    "carteira_digital": lambda cv, x, y, r: (_celular(cv, x, y, r * 1.2), _documento(cv, x, y, r * 0.55, cor=0xFFBFE3FF, linhas=3, foto=True)),
    "aproximacao": _cartao, "relogio_rapido": lambda cv, x, y, r: G10.relogio_rapido(cv, x, y, r * 0.55, 1.0, 1.0),
    "comida": _prato, "amigos": _amigos, "ao_vivo": lambda cv, x, y, r: (cv.drawRRect(_rr(x - r * 0.7, y - r * 0.28, r * 1.4, r * 0.56, r * 0.1), pt(0xFFE53B3B)),
                                                                        centro(cv, "AO VIVO", x, y + r * 0.13, r * 0.36, BRANCO)),
}


def icone(cv, x, y, r, tipo, k=1.0, kx=0.0, fundo=True):
    """Ícone de hoje dentro de um círculo branco, com pop de entrada (k) e o X vermelho (kx)."""
    if k <= 0:
        return
    s = pop(k); r *= s
    if fundo:
        sombra_circ(cv, x, y, r); cv.drawCircle(x, y, r, pt(BRANCO)); cv.drawCircle(x, y, r, borda(ESCURO, r * 0.07))
    cv.save(); cv.translate(x, y); cv.scale(0.62, 0.62); ICONES[tipo](cv, 0, 0, r); cv.restore()
    if kx > 0:
        cv.drawCircle(x, y, r, pt(0xFF000000, 0.25 * _cl(kx * 2)))
        G8.risco(cv, x, y, r * 0.85, kx)


def insert_riscados(t, itens, titulo_=None, k_tit=1.0, cols=None, sepia=False, raio=None):
    """itens: [(tipo, k_entra, k_risca, rotulo)]: ícones grandes num grid, cada um entra e é riscado na sua palavra."""
    s, cv = _sup(t, sepia)
    n = len(itens); cols = cols or (1 if n == 1 else 2)
    linhas = math.ceil(n / cols); r = raio or (300 if n == 1 else (190 if n <= 4 else 150))
    y0 = OH * (0.42 if n == 1 else (0.36 if linhas == 1 else 0.28))
    dy = (OH * 0.52) / max(1, linhas - 1) if linhas > 1 else 0
    if linhas == 2:
        dy = OH * 0.26
    if OW > OH:      # tela larga (16:9): o grupo desce para o meio da tela
        y0 += OH * 0.08
    for i, (tipo, ke, kx, rot) in enumerate(itens):
        c, l = i % cols, i // cols
        nc = min(cols, n - l * cols)
        x = OW / 2 + (c - (nc - 1) / 2) * min(OW * 0.42, 560)    # na tela larga (16:9) os ícones ficam juntos no meio
        y = y0 + l * dy
        icone(cv, x, y, r, tipo, ke, kx)
        if rot and ke > 0:
            centro(cv, rot, x, y + r * 1.35, 66 * pop(ke), BRANCO)
    titulo(cv, titulo_, k_tit)
    return GF.snap(s)


# ====================================================================== túnel do tempo
def insert_tunel(t, f, k_in=1.0, queda=0.0):
    """Túnel do tempo: anéis girando para o centro; o ano corre de 2026 até 1926 (f = 0 → 1); a silhueta cai girando."""
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.clear(0xFF05060E)
    cx, cy = OW / 2, OH * 0.47; vel = 1.0 + 3.0 * f
    for i in range(26):
        ph = ((t * 0.55 * vel + i / 26) % 1.0); r = 40 + (ph ** 2.2) * 1500
        cor = [0xFF5FB8FF, 0xFFB57BFF, 0xFFFFC21F, 0xFFE9D3A8][i % 4]
        cv.save(); cv.translate(cx, cy); cv.rotate(t * 40 * vel + i * 17)
        p = skia.Path(); p.addOval(skia.Rect.MakeXYWH(-r, -r * 0.82, 2 * r, 1.64 * r)); cv.drawPath(p, borda(cor, 6 + 18 * ph, 0.25 + 0.55 * ph * k_in))
        cv.restore()
    for i in range(80):    # riscos de velocidade
        a = i * 2.39996; d = ((t * 0.9 * vel + i * 0.137) % 1.0)
        r0, r1 = 60 + d * 900, 60 + d * 900 + 80 + 260 * d
        cv.drawLine(cx + math.cos(a) * r0, cy + math.sin(a) * r0, cx + math.cos(a) * r1, cy + math.sin(a) * r1, borda(BRANCO, 2 + 3 * d, 0.35 * d))
    cv.drawCircle(cx, cy, 160, pt(0xFFFFF1C2, 0.7, MaskFilter=_blur(90)))
    ano = int(round(2026 - 100 * ease(f)))
    e = pop(min(1.0, k_in * 2)); f_ = skia.Font(ROBOTO, 250 * e)
    txt = str(ano); w = f_.measureText(txt); texto_contorno(cv, txt, cx - w / 2, OH * 0.2, f_, AMARELO if ano > 1926 else 0xFFFFE6A0, w=14)
    if queda > 0:
        cv.save(); cv.translate(cx + 40 * math.sin(t * 2), cy + 120 + 140 * math.sin(t * 1.3)); cv.rotate(t * 160); s_ = 1.0 - 0.5 * queda
        cv.scale(s_, s_); silhueta_pessoa(cv, 0, 150, 300, 0xFF101420); cv.restore()
    return GF.snap(s)


def carimbo(cv, x, y, txt, tam, k, cor=0xFFC8231F, ang=-12):
    """Carimbo que bate (escala 1,6 → 1) com borda dupla."""
    if k <= 0:
        return
    e = 1.0 + 0.6 * (1 - ease(k)); a = _cl(k * 3)
    cv.save(); cv.translate(x, y); cv.rotate(ang); cv.scale(e, e)
    f = skia.Font(ROBOTO, tam); w = f.measureText(txt)
    r = skia.Rect.MakeXYWH(-w / 2 - tam * 0.25, -tam * 0.9, w + tam * 0.5, tam * 1.2)
    cv.drawRRect(skia.RRect.MakeRectXY(r, tam * 0.12, tam * 0.12), borda(cor, tam * 0.09, a))
    cv.drawString(txt, -w / 2, tam * 0.05, f, pt(cor, a)); cv.restore()


# ====================================================================== mapa do Brasil (contorno simplificado próprio)
BR = [(-60.0, 5.2), (-58.5, 1.8), (-56.0, 2.0), (-54.0, 2.3), (-51.6, 4.3), (-50.0, 1.8), (-48.5, -0.6), (-46.0, -1.2), (-44.4, -2.4), (-41.5, -2.9),
      (-38.4, -3.7), (-37.2, -4.8), (-35.2, -5.4), (-34.8, -7.3), (-35.2, -9.2), (-36.9, -10.8), (-38.5, -13.0), (-39.0, -15.6), (-39.4, -18.2),
      (-40.3, -20.4), (-41.9, -22.4), (-43.2, -23.0), (-44.8, -23.4), (-46.6, -24.1), (-48.5, -25.9), (-48.7, -28.4), (-49.9, -29.9), (-51.4, -31.6),
      (-52.6, -33.1), (-53.4, -33.7), (-53.6, -32.3), (-55.6, -30.9), (-57.6, -30.2), (-56.2, -28.6), (-55.0, -27.1), (-54.6, -25.6), (-54.2, -24.0),
      (-55.4, -22.4), (-57.8, -22.1), (-58.0, -20.0), (-58.2, -17.6), (-60.2, -16.2), (-60.5, -13.9), (-62.6, -13.0), (-65.2, -11.6), (-66.0, -9.8),
      (-68.7, -11.0), (-70.6, -11.0), (-72.6, -10.0), (-73.9, -7.4), (-72.9, -5.2), (-70.0, -4.3), (-69.5, -1.5), (-69.9, 0.6), (-67.3, 2.0),
      (-64.6, 1.4), (-63.4, 3.9), (-61.0, 4.4)]
CIDADES = {"SÃO PAULO": (-46.6, -23.5), "RIO DE JANEIRO": (-43.2, -22.9), "SALVADOR": (-38.5, -13.0), "RECIFE": (-34.9, -8.05), "BELO HORIZONTE": (-43.9, -19.9),
           "PORTO ALEGRE": (-51.2, -30.0), "BELÉM": (-48.5, -1.45), "MANAUS": (-60.0, -3.1), "CUIABÁ": (-56.1, -15.6), "FORTALEZA": (-38.5, -3.7)}


def mapa_xy(lon, lat, cx=None, cy=None, esc=21.0):
    cx = OW / 2 if cx is None else cx; cy = OH * 0.5 if cy is None else cy
    return cx + (lon + 53.5) * esc, cy + (-(lat + 14.5)) * esc


def mapa_brasil(cv, cx=None, cy=None, esc=21.0, cor=0xFF4F8A3A, contorno=0xFFF3E6C4, a=1.0):
    cx = OW / 2 if cx is None else cx; cy = OH * 0.5 if cy is None else cy
    p = skia.Path(); x0, y0 = mapa_xy(*BR[0], cx, cy, esc); p.moveTo(x0, y0)
    for lon, lat in BR[1:]:
        p.lineTo(*mapa_xy(lon, lat, cx, cy, esc))
    p.close()
    cv.drawPath(p, pt(0xFF000000, 0.4 * a, MaskFilter=_blur(18)))
    cv.drawPath(p, pt(cor, a)); cv.drawPath(p, borda(contorno, 7, a))
    return p


def insert_mapa(t, modo, k=1.0, ks=None, f=0.0, titulo_=None):
    """Mapas: 'capitais' (alfinetes em SP e no Rio; ks = (k_sp, k_rio)), 'rural' (campos e poucas cidades), 'regioes' (regiões
    apagadas e "?"), 'carta' (envelope viajando entre duas cidades, f = progresso), 'industria' (SP com chaminés crescendo),
    'postos' (poucas cruzes de saúde), 'servicos' (água, luz e esgoto mudando por região), 'racha' (o mapa rachando)."""
    s, cv = _sup(t, sepia=modo in ("rural", "carta", "racha", "regioes"))
    e = pop(min(1.0, k * 1.6)); cx, cy, esc = OW / 2, OH * 0.52, 21.0 * e
    cor = {"rural": 0xFF6E9A3A, "regioes": 0xFF6E9A3A, "racha": 0xFF8A7A5A}.get(modo, 0xFF4F8A3A)
    pth = mapa_brasil(cv, cx, cy, esc, cor)
    ks = ks or ()
    if modo == "capitais":
        for i, nome in enumerate(("SÃO PAULO", "RIO DE JANEIRO")):
            kk = ks[i] if i < len(ks) else 0.0
            if kk > 0:
                x, y = mapa_xy(*CIDADES[nome], cx, cy, esc); _pin(cv, x, y - 40 * pop(kk), 90 * pop(kk))
                centro(cv, nome, x + (-150 if i == 0 else -40), y + (95 if i == 0 else -120), 58 * pop(kk), BRANCO)
    elif modo == "rural":
        cv.save(); cv.clipPath(pth, doAntiAlias=True); rng = np.random.default_rng(3)
        for i in range(160):
            x, y = cx + rng.uniform(-420, 420) * e, cy + rng.uniform(-420, 420) * e
            if rng.random() < _cl(k * 1.5 - i / 220):
                for j in range(4):
                    cv.drawLine(x - 18, y + j * 9, x + 18, y + j * 9 - 4, borda([0xFF3A6A2A, 0xFFB8A24A, 0xFF5A8A3A][i % 3], 5))
        cv.restore()
        for nome in ("SÃO PAULO", "RIO DE JANEIRO", "SALVADOR", "RECIFE"):
            x, y = mapa_xy(*CIDADES[nome], cx, cy, esc); cv.drawCircle(x, y, 14 * e, pt(BRANCO)); cv.drawCircle(x, y, 14 * e, borda(ESCURO, 4))
    elif modo == "regioes":
        cv.save(); cv.clipPath(pth, doAntiAlias=True)
        for i, (lon, lat) in enumerate(((-62, -5), (-41, -7), (-54, -14), (-52, -27), (-45, -18))):
            if i == 4:
                continue
            x, y = mapa_xy(lon, lat, cx, cy, esc); kk = _cl(k * 2.5 - i * 0.35)
            cv.drawCircle(x, y, 260 * e, pt(0xFF0A0A12, 0.75 * kk, MaskFilter=_blur(60)))
            if kk > 0.3:
                G10.interrogacao_grande(cv, x, y + 40, 150 * pop(kk), t, kk, BRANCO)
        cv.restore()
        x, y = mapa_xy(-45, -20, cx, cy, esc); cv.drawCircle(x, y, 22, pt(AMARELO)); G8.silhueta_pessoa(cv, x, y - 26, 90, ESCURO)
    elif modo == "carta":
        a, b = mapa_xy(*CIDADES["RIO DE JANEIRO"], cx, cy, esc), mapa_xy(*CIDADES["SALVADOR"], cx, cy, esc)
        for (x, y) in (a, b):
            cv.drawCircle(x, y, 18, pt(BRANCO)); cv.drawCircle(x, y, 18, borda(ESCURO, 5))
        p = skia.Path(); p.moveTo(*a); p.quadTo((a[0] + b[0]) / 2 + 260, (a[1] + b[1]) / 2, *b)
        cv.drawPath(p, skia.Paint(AntiAlias=True, Color=BRANCO, Style=skia.Paint.kStroke_Style, StrokeWidth=6, PathEffect=skia.DashPathEffect.Make([22, 18], -t * 60)))
        u = ease(f); mx = (1 - u) ** 2 * a[0] + 2 * (1 - u) * u * ((a[0] + b[0]) / 2 + 260) + u * u * b[0]; my = (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * ((a[1] + b[1]) / 2) + u * u * b[1]
        envelope(cv, mx, my, 150, 1.0)
        dias = int(1 + 9 * u); centro(cv, f"{dias} DIA" + ("S" if dias > 1 else ""), OW / 2, OH * 0.86, 90, AMARELO) if f > 0.02 else None
    elif modo == "industria":
        x, y = mapa_xy(*CIDADES["SÃO PAULO"], cx, cy, esc); cv.drawCircle(x, y, 26, pt(BRANCO))
        for i, (dx, h) in enumerate(((-90, 1.0), (-30, 1.3), (40, 0.9), (100, 1.15), (-150, 0.7))):
            hh = 200 * h * _cl(k * 2.2 - i * 0.18)
            if hh > 1:
                cv.drawRect(skia.Rect.MakeXYWH(x + dx - 16, y - hh, 32, hh), pt(0xFF9A4A32)); cv.drawRect(skia.Rect.MakeXYWH(x + dx - 20, y - hh, 40, 14), pt(0xFF6A3222))
                fumaca(cv, x + dx, y - hh - 10, 50, t + i)
        centro(cv, "SÃO PAULO", x - 60, y + 110, 64, BRANCO)
    elif modo == "postos":
        for i, nome in enumerate(("SÃO PAULO", "RIO DE JANEIRO", "SALVADOR")):
            kk = _cl(k * 2 - i * 0.3)
            if kk > 0:
                x, y = mapa_xy(*CIDADES[nome], cx, cy, esc); cruz_saude(cv, x, y - 30, 55 * pop(kk))
        cv.save(); cv.clipPath(pth, doAntiAlias=True)
        x, y = mapa_xy(-58, -8, cx, cy, esc); cv.drawCircle(x, y, 360 * e, pt(0xFF0A0A12, 0.5 * k, MaskFilter=_blur(80))); cv.restore()
    elif modo == "servicos":
        regs = ((-46.0, -23.0), (-60.0, -5.0), (-40.0, -8.0), (-53.0, -28.0), (-55.0, -14.0))
        for i, (lon, lat) in enumerate(regs):
            x, y = mapa_xy(lon, lat, cx, cy, esc); kk = _cl(k * 2.0 - i * 0.2); tem = (i == 0) or (i == 3 and math.sin(t * 2) > 0)
            for j, tipo in enumerate(("agua", "luz", "esgoto")):
                on = tem or (j == (int(t * 1.5 + i) % 3))
                servico(cv, x + (j - 1) * 64, y, 28 * pop(kk), tipo, on) if kk > 0 else None
    elif modo == "racha":
        rng = np.random.default_rng(7); cv.save(); cv.clipPath(pth, doAntiAlias=True)
        for i in range(6):
            x, y = cx + rng.uniform(-200, 200), cy + rng.uniform(-300, 300); L_ = _cl(k * 2 - i * 0.2) * 600
            p = skia.Path(); p.moveTo(x, y); ang = rng.uniform(0, 6.28)
            for j in range(8):
                ang += rng.uniform(-0.8, 0.8); x += math.cos(ang) * L_ / 8; y += math.sin(ang) * L_ / 8; p.lineTo(x, y)
            cv.drawPath(p, borda(0xFF1A110C, 10))
        cv.restore()
    titulo(cv, titulo_, k, y=0.12)
    return GF.snap(s)


def cruz_saude(cv, x, y, r):
    cv.drawCircle(x, y, r, pt(BRANCO)); cv.drawRect(skia.Rect.MakeXYWH(x - r * 0.18, y - r * 0.6, r * 0.36, r * 1.2), pt(0xFFE53B3B)); cv.drawRect(skia.Rect.MakeXYWH(x - r * 0.6, y - r * 0.18, r * 1.2, r * 0.36), pt(0xFFE53B3B))


def servico(cv, x, y, r, tipo, ligado):
    cor = {"agua": AZUL, "luz": AMARELO, "esgoto": 0xFF8A6A4A}[tipo] if ligado else 0xFF4A4A52
    cv.drawCircle(x, y, r, pt(cor)); cv.drawCircle(x, y, r, borda(ESCURO, 4))
    if tipo == "agua":
        p = skia.Path(); p.moveTo(x, y - r * 0.6); p.quadTo(x + r * 0.5, y + r * 0.1, x, y + r * 0.5); p.quadTo(x - r * 0.5, y + r * 0.1, x, y - r * 0.6); cv.drawPath(p, pt(BRANCO))
    elif tipo == "luz":
        p = skia.Path(); p.moveTo(x + r * 0.1, y - r * 0.6); p.lineTo(x - r * 0.3, y + r * 0.05); p.lineTo(x, y + r * 0.05); p.lineTo(x - r * 0.1, y + r * 0.6); p.lineTo(x + r * 0.3, y - r * 0.1); p.lineTo(x, y - r * 0.1); p.close(); cv.drawPath(p, pt(BRANCO))
    else:
        cv.drawRect(skia.Rect.MakeXYWH(x - r * 0.5, y - r * 0.15, r, r * 0.3), pt(BRANCO))


# ====================================================================== linha do tempo
def insert_linha_tempo(t, marcas, k=1.0, cursor=None, titulo_=None, carimbo_txt=None, k_car=0.0, sepia=True, extra=None):
    """marcas: [(rótulo, posição 0..1, k, destaque)] numa régua horizontal; cursor = posição do ponteiro (0..1) ou None."""
    s, cv = _sup(t, sepia)
    y = OH * 0.5; x0, x1 = OW * 0.1, OW * 0.9; L = (x1 - x0) * ease(min(1.0, k * 1.8))
    cv.drawLine(x0, y, x0 + L, y, borda(PAPEL, 14))
    for rot, pos, kk, dest in marcas:
        if kk <= 0:
            continue
        x = x0 + (x1 - x0) * pos; e = pop(kk)
        cv.drawCircle(x, y, (34 if dest else 22) * e, pt(AMARELO if dest else PAPEL)); cv.drawCircle(x, y, (34 if dest else 22) * e, borda(ESCURO, 6))
        lado = 1 if cursor is not None else (-1 if marcas.index((rot, pos, kk, dest)) % 2 == 0 else 1)
        centro(cv, rot, x, y + lado * 120 + (40 if lado > 0 else 0), (110 if dest else 84) * e, AMARELO if dest else BRANCO)
    if cursor is not None:
        x = x0 + (x1 - x0) * cursor
        p = skia.Path(); p.moveTo(x, y - 50); p.lineTo(x - 30, y - 110); p.lineTo(x + 30, y - 110); p.close(); cv.drawPath(p, pt(0xFFE53B3B))
        centro(cv, "VOCÊ", x, y - 130, 54, 0xFFFF8A80)
    if extra:
        extra(cv, x0, x1, y)
    titulo(cv, titulo_, k, y=0.2)
    if carimbo_txt:
        carimbo(cv, OW / 2, OH * 0.66, carimbo_txt, 120, k_car)
    return GF.snap(s)


# ====================================================================== objetos de 1926
def envelope(cv, x, y, w, k=1.0, selo=True, aberto=0.0):
    if k <= 0:
        return
    w *= pop(k); h = w * 0.62
    cv.drawRect(skia.Rect.MakeXYWH(x - w / 2 + 6, y - h / 2 + 10, w, h), pt(0xFF000000, 0.3, MaskFilter=_blur(10)))
    cv.drawRect(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), pt(PAPEL)); cv.drawRect(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), borda(SEPIA_ESC, w * 0.015))
    p = skia.Path(); p.moveTo(x - w / 2, y - h / 2); p.lineTo(x, y - h / 2 + h * 0.55 * (1 - 2 * aberto)); p.lineTo(x + w / 2, y - h / 2); cv.drawPath(p, borda(SEPIA_ESC, w * 0.015))
    if selo:
        cv.drawRect(skia.Rect.MakeXYWH(x + w * 0.28, y - h * 0.4, w * 0.16, h * 0.28), pt(0xFFC8231F)); cv.drawRect(skia.Rect.MakeXYWH(x + w * 0.29, y - h * 0.38, w * 0.14, h * 0.24), borda(PAPEL, 2))
        cv.drawCircle(x + w * 0.24, y - h * 0.22, w * 0.08, borda(0xFF3A3A44, 3, 0.7))
    for i in range(3):
        cv.drawLine(x - w * 0.25, y + h * 0.05 + i * h * 0.12, x + w * 0.15, y + h * 0.05 + i * h * 0.12, borda(TINTA, 3, 0.6))


def telefone_manivela(cv, x, y, s, t=0.0, toca=0.0):
    cv.save(); cv.translate(x + (math.sin(t * 60) * 6 * toca), y)
    cv.drawRRect(_rr(-s * 0.35, -s * 0.6, s * 0.7, s * 1.15, s * 0.05), pt(MADEIRA)); cv.drawRRect(_rr(-s * 0.35, -s * 0.6, s * 0.7, s * 1.15, s * 0.05), borda(MADEIRA_ESC, 5))
    for dx in (-0.14, 0.14):
        cv.drawCircle(dx * s, -s * 0.45, s * 0.1, pt(LATAO))
    cv.drawCircle(0, -s * 0.05, s * 0.12, pt(0xFF1A1A1A)); cv.drawRect(skia.Rect.MakeXYWH(-s * 0.04, -s * 0.05, s * 0.08, s * 0.32), pt(0xFF1A1A1A))
    cv.drawCircle(0, s * 0.28, s * 0.1, pt(0xFF1A1A1A))
    cv.drawRRect(_rr(-s * 0.52, -s * 0.35, s * 0.1, s * 0.4, s * 0.04), pt(0xFF1A1A1A)); cv.drawLine(-s * 0.47, s * 0.05, -s * 0.42, s * 0.2, borda(0xFF1A1A1A, 5))
    cv.drawLine(s * 0.35, -s * 0.1, s * 0.48, -s * 0.15, borda(0xFF2A2A2A, 6)); cv.drawCircle(s * 0.5, -s * 0.16, s * 0.04, pt(0xFF2A2A2A))
    cv.restore()
    if toca > 0:
        for i in range(3):
            f = (t * 2 + i / 3) % 1.0; r = s * (0.5 + 0.5 * f)
            p = skia.Path(); p.addArc(skia.Rect.MakeXYWH(x - r, y - s * 0.45 - r, 2 * r, 2 * r), -60, 40); cv.drawPath(p, borda(AMARELO, 6, toca * (1 - f)))


def radio(cv, x, y, s, t=0.0, ondas=1.0):
    p = skia.Path(); p.moveTo(x - s * 0.55, y + s * 0.4); p.lineTo(x - s * 0.55, y - s * 0.1); p.quadTo(x - s * 0.55, y - s * 0.6, x, y - s * 0.62)
    p.quadTo(x + s * 0.55, y - s * 0.6, x + s * 0.55, y - s * 0.1); p.lineTo(x + s * 0.55, y + s * 0.4); p.close()
    cv.drawPath(p, pt(MADEIRA)); cv.drawPath(p, borda(MADEIRA_ESC, 6))
    q = skia.Path(); q.addOval(skia.Rect.MakeXYWH(x - s * 0.38, y - s * 0.45, s * 0.76, s * 0.5)); cv.drawPath(q, pt(0xFFD9C08A))
    for i in range(5):
        cv.drawLine(x - s * 0.3 + i * s * 0.15, y - s * 0.4, x - s * 0.3 + i * s * 0.15, y, borda(MADEIRA_ESC, 4))
    for dx in (-0.25, 0.25):
        cv.drawCircle(x + dx * s, y + s * 0.2, s * 0.08, pt(LATAO))
    cv.drawRect(skia.Rect.MakeXYWH(x - s * 0.12, y + s * 0.15, s * 0.24, s * 0.1), pt(0xFFFFE6A0, 0.8))
    for i in range(3):
        f = (t * 0.8 + i / 3) % 1.0; r = s * (0.7 + 1.2 * f)
        for a0 in (-50, 130):
            pp = skia.Path(); pp.addArc(skia.Rect.MakeXYWH(x - r, y - s * 0.2 - r, 2 * r, 2 * r), a0, 100); cv.drawPath(pp, borda(AMARELO, 7, ondas * (1 - f)))


def gramofone(cv, x, y, s, t=0.0):
    cv.drawRRect(_rr(x - s * 0.4, y, s * 0.8, s * 0.35, s * 0.04), pt(MADEIRA)); cv.drawOval(skia.Rect.MakeXYWH(x - s * 0.36, y - s * 0.06, s * 0.72, s * 0.12), pt(0xFF1A1A1A))
    cv.drawLine(x + s * 0.2, y - s * 0.02, x + s * 0.1, y - s * 0.35, borda(LATAO, 8))
    p = skia.Path(); p.moveTo(x + s * 0.1, y - s * 0.35); p.lineTo(x - s * 0.1, y - s * 1.1); p.quadTo(x + s * 0.5, y - s * 1.25, x + s * 0.75, y - s * 0.85); p.close()
    cv.drawPath(p, pt(LATAO)); cv.drawPath(p, borda(0xFF8A6A1A, 5))
    notas(cv, x + s * 0.5, y - s * 1.1, s * 0.5, t)


def notas(cv, x, y, s, t, k=1.0, n=4):
    for i in range(n):
        f = (t * 0.6 + i / n) % 1.0; xx = x + s * 1.2 * f + 20 * math.sin(t * 3 + i); yy = y - s * 1.3 * f
        cv.drawCircle(xx, yy, s * 0.09, pt(AMARELO, k * (1 - f))); cv.drawLine(xx + s * 0.08, yy, xx + s * 0.08, yy - s * 0.32, borda(AMARELO, 5, k * (1 - f)))


def pena(cv, x, y, s, ang=-35):
    cv.save(); cv.translate(x, y); cv.rotate(ang)
    p = skia.Path(); p.moveTo(0, 0); p.quadTo(-s * 0.14, -s * 0.5, 0, -s * 1.0); p.quadTo(s * 0.18, -s * 0.5, 0, 0); cv.drawPath(p, pt(0xFFF5F0E6)); cv.drawPath(p, borda(0xFF9A8A70, 3))
    cv.drawLine(0, 0, 0, -s * 0.95, borda(0xFF9A8A70, 3)); cv.drawLine(0, 0, 0, s * 0.1, borda(TINTA, 5)); cv.restore()


def folhinha(cv, x, y, s, dia="1926", virando=0.0, sub="JANEIRO"):
    cv.drawRect(skia.Rect.MakeXYWH(x - s * 0.4, y - s * 0.5, s * 0.8, s), pt(PAPEL)); cv.drawRect(skia.Rect.MakeXYWH(x - s * 0.4, y - s * 0.5, s * 0.8, s * 0.22), pt(0xFFA8231F))
    centro(cv, sub, x, y - s * 0.34, s * 0.11, PAPEL)
    centro(cv, dia, x, y + s * 0.18, s * 0.34, TINTA)
    if virando > 0:   # a folha do dia anterior sobe dobrando (achatada para cima), com o próprio número
        y0 = y - s * 0.28; h = s * 0.78; ant = str(int(dia) - 1) if dia.isdigit() else dia
        cv.save(); cv.translate(0, y0); cv.scale(1.0, max(0.02, 1 - virando)); cv.translate(0, -y0)
        cv.drawRect(skia.Rect.MakeXYWH(x - s * 0.4, y0, s * 0.8, h), pt(0xFFFFF6DE)); centro(cv, ant, x, y + s * 0.18, s * 0.34, TINTA)
        cv.restore(); cv.drawLine(x - s * 0.4, y0 + h * (1 - virando), x + s * 0.4, y0 + h * (1 - virando), borda(SEPIA_ESC, 3))


def jornal(cv, x, y, w, manchete, sub=None, k=1.0, tremor=0.0, t=0.0, linhas_extra=True):
    """Jornal de 1926 (cabeçalho do canal: "MODO CURIOSO"); manchete em caixa alta, sem retrato."""
    if k <= 0:
        return
    w *= pop(k); h = w * 1.25; dx = math.sin(t * 40) * tremor * 10; dy = math.cos(t * 33) * tremor * 6
    cv.save(); cv.translate(x + dx, y + dy); cv.rotate(-3 + tremor * 2 * math.sin(t * 25))
    cv.drawRect(skia.Rect.MakeXYWH(-w / 2 + 10, -h / 2 + 16, w, h), pt(0xFF000000, 0.35, MaskFilter=_blur(16)))
    cv.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt(0xFFEDE3C8))
    f = skia.Font(ROBOTO, w * 0.12); tw = f.measureText("MODO CURIOSO"); cv.drawString("MODO CURIOSO", -tw / 2, -h / 2 + w * 0.15, f, pt(TINTA))
    cv.drawLine(-w * 0.45, -h / 2 + w * 0.19, w * 0.45, -h / 2 + w * 0.19, borda(TINTA, 4)); cv.drawLine(-w * 0.45, -h / 2 + w * 0.215, w * 0.45, -h / 2 + w * 0.215, borda(TINTA, 2))
    f2 = skia.Font(ROBOTO, w * 0.034); tx = "RIO DE JANEIRO — 1926"; cv.drawString(tx, -f2.measureText(tx) / 2, -h / 2 + w * 0.255, f2, pt(TINTA))
    yy = -h / 2 + w * 0.36
    for ln in manchete.split("\n"):
        fz = w * 0.095
        f3 = skia.Font(ROBOTO, fz)
        while f3.measureText(ln) > w * 0.9:
            fz *= 0.92; f3 = skia.Font(ROBOTO, fz)
        cv.drawString(ln, -f3.measureText(ln) / 2, yy, f3, pt(TINTA)); yy += fz * 1.08
    if sub:
        f4 = skia.Font(ROBOTO, w * 0.045); cv.drawString(sub, -f4.measureText(sub) / 2, yy + w * 0.01, f4, pt(0xFF5A4A3A)); yy += w * 0.07
    if linhas_extra:
        for c in range(3):
            for i in range(9):
                xx = -w * 0.44 + c * w * 0.305
                cv.drawLine(xx, yy + w * 0.04 + i * w * 0.045, xx + w * 0.27, yy + w * 0.04 + i * w * 0.045, borda(0xFF8A7A6A, 3, 0.7))
    cv.restore()


def carta_amor(cv, x, y, w, k_txt, t=0.0):
    """Carta escrita à mão: "Amor, estou chegando." aparecendo letra a letra (k_txt 0..1)."""
    h = w * 1.2
    cv.save(); cv.translate(x, y); cv.rotate(-4)
    cv.drawRect(skia.Rect.MakeXYWH(-w / 2 + 8, -h / 2 + 14, w, h), pt(0xFF000000, 0.35, MaskFilter=_blur(16)))
    cv.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt(PAPEL))
    for i in range(12):
        cv.drawLine(-w * 0.42, -h * 0.3 + i * h * 0.06, w * 0.42, -h * 0.3 + i * h * 0.06, borda(0xFFB8C8D8, 2, 0.6))
    txt = "Amor, estou chegando."; n = int(len(txt) * _cl(k_txt))
    f = skia.Font(NUNITO, w * 0.085); f.setSkewX(-0.25)
    l1, l2 = "Amor,", "estou chegando."
    s1, s2 = txt[:min(n, len(l1))], txt[len(l1) + 1:n] if n > len(l1) + 1 else ""
    cv.drawString(s1, -w * 0.38, -h * 0.16, f, pt(0xFF1A2A5A)); cv.drawString(s2, -w * 0.38, -h * 0.02, f, pt(0xFF1A2A5A))
    if n >= len(txt):
        G8.coracao(cv, w * 0.3, h * 0.2, w * 0.05, 0xFFC8231F)
    cv.restore()
    if 0 < k_txt < 1.0:
        fz = skia.Font(NUNITO, w * 0.085); larg = fz.measureText(s2 if s2 else s1)
        pena(cv, x - w * 0.38 + larg + 10, y + (-h * 0.02 if s2 else -h * 0.16) - 4, w * 0.45)


def fumaca(cv, x, y, s, t, k=1.0, n=6, vento=0.6):
    for i in range(n):
        f = (t * 0.35 + i / n) % 1.0; r = s * (0.25 + 0.9 * f)
        cv.drawCircle(x + vento * s * 2.2 * f + 8 * math.sin(t + i), y - s * 2.6 * f, r, pt(0xFFBFB8B0, k * 0.55 * (1 - f) ** 1.2, MaskFilter=_blur(r * 0.35)))


def faisca(cv, x, y, s, t, k=1.0):
    """Faísca na alavanca do bonde (estrelinhas azuis piscando)."""
    if k <= 0 or (int(t * 14) % 3 == 0):
        return
    rng = np.random.default_rng(int(t * 30))
    for i in range(6):
        a = rng.uniform(0, 6.28); L = s * rng.uniform(0.3, 1.0)
        cv.drawLine(x, y, x + math.cos(a) * L, y + math.sin(a) * L, borda(0xFFBFF0FF, 3, k))
    cv.drawCircle(x, y, s * 0.35, pt(0xFFE0F8FF, 0.8 * k, MaskFilter=_blur(s * 0.3)))


def carroca(cv, x, y, u, t, dr=1, poeira=0.0):
    """Carroça de perfil puxada por um cavalo andando (x, y = chão sob o eixo da carroça; u = px por metro; dr = sentido)."""
    cv.save(); cv.translate(x, y); cv.scale(dr, 1)
    mad, mad_e = 0xFF8A5A32, 0xFF4A2E18
    if poeira > 0:
        for i in range(5):
            f = (t * 0.9 + i / 5) % 1.0
            cv.drawCircle(-u * (0.4 + 1.6 * f), -u * 0.2 * f, u * (0.25 + 0.45 * f), pt(0xFFC9AE84, poeira * 0.45 * (1 - f), MaskFilter=_blur(u * 0.15)))
    cv.drawRect(skia.Rect.MakeXYWH(-u * 1.2, -u * 1.05, u * 2.4, u * 0.55), pt(mad)); cv.drawRect(skia.Rect.MakeXYWH(-u * 1.2, -u * 1.05, u * 2.4, u * 0.55), borda(mad_e, u * 0.04))
    for i in range(1, 4):
        cv.drawLine(-u * 1.2 + i * u * 0.6, -u * 1.05, -u * 1.2 + i * u * 0.6, -u * 0.5, borda(mad_e, u * 0.03))
    for i in range(3):   # sacas na carroça
        cv.drawOval(skia.Rect.MakeXYWH(-u * 1.05 + i * u * 0.7, -u * 1.45, u * 0.65, u * 0.5), pt(0xFFD8C8A0)); cv.drawOval(skia.Rect.MakeXYWH(-u * 1.05 + i * u * 0.7, -u * 1.45, u * 0.65, u * 0.5), borda(0xFF8A7A5A, u * 0.02))
    rr = u * 0.55; ang = -t * 2.2 * dr
    cv.drawCircle(0, -rr, rr, borda(mad_e, u * 0.07))
    for i in range(10):
        a = ang + i * math.pi / 5; cv.drawLine(0, -rr, math.cos(a) * rr, -rr + math.sin(a) * rr, borda(mad_e, u * 0.03))
    cv.drawLine(u * 1.2, -u * 0.75, u * 2.2, -u * 0.95, borda(mad_e, u * 0.05))
    # cavalo (andadura: pernas alternando)
    hx = u * 2.9; cor = 0xFF6A4228; cor_e = 0xFF3A2414; fase = t * 5.5
    for j, (dx, f0) in enumerate(((-0.55, 0.0), (-0.4, math.pi), (0.45, math.pi), (0.6, 0.0))):
        a = 0.35 * math.sin(fase + f0); bx = hx + dx * u; by = -u * 1.05
        cv.drawLine(bx, by, bx + math.sin(a) * u * 1.0, by + math.cos(a) * u * 1.0, borda(cor if j % 2 else cor_e, u * 0.13))
    body = skia.Rect.MakeXYWH(hx - u * 0.8, -u * 1.65, u * 1.7, u * 0.75); cv.drawOval(body, pt(cor))
    p = skia.Path(); p.moveTo(hx + u * 0.6, -u * 1.5); p.lineTo(hx + u * 1.05, -u * 2.25); p.lineTo(hx + u * 1.35, -u * 2.2); p.lineTo(hx + u * 1.55, -u * 1.85)
    p.lineTo(hx + u * 1.42, -u * 1.75); p.lineTo(hx + u * 0.95, -u * 1.25); p.close(); cv.drawPath(p, pt(cor))
    cv.drawLine(hx + u * 0.75, -u * 1.7, hx + u * 1.15, -u * 2.25, borda(cor_e, u * 0.12))
    cv.drawCircle(hx + u * 1.28, -u * 2.08, u * 0.04, pt(0xFF101010))
    cauda = skia.Path(); cauda.moveTo(hx - u * 0.8, -u * 1.45); cauda.quadTo(hx - u * 1.1, -u * 1.2 + 0.05 * u * math.sin(t * 4), hx - u * 1.0, -u * 0.8); cv.drawPath(cauda, borda(cor_e, u * 0.12))
    cv.drawLine(hx - u * 0.6, -u * 1.35, u * 1.2, -u * 0.95, borda(0xFF2A1A10, u * 0.04))
    cv.restore()


def galinha(cv, x, y, u, t, dr=1, fase=0.0):
    """Galinha ciscando (x, y = pés; u = px por metro)."""
    bica = max(0.0, math.sin(t * 3 + fase)) ** 6
    cv.save(); cv.translate(x, y); cv.scale(dr, 1)
    cv.drawLine(-u * 0.04, -u * 0.12, -u * 0.06, 0, borda(0xFFE0A030, u * 0.018)); cv.drawLine(u * 0.04, -u * 0.12, u * 0.05, 0, borda(0xFFE0A030, u * 0.018))
    cv.drawOval(skia.Rect.MakeXYWH(-u * 0.2, -u * 0.32, u * 0.36, u * 0.24), pt(0xFFF4EEE2))
    cv.drawCircle(-u * 0.16, -u * 0.3, u * 0.07, pt(0xFFF4EEE2))
    hx, hy = u * 0.17 + bica * u * 0.06, -u * 0.36 + bica * u * 0.22
    cv.drawCircle(hx, hy, u * 0.075, pt(0xFFF4EEE2)); cv.drawCircle(hx, hy - u * 0.07, u * 0.035, pt(0xFFD8231F))
    p = skia.Path(); p.moveTo(hx + u * 0.06, hy); p.lineTo(hx + u * 0.12, hy + u * 0.02); p.lineTo(hx + u * 0.06, hy + u * 0.03); p.close(); cv.drawPath(p, pt(0xFFE0A030))
    cv.drawCircle(hx + u * 0.02, hy - u * 0.01, u * 0.012, pt(0xFF101010))
    cv.restore()


def pombo(cv, x, y, u, t, voando=0.0, fase=0.0):
    a = math.sin(t * 14 + fase) * voando
    cv.drawOval(skia.Rect.MakeXYWH(x - u * 0.15, y - u * 0.16, u * 0.3, u * 0.14), pt(0xFF8A8F9A)); cv.drawCircle(x + u * 0.13, y - u * 0.17, u * 0.05, pt(0xFF7A8090))
    if voando > 0:
        cv.drawLine(x, y - u * 0.12, x - u * 0.15, y - u * 0.12 - u * 0.2 * a, borda(0xFF8A8F9A, u * 0.05))


def balanca_desenho(cv, x, y, s, inc, esq=None, dir_=None, rot_e=None, rot_d=None):
    """Balança de pratos: inc em graus (+ = lado direito desce)."""
    cv.drawRect(skia.Rect.MakeXYWH(x - s * 0.04, y - s * 0.9, s * 0.08, s * 0.9), pt(LATAO)); cv.drawRect(skia.Rect.MakeXYWH(x - s * 0.3, y, s * 0.6, s * 0.08), pt(LATAO))
    a = math.radians(inc); dx, dy = math.cos(a) * s * 0.8, math.sin(a) * s * 0.8
    cv.drawLine(x - dx, y - s * 0.9 - dy, x + dx, y - s * 0.9 + dy, borda(LATAO, s * 0.05)); cv.drawCircle(x, y - s * 0.9, s * 0.06, pt(LATAO))
    for sx, f, rot in ((-1, esq, rot_e), (1, dir_, rot_d)):
        px, py = x + sx * dx, y - s * 0.9 + sx * dy
        cv.drawLine(px, py, px - s * 0.2, py + s * 0.45, borda(LATAO, 4)); cv.drawLine(px, py, px + s * 0.2, py + s * 0.45, borda(LATAO, 4))
        cv.drawOval(skia.Rect.MakeXYWH(px - s * 0.3, py + s * 0.4, s * 0.6, s * 0.12), pt(LATAO))
        if f:
            f(cv, px, py + s * 0.4)
        if rot:
            centro(cv, rot, px, py + s * 0.75, s * 0.14, BRANCO)


def insert_balanca(t, inc, k=1.0, esq=None, dir_=None, rot_e=None, rot_d=None, titulo_=None, sepia=True):
    s, cv = _sup(t, sepia)
    if k > 0:
        balanca_desenho(cv, OW / 2, OH * 0.66, 470 * pop(k), inc, esq, dir_, rot_e, rot_d)
    titulo(cv, titulo_, k, y=0.2)
    return GF.snap(s)


# ====================================================================== inserts de cena única (1926 e 2026)
def insert_objeto(t, tipo, k=1.0, k2=0.0, k3=0.0, f=0.0, titulo_=None, pre=(0.0, 0.0)):
    """Um objeto grande no centro, com animação própria. tipo ∈ envelope, telefone, radio, gramofone, pena, caixa_correio, folhinha,
    filme, cinema_mudo, festas, petri, seringa, bacterias, capsula, clt, ponto, cafe, fogao, servicos_casa, notificacoes,
    urna, fila, corrente, barreiras, lembrancas, cortina, mostrador, sem."""
    sep = tipo not in ("bacterias", "capsula", "notificacoes", "mostrador")
    s, cv = _sup(t, sep)
    cx, cy = OW / 2, OH * 0.45; e = pop(min(1.0, k * 1.6))   # acima da faixa da legenda (0,745 OH)
    if tipo == "envelope":
        envelope(cv, cx, cy, 720 * e, 1.0)
    elif tipo == "telefone":
        telefone_manivela(cv, cx, cy, 700 * e, t, toca=k2)
    elif tipo == "radio":
        radio(cv, cx, cy + 80, 640 * e, t, ondas=k)
        if k2 > 0:   # ondas cobrindo a cidade (silhueta de casario)
            for i in range(14):
                hh = 120 + 90 * ((i * 37) % 5); cv.drawRect(skia.Rect.MakeXYWH(i * 80, OH * 0.82 - hh, 76, hh + 400), pt(0xFF2A1A10, k2))
    elif tipo == "gramofone":
        gramofone(cv, cx - 60, cy + 280, 620 * e, t)
    elif tipo == "pena":
        cv.drawRect(skia.Rect.MakeXYWH(cx - 420, cy - 300, 840, 680), pt(PAPEL))
        n = int(28 * _cl(f)); fz = skia.Font(NUNITO, 70); fz.setSkewX(-0.25)
        txt = "Querida família,"[:n]; cv.drawString(txt, cx - 360, cy - 120, fz, pt(0xFF1A2A5A))
        pena(cv, cx - 360 + fz.measureText(txt) + 10, cy - 130, 420)
    elif tipo == "caixa_correio":
        cv.drawRRect(_rr(cx - 220 * e, cy - 380 * e, 440 * e, 760 * e, 120 * e), pt(0xFFC8231F)); cv.drawRRect(_rr(cx - 220 * e, cy - 380 * e, 440 * e, 760 * e, 120 * e), borda(0xFF7A1010, 8))
        cv.drawRect(skia.Rect.MakeXYWH(cx - 150 * e, cy - 200 * e, 300 * e, 30 * e), pt(0xFF2A0A0A)); centro(cv, "CORREIO", cx, cy + 40 * e, 80 * e, PAPEL)
        envelope(cv, cx, cy - 300 * e + 180 * ease(f), 260 * e, 1.0 - _cl((f - 0.7) / 0.3))
    elif tipo == "folhinha":
        folhinha(cv, cx, cy, 700 * e, dia=str(int(10 + 12 * f)) if f > 0 else "1926", virando=(f * 6) % 1.0 if f > 0 else 0.0, sub="1926" if f > 0 else "JANEIRO")
    elif tipo == "filme":     # fotograma de filme antigo (baile elegante) que se rasga
        cv.save(); cv.translate(cx, cy)
        for half, sgn in ((0, -1), (1, 1)):
            cv.save(); cv.translate(sgn * 220 * _cl(f), 60 * _cl(f) * half); cv.rotate(sgn * 12 * _cl(f))
            cv.clipRect(skia.Rect.MakeXYWH(-460 if half == 0 else 0, -330, 460, 660))
            cv.drawRect(skia.Rect.MakeXYWH(-460, -330, 920, 660), pt(0xFF1A1A1A))
            cv.drawRect(skia.Rect.MakeXYWH(-400, -270, 800, 540), pt(0xFFB8B0A0))
            for j in range(4):
                xx = -260 + j * 170; silhueta_pessoa(cv, xx, 230, 380, 0xFF3A3530); cv.drawCircle(xx, -10, 20, pt(0xFFFFFFFF, 0.3))
            cv.drawRect(skia.Rect.MakeXYWH(-400, -270, 800, 40), pt(0xFF8A8278))
            for j in range(10):
                cv.drawRect(skia.Rect.MakeXYWH(-450, -310 + j * 66, 30, 40), pt(0xFFEEEEEE)); cv.drawRect(skia.Rect.MakeXYWH(420, -310 + j * 66, 30, 40), pt(0xFFEEEEEE))
            cv.restore()
        cv.restore()
        rng = np.random.default_rng(int(t * 24))
        for i in range(6):
            cv.drawLine(rng.uniform(0, OW), 0, rng.uniform(0, OW), OH, borda(0xFFFFFFFF, 1.5, 0.2))
    elif tipo == "cinema_mudo":    # sala escura, tela P&B, cartela de diálogo e pianista
        cv.clear(0xFF0B0907)
        cv.drawRect(skia.Rect.MakeXYWH(cx - 430, OH * 0.22, 860, 600), pt(0xFFD8D2C4, 0.9))
        if k2 < 0.5:
            silhueta_pessoa(cv, cx - 150, OH * 0.22 + 560, 420, 0xFF3A3530); silhueta_pessoa(cv, cx + 150, OH * 0.22 + 560, 400, 0xFF3A3530)
        else:
            cv.drawRect(skia.Rect.MakeXYWH(cx - 380, OH * 0.22 + 60, 760, 480), pt(0xFF141210)); cv.drawRect(skia.Rect.MakeXYWH(cx - 360, OH * 0.22 + 80, 720, 440), borda(0xFFD8D2C4, 4))
            centro(cv, "— Eu voltarei!", cx, OH * 0.22 + 330, 84, 0xFFEDE6D6, NUNITO)
        rng = np.random.default_rng(int(t * 24))
        for i in range(5):
            x_ = rng.uniform(cx - 430, cx + 430); cv.drawLine(x_, OH * 0.22, x_, OH * 0.22 + 600, borda(0xFFFFFFFF, 1.5, 0.25))
        p = skia.Path(); p.moveTo(cx, OH * 0.95); p.lineTo(cx - 470, OH * 0.22); p.lineTo(cx + 470, OH * 0.22); p.close()
        cv.drawPath(p, pt(0xFFFFF6DE, 0.07))
        mais = int((OW - 1080) // 250)    # tela larga: a plateia ocupa a largura toda
        for i in range(-mais, 9 + mais):   # plateia de costas
            for j in range(2):
                silhueta_pessoa(cv, OW / 2 - 540 + 60 + i * 125 + j * 60, OH * 0.98 + j * 80, 380, 0xFF050403)
        if k3 > 0:   # o Dudu (cabelo alto) na plateia
            cv.drawCircle(cx + 10, OH * 0.83, 70, pt(0xFF050403)); cv.drawCircle(cx + 10, OH * 0.785, 85, pt(0xFF050403))
        cv.drawRect(skia.Rect.MakeXYWH(OW / 2 - 500, OH * 0.7, 230, 160), pt(0xFF1A120C)); notas(cv, OW / 2 - 380, OH * 0.7, 140, t, 0.9)
    elif tipo == "festas":   # bandeirinhas, cortina de teatro, casal dançando
        for i in range(12):
            xx = i * 100 + 20; yy = OH * 0.14 + 30 * math.sin(i * 0.6)
            p = skia.Path(); p.moveTo(xx, yy); p.lineTo(xx + 80, yy + 8); p.lineTo(xx + 40, yy + 90); p.close(); cv.drawPath(p, pt([0xFFE53B3B, AMARELO, AZUL, VERDE_C][i % 4], _cl(k * 3 - i * 0.1)))
        if k2 > 0:
            wc = 520 * (1 - 0.6 * _cl(k2))
            cv.drawRect(skia.Rect.MakeXYWH(cx - 520, OH * 0.28, wc, 900), pt(0xFF8A1A22)); cv.drawRect(skia.Rect.MakeXYWH(cx + 520 - wc, OH * 0.28, wc, 900), pt(0xFF8A1A22))
            cv.drawRect(skia.Rect.MakeXYWH(cx - 520, OH * 0.27, 1040, 70), pt(0xFF6A1018))
            if k3 <= 0:   # no palco que abre: o foco de luz e um ator de braço erguido
                a_ = _cl(k2 * 2); cv.drawOval(skia.Rect.MakeXYWH(cx - 240, OH * 0.6, 480, 110), pt(0xFFFFF1C2, 0.45 * a_))
                p = skia.Path(); p.moveTo(cx - 60, OH * 0.3); p.lineTo(cx + 60, OH * 0.3); p.lineTo(cx + 240, OH * 0.655); p.lineTo(cx - 240, OH * 0.655); p.close(); cv.drawPath(p, pt(0xFFFFF1C2, 0.16 * a_))
                silhueta_pessoa(cv, cx, OH * 0.655, 480 * pop(a_), 0xFF2A1A10)
                cv.drawLine(cx + 40, OH * 0.655 - 330 * pop(a_), cx + 150, OH * 0.655 - 460 * pop(a_), borda(0xFF2A1A10, 34 * pop(a_)))
        if k3 > 0:
            cv.save(); cv.translate(cx, OH * 0.66); cv.rotate(8 * math.sin(t * 3))
            silhueta_pessoa(cv, -70, 0, 520, 0xFF2A1A10); silhueta_pessoa(cv, 70, 0, 480, 0xFF4A2A30)
            p = skia.Path(); p.moveTo(30, -150); p.lineTo(170, 0); p.lineTo(-10, 0); p.close(); cv.drawPath(p, pt(0xFF4A2A30)); cv.restore()
            notas(cv, cx + 200, OH * 0.55, 160, t, k3)
    elif tipo == "petri":
        cv.drawCircle(cx, cy, 360 * e, pt(0xFFE8EEF0, 0.55)); cv.drawCircle(cx, cy, 360 * e, borda(0xFFBFD0D8, 10)); cv.drawCircle(cx, cy, 330 * e, pt(0xFFF0E6B8, 0.8))
        rng = np.random.default_rng(2)
        for i in range(40):
            a = rng.uniform(0, 6.28); r = rng.uniform(0, 280) * e
            cv.drawCircle(cx + math.cos(a) * r, cy + math.sin(a) * r, 14 * e, pt(0xFFE8C840, 0.9))
        cv.drawCircle(cx - 60, cy + 30, 120 * e * _cl(k2), pt(0xFF6A9A5A)); cv.drawCircle(cx - 60, cy + 30, 220 * e * _cl(k2), pt(0xFFFFFFFF, 0.25 * _cl(k2)))
    elif tipo == "bacterias":
        cv.drawCircle(cx, cy, 440, pt(0xFFE9F4EC)); cv.drawCircle(cx, cy, 440, borda(0xFF1A2A30, 26))
        rng = np.random.default_rng(4); n = int(4 + 60 * _cl(f))
        cv.save(); p = skia.Path(); p.addCircle(cx, cy, 430); cv.clipPath(p, doAntiAlias=True)
        for i in range(n):
            x_, y_ = cx + rng.uniform(-400, 400), cy + rng.uniform(-400, 400); a = rng.uniform(0, 180)
            cv.save(); cv.translate(x_, y_); cv.rotate(a + 10 * math.sin(t * 2 + i)); cv.drawRRect(_rr(-45, -16, 90, 32, 16), pt(0xFF7AB05A)); cv.drawRRect(_rr(-45, -16, 90, 32, 16), borda(0xFF3A6A2A, 4)); cv.restore()
        cv.restore()
        if k2 > 0:   # o remédio de hoje some
            a_ = 1 - _cl(k2); cv.drawRRect(_rr(cx + 260, cy + 340, 220, 90, 45), pt(0xFFFFFFFF, a_)); cv.drawRRect(_rr(cx + 370, cy + 340, 110, 90, 45), pt(0xFFE53B3B, a_))
    elif tipo == "capsula":
        p = skia.Path(); p.addRRect(_rr(cx - 300 * e, cy - 120 * e, 600 * e, 240 * e, 120 * e))
        cv.drawPath(p, skia.Paint(AntiAlias=True, Color=BRANCO, Style=skia.Paint.kStroke_Style, StrokeWidth=12, PathEffect=skia.DashPathEffect.Make([34, 24], t * 40)))
        cv.drawLine(cx, cy - 120 * e, cx, cy + 120 * e, skia.Paint(AntiAlias=True, Color=BRANCO, Style=skia.Paint.kStroke_Style, StrokeWidth=10, PathEffect=skia.DashPathEffect.Make([30, 22], 0)))
        G10.interrogacao_grande(cv, cx, cy + 420, 220, t, k2, AMARELO) if k2 > 0 else None
    elif tipo == "clt":
        p = skia.Path(); p.addRect(skia.Rect.MakeXYWH(cx - 280 * e, cy - 380 * e, 560 * e, 760 * e))
        cv.drawPath(p, skia.Paint(AntiAlias=True, Color=PAPEL, Style=skia.Paint.kStroke_Style, StrokeWidth=10, PathEffect=skia.DashPathEffect.Make([30, 22], t * 40)))
        centro(cv, "CLT", cx, cy + 40, 200 * e, 0xFFFFFFFF if k2 <= 0 else PAPEL)
        if k2 > 0:
            carimbo(cv, cx, cy + 260, "AINDA NÃO EXISTE", 74, k2)
    elif tipo == "ponto":   # relógio de ponto girando, faísca, balança
        G10.relogio_rapido(cv, cx, cy - 380, 230, t * 2.5, 1.0)
        if k2 > 0:
            faisca(cv, cx - 260, cy + 150, 140, t, k2)
        if k3 > 0:
            balanca_desenho(cv, cx + 120, cy + 330, 300 * pop(k3), 18, rot_e="DIREITOS", rot_d="TRABALHO")
    elif tipo == "cafe":   # galho com cerejas e sacas empilhadas
        cv.drawLine(cx - 420, cy - 300, cx + 420, cy - 120, borda(0xFF5A3A22, 22))
        for i in range(8):
            xx = cx - 360 + i * 100; yy = cy - 280 + i * 22
            p = skia.Path(); p.addOval(skia.Rect.MakeXYWH(xx - 30, yy - 130, 90, 140)); cv.drawPath(p, pt(0xFF2F5A2A))
            for j in range(4):
                cv.drawCircle(xx + 10 + (j % 2) * 30, yy + 20 + (j // 2) * 30, 22, pt(0xFFB3261E if (i + j) % 3 else 0xFF6A9A3A))
        for i, (dx, dy) in enumerate(((-230, 0), (0, 0), (230, 0), (-115, -170), (115, -170))):
            kk = _cl(k2 * 2.5 - i * 0.25)
            if kk > 0:
                cv.drawRRect(_rr(cx + dx - 120, cy + 330 + dy - 100 * pop(kk), 240, 200, 60), pt(0xFFD8C8A0)); cv.drawRRect(_rr(cx + dx - 120, cy + 330 + dy - 100 * pop(kk), 240, 200, 60), borda(0xFF8A7A5A, 6))
                centro(cv, "CAFÉ", cx + dx, cy + 330 + dy + 20, 54, 0xFF5A3A22)
    elif tipo == "fogao":   # relógio correndo, fogão a lenha, sal e banha
        m_ = ease(_cl(k2 * 1.4))       # antes de "preparados": relógio grande no centro e o prato fumegante ("consumidos rapidamente")
        if m_ < 1.0:
            a_ = (1 - m_) * _cl(k * 2); py_ = cy + 150
            cv.drawOval(skia.Rect.MakeXYWH(cx - 250, py_ - 40, 500, 120), pt(0xFFF4F0E6, a_)); cv.drawOval(skia.Rect.MakeXYWH(cx - 250, py_ - 40, 500, 120), borda(SEPIA_ESC, 6) if a_ > 0.5 else pt(0, 0))
            cv.drawOval(skia.Rect.MakeXYWH(cx - 170, py_ - 30, 340, 70), pt(0xFFB8742E, a_))
            for i in range(3):
                fumaca(cv, cx - 90 + 90 * i, py_ - 50, 70, t + i * 0.7, 0.9 * a_)
        G10.relogio_rapido(cv, cx + (-280) * m_, cy - 200 - 250 * m_, 220 - 100 * m_, t * 3, _cl(k * 2))
        if k2 > 0:
            cv.drawRect(skia.Rect.MakeXYWH(cx - 380, cy - 60, 760, 380), pt(0xFFE6DCC8)); cv.drawRect(skia.Rect.MakeXYWH(cx - 380, cy - 60, 760, 380), borda(SEPIA_ESC, 8))
            cv.drawRect(skia.Rect.MakeXYWH(cx - 380, cy - 90, 760, 40), pt(0xFF3A3A3A))
            for dx in (-200, 120):
                cv.drawRRect(_rr(cx + dx - 110, cy - 200, 220, 120, 30), pt(0xFF2A2A2A)); fumaca(cv, cx + dx, cy - 220, 60, t, 0.8)
            cv.drawRect(skia.Rect.MakeXYWH(cx - 120, cy + 120, 240, 150), pt(0xFF1A0E08))
            for i in range(5):
                cv.drawCircle(cx - 80 + i * 40, cy + 230 + 10 * math.sin(t * 9 + i), 26, pt(0xFFFF8A2A, 0.8, MaskFilter=_blur(10)))
        if k3 > 0:
            for i_, (rot_, xx, cor_, rr_) in enumerate((("SAL", cx + 20, 0xFFF7F7F4, 20), ("BANHA", cx + 260, 0xFFEFE6C8, 60))):
                e_ = pop(_cl(k3 * 2 - i_ * 0.5))
                if e_ > 0:
                    cv.drawRRect(_rr(xx - 110 * e_, cy - 560 - 110 * e_ + 110, 220 * e_, 220 * e_, rr_), pt(cor_)); cv.drawRRect(_rr(xx - 110 * e_, cy - 560 - 110 * e_ + 110, 220 * e_, 220 * e_, rr_), borda(SEPIA_ESC, 5))
                    centro(cv, rot_, xx, cy - 430, (70 if i_ == 0 else 58) * e_, ESCURO)
    elif tipo == "servicos_casa":   # torneira seca, balde, lampião
        _torneira(cv, cx - 200, cy - 300, 420 * e, gota=False); centro(cv, "SEM ÁGUA ENCANADA", cx, cy - 460, 60, BRANCO)
        p = skia.Path(); p.moveTo(cx - 380, cy + 80); p.lineTo(cx - 140, cy + 80); p.lineTo(cx - 170, cy + 360); p.lineTo(cx - 350, cy + 360); p.close(); cv.drawPath(p, pt(0xFF9AA0A8))
        cv.drawLine(cx + 260, cy + 360, cx + 260, cy + 20, borda(0xFF3A3A3A, 12))
        cv.drawRRect(_rr(cx + 190, cy - 40, 140, 200, 30), pt(0xFFFFCF8A, 0.9)); cv.drawCircle(cx + 260, cy + 60, 120, pt(0xFFFFB050, 0.4, MaskFilter=_blur(60)))
        centro(cv, "SEM LUZ ELÉTRICA", cx + 150, cy + 470, 60, BRANCO)
    elif tipo == "notificacoes":   # tempestade de notificações girando, depois calma (f = 1)
        n = int(60 * (1 - _cl(f)))
        for i in range(n):
            a = i * 2.39996 + t * (1.5 + (i % 5) * 0.2); r = 120 + (i * 37) % 420
            x_, y_ = cx + math.cos(a) * r, cy + math.sin(a) * r * 1.3
            tipo_i = ["notificacao", "curtida", "mensagem", "video", "curtida"][i % 5]
            icone(cv, x_, y_, 58, tipo_i, 1.0)
        if f > 0.6:
            cv.drawCircle(cx, cy, 300, pt(0xFFFFF1C2, 0.3 * _cl((f - 0.6) / 0.4), MaskFilter=_blur(120)))
    elif tipo == "urna":
        cv.drawRect(skia.Rect.MakeXYWH(cx - 220 * e, cy - 120 * e, 440 * e, 420 * e), pt(MADEIRA)); cv.drawRect(skia.Rect.MakeXYWH(cx - 120 * e, cy - 120 * e, 240 * e, 22 * e), pt(MADEIRA_ESC))
        centro(cv, "VOTO", cx, cy + 120 * e, 100 * e, PAPEL)
        if k2 > 0:
            silhueta_pessoa(cv, cx - 380, cy + 300, 520, 0xFF8A4A6A)
            p = skia.Path(); p.moveTo(cx - 380 - 130, cy + 300); p.lineTo(cx - 380 + 130, cy + 300); p.lineTo(cx - 380, cy + 300 - 330); p.close(); cv.drawPath(p, pt(0xFF8A4A6A))
            cv.drawRect(skia.Rect.MakeXYWH(cx - 250, cy - 200, 26, 560), pt(0xFFC8231F, _cl(k2 * 2))); G8.risco(cv, cx - 380, cy + 20, 150, _cl(k2 * 1.5 - 0.3))
    elif tipo == "fila":   # fila de homens, a maioria em cinza (excluídos)
        for i in range(7):   # homens separados (cabeça, chapéu e ombros distintos), dois deles votam
            x_ = cx + (i - 3) * 142; vota = i in (1, 5); h = 400 * e; yb = cy + 300 + (18 if i % 2 else 0)
            cor = 0xFFE9D3A8 if (vota or k2 <= 0) else 0xFF4A4A52
            silhueta_pessoa(cv, x_, yb, h, cor); yh, r = yb - 0.86 * h, 0.13 * h
            cv.drawRRect(_rr(x_ - r * 1.35, yh - r * 1.0, r * 2.7, r * 0.28, r * 0.14), pt(cor)); cv.drawRRect(_rr(x_ - r * 0.8, yh - r * 1.75, r * 1.6, r * 0.85, r * 0.2), pt(cor))
            if vota and k2 > 0:
                cv.drawCircle(x_, yb - 0.5 * h, r * 0.45 * pop(k2), pt(AMARELO))
    elif tipo == "corrente":   # corrente que se parte (f = 0 → 1)
        for i in range(8):
            sx = -1 if i < 4 else 1; off = sx * 130 * ease(f)
            x_ = cx - 420 + i * 120 + off; y_ = cy + (14 if i % 2 else -14) + (60 * ease(f) * abs(i - 3.5) / 3.5)
            p = skia.Path(); p.addOval(skia.Rect.MakeXYWH(x_ - 70, y_ - 40, 140, 80)) if i % 2 == 0 else p.addOval(skia.Rect.MakeXYWH(x_ - 70, y_ - 18, 140, 36))
            cv.drawPath(p, borda(0xFF8A8A84, 22))
        if f > 0.05:
            GF.brilhos(cv, cx, cy, 240 * _cl(f * 2), t, n=12, cor=0xFFFFF1C2, forca=1 - _cl((f - 0.5) * 2))
            cv.drawCircle(cx, cy, 160 * _cl(f * 2), pt(0xFFFFF6DE, 0.6 * (1 - _cl(f)), MaskFilter=_blur(60)))
    elif tipo == "barreiras":   # caminho com barreiras à frente
        p = skia.Path(); p.moveTo(cx - 120, OH * 0.95); p.lineTo(cx - 30, OH * 0.3); p.lineTo(cx + 30, OH * 0.3); p.lineTo(cx + 120, OH * 0.95); p.close(); cv.drawPath(p, pt(0xFFC9AE84))
        for i in range(5):
            kk = _cl(k2 * 2.5 - i * 0.3)
            if kk <= 0:
                continue
            yy = OH * (0.85 - i * 0.12); w_ = 330 * (1 - i * 0.16) * pop(kk); h_ = 90 * (1 - i * 0.16)
            cv.drawRect(skia.Rect.MakeXYWH(cx - w_ / 2, yy - h_, w_, h_ * 0.5), pt(0xFFE53B3B)); cv.drawRect(skia.Rect.MakeXYWH(cx - w_ / 2, yy - h_ * 0.5, w_, h_ * 0.15), pt(BRANCO))
            for sx in (-1, 1):
                cv.drawRect(skia.Rect.MakeXYWH(cx + sx * w_ * 0.4 - 8, yy - h_, 16, h_), pt(0xFF3A3A3A))
        silhueta_pessoa(cv, cx, OH * 0.97, 360, 0xFF2A1A10)
    elif tipo == "lembrancas":   # retratos de lembrança (família, casa, comida, tecnologia, pequenas coisas)
        des = [lambda c, x, y, r: _amigos(c, x, y, r), lambda c, x, y, r: G8.icone(c, x, y, r * 0.7, "casa", 1.0), _prato,
               lambda c, x, y, r: _celular(c, x, y, r * 1.1, tela=CIANO), lambda c, x, y, r: _coracao(c, x, y, r)]
        ks = [k, k2, k3, f, _cl(f * 2 - 1)]
        for i, (dfn, kk) in enumerate(zip(des, ks)):
            if kk <= 0:
                continue
            x_ = OW * (0.28 + 0.44 * (i % 2)) if i < 4 else OW / 2; y_ = OH * (0.26 + 0.25 * (i // 2)) if i < 4 else OH * 0.6
            cv.save(); cv.translate(x_, y_); cv.rotate((-6, 5, 4, -5, 2)[i]); e_ = pop(kk)
            cv.drawRect(skia.Rect.MakeXYWH(-190 * e_ + 8, -220 * e_ + 12, 380 * e_, 440 * e_), pt(0xFF000000, 0.35, MaskFilter=_blur(14)))
            cv.drawRect(skia.Rect.MakeXYWH(-190 * e_, -220 * e_, 380 * e_, 440 * e_), pt(0xFFF7F2E6)); cv.drawRect(skia.Rect.MakeXYWH(-165 * e_, -195 * e_, 330 * e_, 320 * e_), pt(0xFF6A8AA8))
            dfn(cv, 0, -40 * e_, 110 * e_); cv.restore()
    elif tipo == "alimentos":   # carne, ovos, legumes e frutas entram um a um numa tábua de madeira (k, k2, k3, f)
        cv.drawRRect(_rr(cx - 470, cy - 330, 940, 760, 40), pt(0xFF000000, 0.3, MaskFilter=_blur(20)))
        cv.drawRRect(_rr(cx - 460, cy - 340, 920, 740, 40), pt(MADEIRA)); cv.drawRRect(_rr(cx - 460, cy - 340, 920, 740, 40), borda(MADEIRA_ESC, 10))
        for i in range(6):
            cv.drawLine(cx - 430, cy - 260 + i * 120, cx + 430, cy - 250 + i * 120, borda(MADEIRA_ESC, 3, 0.4))
        pos = [(cx - 220, cy - 140), (cx + 220, cy - 140), (cx - 220, cy + 210), (cx + 220, cy + 210)]
        nomes = ["CARNE", "OVOS", "LEGUMES", "FRUTAS"]
        for i, kk in enumerate((k, k2, k3, f)):
            if kk <= 0:
                continue
            x_, y_ = pos[i]; e_ = pop(kk)
            cv.save(); cv.translate(x_, y_ - 40 * (1 - _cl(kk * 2))); cv.scale(e_, e_)
            if i == 0:     # pedaço de carne com osso
                p = skia.Path(); p.addOval(skia.Rect.MakeXYWH(-150, -95, 260, 170)); cv.drawPath(p, pt(0xFFB8352E)); cv.drawPath(p, borda(0xFF6A1A16, 7))
                cv.drawOval(skia.Rect.MakeXYWH(-110, -60, 150, 90), pt(0xFFD9574A)); cv.drawOval(skia.Rect.MakeXYWH(-60, -30, 60, 36), pt(0xFFF2E6D6))
                cv.drawRRect(_rr(90, -18, 90, 36, 18), pt(0xFFF2E6D6)); cv.drawCircle(180, -18, 22, pt(0xFFF2E6D6)); cv.drawCircle(180, 18, 22, pt(0xFFF2E6D6))
            elif i == 1:   # cesto com ovos
                for j, (dx, dy) in enumerate(((-90, 0), (0, -20), (90, 0), (-45, -60), (45, -60))):
                    cv.drawOval(skia.Rect.MakeXYWH(dx - 48, dy - 62, 96, 124), pt(0xFFF4EBDA if j % 2 else 0xFFE9D3A8)); cv.drawOval(skia.Rect.MakeXYWH(dx - 48, dy - 62, 96, 124), borda(0xFFB09A70, 4))
                p = skia.Path(); p.moveTo(-170, 10); p.lineTo(170, 10); p.lineTo(130, 110); p.lineTo(-130, 110); p.close(); cv.drawPath(p, pt(0xFFB88A4A)); cv.drawPath(p, borda(0xFF6A4A22, 6))
                for j in range(5):
                    cv.drawLine(-150 + j * 75, 15, -120 + j * 60, 105, borda(0xFF6A4A22, 3))
            elif i == 2:   # cenoura, abóbora e couve
                p = skia.Path(); p.moveTo(-170, -40); p.lineTo(-60, -10); p.lineTo(-170, 20); p.close(); cv.drawPath(p, pt(0xFFE8862A)); cv.drawPath(p, borda(0xFF9A4A10, 5))
                for a in (-30, 0, 30):
                    cv.save(); cv.translate(-170, -10); cv.rotate(180 + a); cv.drawOval(skia.Rect.MakeXYWH(0, -10, 60, 20), pt(0xFF4A8A3A)); cv.restore()
                cv.drawOval(skia.Rect.MakeXYWH(-40, -70, 180, 150), pt(0xFFE09A2A)); cv.drawOval(skia.Rect.MakeXYWH(-40, -70, 180, 150), borda(0xFF9A5A10, 5))
                for dx in (10, 50, 90):
                    cv.drawLine(dx, -65, dx, 75, borda(0xFF9A5A10, 3))
                cv.drawRect(skia.Rect.MakeXYWH(42, -96, 16, 30), pt(0xFF4A6A2A))
                cv.drawCircle(150, 50, 70, pt(0xFF3F8A3A)); cv.drawCircle(130, 30, 45, pt(0xFF5AAA4A))
            else:          # banana, laranja e manga
                p = skia.Path(); p.moveTo(-170, -40); p.quadTo(-60, 60, 60, -40); p.quadTo(-60, 20, -170, -40); cv.drawPath(p, pt(0xFFF2CF3A)); cv.drawPath(p, borda(0xFF9A7A10, 5))
                cv.drawCircle(-40, 60, 70, pt(0xFFF08A1A)); cv.drawCircle(-40, 60, 70, borda(0xFF9A4A0A, 5)); cv.drawCircle(-60, 40, 12, pt(0xFFFFFFFF, 0.5))
                cv.drawOval(skia.Rect.MakeXYWH(60, -20, 140, 170), pt(0xFFE9A43A)); cv.drawOval(skia.Rect.MakeXYWH(60, -20, 140, 170), borda(0xFF8A5A10, 5))
                cv.drawOval(skia.Rect.MakeXYWH(120, -20, 70, 90), pt(0xFFD0503A, 0.6))
            cv.restore()
            centro(cv, nomes[i], x_, y_ + 150, 56 * e_, PAPEL)
        a_pre = 1 - _cl(k * 2)   # antes da comida: região (alfinete) e bolso (moedas) sobre a tábua
        if a_pre > 0:
            icone(cv, cx - 200, cy + 20, 150, "gps", pre[0] * a_pre); icone(cv, cx + 200, cy + 20, 150, "moedas", pre[1] * a_pre)
    elif tipo == "poucos_telefones":   # a cidade à noite: muitas casas, poucas janelas com telefone (k entra; f destaca as poucas)
        cv.clear(0xFF0E1426)
        for i in range(60):
            cv.drawCircle((i * 197) % OW, (i * 131) % int(OH * 0.4), 2.5, pt(0xFFFFFFFF, 0.5))
        com = {3, 11, 19}
        for i in range(24):
            col, lin = i % 6, i // 6
            x_ = OW / 2 - 540 + 60 + col * 165; y_ = OH * 0.36 + lin * 300 * e
            cv.drawRect(skia.Rect.MakeXYWH(x_, y_, 140, 220), pt(0xFF2A2A3A)); p = skia.Path(); p.moveTo(x_ - 10, y_); p.lineTo(x_ + 70, y_ - 70); p.lineTo(x_ + 150, y_); p.close(); cv.drawPath(p, pt(0xFF3A2A2A))
            tem = i in com; aceso = tem and k > 0
            cv.drawRect(skia.Rect.MakeXYWH(x_ + 35, y_ + 50, 70, 80), pt(0xFFFFD27A if aceso else 0xFF1A1A26))
            if aceso:
                cv.drawCircle(x_ + 70, y_ + 90, 120, pt(0xFFFFC060, 0.35 * _cl(f), MaskFilter=_blur(50)))
                telefone_manivela(cv, x_ + 70, y_ + 95, 60 * pop(k), t, toca=0.0)
            elif f > 0:
                cv.drawRect(skia.Rect.MakeXYWH(x_, y_ - 70, 150, 300), pt(0xFF000000, 0.35 * _cl(f)))
        if f > 0.3:
            centro(cv, "3 EM 24", OW / 2, OH * 0.265, 90 * pop(_cl((f - 0.3) * 2)), AMARELO)
    elif tipo == "longe_servicos":   # estrada comprida: a pessoa aqui, médico, remédio e higiene lá no fim (k, k2, k3 entram; f = tempo)
        cv.clear(0xFF2A3A4A)
        cv.drawRect(skia.Rect.MakeXYWH(0, OH * 0.38, OW, OH * 0.62), pt(0xFF5A6A3A))
        p = skia.Path(); p.moveTo(OW * 0.3, OH); p.lineTo(OW * 0.48, OH * 0.38); p.lineTo(OW * 0.52, OH * 0.38); p.lineTo(OW * 0.7, OH); p.close(); cv.drawPath(p, pt(0xFFC9AE84))
        for i in range(8):   # marcas da estrada que correm (a distância)
            u = ((i / 8) + f * 0.6) % 1.0; yy = OH * 0.38 + (OH * 0.62) * u ** 2; ww = 6 + 30 * u ** 2
            cv.drawRect(skia.Rect.MakeXYWH(OW / 2 - ww / 2, yy, ww, 10 + 50 * u ** 2), pt(0xFFE9D9B4, 0.8))
        silhueta_pessoa(cv, OW * 0.5, OH * 0.97, 380, 0xFF2A1A10)
        for i, (kk, tp, rot_) in enumerate(((k, "medico", "MÉDICO"), (k2, "remedio", "REMÉDIO"), (k3, "agua", "HIGIENE"))):
            if kk <= 0:
                continue
            x_ = OW * (0.34 + 0.16 * i); y_ = OH * 0.3; r_ = 70 * pop(kk)
            cv.drawLine(x_, y_ + r_, OW * 0.5, OH * 0.38, borda(0xFFFFFFFF, 3, 0.5))
            sombra_circ(cv, x_, y_, r_); cv.drawCircle(x_, y_, r_, pt(BRANCO)); cv.drawCircle(x_, y_, r_, borda(ESCURO, 5))
            if tp == "medico":
                cv.drawRect(skia.Rect.MakeXYWH(x_ - r_ * 0.15, y_ - r_ * 0.55, r_ * 0.3, r_ * 1.1), pt(0xFFE53B3B)); cv.drawRect(skia.Rect.MakeXYWH(x_ - r_ * 0.55, y_ - r_ * 0.15, r_ * 1.1, r_ * 0.3), pt(0xFFE53B3B))
            elif tp == "remedio":
                cv.save(); cv.translate(x_, y_); cv.rotate(-35); cv.drawRRect(_rr(-r_ * 0.6, -r_ * 0.25, r_ * 1.2, r_ * 0.5, r_ * 0.25), pt(0xFFFFFFFF)); cv.drawRRect(_rr(0, -r_ * 0.25, r_ * 0.6, r_ * 0.5, r_ * 0.25), pt(0xFF3FA7F0))
                cv.drawRRect(_rr(-r_ * 0.6, -r_ * 0.25, r_ * 1.2, r_ * 0.5, r_ * 0.25), borda(ESCURO, 3)); cv.restore()
            else:
                p = skia.Path(); p.moveTo(x_, y_ - r_ * 0.6); p.quadTo(x_ + r_ * 0.55, y_ + r_ * 0.1, x_, y_ + r_ * 0.55); p.quadTo(x_ - r_ * 0.55, y_ + r_ * 0.1, x_, y_ - r_ * 0.6); cv.drawPath(p, pt(AZUL))
            centro(cv, rot_, x_, y_ - r_ - 20, 40 * pop(kk), BRANCO)
        if k3 > 0:
            centro(cv, "MUITO LONGE", OW / 2, OH * 0.12 + 150, 76 * pop(k3), AMARELO)
    elif tipo == "cortina":   # (não usado: a cortina é feita no render, com split_tipo="cortina")
        pass
    elif tipo == "mostrador":   # mostrador girando até 2026
        cv.drawCircle(cx, cy, 380, pt(0xFF2A2018)); cv.drawCircle(cx, cy, 380, borda(LATAO, 30))
        for i in range(24):
            a = i * math.pi / 12; cv.drawLine(cx + math.cos(a) * 320, cy + math.sin(a) * 320, cx + math.cos(a) * 350, cy + math.sin(a) * 350, borda(LATAO, 6))
        ano = int(round(1926 + 100 * ease(f)))
        cv.drawRRect(_rr(cx - 260, cy - 100, 520, 200, 20), pt(0xFF0A0A0A)); centro(cv, str(ano), cx, cy + 70, 170, CIANO if ano == 2026 else 0xFFFFE6A0)
        a = math.radians(-90 + 360 * ease(f) * 3); cv.drawLine(cx, cy, cx + math.cos(a) * 300, cy + math.sin(a) * 300, borda(0xFFE53B3B, 10))
        cv.drawCircle(cx, cy, 380 * (1 + 0.04 * math.sin(t * 8)), pt(CIANO, 0.15 * _cl(f), MaskFilter=_blur(60)))
    titulo(cv, titulo_, 1.0 if tipo == "alimentos" else k, y=0.13)
    return GF.snap(s)


def cartoes_sem(t, frases, ks, sepia=False):
    """Cartões rápidos ("SEM NOTIFICAÇÕES." …), um por frase, empilhando."""
    s, cv = _sup(t, sepia, cores=(0xFF0A0A12, 0xFF1A1A2A))
    for i, (fr, kk) in enumerate(zip(frases, ks)):
        if kk <= 0:
            continue
        y = OH * (0.2 + i * 0.13); e = pop(kk)
        cv.drawRRect(_rr(OW / 2 - 440 * e, y - 85 * e, 880 * e, 150 * e, 30 * e), pt(BRANCO, 0.95)); cv.drawRRect(_rr(OW / 2 - 440 * e, y - 85 * e, 880 * e, 150 * e, 30 * e), borda(ESCURO, 6))
        f = skia.Font(ROBOTO, 74 * e); w = f.measureText(fr)
        while w > 820 * e:
            f = skia.Font(ROBOTO, f.getSize() * 0.92); w = f.measureText(fr)
        cv.drawString(fr, OW / 2 - w / 2, y + 20 * e, f, pt(ESCURO))
    return GF.snap(s)


def celular_tela(t, modo, ks=(), k=1.0):
    """Tela de celular genérica (sem marca): 'sem_conexao' (balão de conversa e o aviso), 'visto' (tiques, áudio de 3:00 e a
    pergunta), 'enviar' (o botão enviar ao lado do envelope de 1926)."""
    s, cv = _sup(t)
    e = pop(min(1.0, k * 1.6)); cx, cy = OW / 2, OH * 0.5
    x, y, w, h = _celular(cv, cx, cy, 1300 * e, tela=0xFFECE5DD)
    cv.drawRect(skia.Rect.MakeXYWH(x, y, w, h * 0.09), pt(0xFF3A6A5A)); cv.drawCircle(x + w * 0.14, y + h * 0.045, h * 0.028, pt(0xFFCFD8DC))
    cv.drawRect(skia.Rect.MakeXYWH(x + w * 0.26, y + h * 0.03, w * 0.4, h * 0.02), pt(BRANCO, 0.9))
    ks = list(ks) + [0.0] * 4

    def bolha(by, txt, minha=True, kk=1.0, tiques=None):
        if kk <= 0:
            return
        f = skia.Font(ROBOTO, 46); tw = f.measureText(txt); bw = tw + 70; bx = x + w - bw - 30 if minha else x + 30
        cv.drawRRect(_rr(bx, by, bw, 90, 22), pt(0xFFDCF8C6 if minha else BRANCO, kk)); cv.drawString(txt, bx + 30, by + 60, f, pt(ESCURO, kk))
        if tiques:
            for i in range(tiques[0]):
                p = skia.Path(); p.moveTo(bx + bw - 60 + i * 14, by + 70); p.lineTo(bx + bw - 52 + i * 14, by + 78); p.lineTo(bx + bw - 38 + i * 14, by + 62); cv.drawPath(p, borda(tiques[1], 4, kk))
    if modo == "sem_conexao":
        bolha(y + h * 0.15, "Cadê você?", minha=False, kk=ks[0]); bolha(y + h * 0.26, "Tô chegando!", kk=ks[0], tiques=(1, CINZA))
        if ks[1] > 0:
            cv.drawRRect(_rr(x + w * 0.08, y + h * 0.45, w * 0.84, h * 0.2, 30), pt(0xFF2A2A30, 0.95))
            _wifi(cv, cx, y + h * 0.53, 70, CINZA); cv.drawLine(cx - 70, y + h * 0.47, cx + 70, y + h * 0.58, borda(VERMELHO, 12))
            centro(cv, "SEM CONEXÃO", cx, y + h * 0.63, 58, BRANCO)
    elif modo == "visto":
        bolha(y + h * 0.13, "Oi?", kk=ks[0], tiques=(2, AZUL))
        if ks[1] > 0:
            bx, by = x + w * 0.2, y + h * 0.25; cv.drawRRect(_rr(bx, by, w * 0.75, 110, 26), pt(0xFFDCF8C6, ks[1]))
            _play(cv, bx + 60, by + 55, 90, 0xFF3A6A5A)
            for i in range(22):
                hh = 12 + 30 * abs(math.sin(i * 1.7)); cv.drawLine(bx + 120 + i * 14, by + 55 - hh / 2, bx + 120 + i * 14, by + 55 + hh / 2, borda(0xFF3A6A5A, 6, ks[1]))
            f = skia.Font(ROBOTO, 40); cv.drawString("3:00", bx + w * 0.75 - 100, by + 100, f, pt(0xFF5A6A62, ks[1]))
        bolha(y + h * 0.42, "Você tá online", minha=False, kk=ks[2]); bolha(y + h * 0.5, "e não me responde", minha=False, kk=ks[2]); bolha(y + h * 0.58, "por quê?!", minha=False, kk=ks[2])
        if ks[3] > 0:
            cv.drawRRect(_rr(x + w * 0.25, y + h * 0.03, w * 0.5, h * 0.03, 10), pt(VERDE_C, ks[3])); centro(cv, "online", cx, y + h * 0.055, 34, BRANCO)
    elif modo == "enviar":
        cv.drawRRect(_rr(x + 20, y + h * 0.88, w - 140, 80, 40), pt(BRANCO)); cv.drawCircle(x + w - 60, y + h * 0.88 + 40, 46, pt(0xFF3A6A5A))
        p = skia.Path(); p.moveTo(x + w - 80, y + h * 0.88 + 20); p.lineTo(x + w - 35, y + h * 0.88 + 40); p.lineTo(x + w - 80, y + h * 0.88 + 60); p.close(); cv.drawPath(p, pt(BRANCO))
        bolha(y + h * 0.7 - 200 * ease(ks[0]), "Oi!", kk=_cl(ks[0] * 3), tiques=(2, AZUL))
    return GF.snap(s)


def cartela_pergunta(t, k):
    s, cv = _sup(t, sepia=True)
    e = pop(min(1.0, k * 2))
    for i, (ln, cor) in enumerate((("UMA SEMANA", BRANCO), ("NO BRASIL", BRANCO), ("DE 1926:", AMARELO), ("VOCÊ TERIA", BRANCO), ("CORAGEM?", AMARELO))):
        centro(cv, ln, OW / 2, OH * 0.27 + i * 165, 140 * e, cor)
    folhinha(cv, OW / 2, OH * 0.83, 300 * e)
    return GF.snap(s)


def cartela_final(t, k):
    s, cv = _sup(t, cores=(0xFF1A1030, 0xFF3A2A10))
    e = pop(min(1, k * 2.0))
    for i, (ln, cor) in enumerate((("COMENTA AÍ:", AMARELO), ("1926 OU 2026?", BRANCO))):
        centro(cv, ln, OW / 2, OH * 0.27 + i * 170, 130 * e, cor)
    folhinha(cv, OW * 0.3, OH * 0.55, 330 * e, "1926")
    folhinha(cv, OW * 0.7, OH * 0.55, 330 * e, "2026", sub="HOJE")
    centro(cv, "OU", OW / 2, OH * 0.57, 90 * e, BRANCO)
    if k > 0.25:
        e2 = pop((k - 0.25) * 2.5); centro(cv, "SEGUE AÍ!", OW / 2, OH * 0.8, 140 * e2, BRANCO)
        f = skia.Font(ROBOTO, 64 * e2); w1, w2, esp = f.measureText("MODO"), f.measureText("CURIOSO"), f.measureText(" ")
        x = OW / 2 - (w1 + esp + w2) / 2; y = OH * 0.86
        texto_contorno(cv, "MODO", x, y, f, BRANCO, w=8); texto_contorno(cv, "CURIOSO", x + w1 + esp, y, f, AMARELO, w=8)
    return GF.snap(s)


def portal(cv, x, y, r, t, k=1.0):
    """O brilho do portal da máquina do tempo (anéis cianos girando dentro dos anéis de latão)."""
    if k <= 0:
        return
    cv.drawCircle(x, y, r * 1.1, pt(CIANO, 0.35 * k, MaskFilter=_blur(r * 0.4)))
    for i in range(7):
        ph = (t * 0.7 + i / 7) % 1.0; rr = r * (1 - ph)
        cv.save(); cv.translate(x, y); cv.rotate(t * 90 + i * 40)
        p = skia.Path(); p.addArc(skia.Rect.MakeXYWH(-rr, -rr, 2 * rr, 2 * rr), 0, 260); cv.drawPath(p, borda([CIANO, BRANCO, 0xFFB57BFF][i % 3], 6 + 8 * (1 - ph), k * (0.3 + 0.6 * ph)))
        cv.restore()
    cv.drawCircle(x, y, r * 0.3, pt(BRANCO, 0.7 * k, MaskFilter=_blur(r * 0.2)))


def balao_icone(cv, x, y, w, k, tipo, kx=0.0):
    """Balão de pensamento com um ícone de hoje dentro (kx = estoura: o balão some com estrelinhas)."""
    if k <= 0:
        return
    a = 1 - _cl(kx * 2)
    if a <= 0.02:
        return
    cv.saveLayerAlpha(None, int(255 * a))
    G8.balao_pensamento(cv, x, y, w, w * 0.8, k, lambda c, cx, cy, ww, hh: ICONES[tipo](c, cx, cy, ww * 0.32))
    cv.restore()
    if kx > 0:
        GF.brilhos(cv, x + 0.25 * w, y - 0.45 * w, w * 0.6 * _cl(kx * 2), kx * 3, n=8, forca=1 - _cl(kx))


if __name__ == "__main__":
    import cv2
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/g11"); out.mkdir(parents=True, exist_ok=True)
    ims = [insert_tunel(1.0, 0.5, 1.0, 0.6), insert_riscados(1.0, [("wifi", 1, 1, "INTERNET")]),
           insert_riscados(2.0, [("streaming", 1, 1, None), ("video", 1, 1, None), ("video_curto", 1, 0.4, None), ("controle", 1, 0, None)]),
           insert_mapa(1.0, "capitais", 1.0, (1, 1)), insert_mapa(1.0, "rural", 1.0), insert_mapa(1.0, "carta", 1.0, f=0.6), insert_mapa(1.0, "regioes", 1.0),
           insert_mapa(1.0, "industria", 1.0), insert_mapa(1.0, "servicos", 1.0),
           insert_linha_tempo(1.0, [("1926", 0.15, 1, True), ("1943", 0.85, 1, False)], 1.0, cursor=0.15, carimbo_txt="CLT", k_car=1.0),
           insert_objeto(1.0, "telefone", 1, 1), insert_objeto(1.0, "radio", 1, 1), insert_objeto(1.0, "filme", 1, f=0.4), insert_objeto(1.0, "cinema_mudo", 1, 1, 1),
           insert_objeto(1.0, "festas", 1, 1, 1), insert_objeto(1.0, "bacterias", 1, 0.5, f=0.7), insert_objeto(1.0, "petri", 1, 1), insert_objeto(1.0, "capsula", 1, 1),
           insert_objeto(1.0, "clt", 1, 1), insert_objeto(1.0, "ponto", 1, 1, 1), insert_objeto(1.0, "cafe", 1, 1), insert_objeto(1.0, "fogao", 1, 1, 1),
           insert_objeto(1.0, "servicos_casa", 1), insert_objeto(1.0, "notificacoes", 1, f=0.2), insert_objeto(1.0, "urna", 1, 1), insert_objeto(1.0, "fila", 1, 1),
           insert_objeto(1.0, "corrente", 1, f=0.6), insert_objeto(1.0, "barreiras", 1, 1), insert_objeto(1.0, "lembrancas", 1, 1, 1, 1),
           insert_objeto(1.0, "mostrador", 1, f=0.8), insert_objeto(1.0, "caixa_correio", 1, f=0.5), insert_objeto(1.0, "pena", 1, f=0.5),
           insert_objeto(1.0, "gramofone", 1), insert_objeto(1.0, "folhinha", 1, f=0.3),
           insert_balanca(1.0, 14, 1.0, rot_e="1926", rot_d="2026"), cartoes_sem(1.0, ["SEM NOTIFICAÇÕES.", "SEM REDES SOCIAIS.", "SEM VÍDEOS CURTOS."], [1, 1, 0.5]),
           celular_tela(1.0, "sem_conexao", (1, 1)), celular_tela(1.0, "visto", (1, 1, 1, 1)), cartela_pergunta(1.0, 1.0), cartela_final(1.0, 1.0)]
    s = skia.Surface(OW, OH); cv = s.getCanvas(); cv.clear(0xFF6A8AA8)
    carroca(cv, 300, 600, 120, 1.0, 1, 1.0); galinha(cv, 700, 900, 400, 0.5); jornal(cv, 540, 1400, 600, "PRESIDENTE\nARTUR BERNARDES", "ESTADO DE SÍTIO", 1.0)
    carta_amor(cv, 800, 400, 400, 0.7); portal(cv, 300, 1100, 200, 1.0); balao_icone(cv, 700, 1700, 300, 1.0, "chuveiro")
    ims.append(GF.snap(s))
    for i, im in enumerate(ims):
        cv2.imwrite(str(out / f"g{i:02d}.png"), cv2.cvtColor(im, cv2.COLOR_RGB2BGR))
