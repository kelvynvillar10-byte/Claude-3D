# Elenco v2.1 e atuação natural (APROVADO, 03/12/2026)

**Status:** aprovado pelo diretor em 03/12/2026 ("achei bem melhor") como o novo padrão, a partir da Parte 3. Use `ELENCO=v2 ATUACAO=natural LUZ=ref` em toda produção nova. O EP06 não será refeito (decisão do diretor).

## Pedidos do diretor (02/12/2026)
- "Mantenha personagens mais altos, até o Heitor e os outros."
- "Que eles não fiquem mexendo loucamente, porque eles ficam tremendo sem parar. Quero que eles se mexam conforme as referências, de uma forma mais natural, sem movimentos equivocados, braços cruzando."
- "Mostre os músculos de cada personagem também, sem ser muito extravagante."
- "Quero bem parecido com a referência. O que pode mudar um pouco são essas marcas de músculos. Mas terei as minhas ideias de criação de vídeos."
- "Fazer os braços e pernas mais grossos, como se fossem mais fortes."
- "Aumentou muito o pescoço e o ombro está passando a camiseta. Faça bem detalhado, bem parecido com as referências: os olhos, os cabelos, o nariz, a cabeça, as expressões; os efeitos, a luminosidade, o brilho."

Regra seguida: o **estilo** fica parecido com o das referências (proporção, corpo e jeito de se mexer). Personagens, rostos, cores, cenários e marca continuam do Modo Curioso. Não copiamos personagem, arte nem cena de outro criador.

## 1. Mais altos: proporção das referências
O que foi medido nos MP4 de referência, pela régua da imagem, com o personagem em pé e de frente:

| Quadro da referência | Altura em cabeças |
|---|---|
| espreguiçando | 6,1 |
| camiseta vermelha | 5,5 |
| inclinado para trás | 4,7 |
| câmera baixa | 4,4 |

Os dois últimos encolhem por perspectiva. O alvo fica entre **5,5 e 6 cabeças**, com pescoço aparente, braços e pernas longos e mãos e pés grandes.

| Personagem | Atual | v2 |
|---|---|---|
| Heitor | 1,40 m · 4,0 cabeças | **1,55 m · 5,6 cabeças** |
| Jubileu | 1,32 m · 4,0 | **1,48 m · 5,4** (o mais forte) |
| Davi | 1,46 m · 4,0 | **1,62 m · 5,8** (o mais comprido) |
| Vilão | 1,95 m · 5,0 | **1,95 m · 6,6** |

O Heitor mantém a cabeça, o cabelo, as cores e a estampa do rig oficial v2.2.

Folhas de modelo:
- `folhas/folha_comparacao.png`: atual × v2, na mesma escala em metros;
- `folhas/folha_vistas_*.png`: as 6 vistas de cada personagem;
- `folhas/folha_poses_heitor.png`: espreguiçar, força, apontar, mão na cabeça.

