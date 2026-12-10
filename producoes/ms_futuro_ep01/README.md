# Minissérie "E se Matheus pudesse ver o futuro de qualquer pessoa?", EPISÓDIO 1

**Status:** v2 produzida em 10/12/2026 (correções pedidas pelo diretor sobre a v1, abaixo); v1 produzida no mesmo dia, a partir do planejamento aprovado pelo diretor ("Aprovado", "Ok, pode continuar"), com o roteiro e a narração dele (ElevenLabs). **Aguardando avaliação.**

## v2 (10/12/2026): pedidos do diretor sobre a v1
- `export/MC_ms_futuro_ep01_v2.mp4` (113,6 s, 280 MB, fora do git; 4 partes em `export/partes/*_v2_*`). **QA 24/25**, a mesma única falha da v1 (`movimento_personagens` 84 %).
- **"Quando mandam todos para o chão, eles só abrem as pernas":** o agachamento era desenhado de 3/4, e nessa vista o 2D só afasta os joelhos para os lados.
  - P42 (visão): agora de PERFIL, os clientes ajoelham, põem as mãos na nuca e se jogam de bruços, girando em torno dos joelhos, que ficam no chão (`ajoelhar` e `jogar_no_chao` em `codigo/motor_ms01.py`). A câmera abre e desce com a queda.
  - P56: os clientes ficam ajoelhados de perfil, com as mãos na nuca.
- **"Os personagens estão andando de lado na calçada":** todo pedestre era desenhado de perfil, mesmo indo em profundidade. Agora a vista segue a direção do passo na tela (`vista_do_passo` em `codigo/cenas_ms01.py`): de lado = perfil; para a câmera = de frente; para longe = de costas. Mudou em P01, P03, P08, P14, P15, P19, P28, P34, P39 e P53.
  - Limitação: de frente, o ciclo do rig mexe pouco as pernas (já visto no EP07); o passo de frente é mais discreto que o de perfil.
- Só os 12 planos alterados (693 quadros) foram renderizados de novo e encaixados (`codigo/remendo_ms01.py`).

## Vídeo (v1)
- `export/MC_ms_futuro_ep01_v1.mp4`: 113,6 s, 1080×1920, 30 qps, 3.409 quadros, h264 + aac.
- Ele tem 286 MB e fica fora do git: está versionado em 4 partes em `export/partes/` (corte sem recodificar).
- Folha de contato: `saida/folha_contato_1qps.jpg`. Mapa fala → imagem: `saida/mapa_fala_imagem.json`. Planos: `saida/planos.json`.
- Planejamento plano a plano: `planejamento/PLANEJAMENTO.md`. O roteiro foi seguido sem resumir, remover nem inventar acontecimentos (`narracao_texto.txt`).

## Padrão
- `ELENCO=v2` e `ATUACAO=natural`, rosto v24 com olho chamativo, acabamento HD (manga de 70 %, camiseta comprida, tênis por personagem com símbolo próprio) e lente cinematográfica (`lente_cine`). Tudo aprovado.
- Elenco (`personagens/elenco_v2/elenco_ms_futuro.py`), **PROPOSTA**:
  - Matheus com o relógio que acende em ciano nas visões e a pulseira de cordão;
  - o homem;
  - a mulher;
  - o criminoso de boné preto e balaclava preta, sem rosto em nenhum quadro;
  - figurantes.
- Visão do futuro sempre com a mesma linguagem:
  1. toque com anel de luz;
  2. o relógio acende;
  3. mergulho no olho;
  4. moldura oval, ciano com vermelho no medo e dourado na visão feliz;
  5. saída em estilhaços.
- Nada da visão 1, do homem caído nem da notícia da mulher é resolvido, para dar continuidade aos episódios 2 a 4.

