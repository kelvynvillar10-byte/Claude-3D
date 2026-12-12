# Minissérie "E se Matheus pudesse ver o futuro de qualquer pessoa?", EP3

Planejamento e "Matheus do futuro" aprovados pelo diretor em 12/12/2026 ("Aprovado"), com as 7 decisões propostas no planejamento.

## Vídeo (v1)
- `export/MC_ms_futuro_ep03_v1.mp4`: 134,5 s, 1080×1920, 30 qps, 4.035 quadros, h264 + aac.
- O arquivo tem ~237 MB e fica fora do git. Está versionado em partes de 16 s em `export/partes/` (corte sem recodificar; cada parte abaixo de 100 MB).
- Folha de contato: `saida/folha_contato_1qps.jpg`. Mapa fala → imagem: `saida/mapa_fala_imagem.json`. Planos: `saida/planos.json`.
- Planejamento plano a plano: `planejamento/PLANEJAMENTO.md` (65 planos).
- O roteiro foi seguido sem cortes nem alterações (`narracao_texto.txt`).

## Continuidade e mistério
- O mesmo Matheus dos EPs 1 e 2 e o mesmo Rafael (o QA `rafael_mesmo_visual` confere em 318 quadros).
- **A visão "diferente":**
  - o toque abre o anel e acende o relógio em **branco**, não em ciano;
  - a visão começa azul (a mesma rua destruída do EP2) e congela no "tudo ficou em silêncio": a música, o fogo e o burburinho cortam de uma vez;
  - a fumaça se desfaz e os prédios voltam ao normal numa fusão na MESMA câmera do centro destruído (`VAZ_rua` = câmera do `DES_rua`);
  - a rua vazia fica branca-pálida e parada, dentro da moldura oval branca.
- **Matheus do futuro** (PROPOSTA aprovada para a produção): o mesmo Matheus aos ~55 anos, grisalho, barba rala, rugas, camiseta vinho desbotada, relógio rachado.
  - Ele nunca arregala o olho e o relógio dele nunca acende (QA `velho_sem_olho_branco` e `velho_relogio_apagado`).
  - Não explica nada além do que a narração diz e some, desfeito em cacos, antes de terminar.
- **Nada é resolvido:** ninguém é mostrado como "quem deu o poder"; o segredo do Rafael fica só no sorriso e na sombra enorme na parede. Termina com o relógio entre ciano e branco e a cartela "CONTINUA NO EPISÓDIO 4".

## Cenários
- Reaproveitados (já no cache): o quarto (`QUA_cama`), o centro de manhã (`CEN_*`) e o centro destruído (`DES_*`, `INT_alto`).
- Novos: 5 placas da rua vazia (`codigo/placas_ms03.py`, receita "vazio": a rua do centro sem carros, sem gente e com as janelas apagadas):
  - `VAZ_rua`: a mesma câmera do `DES_rua`, para a fusão;
  - `VAZ_lado`: de lado, a figura atravessa de perfil;
  - `VAZ_ots`: por cima do ombro do jovem, os closes do velho;
  - `VAZ_rev`: o contraplano do jovem;
  - `VAZ_medio`: os dois de perfil, frente a frente.
- Luz "vazio" (`codigo/motor_ms03.py`): exposição −1,35, céu 0,62, bloom 0,35 a partir de 0,86, saturação ×0,55, sem luz quente. Na 1ª versão a visão branca estourava o céu e o chão.

## Padrão
- Ligado por padrão (tudo aprovado): elenco v2.1 + atuação natural, rosto v24 com olho chamativo, acabamento HD, lente cinematográfica e mãos naturais (`MN.vivo` em toda pose).
- Regras dos episódios anteriores aplicadas:
  - sentado de corpo inteiro só de perfil (P01); o close sentado (P02/P03) é da cintura para cima, em 3/4;
  - a mão de trás apoiada em cima do colchão (`mao_no_apoio`);
  - a vista de quem anda segue o passo na tela;
  - segurar outro personagem com `_ponto_de` + `_segura` + `_suaviza_bracos` (o toque no braço, a mão do velho no ombro);
  - braço de gesto por forma anatômica.

## Ajustes de encenação em relação ao planejamento
- P15: o Rafael dá de ombros em vez de coçar a nuca (a mão perto do rosto reprova na regra da mão de gesto).
- P45: o jovem chora com a expressão "preocupação" e lágrima, em vez de "desespero" (o olho arregalado fica só nos planos de susto aprovados: 19, 27, 28, 37 e 52).
- P27: a figura do velho chegando passa em primeiro plano, desfocada, e não ao fundo (no contraplano, o fundo fica atrás do jovem).
- P09: o Rafael aparece longe, na mesma calçada, e não no ponto de ônibus.
- P37: o contorno branco que prende o jovem é um halo azulado; branco puro sumia contra o fundo claro da visão.
- P53/P54: o Matheus olha o pulso com o relógio na altura do peito. A mão diante do rosto lia como "mãos ao alto".

