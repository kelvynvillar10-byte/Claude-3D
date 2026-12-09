# Minissérie "E se Matheus pudesse ver o futuro de qualquer pessoa?", EPISÓDIO 1: planejamento

**Situação:** PROPOSTA para aprovação do diretor. Nada foi renderizado (regra 9 do pedido).

## Base
- **Narração:** a do diretor (ElevenLabs), com o texto exato do roteiro (`../narracao_texto.txt`). Tratamento no padrão expressivo, com emoção dirigida, em `narracao/edicoes/ms_futuro_ep01_narracao/`: 112,13 s, QA 14/14, −19,0 LUFS. Nenhuma frase foi cortada, resumida ou trocada.
- **Duração do vídeo:** cerca de **113,6 s**, dentro do formato principal de 60 a 120 s. São 111,6 s de fala e 2 s de respiro no cartão final.
- **Padrão aplicado** (tudo aprovado):
  - `ELENCO=v2 ATUACAO=natural`, com rosto v24 de olho chamativo;
  - acabamento HD com a manga de 70 %, a camiseta comprida e o tênis de cada personagem;
  - aproximações de câmera sem tremor e lente cinematográfica (`lente_cine`);
  - montagem da decupagem reversa: rajadas curtas, planos de respiro, por cima do ombro, lupa e transições com motivo;
  - marca d'água "MODO CURIOSO" e camisetas "Modo Curioso".
- **Ritmo previsto:** 70 planos, mediana de cerca de 1,5 s, 3 rajadas curtas e 4 planos de respiro (2,5 a 3,6 s).

## Elenco (PROPOSTA)
O elenco está em `personagens/elenco_v2/elenco_ms_futuro.py` e as folhas estão nesta pasta. São personagens nossos e nenhum rig aprovado foi alterado.

| Personagem | Visual | Folha |
|---|---|---|
| **Matheus** (~17 anos, 1,70 m) | Topete castanho-escuro, camiseta vinho "Modo Curioso", jeans escuro e tênis cano alto preto com o raio. **Apetrechos:** relógio no pulso esquerdo, com o mostrador que **acende em ciano nas visões**, e pulseira de cordão vermelho no direito. | `elenco_matheus_vistas.jpg`, `elenco_relogio_close.jpg` |
| **O homem** (~38 anos, 1,80 m) | Cabelo curto, barba rala, camiseta cinza-azulada e calça cáqui. É o homem do esbarrão, da corrida e do banco. O nome dele não é dito nem mostrado. | `elenco_minisserie.jpg` |
| **A mulher** (~30 anos, 1,65 m) | Cabelo longo castanho e camiseta mostarda. Usa a mesma roupa no ponto de ônibus e na visão, para ser reconhecida. | `elenco_minisserie.jpg` |
| **O criminoso** (~35 anos, 1,82 m) | Roupa toda escura, **boné preto liso e balaclava preta** (pedido do diretor): só os olhos aparecem. O rosto nunca é mostrado. | `elenco_criminoso_vistas.jpg` |
| Figurantes | O mesmo modelo de corpo, com roupa, cabelo e pele variados: senhor, rapaz da fila, garoto, pedestres, clientes do banco e caixa. | — |

## Como a visão do futuro aparece (regra 5)
Todas as visões seguem a mesma linguagem, para dar continuidade à série:
1. **Toque:** close das mãos ou do ombro. No ponto de contato abre-se um anel de luz ciano com faíscas, seguido de 2 quadros de impacto (silhueta com raios).
2. **Relógio:** o mostrador acende em ciano, a luz sobe pelo braço e ilumina o rosto do Matheus por baixo (tom de luz X1 em ciano).
3. **Entrada:** crash-zoom até o olho. A íris reflete formas da visão e a câmera **mergulha na pupila**, com uma onda de distorção na imagem.
4. **Dentro da visão:**
   - moldura oval escura com borda ciano pulsando;
   - cor própria: sombras azul-petróleo, altas luzes ciano, saturação baixa, aberração cromática nas bordas, grão forte e fragmentos de vidro flutuando;
   - personagens a 0,7× da velocidade (câmera lenta), câmera flutuando devagar.
   - A cor muda com a emoção:
     - visão **assustadora**: tinta vermelha nas bordas;
     - visão **feliz** (a mulher): dourada.
