# Minissérie "E se Matheus pudesse ver o futuro de qualquer pessoa?", EPISÓDIO 4 (final): planejamento

**Situação:** PROPOSTA para aprovação do diretor. O episódio não foi renderizado (regra do diretor: apresentar o planejamento antes de renderizar). Só foram feitas as prévias do cenário novo (baixa resolução) e as folhas do elenco novo.

## Base
- **Narração:** a do diretor (MiniMax Audio, voz "Kelvyn Villar Rodrigues", enviada em 14/12/2026), com o texto exato do roteiro (`../narracao_texto.txt`). Tratada no padrão expressivo com emoção dirigida, em `narracao/edicoes/ms_futuro_ep04_narracao/`.
  - Resultado: 157,97 s; −19,0 LUFS; −1,8 dBTP; **QA 15/15**.
  - Nenhuma frase foi cortada, resumida ou trocada.
  - **Medido no original:** o áudio veio plano (faixa de 2,5 LU) e as pausas ficaram quase todas entre 0,4 e 0,7 s.
  - **Ritmo:** 21 pausas ajustadas pela intenção da frase. Nas viradas ("Mas havia um detalhe…", "Naquele instante…", "Porque finalmente entendeu…") ficaram entre 0,55 e 0,70 s; nas pausas sem pontuação, 0,12 s. A maior pausa tem 0,70 s.
  - **Emoção dirigida:** as duas exclamações da narração foram levadas ao mínimo de +1,5 dB:
    - "E diante dela estava seu próprio eu do futuro!": de −0,4 para +1,6 dB;
    - "A cidade foi salva!": de −2,8 para +1,9 dB.
  - **"FIM DA MINISSÉRIE."** ficou no nível em que foi falado. É um título, não um grito; a regra do grito vale para frases em maiúsculas, e por isso a exceção está registrada no relatório.
  - O Whisper escreve "Mateus" e "ajudá -lo"/"desligá -la". Isso está só na transcrição; o áudio não foi mexido.
  - **Não ouvi o áudio:** tudo acima é medido.
- **Duração do vídeo:** cerca de **160,5 s**: 158,0 s de fala mais 2,5 s de respiro no cartão final.
  - Passa dos 120 s do formato principal porque a narração tem 158 s, e a regra é não cortar o roteiro.
  - Para comparar: o EP3 tem 134,5 s. É o episódio de encerramento e tem três lugares (o centro, as lembranças e a máquina).
- **Padrão aplicado** (tudo já aprovado):
  - elenco v2.1 com atuação natural;
  - rosto v24 de olho chamativo;
  - acabamento HD: manga de 70 %, camiseta comprida e o tênis de cada um;
  - lente cinematográfica;
  - mãos naturais (`MN.vivo` no `ator()`);
  - montagem da decupagem reversa: rajadas curtas, planos de respiro, por cima do ombro, lupa e transições com motivo;
  - marca d'água "MODO CURIOSO" e camisetas "Modo Curioso".
- **Regras do diretor que valem aqui:**
  - mãos e braços anatômicos, sem cruzar (`ik_estavel`, braço por FORMA);
  - quem anda: a vista segue o passo na tela;
  - agachar e cair, só de perfil;
  - segurar outro personagem com `_ponto_de` + `_segura` + `_suaviza_bracos`. Vale para a figura que puxa a criança, a mão no ombro e as mãos juntas na alavanca;
  - nada robótico: olhar antes de mover, peso trocando de pé, figurantes com tempos desencontrados;
  - ninguém fora do quadro sem querer (`ator_no_quadro` no pré-QA);
  - o alvo da câmera soma a altura do chão;
  - **nenhuma cena parada:** todo plano tem câmera em movimento e alguém ou algo agindo.
- **Ritmo previsto:** 74 planos de narração (cerca de 80 cortes, contando as lupas e os clarões), com mediana de 2,0 s. São 4 rajadas, nas cenas de ação, e 7 planos de respiro, nas emoções.

## Elenco
**O Matheus e o Rafael são exatamente os dos EPs 1 a 3**, sem nenhuma mudança de visual: mesmo rosto, cabelo, roupa e tênis. O **Matheus do futuro** é o do EP3, já aprovado: grisalho, camiseta vinho desbotada e relógio rachado.

