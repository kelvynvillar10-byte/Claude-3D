# EP10 — "A cidade dividida por um muro"

**Status:** produzido a pedido do diretor, com o roteiro e a narração dele (ElevenLabs). v1 entregue em 04/12/2026. **v2 (escalada refeita a pedido do diretor) entregue em 04/12/2026, aguardando avaliação.**
- Pedido para a música: "Fazer com um toque de fundo sem atrapalhar a narração, um toque que combine com o vídeo".
- Final em aberto, como no roteiro: quem estava no sofá da mansão não é mostrado. Aparece só uma silhueta 2D vista por trás.

## v2 (04/12/2026): escalada refeita, pedido do diretor
Pedido: "Dá pra melhorar ele subindo e cavando as cenouras na parede, dando impressão de escalada mesmo, a câmera próxima mostrando ele escalando".
**Vídeo: `export/MC_ep10_muro_v2.mp4`** (mesma duração e mesmos tempos da v1). Só o trecho de 39,3 s a 43,3 s (H17, H18, H18s1) foi renderizado de novo e encaixado no lugar; a contagem de quadros foi conferida: 3.125.

**Escalada pose a pose (`Escalada` em `codigo/cenas_ep10.py`):**
- uma cenoura crava no alto e a mão fica presa onde ela entrou;
- o corpo sobe puxando, e o joelho do lado que cravou sobe e empurra;
- a outra mão arranca a sua cenoura, sobe e crava mais alto.
- As mãos vão por IK até a posição de cada cravada.

**Câmeras novas, de perto (`codigo/placas_ep10.py`):**
- **MUR_esc_baixo** (H17, "e começou a escalar o muro"): 3/4 de trás, baixa, a uns 3,6 m. Mostra a calçada e a base do muro; ele sai do chão com a 1ª cravada.
- **MUR_esc_lado** (H18 e H18s1, "depois de muito esforço, finalmente"): de lado, lá no alto, olhando para baixo, com a calçada e o portão lá embaixo. Suado, ele crava e puxa sem parar.

**Na parede (`codigo/graficos_ep10.py`):**
- cada cravada abre um **furo** com rachaduras e solta **lascas de concreto e poeira**, com um tremor curto de câmera;
- os furos ficam: no plano do alto aparece a **trilha de furos** descendo o muro, o caminho que ele já subiu.

**Som:** uma "cravada" (estalo seco, baque grave e lascas caindo) em cada golpe, nos mesmos tempos da imagem (8 golpes: 3 no H17, 5 no H18). Substitui o "toc" ritmado da v1.

**Pré-QA do trecho:**
- tremor até 4 trocas de sentido por segundo (o limite é 5);
- 0 braços cruzando;
- 0 cotovelos invertidos.

**Correção técnica:** com a câmera olhando de cima, a parede atrás da cabeça ficava "mais perto" que os pés e cortava o corpo na diagonal. Criei o fator `prof_fator` de profundidade por plano (0,8 no H18).

Padrão aprovado em 03/12/2026, ligado por padrão em `codigo/cenas_ep10.py`:
- `ELENCO=v2`;
- `ATUACAO=natural`;
- `LUZ=ref`.

Também segue as regras do diretor:
- olho branco arregalado só no susto (lista `SUSTO`: N36, "perplexo");
- nenhuma mão nas costas;
- caminhada de perfil;
- narração expressiva;
- **mão e braço nunca atravessam um apoio**: pré-QA `mao_no_apoio`, regra de 04/12/2026, criada depois dos erros do EP09.

**Vídeo: `export/MC_ep10_muro_v1.mp4`** (104,2 s, 1080×1920, 30 qps, 3.125 quadros, crf 20)
- QA: **23/23** (`saida/qa_relatorio.json`).
- Folha de contato: `saida/folha_contato_1qps.jpg`.
- Mapa fala → imagem: `saida/mapa_fala_imagem.json`, com 49 palavras-chave.

## Narração
- ElevenLabs, voz do diretor, tratada em `narracao/edicoes/ep10_narracao/`: 102,53 s, QA 14/14, preset expressivo. O original foi preservado.
- No master (`saida/audio_qa.json`):
  - −15,7 LUFS, pico −1,0 dBTP, LRA 2,7 LU, **sem limitador**;
  - voz sem compressão;
  - expressividade: pior diferença 0,2 dB, dentro do limite de ±1 dB;
  - falas com emoção: frase 12 +1,8 dB, frase 21 +1,7 dB.

## Trilha ("toque de fundo") e efeitos
Trilha procedural feita aqui, sem biblioteca externa (`codigo/audio_ep10.py`). O episódio é uma fábula, então a trilha é uma caixinha de música em Lá menor, a 76 BPM, com pad quente e baixo pizzicato.
- **Escada de ouro** (K26): a música sobe para Dó/Fá maior, com arpejo de harpa e brilho agudo.
- **Janela** (N34 até "justamente"): suspense, com nota grave sustentada, trêmulo e notas descendo. Na pausa dramática a música **para**.
- **Segredo** (P39): um acorde suave.
- **Convite** (P40): a música volta leve.
- Abaixa 12 dB sob a voz (ducking).
- **Voz acima da trilha, medida em cada palavra:** mediana 24,9 dB, mínimo 8,8 dB.
  - Trechos de alinhamento menores que 0,1 s ficam fora da medida. Eles caem no silêncio entre palavras (cerca de −40 dBFS) e davam um falso "−5 dB".
