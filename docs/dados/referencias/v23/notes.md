# v23 — referência enviada pelo diretor em 06/12/2026

Arquivo: `snaptik_7713219643678166292_v3.mp4` (raiz do repositório), 1080×1920, 30 qps, 110,7 s.
Pedido do diretor: "adicione esse vídeo nas referências também, manter a mesma maneira, analisar quadro por quadro e manter as
edições exatamente como os vídeos de referência utilizam".
Medido com `vref.py` (skill analisar-referencias-video): `summary.md`, `shots.json`, `events.json`, `captions.json`, `audio.json`,
`persec.json`, folhas `sheet_1fps_*.jpg` e `detail.jpg` nesta pasta. Tiras a 12 qps (3, 6, 16, 33, 46, 72 e 85 s) vistas no rascunho.
A medição rodou com a CPU dividida com o Blender: não muda os números (quadro a quadro), só o tempo.

**Proibido copiar:** os personagens (menino loiro que vira tiranossauro, o "Will", o mascarado de capuz), o @ do criador que aparece
nas camisetas, nas telas e nas paredes, a história (série de "supers", "parte oito"). Vale o ESTILO: edição, câmera, efeitos, luz.

## Formato e roteiro
- Episódio de série (termina com "segue aí pra ver quem tá atrás da máscara, na parte oito"): gancho de suspense com personagem
  misterioso no fim, olhos acesos e o rosto rachado de luz verde.
- Narração em 3ª pessoa, frases curtas, ação já no 1º segundo ("o Otávio absorve tudo que come").

## Cortes e ritmo (medido)
- 81 planos detectados, 43,9 cortes/min, plano mediano 1,33 s (p10 0,27 · p90 2,5). Parte dos "cortes" são chicotes e transformações
  (51 eventos de chicote): o ritmo real é de ~35–40 cortes/min, como a v22 (estimativa visual, não medida com filtro de estrutura).
- 7 fusões curtas (0,1–0,7 s): são TRANSFORMAÇÕES contínuas (o corpo vira outro na mesma tomada) emendadas num chicote com rastro,
  não fusões de corte.
- 2 quadros segurados (19,1 s e 98,2 s): a pausa antes do impacto.

## Câmera (medido)
- Push-in em 39 dos 81 planos (mediana +4,7 %/s), pull-out em 17 (5 fortes, revelação), crash-zoom em 12 (de +48 % a +1700 %:
  mergulho até dentro do corpo), giro em 9, chicote em 8 planos, tilt para cima em 11 (olhar o gigante de baixo).
- Ease-out em 37 planos (começa rápido e assenta), ease-in 12, ease-in-out 13: a câmera "chega" e se acomoda.
- Tremida: 78 trechos (42/min), amplitude até 10 px nos impactos; nos planos calmos não treme.
- Por cima do ombro: a nuca/ombro de um personagem em primeiro plano DESFOCADO e o gigante lá atrás (48 s, 59–62 s); câmera atrás
  do grupo de costas (59,7 s).
- Closes: rosto ocupando 40–60 % da largura, alto da cabeça a 5–15 % do topo (como na v22); super close do olho ocupando a tela (73 s).

## Edição e gráficos (o que é novo em relação à v22)
- **Etiquetas de dados na tela**: número pequeno com a unidade junto do objeto ("70 kg" ao lado do personagem, "35 mil N" na mordida,
  "5,1°" na geladeira, "faro" apontando o focinho), letra branca pequena, sem caixa, aparece com pop e some no corte.
- **Barra de progresso** com rótulo ("osso" + barra amarela esvaziando) no insert dentro do corpo.
- **Lupa circular**: círculo fino branco com o detalhe ampliado dentro (6,5 s, 98 s) e anéis de mira/impacto em volta do personagem
  (33 s, 59,7 s).
- **Raio-X / corte dentro do corpo**: insert estilizado laranja (estômago) com o objeto flutuando no líquido.
- **Rastro de movimento** na corrida e no salto: cópias semitransparentes do corpo atrás dele + linhas de velocidade (16 s).
- **Estilhaço de vidro / clarão de impacto** com raios brancos na transição para a reação (46 s).
- **Parede explodindo** com destroços e poeira voando na direção da câmera (72 s).
- **Linhas de velocidade radiais** no grito (33 s) e no susto.
- Personagem se transforma em 1 s numa só tomada, depois chicote com borrão até o plano seguinte (3–4 s).

## Cor e luz (medido)
- Luma 0,42 · saturação 0,49 · contraste 0,145 · vinheta 0,47 (MAIS forte que a v22: 0,60).
- Sombras azul-violeta fortes (L 12, a +12, b −22); altas luzes quentes mas contidas (L 60, b +17): noite azul, janelas laranja.
- Mais escura e mais saturada que a v22 (luma 0,53 · sat 0,41). Nitidez 597 (v22 803): fundo mais suave.
- Áreas lisas 0,49, contorno 0,025: personagem 3D liso com sombreado suave, sem linha preta.

## Legendas (medido)
- 155 blocos (84/min), 2,8 palavras por bloco, 0,70 s cada, letra a 3,1 % da altura, destaque amarelo em 36 % do texto (hue 42°),
  pop 97 → 100 % em 2 quadros.
- **A posição muda com a cena**: 66 % no terço de baixo (y 0,74), 22 % no meio, 12 % no alto (y 0,17) quando a ação ou o rosto está
  embaixo. Nunca cobre o rosto.

## Áudio (medido)
- −14,1 LUFS, LRA 3,8, pico −1,4 dBTP; voz 39,9 %, graves 28,2 %; 1,72 eventos sonoros por segundo.

## O que levar para os nossos vídeos (além do que a v22 já pede)
1. Etiquetas de dados pequenas junto do objeto quando a narração cita número, medida ou nome de coisa (sem caixa, com pop).
2. Lupa circular para mostrar detalhe e anéis de impacto em volta do personagem nos momentos fortes.
3. Rastro de movimento (cópias semitransparentes) em corrida, salto e queda.
4. Legenda que sobe para o alto quando o rosto ou a ação está no terço de baixo.
5. Cor da noite mais escura e mais azul (luma ~0,42–0,53), vinheta forte, janelas quentes.
6. Câmera com ease-out (chega rápido e assenta), push-in contínuo, crash-zoom e chicote só nos impactos, tremida só nos impactos.
7. Final com gancho de suspense quando for série.
