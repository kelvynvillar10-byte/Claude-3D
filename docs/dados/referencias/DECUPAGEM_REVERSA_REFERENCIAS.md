# Decupagem reversa das referências v22, v23 e v24, e o que muda nos nossos vídeos

Feita em 09/12/2026, olhando todos os planos das três: v22 tem 95 planos, v23 tem 81 e v24 tem 82, com 3 quadros por plano.
- Folhas: `v22/decupagem/`, `v23/decupagem/`, `v24/decupagem/`.
- Tabela completa da v24: `v24/DECUPAGEM_REVERSA.md`.
- Ferramenta: `tools/analise/decupagem_reversa.py`.

**Medido** (vref + decupagem): tempo, duração, movimento e zoom da câmera, foco, fração de pele.
**Visto** (olhando as folhas): escala, composição, corpo, rosto, efeito e transição.
**Não verificado:** som por plano e o movimento entre os quadros amostrados.

Copiamos só o estilo. Personagens, nomes, o @ do criador, cartões, enredo e textos de interface deles não entram nos nossos vídeos.

## 1. Ritmo de montagem (medido)

| | planos | duração mediana | planos ≤ 0,4 s | planos ≥ 2,5 s | câmera parada |
|---|---|---|---|---|---|
| v22 | 95 em 123 s | 1,17 s | 26 (27 %) | 13 | 18 |
| v23 | 81 em 111 s | 1,33 s | 13 (16 %) | 9 | 10 |
| v24 | 82 em 139 s | 1,37 s | 4 (5 %) | 17 | 7 |
| **nosso EP10 v2** | 43 em 104 s | **2,20 s** | **1** | 16 | 5 |

- As referências alternam **rajadas de cortes muito curtos** (0,2–0,4 s) com planos de respiro (2,5–4,8 s). Nós cortamos em ritmo quase uniforme e não temos as rajadas.
- O EP12 (74 planos com subcortes em 138,9 s) já está mais perto da v24 (~1,9 s de média), mas ainda sem rajadas.

## 2. O que as três fazem e nós ainda não (em ordem de impacto)

1. **Rajada de cortes secos (staccato).** De 3 a 5 cortes de 0,2–0,33 s, com câmera parada, no mesmo enquadramento ou em enquadramentos vizinhos; a pose muda um pouco a cada corte.
   - Usada para dar ênfase a uma frase ou para escalar algo.
   - Exemplos: soco (v22 3–5), atacante caindo (v22 13–17), mão abrindo enquanto fala "ele sabe tudo" (v22 37–43), rachaduras crescendo a cada corte (v23 76–80).
   - **Para nós:** só montagem. Não mexe em rig nem em personagem.
2. **Legenda que sobe para o alto** quando o rosto ou a ação ocupa o meio e a parte de baixo do quadro.
   - Exemplos: v23 4, 6, 7, 18, 21, 24, 35; v22 9–11.
   - Nós sempre legendamos na mesma altura e às vezes cobrimos boca ou mãos.
   - **Para nós:** uma opção por plano no sistema de legenda.
3. **Por cima do ombro e cabeças desfocadas em primeiro plano**, nas três: v22 20, 50, 60; v23 25–26, 35, 48, 60, 67–69, 75; v24 57, 60, 63, 65, 69.
   - Dá profundidade e diz quem está olhando. Nós quase não usamos.
4. **Mergulho para dentro do corpo ou de um objeto**, nas três:
   - close, depois lupa circular ou zoom contínuo até o insert desenhado (estômago com barra "osso", cérebro, cordas vocais);
   - na saída, a lupa se fecha (pull-out até o plano de antes): v23 3, 37–38, 56–57; v24 3–4, 31, 76–77.
5. **Rótulo curto com número ou sentido**, pequeno, no ponto da ação: "70 kg", "35 mil N" com a silhueta de um elefante para comparar, "faro" seguindo o rastro do cheiro, "cálcio", "nervo".
   - Exemplos: v23 13, 23, 44; v24 38, 45–46.
   - Nós temos etiquetas, mas pouco ancoradas no ponto da ação.
6. **Quadro de impacto:**
   - silhueta em contraluz com raios, em preto e branco, por 2 quadros (v23 49);
   - estrela, anel de choque e poeira, com a câmera parada no impacto (v24 75).
