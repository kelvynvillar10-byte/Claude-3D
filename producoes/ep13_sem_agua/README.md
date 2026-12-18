# EP13 "E se o Brasil ficasse 30 dias sem água?"

Roteiro e narração do diretor (MiniMax Audio, voz dele), recebidos em 17/12/2026.
- Protagonista novo: o **Caio**, escolhido pelo diretor em 18/12/2026.
- O diretor autorizou ("Pode", 18/12/2026) o planejamento com as 7 propostas:
  - ~163 s;
  - contador DIA 1 → DIA 30 → "30 DIAS?";
  - números só ilustrativos;
  - banho só sugerido;
  - gado só em silhueta, ao longe;
  - notícia e banco genéricos;
  - o título acima.

## Vídeo (v1)
<!-- VIDEO -->
- Planejamento plano a plano: `planejamento/PLANEJAMENTO.md` (88 planos; a fonte das tabelas é `codigo/decupagem_ep13.py`).
- O roteiro foi seguido sem cortes nem alterações (`narracao_texto.txt`).
- Mapa fala → imagem: `saida/mapa_fala_imagem.json`. Planos: `saida/planos.json`.

## Elenco
- **Caio** (`personagens/elenco_v2/elenco_ep13.py`, PROPOSTA):
  - ~17 anos, 1,73 m, 6,2 cabeças;
  - cabelo castanho ondulado com franja (cabelo novo `ondulado`);
  - camiseta verde-garrafa "Modo Curioso", jeans;
  - tênis de skate preto com o hexágono.
- A Bia, a outra opção, fica no repositório sem uso.
- Figurantes da minissérie, com cabelo, barba e óculos variados. Neste episódio o figurante de camiseta verde veste vinho, para não se confundir com o Caio.
- Fora do Caio, nenhum personagem novo.
- O motorista do caminhão-pipa e o funcionário do hospital são figurantes da minissérie (o do hospital com a camiseta trocada por branco de jaleco, estampa "Modo Curioso" escura, como pede a ID-002 em camiseta clara).

## Cenários
- **Reaproveitados** (achados pelo mapa fixo `codigo/placas_ep13.json`):
  - o quarto do EP09 (`QUA_a`, `QUA_b`);
  - a sala e a rua com o sobrado do EP08 (`CASA_a`, `CASA_b`, `CORRE`);
  - o centro da minissérie (`CEN_*`).
- **Novos**, no kit `cenografia/componentes/agua_ep13.py` (nenhum componente existente foi alterado):
  - banheiro com vaso de caixa acoplada, chuveiro, balde, caneca e bacia (`BAN13_*`);
  - supermercado com gôndolas vazias, etiquetas, plástico rasgado, placa "ÁGUA", carrinhos e luz fluorescente (`MER_*`);
  - caminhão-pipa genérico, sem marca, com o tanque "ÁGUA POTÁVEL" (`PIPA_*`, `RUA13_cones`);
  - a fila (`FILA_*`) e a sarjeta seca (`SARJETA`);
  - restaurante com porta de aço "FECHADO", escola com portão acorrentado "AULAS SUSPENSAS" e hospital com "ATENDIMENTO REDUZIDO" (`SERV_*`);
  - campo seco: milharal seco, barro rachado, açude quase vazio e gado magro só em silhueta, ao longe (`CAMPO_*`);
  - a sala dos dias 15–30, com bacias e garrafas PET (`CASA13_sala`).
- 38 placas no mapa: 26 novas, todas renderizadas em resolução cheia (1350×2400).
- Inserts 2D em `codigo/graficos_ep13.py`:
  - o contador de dias;
  - o mapa do Brasil secando;
  - a caixa d'água e a rede de canos;
  - o celular (notícia e saldo genéricos);
  - a nota genérica, sem efígie real;
  - as etiquetas de preço (ilustrativas);
  - a gota com a rede;
  - a Terra.

## Padrão
- Ligado por padrão (tudo aprovado):
  - `ELENCO=v2 ATUACAO=natural LUZ=ref`;
  - rosto v24 com olho chamativo;
  - acabamento HD (manga de 70 %, camiseta maior, tênis por personagem);
  - lente cinematográfica;
  - mãos naturais (`MN.vivo` em toda pose).
- Regras aplicadas:
  - olho branco só no P08 (o único susto);
  - sentado de corpo inteiro só de perfil (beira da cama, balde virado);
  - a vista de quem anda segue o passo;
  - mão nunca atravessa o apoio;
  - celular erguido ao lado do rosto;
  - balde e galão pela alça;
  - figurantes com tempos desencontrados.

