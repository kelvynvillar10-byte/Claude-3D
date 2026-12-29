# Minissérie "E se Matheus pudesse ver o futuro de qualquer pessoa?", EPISÓDIO 3: planejamento

**Situação:** PROPOSTA para aprovação do diretor. Nada foi renderizado (regra do diretor: apresentar o planejamento antes de renderizar).

## Base
- **Narração:** a do diretor (ElevenLabs, enviada em 12/12/2026), com o texto exato do roteiro (`../narracao_texto.txt`). Tratada no padrão expressivo em `narracao/edicoes/ms_futuro_ep03_narracao/`.
  - 132,80 s; −19,0 LUFS; −1,8 dBTP; **QA 14/14**.
  - Expressividade preservada: a maior mudança foi de −0,5 dB. As frases mais fortes são "Era ele mesmo!" (+6,0 dB), "Como ele próprio poderia aparecer…" (+3,1 dB) e "Continua no episódio 4…" (+3,0 dB).
  - Nenhuma frase foi cortada, resumida ou trocada. O Whisper ouviu "com **um** rosto cansado" onde o roteiro diz "com **o** rosto" (58,8 s). É só a transcrição; o áudio não foi mexido. Não ouvi o áudio para confirmar.
- **Duração do vídeo:** cerca de **134,8 s** (132,8 s de fala e 2 s de respiro no cartão final). Passa dos 120 s do formato principal porque a narração tem 132,8 s, e a regra é não cortar o roteiro (o EP2 tem 126,2 s).
- **Padrão aplicado** (tudo aprovado):
  - elenco v2.1 com atuação natural, rosto v24 de olho chamativo, acabamento HD (manga de 70 %, camiseta comprida, tênis de cada um), lente cinematográfica e mãos naturais (`MN.vivo` no `ator()`);
  - montagem da decupagem reversa: rajadas curtas, planos de respiro, por cima do ombro, lupa e transições com motivo;
  - marca d'água "MODO CURIOSO" e camisetas "Modo Curioso".
- **Regras do diretor que valem aqui:**
  - mãos e braços anatômicos, sem cruzar (`ik_estavel`, braço por FORMA);
  - quem anda: a vista segue o passo na tela; caminhada que precisa ser lida, de perfil;
  - segurar outro personagem com `_ponto_de` + `_segura` + `_suaviza_bracos` (lição da contenção do EP2 v2);
  - nada robótico: olhar antes de mover, peso trocando de pé, figurantes com tempos desencontrados;
  - sentado só de perfil, mão nunca atravessa o apoio;
  - ninguém fora do quadro sem querer (`ator_no_quadro` no pré-QA).
- **Ritmo previsto:** 65 planos de narração (cerca de 70 cortes, contando as lupas e os clarões), mediana de cerca de 1,9 s, 2 rajadas e 6 planos de respiro. É um episódio mais de diálogo e mistério que o EP2, então ele respira mais.

## Elenco
**Matheus e Rafael são os mesmos dos EPs 1 e 2**, sem nenhuma mudança de visual.

| Personagem | Visual | Folha |
|---|---|---|
| **Matheus do futuro** (NOVO, PROPOSTA; ~55 anos, 1,68 m, um pouco curvado) | **O mesmo rosto, o mesmo topete e a mesma roupa do Matheus**, para o público reconhecer na hora: o topete grisalho, a barba grisalha rala, rugas na testa e nos olhos e olheira; pele um pouco mais apagada; a **mesma camiseta vinho "Modo Curioso", desbotada**; jeans e tênis gastos; o **relógio rachado e apagado** (nunca acende) e a pulseira de cordão desbotada. Expressões novas: "perdeu tudo", "exausto" e "fala" (boca mexendo, olheira). | `elenco_matheus_futuro_vistas.jpg`, `elenco_ep03_rostos.jpg`, `elenco_ep03_relogios.jpg` |
| **Rafael** | Igual ao EP2. Expressão nova **"sorriso estranho"**: meio sorriso torto, pálpebras baixas e uma sobrancelha erguida, sem olho branco e sem brilho nos olhos. | `elenco_ep03_rostos.jpg` |
| Figurantes do centro | Os do EP2 (cabelo, barba e óculos variados), só ao fundo da manhã no centro. | — |

O Matheus do futuro está em `personagens/elenco_v2/elenco_ms_futuro.py` (chave `matheus_velho`), fora do rig, como os outros.