## 2. Músculos discretos
- O contorno ganha volume suave no deltoide e no bíceps, no antebraço perto do cotovelo, no quadríceps e na panturrilha.
- Uma linha fina e clara marca a definição do bíceps e do antebraço, só na pele à mostra.
- **Braços e pernas mais grossos (pedido de 02/12/2026):** os braços ficaram ~58 % mais largos e as pernas ~43 %. Ombros, quadril e afastamento das coxas foram alargados junto, e a manga e a barra do jeans acompanham. Larguras em cabeças (H), no ombro/joelho → no cotovelo/tornozelo:

  | Personagem | braço | antebraço | coxa | canela |
  |---|---|---|---|---|
  | Heitor | 0,29 → 0,25 | 0,27 → 0,19 | 0,53 → 0,43 | 0,43 → 0,31 |
  | Jubileu (o mais forte) | 0,33 → 0,28 | 0,29 → 0,22 | 0,59 → 0,48 | 0,48 → 0,34 |
  | Davi (o mais magro) | 0,27 → 0,23 | 0,25 → 0,18 | 0,49 → 0,39 | 0,40 → 0,29 |
  | Vilão | 0,40 → 0,34 | 0,36 → 0,27 | 0,66 → 0,53 | 0,53 → 0,43 |

  Em 03/12/2026 as pernas ficaram um pouco mais abertas, a pedido do diretor ("um leve vão para não dar a sensação de ficar colada"). O afastamento das coxas passou de 0,22 para 0,255 H, e de 0,29 para 0,33 H no vilão. O quadril alargou junto, e há um vão leve do joelho para baixo.

  Na segunda rodada ("abrir um pouco mais natural na parte do joelho, para dar mais sensação de homem"):
  - a postura ficou em leve "A": a coxa sai do quadril 2,5° para fora (1,75° no 3/4, 0° no perfil);
  - o pé é desvirado do mesmo ângulo e continua reto no chão em qualquer pose ou ciclo (`_postura` em `elenco.py`);
  - o afastamento das coxas subiu para 0,285 H (0,365 H no vilão);
  - o ângulo se ajusta em `perna_ang`, no `modelos.json`.

  Na terceira rodada ("reduzir um pouco o vão e tirar esse relevo de marcação no joelho"):
  - o ângulo caiu para 1,6° e o afastamento para 0,27 H (0,345 H no vilão);
  - na calça, coxa e canela viraram uma forma só, com uma sombra só e a emenda arredondada, então não há mais marca no joelho;
  - o volume da coxa e da panturrilha embaixo do jeans diminuiu;
  - nos braços (pele à mostra), a definição do músculo continua.

  Em 03/12/2026 os braços foram afinados 16 % ("ficaram muito grossos, pode afinar um pouco, não muito fino"). As pernas ficaram iguais.

  Valores anteriores: Heitor com braço 0,22 e coxa 0,36.
- A intensidade se ajusta em `elenco.py`, em `MUSCULO = {"volume": 0.16, "linha": 0.55}`. As larguras ficam em `modelos.json`.
- A estampa "Modo Curioso" ocupa 56 % da largura do peito, dentro da faixa de 50–60 % da ID-002.

## 2b. v2.1: pescoço, ombro e rosto no estilo das referências (`estilo_ref.py`)
**Pescoço e ombro:**
- O pescoço visível caiu de cerca de 0,4 para 0,1–0,15 cabeça, como nas referências. Os ombros subiram 0,2 H, e o vilão 0,15 H. A altura total não mudou.
- O braço agora começa mais abaixo, dentro da manga, e a manga ficou da largura do braço. A ponta do braço não sai mais por cima da camiseta.

**Rosto:** o que foi visto nos closes das referências (por exemplo `snaptik_7708013848229334280_v3.mp4`, 12 s e 54 s) e foi seguido como estilo:
- cabeça redonda, mais cheia embaixo, sem contorno preto;
- pele com degradê suave, sombra embaixo do queixo e do cabelo, brilho suave no lado da luz;
- olhos: pontinho escuro com brilho branco; no susto, olho branco redondo com pupila pequena; na pálpebra pesada, linha, dobra e olheira;
- sobrancelha grossa, curta e arredondada, desenhada por cima da franja;
- nariz: tracinho curvo pequeno;
- boca pequena; orelha pequena na altura dos olhos;
- cabelo em bloco com sombra suave e um arco de brilho no alto.

O que continua do Modo Curioso:
- o corte de cada personagem (Heitor liso com franja lateral, Jubileu crespo, Davi espetado, vilão de capacete);
- as cores e a estampa "Modo Curioso".

Não copiamos o rosto, o cabelo nem a roupa de nenhum personagem das referências.

**Corpo:**
- O contorno ficou quase invisível: opacidade 0,22 e 80 % da espessura.
- As sombras ganharam borda suave, que dá aspecto de volume.

Ajustes em `ESTILO` (`estilo_ref.py`). Com `ROSTO=rig`, volta o rosto anterior.

Folhas:
- `folhas/folha_expressoes_{heitor,jubileu,davi}.png`: closes com 10 expressões;
- as folhas de vistas, de poses e de comparação foram refeitas.