| Personagem | Visual | Folha |
|---|---|---|
| **Matheus criança** (NOVO, PROPOSTA; uns 7 anos, 1,28 m, 4,7 cabeças) | **O mesmo Matheus em pequeno, para o público reconhecer na hora:** o mesmo topete castanho, o mesmo rosto e a mesma pele, com braços e pernas finos e mãos e pés proporcionais. Camiseta vinho "Modo Curioso" (a cor que ele usa até hoje), jeans e tênis claros com faixa vinho. **Sem relógio:** o poder ainda não existe. | `elenco_matheus_crianca_vistas.jpg` (criança, Matheus e Matheus do futuro lado a lado), `elenco_ep04_rostos.jpg` |
| **Pessoa misteriosa** (NOVA, PROPOSTA; 1,82 m) | Roupa escura comprida e **capuz fundo: o rosto nunca aparece**, porque a abertura do capuz é sempre escura. Ela aparece só nas lembranças, em contraluz (sol de fim de tarde ou faróis na chuva). A estampa "Modo Curioso" fica visível no peito, como em todo personagem oficial. | `elenco_misterio_vistas.jpg` |
| Figurantes do centro | Os dos EPs 2 e 3 (cabelo, barba e óculos variados). | — |

Os dois personagens novos estão em `personagens/elenco_v2/elenco_ms_futuro.py` (chaves `matheus_crianca` e `misterio`), fora do rig, como os outros.

## Linguagem visual dos tempos (para o público nunca se perder)
| Tempo | Como aparece |
|---|---|
| **Presente** | Cor normal do padrão `LUZ=ref`. |
| **Visão do futuro** | Como nos EPs 1 a 3: moldura oval ciano, azul com o fogo laranja, distorção e mergulho na pupila para entrar. |
| **Lembrança (passado)** | **Nova:** âmbar/sépia quente, grão leve e vinheta. Quadro inteiro, **sem moldura oval** (a oval é do futuro). Entra por uma onda que sai do olho de quem lembra. Na primeira entrada aparece o rótulo "ALGUNS ANOS ANTES". |

## A máquina subterrânea (cenário novo)
**Prévia:** `cenario_maquina_previa.jpg` (8 câmeras em baixa resolução, com a luz do episódio e três estados da máquina: ligada, sobrecarga e desligada).

- **O lugar:** uma câmara antiga de concreto, debaixo da cidade (22 × 32 m, 14 m de pé-direito). Tem arcos e pilares, tijolo aparente onde o reboco caiu, tubulação nas paredes, luminárias de trabalho laranja e um giroflex vermelho.
- **A máquina:**
  - um **núcleo de energia de 9 m** dentro de uma gaiola de aço, com três **anéis inclinados** cheios de luzes;
  - cabos grossos que sobem do topo para o teto: é por eles que a energia sobe para a cidade, as explosões e os apagões;
  - um **console** com duas fileiras de telas e botões coloridos, uma alavanca e uma válvula (desenhadas em 2D para animar).
- **A entrada secreta:** uma **escada em caracol** que sobe até um alçapão com luz do dia. Na calçada do centro, ele é uma **tampa de serviço de chapa xadrez**, que parece comum até a luz ciano vazar pelas frestas.
- **Luz por estado** (a mesma placa, sem novo render):
  - **ligada:** núcleo ciano-branco que pulsa e ilumina a câmara;
  - **sobrecarga:** tudo vira vermelho, com faíscas e tremida;
  - **desligada:** sobram as luminárias laranja e o escuro.
- **Telas:** o conteúdo (molduras ovais com cenas dos episódios anteriores, gráficos, alertas) entra em 2D por cima. Na prévia elas aparecem lisas.
- **Placas:**

| Placa | Para quê |
|---|---|
| MAQ_baixo | A revelação: de baixo, a máquina enorme (planos 39 e 50). |
| MAQ_geral | A câmara inteira (planos 40 e 62). |
| MAQ_nucleo | O núcleo e os anéis de perto (planos 41, 50 e 60). |
| MAQ_ots | Por trás de quem está no console, com a máquina à frente (planos 44 e 51). |
| MAQ_console | O console em 3/4 (planos 45, 47, 49 e 59). |
| MAQ_lado | De lado, rente ao console: as mãos na alavanca (planos 51 e 61). |
| MAQ_escada | A escada em caracol vista de baixo (plano 58). |
| CEN_tampa | A tampa na calçada do centro, de manhã (plano 57). |

