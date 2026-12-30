# EP14 "E se a Terra parasse de girar de repente?"

Roteiro v1 (`roteiro.md`, números conferidos) e narração do diretor (MiniMax Audio, voz dele), recebida em 29/12/2026.
- Protagonista: **Heitor** ("Pode prosseguir", 29/12/2026).
- Planejamento aprovado e produção autorizada pelo diretor ("Prosseguir", 29/12/2026), com as 6 propostas:
  - leste = direita da tela em todo o episódio;
  - carro de teste genérico com boneco de teste, sem ninguém machucado;
  - no polo, o próprio Heitor de gorro e cachecol;
  - nenhum cenário 3D novo (o mar como mapa 2D);
  - correção da costura do acabamento HD de perfil;
  - o título acima.

## Vídeo (v1)
- `export/MC_ep14_terra_parada_v1.mp4`: 104,8 s, 1080×1920, 30 qps, 3.144 quadros, h264 + aac, 84 MB (abaixo de 100 MB: versionado inteiro, sem partes).
- Folha de contato: `saida/folha_contato_1qps.jpg`.
- Planejamento plano a plano: `planejamento/PLANEJAMENTO.md` (53 planos; a fonte das tabelas é `codigo/decupagem_ep14.py`).
- O roteiro foi seguido sem cortes nem alterações (`narracao_texto.txt`).
- Mapa fala → imagem: `saida/mapa_fala_imagem.json`. Planos: `saida/planos.json`. Legendas: `saida/legendas.json`.

## Elenco
- **Heitor** (elenco v2 da minissérie) no padrão aprovado: rosto v24 chamativo, acabamento HD, mãos naturais.
- Figurantes da minissérie, em tempos desencontrados (P02, P04, P08).
- Gorro, cachecol, caneca e cadeira de praia só no P40 (desenho 2D nosso, por cima do rig; o rig não foi alterado).
- **Correção autorizada no acabamento HD** (`personagens/elenco_v2/acabamento_hd.py`): de perfil, a linha reta de pesponto do cós (±0,42 H) saía para fora do quadril (0,24 H). Agora os pespontos do quadril são recortados pela forma do jeans. Antes e depois: `planejamento/costura_antes_depois.jpg`. Diferença medida: 87 px, só na linha que sobrava.

## Cenários
- **Nenhum componente 3D novo.** As placas são o centro da minissérie (`placas_ms01.rua`) em câmeras novas e 3 horários, mais 6 sprites de objetos (`codigo/placas_ep14.py`, mapa fixo `codigo/placas_ep14.json`):
  - `CEN_geral`, `CEN_rua`, `CEN_calcada`, `CEN_medio`, `CEN_close`, `CEN_chao` (rente ao chão), `CEN_voo` (do alto, para o Heitor no ar);
  - `MD_calcada` (meio-dia, sol a pino) e `NT_calcada` (noite);
  - sprites: carro, ônibus, árvore, bicicleta, mesa de bar, contêiner de lixo.
- 15 placas em resolução cheia (1350×2400; os sprites em 900×900). O cache não vem no git: num container novo, `placas_ep14.py` refaz tudo (~2 h).
- Inserts 2D em `codigo/graficos_ep14.py`, todos desenhados por nós:
  - um globo ortográfico próprio (continentes simplificados, o Brasil destacado, polos, rotação com leste à direita);
  - velocímetro, barras de comparação (× 900, × 3,7), carro de teste e barreira, mapa do Atlântico (o mar recuando e correndo para a África);
  - balança, relógio de 24 h, calendário, cronômetro, contador de anos, os oceanos escorrendo para os polos;
  - casquinha de sorvete (o fio condutor), lanterna, balões da pergunta final, ícone de comentário, etiqueta "PARTE 2".

## Padrão
- Ligado por padrão (tudo aprovado): `ELENCO=v2 ATUACAO=natural LUZ=v22`, rosto v24 chamativo, acabamento HD, lente cinematográfica, mãos naturais (`MN.vivo`).
- Regras aplicadas: olho branco só no P07 (o único susto); sentado no chão só de perfil (P34, P40); a vista de quem anda segue o passo; mão nunca abaixo do chão; figurantes com tempos desencontrados; nada de marca de terceiros.

## Ajustes de encenação em relação ao planejamento
- **Casquinha:** de frente e 3/4 a mão segura o cone erguido ao lado do corpo (cotovelo baixo, antebraço para cima). Pela IK diante do peito, o cotovelo atravessava o corpo. A casquinha fica a uma distância do rosto que o QA aceita (mão no rosto reprova).
- **Voo (P17, P18, P22):** o Heitor deriva devagar para a direita (0,22 m/s) e a sensação de velocidade vem das linhas, do vento e dos anéis de choque. Voando a 1,2 m/s ele saía da placa: o pan trava na borda.
- **P34:** a balança vem da direita e para diante dos pés; ele se levanta e sobe nela com um pulinho. No primeiro teste ela deslizava por baixo das pernas e o poste tapava o Heitor no fim.
- **P40:** o polo fica no alto do globo, com o Heitor maior, na cadeira de praia.
- **P15:** depois do congelamento, a câmera se aproxima devagar (+6 %), como no EP13.
- **Cortes antecipados de 0,06 a 0,12 s** (P02, P06, P21, P23, P24, P25, P46, P51), para a palavra-chave nunca cair logo depois do corte (lição do EP13). A tabela do `PLANEJAMENTO.md` mantém os tempos aprovados; `codigo/decupagem_ep14.py` tem os tempos usados. O 1º corte passou de 1,05 para 0,93 s.
- **Noite (P45):** mais escura e fria que o primeiro teste (exposição −1,5), com o facho da lanterna somado à luz.

