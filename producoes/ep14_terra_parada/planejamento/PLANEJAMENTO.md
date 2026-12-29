# EP14 "E se a Terra parasse de girar de repente?": planejamento

**APROVADO pelo diretor em 29/12/2026 ("Prosseguir"), com as 6 propostas como estão:** leste = direita; carro e boneco de teste genéricos; o próprio Heitor de gorro e cachecol no polo; nenhum cenário 3D novo (mar em mapa 2D); correção da costura da camiseta no acabamento HD; título "E se a Terra parasse de girar de repente?". Protagonista: o **Heitor** ("Pode prosseguir", 29/12/2026).

## Base
- **Roteiro:** o roteiro v1 (`producoes/ep14_terra_parada/roteiro.md`), integral e na ordem; texto exato em `narracao_texto.txt`. Nada foi resumido, removido nem inventado na fala.
- **Narração:** a voz do diretor (MiniMax Audio), tratada no padrão expressivo em `narracao/edicoes/ep14_terra_parada_narracao/`.
  - 103,3 s, −19 LUFS, QA 13/14 (a falha `tom_preservado` é do medidor: o original só com o filtro de 70 Hz dá os mesmos 162,0 Hz).
  - Gravação plana (faixa 2,8 LU): 20 ajustes de pausa por intenção, de 0,12 s no meio das frases a 0,65 s em "Mas o pior vem depois".
  - Os números falados ("mil e quinhentos", "cinquenta", "duzentos", "vinte e quatro", "dois milésimos", "cem") foram conferidos pela energia da voz: os tempos do Whisper batem a ±0,2 s (a lição do EP09 foi verificada).
  - **Áudio não ouvido.**
- **Duração do vídeo:** ~104,8 s (103,3 s de narração e 1,5 s segurando o plano final). Dentro do formato principal de 1–2 min.
- **Padrão de produção (tudo aprovado):**
  - `ELENCO=v2 ATUACAO=natural LUZ=ref`;
  - rosto v24 chamativo e acabamento HD (manga de 70 %, camiseta maior, tênis cano alto vermelho com a lupa, o modelo do Heitor no `TENIS_ELENCO`);
  - mãos naturais com `MN.vivo`; lente cinematográfica (`LC.aplicar`);
  - aproximações de câmera por ênfase sem corte; câmera e rosto sem tremor;
  - voo pelas poses da extensão X2 (aprovada).
- **Decupagem:** 53 planos, mediana de 1,9 s (≈30 cortes/min). 16 planos curtos (< 1,2 s), em rajadas no susto do gancho e na lista "carro, ônibus, árvore", alternados com planos de respiro. Fonte das tabelas: `codigo/decupagem_ep14.py`. Conferido: nenhum corte cai dentro de uma palavra.
- **Gancho:** o 1º corte cai em 1,05 s; a Terra trava aos 5,3 s.

## Elenco
- **Heitor** (elenco v2.1, 1,55 m) no padrão novo dos próximos episódios. Folhas para conferir: `planejamento/elenco_heitor_vistas.jpg` (4 vistas) e `elenco_heitor_rostos.jpg` (neutro, curioso, surpresa, preocupação, aflito, sorriso); código `codigo/folha_elenco_ep14.py`. Nenhum rig aprovado é alterado (cópia pelo `elenco_ms_futuro.carregar`).
  - **Achado na folha:** de PERFIL, o pesponto da barra da camiseta passa um pouco para fora do corpo (uma linha tracejada fina no ar, dos dois lados da cintura). Vem do acabamento HD (linhas 403–404 do `acabamento_hd.py`: a costura vai da borda esquerda à direita da caixa da camiseta, sem recorte pela forma). Proposta: recortar a costura pela forma da camiseta, só isso, com a folha antes × depois. Pela sua autorização de 09/12 ("se for necessário alterar pode alterar"), corrijo antes do render se o senhor aprovar.
- **Figurantes:** os moradores da minissérie (cabelo, barba e óculos variados) nas calçadas do centro, com tempos desencontrados.
- **Personagem do polo** (plano 40): ver a decisão 3.

## Convenção de direção: LESTE = DIREITA DA TELA
A Terra gira para o leste. Quando ela para, tudo que está solto continua para o leste. Para o público ler isso sem explicação, **em todo o episódio o leste fica à direita da tela:**
- o Heitor voa para a direita;
- carro, ônibus, árvore e objetos voam para a direita;
- o vento sopra para a direita;
- no mapa, o Brasil fica à esquerda e a África à direita, e o mar corre para a direita.