- **Ressalva:** a prévia tem 270 × 480 px e 8 amostras. O núcleo ainda estoura em branco de perto (MAQ_nucleo); no render final a força dele será calibrada por plano e pulsando. Nenhum objeto ficou flutuando nas 7 placas da máquina. Na CEN_tampa, a única marcação de flutuação é uma barra da rua que já existe desde o EP1.

## Outros cenários (reaproveitados)
- **Centro de manhã** (`CEN_*`): a conversa, a escolha e a corrida. É a continuação direta do fim do EP3.
- **Tarde dourada** (`TAR_*`): a lembrança do Rafael, em âmbar.
- **Rua do banco à noite, molhada** (`BAN_*`): a lembrança do acidente da criança, em âmbar escuro com chuva.
- **Centro destruído** (`DES_*`) e **telhados ao entardecer** (`INT_alto`): a visão, as explosões e os apagões.
- **Fim de tarde** (`CRE_*`): o poder desaparecendo e o final.

## Planejamento plano a plano
Os tempos são os da narração final, com os cortes entre palavras. "Fala" é o trecho dito durante o plano. A fonte destas tabelas é `../codigo/decupagem_ms04.py`.

### Sequência 1. A pergunta (0,00–13,70 s · 13,7 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 01 | 0,00–2,26 | 2,3 | "Matheus ficou olhando para Rafael," | Manhã no centro, continuação direta do fim do EP3: close do Matheus ("preocupação") de 3/4; o Rafael desfocado ao fundo, ainda com o sorriso estranho. | Push-in lento. |
| 02 | 2,26–5,20 | 2,9 | "…sem entender como ele sabia sobre aquela visão." | Por cima do ombro do Matheus: o Rafael sorri. Um reflexo branco da visão do EP3 (o Matheus do futuro na rua vazia) passa pela lupa oval e some. | Lupa abre e fecha. |
| 03 | 5,20–6,60 | 1,4 | "Então perguntou:" | Os dois de perfil: o Matheus dá um passo à frente e encara o amigo (olhar antes de mover). | Plano médio, push-in. |
| 04 | 6,60–8,60 | 2,0 | "Como tu sabe quem eu encontrei?" | Close do Matheus falando (boca mexendo), sobrancelha erguida. | Push-in. |
| 05 | 8,60–10,40 | 1,8 | "E o que está escondendo de mim?" | Por cima do ombro do Rafael: o Matheus abre a mão (do próprio lado); o sorriso do Rafael se desfaz. | Push-in sobre o ombro. |
| 06 | 10,40–12,10 | 1,7 | "Rafael abaixou a cabeça" | Close do Rafael: o sorriso some, o olhar desce, a cabeça baixa devagar. | Tilt curto para baixo. |
| 07 | 12,10–13,70 | 1,6 | "…e respirou fundo." | Plano médio do Rafael: os ombros sobem e descem (respiração funda); ele solta o ar. | Push-in lento. |

### Sequência 2. A revelação (13,70–21,20 s · 7,5 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 08 | 13,70–15,75 | 2,1 | "Depois de alguns segundos, revelou:" | Respiro: plano aberto da calçada, os dois parados; figurantes passam ao fundo em tempos desencontrados; um ônibus cruza. | Pull-out lento. |
| 09 | 15,75–18,70 | 2,9 | "Porque eu já passei por tudo isso, Matheus..." | Close do Rafael falando, sério ("preocupação"), ergue os olhos para o amigo. | Aproximação de ênfase (×3,6). |
| 10 | 18,70–21,20 | 2,5 | "Matheus ficou completamente confuso." | Close do Matheus ("curioso"): recua o rosto, pisca duas vezes. | Pull-out curto. |

