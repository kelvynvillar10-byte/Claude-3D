# Minissérie "E se Matheus pudesse ver o futuro de qualquer pessoa?", EPISÓDIO 2: planejamento

**Situação:** PROPOSTA para aprovação do diretor. Nada foi renderizado (pedido: "antes de renderizar, apresente o planejamento").

## Base
- **Narração:** a do diretor (ElevenLabs), com o texto exato do roteiro (`../narracao_texto.txt`). Tratada no padrão expressivo, com emoção dirigida, em `narracao/edicoes/ms_futuro_ep02_narracao/`.
  - 124,50 s; −19,0 LUFS; −1,8 dBTP.
  - Expressividade preservada: maior mudança −0,2 dB. As frases mais fortes são "Era ele mesmo!" (+6,1 dB) e "A confusão foi enorme!" (+3,7 dB).
  - QA 13/14. A única falha (`tom_preservado`, +2,3 %) é do medidor, não do áudio: o original passado só pelo filtro de graves dá os mesmos 137,0 Hz (explicado no relatório).
  - Nenhuma frase foi cortada, resumida ou trocada.
- **Duração do vídeo:** cerca de **126,5 s** (124,5 s de fala e 2 s de respiro no cartão final). Passa um pouco dos 120 s do formato principal porque a narração tem 124,5 s, e a regra é não cortar o roteiro.
- **Padrão aplicado** (tudo aprovado):
  - elenco v2.1 com atuação natural, rosto v24 de olho chamativo, acabamento HD (manga de 70 %, camiseta comprida, tênis de cada um) e lente cinematográfica;
  - **mãos naturais** (aprovadas ontem): unhas, pega correta, dedos vivos e `MN.vivo` no `ator()`, com o braço nunca parado (meta: braço parado ≤ 20 %, nenhuma parada > 0,7 s);
  - montagem da decupagem reversa: rajadas curtas, planos de respiro, por cima do ombro, lupa e transições com motivo;
  - marca d'água "MODO CURIOSO" e camisetas "Modo Curioso".
- **Regras do diretor para este episódio:**
  - a arma aponta para o alvo (QA `arma_aponta_alvo`);
  - quem vai ao chão cai de perfil;
  - a vista de quem anda segue o passo na tela (`vista_do_passo`);
  - nada robótico: figurantes com tempos desencontrados, olhar antes de mover, peso trocando de pé;
  - sentado só de perfil, e mão nunca atravessa o apoio.
- **Ritmo previsto:** 70 planos (cerca de 73 cortes), mediana de cerca de 1,6 s, 3 rajadas curtas e 6 planos de respiro (2,0 a 4,3 s).

## Elenco
O **Matheus é o mesmo do EP1**: o mesmo módulo e a mesma especificação, sem nenhuma mudança no visual, nas roupas, no rosto, no cabelo, nas proporções, no relógio nem na pulseira. O criminoso e o homem também voltam iguais. Os personagens novos estão em `personagens/elenco_v2/elenco_ms_futuro.py` (PROPOSTA). As folhas estão nesta pasta.

| Personagem | Visual | Folha |
|---|---|---|
| **Rafael** (novo; ~17 anos, 1,74 m, 6,2 cabeças), melhor amigo do Matheus | Pele negra, cabelo crespo alto preto, camiseta azul-petróleo "Modo Curioso", calça verde-oliva e tênis skate branco com a lupa. **Visual fixo** nas cenas reais e na visão; na visão, só poeira e fuligem por cima. | `elenco_rafael_vistas.jpg` |
| Matheus, o criminoso, o homem | Iguais ao EP1. | `elenco_ep02.jpg` |
| **Apressado** (novo figurante; ~30 anos) | Camisa azul-clara, calça grafite, sapato escuro e uma pasta na mão. É o homem do acidente. | `elenco_ep02.jpg` |
| **Namorada e namorado** (novos figurantes; ~25 e ~27 anos) | Ela: cabelo longo preto e camiseta coral. Ele: cabelo castanho e camiseta roxa. | `elenco_ep02.jpg` |
| Vigia do banco e passantes | Figurantes do mesmo modelo de corpo, com roupa, cabelo e pele variados. O vigia usa uniforme escuro liso, sem escrita. | — |