## Correções antes do render
Achadas nos quadros de teste em resolução cheia e no pré-QA:
- Closes da rua vazia: o rosto saía cortado em cima, porque a câmera mirava sem a altura do chão (0,15 m). Corrigido em todos os closes do velho e do jovem.
- Plano médio da rua vazia: a moldura oval esconde as bordas, e o velho ficava fora. A câmera foi aberta (zoom 0,92–1,15) e o velho passou a andar até perto o bastante para pôr a mão no ombro.
- P51: as cabeças saíam do quadro.
- Tremor:
  - P37: a tentativa de mexer os braços vibrava; agora são duas tentativas lentas que travam e voltam;
  - P46: o braço do velho pulava na passagem do passo para a mão no ombro.
- `ator_no_quadro`:
  - P11: a câmera agora acompanha a chegada;
  - P18 é o insert das mãos (cabeças fora de quadro por escolha);
  - P63: o Rafael sai de quadro indo embora (fica a sombra).
- **Pré-QA final: 11/11** (`logs/preqa3.log`).

## Áudio
- Narração do diretor (ElevenLabs) tratada em `narracao/edicoes/ms_futuro_ep03_narracao/`: 132,80 s, preset expressivo e emoção dirigida; "Era ele mesmo!" +6,0 dB.
- Master: −15,8 LUFS, pico −1,0 dBTP, **sem limitador**. A voz não tem compressão.
- Expressividade no master: pior mudança −0,4 dB (tolerância ±1 dB).
- Trilha procedural de suspense (`codigo/audio_ms03.py`):
  - **silêncio total** de "Só que, de repente," (P22) até "Era ele mesmo!": só a voz, um tom agudo muito baixo, o vidro ao contrário, os passos ecoando e o coração;
  - piano triste e lento na conversa;
  - a trilha para no P53 e volta só com uma nota grave desafinada no sorriso do Rafael.
- A voz fica acima da trilha no mínimo 12,1 dB, com mediana de 27,2 dB.
- **Áudio não ouvido por mim** (só medido).

## QA (`codigo/qa_ms03.py`)
**25/29.** Medido no vídeo pronto (`QA_PLACA_LEVE=1`, log em `logs/qa_final.log`).

- OK: formato; movimento dos personagens (86 % dos quadros com ação); mapa fala → imagem (63 palavras-chave); 4.035 quadros sem erro de estado; 0 cotovelos invertidos em 10.666 braços; rigs intactos; pés sem deslizar; loudness; expressividade; trilha abaixo da voz; legendas; marca d'água; estampas; gancho (fala em 0,15 s, 1º corte em 1,59 s); final; padrão do elenco; nenhum tremor em 96 plano × personagem; olho branco só nos sustos (P27, P37, P52); 0 braços cruzando em 5.333 poses; mão no apoio (P01); Matheus do futuro sem olho branco e com o relógio sempre apagado (682 quadros); silêncio da visão (trilha zerada de 41,06 a 53,42 s e de 102,82 a 107,84 s); Rafael igual em 318 quadros; ator no quadro em 56 personagem × plano.
- FALHA `duracao`: 134,5 s (narração de 132,3 s + cartela).
- FALHA `ritmo`: 65 planos, mediana 2,03 s, 29 cortes/min, nenhum plano de rajada. É o ritmo do planejamento aprovado (conversa longa na visão branca).
- FALHA `camera_em_movimento`: 95 % dos quadros (o mínimo pede um pouco mais; nenhum plano com câmera parada).
- FALHA `maos_naturais_braco_vivo`: braço/mão parados em 31 % dos quadros, maior parada 4,40 s. Medido em janelas de 8 s: a parada de 4,4 s é o fim (relógio no insert + cartela, 128–134,5 s, sem personagem); fora dele, as maiores são 2,17 s (80–88 s, close do Matheus do futuro na moldura) e 2,03 s (8–16 s, mão segurando o celular). Sem decisão do diretor sobre isso (o EP2 teve a mesma falha).

## Limitações
- **Duração 134,5 s**, acima dos 120 s da diretriz: a narração tem 132,8 s e nada do roteiro foi cortado.
- O céu da fusão "os prédios voltaram ao normal" (P25) fica quase branco no centro da moldura: é a luz da visão branca. Os prédios continuam legíveis.
- O Whisper ouviu "um rosto" onde o roteiro diz "o rosto" (58,8 s). O áudio não foi mexido.
- O elenco novo (Matheus do futuro, `sorriso_estranho` do Rafael) segue como PROPOSTA em `personagens/elenco_v2/elenco_ms_futuro.py`.
