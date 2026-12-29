# EP13 "E se o Brasil ficasse 30 dias sem água?" (título provisório): planejamento

**PROPOSTA para aprovação do diretor (17/12/2026). Nada foi renderizado.**

## Base
- **Roteiro:** o texto do diretor, integral e na ordem (`producoes/ep13_sem_agua/narracao_texto.txt`). Nada foi resumido, removido nem inventado na fala.
- **Narração:** a voz do diretor (MiniMax Audio), tratada no padrão expressivo + emoção dirigida em `narracao/edicoes/ep13_sem_agua_narracao/`.
  - Duração 161,0 s, −19 LUFS, QA 15/15.
  - As duas exclamações do roteiro não estão entre aspas, por isso foram marcadas à mão:
    - "e não sair absolutamente nada!" subiu de +0,9 para +2,1 dB;
    - "e nada!" já vinha com +4,5 dB e ficou com +3,6 dB.
  - Pausas: 18 ajustes por intenção. A pausa de "Mas passam três dias..." vai até 0,68 s; as pausas sem pontuação no meio das listas ficam em 0,12 s.
  - O Whisper escreveu "caminhões pipa", "15" e "em canada", mas o áudio diz o roteiro. Só a transcrição difere; o áudio não foi mexido.
  - **Áudio não ouvido.**
- **Duração do vídeo:** ~163 s (161 s de narração e 2 s segurando a pergunta final). Passa dos 120 s do formato principal porque o roteiro foi mantido inteiro.
- **Padrão de produção (tudo aprovado):**
  - `ELENCO=v2 ATUACAO=natural LUZ=ref`;
  - rosto v24 chamativo e acabamento HD (manga de 70 %, camiseta maior, tênis por personagem);
  - mãos naturais com `MN.vivo`;
  - lente cinematográfica;
  - aproximações de câmera por ênfase sem corte; câmera e rosto sem tremor.
- **Decupagem:** 88 planos, mediana de 1,7 s (≈32 cortes/min, como as referências). Tem 21 planos curtos (< 1,2 s), em rajadas nas listas do roteiro, alternados com planos de respiro. A fonte das tabelas é `codigo/decupagem_ep13.py`.
- **Gancho:** o 1º corte cai em 0,90 s (nos episódios anteriores o QA reprovou cortes em 2,0–2,3 s).

**Decisão do diretor (18/12/2026): o protagonista é o Caio (opção B).** O figurante de camiseta verde troca de cor neste episódio. A Bia fica no repositório, sem uso.

## Elenco: protagonista novo (pedido do diretor em 18/12/2026: "Fazer com outro personagem principal")
Há duas opções novas para o "tu" do episódio, em `personagens/elenco_v2/elenco_ep13.py` (PROPOSTA). As duas seguem o padrão aprovado dos próximos episódios: rosto v24 chamativo, acabamento HD, manga de 70 %, camiseta maior e tênis próprio com marca só em símbolo. Folhas em `planejamento/elenco_*.jpg` (`codigo/folha_elenco_ep13.py`).

- **Opção A: Bia** (`elenco_bia_vistas.jpg`, `elenco_bia_rostos.jpg`)
  - ~18 anos, 1,64 m, 6,1 cabeças, pele morena.
  - Cabelo castanho-escuro puxado num **rabo de cavalo alto** (cabelo novo `rabo_alto`).
  - Camiseta **azul-água** "Modo Curioso": o azul liga ao tema e salta na luz quente e seca do episódio.
  - Calça preta e tênis de cano alto branco com detalhe azul e a seta.
- **Opção B: Caio** (`elenco_caio_vistas.jpg`, `elenco_caio_rostos.jpg`)
  - ~17 anos, 1,73 m, 6,2 cabeças, pele clara.
  - **Cabelo castanho ondulado** com a franja caindo na testa (cabelo novo `ondulado`; o volume foi baixado para não ficar espetado).
  - Camiseta **verde-garrafa** "Modo Curioso", jeans e tênis de skate preto com detalhe amarelo e o hexágono.
- **Escala** (`elenco_escala.jpg`): as duas opções ao lado dos figurantes da minissérie.
  - Se for a Bia, o figurante de camiseta azul troca de cor neste episódio, para ela não se confundir na fila.
  - Se for o Caio, o mesmo vale para o figurante de camiseta verde.