## A visão "diferente" (o que separa esta visão das outras)
1. **Entrada:** o toque abre o anel de sempre, só que **branco** em vez de ciano, e o relógio acende branco. O público percebe que algo mudou antes da narração dizer.
2. **"A visão começou normalmente":** a visão azul do EP2, na moldura oval, com fogo laranja (cor seletiva), gente correndo, fumaça e distorções.
3. **"Tudo ficou em silêncio":** o tempo congela: cinzas, chamas e gente param no ar, e **o som corta** (só a voz continua).
4. **"A fumaça desapareceu":** a fumaça recua e se desfaz, como um vídeo ao contrário.
5. **"Os prédios voltaram ao normal":** fusão do centro destruído para o **centro inteiro e vazio, com a mesma câmera** (placa nova). Os cacos voam de volta para as janelas.
6. **A rua vazia:** a cor da visão muda do azul para um **branco-pálido parado**: céu leitoso, sem sol, sem ninguém, sem vento. A moldura oval fica branca e para de pulsar. É o lugar do encontro com o Matheus do futuro.
7. **Saída:** o rosto do Matheus do futuro e a rua racham como vidro e se desfazem no branco; clarão e volta para a manhã no centro.
8. **Tela rasgando como vidro** (transição especial): uma só, no "Era ele mesmo!" (plano 28).

## Cenários
- **Reaproveitados:**
  - QUA_cama (quarto à noite), na abertura;
  - centro de manhã (`CEN_*`: calçada, faixa, geral, ponto, médio, por cima do ombro, close) no encontro com o Rafael;
  - o centro destruído (`DES_rua`, `DES_alto`, `DES_meio`) no começo da visão;
  - os dominós e o mapa de luzes do EP2, nos inserts.
- **Novo conjunto VAZ:** o **mesmo centro do bairro, inteiro e vazio**, na luz branca e parada da visão (céu leitoso, névoa leve, sem carros e sem gente; papéis no chão).

| Placa | Para quê |
|---|---|
| VAZ_rua | A mesma câmera do DES_rua, para a fusão "os prédios voltaram ao normal". |
| VAZ_lado | De lado, no meio da rua: o Matheus do futuro caminhando de perfil. |
| VAZ_ots | Por cima do ombro do Matheus jovem, com o velho a alguns metros. |
| VAZ_medio | Os dois de perfil, frente a frente (a aproximação e a mão no ombro). |

## Planejamento plano a plano
Os tempos são os da narração final. "Fala" é o trecho dito durante o plano.

### Sequência 1: a visão não sai da cabeça (0,00–12,24 s · 12,2 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 01 | 0,00–1,67 | 1,7 | "Matheus não conseguia…" | Quarto à noite, luz do abajur: Matheus sentado **de perfil** na beira da cama, acordado, a mão apoiada em cima do colchão. | Push-in lento. |
| 02 | 1,67–3,64 | 2,0 | "…tirar aquela visão da cabeça." | Close: olhos abertos no escuro; um reflexo azul da visão passa pelo olho. | Aproximação de ênfase (×3,6). |
| 03 | 3,64–5,47 | 1,8 | "Como ele próprio poderia aparecer…" | Lupa oval azul: a silhueta do EP2 vira o rosto e é o próprio Matheus (o mesmo enquadramento do EP2). | Lupa abre e fecha. |
| 04 | 5,47–7,72 | 2,3 | "…no meio de uma cidade destruída?" | O centro destruído de cima dos telhados (azul, fogo laranja). | Pull-out. |
| 05 | 7,72–9,65 | 1,9 | "E por que seu melhor amigo, Rafael," | Insert do celular na mão (polegar na frente da tela): uma foto dos dois sorrindo, desenho nosso, sem escrita. | Push-in. |
| 06 | 9,65–12,24 | 2,6 | "…estava envolvido naquela tragédia?" | A foto dá uma falha ciano e, por um instante, o Rafael da foto vira o Rafael da visão, sujo de poeira. | Push-in lento (respiro). |