## 2b+. Cores da pele e do cabelo (03/12/2026)
Pedido do diretor: "as cores dos personagens também, bem parecido; uma cor meio alaranjada, gostei bastante".

Medido nos closes das referências:
- pele pêssego-alaranjada, de `#f4bb6b` a `#febe81`, com a sombra quase da mesma cor;
- cabelo escuro acinzentado, de `#4f506a` a `#685752`.

O nosso Heitor tinha pele rosada (`#ffd9c2`) e cabelo marrom muito escuro (`#3a2316`). Cores novas (só na cópia do elenco v2; o rig oficial não muda):

| Personagem | Pele / sombra | Cabelo |
|---|---|---|
| Heitor | `#fcc07a` / `#eaa362` | `#4a3833` (antes `#3a2316`) |
| Davi | `#fdca8c` / `#ecad6e` | loiro `#bf8d4c` |
| Jubileu | `#95603a` / `#774826` | `#2c2630` |
| Vilão | `#d69c66` / `#b87f4d` | (capacete) |

Ficaram iguais: as roupas e a estampa, que são da identidade do canal (ID-002).

Na cena do EP06, a pele nova sai pêssego-alaranjada em vez de rosada (`teste/cores_antes_depois_cena.jpg`: à esquerda o antes, no meio o depois). O EP06 é noturno, com luz roxa. O alaranjado forte das referências aparece mais nas cenas de dia e de fim de tarde, e o tom de luz X1 (aprovado, sem ajuste) continua pegando a cor do cenário.

## 2c. Luz e brilho como nas referências (`LUZ=ref`, no `cenas_ep06.py`)
Medido em 48 quadros de 8 referências recentes, contra 24 quadros do EP06 entregue:

| | Referências | EP06 entregue | EP06 com `LUZ=ref` (5 quadros de teste) |
|---|---|---|---|
| Luma média | 0,43 | 0,24 | 0,27 |
| Saturação média | 0,36 | 0,45 | 0,38 |
| Halo em volta das luzes (indicador de bloom) | 0,086 | 0,043 | 0,106 |
| Vinheta (cantos/centro) | 0,65 | 0,61 | 0,70 |

O modo `LUZ=ref` muda quatro coisas:
- **bloom** mais forte e mais largo: 0,70 a partir de 0,70, contra 0,20 a partir de 1,0;
- **saturação** 14 % menor;
- **exposição** +0,5;
- **cenas escuras** com mais +0,3.

Limitações da medida:
- O EP06 se passa quase todo à noite, com céu roxo, então a luma continua abaixo da das referências. Abrir mais apagaria o clima da história. O EP05, de dia, já mede 0,41.
- O halo é um indicador grosseiro, porque as legendas brancas também entram nele. Mudar o bloom de 0,8 para 0,7 não alterou o número. Ele serve só para comparar a ordem de grandeza.

Quadros antes e depois:
- `teste/luz_antes_depois_planos.jpg` e `teste/luz_antes_depois_espiral.jpg`;
- em cada par, a esquerda é o rosto e a luz anteriores e a direita é o v2.1 com `LUZ=ref`.

## 3. Atuação natural (`atuacao_natural.py`), no lugar da tabela MOV
As referências animam pose a pose (`docs/MANUAL_ANIMACAO.md`, 2.1 e 2.4):
- o personagem troca de pose numa batida da fala;
- a troca tem antecipação, passa um pouco do ponto e assenta, em 0,42 s;
- depois a pose fica **segurada** de 1 a 2 s, só com a respiração;
- quem se mexe nesse tempo é a câmera.

Como fica no código:
- Cada cena de reação tem no máximo 2 trocas de pose, presas às palavras da narração e separadas por pelo menos 1,2 s. A atuação continua através dos cortes da mesma cena.
- Os três amigos não se mexem no mesmo quadro: há 0,07 s de diferença entre eles.
- Biblioteca de reações com IK:
  - medo: recua com as mãos à frente do peito;
  - guarda: punhos à frente do queixo;
  - fala: gesto aberto de uma mão;
  - poder: braços à frente, palmas abertas;
  - inquieto: troca de peso;
  - caído: uma tentativa de levantar;
  - no ar: flutuação lenta.