- **Figurantes:** os moradores da minissérie, com cabelo, barba e óculos variados. Fazem os vizinhos, a fila, os clientes do mercado, o motorista do caminhão-pipa e o funcionário do hospital.
  - No figurante de camiseta creme a estampa fica fraca: ele fica só ao fundo.
- Nas tabelas abaixo, "o protagonista" é o Caio.

## Fio condutor: o contador de dias
Um calendário de parede na casa do protagonista marca a passagem do tempo do roteiro: DIA 1, DIA 3, DIA 5, DIA 7, DIA 15 e DIA 30. A cada salto:
- a folha voa;
- os dias que passaram ficam riscados de caneta;
- a luz fica mais quente e seca.

O mesmo contador volta no fim, como "30 DIAS?", ao lado da pergunta. Só esse contador marca o tempo, sempre do mesmo jeito.

A cor do episódio também conta o tempo: no dia 1 é a manhã normal (`LUZ=ref`); a cada salto a grade fica mais quente e mais seca, com poeira no ar; a fala final volta para a luz limpa.

## Cenários
**Reaproveitados**, já em cache: as placas são achadas pelo mapa fixo `placas_*.json`, porque componente novo muda a chave do cache.
- Quarto do EP09 (`QUA_a`, `QUA_b`): acordar e o celular.
- Banheiro do EP09 (`BAN_a/b/c`): espelho, pia e box.
- Rua da E6 com os sobrados do EP08: cones, vizinhos, caixas d'água, a fila e o caminhão-pipa.
- Centro da minissérie (`CEN_*`): o plano geral, a cidade seca, o semáforo e o ônibus parando.
- Mapa 2.5D do Brasil do EP03 (`mapa_ep03.py`): o Brasil passa de azul a marrom-seco.

**Novos**, num kit novo `cenografia/componentes/agua_ep13.py`; nenhum componente existente é alterado:
- **Banheiro com vaso sanitário de caixa acoplada** (o do EP09 não tem) e com balde, caneca e bacia. Câmeras novas: `BAN13_pia` (close da torneira), `BAN13_vaso` e `BAN13_box`.
- **Supermercado:**
  - corredor de gôndolas vazias com etiquetas de preço, plástico de fardo rasgado, placas suspensas ("ÁGUA"), carrinhos, piso vinílico e luz fluorescente fria;
  - a porta automática na entrada;
  - placas `MER_entrada`, `MER_corredor`, `MER_vazio` e `MER_preco`.
- **Caminhão-pipa genérico:** cabine sem marca, tanque branco com faixa azul e "ÁGUA POTÁVEL", mangueira e registro.
- **Fachadas de escola e de hospital** em lotes da rua da E6:
  - escola com portão acorrentado e cartaz "AULAS SUSPENSAS";
  - hospital com cruz verde, fila na porta e aviso "ATENDIMENTO REDUZIDO";
  - restaurante do centro com porta de aço e placa "FECHADO".
- **Campo seco:**
  - milharal seco até o horizonte, barro rachado, cerca e açude quase vazio;
  - gado magro só em silhueta, ao longe (tom sério);
  - placas `CAMPO_geral`, `CAMPO_chao` e `CAMPO_acude`.
- **Casa do protagonista nos dias 15–30:** a sala do EP02/EP08 com bacias pelo chão, garrafas PET enfileiradas e um degrau da porta para ele sentar de perfil.

**Inserts 2D**, em `codigo/graficos_ep13.py`:
- o contador de dias;
- a caixa d'água em corte;
- a rede de canos esvaziando;
- o celular (notícia e saldo);
- a nota de dinheiro genérica, desenho nosso sem efígie real;
- as etiquetas de preço;
- a garrafa na vitrine dourada;
- a gota com a rede (alimentos, hospitais, energia e indústria);
- a Terra.

Os inserts usam fundo azul-marinho com bokeh, como nas referências. Nenhuma marca de terceiros aparece. O app de notícias e o banco são genéricos. A marca dentro do cenário, onde houver, é exatamente "MODO CURIOSO".

## Planejamento plano a plano