### Sequência 2: a procura (12,24–21,47 s · 9,2 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 07 | 12,24–14,27 | 2,0 | "Desesperado por respostas," | Manhã no centro: Matheus anda rápido **de perfil** pela calçada, olhando em volta. | Travelling lateral. |
| 08 | 14,27–15,25 | 1,0 | "…Matheus decidiu procurar…" | **Rajada 1:** na faixa de pedestres, ele olha para um lado e para o outro. | Corte seco. |
| 09 | 15,25–16,26 | 1,0 | "…Rafael." | **Rajada 2:** de cima, ele pequeno na calçada cheia; o Rafael longe, no ponto de ônibus. | Corte seco e push-in. |
| 10 | 16,26–17,71 | 1,5 | "Quando encontrou o amigo," | No ponto de ônibus: Rafael mexe no celular, ergue a cabeça, sorri e acena. | Push-in. |
| 11 | 17,71–19,16 | 1,5 | "…tentou agir normalmente," | Os dois de perfil: Matheus desacelera, ajeita a camiseta, força um sorriso e acena (sem tocar). | Plano médio. |
| 12 | 19,16–21,47 | 2,3 | "…mas estava morrendo de curiosidade." | Close do Matheus ("curioso"): sorriso amarelo; o olhar desce para o braço do Rafael e volta; o pé bate no chão. | Push-in. |

### Sequência 3: a pergunta (21,47–30,41 s · 8,9 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 13 | 21,47–22,84 | 1,4 | "Então perguntou:" | Por cima do ombro do Rafael: Matheus respira fundo. | Push-in sobre o ombro. |
| 14 | 22,84–26,05 | 3,2 | "Rafael, tu está escondendo alguma coisa de mim?" | Close do Matheus falando (boca mexendo), sobrancelha erguida, cabeça inclinada. | Push-in lento. |
| 15 | 26,05–28,46 | 2,4 | "Rafael ficou confuso e respondeu:" | Close do Rafael ("curioso"): inclina a cabeça, ri sem graça e coça a nuca (mão do próprio lado). | Plano fixo com push-in curto. |
| 16 | 28,46–30,41 | 2,0 | "Do que tu está falando, cara?" | Por cima do ombro do Matheus: Rafael fala com as mãos abertas. | Push-in sobre o ombro. |

### Sequência 4: o toque diferente (30,41–41,14 s · 10,7 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 17 | 30,41–33,28 | 2,9 | "Matheus resolveu tocar novamente no braço dele." | Os dois de perfil: Matheus põe a mão no antebraço do Rafael, como quem diz "relaxa" (pega correta). | Plano médio e push-in. |
| 18 | 33,28–35,18 | 1,9 | "Mas dessa vez aconteceu algo…" | Insert do toque em câmera lenta: o anel abre **branco**, não ciano; o relógio acende branco. | Push-in lento. |
| 19 | 35,18–37,32 | 2,1 | "…completamente diferente." | Super close do olho (susto); onda de distorção branca. | **Mergulho na pupila.** |
| 20 | 37,32–39,41 | 2,1 | "A visão começou normalmente," | A visão azul de sempre na moldura oval: a rua destruída, fumaça, fogo laranja, gente correndo. | Câmera flutuando. |
| 21 | 39,41–41,14 | 1,7 | "…mostrando a cidade destruída." | De cima dos telhados: o centro em ruínas; ondas de distorção. | Pull-out. |

### Sequência 5: o silêncio (41,14–53,50 s · 12,4 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 22 | 41,14–42,71 | 1,6 | "Só que, de repente," | Dentro da fumaça: tudo **congela** (cinzas, chamas e pessoas paradas no ar) e o som corta. | A câmera para de flutuar. |
| 23 | 42,71–44,26 | 1,6 | "…tudo ficou em silêncio." | Close do Matheus jovem, dentro da visão, olhando em volta devagar (olhar antes de mover); partículas paradas. | Push-in lento. |
| 24 | 44,26–46,02 | 1,8 | "A fumaça desapareceu." | Na rua: a fumaça recua e se desfaz, como um vídeo ao contrário; o céu clareia. | Tilt para cima. |
| 25 | 46,02–48,22 | 2,2 | "Os prédios voltaram ao normal." | **Fusão do destruído para o inteiro, na mesma câmera:** as fachadas se recompõem e os cacos voltam para as janelas. A cor muda do azul para o branco-pálido parado; a moldura fica branca. | Fusão. |
| 26 | 48,22–51,42 | 3,2 | "E uma pessoa apareceu caminhando no meio da rua." | A rua vazia: alguém caminha devagar **de perfil** pelo meio da rua. O rosto fica na sombra; só o corpo, a camiseta vinho desbotada e os passos. | Travelling lateral (respiro). |
| 27 | 51,42–53,50 | 2,1 | "Matheus ficou paralisado." | O jovem de frente, imóvel, olhos arregalados (susto); a figura ao fundo, desfocada, chegando. | Push-in. |