- Quem está andando ou correndo não recebe pose de reação, porque o ciclo já é a ação.
- A cabeça só se mexe com a respiração e o peso (±0,6°). O "tremer" foi desligado.
- **Braço cruzando:**
  - Toda pose-alvo passa pela regra do cotovelo e por um teste de braço cruzando antes de entrar.
  - Uma correção contínua mantém cada mão a pelo menos 0,16 cabeça do meio do corpo, do próprio lado e na mesma altura. A mão no peito continua no peito, sem atravessar.
  - A IK escolhe sempre a solução de cotovelo mais próxima da pose anterior, então não pula entre soluções.
- **Cotovelo e braço inteiro (03/12/2026, achado no teste em vídeo da v2.1):**
  - No K11/K11b ("desistir… começou a liberar") o Heitor cruzava os braços em X na frente do peito por cerca de 1,5 s. O QA antigo não pegava: ele só olhava a mão e o antebraço, e as mãos estavam do próprio lado. Quem cruzava era o braço (ombro→cotovelo).
  - Causa: o gesto "poder" pedia a mão perto demais do ombro. A IK só tinha duas saídas: cotovelo para cima (invertido) ou cotovelo atravessando o peito. Agora o gesto é braços abertos para baixo, palmas para fora, cotovelo do próprio lado.
  - Nos alvos de gesto, a IK descarta a solução com o cotovelo passando do meio do corpo (margem 0,10 cabeça).
  - **Mão de gesto longe do rosto:** pelo menos 0,75 cabeça do centro do rosto, sem trocar de solução de cotovelo, para não dar salto. Com o ombro mais alto da v2.1, o vilão tapava o rosto no K16 e no L21. Agora a mão fica no peito, em guarda.
- **Mão dobrada nas costas e caminhada (03/12/2026, pedido do diretor depois do EP07 v1):**
  - De costas, a mão "à frente do peito" (medo, guarda, fala) é desenhada por cima das costas e parece dobrada para trás. A IK também escolhia o cotovelo para dentro, com o antebraço cruzando as costas.
  - Agora, de costas, a reação usa ângulos diretos: ombros sobem, braços um pouco abertos, antebraço solto para fora, sem IK. A correção contínua leva para fora do tronco qualquer mão que caia nas costas.
  - O QA (`braco_cruzando`, na vista de costas) reprova mão dentro da faixa do tronco entre o ombro e o quadril e cotovelo mais de 0,15 cabeça para dentro da linha do ombro (`mao_nas_costas`).
  - "Olhar a mão" e "segurar um objeto" de frente/3/4: o antebraço vem para a câmera, com escorço (`esc_antebraco_d`) e cotovelo baixo junto do corpo. A IK 2D deixava o braço aberto na horizontal com o antebraço dobrado para dentro.
  - Caminhada (`locomocao`): de frente e de costas, o braço que vai à frente dobra um pouco o cotovelo e o que vai atrás fica solto (antes os dois balançavam juntos para o mesmo lado). O ciclo de frente do rig quase não mexe as pernas, então **toda caminhada que precisa se ler como passo vai de PERFIL**, depois `parar` e `virar`. Testei o 3/4 com as pernas do perfil em escorço e reprovei: o joelho dobrava de lado e o braço cruzava o corpo. O 3/4 fica com o ciclo do rig.
- **Olho branco só no susto (03/12/2026, pedido do diretor depois do EP07 v2):**
  - O olho branco arregalado ("surpresa", "medo") só aparece em susto ou espanto de verdade.
  - Descoberta, dúvida, poder falhando e coisa aparecendo usam **"curioso"** (`instalar_curioso`): sobrancelha erguida, boca em "o", olho normal.
  - Tensão usa "preocupacao".
  - Cada episódio lista os planos de susto (`SUSTO`) e o QA reprova olho branco fora deles. No EP07: 42 % → 8 % dos rostos visíveis.
  - O QA (`braco_cruzando`) passou a reprovar também cotovelo atravessando o corpo e braços (ombro→cotovelo) se cruzando.