### Sequência 1. A torneira seca (gancho) (0,00–7,50 s · 7,5 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 01 | 0,00–0,90 | 0,9 | "Imagina…" | Super close: o olho do protagonista abre na cama; sol da manhã pela persiana (quarto do EP09). | Push-in. |
| 02 | 0,90–1,62 | 0,7 | "…acordar amanhã," | O protagonista, de PERFIL, senta na beira da cama, espreguiça e boceja. | Pull-out curto. |
| 03 | 1,62–2,85 | 1,2 | "…ir até o banheiro," | Banheiro: o protagonista entra de perfil, coçando a cabeça, escova de dentes na mão. | Travelling acompanhando. |
| 04 | 2,85–3,75 | 0,9 | "…abrir a torneira…" | Por cima do ombro, no espelho: a mão do protagonista gira o registro da pia (mão do próprio lado). | Push-in. |
| 05 | 3,75–5,00 | 1,2 | "…para escovar os dentes..." | Insert da pia: a escova com pasta parada debaixo da bica, esperando. | Push-in lento (suspense). |
| 06 | 5,00–5,60 | 0,6 | "e não sair…" | **Rajada 1:** da bica sai só um sopro de ar; uma gota pendurada treme e não cai. | Crash-zoom. |
| 07 | 5,60–6,38 | 0,8 | "…absolutamente…" | **Rajada 2:** a mão gira o registro até o fim; o cano dá um estalo seco. | Corte seco. |
| 08 | 6,38–7,50 | 1,1 | "…nada!" | Close do protagonista (**susto**): a escova parada na boca. | Tremida leve. |

### Sequência 2. A notícia (7,50–22,80 s · 15,3 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 09 | 7,50–9,40 | 1,9 | "No começo, tu pensa que é só uma manutenção…" | O protagonista dá de ombros ("neutro"), larga a escova no copo e vai à janela do banheiro. | Plano médio, arco curto. |
| 10 | 9,40–10,75 | 1,3 | "…no bairro." | Rua da E6 de manhã: cones laranja e um cavalete na esquina; um vizinho abre a torneira do jardim e nada sai. | Pan lento. |
| 11 | 10,75–12,60 | 1,8 | "Mas aí pega o celular…" | Quarto: o protagonista sentado de PERFIL na beira da cama pega o celular (pega certa, polegar na tela) e o ergue ao lado do rosto. | Push-in. |
| 12 | 12,60–13,60 | 1,0 | "…e descobre uma notícia…" | Por cima do ombro: a tela mostra uma manchete genérica de app de notícias ("CRISE DE ABASTECIMENTO"). | Crash-zoom na manchete. |
| 13 | 13,60–15,05 | 1,5 | "…assustadora:" | Close do protagonista ("preocupacao"); a luz da tela no rosto. | Push-in lento. |
| 14 | 15,05–17,20 | 2,1 | "…o Brasil inteiro está enfrentando…" | Mapa 2.5D do Brasil (do EP03): as regiões passam de azul para marrom-seco, uma a uma. | Pull-out. |
| 15 | 17,20–19,00 | 1,8 | "…uma crise de abastecimento." | Insert azul-marinho: a rede de canos sob uma cidade; a água para de correr nos canos, trecho a trecho. | Travelling ao longo dos canos. |
| 16 | 19,00–21,20 | 2,2 | "Não existe água chegando às casas…" | Rua da E6 vista do alto: as caixas d'água nos telhados; o nível de uma delas (em corte) no fundo. | Tilt para baixo. |
| 17 | 21,20–22,80 | 1,6 | "…de milhões de pessoas." | Plano geral do centro (da minissérie) de manhã; rótulo "MILHÕES DE PESSOAS SEM ÁGUA". | Pull-out amplo. |

### Sequência 3. Dia 1 e dia 3 (22,80–31,70 s · 8,9 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 18 | 22,80–23,90 | 1,1 | "No primeiro dia," | Insert do **contador de dias**: o calendário de parede vira para "DIA 1" (fio condutor do episódio). | Push-in curto. |
| 19 | 23,90–25,45 | 1,6 | "…todo mundo fica tranquilo." | Rua: vizinhos conversando na calçada, um de xícara na mão, outro rindo (tempos desencontrados); o protagonista passa de perfil. | Travelling lateral. |
| 20 | 25,45–27,75 | 2,3 | "Afinal, deve voltar logo, né?" | O protagonista no portão, de 3/4, dá de ombros com um meio sorriso e olha a caixa d'água. | Push-in. |
| 21 | 27,75–28,85 | 1,1 | "Mas passam…" | Contador: a folha voa, DIA 2, DIA 3 (a luz da janela muda de tarde para manhã). | Corte seco. |
| 22 | 28,85–30,45 | 1,6 | "…três dias..." | Banheiro: o protagonista de novo diante da pia; abre a torneira devagar, esperançoso (pausa dramática de 0,68 s). | Push-in lento. |
| 23 | 30,45–31,70 | 1,2 | "…e nada!" | Insert da bica seca: o sopro de ar levanta um fiapo de poeira; a cabeça do protagonista cai de lado ("aflito"). | Crash-zoom. |

