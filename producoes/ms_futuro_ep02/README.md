# Minissérie "E se Matheus pudesse ver o futuro de qualquer pessoa?", EPISÓDIO 2

**Status:** v2 (contenção cinematográfica, pedido do diretor) entregue em 11/12/2026, **aguardando avaliação**. v1 produzida em 11/12/2026, a partir do planejamento aprovado pelo diretor ("Aprovado, quando quiser pode alterar os cabelos também para não ficar muito parecido, colocar barba e óculos em alguns… pode continuar"), com o roteiro e a narração dele (ElevenLabs). **Aguardando avaliação.**

## v2 (11/12/2026): contenção do criminoso cinematográfica
Pedido do diretor sobre a v1: "A parte em que o bandido é contido poderia ser mais cinematográfico e mostrar os outros segurando no braço dele e ele se rendendo".
- Vídeo: `export/MC_ms_futuro_ep02_v2.mp4` (126,2 s, 3.786 quadros; ~239 MB, fora do git, versionado em 8 partes de 16 s em `export/partes/*_v2_parte*.mp4`). **Aguardando avaliação.**
- **P13 "O criminoso acabou…" (o agarrão):**
  - o vigia entra pela frente, do lado da arma, crava as duas mãos no pulso armado e força o braço para baixo, com o cano para o chão;
  - um instante depois, o passante chega por trás e agarra o cotovelo e o braço do outro lado;
  - o criminoso dá um tranco para trás e curva o corpo; a mão abre e a pistola cai (continua no P14, rente ao chão);
  - crash-zoom e tremida no contato, clarão curto.
- **P15 "…e o homem que Matheus…" (a rendição):**
  - de perfil e de joelhos, ele ergue as duas mãos abertas;
  - o vigia, de frente para ele, segura os dois pulsos no alto; o passante, atrás, segura o braço e o ombro;
  - depois a câmera vai para o homem atrás do vidro e o foco passa para ele.
- P16, P17 e P19 mostram ao fundo a mesma rendição (continuidade).
- Ninguém fica fora do quadro: o vigia, que na v1 ficava fora no P15, agora segura o criminoso dentro do quadro sem tapar o homem.
- Como foi feito (`codigo/cenas_ms02.py`):
  - `_ponto_de` dá o ponto do corpo do criminoso (pulso, antebraço, cotovelo, braço, ombro) no mundo;
  - `_segura` leva a mão de quem segura até esse ponto com a `ik_estavel`;
  - `_suaviza_bracos` tira o tremor da mão que persegue um pulso em movimento (média numa janela de 0,2 s, sem atraso);
  - as mãos ao alto são desenhadas por FORMA: a IK dobrava o cotovelo até a mão ir para trás da cabeça.
- Testes descartados (folhas de teste):
  - o vigia mais perto da câmera e atrás do criminoso o tapava inteiro;
  - mãos na nuca sumiam na roupa preta e a cabeça baixa parecia "sem cabeça";
  - quem segura perto do rosto o cobria; agora segura os pulsos, acima da cabeça.
- Só os trechos P13–P17 e P19 (280 quadros) foram renderizados de novo e encaixados (`codigo/remendo_ms02.py`); o áudio é o mesmo da v1 (não acrescentei som de agarrão).
- **QA da v2: 26/29** (log em `logs/qa_v2.log`). `movimento_personagens` passou a passar (86 %, troca de pose do corpo 37 %, contra 85 % e 33 % na v1). Continuam as mesmas 3 falhas da v1: duração (126,2 s), câmera em movimento em 95 % dos quadros (logo abaixo do mínimo; nenhum plano parado) e `maos_naturais_braco_vivo` (32 % parados, maior parada 2,13 s no close do olho, sem braço em quadro). Tudo o mais OK: 0 cotovelos invertidos em 12.866 braços, 0 braços cruzando em 6.353 poses, sem tremor, pistola apontando para o alvo em 76 quadros, criminoso sem rosto, ator no quadro em 68 personagem × plano. O QA do vídeo roda com `QA_PLACA_LEVE=1` (só a geometria das placas; com as placas cheias passou de 14 GB e foi morto por falta de memória).
- Limitação: com as mãos ao alto, o braço erguido cobre o rosto (balaclava) dele no meio do P15; a silhueta de rendição fica clara.