### Sequência 3. A lembrança do Rafael (21,20–40,20 s · 19,0 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 11 | 21,20–24,00 | 2,8 | "Rafael explicou que, alguns anos antes," | Transição de memória: uma onda sai do olho do Rafael e a imagem vira **lembrança em âmbar** (sépia quente, grão e vinheta; sem moldura oval, para não confundir com as visões). Tarde dourada: o Rafael anda de perfil pela calçada. Rótulo pequeno "ALGUNS ANOS ANTES". | Fusão em âmbar, travelling lateral. |
| 12 | 24,00–25,95 | 1,9 | "…também tinha encontrado uma pessoa misteriosa" | No fim da rua, contra o sol: a **pessoa misteriosa** de capuz, parada; o Rafael para. | Push-in lento. |
| 13 | 25,95–28,00 | 2,1 | "…que conseguia prever o futuro." | Plano médio da figura (rosto sempre no escuro do capuz): a mão se ergue e um anel ciano se abre em volta dela. | Push-in. |
| 14 | 28,00–31,15 | 3,1 | "Essa pessoa havia dado a ele uma missão:" | Os dois de perfil: a figura põe a mão no ombro do Rafael (pega certa); ele escuta ("curioso"). | Plano médio. |
| 15 | 31,15–32,70 | 1,6 | "…encontrar alguém…" | Close do Rafael na lembrança: o olhar firme. | Push-in curto. |
| 16 | 32,70–34,55 | 1,8 | "…capaz de enxergar o futuro…" | Lupa oval em âmbar: uma multidão; um garoto de costas se acende ciano no meio dela (o Matheus, sem mostrar o rosto). | Lupa abre. |
| 17 | 34,55–38,35 | 3,8 | "…e ajudá-lo a impedir uma grande tragédia." | Dentro da lupa: o centro destruído do EP2 (fogo laranja, em âmbar escuro); o Rafael fecha a mão. | Pull-out, lupa fecha. |
| 18 | 38,35–40,20 | 1,9 | "E esse alguém era Matheus." | Corte casado: o rosto do Rafael na lembrança vira o rosto do Rafael de agora, olhando o amigo; contraplano do Matheus ("curioso"). | Corte casado e push-in. |

### Sequência 4. O segredo (40,20–61,30 s · 21,1 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 19 | 40,20–43,90 | 3,7 | "Mas havia um detalhe que Rafael ainda não tinha contado..." | Respiro: o Rafael desvia o olhar e coça a nuca (mão do próprio lado); o Matheus espera. | Arco lento. |
| 20 | 43,90–47,10 | 3,2 | "O poder de Matheus não apareceu por acaso." | Insert do pulso do Matheus: o relógio acende ciano e a ponta dos dedos brilha fraco. | Push-in lento. |
| 21 | 47,10–48,80 | 1,7 | "Tudo começou quando ele sofreu…" | Lembrança em âmbar, **noite de chuva** na rua do banco: o **Matheus criança** quica uma bola na calçada molhada. | Fusão em âmbar, push-in. |
| 22 | 48,80–50,00 | 1,2 | "…um acidente misterioso…" | **Rajada 1:** a bola escapa e rola para a rua; faróis acendem ao fundo. | Corte seco. |
| 23 | 50,00–51,45 | 1,5 | "…ainda criança." | **Rajada 2:** a criança corre atrás da bola e vira para os faróis (susto). | Corte seco, crash-zoom. |
| 24 | 51,45–53,80 | 2,3 | "Naquele dia, uma pessoa desconhecida…" | Tudo **congela**: gotas de chuva paradas no ar. A figura de capuz entra na luz dos faróis. | A câmera para; push-in lento. |
| 25 | 53,80–55,05 | 1,2 | "…salvou sua vida…" | A figura puxa a criança para a calçada; o carro passa borrado atrás deles. | Chicote curto. |
| 26 | 55,05–57,25 | 2,2 | "…e deixou algo dentro dele:" | Close: a mão da figura encosta na testa da criança; uma luz ciano entra. | Push-in. |
| 27 | 57,25–58,80 | 1,5 | "…a capacidade de enxergar…" | Super close do olho da criança: a íris acende ciano com o anel. | Mergulho curto. |
| 28 | 58,80–61,30 | 2,5 | "…possibilidades do futuro." | Corte casado: o olho da criança vira o olho do Matheus de hoje; abre para o close dele no centro, de manhã. | Corte casado e pull-out. |

### Sequência 5. "Foi planejado?" (61,30–72,70 s · 11,4 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 29 | 61,30–63,80 | 2,5 | "Matheus ficou assustado e perguntou:" | Close do Matheus (susto): olha as próprias mãos. | Tremida leve. |
| 30 | 63,80–66,40 | 2,6 | "Então quer dizer que tudo isso foi planejado?" | Por cima do ombro do Rafael: o Matheus fala com as mãos abertas (boca mexendo). | Push-in sobre o ombro. |
| 31 | 66,40–67,95 | 1,5 | "Rafael respondeu:" | O Rafael balança a cabeça devagar. | Plano fixo com push-in curto. |
| 32 | 67,95–69,70 | 1,8 | "Não exatamente." | Close do Rafael falando. | Push-in. |
| 33 | 69,70–72,70 | 3,0 | "Mas existe uma coisa que tu ainda não sabe..." | O Rafael chega mais perto e baixa a voz; o Matheus inclina a cabeça. | Aproximação de ênfase (×4,0), respiro. |