5. **Saída:** a imagem racha em estilhaços que voltam para o relógio, com um clarão branco, e a câmera sai do olho de volta à cena (pull-out).
6. As **duas visões mais fortes** (a do banco e a última) entram com a transição especial "tela rasgando como vidro". Ela fica limitada a 2 no episódio.

## Cenários
- **Reaproveitados:**
  - sala do EP02 (`sala_ep02.py`), redecorada e na cor da visão, como a casa da mulher.
- **Novos**, no nível de detalhe da regra do diretor (`detalhe_v22`: pichação genérica, cartazes, fios, toldos e carros). São cerca de 15 placas:

| Conjunto | Placas | Luz |
|---|---|---|
| **CEN — centro do bairro** (calçada movimentada, padaria, banca, ponto de ônibus, faixa de pedestres) | CEN_geral, CEN_calcada, CEN_ponto, CEN_padaria, CEN_alto (plongée) | manhã: sol rasante dourado |
| **CEN — o mesmo centro no fim da tarde** | as mesmas 5, com o sol baixo e sombras longas (continuidade de lugar) | pôr do sol laranja |
| **AVE — avenida movimentada** (só na visão 1) | AVE_geral, AVE_curva | dia, na cor da visão |
| **BAN — agência bancária fictícia** (letreiro genérico "BANCO", sem marca de terceiros) | BAN_fachada (noite, asfalto molhado), BAN_vidro (de fora para dentro), BAN_interior (balcão, fila e clientes), BAN_chao (plongée no piso) | noite azul-roxa e luz fria de dentro |

## Planejamento plano a plano
Os tempos são os da narração final. "Fala" é o trecho dito durante o plano.

### Sequência 1: gancho (0,0–7,2 s · 7,2 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 01 | 0,00–1,40 | 1,4 | "Imagina se tu pudesse…" | Calçada lotada vista do alto, pessoas cruzando. | Tilt para baixo e push-in. |
| 02 | 1,40–2,90 | 1,5 | "…descobrir tudo o que vai acontecer…" | **Rajada de 3 rostos** de desconhecidos (0,5 s cada), cada um com um brilho ciano fraco de "futuro" atrás de si. | Cortes secos e câmera parada. |
| 03 | 2,90–4,70 | 1,8 | "…na vida de qualquer pessoa…" | Pull-out de um rosto para a multidão. | Pull-out forte (revelação). |
| 04 | 4,70–5,40 | 0,7 | "simplesmente…" | Insert: a mão do Matheus, com o relógio, indo até um ombro. | Push-in rápido. |
| 05 | 5,40–7,20 | 1,8 | "…tocando nela!" | O toque: anel ciano, o relógio acende, quadro de impacto. | Crash-zoom e flash ciano. |

### Sequência 2: apresentação, manhã e esbarrão (7,2–14,3 s · 7,1 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 06 | 7,20–8,40 | 1,2 | "Foi exatamente isso…" | Matheus andando de perfil na calçada, de manhã. | Travelling lateral. |
| 07 | 8,40–9,90 | 1,5 | "…que aconteceu com Matheus." | Plano de apresentação: 3/4, pose que o define e rótulo "MATHEUS" ancorado; um reflexo de luz passa no relógio. | Push-in com ease-out. |
| 08 | 9,90–11,80 | 1,9 | "Tudo começou numa manhã comum…" | Plano geral do centro: ônibus passando, padaria abrindo, sol dourado. | Pull-out e pan. |
| 09 | 11,80–12,90 | 1,1 | "…quando ele esbarrou…" | Matheus de perfil; o homem vem apressado no sentido contrário. | Câmera baixa. |
| 10 | 12,90–14,30 | 1,4 | "…em um homem na rua." | O esbarrão: ombro com ombro, os dois cambaleiam (antecipação, impacto e acomodação). | Tremida curta no impacto. |