### Medido no EP06 inteiro, mesmas cenas, só trocando o modo (4.494 quadros)

| | Movimento atual (MOV) | Atuação natural + elenco v2 |
|---|---|---|
| Combinações de plano e personagem com tremor (5 ou mais trocas de sentido por segundo, cada uma acima de 0,8°) | **64 de 130** (até 17 por segundo) | **1 de 130**: o vilão tropeçando no K13b, que se debate de propósito |
| Quadros com braço cruzando (mão passando do meio do corpo, antebraços cruzados) | **725 de 6.649** (medido já com P03, K12 e K13 corrigidos; abaixo) | **0** |
| Quadros com a mão no rosto | 110 | 33 (o vilão tapando a boca de susto no K16, gesto intencional) |

**Com o QA novo (03/12/2026, EP06 inteiro, ELENCO=v2 ATUACAO=natural LUZ=ref):**

| | Antes da correção | Depois |
|---|---|---|
| Quadros com braço, cotovelo ou mão cruzando, ou mão no rosto | 130 (K11 deixou de aparecer aqui só porque o tempo da pose mudou; o X do K11 tinha cerca de 45 quadros, e o QA antigo não o via) | **95**: 90 são figurantes de braços erguidos no V07, fora do quadro; 4 são do P03 e 1 do L21, todos com o cotovelo no meio do corpo durante uma transição (no P03, em vista 3/4) |
| Planos com tremor (≥ 5 trocas/s) | 3 | 3: P03, K13b e K11, com 5 a 6 trocas/s. São transições de pose rápidas, não tremor contínuo. |

- **Saltos de 1 quadro já existentes, fora do trecho do teste e ainda sem correção:**
  - P03, quadro 330: o braço troca de solução de cotovelo em 1 quadro.
  - K16, quadro 1825: salto de 38°; com o código anterior eram 78°.
  - Os dois saem da pose escrita na cena, não da correção. Ficam para quando o EP06 for refeito.

### Erros de pose achados e corrigidos (também estavam no EP06 entregue)
- **P03:** o Heitor lançava o raio com o braço atravessando o corpo. Agora o braço se estende para onde ele olha.
- **K12:** o Jubileu agachava com os joelhos para dentro e as mãos cruzadas. Agora os joelhos vão para fora e cada mão vai ao chão do próprio lado.
- **K13:** o Jubileu agachado de costas cruzava as pernas, porque na vista de costas o lado das pernas inverte. A pose agora considera a vista.

## Como testar
```
ELENCO=v2 ATUACAO=natural LUZ=ref .venv/bin/python producoes/ep06_superpoderes_parte2/codigo/cenas_ep06.py --seg saida.mp4 --de 330 --ate 810
ELENCO=v2 ATUACAO=natural LUZ=ref .venv/bin/python producoes/ep06_superpoderes_parte2/codigo/cenas_ep06.py --png pasta --quadros 160,1200
.venv/bin/python personagens/elenco_v2/folhas.py
```
Sem as variáveis `ELENCO` e `ATUACAO`, o EP06 continua como foi entregue.

## Limitações
1. **O estilo das referências é 3D** (bonecos de cartoon renderizados em 3D). O nosso continua 2D vetorial sobre cenário 3D. A proporção, o corpo e o jeito de se mexer ficam parecidos, mas não iguais. Igualar isso exigiria personagens 3D no Blender, uma mudança grande de arquitetura que só faço se você pedir.
2. **Nas referências, as crianças usam bermuda.** O nosso elenco continua de jeans, a roupa já aprovada. Por isso o músculo aparece no braço, e na perna só pelo volume do contorno.
3. **Poses escritas para o rig de 4 cabeças** (ângulos de braço e perna) funcionam no v2, porque o esqueleto é o mesmo. Algumas distâncias, como a mão que alcança o chão, mudam com os membros mais longos.
4. **A mão no rosto** fica como aviso, não como erro, porque às vezes é o gesto que a cena pede.