7. **Transições com motivo:**
   - clarão da cor do poder tomando a tela (v22 25, 94);
   - íris circular para flashback (v22 26);
   - chicote com borrão de movimento (v22 30; v23 1, 6);
   - desfoque total e volta (v23 10–11; v24 27);
   - zoom para dentro da boca ou do olho (v24 3, 76).
8. **Mesma reação repetida em vários personagens**, um plano curto para cada (v23 65–66: mão no pescoço e olhos grandes).
9. **Personagem novo apresentado em um plano só**, de 0,9 a 1,3 s, com push-in e uma pose que já diz quem ele é (v22 35, 54; v24 36).
10. **Reflexo narrativo:** cena refletida na pupila (v22 33), olho refletido no vidro (v23 55), reflexo na poça (v24 19).
11. **Plano longo de respiro no fim, com o gancho da parte seguinte:** v22 95 (4,8 s), v24 82 (2,6 s), v23 81 (2,1 s).
12. **Contraste de escala:** personagem pequeno na frente de algo enorme atrás, com câmera baixa (v23 21, 24, 30). No muro do EP12, o muro faz esse papel.

## 3. Rosto e corpo nas três (visto)

- Olho com branco e pupila grande em quase todos os closes das três, não só no susto.
  - Hoje a nossa regra "olho branco arregalado só em susto" bloqueia isso.
  - Decisão do diretor pendente; a demonstração A×B mostra a diferença.
- Esforço "> <" (v24, v23 31), choro com lágrima (v24) e rubor (v22 84, v24 57).
- Mão perto do rosto nos closes: no peito, na testa, no pescoço, palma para cima. Em todas as três é o gesto que acompanha a fala.
- Poses de ação lidas pela silhueta (v23 19 voadora, 33 defesa, 42 bala), com borrão de movimento no corpo.

## 4. O que muda nos nossos vídeos

**Dá para aplicar já** (montagem, câmera e gráficos; não mexe em personagem nem em rig):

| # | mudança | onde no código |
|---|---|---|
| 1 | rajada de 3–5 cortes de 0,2–0,33 s nas frases de ênfase (2 a 4 por vídeo) | `corte()` com subcortes curtos e uma pose diferente em cada |
| 2 | legenda no alto quando o rosto ou a ação está embaixo | opção `legenda_alto` por plano |
| 3 | por cima do ombro em todo diálogo, com cabeça desfocada em primeiro plano | câmera atrás do ombro + desfoque da camada da frente |
| 4 | mergulho com lupa circular nos inserts de explicação | efeito novo de lupa no compositor |
| 5 | rótulo curto ancorado no ponto da ação | `etiqueta` com âncora 3D |
| 6 | quadro de impacto de 2 quadros (silhueta com raios) | efeito novo |
| 7 | clarão de cor e íris como transições | transições novas |
| 8 | plano final de respiro de 2,5–4,8 s com o gancho | decupagem |

**Depende de aprovação** (personagem e atuação): olho com branco fora do susto, lágrima, esforço "> <", rubor, *lip flap* e gestos novos de mão. Isso é a demonstração `producoes/prova_atuacao_v24/`.

**EP12:** o render atual segue a decupagem já feita (sem esses itens). Os itens 1 a 8 entram no próximo episódio, ou numa v2 do EP12 se o diretor pedir.

## 5. Decupagem da v22, plano a plano (visto nas folhas)