### Sequência 6: "Era ele mesmo!" (53,50–62,80 s · 9,3 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 28 | 53,50–54,97 | 1,5 | "Era ele mesmo!" | A figura ergue o rosto para a luz: o **Matheus do futuro**. | Crash-zoom forte e **tela rasgando como vidro** (especial). |
| 29 | 54,97–56,67 | 1,7 | "Mas não era o Matheus de agora." | Tela dividida por uma linha de vidro: o rosto do jovem de um lado, o do velho do outro, frente a frente. | Push-in nos dois lados. |
| 30 | 56,67–58,76 | 2,1 | "Era uma versão muito mais velha," | Tilt descendo pelo velho: cabelo grisalho, rugas, barba e, no pulso, o relógio rachado e apagado. | Tilt lento. |
| 31 | 58,76–60,16 | 1,4 | "…com o rosto cansado…" | Close do velho ("exausto"): olheira e olhar pesado. | Push-in. |
| 32 | 60,16–62,80 | 2,6 | "…e uma expressão de quem tinha perdido tudo." | Mais perto ("perdeu tudo"); os olhos marejados, sem a lágrima cair. | Aproximação de emoção (×4,6, respiro). |

### Sequência 7: a conversa (62,80–95,78 s · 33,0 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 33 | 62,80–65,13 | 2,3 | "O homem olhou diretamente para ele" | O velho ergue os olhos direto para a câmera (ponto de vista do jovem). | Push-in lento. |
| 34 | 65,13–66,11 | 1,0 | "…e disse:" | Por cima do ombro do jovem: o velho a alguns metros, na rua vazia. | Corte. |
| 35 | 66,11–68,53 | 2,4 | "Finalmente tu conseguiu me encontrar..." | Close do velho falando (boca mexendo); no fim, um meio sorriso triste. | Push-in. |
| 36 | 68,53–69,85 | 1,3 | "Matheus tentou falar," | Close do jovem: a boca abre e não sai som. | Plano fixo. |
| 37 | 69,85–71,72 | 1,9 | "…mas não conseguia se mexer." | Plano médio do jovem: os braços tentam subir e travam; um contorno branco treme em volta dele e o prende; os pés não saem do chão. | Push-in curto. |
| 38 | 71,72–74,05 | 2,3 | "Então seu eu do futuro continuou:" | Os dois de perfil, frente a frente: o velho dá dois passos lentos. | Plano médio. |
| 39 | 74,05–75,67 | 1,6 | "Escuta com atenção." | Close do velho, o indicador erguido (mão do próprio lado, sem tapar o rosto). | Push-in curto. |
| 40 | 75,67–78,40 | 2,7 | "Tu precisa parar de tentar mudar o futuro." | Lupa com os toques do EP2 (a senhora, o rapaz) em flashes ciano, que se apagam um a um; volta ao velho. | Lupa abre e fecha. |
| 41 | 78,40–80,45 | 2,1 | "Cada vez que usa esse poder," | Insert: o relógio do jovem acende ciano; atrás dele, uma rachadura de vidro corre pelo ar. | Push-in. |
| 42 | 80,45–82,03 | 1,6 | "…fica mais perto de provocar…" | Insert dos dominós (EP2): a fileira ciano empurra a vermelha, que corre até uma peça com a silhueta da cidade. | Travelling rente. |
| 43 | 82,03–84,15 | 2,1 | "…a tragédia que tanto quer evitar." | Super close dos olhos do velho com o reflexo da explosão. | Push-in lento. |
| 44 | 84,15–86,04 | 1,9 | "Matheus perguntou desesperado:" | O contorno estoura e o jovem consegue se mexer: dá um passo à frente, as mãos abertas. | Chicote curto. |
| 45 | 86,04–88,26 | 2,2 | "Mas como eu posso impedir isso?" | Close do jovem ("desespero"), boca mexendo, lágrima (rosto v24). | Aproximação de emoção (×4). |
| 46 | 88,26–90,78 | 2,5 | "O homem se aproximou e respondeu:" | De perfil: o velho anda até ele e põe a mão no ombro dele (pega certa). | Plano médio. |
| 47 | 90,78–92,81 | 2,0 | "Existe apenas uma maneira..." | Close do velho, voz baixa, olhar firme. | Push-in. |
| 48 | 92,81–95,78 | 3,0 | "…tu precisa descobrir quem te deu esse poder." | Insert das mãos: a mão do jovem (a que toca) com um brilho ciano fraco; a mão do velho por cima. O relógio aceso e o relógio rachado ficam lado a lado. **Ninguém é mostrado como "quem deu".** | Push-in lento (respiro). |