Por isso o Heitor anda de PERFIL para a direita na abertura (regra de caminhada: perfil quando o passo é de lado).

## Fio condutor: o sorvete
O sorvete da primeira frase acompanha o episódio:
- pinga na abertura;
- fica parado no ar quando o Heitor sai voando (mostra a inércia de um jeito engraçado);
- derrete nos "seis meses de sol";
- volta novo na mão dele na pergunta final.

## Cenários
**Nenhum cenário 3D novo.** Todas as cenas já existem no repositório. O cache de placas (`.cache/cenografia`) não vem no git e este container é novo, então as placas são renderizadas de novo a partir das receitas que já existem (~6 min cada; ~9 placas + sprites ≈ 1 h de Blender, uma fila só, lição do EP12). O mapa fixo `codigo/placas_ep14.json` guarda nome → pasta do cache para as retomadas:
- **Centro da minissérie** (`CEN_calcada`, `CEN_geral`, `CEN_rua`, `CEN_close`, `CEN_faixa`): a calçada da caminhada, o plano geral do alto, a rua do vento e os closes.
- **Renders novos da mesma cena do centro em dois horários** (`preset` de luz da E1, nada muda no cenário):
  - `CEN_calcada_meio_dia`: sol a pino, sombras curtas (os "seis meses de sol");
  - `CEN_calcada_noite`: noite com estrelas, a mesma câmera, para a fusão dia → noite. Na noite, `sombra_tinta` 0,04 e bloom 0,3 (lição da minissérie).
- **Céu** (`CEN_ceu`, do EP06) com a rua lá embaixo para o voo.
- **Sprites dos voadores** (renders do kit de veículos e de ambientação, como o carro da minissérie): carro, ônibus, árvore com raiz, lixeira, cadeira de bar, bicicleta, placa. Sprite quadrado com `saida=(Pc.W, Pc.H)`.

**Inserts 2D novos** em `codigo/graficos_ep14.py` (fundo azul-marinho com bokeh, como nas referências):
- **a Terra** (a partir do `terra()` do EP13): girando, travando com solavanco, freando com faíscas, o freio minúsculo, o Heitor miniatura sobre o Brasil, o alfinete "VOCÊ ESTÁ AQUI", os polos com "0 km/h", o planetinha do polo e os oceanos escorrendo para os polos no fim;
- velocímetro e rótulos ancorados: "≈ 1.500 km/h", "LESTE →", "> 1.235 km/h", "50 km/h", "× 900", "1.500 km/h", "408 km/h", "× 3,7", "+200 g", "0 km/h", "1 DIA = 1 ANO", "+0,002 s";
- anéis de choque e cone de vapor do voo supersônico;
- carro de teste genérico com boneco de teste (sem marca, sem pessoa);
- barras da rajada (408 × 1.500 km/h);
- **mapa do Atlântico de desenho nosso** (Brasil à esquerda, África à direita): o mar recuando da costa, os barquinhos encalhados, a seta até a África;
- balança de banheiro com o visor "+200 g";
- relógio de 24 h, calendário de 365 folhas, cronômetro e o contador 2026 → 2126;
- ícone de comentário e a etiqueta "PARTE 2".

**Objetos de mão** (com pega própria, fora do rig, no motor do episódio): casquinha de sorvete com duas bolas (pinga e derrete), lanterna e caneca. Nenhuma marca de terceiros. A marca no cenário, onde houver, é exatamente "MODO CURIOSO".

## Números na tela
São só os conferidos no roteiro (tabela "Números na tela" do `roteiro.md`): 1.670 km/h no Equador e ≈ 1.500 km/h no Brasil, o som a 1.235 km/h, × 900 da energia, a rajada recorde de 408 km/h (×3,7), +200 g, 0 km/h nos polos, 1 dia = 1 ano e +2 ms por século. Nada novo foi acrescentado.

## Planejamento plano a plano