- 01 C close olhos acendem (brilho verde nos olhos/rosto), push +14%, figurantes ao fundo desfocados
- 02 G de frente, personagem musculoso correndo para câmera em rua noturna (vem de longe para perto), objeto desfocado em primeiro plano
- 03-05 C/PM de 3/4 ombro + punho: soco em 3 planos de 0,23–0,37 s (staccato, quase parado, câmera parada) "sem poder nenhum foi"
- 06 chicote -60% revela PA/G dos dois + figurantes ao fundo
- 07-08 G soco em curso 0,3–0,4 s
- 09-11 C perfil do rosto + punho parado a um dedo do escudo de energia (linha brilhante, faíscas), 0,3–0,8 s
- 12 PM chicote -60% tilt: personagem com aura/contorno de energia brilhante, partículas
- 13-17 G sequência de 5 planos curtos (0,2–0,33 s, câmera parada) do atacante empurrado, caindo sentado: animação pose a pose em cortes
- 18 G de cima (plongée total), multidão em volta, chicote + tilt -29%
- 19 G carro levantado no ar com energia, depois estilhaços (partículas brancas) push +39%
- 20 G OTS de costas (personagem em primeiro plano) olhando o herói com aura, fogo ao fundo, faíscas
- 21 G chicote+crash +73%: herói no centro de um padrão luminoso no chão, figurantes reagindo, partículas
- 22 G frontal multidão em volta (de costas em primeiro plano), prédio iluminado; 0,77
- 23 PM aura (contorno grande translúcido) olhos brilhando
- 24 C crash +46% olhos fecham brilhando
- 25 C luz verde estoura e toma a tela (transição por clarão de cor, 0,30)
- 26 transição em círculo (íris/janela redonda) para flashback na caverna, crash +90%, grupo com lanças
- 27 PM gestos dos dois braços (mão aberta para frente/lado), olhos fechados
- 28 INS folha com chuva estilizada (gotas luminosas) 0,53
- 29 G sombra/silhueta luminosa de animal (contorno verde) caçador com lança 0,33
- 30 chicote com borrão de movimento de 0,23 (transição whip com motion blur)
- 31 PA fogueira com dois, um reage surpreso ao fundo
- 32 PM aura, fragmentos de luz entrando no corpo (partículas convergindo) diante do prédio
- 33 INS SC olho verde enorme com reflexo de cena dentro da pupila (reflexo narrativo)
- 34 PA grupo de "supers" com poderes nas mãos (fogo), figurante gigante ao fundo
- 35 PM cientista ajoelhada com lanterna e prancheta (personagem novo apresentado em 1 plano de 0,9)
- 36 G de cima, cidade inteira com efeitos (fogo, fumaça, ondas) 1,23 parada
- 37-40 PM 4 cortes de 0,2–0,33 no MESMO enquadramento com pequenos saltos (jump cuts) mão abrindo palma para cima "ele sabe tudo"
- 41-43 continuação dos jump cuts (0,2–0,33), mesma pose, palma para cima
- 44 PM tilt cima revelando corpo, pan
- 45 tilt para os pés (detalhe pés na grama que nasce) 0,33
- 46-47 INS chão: cogumelo verde nascendo no asfalto com raios (efeito de crescimento), DOF perna desfocada em primeiro plano
- 48 PM chicote+tilt +116% (zoom forte) diante do prédio, boca abre surpresa
- 49 G rua: noite vira dia (troca de luz no mesmo plano), pull-out
- 50 G OTS (cabeça de costas em primeiro plano) olhando o prédio, push +14%
- 51 INS céu rachando (fendas mostrando outros mundos) pull-out 2,30
- 52 G arena com multidão, personagem flutuando com luz
- 53 G campo de terra com multidão ao fundo, figura pequena (estabelecimento) pan+push +23%
- 54 PM balconista atrás do balcão (painel de preços), push +22%: apresentação de personagem novo em 1 plano
- 55 C painel holográfico "sistema" escrevendo letra a letra sobre a cabeça, push +37%
- 56 tela dividida em faixas verticais (3 mundos ao mesmo tempo)
- 57 C olhos brilhando push +14%
- 58 PM desfocado com texto (assinatura do criador) — NÃO copiar
- 59 PM crash +60%: braço estendido para a câmera, depois riso aberto (olhos fechados em arco)
- 60 G sala de aula vista de trás dos alunos (cabeças em primeiro plano) crash +81%
- 61 G->INS quarto: tilt baixo + crash +160% de deitado na cama até cartaz na parede
- 62 G sentado meditando em pernas cruzadas, cogumelos luminosos, push +20%
- 63 C de baixo (contra-plongée) push +12%
- 64 G andando de perfil diante de mural de cartazes, pan acompanha
- 65 G de costas no fim da rua, mundo virando esboço a lápis (linhas de construção) — efeito de "beira do mundo"
- 66-67 C/PM acena com a mão erguida, sorri (olhos brilhando), push +22%
- 68 meta: moldura de celular, tilt+pull-out -35%, personagem saindo da tela
- 69 pull-out -58%: o mundo vira uma folha/placa de vidro (camadas)
- 70-71 película de filme/fotogramas (quadros lado a lado), chicote +44%
- 72 PA andando de perfil 0,73 parada
- 73 meta celular com comentários, crash +45%
- 74 grade de miniaturas, pull-out -77% (metalinguagem)
- 75 C flashback em outro estilo 2D chapado (cor sólida), mão queimada fumegando
- 76 G sentado de perfil no banco (estilo 2D) "esperando a parte dois"
- 77 G pan+tilt +438% (mergulho de escala até personagem pequeno sobre mesa)
- 78-79 INS gaveta com fotos, partículas de poeira
- 80 C mão na testa ("BAH!"), olhos brilhando, cara frustrada 0,37
- 81 G parada 2,67: personagens aparecem em volta (silhuetas luminosas viram pessoas) — revelação por aparição
- 82 G foto de grupo diante do prédio (multidão sentada e em pé) parada 4,70 (plano longo de respiro)
- 83-84 PM/C rostos sorrindo em grupo (3-4 por quadro), push +6-7%, rubor
- 85 G de cima do grupo, pull-out
- 86 C fecha os olhos (brilho), push
- 87 PA grupo, brilho se espalha de um para todos
- 88 G grupo de novo (retorno ao plano 82)
- 89 G mundo vira desenho a lápis (esboço) tilt+pull -54% até cidade em blocos
- 90 G mundo encolhe em ponto de luz no escuro (pull-out até um ponto)
- 91 branco, ponto de luz some (crash +398%)
- 92 personagem redesenhado: esboço a traço -> cor (efeito "se desenhando")
- 93 PA->C tilt+crash +51%, mão no peito "quem conta sou eu", sorriso final
- 94 luz verde estoura na tela (transição clarão)
- 95 G castelo/torre nas nuvens, pan+tilt +119% (gancho final, 4,8 s, plano longo)