## Ajustes de encenação em relação ao planejamento
- **Espelho:** não há reflexo 3D do personagem. O reflexo é desenhado no vidro, como no EP09.
- **Caminhão-pipa:** já está parado na rua. A chegada é sugerida pela poeira e pelo travelling.
- **Mercado:** os carrinhos lotados viraram fardos carregados pela alça.
- **Gag:** o "menino" virou um rapaz, porque não há criança entre os figurantes.
- **Dias 15–30:** o Caio se senta num balde virado, de perfil, no lugar do degrau, e não passa a mão na testa (mão no rosto reprova no QA).
- **P50:** ele sacode a garrafa vazia acima da cabeça em vez de virá-la na boca, pela mesma regra.
- **P78/P79:** sem ônibus nem semáforo. Os figurantes param e a imagem congela.
- **P36/P37 (descarga):** o Caio fica ao lado do vaso e aperta o botão da caixa. A câmera `BAN13_vaso` mudou: na posição antiga, o botão ficava escondido atrás dele.
- **Escovar os dentes (P67, P83):** é visto de costas, no espelho.
- **P41:** o motorista abre o registro do caminhão com a mão esquerda, a do lado do registro (com a direita, o braço cruzava o corpo).
- **Quem carrega peso** (balde, galão, fardo) não balança o braço: o braço fica junto do corpo. Balançando, ele reprovava no tremor.

## Correções antes do render (pré-QA)
- **Mão no apoio** (P02, P11, P13, P68): sentado, as mãos ficam pousadas na coxa, com o cotovelo dobrado. Na cama há uma folga de 5 cm, porque o braço vivo deriva durante o celular.
- **Braço cruzando:**
  - na pia, de costas (P04, P22, P23, P67, P80, P83): o sinal do braço invertido de costas;
  - o jaleco andando de costas (P35);
  - o motorista (P41);
  - o celular em 3/4 (P47).
- **Tremor:**
  - carregando balde (P53, P62): braço junto do corpo;
  - escovando (P67, P83): ritmo mais lento.
- **Pré-QA final: 8/8.**
  - 4.890 quadros sem erro.
  - 0 cotovelos invertidos em 17.394.
  - Nenhum tremor.
  - Olho branco só no P08.
  - 0 braços cruzando em 8.670 poses.
  - 8.694 mãos no apoio.
  - Ator no quadro em 32 personagem × plano. O P01 (deitado) fica fora da conta e foi conferido no quadro.

## Áudio
- **Narração do diretor** em `narracao/edicoes/ep13_sem_agua_narracao/`: 161,0 s, preset expressivo e emoção dirigida, QA 15/15.
  - As 2 exclamações sem aspas foram marcadas à mão: "e não sair absolutamente nada!" e "e nada!".
- **Master:** −16,2 LUFS, pico −1,0 dBTP, LRA 2,4 LU, **sem limitador**. A voz não tem compressão.
- **Expressividade no master:** pior mudança +0,6 dB (tolerância ±1 dB).
- **Trilha procedural** (`codigo/audio_ep13.py`):
  - pulso que acelera a cada dia do contador;
  - drone cada vez mais seco;
  - pad até o DIA 7 e arpejo de "água" até o DIA 5;
  - tremolo na parte mais assustadora (P69–P79);
  - piano em Dó maior quando a água volta (P80);
  - a trilha para em 153,15 s, na gota final, e a pergunta fica sem música.
- **Silêncios:** meio segundo antes do primeiro "nada" (5,94–6,44 s) e a pausa de "três dias... e nada!" (29,89–30,74 s). Nesses trechos só a voz soa.
- **93 efeitos sonoros:** registro, sopro de ar, estalo do cano, folha do calendário, porta de aço, corrente, descarga, água no balde, panela, escova, cadeado, gota, ventania seca, desaceleração e fila.
- **Ducking** de −12 dB. A voz fica acima da trilha no mínimo 10,5 dB, com mediana de 24,4 dB.
- **Áudio não ouvido por mim** (só medido).

## QA (`codigo/qa_ep13.py`)
<!-- QA -->

## Limitações
- **P28:** o Caio aparece pequeno, no fundo do plano.
- **P11:** de perfil, o celular fica na altura do peito, e não ao lado do rosto.
- **Placas:** o reflexo do espelho é 2D e o caminhão-pipa não se move.
- **Elenco:** o Caio e a cor nova do figurante são PROPOSTA.
- **Título:** o título "E se o Brasil ficasse 30 dias sem água?" não aparece na fala. O roteiro começa em "Imagina acordar amanhã…".
