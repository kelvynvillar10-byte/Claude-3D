# Elenco v2 e atuação natural (PROPOSTA, 02/12/2026)

**Status:** proposta aguardando a aprovação do diretor. Nada daqui entra em vídeo antes disso.

## Pedidos do diretor (02/12/2026)
- "Mantenha personagens mais altos, até o Heitor e os outros."
- "Que eles não fiquem mexendo loucamente, porque eles ficam tremendo sem parar. Quero que eles se mexam conforme as referências, de uma forma mais natural, sem movimentos equivocados, braços cruzando."
- "Mostre os músculos de cada personagem também, sem ser muito extravagante."
- "Quero bem parecido com a referência. O que pode mudar um pouco são essas marcas de músculos. Mas terei as minhas ideias de criação de vídeos."
- "Fazer os braços e pernas mais grossos, como se fossem mais fortes."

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
  | Heitor | 0,35 → 0,30 | 0,32 → 0,23 | 0,53 → 0,43 | 0,43 → 0,31 |
  | Jubileu (o mais forte) | 0,40 → 0,33 | 0,35 → 0,26 | 0,59 → 0,48 | 0,48 → 0,34 |
  | Davi (o mais magro) | 0,32 → 0,28 | 0,29 → 0,22 | 0,49 → 0,39 | 0,40 → 0,29 |
  | Vilão | 0,48 → 0,40 | 0,43 → 0,32 | 0,66 → 0,53 | 0,53 → 0,43 |

  Valores anteriores: Heitor com braço 0,22 e coxa 0,36.
- A intensidade se ajusta em `elenco.py`, em `MUSCULO = {"volume": 0.16, "linha": 0.55}`. As larguras ficam em `modelos.json`.
- A estampa "Modo Curioso" ocupa 56 % da largura do peito, dentro da faixa de 50–60 % da ID-002.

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

### Medido no EP06 inteiro, mesmas cenas, só trocando o modo (4.494 quadros)

| | Movimento atual (MOV) | Atuação natural + elenco v2 |
|---|---|---|
| Combinações de plano e personagem com tremor (5 ou mais trocas de sentido por segundo, cada uma acima de 0,8°) | **64 de 130** (até 17 por segundo) | **1 de 130**: o vilão tropeçando no K13b, que se debate de propósito |
| Quadros com braço cruzando (mão passando do meio do corpo, antebraços cruzados) | **725 de 6.649** (medido já com P03, K12 e K13 corrigidos; abaixo) | **0** |
| Quadros com a mão no rosto | 110 | 33 (o vilão tapando a boca de susto no K16, gesto intencional) |

### Erros de pose achados e corrigidos (também estavam no EP06 entregue)
- **P03:** o Heitor lançava o raio com o braço atravessando o corpo. Agora o braço se estende para onde ele olha.
- **K12:** o Jubileu agachava com os joelhos para dentro e as mãos cruzadas. Agora os joelhos vão para fora e cada mão vai ao chão do próprio lado.
- **K13:** o Jubileu agachado de costas cruzava as pernas, porque na vista de costas o lado das pernas inverte. A pose agora considera a vista.

## Como testar
```
ELENCO=v2 ATUACAO=natural .venv/bin/python producoes/ep06_superpoderes_parte2/codigo/cenas_ep06.py --seg saida.mp4 --de 330 --ate 810
.venv/bin/python personagens/elenco_v2/folhas.py
```
Sem as variáveis `ELENCO` e `ATUACAO`, o EP06 continua como foi entregue.

## Limitações
1. **O estilo das referências é 3D** (bonecos de cartoon renderizados em 3D). O nosso continua 2D vetorial sobre cenário 3D. A proporção, o corpo e o jeito de se mexer ficam parecidos, mas não iguais. Igualar isso exigiria personagens 3D no Blender, uma mudança grande de arquitetura que só faço se você pedir.
2. **Nas referências, as crianças usam bermuda.** O nosso elenco continua de jeans, a roupa já aprovada. Por isso o músculo aparece no braço, e na perna só pelo volume do contorno.
3. **Poses escritas para o rig de 4 cabeças** (ângulos de braço e perna) funcionam no v2, porque o esqueleto é o mesmo. Algumas distâncias, como a mão que alcança o chão, mudam com os membros mais longos.
4. **A mão no rosto** fica como aviso, não como erro, porque às vezes é o gesto que a cena pede.
