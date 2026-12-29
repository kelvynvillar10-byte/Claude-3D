# Relatório de edição — ep09_narracao

- Original: `3bc82614-MiniMax_2026-12-03_19_38_47_Kelvyn_Villar_Rodrigues_100.mp3` (mp3, 44100 Hz, 128.65 s), SHA-256 `7052c3ee45bc0146…` — **preservado sem alterações**.
- Final: `voz_final.wav` (48 kHz, 24 bits) e `voz_final.mp3` (320 kbps), 129.12 s (+0.47 s).
- Direção de edição revisada: sim.
- QA: **15/15** verificações OK.

## 1. Análise da narração original (medido)

- Loudness -21.1 LUFS, pico -1.1 dBTP; piso nas pausas -61.9 dBFS; 0 clique(s) candidato(s); 0 respiração(ões) detectada(s).
- Tom mediano 124.2 Hz, faixa 14.4 semitons.

| Frase | Intenção | Duração | Palavras/s | Variação de tom | Nível vs. mediana | Maior pausa interna | Observação |
|---|---|---|---|---|---|---|---|
| 1 | Descoberta/revelação | 6.37 s | 2.2 | 18.7 st | 0.1 dB | 0.66 s | pausa interna longa |
| 2 | Curiosidade | 1.48 s | 2.7 | 8.24 st | 1.3 dB | 0.0 s | — |
| 3 | Explicação | 3.37 s | 3.26 | 8.5 st | -0.9 dB | 0.0 s | — |
| 4 | Descoberta/revelação | 5.03 s | 3.18 | 14.6 st | 1.4 dB | 0.15 s | — |
| 5 | Explicação | 7.14 s | 1.12 | 16.15 st | -0.9 dB | 2.75 s | pausa interna longa |
| 6 | Explicação | 2.63 s | 2.66 | 9.3 st | -0.4 dB | 0.42 s | pausa interna longa |
| 7 | Descoberta/revelação | 4.95 s | 2.63 | 13.82 st | 0.4 dB | 0.33 s | pausa interna longa |
| 8 | Descoberta/revelação | 2.99 s | 3.68 | 15.18 st | 1.3 dB | 0.13 s | — |
| 9 | Explicação | 2.95 s | 3.39 | 12.48 st | 0.8 dB | 0.15 s | — |
| 10 | Explicação | 4.3 s | 2.79 | 12.54 st | 0.6 dB | 0.12 s | — |
| 11 | Explicação | 1.6 s | 1.88 | 8.9 st | 0.1 dB | 0.0 s | — |
| 12 | Explicação | 7.39 s | 2.57 | 11.58 st | -0.4 dB | 0.37 s | pausa interna longa |
| 13 | Explicação | 4.5 s | 3.11 | 9.57 st | -0.1 dB | 0.47 s | pausa interna longa |
| 14 | Explicação | 2.03 s | 2.46 | 8.4 st | -1.1 dB | 0.0 s | — |
| 15 | Explicação | 2.86 s | 3.85 | 11.06 st | 1.6 dB | 0.0 s | — |
| 16 | Suspense | 4.29 s | 2.8 | 10.68 st | -1.7 dB | 0.15 s | — |
| 17 | Explicação | 2.87 s | 2.79 | 12.61 st | 1.3 dB | 0.23 s | — |
| 18 | Surpresa | 4.75 s | 2.53 | 15.38 st | 0.6 dB | 0.46 s | pausa interna longa |
| 19 | Explicação | 5.69 s | 2.81 | 10.6 st | -0.4 dB | 0.44 s | pausa interna longa |
| 20 | Explicação | 2.84 s | 2.82 | 5.96 st | -1.8 dB | 0.12 s | — |
| 21 | Explicação | 2.11 s | 2.37 | 9.06 st | -1.4 dB | 0.0 s | — |
| 22 | Emoção | 9.78 s | 2.45 | 13.12 st | 1.2 dB | 0.58 s | pausa interna longa |
| 23 | Descoberta/revelação | 9.23 s | 2.38 | 9.34 st | -1.4 dB | 0.84 s | pausa interna longa |
| 24 | Explicação | 4.32 s | 3.01 | 16.11 st | -1.6 dB | 0.42 s | pausa interna longa |
| 25 | Explicação | 2.29 s | 3.49 | 7.06 st | -0.4 dB | 0.09 s | — |
| 26 | Curiosidade | 0.54 s | 3.7 | 3.06 st | 4.6 dB | 0.0 s | — |
| 27 | Descoberta/revelação | 4.15 s | 2.89 | 14.7 st | 0.6 dB | 0.48 s | pausa interna longa |
| 28 | Conclusão | 3.42 s | 2.92 | 8.73 st | -2.6 dB | 0.08 s | — |

