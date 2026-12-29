# v22 — referência enviada pelo diretor em 05/12/2026

Arquivo: `snaptik_7714720660903316788_v3.mp4` (raiz do repositório), 1080×1920, 30 qps, 123,0 s.
Pedido do diretor: "nos próximos vídeos seja exatamente parecido os detalhes do cenário, a aproximação da câmera nos personagens, os efeitos".
Medido com `vref.py` (skill analisar-referencias-video): `summary.md`, `shots.json`, `events.json`, `captions.json`, `audio.json`, `persec.json`, folhas `sheet_1fps_*.jpg` e `detail.jpg` nesta pasta.

**Proibido copiar:** o personagem (menino de pintura facial e linhas verdes no corpo), o @ do criador que aparece no vídeo (na camiseta, na lousa, na parede, no prédio), a história e as telas de rede social. Vale o ESTILO: cenário, câmera, efeitos, luz.

## Formato e roteiro
- Continuação de série: abre com ação já em andamento ("ele abriu os olhos"), 3 legendas no 1º segundo.
- Narração em 3ª pessoa contando a história de um personagem, com volta ao passado (caverna), virada metalinguística no fim e "Segue aí" + "essa história começa agora".

## Cortes e ritmo (medido; ver a nota)
- O detector marca 94 cortes, mas parte deles é o PULSO DO BRILHO do poder (a aura pisca e muda o histograma). Conferido nas tiras de 8–9 s e 33–35 s.
- Filtrando por estrutura (correlação das bordas 3 quadros antes e depois do corte < 0,6): **70 cortes reais, 71 planos, 34,6 cortes/min, plano mediano 1,5 s (p25 0,91 · p75 2,27)**. O limiar é escolha nossa: número estimado, não exato.

## Aproximação da câmera nos personagens (contagem visual dos 71 planos, 1 quadro por plano: `planos.jpg` no rascunho, não versionado)
- Close (cabeça e ombros, rosto ocupando 40–60 % da largura): ~19 planos (27 %), quase todos com câmera na altura do peito olhando um pouco para cima; o alto da cabeça fica a ~5–15 % do topo e a legenda cai sobre o peito.
- Plano médio (cintura/joelho): ~15 (21 %). Close + médio = ~48 % dos planos.
- Corpo inteiro / aberto / plongée de cima com multidão: ~21 (30 %).
- Insert, detalhe, gráfico ou tela: ~16 (23 %); inclui um super close do olho ocupando a tela.
- Por cima do ombro (OTS) com o ombro/cabeça de outro personagem em primeiro plano desfocado: frequente nos diálogos e confrontos (planos 3, 5, 9, 61–62).
- Movimento: push-in em quase todo plano (mediana +8,8 %/s), crash-zoom em ~15 % (+45 a +160 %), pull-out forte de revelação com giro, chicotes com rotação de 20–30°.

## Cenário (o que dá a "riqueza" de detalhe)
- Cidade noturna azul-roxa com janelas acesas quentes; rua molhada com poças refletindo; portas de aço de loja com pichação; toldos listrados; postes, fios, placas, cartazes colados na parede; vans e carros estacionados; prédio clássico com faixas/estandartes coloridos; vitrine e interior de loja visíveis.
- Multidões de 30–60 crianças variadas (mesmo modelo, roupas e cabelos diferentes) em plano aberto.
- Profundidade de campo FORTE: fundo bem desfocado nos closes e médios, personagem nítido.
- Textura de papel/tela sutil na pele e nas roupas (visível em resolução cheia), sombra suave; contorno de luz colorida (rim) na silhueta.
- Outros ambientes: caverna laranja à luz de fogo (flashback dentro de uma moldura oval com borda escura), floresta verde, quarto, sala de aula, padaria, castelo sobre nuvens no pôr do sol.