### Sequência 6. A outra visão (72,70–94,20 s · 21,5 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 34 | 72,70–74,00 | 1,3 | "Naquele instante," | Insert: o relógio do Matheus acende ciano de repente. | Crash-zoom. |
| 35 | 74,00–75,95 | 2,0 | "…Matheus começou a ter outra visão." | Super close do olho ("preocupação"), anel ciano e onda de distorção. | **Mergulho na pupila.** |
| 36 | 75,95–78,55 | 2,6 | "A cidade estava destruída novamente." | A visão azul na moldura oval: o centro destruído de cima dos telhados, fogo laranja. | Câmera flutuando. |
| 37 | 78,55–80,05 | 1,5 | "Mas dessa vez ele viu…" | Na rua destruída: o Matheus (dentro da visão) anda entre os escombros; o asfalto racha e a rachadura brilha ciano por baixo. | Travelling. |
| 38 | 80,05–82,50 | 2,5 | "…o que realmente provocava a tragédia." | A câmera mergulha pela rachadura e atravessa o chão (terra, canos, escuro). | Mergulho vertical. |
| 39 | 82,50–83,75 | 1,2 | "Era uma enorme máquina…" | **Revelação da máquina:** de baixo, o núcleo de energia gigante na gaiola, anéis girando. | Tilt para cima. |
| 40 | 83,75–85,50 | 1,8 | "…escondida debaixo da cidade," | Plano geral da câmara: concreto antigo, canos, cabos subindo para o teto. | Pull-out. |
| 41 | 85,50–86,60 | 1,1 | "…que estava causando…" | **Rajada 1:** a energia sobe pelos cabos até o teto. | Corte seco. |
| 42 | 86,60–87,20 | 0,6 | "…explosões…" | **Rajada 2:** em cima, a cidade: uma explosão. | Corte seco, tremida. |
| 43 | 87,20–88,40 | 1,2 | "…e apagões." | **Rajada 3:** a cidade dos telhados apaga bairro por bairro. | Corte seco. |
| 44 | 88,40–89,90 | 1,5 | "E diante dela estava…" | Por cima do ombro de alguém de costas no console, com a máquina à frente. | Push-in lento. |
| 45 | 89,90–92,50 | 2,6 | "…seu próprio eu do futuro!" | A figura vira: o **Matheus do futuro**, o rosto iluminado de ciano. | Crash-zoom. |
| 46 | 92,50–94,20 | 1,7 | "Matheus entendeu tudo." | Close do Matheus jovem dentro da visão (susto); a compreensão no rosto. | Push-in. |

### Sequência 7. Controlar tudo (94,20–108,50 s · 14,3 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 47 | 94,20–96,90 | 2,7 | "Seu eu do futuro havia tentado controlar…" | No console: o Matheus do futuro mexe nos controles; as telas mostram dezenas de molduras ovais (futuros). | Travelling lateral. |
| 48 | 96,90–98,20 | 1,3 | "…cada acontecimento," | Insert das telas: ovais com cenas dos EPs 1 e 2 (a senhora, o carro, o banco) piscando. | Push-in. |
| 49 | 98,20–99,90 | 1,7 | "…mudar cada destino…" | Ele empurra uma alavanca; uma oval troca de cor. | Plano fixo, push-in curto. |
| 50 | 99,90–102,30 | 2,4 | "…e impedir todos os problemas." | O núcleo pulsa mais forte e os anéis aceleram. | Push-in. |
| 51 | 102,30–105,85 | 3,5 | "Mas, ao tentar controlar tudo, acabou provocando…" | **Sobrecarga:** o núcleo fica vermelho, faíscas no console; o velho segura o console com as duas mãos (esforço). | Tremida crescente. |
| 52 | 105,85–108,50 | 2,7 | "…justamente a destruição que queria evitar." | Uma onda de energia sai da máquina, sobe pela cidade e vira o centro destruído do EP2 (a mesma câmera). | Fusão (respiro). |