### Sequência 3: primeira visão (14,3–28,6 s · 14,3 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 11 | 14,30–15,90 | 1,6 | "Mas, no instante em que suas mãos se tocaram…" | Insert em câmera lenta das mãos se tocando (Matheus estende a mão para se apoiar), com poeira parada no ar. | Push-in lento. |
| 12 | 15,90–17,00 | 1,1 | "…Matheus teve…" | O relógio acende e o anel ciano abre no ponto de contato. | Crash-zoom. |
| 13 | 17,00–19,60 | 2,6 | "…uma visão assustadora!" | Super close do olho (arregalado, porque é susto); a íris reflete a visão. | **Mergulho na pupila**, que entra na visão. |
| 14 | 19,60–21,40 | 1,8 | "Ele viu aquele homem correndo desesperadamente…" | Visão: o homem correndo de perfil, com rastro de movimento. | Travelling que acompanha. |
| 15 | 21,40–23,00 | 1,6 | "…uma rua movimentada…" | Visão: avenida movimentada, com carros e pedestres. | Plano aberto e pan. |
| 16 | 23,00–24,20 | 1,2 | "…e um carro perdendo…" | Visão: um carro genérico derrapa, com fumaça nos pneus. | Chicote. |
| 17 | 24,20–25,80 | 1,6 | "…o controle…" | Visão: o carro gira na direção da câmera e os faróis estouram em branco. **Corte antes de qualquer impacto.** | Crash-zoom e clarão. |
| 18 | 25,80–27,20 | 1,4 | "Em poucos segundos, a visão desapareceu." | A visão racha e os estilhaços voltam para o relógio. | Saída do olho (pull-out). |
| 19 | 27,20–28,60 | 1,4 | (fim da frase) | Matheus ofegante na calçada; o homem já se afastando, desfocado; o relógio apaga. | Push-in leve. |

### Sequência 4: dúvida e segundo toque (28,6–39,5 s · 10,9 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 20 | 28,60–30,40 | 1,8 | "Matheus ficou sem entender nada." | Close, expressão "curioso": olha a mão e o relógio, com o antebraço vindo para a câmera. | Push-in. |
| 21 | 30,40–32,30 | 1,9 | "Achando que estava imaginando coisas…" | Plano médio: balança a cabeça e dá um sorriso nervoso. | Leve arco lateral. |
| 22 | 32,30–34,40 | 2,1 | "…resolveu tocar em outra pessoa." | Por cima do ombro do Matheus: a mulher no ponto de ônibus. Ele se aproxima e toca no ombro dela. | Push-in sobre o ombro. |
| 23 | 34,40–35,40 | 1,0 | "Dessa vez…" | Toque, anel ciano e o relógio acende. | Mergulho rápido, numa transição curta. |
| 24 | 35,40–37,30 | 1,9 | "…viu uma mulher recebendo uma notícia…" | Visão **dourada**: a mulher em casa lê o celular. A tela brilha **sem conteúdo legível**, para não inventar qual é a notícia. | Push-in. |
| 25 | 37,30–39,50 | 2,2 | "…que a faria chorar de felicidade." | Close: lágrimas de alegria (rosto v24: lágrima, rubor e sorriso), celular apertado no peito. | Aproximação de emoção (×4,6). |

### Sequência 5: descoberta e desconhecidos (39,5–50,6 s · 11,1 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 26 | 39,50–40,90 | 1,4 | "Foi aí que percebeu:" | De volta ao ponto: a mulher sorri educada; Matheus parado. | Corte seco com flash dourado. |
| 27 | 40,90–42,40 | 1,5 | "…ele conseguia enxergar…" | Close: a ficha cai ("curioso" e depois alegria). | Crash-zoom. |
| 28 | 42,40–44,40 | 2,0 | "…o futuro das pessoas!" | Anel de luz saindo do relógio e varrendo a calçada; Matheus no centro. | Pull-out forte. |
| 29 | 44,40–46,50 | 2,1 | "No começo, achou aquilo incrível." | Comemora: punho erguido com o antebraço para cima e um pulinho. | Câmera baixa e push-in. |
| 30 | 46,50–47,40 | 0,9 | "Começou a tocar em desconhecidos…" | **Rajada 1:** toca no ombro do rapaz da fila da padaria e há um flash. | Corte seco. |
| 31 | 47,40–48,20 | 0,8 | "…para descobrir…" | **Rajada 2:** aperto de mão com um senhor e flash. | Corte seco. |
| 32 | 48,20–49,00 | 0,8 | "…o que aconteceria…" | **Rajada 3:** toca a mão de um garoto e flash. Os vislumbres são rápidos e borrados, **sem mostrar acontecimentos** (o roteiro não diz quais foram). | Corte seco. |
| 33 | 49,00–50,60 | 1,6 | "…com eles." | Matheus anda pela rua enquanto o dia passa em time-lapse (sombras girando, o sol descendo). | Travelling que vai para o laranja. |