### Sequência 8: a volta (95,78–105,28 s · 9,5 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 49 | 95,78–97,31 | 1,5 | "Antes que pudesse explicar," | O velho abre a boca para continuar e o rosto dele começa a se desfazer em cacos. | Push-in. |
| 50 | 97,31–99,49 | 2,2 | "…a visão começou a desaparecer." | A rua vazia racha como vidro e se desfaz no branco; o jovem estica a mão. | Pull-out. |
| 51 | 99,49–101,84 | 2,4 | "Matheus voltou à realidade" | Clarão de saída. De volta ao centro, de manhã: Matheus solta o braço do Rafael (puxão) e recua um passo, de perfil. | Chicote curto. |
| 52 | 101,84–102,90 | 1,1 | "…completamente assustado." | Close: ofegante, suor (susto). | Plano fixo com tremida leve. |
| 53 | 102,90–106,02 | 3,1 | "Mas havia um detalhe que ele não tinha percebido..." | Respiro: Matheus olha a própria mão tremendo; Rafael desfocado ao fundo. A trilha para. | Arco lento. |

### Sequência 9: o sorriso estranho (106,02–114,72 s · 8,7 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 54 | 106,02–107,78 | 1,8 | "Rafael estava olhando para ele" | O foco passa do Matheus para o Rafael ao fundo, que olha fixo. | Troca de foco. |
| 55 | 107,78–109,17 | 1,4 | "…com um sorriso estranho." | Close do Rafael ("sorriso estranho"); uma nuvem passa e metade do rosto escurece. | Push-in lento. |
| 56 | 109,17–110,54 | 1,4 | "E então disse:" | Matheus vira devagar para ele (olhar antes de mover). | Plano fixo. |
| 57 | 110,54–112,83 | 2,3 | "Tu finalmente encontrou ele, né?" | Close do Rafael falando com o mesmo sorriso, cabeça um pouco inclinada. | Push-in. |
| 58 | 112,83–114,72 | 1,9 | "Matheus ficou sem entender." | Close do Matheus ("curioso" passando a "preocupação"); recua o rosto. | Pull-out curto. |

### Sequência 10: as perguntas e o gancho (114,72–134,8 s · 20,1 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 59 | 114,72–117,14 | 2,4 | "Como Rafael sabia daquela visão?" | Lupa oval: o rosto do Matheus do futuro por cima do rosto do Rafael. | Lupa abre e fecha. |
| 60 | 117,14–120,57 | 3,4 | "E como poderia conhecer alguém que só existia no futuro?" | Insert em fundo escuro: os dois relógios flutuando em cacos de vidro, o de agora aceso e o do futuro rachado. | Pull-out lento. |
| 61 | 120,57–122,52 | 2,0 | "Naquele momento, Matheus percebeu" | Close do Matheus: a ficha cai ("preocupação"). | Push-in. |
| 62 | 122,52–124,00 | 1,5 | "…que seu melhor amigo escondia" | Rafael vira as costas e vai embora de perfil, olhando de canto por cima do ombro. | Travelling curto. |
| 63 | 124,00–126,71 | 2,7 | "…um segredo muito maior do que imaginava." | Plano aberto: Matheus parado na calçada; a sombra do Rafael na parede, muito maior do que ele. | Pull-out (respiro). |
| 64 | 126,71–130,55 | 3,8 | "Mas será que Rafael também sabia de onde vinha aquele poder?" | Super close do relógio do Matheus piscando; no vidro, o reflexo do Rafael sorrindo. | Push-in lento. |
| 65 | 130,55–134,80 | 4,3 | "Continua no episódio 4..." | O relógio pisca entre ciano e branco. Cartão "CONTINUA NO EPISÓDIO 4" e "MODO CURIOSO". | Push-in lento e escurecer. |