## Vídeo (v1)
- `export/MC_ms_futuro_ep02_v1.mp4`: 126,2 s, 1080×1920, 30 qps, 3.786 quadros, h264 + aac.
- Ele tem ~250 MB e fica fora do git: está versionado em 8 partes de 16 s em `export/partes/` (corte sem recodificar; cada parte abaixo de 100 MB).
- Folha de contato: `saida/folha_contato_1qps.jpg`. Mapa fala → imagem: `saida/mapa_fala_imagem.json`. Planos: `saida/planos.json`.
- Planejamento plano a plano: `planejamento/PLANEJAMENTO.md` (70 planos planejados; 72 no vídeo, porque a rajada de rostos do P11 tem 3 cortes).
- O roteiro foi seguido sem cortes nem alterações (`narracao_texto.txt`).

## Continuidade e mistério
- O mesmo Matheus do EP1: mesma especificação, roupa, rosto, cabelo, relógio e pulseira de cordão. A cena começa onde o EP1 parou: na porta do banco, à noite, com o criminoso armado.
- Rafael (PROPOSTA) tem uma especificação só e aparece igual em todos os quadros: cabelo crespo alto, camiseta azul-petróleo, calça oliva, tênis branco com a lupa. O QA `rafael_mesmo_visual` confere isso em 245 quadros.
- Visões: sempre na mesma linguagem do EP1 (toque com anel de luz, relógio aceso, mergulho no olho, moldura oval, saída em estilhaços), em azul/ciano, com distorção e grade escura ("des"). O vermelho entra quando a visão é de perigo.
- Explosão em camadas: clarão, bola de fogo entre os prédios, onda de choque, fachada desabando, fumaça e cinzas em câmera lenta. A cidade destruída é o mesmo centro do EP1.
- **O motivo da tragédia não é revelado:** o objeto na mão do Matheus da visão fica escondido, e nada explica por que ele está lá. Termina com o relógio entre ciano e vermelho e a cartela "CONTINUA NO EPISÓDIO 3".

## Padrão
- Ligado por padrão: elenco v2.1 + atuação natural, rosto v24 com olho chamativo, acabamento HD, lente cinematográfica e mãos naturais (`MN.vivo` em toda pose). Tudo isso já foi aprovado.
- **PROPOSTA** em `personagens/elenco_v2/elenco_ms_futuro.py`:
  - o elenco novo: Rafael, o apressado, a namorada e o namorado;
  - os figurantes variados, com cabelos diferentes e barba ou óculos em alguns, como o diretor pediu.
- Pistola genérica só apontada, sem disparo e sem sangue; o criminoso nunca mostra o rosto (balaclava preta).

## Pedidos do diretor durante a produção (11/12/2026)
- **"Braços cruzando… mãos invertidas, nas costas… manter sempre a anatomia":**
  - braços de gesto por forma anatômica (`FORMAS`/`braco_forma` em `codigo/cenas_ms02.py`): o cotovelo abre para fora, o antebraço sobe ou desce, e a mão fica sempre do próprio lado do corpo;
  - IK estável (`ik_estavel` em `codigo/motor_ms02.py`): testa os dois sentidos do cotovelo e fica com o anatômico mais próximo da pose anterior, porque a escolha automática pulava de um lado para o outro;
  - exceção na `mao_anatomica` para a mão erguida em 3/4: a palma vira para a câmera, sem o dorso "nas costas";
  - a pistola fica na mão do lado do alvo (`lado_arma`/`braco_arma`).
  - Resultado: 0 de 6.141 poses com braço cruzando e 0 de 12.866 braços com o cotovelo invertido.
- **"O carro aparece atravessando os personagens":** o carro do P33 agora entra na cena por profundidade, atrás de quem está mais perto da câmera. Também faltava um dos 16 ângulos do sprite do carro.
- **"Mãos invertidas em algumas cenas":** revi plano a plano em resolução cheia. Corrigi a mão no peito da namorada (P35), a tosse do Rafael (P53, o cotovelo subia atrás da cabeça), a mão do Matheus deitado (P38/P39, agora sobre a coxa, nunca abaixo do colchão) e a mão que olha o relógio (P20).