### Sequência 4. O supermercado (31,70–40,00 s · 8,3 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 24 | 31,70–32,85 | 1,2 | "Tu vai ao supermercado…" | Supermercado (cenário novo): o protagonista entra apressado pela porta automática, de perfil. | Travelling. |
| 25 | 32,85–34,40 | 1,5 | "…comprar algumas garrafas," | Corredor com a placa suspensa "ÁGUA": o protagonista anda de costas em direção a ela (passo em profundidade). | Push-in. |
| 26 | 34,40–36,05 | 1,6 | "…mas encontra as prateleiras…" | Revelação: as gôndolas vazias, só etiquetas de preço e o plástico rasgado de um fardo. | Pan pela gôndola. |
| 27 | 36,05–38,00 | 2,0 | "…completamente vazias." | Close do protagonista ("preocupacao") olhando de cima a baixo das prateleiras. | Push-in curto. |
| 28 | 38,00–40,00 | 2,0 | "Todo mundo teve a mesma ideia." | Plano aberto: carrinhos lotados de garrafas passam pelo corredor (figurantes, velocidades diferentes); o último fardo é levado na frente dele. | Pan acompanhando. |

### Sequência 5. Dia 5: cada gota (40,00–54,35 s · 14,4 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 29 | 40,00–41,05 | 1,0 | "No quinto dia," | Contador: "DIA 5"; o calendário já tem riscos de caneta nos dias anteriores. | Push-in curto. |
| 30 | 41,05–43,60 | 2,6 | "…tomar banho começa a virar um luxo." | Box do chuveiro: o chuveiro seco; no chão, um balde pequeno com um dedo de água e uma caneca; o protagonista (vestido, toalha no ombro) olha o balde. Um brilho dourado passa pela caneca. | Tilt do chuveiro ao balde. |
| 31 | 43,60–46,65 | 3,0 | "As pessoas passam a economizar cada gota." | Macro: uma gota escorre da caneca para uma bacia; a câmera desacelera com ela. | Câmera lenta, push-in. |
| 32 | 46,65–48,00 | 1,4 | "Restaurantes fecham," | **Rajada 1:** centro: a porta de aço de um restaurante desce; placa "FECHADO". | Corte seco, tilt para baixo. |
| 33 | 48,00–49,70 | 1,7 | "…escolas suspendem as aulas…" | **Rajada 2:** fachada de escola com o portão acorrentado e o cartaz "AULAS SUSPENSAS". | Corte seco, push-in. |
| 34 | 49,70–50,75 | 1,0 | "…e até os hospitais…" | **Rajada 3:** fachada de hospital (cruz verde), fila na porta. | Corte seco. |
| 35 | 50,75–54,35 | 3,6 | "…começam a enfrentar dificuldades…" | Na porta do hospital: um funcionário de jaleco descarrega galões de uma caminhonete; aviso "ATENDIMENTO REDUZIDO". | Push-in lento. |

### Sequência 6. A descarga (54,35–60,50 s · 6,1 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 36 | 54,35–57,30 | 2,9 | "E aquela descarga que tu dava sem pensar duas vezes?" | Lembrança rápida (cor mais clara e saturada, borda suave): o protagonista aperta a descarga sem olhar, distraído com o celular; a água desce. | Fusão curta, push-in. |
| 37 | 57,30–59,40 | 2,1 | "Agora tu precisa pensar muito bem…" | Hoje: o protagonista diante do vaso, de 3/4, a mão parada sobre o botão, olhos apertados ("pensativo"), uma gota de suor. | Aproximação de ênfase (×3,6). |
| 38 | 59,40–60,50 | 1,1 | "…antes de apertar." | Insert: o dedo encosta no botão e recua; a caixa acoplada em corte mostra quase nada de água. (gag) | Corte seco. |