### Sequência 8. A escolha e a descida (108,50–125,40 s · 16,9 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 53 | 108,50–111,75 | 3,2 | "Matheus percebeu que precisava fazer diferente." | Clarão de saída: de volta ao centro, de manhã. O Matheus ofegante olha o relógio. | Chicote curto. |
| 54 | 111,75–113,60 | 1,8 | "Em vez de tentar prever cada detalhe," | Insert: o relógio tenta acender e o anel começa a abrir; o Matheus cobre o relógio com a outra mão e o anel se fecha. | Push-in. |
| 55 | 113,60–115,90 | 2,3 | "…decidiu confiar nas próprias escolhas…" | Close do Matheus (decisão); olha para o Rafael e acena com a cabeça. | Aproximação de ênfase (×4,0). |
| 56 | 115,90–117,90 | 2,0 | "…e agir para desligar a máquina." | Os dois correm de perfil pela calçada. A cidade em perigo: o chão treme, o semáforo e os letreiros apagam, vapor sai do bueiro, um transformador solta faíscas, gente corre. | Travelling lateral. |
| 57 | 117,90–119,65 | 1,8 | "Com a ajuda de Rafael," | Na calçada: o Rafael puxa a alça de uma tampa de serviço (esforço "> <"); luz ciano vaza pelas frestas. | Push-in. |
| 58 | 119,65–121,30 | 1,6 | "…encontrou a entrada secreta…" | A tampa abre: a escada em caracol desce para a luz ciano; os dois descem. | Tilt para baixo. |
| 59 | 121,30–122,75 | 1,5 | "…e conseguiu desligá-la…" | **Rajada 1:** no console, o Matheus puxa a alavanca; o Rafael gira a válvula. | Corte seco. |
| 60 | 122,75–123,78 | 1,0 | "…segundos antes…" | **Rajada 2:** o núcleo vermelho racha; giroflex e alarme. | Corte seco, tremida. |
| 61 | 123,78–124,40 | 0,6 | "…de uma grande…" | **Rajada 3:** as quatro mãos juntas na alavanca. | Corte seco. |
| 62 | 124,40–125,40 | 1,0 | "…explosão." | O núcleo se apaga: clarão, a energia implode para dentro e tudo escurece. | Clarão e silêncio. |

### Sequência 9. A cidade salva (125,40–127,30 s · 1,9 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 63 | 125,40–127,30 | 1,9 | "A cidade foi salva!" | De volta à rua, de manhã: o tremor para, o vapor some, o semáforo e os letreiros voltam a acender; as pessoas comemoram (tempos desencontrados). | Grua subindo. |

### Sequência 10. O poder desaparece (127,30–142,20 s · 14,9 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 64 | 127,30–129,35 | 2,0 | "Depois de tudo, Matheus percebeu…" | Fim de tarde dourado no centro: os dois saem caminhando de perfil, sujos de poeira, cansados. | Travelling lateral. |
| 65 | 129,35–131,80 | 2,5 | "…que seus olhos já não brilhavam mais." | Close do reflexo do Matheus numa vitrine: o último brilho ciano sai do olho e se apaga. | Push-in lento. |
| 66 | 131,80–134,90 | 3,1 | "Ele tentou tocar em Rafael para ver seu futuro..." | De perfil: o Matheus põe a mão no ombro do Rafael; o anel tenta abrir e se desfaz no ar. | Plano médio. |
| 67 | 134,90–138,30 | 3,4 | "Mas não conseguiu enxergar absolutamente nada." | Close do Matheus ("curioso"): espera, pisca; nada acontece. | Push-in lento. |
| 68 | 138,30–142,20 | 3,9 | "Seu poder havia desaparecido." | Insert: o brilho escorre do relógio, que vira um relógio de ponteiros comum, marcando os segundos; partículas ciano sobem para o céu do pôr do sol. | Tilt para cima (respiro). |

### Sequência 11. O final (142,20–160,50 s · 18,3 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 69 | 142,20–144,90 | 2,7 | "E, pela primeira vez, Matheus estava tranquilo…" | Close do Matheus com um sorriso tranquilo, luz dourada de contorno. | Push-in lento. |
| 70 | 144,90–147,60 | 2,7 | "…sem saber o que aconteceria no dia seguinte." | Os dois caminham de perfil entre os passantes do fim de tarde. | Travelling lateral. |
| 71 | 147,60–150,00 | 2,4 | "Porque finalmente entendeu que o futuro…" | Por cima do ombro do Rafael: o Matheus fala com o amigo (boca mexendo). | Push-in sobre o ombro. |
| 72 | 150,00–152,45 | 2,4 | "…não existe para ser controlado..." | **Close do Matheus dizendo a frase** (boca mexendo), sorriso leve; o Rafael sorri de volta. | Aproximação de emoção (×3,6). |
| 73 | 152,45–156,40 | 4,0 | "Ele existe para ser construído através das nossas escolhas." | Os dois de perfil diante do pôr do sol: **o Matheus continua dizendo a frase** ao amigo (boca mexendo). No fim dela, os dois voltam a caminhar e a câmera sobe por cima dos telhados; a cidade acende as luzes do anoitecer. | Plano médio e grua subindo. |
| 74 | 156,40–160,50 | 4,1 | "FIM DA MINISSÉRIE." | Cartão "FIM DA MINISSÉRIE" e "MODO CURIOSO" sobre a cidade ao anoitecer. | Escurecer. |