### Sequência 6: reencontro e visão do banco (50,6–66,2 s · 15,6 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 34 | 50,60–52,40 | 1,8 | "Até que, no final da tarde…" | O mesmo centro no fim da tarde, com sombras longas. | Pan lento. |
| 35 | 52,40–53,80 | 1,4 | "…encontrou novamente…" | Matheus para de andar. Por cima do ombro: o homem do outro lado da rua. A lente põe o foco no homem. | Push-in. |
| 36 | 53,80–55,60 | 1,8 | "…aquele homem da primeira visão." | Lupa oval com um relance da visão 1 (o homem correndo, as mesmas imagens) sobre o homem real. | Lupa abre e fecha. |
| 37 | 55,60–56,80 | 1,2 | "Quando encostou nele…" | Insert: a mão do Matheus encosta no braço do homem. | Push-in. |
| 38 | 56,80–58,70 | 1,9 | "…viu algo ainda pior." | O relógio acende com força e pisca em vermelho; crash-zoom até o olho. | **Tela rasgando como vidro** (especial 1). |
| 39 | 58,70–60,40 | 1,7 | "O homem estava entrando em um banco…" | Visão (vermelha): o homem empurra a porta de vidro do banco à noite. | Câmera baixa. |
| 40 | 60,40–61,60 | 1,2 | "…sacando uma arma…" | Visão: insert fechado de **uma mão** tirando uma pistola genérica escura da cintura. O enquadramento dá a entender que é o homem, mas **o rosto e a manga não aparecem** (ver "continuidade"). | Crash-zoom. |
| 41 | 61,60–63,10 | 1,5 | "…e fazendo várias pessoas…" | **Rajada de 3 rostos** assustados de clientes (0,5 s cada). | Cortes secos. |
| 42 | 63,10–64,50 | 1,4 | "…se jogarem no chão." | Visão, de cima: as pessoas se jogam no piso. | Tilt para baixo. |
| 43 | 64,50–66,20 | 1,7 | "Matheus ficou desesperado!" | Sai da visão com clarão. Close em desespero (susto), recuando um passo. | Chicote e tremida. |

### Sequência 7: noite, aviso e "maluco" (66,2–78,8 s · 12,6 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 44 | 66,20–67,60 | 1,4 | "Ele sabia que aquilo aconteceria…" | Insert do relógio: os ponteiros giram até a noite; o céu escurece no reflexo do vidro. | Push-in no mostrador. |
| 45 | 67,60–69,40 | 1,8 | "…naquela mesma noite." | Close, "determinado", com o céu ficando azul-roxo atrás dele. | Push-in. |
| 46 | 69,40–70,90 | 1,5 | "Então correu até o homem…" | Matheus correndo de perfil, com rastro de movimento e postes passando. | Travelling. |
| 47 | 70,90–73,00 | 2,1 | "…e tentou avisá-lo para não fazer aquilo." | Por cima do ombro do homem: Matheus fala, com a boca mexendo e as mãos abertas pedindo calma. | Push-in sobre o ombro. |
| 48 | 73,00–74,40 | 1,4 | "Mas o homem ficou assustado…" | Contraplano: o homem recua, espantado. | Crash-zoom curto. |
| 49 | 74,40–75,60 | 1,2 | "…chamou Matheus de maluco…" | Close do homem gritando, com a legenda **"MALUCO!"** entre aspas. | Tremida. |
| 50 | 75,60–77,30 | 1,7 | "…e foi embora." | O homem se afasta rápido de perfil; Matheus sozinho em primeiro plano, desfocado. | Pull-out. |
| 51 | 77,30–78,80 | 1,5 | "Matheus decidiu segui-lo." | Olhar firme; ele começa a andar e a câmera vai atrás (de costas, braços soltos). | Steadicam atrás. |