### Sequência 7. Dia 7: caminhões-pipa e filas (60,50–73,40 s · 12,9 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 39 | 60,50–61,70 | 1,2 | "Uma semana depois," | Contador: "DIA 7". | Push-in curto. |
| 40 | 61,70–63,45 | 1,8 | "…caminhões-pipa começam…" | Rua: um caminhão-pipa genérico (tanque branco, faixa azul, "ÁGUA POTÁVEL") entra na rua levantando poeira. | Câmera baixa, travelling. |
| 41 | 63,45–65,05 | 1,6 | "…a abastecer os bairros." | O motorista abre o registro; a mangueira enche um balde, a água espirra brilhando. | Push-in. |
| 42 | 65,05–66,75 | 1,7 | "Filas enormes…" | Do alto: a fila dobra a esquina, gente com baldes e galões. | Grua subindo. |
| 43 | 66,75–67,95 | 1,2 | "…se formam nas ruas." | O protagonista chega ao fim da fila, de perfil, com dois galões vazios; solta o ar. | Travelling lateral. |
| 44 | 67,95–69,85 | 1,9 | "Pessoas carregam baldes," | **Rajada 1:** mãos segurando baldes (pega certa na alça). | Corte seco. |
| 45 | 69,85–70,55 | 0,7 | "…galões…" | **Rajada 2:** um vizinho com o galão no ombro passa pela câmera. | Chicote curto. |
| 46 | 70,55–73,40 | 2,9 | "…e qualquer recipiente que possa guardar água." | **Gag:** na fila, um senhor com uma panela, uma moça com uma banheirinha de bebê, um menino com um vaso de planta vazio. | Pan ao longo da fila. |

### Sequência 8. O dinheiro (73,40–84,85 s · 11,4 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 47 | 73,40–75,00 | 1,6 | "E o mais assustador é que o dinheiro…" | Na fila, o protagonista olha o celular ("preocupacao"); o vento passa. | Push-in. |
| 48 | 75,00–77,20 | 2,2 | "…começa a perder importância." | Uma nota de dinheiro genérica (desenho nosso, sem efígie real) rola pela sarjeta seca; as pessoas passam por cima com os baldes, ninguém pega. | Câmera rente ao chão. |
| 49 | 77,20–79,45 | 2,2 | "Porque tu pode ter milhões na conta," | Insert do celular: app de banco genérico com o saldo "R$ 1.000.000,00" (ilustrativo). | Crash-zoom no número. |
| 50 | 79,45–82,05 | 2,6 | "…mas, se não tiver água para beber," | O protagonista, de 3/4, vira a garrafa vazia na boca; nada cai ("aflito"). | Push-in. |
| 51 | 82,05–84,85 | 2,8 | "…esses milhões não vão resolver muita coisa." | Por cima do ombro do motorista: o protagonista mostra o celular; o motorista balança a cabeça e aponta o fim da fila. | Push-in sobre o ombro. |

### Sequência 9. Dia 15: a comida (84,85–100,20 s · 15,4 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 52 | 84,85–86,55 | 1,7 | "Depois de quinze dias," | Contador: "DIA 15"; o papel do calendário já amarelado pela luz quente. | Push-in curto. |
| 53 | 86,55–88,80 | 2,2 | "…a situação fica ainda pior." | Rua mais seca: plantas murchas, poeira no ar, céu alaranjado; o protagonista de costas com o galão vazio. | Pull-out lento. |
| 54 | 88,80–91,45 | 2,7 | "A produção de alimentos começa a ser afetada." | Campo (cenário novo): milharal seco até o horizonte, cerca, um açude quase vazio. | Tilt para baixo. |
| 55 | 91,45–93,05 | 1,6 | "Plantações secam," | Close do chão: a rachadura cresce no barro; uma folha de milho murcha e cai. | Push-in. |
| 56 | 93,05–93,95 | 0,9 | "…animais sofrem…" | Ao longe, gado magro em silhueta perto do açude seco (tom sério, nada gráfico). | Câmera baixa, push-in lento. |
| 57 | 93,95–96,35 | 2,4 | "…e os preços dos alimentos disparam." | Supermercado: a etiqueta de preço troca R$ 4,99 → R$ 19,90 → R$ 39,90 (ilustrativo), seta vermelha subindo. | Crash-zoom. |
| 58 | 96,35–98,45 | 2,1 | "A água potável passa a ser tratada…" | A última garrafa d'água numa prateleira vazia; uma mão se aproxima com cuidado. | Push-in lento. |
| 59 | 98,45–100,20 | 1,8 | "…como ouro." | A garrafa numa vitrine com cadeado, luz dourada e brilho; a mão a segura como joia. | Arco lento. |