Alinhamento das palavras: **whisper**.

## 2. Direção (intenção por frase)

- **1. Descoberta/revelação** — “E se amanhã, ao acordar, você descobrisse exatamente quantos dias ainda tem de vida?” · destaques: — · rascunho por regra (\bdescobri)
- **2. Curiosidade** — “Parece uma vantagem, né?” · destaques: — · rascunho por regra (\?\s*$)
- **3. Explicação** — “Mas talvez fosse a pior coisa que poderia acontecer com você.” · destaques: — · rascunho: sem pista → explicação
- **4. Descoberta/revelação** — “Era uma manhã normal quando o Lucas acordou, foi até o banheiro e percebeu algo estranho.” · destaques: — · rascunho por regra (\bpercebe[ur])
- **5. Explicação** — “Um número vermelho flutuava sobre sua cabeça: 27394.” · destaques: — · rascunho: sem pista → explicação
- **6. Explicação** — “No começo, achou que estava ficando maluco.” · destaques: — · rascunho: sem pista → explicação
- **7. Descoberta/revelação** — “Mas então percebeu que o número diminuía toda vez que um segundo passava.” · destaques: — · rascunho por regra (\bpercebe[ur])
- **8. Descoberta/revelação** — “Ele pesquisou na internet e descobriu que não era o único.” · destaques: — · rascunho por regra (\bdescobri)
- **9. Explicação** — “Todas as pessoas do mundo estavam vendo a mesma coisa.” · destaques: — · rascunho: sem pista → explicação
- **10. Explicação** — “O número mostrava exatamente quantos dias cada pessoa ainda tinha de vida.” · destaques: — · rascunho: sem pista → explicação
- **11. Explicação** — “Lucas ficou desesperado.” · destaques: — · rascunho: sem pista → explicação
- **12. Explicação** — “Começou a evitar trânsito, parou de comer besteiras, fez exercícios e até abandonou o emprego para aproveitar cada segundo.” · destaques: — · rascunho: sem pista → explicação
- **13. Explicação** — “Mas havia um problema: ele começou a contar os dias em vez de viver.” · destaques: — · rascunho: sem pista → explicação
- **14. Explicação** — “Não conseguia mais dormir tranquilo.” · destaques: — · rascunho: sem pista → explicação
- **15. Explicação** — “Não conseguia assistir a um filme sem olhar para o número.” · destaques: — · rascunho: sem pista → explicação
- **16. Suspense** — “Até que um dia encontrou um senhor com apenas 3 dias restantes.” · destaques: — · rascunho por regra (\baté que\b)
- **17. Explicação** — “Mas, ao contrário de Lucas, ele estava sorrindo.” · destaques: — · rascunho: sem pista → explicação
- **18. Surpresa** — “Lucas perguntou: "Como você consegue ficar tão tranquilo sabendo que vai morrer?!” · destaques: — · rascunho por regra (\?!)
- **19. Explicação** — “"

O senhor respondeu: "Porque eu passei a vida inteira esperando o momento certo para ser feliz.” · destaques: — · rascunho: sem pista → explicação
- **20. Explicação** — “E só agora percebi que estava desperdiçando tudo.” · destaques: — · rascunho: sem pista → explicação
- **21. Explicação** — “"

Aquelas palavras fizeram Lucas pensar.” · destaques: — · rascunho: sem pista → explicação
- **22. Emoção** — “Naquela noite, ele desligou o celular, abraçou sua família, pediu desculpas por erros antigos e finalmente aproveitou um jantar sem olhar para o relógio.” · destaques: — · rascunho por regra (\bfam[ií]lia)
- **23. Descoberta/revelação** — “Na manhã seguinte, acordou o diferente, dei sé e olhou para o número sobre sua cabeça e percebeu que ele havia desaparecido.” · destaques: — · rascunho por regra (\bpercebe[ur])
- **24. Explicação** — “Mas havia uma mensagem escrita no espelho: "Você nunca soube quantos dias tinha.” · destaques: — · rascunho: sem pista → explicação
- **25. Explicação** — “Só precisava aprender a viver cada um deles.” · destaques: — · rascunho: sem pista → explicação
- **26. Curiosidade** — “"

E você?” · destaques: — · rascunho por regra (\?\s*$)
- **27. Descoberta/revelação** — “Se pudesse descobrir quantos dias ainda tem de vida, gostaria de saber?” · destaques: — · rascunho por regra (\bdescobri)
- **28. Conclusão** — “Comenta aqui e segue o Modo Curioso para mais histórias.” · destaques: — · rascunho por regra (última frase)

