# EP11 — "E se você voltasse 100 anos no passado no Brasil?"

**Status:** produzido a pedido do diretor, com o roteiro e a narração dele. **v1 entregue em 05/12/2026, aguardando avaliação.**
- Pedido: "Fazer esse vídeo longo bem detalhado e sem erros, analisar cena por cena e fazer ser bem interessante".
- **Formato especial longo:** a duração é a da narração (648,7 s) mais a cartela final. Fica fora da faixa principal de 60–120 s por decisão do diretor. Nada foi esticado nem cortado.

**Vídeo: `export/MC_ep11_100_anos_v1.mp4`** (650,6 s ≈ 10 min 51 s, 1080×1920, 30 qps, 19.518 quadros, crf 20, 250 MB)
- O arquivo inteiro passa do limite de 100 MB do GitHub e não vai para o repositório: foi enviado direto ao diretor. No repositório ele está em **4 partes** em `export/partes/` (cortadas sem recodificar, mesma qualidade): parte 1 (0–166 s), parte 2 (166–334 s), parte 3 (334–499 s), parte 4 (499–651 s).
- Para juntar de novo: `ffmpeg -f concat -safe 0 -i lista.txt -c copy MC_ep11_100_anos_v1.mp4` (lista com as 4 partes em ordem).
- QA: **24/24** (`saida/qa_relatorio.json`).
- Folha de contato (1 quadro a cada 4 s): `saida/folha_contato_1q4s.jpg`.
- Decupagem cena por cena: `DECUPAGEM.md`.
- Mapa fala → imagem: `saida/mapa_fala_imagem.json`.

**Versão 16:9 em tela inteira: `export/MC_ep11_100_anos_v1_16x9.mp4`** (pedido do diretor em 05/12/2026: "Quero que faça o 16:9 em tela inteira"; 650,6 s, 1920×1080, 30 qps, crf 20, 269 MB). Aguardando avaliação.
- Mesmo vídeo, mesma narração, mixagem, planos e tempos; a imagem foi refeita para a tela larga (não é o vertical com bordas):
  - as 43 placas renderizadas de novo na horizontal (mesma câmera, saída deitada, lente ×1,4);
  - inserts desenhados numa tela virtual larga e reduzidos para 1920×1080; telas divididas lado a lado;
  - legendas menores (70 px; topo 18 %, base 79 %); a cabeça de quem está em pé nunca sai pelo alto (`manter_cabecas`);
  - reenquadrados à mão: B06, A06b (celular erguido), E08a (casal fora de trás do carro), K04 (rótulo acima da legenda) e os balões de pensamento (M03, M04, G12).
- Como gerar: `FORMATO=16x9` em `placas_ep11.py --fixar` e em `cenas_ep11.py` (cache em `_cache_16x9/`, saídas em `saida_16x9/`, chaves em `saida/placas_chaves_16x9.json`); o vertical continua igual sem a variável.
- No repositório em **4 partes** em `export/partes/` (`MC_ep11_100_anos_v1_16x9_parte1..4.mp4`: 0–124 s, 124–302 s, 302–472 s, 472–651 s); o inteiro foi enviado direto ao diretor.
- QA: **24/24** (`saida_16x9/qa_relatorio.json`); folha de contato `saida_16x9/folha_contato_1q4s.jpg`.
- Limitações: o mesmo rosto em faixa branca do Dudu deitado visto de cima (K01) que existe no vertical; a placa do quarto de hoje (do EP09) acusa um livro 2,3 cm acima do apoio (igual ao vertical).

Padrão aprovado, ligado por padrão em `codigo/cenas_ep11.py`:
- `ELENCO=v2`;
- `ATUACAO=natural`;
- `LUZ=ref`.

## O que tem no vídeo
- **316 planos** em 16 blocos: gancho, o despertar no quarto de 1926, a capital, a cidade pequena, a fazenda de café, a venda, a fábrica, o lazer, a saúde, a política, a noite, a máquina do tempo e o final. Os planos são pensados para cortar nas palavras-chave da narração, que é contínua.
- **O "você" é o Dudu** (do EP10), de camiseta "Modo Curioso" e jeans no meio de 1926: a roupa de hoje é a piada visual e o fio condutor.
- **2026 × 1926:** cada "não existe…" vira um ícone genérico de hoje que é riscado.
  - Netflix, YouTube, TikTok, WhatsApp e Google aparecem **só na fala e na legenda**, como no EP02.
  - Na imagem não há logotipo nem cor de marca: os ícones de vídeo e de streaming são azul-petróleo e roxo.
- **Fatos:** só os números e as datas que a narração diz (1888, 1926, 1928, 1943; República Velha 1889–1930).
  - Artur Bernardes aparece só em manchete de jornal, sem retrato.
  - Abolição e desigualdade racial aparecem em imagem simbólica e respeitosa (corrente partida, caminho com barreiras).
- **Marca dentro do cenário:** o cabeçalho dos jornais de 1926 é "MODO CURIOSO" (ID-004). As placas 3D só têm textos da época: lojas da rua, "SECOS E MOLHADOS", "CINEMA", folhinha "1926".

## Revisão cena a cena (05/12/2026)
Revisei os 316 planos em folhas de contato e em quadros de teste, e corrigi:
- **Enquadramento:**
  - num subcorte, a câmera agora corrige o pan para os atores ficarem no quadro (`manter_atores`);
  - quando dois atores não cabem, ela abre o zoom até caberem;
  - na beira da cama, o Dudu senta de fato na beira do colchão e não fica mais cortado pela borda.