## Correções antes do render (pré-QA)
Achadas nos quadros de teste em prévia (`PREVIA_PLACAS=1`):
- P02, P15, P18, P22 sem o Heitor no quadro (o pan trava na borda da placa): o ator foi para perto do alvo da placa.
- P08: o figurante passava atrás da cabeça do Heitor.
- P12, P20, P29: legendas por cima do velocímetro e dos rótulos das barras.
- P50: os balões saíam pelo topo.
- **Pré-QA final: 8/8** (3.144 quadros sem erro, 0 cotovelos invertidos, nenhum tremor, olho branco só no P07, 0 braços cruzando, mão no chão, ator no quadro; o Heitor no ar é medido pela pelve).

## Áudio
- **Narração do diretor** em `narracao/edicoes/ep14_terra_parada_narracao/`: 103,3 s, preset expressivo, QA 13/14 (`tom_preservado` falha só no medidor; o original com o filtro de 70 Hz dá os mesmos 162,0 Hz).
- **Master:** −16,0 LUFS, pico −1,7 dBTP, LRA 2,9 LU, **sem limitador**. A voz não tem compressão.
- **Expressividade no master:** pior mudança −0,1 dB (tolerância ±1 dB).
- **Trilha procedural** (`codigo/audio_ep14.py`), marimba e pizzicato em Ré maior:
  - corta seco no "PARA" e volta tensa (Ré menor, ostinato e drone);
  - acelera com tambor no voo e no caos;
  - volta curiosa no mar e no peso;
  - grave e lenta no "o pior vem depois";
  - leve de novo no "Calma:";
  - acorde de suspense nos oceanos até o fim.
- **Silêncios:** meio segundo no "PARA" (5,32–5,85 s) e no "o chão para…" (21,64–22,17 s): trilha, ambiente e efeitos zerados.
- **62 efeitos sonoros**, baixos: gota de sorvete, passos, freio cartum, solavanco da Terra, whoosh, estrondo sônico, batida abafada do carro de teste, ventania, mar, balança, tique-taque, folhas de calendário.
- **Ducking** de −12 dB. A voz fica acima da trilha no mínimo 10,8 dB (mediana 27,8 dB).
- **Áudio não ouvido por mim** (só medido).

## QA (`codigo/qa_ep14.py`)
**25/26.** Medido no vídeo pronto (`QA_PLACA_LEVE=1`); relatório em `saida/qa_relatorio.json`.
- **OK (25):** formato; duração 104,8 s (dentro de 60–120 s); ritmo (53 planos, mediana 1,92 s, 30 cortes/min); ação visível em 91 % dos quadros; câmera em movimento em 98 %, nenhum plano parado; mapa fala → imagem (53 palavras); 3.144 quadros sem erro; 0 cotovelos invertidos em 2.964 braços; rigs intactos (a correção da costura está no commit); pés sem deslizar; loudness; expressividade; trilha abaixo da voz; legendas (118 blocos, média 2,5 palavras); marca d'água; estampas; gancho (fala em 0,15 s, 1º corte em 0,93 s); final; padrão do elenco; sem tremor; olho branco só no P07; 0 braços cruzando; mão no chão; silêncio no "PARA"; ator no quadro.
- **FALHA `maos_naturais_braco_vivo`:** braço/mão parados em 34 % dos quadros, maior parada 1,97 s. Em janelas de 8 s, as paradas longas caem nos inserts sem personagem, onde a medida de pele pega a cor do cone e dos mostradores: 0–8 s (a casquinha em macro, P03: 1,70 s), 72–80 s (o relógio, P42: 1,50 s), 88–96 s (o cronômetro, P48: 1,37 s). Nos trechos com o Heitor, a maior parada fica entre 0 e 0,77 s. Mesma limitação do EP13; sem decisão do diretor.
- Um único remendo depois do render: o P15 (quadros 632–673) renderizado de novo com a aproximação lenta e encaixado com `codigo/remendo_ep14.py`.

## Limitações
- **P09:** o Heitor miniatura no globo é pequeno (lê como figura, sem rosto legível).
- **P16:** no tombo o corpo gira em torno da pelve; o "deitado no ar" é a inclinação do rig, não uma pose nova.
- **P40:** o cachecol quase não aparece (o Heitor é pequeno no planetinha).
- **P44/P45:** o calor e o frio são efeitos 2D (ondas de calor, suor, bafo, facho); a placa é a mesma calçada em outro horário.
- **Inserts:** o globo e o mapa são desenho simplificado, não cartografia exata.
- **Placas:** os objetos que voam são sprites 2D (de lado), não malhas 3D animadas.
- **Título:** "E se a Terra parasse de girar de repente?" não aparece na fala; o roteiro começa em "Imagina tu andando na rua…".

## Como refazer
```
.venv/bin/python producoes/ep14_terra_parada/codigo/placas_ep14.py          # placas (cache fora do git)
PREVIA_PLACAS=1 .venv/bin/python producoes/ep14_terra_parada/codigo/qa_ep14.py --pre
TRABALHADORES=2 SEGMENTOS=8 MAX_PLACAS=2 setsid nohup .venv/bin/python producoes/ep14_terra_parada/codigo/cenas_ep14.py &
.venv/bin/python producoes/ep14_terra_parada/codigo/audio_ep14.py
ffmpeg -i _cache/video_sem_audio.mp4 -i saida/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest export/MC_ep14_terra_parada_v1.mp4
QA_PLACA_LEVE=1 .venv/bin/python producoes/ep14_terra_parada/codigo/qa_ep14.py export/MC_ep14_terra_parada_v1.mp4
```
Render: 3.144 quadros em ~1 h 30 min com 2 processos.