### Sequência 8: no banco, a verdade (78,8–92,6 s · 13,8 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 52 | 78,80–80,40 | 1,6 | "Só que, quando chegou ao banco…" | Fachada do banco à noite: asfalto molhado, poste e Matheus chegando atrás de um poste. | Plano aberto e tilt. |
| 53 | 80,40–81,90 | 1,5 | "…percebeu que alguma coisa…" | O homem entrando no banco. É **o mesmo enquadramento do plano 39**, agora com a cor real (rima visual). | Câmera baixa. |
| 54 | 81,90–83,80 | 1,9 | "…estava diferente…" | Matheus espia pelo vidro; lá dentro o homem fala com urgência, de mãos abertas. | Push-in de suspense. |
| 55 | 83,80–85,80 | 2,0 | "O homem não estava armado." | Tela dividida com uma linha de luz: à esquerda, a mão com a pistola da visão; à direita, as **mãos vazias** do homem. | Push-in. |
| 56 | 85,80–88,80 | 3,0 | "Na verdade, estava tentando impedir um assalto!" | Dentro do banco: o homem se põe na frente dos clientes, de braços abertos, e manda todos se abaixarem e se afastarem da porta, olhando para a rua. **As pessoas no chão da visão eram ele protegendo-as.** | Respiro e arco lento. |
| 57 | 88,80–90,40 | 1,6 | "Matheus tinha interpretado…" | Matheus do lado de fora, com o reflexo dele no vidro; "curioso" que vira preocupação. | Push-in. |
| 58 | 90,40–92,60 | 2,2 | "…a visão completamente errado." | A visão do banco volta de trás para a frente, com riscos de "rebobinar" e falhas, e termina no rosto dele. | Rebobinar e fusão. |

### Sequência 9: o criminoso e a nova visão (92,6–107,3 s · 14,7 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 59 | 92,60–93,60 | 1,0 | "Mas, de repente…" | Close do Matheus parado. | Push-in lento e silêncio da trilha. |
| 60 | 93,60–95,30 | 1,7 | "…ouviu um grito atrás dele." | Grito. Por cima do ombro, invertido: a nuca do Matheus na frente e uma silhueta escura ao fundo, desfocada. | Crash-zoom, tremida e foco que passa para o fundo. |
| 61 | 95,30–96,60 | 1,3 | "Quando se virou…" | Matheus se vira (antecipação e giro). | Chicote de 0,13 s. |
| 62 | 96,60–98,00 | 1,4 | "…viu um criminoso apontando uma arma…" | O criminoso de **boné e balaclava** em contraluz do poste, com a pistola genérica apontada (ponto de vista do Matheus). | Câmera baixa e push-in. |
| 63 | 98,00–99,30 | 1,3 | "…em sua direção." | Close do olho arregalado (susto); a luz vermelha da rua no rosto. | Crash-zoom. |
| 64 | 99,30–100,60 | 1,3 | "E naquele instante…" | Insert: o relógio acende sozinho e o ciano sobe pelo braço. | Push-in. |
| 65 | 100,60–102,20 | 1,6 | "…Matheus teve uma nova visão…" | Mergulho no olho. | **Tela rasgando como vidro** (especial 2). |
| 66 | 102,20–104,20 | 2,0 | "Dessa vez, ele viu o próprio homem…" | Visão (vermelha, escura): a câmera corre rente ao piso do banco até a manga cinza-azulada e a mão parada do homem. | Travelling rente ao chão. |
| 67 | 104,20–107,30 | 3,1 | "…que havia tentado ajudar caído no chão." | De cima: o homem caído, de olhos fechados, com papéis espalhados. **Sem sangue e sem mostrar a causa.** | Plano segurado com subida lenta (respiro). |