## Como a realidade e a visão se separam (pedido do diretor: "efeitos azuis, distorções e transições")
A linguagem é a mesma do EP1, para dar continuidade à série:
1. **Entrada:** o toque abre um anel ciano; o relógio acende e a luz sobe pelo braço; crash-zoom até o olho; **mergulho na pupila** com uma onda de distorção na imagem.
2. **Dentro da visão:**
   - moldura oval escura com borda ciano pulsando;
   - imagem **azul** (sombras azul-petróleo, altas luzes ciano, saturação baixa), aberração cromática nas bordas, grão forte e fragmentos de vidro flutuando;
   - ondas de distorção passando de tempos em tempos;
   - personagens a 0,7× da velocidade, câmera flutuando devagar;
   - na visão assustadora, tinta vermelha nas bordas.
3. **Na explosão, o fogo fica laranja de verdade dentro da imagem azul** (cor seletiva): o perigo salta da visão.
4. **Saída:** a imagem racha em estilhaços que voltam para o relógio, com um clarão branco e a câmera saindo do olho.
5. **A transição especial "tela rasgando como vidro"** fica limitada a 2 no episódio: na entrada da visão do Rafael (plano 49) e no "Era ele mesmo!" (plano 61).

## A explosão (pedido do diretor: "cinematográfica, com escala e sensação de perigo")
A explosão é montada em camadas sobre o cenário 3D, na ordem em que aparecem:
1. **Silêncio de 0,3 s** com a rua ainda inteira.
2. **Clarão branco.**
3. **Bola de fogo:** núcleo branco-amarelo e fogo laranja que sobe e rola por dentro de **fumaça escura em cogumelo, mais alta que os prédios** (é o que dá a escala).
4. **Onda de choque:** um anel de distorção atravessa a tela em direção à câmera. Os vidros das janelas estouram em sequência, do centro para fora, e voam destroços e cacos.
5. **Câmera:** tremida forte de 0,6 s, depois assenta.
6. **Luz:** a luz laranja acende o cenário e os personagens (tom de luz X1 em laranja) e pisca com o fogo.
7. **Depois:** cinzas caindo, poeira baixa, fogo nas janelas e uma fachada que desaba.

Para a sensação de perigo, há três escalas:
- de longe, por cima dos telhados;
- na rua, com as pessoas correndo na direção da câmera;
- de perto, com o Rafael perdido no meio.

Na tela não há ferido, sangue nem corpo.

## Cenários
- **Reaproveitados do EP1** (mesma luz e mesmos objetos, para a continuidade):
  - banco à noite (`BAN_*`) nas sequências 1 a 4;
  - centro de manhã e no fim da tarde (`CEN_*`, `TAR_*`) nas sequências 5 a 8.
- **Novos:**

| Conjunto | Placas | Luz |
|---|---|---|
| **BAN, ângulos novos** | BAN_crim_ots (por cima do ombro do criminoso, a pistola desfocada em primeiro plano) e BAN_calcada (a calçada com os passantes) | noite azul-roxa |
| **CEN, ângulos novos e uma fachada nova** | CEN_faixa (faixa de pedestres de perto) e CEN_escritorio (prédio comercial com porta de vidro e recepção, sem marca nem escrita) | manhã |
| **QUA, quarto do Matheus** (kit do quarto do EP09, redecorado com pôsteres genéricos e luz de abajur) | QUA_cama (de perfil, sentado na beira da cama) | noite |
| **DES, o MESMO centro do bairro destruído, só na visão** (padaria, ponto e banca reconhecíveis, quebrados) | DES_alto (de cima dos telhados), DES_rua (rua de frente, gente correndo), DES_meio (dentro da fumaça), DES_lado (ponto de vista do Matheus: a silhueta) | fogo laranja e céu marrom; tudo passa pela cor azul da visão |
| **Inserts em fundo escuro** | dominós ciano e vermelhos (o efeito dominó das consequências) e o "mapa de luzes" da cidade, com milhares de pontos ciano | azul-marinho com bokeh |

O conjunto DES reaproveita a cena do centro e acrescenta:
- fachadas rachadas e caídas;
- vidros quebrados;
- carros tombados;
- entulho e fumaça;
- fogo nas janelas.

## Planejamento plano a plano
Os tempos são os da narração final. "Fala" é o trecho dito durante o plano.

### Sequência 1: diante da arma, a lembrança (0,0–10,9 s · 10,9 s)
Continua do último plano do EP1 (a fachada do banco à noite).

| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 01 | 0,00–1,58 | 1,6 | "Matheus estava diante de…" | Por cima do ombro do criminoso: a pistola em primeiro plano, desfocada, **apontada para o Matheus** (cano na direção dele). Matheus em foco, com as mãos meio erguidas. | Push-in lento; o foco fica no Matheus. |
| 02 | 1,58–2,82 | 1,2 | "…um criminoso armado…" | Contraplano: o criminoso de boné e balaclava em contraluz do poste, com o braço estendido para o Matheus (fora do quadro). | Câmera baixa e push-in. |
| 03 | 2,82–4,34 | 1,5 | "…sem saber o que fazer." | Close do Matheus (susto): os olhos vão de um lado para o outro, as mãos abertas pedem calma e ele engole seco. | Push-in. |
| 04 | 4,34–6,12 | 1,8 | "Mas, naquele instante…" | Insert do relógio: o resto do brilho ciano pisca uma vez. | Push-in no mostrador. |
| 05 | 6,12–8,33 | 2,2 | "…lembrou da visão que tinha acabado de ter." | Super close do olho; a íris reflete o piso do banco. | **Mergulho na pupila.** |
| 06 | 8,33–10,95 | 2,6 | "Ele viu novamente o homem caído no chão." | Visão azul na moldura oval: **o mesmo enquadramento do plano 67 do EP1** (o homem caído, papéis espalhados, sem sangue e sem causa). Ondas de distorção. | Subida lenta (respiro). |

### Sequência 2: a decisão e o grito (10,95–21,4 s · 10,5 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 07 | 10,95–12,42 | 1,5 | "Só que dessa vez…" | A oval racha e fecha. Close: a expressão vai de medo para "determinado", com a troca escondida numa piscada. | Saída do olho (pull-out curto). |
| 08 | 12,42–14,55 | 2,1 | "…decidiu que não deixaria aquilo acontecer." | Insert da mão: os dedos fecham em sequência até o punho (mãos naturais). O relógio apaga. | Câmera baixa e push-in. |
| 09 | 14,55–16,34 | 1,8 | "Matheus gritou para todos se afastarem…" | O grito: boca aberta e o braço livre apontando para a calçada, mandando o pessoal se afastar (sem cruzar o corpo). | Crash-zoom e tremida curta. |
| 10 | 16,34–17,98 | 1,6 | "…e chamou a atenção…" | Plano aberto da fachada: os passantes viram a cabeça, cada um num tempo; o vigia na porta do banco olha. | Pull-out. |
| 11 | 17,98–19,59 | 1,6 | "…das pessoas que estavam próximas." | **Rajada de 3 rostos** virando (0,5 s cada): o vigia, uma senhora e um rapaz. | Cortes secos e câmera parada. |
| 12 | 19,59–21,40 | 1,8 | "A confusão foi enorme!" | Plano geral: gente correndo para longe, gente se abaixando, uma sacola caindo. O criminoso gira o tronco, distraído. | Chicote e tremida. |

### Sequência 3: o criminoso contido e o homem a salvo (21,4–28,1 s · 6,7 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 13 | 21,47–22,76 | 1,3 | "O criminoso acabou…" | De perfil: o vigia e um passante agarram o criminoso por trás e seguram o braço armado, que aponta para o chão (antecipação e puxão). | Plano médio e tremida. |
| 14 | 22,76–23,70 | 0,9 | "…sendo contido…" | Insert rente ao chão molhado: a pistola cai, desliza para longe e espirra água. | Câmera no chão. |
| 15 | 23,70–24,78 | 1,1 | "…e o homem que Matheus…" | O criminoso de bruços no chão, **de perfil**, seguro pelos dois. Ao fundo, através do vidro, o homem olha para fora, assustado. | O foco passa para o homem. |
| 16 | 24,78–26,16 | 1,4 | "…tinha visto na visão…" | Lupa oval de meio segundo com o homem caído da visão, por cima do homem em pé e vivo (contraste). | Lupa abre e fecha. |
| 17 | 26,16–28,05 | 1,9 | "…conseguiu escapar sem se machucar." | O homem sai do banco e corre de perfil para longe; para, põe a mão no peito e respira (alívio). | Travelling que acompanha. |