- **Bonde:** câmera nova (C_bonde e BONDE_SPR, lente de 24 mm, mais aberta). O bonde chega por trás do Dudu, em perspectiva, tocando a sineta. Antes ele quase não aparecia.
- **Luz:**
  - a cidade pequena à tarde tinha um véu claro;
  - o quarto à noite saía com a parede amarelo estourado e a cama brilhando em vermelho;
  - a oficina do relojoeiro saía laranja estourado.
  - Cada caso foi medido e recebeu uma grade própria em `luz()`.
- **Atuação:**
  - braços de perfil no sentido certo, com trava de cotovelo;
  - batidas novas de cabeça e de gesto em vários planos;
  - mesas do café com os dois sentados nas cadeiras;
  - o lavrador visível entre as fileiras de café;
  - compressa na testa (não nos olhos).
- **Gráficos:**
  - relógio e prato no inserto do fogão;
  - fila de eleitores com os homens separados;
  - o carimbo "EM VIGOR" fora da legenda;
  - o título dos subcortes de inserto abaixo da marca d'água.

## Pré-QA de atuação (todos os quadros)
- 0 cotovelos invertidos (24.184 braços verificados);
- tremor: nenhum;
- 0 braços cruzando;
- olho branco arregalado só no susto (lista `SUSTO`: O02a, a máquina do tempo acende);
- **mão e braço nunca atravessam o apoio** (`mao_no_apoio`): 1.248 verificações em 21 planos (cama, banco, mesa), nenhuma falha;
- sentado de corpo inteiro só de perfil;
- caminhada de perfil;
- nenhuma mão nas costas.

## Narração
- Narração do diretor, tratada em `narracao/edicoes/ep11_narracao/`: 648,7 s, 137 frases, QA 14/14.
  - Preset expressivo, com emoção dirigida.
  - O original foi preservado.
  - Maior pausa interna: 0,5 s.
- No master (`saida/audio_qa.json`):
  - −15,6 LUFS, pico −1,0 dBTP, **sem limitador**;
  - voz sem compressão;
  - expressividade preservada: pior mudança de 0,5 dB, dentro do limite de ±1 dB.

## Trilha e efeitos
Trilha procedural feita aqui, sem biblioteca externa (`codigo/audio_ep11.py`). É um choro de época: violão de 7 cordas na baixaria, cavaquinho no contratempo e flauta. A flauta toca só na rua, no lazer e no final.
- **Viagem:** pad misterioso.
- **Sombra** (saúde e política): o violão dedilha sozinho, em menor.
- **Noite:** arpejo lento.
- **Máquina do tempo:** suspense crescendo.
- A trilha abaixa 12 dB sob a voz. **Margem nova:** onde a voz soa, a trilha fica sempre pelo menos 10 dB abaixo dela.
  - Antes, finais de frase ditos baixinho ficavam só 4,8 dB acima.
  - Medido nas palavras: mediana 27,4 dB, **mínimo 15,3 dB**.
- 404 efeitos baixos, ligados às ações (`saida/sfx.json`): sineta do bonde, cascos, buzina antiga, galinha, projetor, disco, rádio, carimbo, corrente, máquina do tempo.
- **O áudio final não foi ouvido** (não há como ouvir aqui). O nível da trilha é uma escolha medida: se o diretor achar alto ou baixo, é o ajuste de um número (`db(-14)` em `audio_ep11.py`).

## Elenco (PROPOSTA, aguardando aprovação do diretor)
Personagens originais de 1926 em `personagens/elenco_v2/elenco_ep11.py`, com figurino da época, no estilo do elenco v2.1. Nenhum rig aprovado foi alterado.
- O Dudu (EP10) faz o "você".
- O resto do elenco:
  - senhores de linho, de feltro e de colete;
  - senhora e moça de chapéu cloche, e a Lia;
  - operário, lavrador e lavradora;
  - Seu Bento (dono da venda);
  - o doutor;
  - o relojoeiro.

## Cenários
Novos, no Blender, com câmeras em `codigo/placas_ep11.py` (41 placas): quarto de 1926 (manhã e noite), capital de 1926, cidade pequena, fazenda de café, venda, fábrica, consultório e farmácia, oficina do relojoeiro. A tabela completa está em `DECUPAGEM.md`.

Carroça e cavalo, galinhas e fumaça das chaminés são desenho 2D no compositor.

## Limitações conhecidas
- **Áudio não ouvido.**
- **"Ao" (55,7 s):** o alinhamento marcou essa palavra num trecho de quase silêncio. A legenda dela pode entrar uma fração de segundo antes.
- **Pose segurada:** a atuação natural (padrão aprovado) segura as poses. Em planos sentados ou deitados, o corpo troca de pose em ~20 % dos quadros. A câmera se move em todos os planos.
- **Planos abertos:** em alguns planos de estabelecimento (praça, cafezal, fábrica) as pessoas aparecem pequenas, de propósito.
- **Render retomado:** o container reiniciou no meio do render, e seis segmentos foram cortados por falta de memória com 3 processos. Eles foram completados a partir do quadro onde pararam, com 2 processos. Medi a diferença entre quadros em cada emenda: as duas maiores caem em cortes de plano (C03b→C03c, E10→E10s1). Nas outras emendas a diferença é normal, sem pulo nem quadro corrompido.
- **D06 ("outro mundo"):** plano aberto de cima, com o Dudu pequeno no meio da rua; é o plano com menos ação (12 %). A carroça saiu porque o desenho 2D de lado ficava maior que o Dudu nesse ângulo.