## 3. Edições de pausa

| Onde | Tipo | Original | Final | Motivo |
|---|---|---|---|---|
| — | pausa inicial | 0.150 s | 0.150 s | início padronizado |
| vida → Parece | frase | 0.470 s | 0.560 s | direção: ritmo (vida → Parece): a pergunta do gancho assenta antes do 'Parece uma vantagem' → 0.56 s |
| você → Era | frase | 0.460 s | 0.620 s | direção: ritmo (você → Era): virada do gancho para a história → 0.62 s |
| vermelho → flutuava | nenhuma | 0.330 s | 0.120 s | direção: ritmo (vermelho → flutuava): pausa sem pontuação no meio da frase → 0.12 s |
| cabeça → 27394 | virgula | 0.440 s | 0.620 s | direção: ritmo (cabeça → 27394): suspense antes do número (silêncio gravado de 0,44 s; o Whisper alinhou o número como uma palavra só, que começa depois do começo falado) → 0.62 s |
| vez → que | nenhuma | 0.330 s | 0.120 s | direção: ritmo (vez → que): pausa sem pontuação no meio da frase → 0.12 s |
| vida → Lucas | frase | 0.290 s | 0.380 s | direção: ritmo (vida → Lucas): virada: do mundo inteiro para a reação do Lucas → 0.38 s |
| desesperado → Começou | frase | 0.420 s | 0.350 s | direção: ritmo (desesperado → Começou): desespero: a lista de ações entra rápida → 0.35 s |
| segundo → Mas | frase | 0.340 s | 0.520 s | direção: ritmo (segundo → Mas): virada: 'Mas havia um problema' → 0.52 s |
| problema → ele | virgula | 0.470 s | 0.450 s | direção: ritmo (problema → ele): dois-pontos: o problema → 0.45 s |
| viver → Não | frase | 0.500 s | 0.400 s | direção: ritmo (viver → Não): anáfora 'Não conseguia…' em sequência → 0.40 s |
| tranquilo → Não | frase | 0.500 s | 0.300 s | direção: ritmo (tranquilo → Não): anáfora 'Não conseguia…' em sequência → 0.30 s |
| número → Até | frase | 0.460 s | 0.560 s | direção: ritmo (número → Até): entrada do senhor ('Até que um dia') → 0.56 s |
| restantes → Mas | frase | 0.480 s | 0.500 s | direção: ritmo (restantes → Mas): contraste: 'Mas, ao contrário de Lucas' → 0.50 s |
| sorrindo → Lucas | frase | 0.470 s | 0.560 s | direção: ritmo (sorrindo → Lucas): o sorriso do senhor assenta antes da pergunta → 0.56 s |
| morrer → O | frase | 0.460 s | 0.620 s | direção: ritmo (morrer → O): peso depois da pergunta desesperada, antes da resposta calma → 0.62 s |
| a → vida | nenhuma | 0.000 s | 0.020 s | pausa da interpretação mantida (0.00 s) |
| tudo → Aquelas | frase | 0.510 s | 0.620 s | direção: ritmo (tudo → Aquelas): a resposta do senhor assenta → 0.62 s |
| pensar → Naquela | frase | 0.460 s | 0.560 s | direção: ritmo (pensar → Naquela): mudança de tempo: 'Naquela noite' → 0.56 s |
| celular → abraçou | virgula | 0.360 s | 0.400 s | direção: ritmo (celular → abraçou): lista calorosa, ritmo regular → 0.40 s |
| família → pediu | virgula | 0.280 s | 0.400 s | direção: ritmo (família → pediu): lista calorosa, ritmo regular → 0.40 s |
| relógio → Na | frase | 0.530 s | 0.620 s | direção: ritmo (relógio → Na): salto de tempo: 'Na manhã seguinte' → 0.62 s |
| diferente → dei | virgula | 0.610 s | 0.400 s | direção: ritmo (diferente → dei): vírgula (0,84 s gravados) → 0.40 s |
| sé → e | nenhuma | 0.350 s | 0.150 s | direção: ritmo (sé → e): pausa sem pontuação no trecho incerto → 0.15 s |
| e → olhou | nenhuma | 0.500 s | 0.150 s | direção: ritmo (e → olhou): pausa sem pontuação no trecho incerto → 0.15 s |
| cabeça → e | nenhuma | 0.460 s | 0.200 s | direção: ritmo (cabeça → e): pausa sem pontuação no meio da frase → 0.20 s |
| desaparecido → Mas | frase | 0.490 s | 0.560 s | direção: ritmo (desaparecido → Mas): revelação: a mensagem no espelho → 0.56 s |
| espelho → Você | virgula | 0.420 s | 0.560 s | direção: ritmo (espelho → Você): suspense antes de ler a mensagem → 0.56 s |
| deles → E | frase | 0.470 s | 0.620 s | direção: ritmo (deles → E): da moral para a pergunta ao público → 0.62 s |
| você → Se | frase | 0.290 s | 0.350 s | direção: ritmo (você → Se): 'E você?' emenda na pergunta → 0.35 s |
| saber → Comenta | frase | 0.480 s | 0.550 s | direção: ritmo (saber → Comenta): pergunta ao público assenta antes do convite → 0.55 s |
| — | pausa final | 0.240 s | 0.500 s | final padronizado |