### Sequência 10. Dia 30: o Brasil (100,20–117,45 s · 17,2 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 60 | 100,20–101,60 | 1,4 | "E depois de um mês," | Contador: "DIA 30"; o calendário inteiro riscado. | Push-in curto. |
| 61 | 101,60–104,55 | 3,0 | "…o Brasil que tu conhece já não é mais o mesmo." | Mapa 2.5D do Brasil todo seco, os rios apagados. | Pull-out. |
| 62 | 104,55–107,05 | 2,5 | "Cidades inteiras enfrentam dificuldades." | O centro seco: lojas fechadas, poeira, uma fila na esquina. | Grua. |
| 63 | 107,05–110,30 | 3,2 | "As pessoas precisam mudar completamente seus hábitos." | Casa do protagonista: bacias espalhadas pelo chão, garrafas PET cheias enfileiradas; ele passa com um balde. | Pull-out. |
| 64 | 110,30–111,65 | 1,4 | "Lavar roupa," | **Rajada 1:** o protagonista esfrega a camiseta numa bacia rasa. | Corte seco. |
| 65 | 111,65–112,65 | 1,0 | "…cozinhar," | **Rajada 2:** uma panela com um dedo de água no fogão. | Corte seco. |
| 66 | 112,65–113,75 | 1,1 | "…tomar banho…" | **Rajada 3:** a caneca sobre o balde no box. | Corte seco. |
| 67 | 113,75–115,10 | 1,3 | "…e até escovar os dentes…" | **Rajada 4:** no espelho, o protagonista escova os dentes com um copinho de água. | Corte seco. |
| 68 | 115,10–117,45 | 2,4 | "…se tornam desafios diários." | O protagonista senta no degrau da porta, de PERFIL, e enxuga a testa ("exausto"). | Pull-out. |

### Sequência 11. A parte mais assustadora (117,45–138,85 s · 21,4 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 69 | 117,45–120,35 | 2,9 | "E sabe qual seria a parte mais assustadora?" | Close do protagonista olhando para a câmera ("preocupacao"); a luz cai e a vinheta fecha. | Aproximação de ênfase (×3,6). |
| 70 | 120,35–122,95 | 2,6 | "A água não é apenas algo que sai da torneira." | Insert em fundo azul-marinho: a torneira; uma gota sai e fica parada no ar. | Push-in até a gota. |
| 71 | 122,95–125,40 | 2,5 | "Ela está por trás de praticamente tudo…" | A câmera atravessa a gota: dentro dela, linhas de cano se espalham como raízes até as bordas do quadro. | Mergulho. |
| 72 | 125,40–127,30 | 1,9 | "…que mantém nossa sociedade funcionando:" | Pull-out: os canos acendem e desenham uma cidade inteira por dentro da gota. | Pull-out. |
| 73 | 127,30–128,25 | 1,0 | "…alimentos," | **Rajada 1:** na ponta de um cano, uma espiga de milho acende. | Corte seco. |
| 74 | 128,25–129,10 | 0,8 | "…hospitais," | **Rajada 2:** uma cruz de hospital acende. | Corte seco. |
| 75 | 129,10–129,65 | 0,6 | "…energia…" | **Rajada 3:** uma barragem com turbina; um raio sobe pelo fio. | Corte seco. |
| 76 | 129,65–130,65 | 1,0 | "…e indústria." | **Rajada 4:** uma fábrica com engrenagem girando; pull-out mostra os quatro ligados à gota. | Pull-out. |
| 77 | 130,65–134,25 | 3,6 | "Sem água, não é apenas o banho que acaba..." | A gota esvazia; os canos apagam de dentro para fora e os quatro ícones se apagam, um por um. | Push-in lento. |
| 78 | 134,25–136,75 | 2,5 | "…é praticamente a vida como conhecemos…" | O centro ainda em movimento: figurantes andando, um ônibus passando, o semáforo trocando (tudo em tom seco). | Travelling lento. |
| 79 | 136,75–138,85 | 2,1 | "…que começa a parar." | O semáforo apaga, o ônibus para, os figurantes param; a câmera desacelera até a imagem congelar. | Pull-out até parar. |