## 6. Decupagem da v23, plano a plano (visto nas folhas)

- 01 PM come (comida na mão), chicote com borrão de movimento até personagem transformando (corpo mudando) 3,83
- 02 G criatura rugindo, pan+pull -30%, poeira
- 03 tilt+crash enorme: mergulho para dentro do corpo (estômago, osso com barra "osso" HUD) — insert anatômico com barra de progresso
- 04 G personagem arremessado pela tela e caindo no chão (pan acompanha) — LEGENDA NO ALTO (ação embaixo)
- 05 G criatura de frente andando na rua, depois montada por 3 personagens
- 06 PA chicote com rastro: personagem correndo muito rápido (borrão de velocidade) diante da criatura — legenda no alto
- 07 C personagem com mão no peito, criatura desfocada atrás (DOF) — legenda no alto (rosto ocupa o meio)
- 08-10 G rua; personagem super veloz retirando gente (rastro); pull-out forte + desfoque de transição
- 11 G dois reagem assustados (abraçados) após desfoque
- 12 PM pulo/voadora com borrão de movimento e linhas de velocidade
- 13 PA "70 kg" rótulo flutuando, soco no focinho da criatura (rótulos de peso, comparação)
- 14 G de longe: personagem ricocheteia na criatura (mosca em para-brisa), parada
- 15 C sorriso convencido, criatura desfocada atrás, figurantes desfocados no topo
- 16 PA três sentados nas costas da criatura, um some com rastro
- 17 PA personagem idoso de óculos/lanterna, surpresa, mão para o alto
- 18 C personagem puxa o ar: linhas convergindo para a boca + bolha de ar em volta (efeito de inspirar) — legenda no alto
- 19 PA chute voador com borrão, empurra outro
- 20 G de cima das costas da criatura: personagem lança raios de luz das mãos, rastros
- 21 PA personagem de frente boca aberta, mãos para cima, criatura atrás (contraste de escala) — legenda no alto
- 22 C focinho da criatura em perfil fungando (partículas de cheiro) push +17%
- 23 G rastro de cheiro como linha brilhante com rótulo "faro" (rótulo curto de sentido)
- 24 G criatura de baixo com personagem pequeno na frente — legenda no alto
- 25-26 PA OTS (personagem de costas em primeiro plano olhando pela janela) ação ao fundo (carro, alguém arremessado)
- 27 G personagem de borracha estica braço da janela até o chão (elasticidade!) tilt+crash +46% 3,0 s
- 28 G pé gigante pisa no carro (marcas amarelas = amassado), giro 2,8 s
- 29 PA desce de chinelo, mão na testa, surpresa (andar de frente, 3 quadros)
- 30 G criatura atrás, personagem pequeno, pull-out
- 31 PA corpo vira pedra/metal onde é atingido (textura se espalhando), olhos fecham "> <"
- 32 PA continuação (rosto coberto de rocha) pan+tilt +238%
- 33-34 PA defende golpes da cauda: postura de luta, braço bloqueia (curto 0,23–0,73)
- 35 G OTS de costas em primeiro plano, criatura encolhendo
- 36 C bravo, figurantes desfocados ao fundo
- 37-38 tilt+crash +450% mergulho para dentro da criatura (lupa circular, estômago, barra "osso" = HUD)
- 39 G mandou o personagem para a rua, plano longo 3,5 com pan+tilt
- 40 G de costas (personagem velho) encosta no poste e metal vira areia (efeito material)
- 41 G de trás de um grupo: estilingue humano, anel de mira circular, pull-out
- 42 G personagem voando horizontal como bala (borrão de fundo, rastro), pan+pull
- 43 C boca da criatura pega personagem no ar, pan+giro
- 44 C crash +177%: lupa circular com rótulo "35 mil N" (número de força) e silhueta de elefante (comparação)
- 45 C close da criatura mordendo, olho grande expressivo (sobrancelha), push
- 46 C personagem some (fumaça/teleporte), nuvens de pó
- 47 PA sentado no sofá DE PERFIL, surpresa, bate palmas — aparece com nuvem de pó (teleporte chegou)
- 48 G criatura correndo, OTS dos dois de costas desfocados em primeiro plano
- 49 G 0,23: SILHUETA em contraluz com raios (quadro de impacto preto e branco, 2 quadros) — quadro de impacto estilizado
- 50 G parede explode, blocos voando, poeira, luz vermelha atrás
- 51 G criatura no laboratório, push
- 52 SC olho da criatura com sobrancelha (expressão certeza) 1,40
- 53 G chicote+tilt +99%: estabelecimento de cofre/geladeira "SEÇÃO 11" (placa com texto curto)
- 54 G criatura arromba
- 55 INS onze tubos com o olho refletido no vidro (reflexo)
- 56-57 INS estômago, barra "osso" esvazia; chicote+pull -72% sai da lupa (transição por lupa)
- 58 G criatura encolhe para humano (pele/escamas voando como folhas), pan+tilt -54%
- 59 PM personagem humano rasgado, triste, mãos para cima
- 60 G parede quebrada, dois de pé, cabeça desfocada em primeiro plano (OTS)
- 61 PM pega tubo no cofre (display "5,0°" atrás) push +6%
- 62 C sente algo, mão na nuca, olhos arregalados (surpresa) push +8%
- 63 INS SC pescoço com bichinho verde luminoso entrando (macro de pele) push +8%
- 64 C deitado na cadeia, brilho verde na garganta, raios (contra-plongée de cima)
- 65 PM mão no pescoço, outra para cima, surpresa, brilho no pescoço; figurante desfocado ao lado
- 66 PM mesma reação em outro personagem (repetição do motivo), figurantes ao fundo
- 67-69 G figura mascarada na calçada, OTS por cima dos ombros de dois em primeiro plano, máscara acende
- 70-72 G mascarado aparece/desaparece entre planos (jump cuts curtos 0,27–0,33) + chicote +162%
- 73 PM mascarado levanta mão: rachaduras verdes na máscara e mão brilhando (energia subindo)
- 74 PM braço do outro estica sozinho (elasticidade involuntária), surpresa
- 75 PM OTS do mascarado (costas) estendendo a mão para o grupo ao fundo
- 76-80 C máscara: 5 jump cuts de 0,2–0,3 parados, rachaduras crescendo a cada corte (escalada visual em cortes)
- 81 C máscara rachada, push +5%, gancho "na parte oito" (2,07 s)

## 7. v24

Tabela completa em `v24/DECUPAGEM_REVERSA.md`.