## 4. Tratamento

- ganho de entrada +1.0 dB (de -21.0 para -20 LUFS) antes da compressão
- filtro de graves em 70 Hz (sempre: tira ronco e subgrave sem efeito na voz)
- remoção de cliques: não aplicada (nenhum clique detectado)
- redução de ruído: não aplicada (piso -61.9 dBFS, abaixo de -55)
- equalização: nenhuma (o timbre fica como foi gerado)
- de-esser: não aplicado (sibilância em -24.09 dB do total)
- compressão: não aplicada (preset expressivo: a diferença entre fala e grito fica como foi gerada)
- loudness: ganho fixo até -19.0 LUFS e limitador de pico verdadeiro (sobreamostragem 4×) em -1.5 dBTP; resultado -19.0 LUFS, -1.8 dBTP; limitador agindo em 0.56 % do tempo (mais de 1 dB em 0.2 %, mais de 3 dB em 0.01 %; máximo 4.4 dB, em picos isolados)

## 5. Controle de qualidade

- ✅ **original_preservado**: SHA-256 7052c3ee45bc0146… igual ao registrado
- ✅ **palavras_intactas**: diferença máxima entre cada palavra do original (com o ganho dirigido) e a editada: 0.00e+00 (arredondamento de tempo ≤ 1 amostra)
- ✅ **sem_aceleracao**: maior diferença de duração de uma palavra: 0.00 ms (310 palavras)
- ✅ **tempos_coerentes**: palavras em ordem, sem sobreposição e dentro do áudio final
- ✅ **pausas_dentro_das_regras**: maior silêncio interno medido no final: 0.650 s (teto 0.7 s; proibido ≥ 0,8 s)
- ✅ **pausas_com_fala_preservadas**: 0 pausa(s) não editada(s) por conter fala (listadas no relatório)
- ✅ **loudness**: -19.0 LUFS (alvo -19.0 ± 0,6)
- ✅ **pico_verdadeiro**: -1.8 dBTP (máx. -1.5)
- ✅ **sem_clipagem**: 0 amostra(s) em fundo de escala
- ✅ **tom_preservado**: tom mediano 124.2 → 124.2 Hz (+0.00 %); faixa 14.4 → 14.1 semitons
- ✅ **timbre_sem_exagero**: variação por banda (dB, final − original): graves_20_80 -3.18, corpo_80_250 -0.05, lama_250_500 +0.07, medios_500_2k -0.07, presenca_2k_5k +0.15, sibilancia_5k_10k +0.14, ar_10k_mais +0.18
- ✅ **expressividade_preservada**: nível de cada frase em relação à mediana, original → final: maior mudança +0.3 dB (frase 17; tolerância ±1.0 dB) · frases mais fortes: 26 +3.8 → +3.8 dB; 18 +1.8 → +2.0 dB; 6 +1.4 → +1.7 dB · faixa de loudness 2.6 → 2.6 LU
- ✅ **emocao_dirigida**: 1 trecho(s) de emoção: fala_exclamada “Como você consegue ficar tão” +0.5 → +2.2 dB (mín. +1.5; ganho +1.6)
- ✅ **sincronia_final**: deslocamento entre o áudio editado e o tratado: 0 amostra(s) (os tempos das palavras valem para o final)
- ✅ **atraso_dos_filtros_compensado**: atraso medido e compensado: filtros -4 amostra(s), loudness 0 amostra(s)

## 6. Marcações para a edição audiovisual

38 cortes visuais, 7 impactos, 7 espaços para efeitos sonoros e 16 transições em `marcacoes.json` (tempos do áudio final). Nenhum efeito sonoro foi adicionado.

## 7. Limitações

- Tempos das palavras pelo Whisper (reconhecimento de fala local) com ajuste pelas pausas; conferir no vídeo de conferência.
- A edição não cria interpretação que não foi gravada: frases marcadas como monótonas precisam de nova geração.
- Análise por medição (energia, tom, espectro); a avaliação de ouvido é do diretor.