## Pedidos do diretor durante a produção (09/12/2026)
- **Mãos invertidas no toque e em outras cenas:** criei a `mao_anatomica()` em `codigo/motor_ms01.py`. De perfil e de 3/4, a mão esquerda mostra a palma e a direita o dorso, e o polegar não vira mais para baixo quando o braço aponta para a frente.
  - O celular da mulher (P24/P25) fica erguido ao lado do rosto, com o cotovelo baixo (`celular_peito`).
  - No pré-QA: 0 cotovelos invertidos em 12.548 braços e 0 braços cruzando.
- **Mais textura no cenário:** o componente `cenografia/componentes/patina_ms01.py` põe desgaste no material de toda parede:
  - poluição, escorridos de chuva, umidade no pé e granulado;
  - decalques de reboco descascado com tijolo, rachaduras e fuligem;
  - no chão, rachaduras, chiclete, folhas e óleo fosco.
  - Placas novas (`codigo/placas_ms01.py`): centro de manhã e de tarde, avenida, banco por fora e por dentro, casa da mulher.

## Áudio
- Narração tratada em `narracao/edicoes/ms_futuro_ep01_narracao/` (112,13 s, preset expressivo e emoção dirigida).
- Master: −15,6 LUFS, pico −1,1 dBTP, LRA 3,4 LU, **sem limitador**. A voz não tem compressão.
- Expressividade no master: pior mudança +0,2 dB (frase 3; tolerância ±1 dB).
- Trilha procedural com ducking. A voz fica acima da trilha no mínimo 11,3 dB, com mediana de 27,1 dB. 112 efeitos.
- **Áudio não ouvido por mim** (só medido).

## QA (`codigo/qa_ms01.py`)
**24/25** (`saida/qa_relatorio.json`).
- Ritmo: 74 planos, mediana de 1,43 s, 39 cortes/min, 10 planos de rajada e 6 de respiro.
- Câmera em movimento em 96 % dos quadros.
- 55 palavras-chave no plano certo.
- Olho branco só nos sustos.
- Sem tremor.
- Mão nunca atravessa o apoio.
- Criminoso sem rosto e arma só apontada, sem disparo e sem sangue.

**A única falha** é `movimento_personagens`: 84 % dos quadros com ação visível, para um mínimo de 85 %.
- Só 36 % dos quadros trocam a pose do corpo: é a pose segurada da atuação natural aprovada, o mesmo ponto em aberto do EP07 e do EP12, ainda sem decisão do diretor.
- O plano com menos ação (10 %) é um close de reação.

**1ª rodada: 22/25.** O que corrigi:
- **Câmera parada em P05, P10, P23 e P36.** Esses planos adiantam o tempo para continuar a ação do plano anterior, e a câmera recebia esse mesmo tempo, então a aproximação já começava no fim. Agora a câmera usa o tempo do próprio plano.
  - Só esses 161 quadros foram renderizados de novo e encaixados no vídeo (`codigo/remendo_ms01.py`). O vídeo foi recodificado uma vez, com os mesmos parâmetros (crf 15).
- **Duas anotações erradas no mapa fala → imagem:** "homem" estava em P35 e o certo é P36, a lupa sobre o homem real; "noite" estava em P44 e o certo é P45, o céu da noite. A imagem não mudou.
- **O QA não contava a lupa do P36**, que mostra o P14 animado (o homem correndo), como ação. Passou a contar, como já contava o vislumbre.

## Limitações
- **Em aberto com o diretor:** o criminoso veste a camiseta "Modo Curioso", como todo o elenco (regra ID-002). Posso tirar a estampa dele se o diretor preferir.
- O carro da visão 1 é um sprite 2D: ele gira e desliza, mas não pode chegar perto demais da câmera, senão deforma. O plano corta antes de qualquer impacto.
- Celular "diante do peito" em 3/4 não funciona no 2D, porque o cotovelo sai do corpo ou o cruza. A mulher segura o celular ao lado do rosto.
- Um render foi interrompido pelo reinício do container; refiz o vídeo inteiro em 16 segmentos (3.409/3.409 quadros conferidos).
