# Correções de tempo das palavras (04/12/2026)

O Whisper marcou três palavras de fim de frase em cima da pausa seguinte. A janela delas ficava em silêncio (abaixo de −40 dB).
Os tempos foram corrigidos pela energia da voz em `voz_final.wav`. O áudio não foi alterado.

| Palavra | Antes (s) | Depois (s) |
|---|---|---|
| o / muro (frase 4) | 20,87–21,03 / 21,40–21,58 | 20,87–20,92 / 20,92–21,15 |
| o / muro (frase 8) | 40,46–40,81 / 40,93–40,98 | 40,46–40,60 / 40,60–40,78 |
| ao / topo (frase 9) | 43,76–44,06 / 44,12–44,22 | 43,76–43,90 / 43,90–44,08 |

Também vale saber:
- A transcrição tem um "uma" repetido em 78,8 s, de confiança 0,197 e duração zero: é artefato do Whisper; o texto confere.
- O `ajustes_pausa` das palavras 49 e 101 caiu, na prática, na pausa entre frases ("muro. A única…" e "muro. Depois…"). Ela ficou com cerca de 0,5 s e 0,3 s.