## Efeitos
- Poder em verde-limão: linhas de energia brilhando no corpo e no rosto, olhos acesos, aura que contorna a silhueta e PULSA, vagalumes/partículas verdes subindo, rachaduras no chão com luz, onda de choque, campo de força (o soco para "a um dedo").
- Fogo 2D com faíscas; flash branco (3 no vídeo); tremida forte (72 trechos detectados; 35 por minuto).
- Transições: tela que se rasga como vidro revelando outros mundos, quadro dentro de um rolo de filme ("60 quadros/s"), cena virando desenho a lápis (linhas pretas no papel), fade para preto e para branco.
- Telas: celular com comentários e vídeos em grade (interface genérica de rede social: NÓS NÃO copiamos interface nem marca).

## Cor e luz (medido)
- Luma 0,53 · saturação 0,41 · contraste 0,185 · vinheta 0,60 (forte).
- Sombras roxo-azuladas (L 20, a +6,7, b −11,7); altas luzes quentes (L 80, b +27,1): igual ao padrão, com luz alta mais amarela.
- Bloom forte nas fontes de luz e no poder; aberração cromática leve nas bordas.

## Legendas (medido)
- 142 blocos (≈69/min), 3,5 palavras, 0,79 s por bloco, centro a 71 % da altura, letra com 3,6 % da altura, destaque amarelo em ~26 % do texto (hue 42°), pop 97,5 → 100 % em 2 quadros. Igual ao padrão.

## Áudio (medido)
- −14,0 LUFS, LRA 4,4, pico −2,0 dBTP; graves 38,6 % (trilha com mais grave que a mediana de 29 %), voz 33,5 %; 1,75 eventos sonoros por segundo.

## O que levar para os nossos vídeos
1. Mais closes de verdade: ~1 em cada 4 planos com rosto grande, câmera baixa na altura do peito, fundo desfocado; e planos por cima do ombro nos diálogos.
2. Cenário mais carregado de objetos de rua e pequenos detalhes (pichação, cartazes, poças com reflexo, fios, toldos, carros), sempre sem marca de terceiros.
3. Profundidade de campo forte nos closes; textura de papel leve; contorno de luz colorida.
4. Efeitos de poder com aura pulsando, partículas subindo e linhas de energia; rachaduras com luz no chão.
5. Transições especiais em momentos-chave (rasgo de vidro, desenho a lápis, rolo de filme), no máximo 2–3 por vídeo.

## Por que os personagens da v22 parecem "mais vivos" (pergunta do diretor, 05/12/2026)
Comparação visual de 8 quadros de cada (`comparacao_v22_x_ep10.jpg`) + medidas do vref:
- **É principalmente a LUZ, não o foco.** Nitidez medida (variância do Laplaciano): v22 803 × nosso 1010. Os closes da v22
  têm o fundo só um pouco mais suave (névoa + menos contraste lá atrás), não um desfoque forte.
- **Fundo escuro e frio, personagem quente e claro (figura × fundo).** Luma 0,53 × 0,70; saturação 0,41 × 0,29. Os nossos
  fundos ficam creme/brancos e leitosos (bloom + exposição do LUZ=ref): o personagem "afunda" no fundo.
- **Sombreado de volume no personagem.** Na v22 o corpo tem lado iluminado e lado na sombra, luz da cena colorindo a pele
  (laranja do fogo, azul da noite), contorno de luz na borda e sombra de contato. Os nossos têm preenchimento quase chapado
  (áreas lisas medidas: 0,55 × 0,40 na v22) e o tom de luz X1 é suave.
- Contraste global igual (0,18 × 0,18): a diferença está em ONDE fica o claro (no personagem) e o escuro (no fundo/cantos;
  vinheta 0,57 × 0,78).
O que vai para a cena de prova: exposição menor e sem névoa de bloom; fundo mais frio; passe de volume no personagem
(luz principal de um lado, sombra do outro, contorno, sombra de contato) como acabamento por cima do desenho, sem mexer no rig;
foco raso moderado só nos closes.