### Sequência 4: mudou o futuro (28,1–41,3 s · 13,2 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 18 | 28,14–29,96 | 1,8 | "Pela primeira vez…" | Matheus no meio da calçada, com luzes azuis e vermelhas de sirene (só a luz) passando no rosto; ele olha as próprias mãos. | Push-in. |
| 19 | 29,96–32,40 | 2,4 | "…Matheus tinha conseguido mudar o futuro!" | Um anel ciano sai do relógio e varre a rua. A imagem do homem caído, flutuando como vidro, se estilhaça e some. | Pull-out forte. |
| 20 | 32,60–34,93 | 2,3 | "Ele ficou impressionado com o próprio poder." | Close: sorriso incrédulo; olha o relógio com o antebraço vindo para a câmera. | Aproximação de revelação (×3,6). |
| 21 | 35,34–37,40 | 2,1 | "Afinal, se conseguia impedir uma tragédia…" | Matheus anda de perfil pela calçada molhada à noite, com as vitrines refletindo. | Travelling lateral. |
| 22 | 37,40–39,30 | 1,9 | "…poderia usar aquilo para ajudar…" | Plano alto da rua cheia: cada pessoa com um pontinho ciano fraco de "futuro". | Pull-out. |
| 23 | 39,30–41,30 | 2,0 | "…milhares de pessoas." | Insert do mapa de luzes: a rua vira o bairro e depois a cidade inteira, com milhares de pontos ciano. | Pull-out enorme (mergulho de escala ao contrário). |

### Sequência 5: nos dias seguintes (41,3–46,9 s · 5,6 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 24 | 41,40–42,78 | 1,4 | "Nos dias seguintes…" | Time-lapse do centro: o sol nasce e as sombras giram; os ponteiros do relógio giram. | Pan lento. |
| 25 | 42,78–43,50 | 0,7 | "…começou a tocar…" | **Rajada 1:** toca no ombro de uma senhora e há um flash ciano. | Corte seco. |
| 26 | 43,50–44,20 | 0,7 | "…em desconhecidos…" | **Rajada 2:** aperto de mão com um rapaz e flash. | Corte seco. |
| 27 | 44,20–45,28 | 1,1 | "…e avisar sobre os perigos…" | Matheus fala com a senhora, com as mãos abertas e a boca mexendo; ela concorda com a cabeça. | Por cima do ombro. |
| 28 | 45,28–46,90 | 1,6 | "…que enxergava." | Matheus aponta para fora do quadro e um garoto recua um passo. Os vislumbres **não mostram acontecimentos** (o roteiro não diz quais eram). | Push-in curto. |

### Sequência 6: as consequências (46,9–70,3 s · 23,4 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 29 | 46,90–49,42 | 2,5 | "Mas algo estranho começou a acontecer…" | Respiro no fim da tarde: Matheus parado na calçada; a imagem dá uma "falha" (distorção ciano e vermelha) e o relógio pisca vermelho uma vez. | Push-in lento; a trilha cai. |
| 30 | 49,85–52,36 | 2,5 | "Toda vez que Matheus mudava o futuro de alguém…" | Insert com fundo azul-marinho: uma fileira de dominós ciano; o dedo do Matheus segura a peça que ia cair. | Travelling rente aos dominós. |
| 31 | 52,36–55,10 | 2,7 | "…outra coisa inesperada acontecia." | Na outra ponta, uma fileira **vermelha** começa a cair sozinha. | Pan rápido e pull-out. |
| 32 | 55,32–56,90 | 1,6 | "Um homem que ele salvou de um acidente…" | Faixa de pedestres de manhã: o apressado atravessa olhando o relógio, com a pasta na mão. Matheus o puxa pelo antebraço para trás, com a pega correta. | Plano médio. |
| 33 | 56,90–57,34 | 0,4 | (acidente) | Um carro genérico passa raspando: borrão de movimento, vento na roupa e na pasta, tremida. Ninguém é atingido. | Chicote. |
| 34 | 57,34–59,14 | 1,8 | "…perdeu uma oportunidade importante." | Ele corre até a porta de vidro de um prédio comercial, que fecha na frente dele. Lá dentro, duas silhuetas apertam as mãos. Ele para; a pasta cai; mão na cabeça. **Sem nenhuma escrita.** | Câmera atrás dele, push-in. |
| 35 | 59,38–61,74 | 2,4 | "Uma mulher que ele avisou sobre uma traição…" | Por cima do ombro do Matheus: ele fala com a namorada, que leva a mão ao peito. Lupa azul rápida com **duas silhuetas abraçadas, sem rosto** (a visão dele, ambígua de propósito). | Lupa abre e fecha. |
| 36 | 61,74–63,69 | 2,0 | "…acabou terminando seu relacionamento…" | Na calçada, a namorada devolve um chaveiro ao namorado, vira as costas e vai embora; ele fica de mãos abertas. | Plano médio de perfil. |
| 37 | 63,69–65,75 | 2,1 | "…antes mesmo de descobrir a verdade." | Close do namorado, sem entender ("curioso"); ela ao fundo, desfocada, se afastando. **A verdade não é mostrada.** | Push-in. |
| 38 | 66,41–68,18 | 1,8 | "Matheus começou a perceber…" | À noite, no quarto: Matheus sentado de perfil na beira da cama, com a mão apoiada em cima do colchão, olha o relógio. | Push-in lento. |
| 39 | 68,18–70,30 | 2,1 | "…que seu poder tinha consequências." | Close: cacos de vidro flutuam em volta dele, cada um refletindo um desfecho (a porta fechando, a namorada indo embora). Expressão de preocupação. | Aproximação de emoção (×4). |