### Sequência 12. O recado e a pergunta (138,85–163,00 s · 24,2 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 80 | 138,85–141,15 | 2,3 | "Então, da próxima vez que tu abrir uma torneira…" | Fusão para a luz normal: o protagonista, no banheiro claro, abre a torneira e a água sai ("sorriso", alívio). | Fusão, push-in. |
| 81 | 141,15–142,60 | 1,4 | "…e sair água normalmente," | Macro: a água escorrendo pela mão, com brilho. | Câmera lenta. |
| 82 | 142,60–144,05 | 1,5 | "…lembra de uma coisa:" | O protagonista olha para a câmera e ergue um dedo (do próprio lado). | Push-in. |
| 83 | 144,05–145,85 | 1,8 | "Talvez tu esteja desperdiçando…" | O protagonista escovando com a torneira aberta, a água correndo à toa; ele repara e para. | Plano médio. |
| 84 | 145,85–148,28 | 2,4 | "…justamente um dos recursos mais valiosos…" | Ele fecha a torneira; a última gota fica pendurada e brilha como diamante. | Push-in até a gota. |
| 85 | 148,28–150,05 | 1,8 | "…que existem no planeta." | Insert: a Terra no espaço, azul. | Pull-out. |
| 86 | 150,05–153,05 | 3,0 | "Porque dinheiro pode acabar e ser recuperado..." | A nota de dinheiro da sarjeta sobe ao vento e volta a uma carteira; um cofrinho enche de moedas. | Câmera acompanhando a nota. |
| 87 | 153,05–156,45 | 3,4 | "Mas sem água, ninguém consegue sobreviver." | Uma gota cai em câmera lenta sobre o barro rachado; a trilha para. | Push-in lento. |
| 88 | 156,45–163,00 | 6,6 | "E aí, tu conseguiria passar 30 dias sem água encanada?" | Close do protagonista olhando para a câmera, sobrancelha erguida ("curioso"); o contador "30 DIAS" aparece ao lado com um ponto de interrogação e fica até o fim. | Push-in lento; segura 2 s no fim. |

### Resumo das durações
| Sequência | Tempo | Duração | Planos |
|---|---|---|---|
| 1. A torneira seca (gancho) | 0,0–7,5 | 7,5 s | 8 |
| 2. A notícia | 7,5–22,8 | 15,3 s | 9 |
| 3. Dia 1 e dia 3 | 22,8–31,7 | 8,9 s | 6 |
| 4. O supermercado | 31,7–40,0 | 8,3 s | 5 |
| 5. Dia 5: cada gota | 40,0–54,4 | 14,4 s | 7 |
| 6. A descarga | 54,4–60,5 | 6,1 s | 3 |
| 7. Dia 7: caminhões-pipa e filas | 60,5–73,4 | 12,9 s | 8 |
| 8. O dinheiro | 73,4–84,8 | 11,4 s | 5 |
| 9. Dia 15: a comida | 84,8–100,2 | 15,4 s | 8 |
| 10. Dia 30: o Brasil | 100,2–117,5 | 17,2 s | 9 |
| 11. A parte mais assustadora | 117,5–138,8 | 21,4 s | 11 |
| 12. O recado e a pergunta | 138,8–163,0 | 24,2 s | 9 |
| **Total** | | **163,0 s** | **88** |


## Momentos-chave
- **Gancho (0–7,5 s):**
  - a ação começa no 1º segundo (o olho abrindo);
  - a torneira é mostrada antes da palavra "nada";
  - no "nada!" há uma rajada de 3 planos curtos e o único susto do episódio.
- **Pausa dramática de "três dias... e nada!":** a câmera segura no protagonista esperançoso durante os 0,68 s de silêncio, e a bica seca entra exatamente no "e nada!".
- **Listas do roteiro viram rajadas**, cortadas antes de cada palavra-chave, nunca nela:
  - restaurantes, escolas e hospitais;
  - baldes, galões e recipientes;
  - lavar roupa, cozinhar, tomar banho e escovar os dentes;
  - alimentos, hospitais, energia e indústria.