### Sequência 1. O sorvete e o freio (gancho) (0,00–6,60 s · 6,6 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 01 | 0,00–1,05 | 1,1 | "Imagina tu…" | Close do Heitor lambendo uma casquinha de sorvete, feliz ("sorriso"); sol da manhã no centro. | Push-in. |
| 02 | 1,05–2,30 | 1,2 | "…andando na rua," | Calçada do centro: o Heitor anda de PERFIL para a direita, sorvete na mão (pega própria); figurantes passando em tempos desencontrados. | Travelling lateral acompanhando. |
| 03 | 2,30–4,01 | 1,7 | "…tomando um sorvete…" | Insert da casquinha: uma gota escorre pela bola e pinga na calçada. | Push-in lento. |
| 04 | 4,01–4,81 | 0,8 | "e, do nada," | Plano geral do centro, do alto: carros, ônibus, gente; tudo normal (respiro antes do susto). | Grua lenta. |
| 05 | 4,81–5,28 | 0,5 | "…a Terra…" | **Rajada 1:** insert: a Terra no espaço girando. | Corte seco. |
| 06 | 5,28–5,61 | 0,3 | "…PARA…" | **Rajada 2:** a Terra trava com um solavanco; quadro de impacto (contorno tremido, linhas de parada). | Crash-zoom + tremida. |
| 07 | 5,61–6,60 | 1,0 | "…de girar." | **Rajada 3:** close do Heitor (**susto**): o sorvete parado a um dedo da boca. | Crash-zoom. |

### Sequência 2. Tu nem sente (6,60–10,70 s · 4,1 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 08 | 6,60–8,55 | 2,0 | "Tu acha que nada ia mudar, né?" | Volta à calçada (chicote de rebobinar): o Heitor dá de ombros ("curioso") e lambe o sorvete de novo. | Chicote, plano médio. |
| 09 | 8,55–10,70 | 2,1 | "Afinal, tu nem sente ela girando." | Insert: a Terra girando devagar; um Heitor miniatura em pé sobre o Brasil, tranquilo, nem percebe. | Arco lento em volta do globo. |

### Sequência 3. A velocidade do chão (10,70–19,10 s · 8,4 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 10 | 10,70–12,70 | 2,0 | "Agora mesmo, aqui no Brasil," | O globo se aproxima do Brasil; um alfinete "VOCÊ ESTÁ AQUI" crava no mapa. | Push-in no globo. |
| 11 | 12,70–14,25 | 1,6 | "…o chão embaixo do teu pé…" | Câmera rente ao chão: o tênis do Heitor (o cano alto com a lupa) pisa a calçada; linhas de movimento sutis no piso. | Câmera baixa, travelling. |
| 12 | 14,25–17,60 | 3,4 | "…está andando a uns mil e quinhentos quilômetros por hora." | Insert do globo: seta curva no Brasil, rótulo "≈ 1.500 km/h" e um velocímetro que sobe até lá. | Push-in no rótulo. |
| 13 | 17,60–19,10 | 1,5 | "E tu vai junto com ele." | Calçada: o Heitor anda; a calçada, ele e a rua inteira deslizam juntos para a direita (seta grande no fundo). | Pull-out lateral. |

### Sequência 4. O chão para, tu não (19,10–32,85 s · 13,8 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 14 | 19,10–21,05 | 1,9 | "Se a Terra freia de uma vez," | Insert: a Terra freia com faíscas e marcas de freio no espaço (cartum). | Tremida curta. |
| 15 | 21,05–22,45 | 1,4 | "…o chão para…" | Close dos pés na calçada: o chão para seco; o quadro congela meio segundo (silêncio, pausa de 0,62 s). | Congela. |
| 16 | 22,45–23,60 | 1,2 | "…mas tu não." | O Heitor tomba para a direita, os pés saem do chão; o sorvete fica parado no ar atrás dele. | Corte seco, câmera fica. |
| 17 | 23,60–25,18 | 1,6 | "Tu sai voando pro leste," | Voo (poses X2): o Heitor de PERFIL, deitado no ar para a direita, roupa e cabelo ao vento; a rua passa lá embaixo; rótulo "LESTE →". | Câmera acompanha no ar. |
| 18 | 25,18–26,75 | 1,6 | "…mais rápido que o som!" | Anéis de choque e cone de vapor em volta dele; rótulo "> 1.235 km/h" (som). | Crash-zoom. |
| 19 | 26,75–29,80 | 3,1 | "É como bater de carro a cinquenta por hora…" | Insert: um carro de teste genérico com um boneco de teste bate numa barreira; rótulo "50 km/h". | Câmera lenta. |
| 20 | 29,80–30,96 | 1,2 | "…só que com quase…" | Barra de energia subindo, com o 50 km/h embaixo. | Push-in. |
| 21 | 30,96–32,85 | 1,9 | "…MIL vezes mais força." | Quadro de impacto: "× 900" cresce e trinca a tela. | Crash-zoom + tremida. |