### Sequência 7: Rafael (70,3–82,6 s · 12,3 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 40 | 70,36–71,44 | 1,1 | "Até que, certo dia…" | Uma nova manhã no centro, em plano geral. | Tilt para baixo. |
| 41 | 71,44–73,70 | 2,3 | "…encontrou seu melhor amigo…" | Matheus anda de perfil; do outro lado alguém acena e ele sorri. | Travelling lateral. |
| 42 | 73,70–74,90 | 1,2 | "…Rafael." | **Apresentação:** Rafael em 3/4, acenando e sorrindo, com o rótulo "RAFAEL" ancorado. | Push-in com ease-out. |
| 43 | 74,90–77,04 | 2,1 | "Os dois se cumprimentaram normalmente." | De perfil: aperto de mão de amigo, que vira um abraço de lado com tapinha nas costas; os dois rindo. | Arco lento (respiro). |
| 44 | 77,04–78,24 | 1,2 | "Mas, quando Matheus…" | Close do Matheus ainda sorrindo; a trilha para. | Push-in. |
| 45 | 78,24–79,73 | 1,5 | "…tocou no braço dele…" | Insert em câmera lenta: a mão do Matheus no antebraço do Rafael. O anel ciano abre e o relógio acende… e pisca **vermelho**. | Push-in lento. |
| 46 | 79,73–80,82 | 1,1 | "…teve a visão…" | Super close do olho arregalado (susto). | Crash-zoom. |
| 47 | 80,82–82,60 | 1,8 | "…mais assustadora de sua vida." | Mergulho na pupila. | **Tela rasgando como vidro** (especial 1). |

### Sequência 8: a explosão (82,6–94,3 s · 11,7 s)
Tudo dentro da visão (azul, moldura oval, tinta vermelha nas bordas, fogo laranja).

| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 48 | 82,67–84,00 | 1,3 | "Ele viu uma enorme…" | O centro do bairro, de cima dos telhados, ainda inteiro, em silêncio. | Câmera alta parada. |
| 49 | 84,00–85,02 | 1,0 | "…explosão…" | Clarão branco; a bola de fogo sobe entre os prédios e vira um cogumelo maior que eles; a onda de choque vem na direção da câmera e os vidros estouram em sequência. | Tremida forte de 0,6 s. |
| 50 | 85,02–86,40 | 1,4 | "…pessoas correndo pelas ruas…" | Na rua, de frente: gente correndo na direção da câmera em câmera lenta (0,7×), com poeira e cinzas. Cada um num tempo e numa velocidade. | Câmera baixa recuando. |
| 51 | 86,40–88,37 | 2,0 | "…e vários prédios destruídos." | Plano aberto: uma fachada desaba, há fogo nas janelas e fumaça subindo; as pessoas pequenas dão a escala. | Pull-out e tilt para cima. |
| 52 | 88,70–89,82 | 1,1 | "E no meio daquela confusão…" | Dentro da fumaça: gente passando em primeiro plano, desfocada. | Travelling. |
| 53 | 89,82–91,39 | 1,6 | "…estava Rafael!" | Rafael no meio da rua, sujo de poeira, olhando em volta, perdido, e tossindo; a luz do fogo pisca nele. | Crash-zoom. |
| 54 | 91,95–93,95 | 2,0 | "Mas o pior ainda estava por vir…" | Respiro: cinzas caindo em câmera lenta, som abafado, batimento cardíaco; Rafael desfocado ao fundo. | Câmera flutuando. |