**Rajadas e respiros:**
- **Rajadas:** a procura (08–09). O toque e o mergulho (18–19) e o "Era ele mesmo!" (27–28) funcionam como rajadas curtas.
- **Respiros:** 06, 26, 32, 48, 53 e 63.

### Resumo das durações
| Sequência | Tempo | Duração |
|---|---|---|
| 1. A visão não sai da cabeça | 0,0–12,2 | 12,2 s |
| 2. A procura | 12,2–21,5 | 9,2 s |
| 3. A pergunta | 21,5–30,4 | 8,9 s |
| 4. O toque diferente | 30,4–41,1 | 10,7 s |
| 5. O silêncio | 41,1–53,5 | 12,4 s |
| 6. "Era ele mesmo!" | 53,5–62,8 | 9,3 s |
| 7. A conversa | 62,8–95,8 | 33,0 s |
| 8. A volta | 95,8–105,3 | 9,5 s |
| 9. O sorriso estranho | 106,0–114,7 | 8,7 s |
| 10. As perguntas e o gancho | 114,7–134,8 | 20,1 s |
| **Total** | | **134,8 s (65 planos)** |

## Planos de susto (olho arregalado permitido só nestes)
19, 27, 28, 37, 52. O Matheus do futuro nunca arregala o olho. Fora desses planos, o QA `olho_branco_so_susto` reprova.

## Som
- **Trilha procedural de suspense**, a mesma família dos EPs 1 e 2:
  - pulso grave na abertura e na visão azul;
  - **silêncio total** do "tudo ficou em silêncio" (41,1 s) até o "Era ele mesmo!": só a voz e um tom agudo muito baixo;
  - um tema triste e lento (piano procedural) na conversa com o Matheus do futuro;
  - a trilha para no plano 53 e volta só com uma nota grave e estranha no sorriso do Rafael.
- **Efeitos baixos**, por baixo da voz:
  - burburinho da manhã no centro e ônibus;
  - "tilintar" de vidro no toque (mais agudo e frio, porque o anel é branco);
  - o fogo e os gritos da visão azul, cortados de uma vez no congelamento;
  - vidro se recompondo (ao contrário) na volta dos prédios;
  - passos ecoando na rua vazia;
  - rachadura de vidro na saída da visão;
  - batimento cardíaco no "paralisado".
- A trilha fica no mínimo 10 dB abaixo da voz. Master em torno de −15,5 LUFS, sem limitador, com a expressividade medida.

## Continuidade e mistério (nada é resolvido)
- **Quem deu o poder:** não aparece ninguém, nem silhueta. Só as mãos e os dois relógios.
- **O Rafael:** o sorriso estranho e a fala, nada além. Nenhum brilho nos olhos, nenhum efeito de poder nele (decisão 2).
- **O Matheus do futuro:** não explica nada além do que a narração diz; some antes de terminar. Não aparece de onde ele vem nem o que aconteceu com ele.
- **A explosão e o objeto do EP2:** não voltam a ser explicados.
- **O relógio rachado:** fica como pista visual, sem explicação.

## Decisões para o diretor
1. **Matheus do futuro** (PROPOSTA, folhas `elenco_matheus_futuro_vistas.jpg` e `elenco_ep03_rostos.jpg`): o mesmo rosto e a mesma roupa, só mais velho (~55 anos): grisalho, barba rala, rugas, olheira, camiseta vinho desbotada, relógio rachado e apagado. Aprova? Prefere outra idade ou outra roupa (por exemplo, um casaco escuro por cima)?
2. **O "sorriso estranho" do Rafael:** proponho só a expressão e a luz (metade do rosto escurece), sem nenhum brilho nos olhos, para não revelar nada. Prefere um reflexo ciano de um instante nos olhos dele, como pista?
3. **A visão diferente:** o anel e o relógio acendem **branco** em vez de ciano, e a rua vazia fica num branco-pálido parado. Aprova essa linguagem?
4. **"Quem te deu esse poder":** proponho não mostrar ninguém, só o insert das mãos com os dois relógios lado a lado.
5. **Onde o Matheus encontra o Rafael:** no ponto de ônibus do centro, de manhã (cenário dos EPs 1 e 2). O roteiro não diz.
6. **Abertura no quarto à noite** (ele sem dormir), porque o roteiro começa com "não conseguia tirar a visão da cabeça". O roteiro não diz onde.
7. **Duração:** cerca de 134,8 s, porque a narração tem 132,8 s. Nada do roteiro é cortado.