### Sequência 5. Tudo voa (32,85–38,90 s · 6,0 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 22 | 32,85–33,68 | 0,8 | "E não é só tu." | No ar, o Heitor olha para trás ("aflito"). | Plano médio no ar. |
| 23 | 33,68–34,37 | 0,7 | "Carro," | **Rajada 1:** um carro sai do asfalto e voa para a direita, girando. | Corte seco. |
| 24 | 34,37–35,20 | 0,8 | "…ônibus," | **Rajada 2:** um ônibus voa de lado, para a direita. | Chicote. |
| 25 | 35,20–35,60 | 0,4 | "…árvore," | **Rajada 3:** uma árvore arrancada com raiz e terra. | Corte seco. |
| 26 | 35,60–38,90 | 3,3 | "…tudo que não está bem preso no chão sai disparado." | Plano geral do centro: lixeiras, cadeiras de bar, bicicleta, placas, tudo voando para a direita com poeira; os prédios ficam (presos no chão). | Pull-out amplo. |

### Sequência 6. O vento (38,90–48,70 s · 9,8 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 27 | 38,90–40,52 | 1,6 | "O ar também não para." | Céu: as nuvens disparam para a direita; uma bandeira estica na horizontal. | Pan rápido. |
| 28 | 40,52–43,75 | 3,2 | "Vira um vento de mil e quinhentos quilômetros por hora." | Rua: toldos arrancados, papéis e folhas na horizontal; rótulo "1.500 km/h". | Câmera baixa, tremida leve. |
| 29 | 43,75–48,70 | 5,0 | "Quase QUATRO vezes a rajada mais forte que já mediram no planeta." | Insert: duas barras: "408 km/h, maior rajada já medida" e "1.500 km/h" crescendo até "× 3,7". | Push-in na barra maior. |

### Sequência 7. O mar foge (48,70–56,90 s · 8,2 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 30 | 48,70–49,64 | 0,9 | "E o mar?" | Mapa de desenho nosso: o Atlântico entre o Brasil (esquerda) e a África (direita), mar calmo. | Push-in. |
| 31 | 49,64–53,12 | 3,5 | "Aqui no Brasil, ele faria o contrário do que tu imagina:" | Na costa brasileira, uma onda gigante "esperada" aparece riscada; ponto de interrogação. | Push-in na costa. |
| 32 | 53,12–54,86 | 1,7 | "…ia fugir da praia," | A água recua da costa, uma faixa de areia aparece, barquinhos encalhados. | Câmera rente à costa. |
| 33 | 54,86–56,90 | 2,0 | "…correndo na direção da África." | A massa de água corre para a direita, seta grande até a costa da África. | Pull-out acompanhando a seta. |

### Sequência 8. Duzentos gramas (56,90–63,48 s · 6,6 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 34 | 56,90–61,23 | 4,3 | "Ah, e sem o giro, tu ainda ficaria um pouquinho mais pesado." | O Heitor cai sentado na rua bagunçada, despenteado; uma balança de banheiro desliza até ele e ele sobe nela. | Plano médio, câmera assenta. |
| 35 | 61,23–62,67 | 1,4 | "Uns duzentos gramas…" | Insert da balança: o visor gira e marca "+200 g". | Crash-zoom no visor. |
| 36 | 62,67–63,48 | 0,8 | "…a mais." | Close do Heitor indignado ("aflito") olhando para a câmera (gag). | Corte seco. |

### Sequência 9. Os polos (63,48–72,37 s · 8,9 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 37 | 63,48–65,43 | 2,0 | "Sabe quem ia ficar de boa?" | Close do Heitor erguendo a sobrancelha ("curioso"). | Push-in. |
| 38 | 65,43–68,35 | 2,9 | "Só quem estivesse exatamente em cima do Polo Norte…" | Globo: a câmera sobe até o Polo Norte; rótulo "0 km/h". | Tilt para cima no globo. |
| 39 | 68,35–69,45 | 1,1 | "…ou do Polo Sul." | O globo gira até o Polo Sul; rótulo "0 km/h". | Chicote. |
| 40 | 69,45–72,37 | 2,9 | "Lá, o chão praticamente não se mexe." | Gag do planetinha: no topo do globo, um personagem de gorro sentado de PERFIL numa cadeira de praia no gelo, com uma caneca fumegante, enquanto coisas voam ao redor. | Arco lento. |