### Sequência 10: gancho final (107,3–113,6 s · 6,3 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 68 | 107,30–108,60 | 1,3 | "Será que Matheus conseguiria…" | Sai da visão com clarão. Close do Matheus com o ciano do relógio e o vermelho da rua no rosto; a pistola em primeiro plano, desfocada (por cima do ombro do criminoso). | Push-in lento. |
| 69 | 108,60–110,00 | 1,4 | "…mudar aquele futuro?" | Super close do olho com o reflexo do homem caído. | Push-in. |
| 70 | 110,00–113,60 | 3,6 | "Continua no episódio 2…" | Plano aberto da fachada à noite: Matheus e o criminoso pequenos na calçada, o homem visível pelo vidro. Cartão "CONTINUA NO EPISÓDIO 2". | Pull-out lento (respiro). |

### Resumo das durações
| Sequência | Tempo | Duração |
|---|---|---|
| 1. Gancho | 0,0–7,2 | 7,2 s |
| 2. Apresentação e esbarrão | 7,2–14,3 | 7,1 s |
| 3. Primeira visão | 14,3–28,6 | 14,3 s |
| 4. Dúvida e segundo toque | 28,6–39,5 | 10,9 s |
| 5. Descoberta e desconhecidos | 39,5–50,6 | 11,1 s |
| 6. Reencontro e visão do banco | 50,6–66,2 | 15,6 s |
| 7. Noite, aviso e "maluco" | 66,2–78,8 | 12,6 s |
| 8. No banco, a verdade | 78,8–92,6 | 13,8 s |
| 9. O criminoso e a nova visão | 92,6–107,3 | 14,7 s |
| 10. Gancho final | 107,3–113,6 | 6,3 s |
| **Total** | | **113,6 s (70 planos)** |

## Som
- **Trilha procedural de suspense**:
  - pulso grave nas visões;
  - caixinha de música dourada na visão da mulher;
  - silêncio antes do grito.
- A trilha fica no mínimo 10 dB abaixo da voz.
- **Efeitos baixos**, por baixo da voz:
  - whoosh nos cortes e nas entradas de visão;
  - "tilintar" de vidro no toque;
  - batimento cardíaco nas visões ruins;
  - pneu derrapando na visão 1;
  - o grito (plano 60).
- Master em torno de −15,5 LUFS, sem limitador, com a expressividade medida.

## Continuidade com os episódios 2 a 4 (nada é resolvido no EP1)
- **Visão 1** (o homem correndo, a avenida, o carro): o vídeo corta antes de qualquer impacto. Não se mostra quem o carro atinge nem por que o homem corre.
- **Visão do banco:** a mão que saca a arma aparece sem rosto e sem manga. A cena pode ser revista no EP2 sem contradição: o roteiro diz que o homem não estava armado.
- **O criminoso:** o rosto nunca aparece (boné e balaclava).
- **O homem caído:** não se mostra a causa, nem se ele está ferido ou como está. Não há sangue.
- **A notícia da mulher:** o conteúdo não é mostrado.
- O nome do homem não aparece em lugar nenhum.

## Decisões para o diretor
1. **Elenco** (PROPOSTA): Matheus com relógio e pulseira, o homem, a mulher e o criminoso de boné e balaclava preta.
   - Quer mais apetrechos no Matheus? Sugestões: fone de ouvido no pescoço ou mochila de uma alça.
2. **O relógio acende nas visões.** É só o fio visual da série: a narração nunca diz que o relógio causa as visões, então ele não contradiz nenhuma origem do poder nos próximos episódios.
   - Se o roteiro dos episódios 2 a 4 tiver outra explicação que torne isso estranho, troco o efeito pelo brilho só nos olhos.
3. **A nova visão (planos 64–65) começa sem toque**, porque a narração não diz que ele tocou em alguém. O relógio acende sozinho.
   - Se no roteiro dele houver um toque (por exemplo, o criminoso agarrando o braço do Matheus), me diga e eu mostro.
4. **Arma:** pistola genérica escura, só apontada, sem disparo e sem sangue em nenhum momento.
