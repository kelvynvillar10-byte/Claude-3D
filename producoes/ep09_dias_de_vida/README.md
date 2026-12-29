# EP09 — "E se você acordasse sabendo quantos dias ainda tem de vida?"

**Status:** produzido a pedido do diretor, com a narração do ElevenLabs ("Esse áudio do Modo Curioso fica muito melhor as expressões do que o do MiniMax… criar esse vídeo com o áudio do ElevenLabs"). **v1 entregue. O diretor vai postar assim, sem refazer (04/12/2026).** Erros apontados por ele, para corrigir só nos próximos episódios: deitado, o braço atravessa a cama; sentado, a mão atravessa o banco.

Padrão aprovado em 03/12/2026, ligado por padrão em `codigo/cenas_ep09.py`:
- `ELENCO=v2`: elenco v2.1;
- `ATUACAO=natural`;
- `LUZ=ref`.

Também segue as regras do diretor:
- olho branco arregalado só nos sustos (lista `SUSTO`);
- nenhuma mão dobrada nas costas;
- caminhada de perfil;
- narração expressiva.

**Vídeo: `export/MC_ep09_dias_de_vida_v1.mp4`** (122,7 s, 1080×1920, 30 qps, 3.681 quadros, crf 20)
- QA: **20/22** (`saida/qa_relatorio.json`), com 2 falhas:
  - **duração**: 122,7 s, acima dos 120 s da diretriz. A narração tem 120,6 s de fala; o resto é a cartela final.
  - **gancho**: o 1º corte cai em 2,05 s, 0,05 s acima do limite de 2 s. O plano termina na palavra "você" da narração.
- Folha de contato: `saida/folha_contato_1qps.jpg`
- Mapa fala → imagem: `saida/mapa_fala_imagem.json`, com 52 palavras-chave.

## Narração
- ElevenLabs (eleven_v4), voz do diretor, tratada em `narracao/edicoes/ep09_narracao_eleven/`: 121,06 s, QA 14/14, preset expressivo. O original foi preservado.
- **Tempo do número corrigido em 04/12/2026** (`voz_palavras.json`, palavras 51 e 52).
  - O Whisper tinha marcado "27" em 22,08 s e "394" em 22,6 s.
  - Pela energia da voz, a fala do número vai de 20,3 s a 22,8 s. Os tempos foram corrigidos para "27" em 20,30–21,35 s e "394" em 21,45–22,80 s.
  - Efeito no vídeo: o número, a legenda e o close agora entram com a fala, cerca de 1,8 s antes do que na 1ª montagem.
  - Efeito no QA: a frase 7 deixou de ser medida sobre o silêncio (antes: +11,3 dB de diferença, falso).
  - O relatório da pós-produção da narração ainda mostra a frase 7 em −16,1 dB por causa desse tempo antigo. Nenhum ganho foi aplicado a ela: o preset expressivo não aplica ganho por frase.
- "né?" (7,4 s): a janela da palavra cai sobre um trecho muito baixo (cerca de −48 dB). Pode ter sido dita muito baixinho. **Não verificado de ouvido.**
- A voz entra **sem compressão e sem ganho por frase**.
- **Expressividade no master** (`saida/audio_qa.json`): pior diferença 0,9 dB (frase 7), dentro do limite de ±1 dB.
- Master: −15,6 LUFS, pico −1,0 dBTP, LRA 3,8 LU, **sem limitador**. O pico verdadeiro limitou o ganho.
- Trilha procedural: suspense em ré menor a 72 BPM, com tique-taque de relógio. A partir "daquela noite" (J32) ela fica calorosa, em fá maior.
- 122 efeitos sonoros (`saida/sfx.json`).
- **O áudio final não foi ouvido** (não há como ouvir aqui). Tudo o que está acima foi medido.

## Elenco (PROPOSTA, aguardando aprovação do diretor)
Personagens originais em `personagens/elenco_v2/elenco_ep09.py`, no estilo do elenco v2.1. Nenhum rig aprovado foi alterado.
- **Lucas** (~26 anos, 1,75 m): topete escuro; camiseta mostarda "Modo Curioso" na rua; pijama cinza-azulado "Modo Curioso" em casa.
- **O senhor** (~75 anos, 1,68 m): calvo no alto, cabelo e bigode brancos, camisa bege "Modo Curioso".
- **A mãe** e **o pai**: no abraço e no jantar.
- **Passantes** da rua: elenco do EP08, sem fala.