### Sequência 10. Um dia de um ano (72,37–85,40 s · 13,0 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 41 | 72,37–74,53 | 2,2 | "Mas o pior vem depois." | Close do Heitor ("preocupacao"); a luz cai e a vinheta fecha. | Aproximação de ênfase (×3,6). |
| 42 | 74,53–78,50 | 4,0 | "Com a Terra parada, um dia não dura mais vinte e quatro horas…" | Insert: relógio de 24 h; os ponteiros giram e travam. | Push-in. |
| 43 | 78,50–80,46 | 2,0 | "…dura um ano inteiro." | Calendário: 365 folhas voam de uma vez; rótulo "1 DIA = 1 ANO". | Pull-out. |
| 44 | 80,46–83,36 | 2,9 | "Seis meses de sol direto na cabeça…" | Centro ao meio-dia, sol a pino parado: ondas de calor, o Heitor suando, o sorvete derrete na mão. | Tilt do sol ao Heitor. |
| 45 | 83,36–85,40 | 2,0 | "…e seis meses de noite." | O mesmo lugar à noite, estrelas; o Heitor de lanterna, tremendo de frio. | Fusão rápida, mesma câmera. |

### Sequência 11. Calma (85,40–94,30 s · 8,9 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 46 | 85,40–86,05 | 0,6 | "Calma:" | A luz normal volta; o Heitor solta o ar, mão no peito. | Fusão, plano médio. |
| 47 | 86,05–88,15 | 2,1 | "…a Terra está freando de verdade," | Insert: a Terra girando, um freio minúsculo encostado nela (cartum). | Push-in. |
| 48 | 88,15–92,08 | 3,9 | "…mas tão devagar que o dia fica só uns dois milésimos de segundo…" | Cronômetro: "+0,002 s". | Crash-zoom no número. |
| 49 | 92,08–94,30 | 2,2 | "…mais longo a cada cem anos." | O contador de anos passa de 2026 para 2126; o cronômetro anda um tiquinho; o Heitor ri aliviado ("sorriso"). | Pull-out. |

### Sequência 12. Comenta e parte 2 (94,30–104,80 s · 10,5 s)
| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |
|---|---|---|---|---|---|
| 50 | 94,30–97,55 | 3,2 | "E aí, onde tu ia querer estar quando a Terra parasse?" | Calçada de manhã: o Heitor com um sorvete novo olha para a câmera; atrás, três balões: rua, polo, avião. | Push-in lento. |
| 51 | 97,55–98,55 | 1,0 | "Comenta aí!" | O Heitor aponta para a câmera (mão do próprio lado); ícone de comentário. | Push-in curto. |
| 52 | 98,55–101,10 | 2,5 | "E segue aí pra ver, na parte dois," | O Heitor acena e aponta para cima; etiqueta "PARTE 2". | Pull-out. |
| 53 | 101,10–104,80 | 3,7 | "…o que acontece com os oceanos." | Plano de respiro: a Terra escura parada, os oceanos escorrendo em direção aos polos; suspense, segura até o fim. | Push-in lento; segura 1,5 s. |

### Resumo das durações
| Sequência | Tempo | Duração | Planos |
|---|---|---|---|
| 1. O sorvete e o freio (gancho) | 0,0–6,6 | 6,6 s | 7 |
| 2. Tu nem sente | 6,6–10,7 | 4,1 s | 2 |
| 3. A velocidade do chão | 10,7–19,1 | 8,4 s | 4 |
| 4. O chão para, tu não | 19,1–32,9 | 13,8 s | 8 |
| 5. Tudo voa | 32,9–38,9 | 6,0 s | 5 |
| 6. O vento | 38,9–48,7 | 9,8 s | 3 |
| 7. O mar foge | 48,7–56,9 | 8,2 s | 4 |
| 8. Duzentos gramas | 56,9–63,5 | 6,6 s | 3 |
| 9. Os polos | 63,5–72,4 | 8,9 s | 4 |
| 10. Um dia de um ano | 72,4–85,4 | 13,0 s | 5 |
| 11. Calma | 85,4–94,3 | 8,9 s | 4 |
| 12. Comenta e parte 2 | 94,3–104,8 | 10,5 s | 4 |
| **Total** | | **104,8 s** | **53** |