- 102 efeitos sonoros baixos, ligados às ações (`saida/sfx.json`): porta e rangido, degraus, harpa, tique do relógio, vassoura, carimbo, coração.
- **O áudio final não foi ouvido** (não há como ouvir aqui). O nível da trilha é uma escolha medida: se o diretor achar a trilha alta ou baixa, é um ajuste de um número (`db(-14)` em `audio_ep10.py`).

## Elenco (PROPOSTA, aguardando aprovação do diretor)
Personagens originais em `personagens/elenco_v2/elenco_ep10.py`, no estilo do elenco v2.1. Nenhum rig aprovado foi alterado.
- **Dudu** (~20 anos, 1,72 m, 6,2 cabeças): cabelo crespo alto, camiseta turquesa "Modo Curioso", jeans. Escala o muro com as duas cenouras.
- **Sebastião** (~68 anos, 1,70 m): grisalho com entradas, bigode, uniforme de zelador com o patch "Modo Curioso". É o único autorizado a atravessar a porta.
- **Moradores**, sem fala: elenco do EP08 e do EP09.
- **Quem estava no sofá:** não tem personagem, só a silhueta 2D (a narração deixa em aberto).

## Cenários
Novos (kit `cenografia/componentes/muro_ep10.py`, câmeras em `codigo/placas_ep10.py`):
- O **muro** de 16 m na rua da E6, com a porta de ferro e a capa no topo.
- O **outro lado**, igual ao primeiro.
- A **escada de ouro** (150 degraus), saindo de trás das nuvens.
- A **mansão de mármore** sobre um chão de nuvens:
  - colunas, portão e grade de ouro;
  - carros de luxo (tipo novo "esportivo de luxo", sem marca);
  - a sala com o sofá vista pela janela.

## Decupagem (59 planos, mediana 1,69 s, 33 cortes/min)
1. **A cidade dividida** (0–13,2 s): o bairro, o muro, os moradores, as casas, os buracos, a nuvem de chuva.
2. **O sonho** (13,2–17,5 s): balão com chuva de dinheiro, mansão e carro.
3. **A regra** (17,5–30,6 s): o paredão, a placa de proibido, o Sebastião com o crachá, a porta abrindo, ele some e o relógio corre.
4. **A decisão** (30,6–44,7 s): o Dudu cansado e decidido; as cenouras afiadas; escala o muro com elas e chega ao topo.
5. **O outro lado** (44,7–61,6 s): de costas no alto; "?"; os ícones riscados; tela dividida mostrando "igual ao lado pobre".
6. **A escada** (61,6–77,0 s): ela surge com raios dourados; o Dudu sobe de perfil; o relógio marca o tempo.
7. **A mansão** (77,0–86,4 s): a revelação, o mármore, o portão de ouro, os carros.
8. **A janela** (86,4–96,5 s): ele espia sem apoiar as mãos no peitoril; a silhueta no sofá; ele fica perplexo (susto); a nuca começa a virar; escuro no "justamente".
9. **Final** (96,5–104,2 s): a interrogação gigante, o CTA com balão e SEGUIR, e a cartela "COMENTA AÍ: QUEM ESTAVA NA MANSÃO?".

## Correções feitas durante a produção (vistas nos quadros de teste)
- **Mansão:** saía estourada, branca e com névoa. Causa: o bloom do `LUZ=ref` sobre o mármore claro com sol de frente. Correção: na hora "ceu", bloom 0,2, exposição −1,0 e saturação 1,25.
- **Escada:** o Dudu saía fora do quadro na base (K27) e no plano de longe (L29). Ele foi reposicionado na linha da câmera, e a exposição foi reduzida por causa dos raios dourados.
- **Carros (M33):** o Dudu estava fora do quadro e passou a andar entre os carros.
- **Pré-QA `mao_no_apoio`:**
  - H19: no 1º quadro, ao subir pela borda, a mão ficava abaixo da capa do muro. Agora a pose já entra com as mãos em cima da capa.
  - L29: a subida em ×4 lia como tremor e passou para ×1,7. O relógio acelerado é que mostra o tempo passando.

## Limitações conhecidas
- O pan 2D não passa do overscan da placa, então o ângulo de cada câmera é fixo.
  - Na tela dividida (J23), a metade de cima mostra mais o muro que a rua.
  - No I20 (de costas no topo), o Dudu fica no canto superior esquerdo, cortado na cabeça, como num "por cima do ombro".
- O chão de nuvens da mansão deixa o primeiro plano claro e um pouco enevoado (M33).
- K28: o corrimão de ouro passa na frente da cintura do Dudu. É a oclusão correta, mas o corrimão brilha e aparece como uma faixa clara.
- A escada de ouro em ESC_revela fica clara (nuvens + raios), mesmo com a exposição reduzida.

## Como refazer
```
cd producoes/ep10_muro/codigo
MAX_PLACAS=2 ../../../.venv/bin/python placas_ep10.py                      # cenários (cache em .cache/cenografia)
TRABALHADORES=3 MAX_PLACAS=2 ../../../.venv/bin/python cenas_ep10.py      # vídeo sem áudio (_cache/video_sem_audio.mp4) + saida/planos.json
../../../.venv/bin/python audio_ep10.py                                     # saida/mix.wav (depois do planos.json)
ffmpeg -i ../_cache/video_sem_audio.mp4 -i ../saida/mix.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart ../export/MC_ep10_muro_v1.mp4
../../../.venv/bin/python qa_ep10.py ../export/MC_ep10_muro_v1.mp4
```