## Cenários
- Novos (kit `cenografia/componentes/casa_ep09.py`, câmeras em `codigo/placas_ep09.py`):
  - o banheiro com o espelho (BAN_a/b/c);
  - o quarto do Lucas (QUA_a/b);
  - a sala de jantar da família (JAN_a/b/c).
- A rua aprovada da E6, com um banco de praça na calçada (BANCO_a/b), mais o sobrado e as câmeras do EP08 (CASA_a, CORRE, RUA).
- A sala do EP02.
- Como o hash de cache das placas inclui todos os componentes, as placas reaproveitadas foram renderizadas de novo.

## Decupagem (75 planos, mediana 1,52 s, 36 cortes/min)
1. **A pergunta** (0–11,7 s; A01–B04s1): o Lucas acorda; "quantos dias"; a vantagem e "a pior coisa".
2. **O espelho** (11,7–23,6 s; C05–C09s1): 07:00, o banheiro, o número no reflexo e o susto (27.394).
3. **Diminuindo** (23,6–30,5 s; D10–D11b): "achou que estava maluco", o relógio de segundos.
4. **Não era o único** (30,5–42,7 s; E12–E14b): a pesquisa no celular, o globo com os números, as pessoas na rua e a ampulheta "DIAS DE VIDA".
5. **O desespero** (42,7–61,9 s; F15–G24b): evitar o trânsito, parar de comer besteira, exercícios, abandonar o emprego, o calendário riscado, a insônia, a TV sem graça.
6. **O senhor** (61,9–74,2 s; H25–H28s2): o banco, "3 dias restantes", o sorriso e a pergunta.
7. **A resposta** (74,2–85,8 s; I29–I31s1): "esperando o momento certo", "desperdiçando tudo", o Lucas pensativo.
8. **Aquela noite** (85,8–95,6 s; J32–J35s1): desliga o celular, abraça a família, pede desculpas, o jantar sem olhar o relógio.
9. **A manhã seguinte** (95,6–112,5 s; K36–K40s1): o número desapareceu (susto) e a mensagem no espelho.
10. **Final** (112,5–122,7 s; L41–FIM): "e você?", SIM/NÃO, CTA e a cartela.

## Banco da praça (correções pedidas pelo diretor em 04/12/2026)
- "estão sentados no ar": os dois passaram para cima do assento (x −5,34/−5,50).
- "Lucas sentado para o lado errado / o senhor muito menor":
  - Na BANCO_b os dois sentam **de perfil, virados para a frente do banco**, lado a lado a 0,65 m; o Lucas fica à esquerda e olha para o senhor.
  - As cabeças ficam quase na mesma altura. O senhor fica levemente menor, porque é mais baixo e está um pouco mais longe da câmera.
  - Os closes do senhor (H26, I29, I30) são de frente, da cintura para cima, com o encosto atrás.
- Motivo: no rig, sentar **de frente ou 3/4 não desenha a coxa em escorço**, então a figura de corpo inteiro parece uma pessoa baixa em pé. Por isso, sentado de corpo inteiro só de perfil (limitação do rig).

## Limitações conhecidas
- Duração de 122,7 s, acima dos 120 s, por causa da narração.
- O 1º corte cai em 2,05 s.
- QUA_a: o livro `livro_2` da estante flutua 2,3 cm (vem de `interior.py`; não foi corrigido, para não renderizar todas as placas de novo).
- Sentado de frente só em close (limitação do rig, ver acima).
- O render do trecho de 19,2 s a 23,8 s (quadros 575–714) foi refeito à parte, depois da correção do tempo do número, e encaixado no vídeo. A contagem de quadros foi conferida: 3.681.
- O QA do mapa fala → imagem passou a aceitar o sub-corte de câmera do mesmo plano (ID + "s" + n) como o plano certo: o sub-corte é a mesma ação com outra câmera.

## Como refazer
```
cd producoes/ep09_dias_de_vida/codigo
TRABALHADORES=3 MAX_PLACAS=2 ../../../.venv/bin/python cenas_ep09.py      # vídeo sem áudio (_cache/video_sem_audio.mp4)
../../../.venv/bin/python audio_ep09.py                                     # saida/mix.wav
ffmpeg -i ../_cache/video_sem_audio.mp4 -i ../saida/mix.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart ../export/MC_ep09_dias_de_vida_v1.mp4
../../../.venv/bin/python qa_ep09.py ../export/MC_ep09_dias_de_vida_v1.mp4
```