- **Gags físicos** (a cada 10–15 s):
  - a descarga com o dedo que recua;
  - a fila com panela, banheirinha de bebê e vaso de planta;
  - o motorista que aponta o fim da fila para o celular milionário;
  - a garrafa vazia virada na boca.
- **"Parar":** a cidade desacelera até a imagem congelar (134–138 s). A fusão para a luz normal abre o recado final.
- **Final:** é a pergunta do diretor, com o protagonista olhando para a câmera e o contador "30 DIAS?".
  - O roteiro não tem "Segue aí" nem "parte dois". Nada foi acrescentado à fala.
  - Não tem gancho de série; o episódio é independente.

## Planos de susto (olho arregalado permitido só nestes)
- **P08** ("nada!", a torneira seca).

O resto usa "curioso" (descoberta), "preocupacao" (tensão), "aflito" (garrafa vazia, "e nada!") e "exausto" (desafios diários).

## Regras de atuação aplicadas
- **Sentado de corpo inteiro só de PERFIL:** na beira da cama, no degrau da porta.
- **Mãos:** a mão nunca atravessa o apoio, seja a pia, o vaso, a cama, o degrau ou a gôndola. Isso entra no pré-QA (`mao_no_apoio`).
- **Objetos na mão com pega própria:** celular, escova, balde, galão, caneca e garrafa.
  - O celular fica erguido ao lado do rosto, nunca "diante do peito" em 3/4.
  - Balde e galão são segurados pela alça e pesam no braço.
- **Caminhadas:** a vista segue a direção do passo na tela. Agachar ou ir ao chão (encher o balde no chão) só de perfil.
- **Nada robótico:**
  - na fila e no mercado, figurantes com tempos e velocidades desencontrados;
  - olhar antes de mover;
  - o peso troca de pé enquanto esperam;
  - nenhum gesto repetido em sincronia.
- **Pré-QA antes do render:** `ator_no_quadro`, tremor, braço cruzando, cotovelo invertido, `mao_no_apoio` e olho branco só em P08.

## Som
- **Trilha procedural de tensão crescente:**
  - pulso grave e leve, tipo relógio, que acelera a cada salto do contador;
  - instrumentos somem conforme a água some: do dia 1 ao dia 30 ficam cada vez menos camadas;
  - volta a tocar, em Dó maior suave, quando a água volta (138,85 s);
  - para na gota final (153 s) e silencia na pergunta.
- **Ducking** de −12 dB; a voz fica pelo menos 10 dB acima da trilha onde soa.
- **Efeitos baixos:**
  - registro rangendo, sopro de ar no cano e estalo seco;
  - folha do calendário, porta de aço, motor e mangueira do caminhão-pipa, água no balde;
  - murmúrio da fila, gota, ventania seca.
- **Silêncio:** meio segundo antes do "nada!" e na pausa de "três dias...".
- **Master:** −16 LUFS sem limitador; a expressividade é medida no master.

## Decisões para o diretor
1. **Duração de ~163 s** (acima de 120 s) para manter o roteiro inteiro. Pode?
2. ~~Protagonista~~: **decidido, o Caio** (18/12/2026).
3. **Contador de dias** (calendário "DIA 1 → DIA 30") como fio condutor do episódio e da imagem final "30 DIAS?". Aprova?
4. **Números na tela:** o roteiro não traz dados técnicos, então não vou inventar estatística. Na tela entram só:
   - os dias;
   - o saldo "R$ 1.000.000,00" no celular (ilustrativo);
   - as etiquetas R$ 4,99 → R$ 19,90 → R$ 39,90 (ilustrativas).

   Quer acrescentar algum dado real (por exemplo, consumo de água por pessoa por dia)? Só com fonte oficial, e o senhor aprova antes.
5. **Banho:** o protagonista aparece sempre vestido, com o balde, a caneca e a toalha no ombro; o banho é sugerido, nunca mostrado. Ok?
6. **Animais sofrendo:** gado magro em silhueta, ao longe, sem nada gráfico. Ok?
7. **App de notícias e banco:** genéricos ("CRISE DE ABASTECIMENTO"; um app de banco sem marca). Ou o app de notícias leva o nome "MODO CURIOSO"?
8. **Título provisório:** "E se o Brasil ficasse 30 dias sem água?". O senhor tem outro?