## Momentos-chave
- **Gancho (0–6,6 s):** o sorvete e a calçada no 1º segundo; a Terra trava numa rajada de 3 planos curtos (0,47 s, 0,33 s e 0,99 s) e o único susto do episódio.
- **"O chão para… mas tu não":** o quadro congela nos 0,62 s de silêncio da pausa e o Heitor sai do chão exatamente no "mas tu não". O sorvete fica parado no ar.
- **Rajada da lista** "carro, ônibus, árvore": cortes antes de cada palavra, nunca nela (0,69 s, 0,83 s, 0,40 s), depois o plano geral com tudo voando.
- **Quadros de impacto:** a Terra travando (P06) e o "× 900" trincando a tela (P21).
- **Gags físicos** (a cada 10–15 s): o sorvete parado no ar, a balança que chega deslizando com o "+200 g", o planetinha do polo com caneca na cadeira de praia, o sorvete derretendo no sol a pino.
- **Final:** "Comenta aí!" com o Heitor apontando para a câmera, "PARTE 2" e o plano de respiro dos oceanos escorrendo para os polos, gancho do próximo episódio (como está na voz).

## Planos de susto (olho arregalado permitido só nestes)
- **P07** ("…de girar.", a Terra parou).

O resto usa "curioso" (P08, P37), "aflito" (P22, P36), "preocupacao" (P41) e "sorriso" (P01, P49).

## Regras de atuação aplicadas
- **Voo:** poses da X2 (impulso → cruzeiro), corpo inclinado para a direita, roupa e cabelo ao vento.
- **Sentado de corpo inteiro só de PERFIL:** o Heitor caindo sentado na rua (P34) e o personagem do polo na cadeira (P40). `mao_no_apoio` no pré-QA (a mão nunca atravessa o chão nem a cadeira).
- **Objetos na mão com pega própria:** casquinha, lanterna, caneca. O braço do sorvete por FORMA (cotovelo baixo, mão do próprio lado), nunca o braço cruzando o peito.
- **Apontar para a câmera** (P51) com a mão do próprio lado, braço em escorço.
- **Caminhada:** de PERFIL para a direita na calçada (o passo é de lado na tela).
- **Nada robótico:** figurantes com tempos e velocidades desencontrados; olhar antes de mover; o peso troca de pé; reação antes da ação.
- **Pré-QA antes do render:** `ator_no_quadro` (largura e altura da cabeça), tremor, braço cruzando, cotovelo invertido, `mao_no_apoio`, olho branco só em P07.

## Som
- **Trilha procedural** de aventura científica, leve e curiosa (marimba e pizzicato em Ré maior):
  - corta seco no "PARA" (meio segundo de silêncio) e volta tensa;
  - fica mais grave e lenta no "o pior vem depois";
  - volta leve no "Calma:";
  - abre um acorde de suspense nos oceanos e segura até o fim.
- **Ducking** de −12 dB; a voz fica pelo menos 10 dB acima da trilha onde soa.
- **Efeitos baixos:** gota de sorvete, passos, freio cartum, solavanco da Terra, *whoosh* do voo, estrondo sônico, batida do carro de teste (abafada), ventania, objetos passando, mar recuando, a balança, tique-taque, folhas de calendário.
- **Silêncio:** meio segundo no "PARA" e no congelamento do "o chão para…".
- **Master:** −16 LUFS sem limitador; a expressividade é medida no master.

## Decisões para o diretor
1. **Leste = direita da tela** em todo o episódio (voo, objetos, vento, mar, mapa). Aprova?
2. **"Bater de carro":** carro de teste genérico com boneco de teste, câmera lenta, sem nenhuma pessoa machucada. Ok?
3. **Personagem do polo** (P40, "Lá, o chão praticamente não se mexe"): (a) o próprio Heitor de gorro e cachecol, acessório só nesse plano, ou (b) um figurante novo de gorro. Recomendo (a): o "tu" do roteiro é ele.
4. **Nenhum cenário 3D novo:** o centro da minissérie em três horários (manhã, meio-dia, noite) e o mar como mapa 2D. Ok, ou prefere uma praia de verdade (kit novo, mais tempo de render)?
5. **Costura da camiseta saindo do corpo de perfil:** posso corrigir no acabamento HD (só o recorte da costura), antes do render?
6. **Título provisório:** "E se a Terra parasse de girar de repente?". O senhor tem outro?