### Sequência 9: "Era ele mesmo!" (94,3–101,9 s · 7,6 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 55 | 94,38–96,44 | 2,1 | "Na visão, Matheus olhou para o lado…" | Matheus **dentro da visão**, na mesma cor azul, vira a cabeça devagar (olhar antes de mover). | Push-in. |
| 56 | 96,44–97,52 | 1,1 | "…e viu uma pessoa…" | Ponto de vista do Matheus: uma silhueta parada em contraluz do fogo, no meio da fumaça. | Chicote para o lado. |
| 57 | 97,52–98,56 | 1,0 | "…segurando um objeto…" | Insert da mão segurando **um objeto pequeno e escuro, com uma luz vermelha piscando**. A forma fica escondida pela sombra e pela fumaça. | Push-in rápido. |
| 58 | 98,56–100,13 | 1,6 | "…que fez seu coração gelar." | Close do Matheus (susto). **O tempo congela:** as cinzas e as chamas param no ar e o som corta. | Push-in lento. |
| 59 | 100,51–101,64 | 1,1 | "Era ele mesmo!" | A silhueta vira o rosto e a luz do fogo revela **o próprio Matheus**: a mesma camiseta vinho e o relógio aceso. Expressão séria, metade na sombra, **sem sorriso e sem pista do motivo**. | Crash-zoom forte e **tela rasgando como vidro** (especial 2) na saída. |

### Sequência 10: de volta (101,9–109,4 s · 7,5 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 60 | 101,90–103,08 | 1,2 | "Matheus soltou…" | Clarão de saída. Matheus puxa a mão (antecipação e puxão) e recua um passo. | Chicote curto. |
| 61 | 103,08–104,80 | 1,7 | "…o braço do amigo imediatamente." | Os dois de perfil: Rafael surpreso, com a mão ainda no ar; Matheus ofegante. | Plano médio parado e tremida leve. |
| 62 | 105,02–107,16 | 2,1 | "Rafael perguntou o que tinha acontecido…" | Por cima do ombro do Matheus: Rafael fala preocupado, com a boca mexendo e as mãos abertas. | Push-in sobre o ombro. |
| 63 | 107,16–109,40 | 2,2 | "…mas Matheus não conseguiu responder." | Close do Matheus: a boca abre e fecha sem som, respiração curta, suor. | Aproximação de emoção (×4,6). |

### Sequência 11: as perguntas e o gancho (109,4–126,5 s · 17,1 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 64 | 109,66–111,24 | 1,6 | "Como seu melhor amigo poderia…" | Rafael em câmera lenta, sorrindo sem saber de nada. | Push-in. |
| 65 | 111,24–112,94 | 1,7 | "…estar envolvido em uma tragédia?" | Lupa oval com o Rafael da visão, sujo de poeira, por cima do Rafael real. | Lupa abre e fecha. |
| 66 | 113,42–115,12 | 1,7 | "E por que ele próprio aparecia…" | Matheus olha as próprias mãos e o relógio, com o antebraço vindo para a câmera. | Push-in. |
| 67 | 115,12–116,90 | 1,8 | "…no meio daquela destruição?" | O reflexo dele na vitrine vira, por um instante, o Matheus da visão com fogo atrás (fusão). | Fusão rápida. |
| 68 | 117,28–119,36 | 2,1 | "Será que Matheus estava tentando impedir uma tragédia…" | Super close do olho com o reflexo da explosão. | Push-in lento. |
| 69 | 119,36–122,20 | 2,8 | "…que ele mesmo provocaria?" | Pull-out lento: Matheus pequeno na calçada, Rafael indo embora e acenando, a sombra comprida do Matheus na parede. | Pull-out (respiro). |
| 70 | 122,20–126,50 | 4,3 | "Continua no episódio 3…" | Insert do relógio piscando entre ciano e vermelho. Cartão "CONTINUA NO EPISÓDIO 3". | Push-in lento e escurecer. |