## Outras correções antes da entrega
- Visão em resolução cheia lavada de branco: a grade "des" ficou escura (exposição −1,0, bloom 0,35).
- Personagem "queimando" no fogo dos closes da visão: a máscara do fogo das janelas pegava a pele e a roupa. Agora o personagem conta como perto da câmera.
- Reenquadramentos: P02 (o criminoso aparecia pouco), P17 (o homem saía pela borda; corrida e parada numa curva só, sem tremor), P55 e P58 (a cabeça encostava na moldura oval).
- **Remendo depois do 1º QA no vídeo pronto:**
  - Personagem fora do quadro, porque o pan da câmera trava na borda da placa:
    - P21: o Matheus sumia, plano vazio;
    - P41: o Rafael não aparecia acenando;
    - P69: o Matheus ficava cortado na borda;
    - P60: o Matheus ficava meio cortado;
    - P13: o vigia ficava fora.
    - Corrigido mudando os atores de lugar.
    - No P15 da v1 o vigia continuava fora, à direita, de propósito (dentro do quadro ele tapava o homem). Na v2 a contenção foi refeita e ele fica dentro do quadro. O QA ganhou a verificação `ator_no_quadro`.
  - Câmera parada no P59: agora ele tem um push-in lento depois do crash.
  - Três palavras-chave do mapa fala → imagem estavam anotadas na palavra em que o corte já acontece ("dia", "lado", "tragédia"). Passaram para a palavra anterior, dentro do plano ("certo", "olhou", "impedir"). A imagem não mudou.
  - Só esses planos foram renderizados de novo e encaixados (`codigo/remendo_ms02.py`).

## Áudio
- Narração tratada em `narracao/edicoes/ms_futuro_ep02_narracao/` (124,50 s, preset expressivo e emoção dirigida).
- Master: −15,6 LUFS, pico −1,0 dBTP, LRA 3,9 LU, **sem limitador**. A voz não tem compressão.
- Expressividade no master: pior mudança +0,6 dB (frase 20; tolerância ±1 dB).
- Trilha procedural com ducking. A voz fica acima da trilha no mínimo 10,5 dB, com mediana de 23,2 dB.
- **Áudio não ouvido por mim** (só medido).

## QA (`codigo/qa_ms02.py`)
**25/29** (`saida/qa_relatorio.json`, log em `logs/qa_final.log`).
- Ritmo: 72 planos, mediana de 1,77 s, 34 cortes/min, 4 planos de rajada e 9 de respiro.
- 62 palavras-chave no plano certo, no instante em que são ditas.
- 0 cotovelos invertidos em 12.866 braços; 0 braços cruzando em 6.141 poses; sem tremor em 134 planos × personagem.
- Olho branco só nos sustos; mão nunca atravessa o chão nem a cama.
- Criminoso sem rosto; arma só apontada, sem disparo e sem sangue, sempre para o alvo.
- Rafael igual em 245 quadros; todo personagem com nome dentro do quadro (`ator_no_quadro`, nova).
- Marca d'água, estampas, legendas, gancho, final e loudness OK.

**Falhas:**
- `duracao`: 126,2 s, porque a narração tem 124,5 s.
- `camera_em_movimento`: arredonda para 95 %, mas fica logo abaixo do mínimo. Nenhum plano tem a câmera parada; a menor parcela vem dos planos curtos da rajada.
- `movimento_personagens`: arredonda para 85 %, logo abaixo do mínimo. Só 33 % dos quadros trocam a pose do corpo; é a pose segurada da atuação natural aprovada, o mesmo ponto em aberto do EP1 (84 %), do EP07 e do EP12.
- `maos_naturais_braco_vivo`: 33 % dos quadros com braço parado e a maior parada de 2,13 s, para um alvo de ~20 % e 0,7 s.
  - A maior parada é o close do olho com o reflexo da explosão e o reflexo na vitrine (115–119 s), que não têm braço em quadro.
  - O resto vem das poses seguradas.
  - É a primeira produção medida com esse alvo das mãos naturais. Não forcei mais movimento para não perder a pose segurada aprovada.

**1ª rodada no vídeo pronto: 23/28.** Achei e corrigi o personagem fora do quadro (P21 vazio; Rafael ausente no P41; Matheus cortado no P60 e no P69; vigia fora no P13), a câmera parada no P59 e as 3 palavras-chave anotadas no corte. Na 2ª rodada reforcei a aproximação da câmera em P11, P48 e P61. No total foram 9 planos renderizados de novo e encaixados (514 quadros).

## Limitações
- **Duração 126,2 s**, acima dos 120 s da diretriz, porque a narração tem 124,5 s e nada do roteiro foi cortado (decisão 6 do planejamento).
- Flutuação nas placas, que não corrigi porque está em componentes de cenografia que não posso alterar:
  - uma barra de estabelecimento do centro flutua 0,13 m (a mesma do EP1);
  - um livro do quarto flutua 0,02 m.
- Sprite 2D de carro: ele gira e desliza, mas não chega perto demais da câmera.
- O vigia e um passante contêm o criminoso (P13–P15); o roteiro não diz quem o contém (decisão 2 do planejamento).