### Resumo das durações
| Sequência | Tempo | Duração | Planos |
|---|---|---|---|
| 1. A pergunta | 0,0–13,7 | 13,7 s | 7 |
| 2. A revelação | 13,7–21,2 | 7,5 s | 3 |
| 3. A lembrança do Rafael | 21,2–40,2 | 19,0 s | 8 |
| 4. O segredo | 40,2–61,3 | 21,1 s | 10 |
| 5. "Foi planejado?" | 61,3–72,7 | 11,4 s | 5 |
| 6. A outra visão | 72,7–94,2 | 21,5 s | 13 |
| 7. Controlar tudo | 94,2–108,5 | 14,3 s | 6 |
| 8. A escolha e a descida | 108,5–125,4 | 16,9 s | 10 |
| 9. A cidade salva | 125,4–127,3 | 1,9 s | 1 |
| 10. O poder desaparece | 127,3–142,2 | 14,9 s | 5 |
| 11. O final | 142,2–160,5 | 18,3 s | 6 |
| **Total** | | **160,5 s** | **74** |


**Rajadas e respiros:**
- **Rajadas:** o acidente (22–23); as explosões e os apagões (41–43); o desligamento (59–62). A revelação do eu do futuro (44–45) funciona como rajada curta.
- **Respiros:** 08, 19, 33, 52, 68, 69 e 73.

## Os momentos pedidos pelo diretor
- **A cidade em perigo** (36, 38, 42, 43, 52, 56): explosões controladas na visão, fumaça, fogo laranja e luz dramática; apagões bairro por bairro. No presente:
  - o chão treme;
  - semáforos e letreiros apagam;
  - sai vapor do bueiro;
  - um transformador solta faíscas;
  - gente corre.
- **Desligar a máquina com tensão e movimento** (56–62):
  - correria;
  - a tampa forçada com esforço;
  - a descida pela escada;
  - a rajada de 4 planos com alavanca, válvula, o núcleo rachando em vermelho, o alarme e as mãos juntas;
  - o núcleo implode;
  - um silêncio curto.
- **O poder desaparecendo** (64–68), em três provas visuais:
  - o brilho sai do olho no reflexo da vitrine;
  - o anel do toque tenta abrir e se desfaz;
  - o relógio vira um relógio comum de ponteiros, e as partículas sobem para o céu.
- **Final emocionante e cinematográfico** (69–74): o sorriso tranquilo e a caminhada com o amigo no pôr do sol. **O Matheus diz a frase final ao Rafael, na tela** (boca mexendo). Depois a câmera sobe por cima da cidade acendendo as luzes e entra o cartão "FIM DA MINISSÉRIE".

## Planos de susto (olho arregalado permitido só nestes)
23 (a criança e os faróis), 29 ("ficou assustado") e 46 ("entendeu tudo"). O Matheus do futuro e a pessoa misteriosa nunca arregalam o olho, e o rosto da pessoa misteriosa nem aparece. Fora desses planos, o QA `olho_branco_so_susto` reprova.

## Som
- **Trilha procedural**, a mesma família dos EPs 1 a 3:
  - pulso grave de suspense na conversa;
  - **caixinha de música em âmbar** nas lembranças: suave e um pouco desafinada, como memória;
  - zumbido grave da máquina, que sobe de tom com a sobrecarga;
  - percussão crescente no desligamento;
  - **silêncio de meio segundo** quando o núcleo implode (só a voz);
  - **tema final quente** (piano e cordas procedurais, em tom maior), do "A cidade foi salva!" até o cartão. Ele fecha a minissérie, sem nota de suspense no fim.