**Rajadas e respiros:**
- **Rajadas:** a rajada de 3 rostos (plano 11) e os toques rápidos (25–26). A explosão (48–51) funciona como a 3ª rajada, com cortes de 1 a 1,4 s.
- **Respiros:** 06, 29, 43, 54, 69 e 70.
- O total é de 70 planos de narração. Com os cortes curtos dentro dos planos (a lupa, os flashes da rajada e o clarão), dá cerca de 73 cortes.

### Resumo das durações
| Sequência | Tempo | Duração |
|---|---|---|
| 1. Diante da arma, a lembrança | 0,0–10,9 | 10,9 s |
| 2. A decisão e o grito | 10,9–21,4 | 10,5 s |
| 3. Contido e o homem a salvo | 21,4–28,1 | 6,7 s |
| 4. Mudou o futuro | 28,1–41,3 | 13,2 s |
| 5. Nos dias seguintes | 41,3–46,9 | 5,6 s |
| 6. As consequências | 46,9–70,3 | 23,4 s |
| 7. Rafael | 70,3–82,6 | 12,3 s |
| 8. A explosão | 82,6–94,3 | 11,7 s |
| 9. "Era ele mesmo!" | 94,3–101,9 | 7,6 s |
| 10. De volta | 101,9–109,4 | 7,5 s |
| 11. As perguntas e o gancho | 109,4–126,5 | 17,1 s |
| **Total** | | **126,5 s (70 planos)** |

## Planos de susto (olho arregalado permitido só nestes)
01, 03, 46, 49, 58, 60 e 63. Fora deles, o QA `olho_branco_so_susto` reprova.

## Som
- **Trilha procedural de suspense**, a mesma família da trilha do EP1:
  - pulso grave nas visões;
  - um tema leve e alegre no reencontro com o Rafael, que para no plano 44;
  - silêncio total no "tempo congelado" (58) e no "Era ele mesmo!".
- **Efeitos baixos**, por baixo da voz:
  - whoosh nos cortes e nas entradas de visão;
  - "tilintar" de vidro no toque;
  - grito e confusão abafados, pistola caindo, sirene distante;
  - carro passando;
  - porta de vidro fechando;
  - dominós;
  - **explosão: grave longo e abafado (para não cobrir a voz), vidros estourando e destroços**;
  - batimento cardíaco.
- A trilha fica no mínimo 10 dB abaixo da voz. Master em torno de −15,5 LUFS, sem limitador, com a expressividade medida.

## Continuidade e mistério (nada do motivo é revelado)
- **O objeto da visão:** pequeno, escuro e com uma luz vermelha piscando. A forma fica escondida, então não dá para dizer o que é.
- **O Matheus da visão:** expressão séria e neutra, metade do rosto na sombra. Não sorri e não faz nenhum gesto que indique intenção.
- **A causa da explosão** não é mostrada.
- **O Rafael** aparece só como alguém perdido no meio da confusão.
- **A traição:** na visão, só silhuetas sem rosto; a verdade não é mostrada.
- **A oportunidade perdida** não é nomeada.
- **O homem do EP1** sai sem ferimento. O criminoso é contido sem disparo e sem sangue; o rosto dele continua escondido pela balaclava.

## Decisões para o diretor
1. **Rafael** (PROPOSTA, `elenco_rafael_vistas.jpg`): cabelo crespo alto preto, camiseta azul-petróleo, calça verde-oliva e tênis branco. Aprova o visual?
2. **Quem contém o criminoso:** o roteiro não diz. Proponho o vigia do banco e um passante, que o seguram por trás; a pistola cai, e ele vai ao chão de perfil, sem disparo.
3. **"Perdeu uma oportunidade importante":** a porta de vidro de um escritório fecha na frente dele, e lá dentro outra pessoa aperta a mão de alguém, sem escrita. A alternativa mais simples é ele perder o ônibus, mas isso diz menos "oportunidade".
4. **O objeto da visão:** pequeno, escuro, com luz vermelha piscando e forma escondida. Prefere sem luz nenhuma, só a mão fechada em volta de algo?
5. **A cidade destruída é o mesmo centro do bairro do EP1** (padaria, ponto e banca reconhecíveis), para o perigo ficar perto. Prefere uma cidade genérica?
6. **Duração:** ~126,5 s, porque a narração tem 124,5 s. Nada do roteiro é cortado.