- **Efeitos baixos**, por baixo da voz:
  - o burburinho da manhã;
  - chuva e freada de carro na lembrança;
  - "tilintar" do toque;
  - zumbido elétrico, faíscas, alarme e giroflex;
  - a tampa de ferro abrindo;
  - passos na escada de metal;
  - a alavanca travando;
  - o estrondo abafado da implosão;
  - as pessoas comemorando;
  - o tique-taque do relógio comum (plano 68).
- **Mixagem:** a trilha fica no mínimo 10 dB abaixo da voz. Master em torno de −15,5 LUFS, sem limitador, com a expressividade medida.

## Continuidade e encerramento (sem gancho para um quinto episódio)
- **Começa exatamente onde o EP3 parou:** o centro de manhã, o Rafael com o sorriso estranho e a pergunta.
- **Tudo o que ficou aberto é respondido com o que o roteiro diz:**
  - como o Rafael sabia: ele já passou por isso e recebeu a missão;
  - de onde veio o poder: o acidente na infância;
  - a cidade destruída e as explosões dos EPs 2 e 3: a máquina, ligada pelo Matheus do futuro;
  - o Matheus do futuro: ele tentou controlar tudo;
  - o relógio: ele vira um relógio comum.
- **A pessoa misteriosa:** é a mesma figura de capuz nas duas lembranças, porque o roteiro diz "uma pessoa misteriosa" e "uma pessoa desconhecida". **Ela não volta no final** e não há nenhum detalhe novo sobre ela, para não abrir um mistério novo.
- **Não há nada que sugira continuação:** sem brilho escondido nos olhos, sem relógio piscando depois que o poder acaba, sem sombra nem silhueta nova. O último som é o tema quente; a última imagem, o cartão "FIM DA MINISSÉRIE".
- **O Matheus do futuro e a cidade destruída** aparecem só dentro da visão. Depois que a máquina é desligada, esse futuro deixa de existir e não volta.

## Decisões para o diretor
1. **O final.** Você pediu "terminar na parte em que ele fala: onde o futuro não foi feito para ser controlado". Proponho **A** (recomendado):
   - **A:** o próprio Matheus diz na tela, ao Rafael, as duas frases finais ("…o futuro não existe para ser controlado… ele existe para ser construído através das nossas escolhas"), com a boca mexendo. A câmera sobe pela cidade e entra o cartão "FIM DA MINISSÉRIE". O roteiro inteiro fica.
   - **B:** o vídeo termina logo depois de "…para ser controlado…" (cerca de 152,5 s), com o cartão na tela. A frase "Ele existe para ser construído…" e o "FIM DA MINISSÉRIE" falado ficariam de fora, o que vai contra a regra de seguir o roteiro inteiro. Só faço assim se você pedir.
   - O roteiro gravado diz "**não existe** para ser controlado"; a sua mensagem diz "não foi feito". O vídeo segue o áudio gravado.
2. **Matheus criança** (PROPOSTA, folhas `elenco_matheus_crianca_vistas.jpg` e `elenco_ep04_rostos.jpg`): o mesmo topete, rosto e camiseta vinho, em pequeno. Aprova?
3. **A pessoa misteriosa** (PROPOSTA, `elenco_misterio_vistas.jpg`): capuz fundo, rosto nunca mostrado, sempre em contraluz, a mesma figura nas duas lembranças. Aprova? Prefere que sejam duas pessoas diferentes?
4. **O Rafael na lembrança de "alguns anos antes":** proponho o **mesmo visual de hoje**, seguindo a regra "Rafael idêntico", com o rótulo "ALGUNS ANOS ANTES" para marcar o tempo. Prefere uma versão um pouco mais nova (mais baixo e com o mesmo rosto)?
5. **A lembrança em âmbar sem moldura**, diferente da visão do futuro (oval ciano). Aprova essa linguagem?
6. **O acidente da criança:** à noite, na chuva, na rua do banco, correndo atrás de uma bola; a figura congela o tempo e puxa a criança. O roteiro só diz "um acidente misterioso ainda criança". Aprova?
7. **A máquina** (prévia `cenario_maquina_previa.jpg`) e **a entrada secreta** como uma tampa de serviço na calçada do centro. Aprova o desenho?
8. **A cidade em perigo no presente, de dia:** tremor, apagão de semáforos e letreiros, vapor e faíscas. As explosões grandes ficam só na visão, porque o roteiro diz que a explosão foi evitada.
9. **Duração:** cerca de 160,5 s, porque a narração tem 158 s. Nada do roteiro é cortado.
