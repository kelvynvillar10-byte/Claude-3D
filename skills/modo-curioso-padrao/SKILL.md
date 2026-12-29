---
name: "modo-curioso-padrao"
description: "Padrão de produção dos vídeos \"E se…?\" do Modo Curioso, medido em 24 referências, com decupagem reversa plano a plano de 3. Use ao roteirizar, animar, editar ou revisar qualquer vídeo do canal."
---

# Padrão Modo Curioso

Base: 23 vídeos de referência medidos quadro a quadro (o v22, enviado pelo diretor em 05/12/2026, é a referência de CENÁRIO, APROXIMAÇÃO DE CÂMERA e EFEITOS: ver a seção 12; o v23, de 06/12/2026, é a referência de EDIÇÃO: ver a seção 13) (≈36 min, ≈105 mil quadros; o v21 é a referência de ANIMAÇÃO de personagem: câmera por fluxo óptico, cortes, cor em Lab, OCR das legendas, áudio EBU R128) + revisão visual de 1 quadro por segundo. Números = mediana (faixa típica p25–p75). Guia visual com gráficos: https://claude.ai/artifact/D6R7BkymKEDAH7QLAZFYgt

## 0. Regras fixas do canal (valem sempre, acima de tudo)
- Nada de personagens, logos, marcas ou trechos com direito autoral. As referências citam anime, jogos e pessoas reais — nós NÃO. Não copiar personagem nem arte de terceiros: recriar no nosso estilo. Exceção decidida pelo diretor no EP02: a NARRAÇÃO pode citar o nome de um produto como fã ("PS5", "GTA 6"); na IMAGEM nunca há logotipo, arte, fonte, mapa ou design de terceiros (console, controle, jogo e cidade sempre genéricos, desenho próprio).
- Nunca usar foto real de criança.
- Temas de guerra só em tom sério.
- **Identidade oficial (fonte da verdade: `docs/IDENTIDADE_OFICIAL.md` no repositório Claude-3D; ver seção 0.1).**
- Marca d'água em todo vídeo novo: exatamente **"MODO CURIOSO"**, tudo em maiúsculas, no canto superior direito ("MODO" branco com 60 % de opacidade, "CURIOSO" em amarelo #ffc21f, fonte condensada, ~30 px em 1080 de largura), fixa do início ao fim.
- Camiseta de TODO personagem oficial: estampa exatamente **"Modo Curioso"** (M e C maiúsculos). Nunca o @ de outro produtor nem qualquer marca de terceiros. Marca DENTRO do cenário (telas, envelopes, fichas, placas, letreiros, faixas): exatamente **"MODO CURIOSO"**, tudo em maiúsculas (ID-004).
- Efeitos sonoros baixos, por baixo da voz.
- **Voz (padrão do diretor desde 03/12/2026): preset EXPRESSIVO** (`NARRACAO_PRESET=narracao/pos/preset_expressivo.json`). A interpretação gerada pelo diretor é a direção:
  - sem compressão, sem equalização de timbre, sem destaque e sem ganho por frase;
  - pausas da própria gravação (só o teto de 0,7 s);
  - o grito fica mais alto que a fala, como foi gerado;
  - narração em −19 LUFS / −1,5 dBTP (a −16 LUFS o limitador achatava o grito);
  - o QA `expressividade_preservada` mede o nível de cada frase em relação à mediana, antes e depois (±1 dB);
  - na mixagem, a voz não leva compressão e a diferença entre fala e grito é medida no master.
  - **emoção dirigida (vale para TODA narração nova, mesmo que chegue sem emoção):** grito (texto em MAIÚSCULAS) fica pelo menos +3,5 dB acima da mediana das frases e fala citada com "!" pelo menos +1,5 dB (referência: a narração do EP08). Quem ficar abaixo sobe até o mínimo (até +6 dB); QA `emocao_dirigida`. Isso devolve o volume da emoção, não a interpretação: o grito com voz de grito vem da geração (texto em MAIÚSCULAS, marcações de emoção do ElevenLabs).
- Voz (regra anterior, de 26/11/2026, para narrações sem a interpretação final): pausas dirigidas por intenção na pós-produção (`narracao/pos/`): suspense e revelação até 0,7 s, surpresa até 0,5 s, ação até 0,15 s, nunca ≥ 0,8 s; pausa sem pontuação > 0,25 s vira 0,10 s. NUNCA acelerar com rubberband (gera eco/voz duplicada) nem mudar o tom; a velocidade se ajusta na geração.
- Personagens reutilizáveis entre temas, trocando só a roupa.

## 0.1 Identidade oficial (decisões ID-001 a ID-004, de 25/11/2026 — prevalecem sobre qualquer instrução antiga)
| ID | Decisão |
|---|---|
| ID-001 | Narração com voz sintética licenciada, de características semelhantes às referências, sem clonar a identidade vocal de ninguém. Perfil alvo e teste de aprovação em `docs/IDENTIDADE_OFICIAL.md`. |
| ID-002 | Todo personagem oficial veste a estampa "Modo Curioso" no peito: Nunito ExtraBold, serigrafia fosca, centrada, com 50–60 % da largura do peito. Em camiseta média ou escura, "Modo" #f2efe8 + "Curioso" #ffc21f; em camiseta clara, as duas palavras em #1f2a44. A estampa recebe a sombra do tecido e segue o tronco e as dobras; completa de frente, comprimida em 3/4, ausente de perfil e nas costas. Em figurino que não é camiseta, vai como patch bordado no peito. Sempre a partir do arquivo-mestre vetorial, nunca redigitada nem gerada por IA de imagem. |
| ID-003 | Grafia: camiseta = **"Modo Curioso"** (M e C maiúsculos); marca d'água = **"MODO CURIOSO"** (tudo maiúsculo). Qualquer outra grafia é erro. |
| ID-004 | Marca dentro dos cenários (telas, envelopes, fichas, placas e elementos visuais de identificação): sempre **"MODO CURIOSO"**, tudo em maiúsculas, a partir do arquivo-mestre, legível e sem abreviação. Permanente. A única aplicação em maiúsculas e minúsculas é o vestuário dos personagens ("Modo Curioso"). |

## 1. Formato
- Vertical 1080×1920, 30 qps (60 opcional).
- **Duração (diretriz permanente, 26/11/2026):** formato principal de 1 a 2 min (60–120 s); vídeo longo só como formato especial, quando o tema justificar. Definir pela força do tema e pela necessidade narrativa: não prolongar artificialmente, não cortar informação importante só para caber em 2 min. (Referências medidas: 81–141 s, mediana 91 s.)
- ~47 planos por vídeo; 31 cortes por minuto (30–33).

## 2. Roteiro
- **0–1 s, gancho.** Duas aberturas:
  - Parte 1: "E se tu acordasse amanhã e realmente ___?!" (8 de 20). A frase vem quebrada em 3–5 legendas dentro do 1º segundo.
  - Continuação: ação já em andamento com nome próprio ("O Pedro acordou sendo de borracha…", "O Otávio fugiu da cadeia…") ou "Tu é o Pedro e tem o elemento ___" (12 de 20).
- Narração em 2ª pessoa ("tu", "tua mão") + um personagem nomeado vivendo a situação.
- **Cada poder vira ciência com NÚMERO REAL mostrado na tela**: densidade 0,92, 194 dB, 1,00 atm, 21 % O₂, 120 m/s, tempo de reação 0,16 s, 3 mm, 700 kg, 4.000 bar, ×20.000. Um conceito a cada 8–12 s.
- Contraste "no filme × na vida real".
- Gag físico a cada 10–15 s; rival/antagonista no meio; clímax perto de 70–75 %.
- Foreshadowing: sombra gigante na parede, detalhe que só se explica na próxima parte.
- **Final (últimos 5 s):** "Segue aí" (18 de 20) + gancho de série "pra ver ___ na parte dois" (14 de 20) e/ou pergunta para comentário "Comenta aí: qual ___ tu queria ter?" (7 de 20).
- Narração rápida e contínua: ≈195 palavras/min, sem pausas longas.

## 3. Personagens
- 2D chapado (ou toon com cara de 2D): cores lisas, 1 tom de sombra, contorno fino escuro opcional; cabeça grande e redonda; olhos pequenos escuros com brilho que viram brancos e arregalados no susto; SOBRANCELHA GROSSA carrega a expressão; pálpebra meio fechada = tédio/convencido; boca simples (linha, "o", aberta).
- Animação base: pose a pose com pose segurada; SEM sincronia labial (boca fixa no plano; a fala vai na legenda); piscada ocasional; o movimento vem muito da câmera e dos efeitos.
- **Atuação natural (aprovada pelo diretor em 03/12/2026, padrão da Parte 3 em diante):** `personagens/elenco_v2/atuacao_natural.py`, que substitui a tabela `MOV`.
  - Cada troca de pose cai numa batida da fala: antecipação, passa um pouco do ponto e assenta, em 0,42 s.
  - Depois a pose fica SEGURADA de 1 a 2 s, só com a respiração; quem se mexe nesse tempo é a câmera.
  - No máximo 2 trocas por cena de reação, separadas por ≥ 1,2 s. Em grupo, 0,07 s de diferença entre os personagens.
  - Reações prontas: medo, guarda, fala, poder, inquieto, caído, voo.
  - **Proibido:**
    - tremor: 5 ou mais trocas de sentido por segundo, cada uma acima de 0,8°;
    - cabeça balançando sem parar; a cabeça só acompanha a respiração e o peso, ±0,6°;
    - braço cruzando o corpo: mão passando do meio do corpo, antebraços ou braços (ombro→cotovelo) em X, cotovelo atravessando o peito;
    - mão de gesto tapando o rosto: a mão fica a ≥ 0,75 cabeça do centro do rosto;
    - joelhos para dentro e pernas cruzadas;
    - de costas, mão ou antebraço por cima das costas (parece a mão dobrada para trás): de costas a reação é ombros subindo e braços soltos um pouco abertos, nunca mão à frente do peito.
  - Olhar a mão ou segurar um objeto de frente/3/4: antebraço vindo para a câmera (escorço), cotovelo baixo junto do corpo, mão do próprio lado.
  - Caminhada que precisa se ler como passo: de PERFIL (pé plantado, braço oposto à perna), depois parar e virar. De frente, o ciclo quase não mexe as pernas: use só para poucos passos.
  - **Natural, nunca robótico (diretor, 10/12/2026):** olhar antes de mover, peso trocando de pé, tempos e velocidades desencontrados entre figurantes, assimetria nas poses, reação antes da ação; nenhum gesto igual em sincronia.
  - **Arma aponta para o alvo** (diretor, 10/12/2026): a pistola segue o antebraço (cotovelo → mão) na tela, nunca o lado do corpo; o cano nunca volta para quem segura. Em ponto de vista ("em sua direção"), braço em escorço para a câmera. Pré-QA `arma_aponta_alvo`.
  - **Seguir alguém = às escondidas** (diretor, 10/12/2026): espiar pelo canto do vidro ou da parede, meio corpo atrás da coluna, recuar quando o outro olha, avançar em trechos curtos.
  - **Ir ao chão de PERFIL** (diretor, 10/12/2026): de 3/4 o agachamento só abre as pernas. Ajoelhar (canela para trás) e se jogar de bruços girando nos joelhos.
  - **Vista de quem anda = direção do passo na tela** (diretor, 10/12/2026): passo de lado = perfil; para a câmera = frente; para longe = costas. De perfil indo em profundidade parece andar de lado.
  - **Mãos naturais e braço vivo** (pedido do diretor, 10/12/2026; APROVADO pelo diretor em 10/12/2026, "Ficou bom assim, pode aprovar": padrão dos próximos episódios; prova em `producoes/prova_maos/`, versão B). Módulo `personagens/elenco_v2/maos_naturais.py`, fora do rig: `MN.instalar(P); MN.ativar(True)`.
    - **Unha** em todo dedo: placa clara e rosada na ponta, com borda fina; no dorso e de lado, nunca na palma (referência v24).
    - **Pega correta:** cada objeto diz o que fica atrás e o que fica na frente dele. No celular (`MN.Celular`), a palma fica atrás, as pontas dos dedos aparecem na borda de trás e o polegar fica na frente, sobre a tela, rolando a tela. O aparelho fica em pé na tela. Nunca um objeto colado por cima da mão aberta.
    - **Dedos vivos sem ruído:**
      - leque de repouso: o indicador menos dobrado, o mínimo mais;
      - na troca de gesto, os dedos chegam em sequência (indicador 0,03 s, mínimo 0,09 s);
      - os dedos relaxam no ritmo da respiração;
      - no gesto segurado, eles relaxam aos poucos.
    - **Braço vivo** (`MN.vivo(P, fpose, t)`): cada articulação tem um atraso (braço 0,05 s, antebraço 0,08 s, punho 0,11 s, com acomodação). Na pose segurada, o braço afunda devagar com o peso (até 5°/7°) e acompanha a respiração (3,1 s) e a troca de peso (3,8 s), com os dois lados fora de sincronia. Amplitude pequena demais (±1,5–3°) não aparece na tela: medir no VÍDEO, não só nas poses.
    - Medido na v24 (braços e mãos, `tools/analise/movimento_personagem.py --pele --ref`, só a pele com a cor do rosto, para o fundo laranja/bege parado não entrar na conta): o braço fica parado em 20 % dos quadros, a maior parada é de 0,67 s e o movimento é pequeno e contínuo (0,41 px/q, continuidade +0,45). Na prova: hoje (A) 47 %, 1,63 s; com mãos naturais (B) 20 %, 0,50 s, 0,59 px/q, +0,63. Alvo: no máximo ~20 % de braço parado e nenhuma parada acima de 0,7 s.
  - Olho branco arregalado (surpresa/medo): SÓ em susto ou espanto de verdade (pedido do diretor, 03/12/2026). Descoberta, dúvida, poder que falha e coisa aparecendo usam "curioso": sobrancelha erguida, boca em "o", olho normal. Tensão usa "preocupacao". Cada episódio lista os planos de susto e o QA reprova olho branco fora deles.
  - O QA (`braco_cruzando`, com a mão nas costas, e `tremor`) roda no vídeo inteiro antes da entrega.
- Nível acima (referência v21, a mais animada: movimento local 3× a mediana, 19 % da tela em movimento): bonecos 2D recortados com membros girando nas juntas e interpolação suave com easing, animados NO 1 (todo quadro muda, nada de quadro repetido).
  - Sempre vivo: mesmo parado, respira (sem balançar a cabeça e sem tremor; ver "Atuação natural").
  - Expressão troca DENTRO do plano nas batidas da fala (surpreso → olhos apertados "><" → bravo), 2–3 trocas por close.
  - Toda ação tem antecipação → golpe → overshoot e assentamento; ciclos completos de corrida.
  - Soco termina em quadro de impacto (estilhaços brancos sobre azul-marinho, 1–2 quadros).
  - Use esse nível nos momentos de poder e ação; no resto, o nível base basta.
- Antagonista pode ter mais detalhe que o herói. Multidões = mesmo modelo variando roupa, cabelo e pele.
- **ELENCO PADRÃO: elenco v2.1 (aprovado pelo diretor em 03/12/2026, vale da Parte 3 em diante)**, em `personagens/elenco_v2/` (README com todas as medidas). Ative com `ELENCO=v2 ATUACAO=natural LUZ=ref`. São cópias dos rigs aprovados, que continuam intactos.
  - **Proporção das referências:**

    | Personagem | Altura | Cabeças |
    |---|---|---|
    | Heitor | 1,55 m | 5,6 |
    | Jubileu (terra, o mais forte) | 1,48 m | 5,4 |
    | Davi (voo, o mais comprido) | 1,62 m | 5,8 |
    | Vilão de armadura (patch "Modo Curioso") | 1,95 m | 6,6 |

    Pescoço curto (0,1–0,15 cabeça); a manga cobre o ombro.
  - **Corpo:**
    - braços e pernas fortes, com músculo discreto (volume no contorno e uma linha fina só na pele à mostra);
    - pernas em leve "A" (1,6°), com um vão leve e os pés retos;
    - calça sem marca no joelho.
  - **Rosto no estilo das referências** (`estilo_ref.py`):
    - sem contorno preto, sombra suave e pele em degradê;
    - olho pontinho com brilho (branco redondo no susto) e sobrancelha grossa e curta, desenhada por cima da franja;
    - nariz em tracinho, boca pequena;
    - cabelo em bloco com arco de brilho.
  - **Cores:**
    - pele pêssego-alaranjada: Heitor #fcc07a / sombra #eaa362, Davi #fdca8c, Jubileu #95603a, vilão #d69c66;
    - cabelo do Heitor #4a3833;
    - roupas e estampa iguais (ID-002).
  - Nunca copiar rosto, cabelo ou roupa de personagem das referências: o estilo é parecido, o personagem é nosso.
- Elenco do canal — **Heitor (v3, rig base; no vídeo novo use a cópia do elenco v2.1 acima)**: 10–12 anos, ~4 cabeças de altura, cabeça redonda, SEM bochecha rosada, cabelo liso castanho-escuro com franja lateral (#3a2316 / sombra #24140a / brilho #5c3a25), olhos castanhos (#6a3d20), pele #ffd9c2 (sombra #efb594), camiseta azul #3d80d8 (sombra #2b61b0, gola #2855a0) com a estampa "Modo Curioso" no peito ("Modo" #f2efe8, "Curioso" #ffc21f, Nunito ExtraBold), calça jeans #34507f (sombra #243a60) com barra dobrada #4a6b9f, tênis branco #f6f4f0 com faixa azul. Vistas: frente, 3/4, perfil, costas; expressões: neutro, feliz, surpreso, triste, assustado, preocupado, bravo, pensativo, sonolento.
- **Rig oficial do Heitor: v2.2** (v2 aprovado em 25/11/2026; v2.1 ombros arredondados e v2.2 braço encaixado um pouco abaixo da linha do ombro, para o ombro não subir — ambos aprovados em 27/11/2026), em `personagens/heitor/rig_v2/` no repositório Claude-3D. É vetor 2D por código (skia-python), com esqueleto, 4 vistas, 5 dedos por mão e rosto paramétrico. Nunca redesenhar o Heitor nem gerá-lo por IA de imagem: sempre posar o rig. Regras de animação verificadas por script:
  - Cotovelo só dobra no sentido anatômico. De perfil, o antebraço vai para a frente. De frente ou de costas, um cotovelo acima do ombro nunca aponta para a cabeça; aceno, "mãos ao alto" e punho erguido têm o antebraço PARA CIMA. Use a IK com escolha automática do cotovelo.
  - Pé de apoio plantado (deslize zero) em caminhada, corrida e parada.
  - Troca de desenho de olho (pequeno escuro ↔ arregalado branco) escondida por uma piscada; troca de boca com a boca quase fechada.
  - Objeto segurado preso ao ponto de pega da mão. Com a palma para a câmera, o objeto aparece NA FRENTE da mão.
  - Estampa "Modo Curioso" nunca espelhada (inclusive nas vistas viradas para a esquerda).
  - No cenário 3D: fundo estático do Blender + Heitor 2D posicionado e escalado por âncoras 3D → 2D (altura 1,40 m), com sombra de contato no chão.
- Elenco do canal — **Juca e Jandira** (adultos, casal do EP02; aprovados em 27/11/2026), rig adulto **v1.1** em `personagens/adultos/` (mesmo rig do Heitor, sem alterá-lo: cópia própria por personagem; 5 cabeças de altura; braço encaixado 0,10 H abaixo da linha do ombro). Juca: ~28 anos, pele morena, cabelo crespo curto preto, barba rala, camiseta verde #2f8f5f com "Modo Curioso", moletom cinza, chinelo; 1,75 m em cena. Jandira: ~27 anos, cabelo longo ondulado castanho-escuro com risca lateral, cílios, camiseta roxa #7a55c7 com "Modo Curioso", jeans, tênis branco com faixa roxa; 1,65 m em cena. Expressões extras: vidrado, irritada, desconfiada; rosto com olheira e barba por fazer (0–1). Poses e objetos genéricos do EP02 em `personagens/adultos/poses.py`.

## 3.1 Animação dinâmica (diretriz permanente do diretor, 27/11/2026)
- **Princípio:** aparência de animação 3D cinematográfica, com personagens vivos, câmera dinâmica e acontecimentos acompanhando a narração. Em cada cena, algo está acontecendo; piscada e respiração sozinhas não bastam.
- **Personagens:**
  - caminhada com ciclo completo, corrida, mudança de direção e fuga;
  - braços, pernas, tronco e cabeça naturais;
  - reações (surpresa, medo, curiosidade, susto, alívio) e olhar dirigido aos objetos;
  - interação física com objetos e cenário; mudança de postura e deslocamento no ambiente.
  - Ninguém congelado na mesma pose por vários segundos. Toda ação tem início, desenvolvimento e conclusão, sem repetição mecânica.
- **Câmera:**
  - nunca parada a cena inteira;
  - travelling lateral e frontal, aproximação e afastamento, zoom controlado, câmera acompanhando o personagem;
  - mudança de ângulo, câmera baixa, plano aberto, close expressivo, movimento ligado à ação.
  - A câmera conta a história.
- **Cenário vivo** quando fizer sentido: tecido ao vento, poeira e partículas, água ondulando, vegetação balançando, objetos reagindo a impacto, luz e sombra acompanhando os acontecimentos. Nada de movimento aleatório só para preencher.
- **Ação e narração conectadas:** cada trecho falado tem representação visual. Perigo = ver o perigo se aproximando; descoberta = reação visual; ação = acompanhar o desenvolvimento.
- **Ritmo e montagem:** dinâmico, sem cortes aleatórios. Alternar planos rápidos (ação/impacto), médios (desenvolvimento), closes (emoção/descoberta) e abertos (ambiente/escala). Referência de **1,5 a 2 s por plano** nas sequências dinâmicas.
**Aprovado pelo diretor em 27/11/2026: a cena de prova `producoes/teste_animacao_dinamica/` é o PADRÃO de animação a partir do EP02** ("Ficou muito melhor… quero isso mesmo… essa ficou boa, aproveite"). O que vale:
- As imagens acompanham a narração conforme ela passa. Pode trocar de cena rápido e voltar a uma cena anterior.
- Em todo plano há **aproximação de câmera, expressões e movimentos** dos personagens.
- Efeitos ligados à ação: zoom brusco, tremida no impacto, borrão de movimento, poeira, sombra que passa.
- Ferramentas: `producoes/teste_animacao_dinamica/codigo/atuacao.py` (trajeto sem pé deslizando, virar, pulo, tropeço, câmera que acompanha sem revelar a borda, poeira) e o QA `qa_teste.py` (movimento por quadro, câmera, mapa fala → imagem, cotovelos, pés).
- Linha de base aprovada (mesmo trecho do EP01): 13 planos em 19,7 s, mediana de 1,35 s, câmera em movimento em 100 % dos quadros, 91 % dos quadros com ação visível.

**Reforço do diretor (27/11/2026), vale para o próximo vídeo:**
- **Movimento o tempo todo.** Nenhum personagem estático: em todo plano o personagem está fazendo alguma coisa (andando, correndo, reagindo, olhando, gesticulando, interagindo); respiração e piscada não contam como ação. A câmera também está em movimento em todos os planos.
- **O vídeo acompanha a narração, palavra a palavra.** Tudo o que a narração diz aparece na tela no momento em que é dito:
  - objeto citado: é mostrado;
  - ação descrita: acontece;
  - perigo: se aproxima;
  - número: vira rótulo.
- **Mapa fala → imagem:** a decupagem é feita a partir dos tempos das palavras (`voz_palavras.json`). Cada termo-chave do roteiro recebe um evento visual.
- **Metas do QA para o próximo vídeo:**
  - 100 % dos planos com câmera em movimento;
  - personagem em ação em todos os planos em que aparece;
  - nenhuma pose parada por mais de ~1 s;
  - cada termo-chave da narração com evento visual em até ±0,3 s da palavra;
  - planos de 1,5–2 s nas sequências dinâmicas.
- **Medida do EP01 (linha de base, para comparar):**
  - 41 planos; locomoção em 1; troca de expressão dentro do plano em 6;
  - travelling/pan em 3 dos 34 planos com cenário; zoom mediano de 10 % no plano;
  - só 3 planos entre 1,5 e 2 s, e 12 acima de 3 s;
  - cenário parado (só vento, sombra e pata em 2D).

## 4. Cenários
- Ambientes com perspectiva real e materiais (madeira, tijolo, azulejo, grama, asfalto, pedra) e MUITOS objetos de contexto (prateleiras, letreiros, fios, plantas, carros, toldos). Profundidade com desfoque no fundo, névoa quente ao longe e primeiro plano desfocado às vezes.
- Inserts científicos em fundo escuro (azul-marinho ou roxo) com bokeh e partículas: átomos como esferas ou blocos com a letra (H azul, O vermelho), moléculas, neurônios, raio-x holográfico azul, câmera térmica (roxo → laranja → amarelo, com escala e mira), visão noturna verde, corte de pele/estômago, Terra e Lua no espaço.

## 5. Luz, sombra e cor (alvos medidos)
- Brilho médio 53 % (46–56); saturação 39 % (35–46); contraste 17 %.
- Luz MOTIVADA e quente: sol dourado rasante pela janela, abajur, poste, tocha. Noite azul-roxa com uma fonte laranja.
- Sombras com tinta roxo-azulada (Lab a ≈ +7, b ≈ −10); altas luzes quentes (b ≈ +19).
- Vinheta forte: cantos com ~62 % do brilho do centro (57–66 %).
- Bloom nas luzes, poeira/partículas no feixe de luz, grão de filme leve.
- **Luz padrão (aprovada em 03/12/2026): `LUZ=ref`.** Ajustes sobre a grade da cena:
  - bloom 0,70 a partir de 0,70;
  - saturação ×0,86;
  - exposição +0,5, e mais +0,3 em cena escura.
  - Medido: aproxima a saturação e o halo das referências. Em história noturna, a luma fica abaixo dos 0,43 das referências, para não apagar o clima.
  - O tom de luz X1 continua sendo aplicado no personagem.

## 6. Câmera (nada fica parado: só 7,5 % dos planos sem movimento)
| Movimento | % dos planos | Valores |
|---|---|---|
| Push-in lento | 62 % | 5,9 %/s (3,3–9,8); total 9 % no plano (5,5–15) |
| Tilt | 24 % | 16 % da altura |
| Pan | 22 % | 14 % da largura |
| Crash-zoom | 13 % | +40 % ou mais no plano |
| Chicote (whip) | 11 % | 0,13 s; 8 por minuto |
| Giro (roll) | 10 % | ~6° |
| Pull-out | 10 % | −7 %/s; total −13 % |
| Pull-out forte (revelação) | 6 % | −40 a −80 % no plano |
- Curva de velocidade: ease-out em 52 % dos planos, ease-in-out em 26 %, ease-in em 13 %.
- Punch-zoom: +7 % em 0,18 s (forte: até +75 %), 5 por minuto.
- Tremida curta de impacto: 28 por minuto, amplitude ~1,4 % do quadro, 0,25–0,6 s.
- "Mergulho de escala": zoom contínuo enorme (×20 ou mais) da mão até a pele, as células e os átomos.

## 7. Cortes e ritmo
- Plano mediano 1,7 s (1,15–2,33); 10 % abaixo de 0,73 s e 10 % acima de 3,2 s.
- Episódio de AÇÃO de série (v21): mais rápido, 52 cortes/min e plano mediano 1,0 s.
- Ritmo constante (≈0,5 corte/s), um pouco mais rápido entre 50 % e 80 % do vídeo e mais calmo nos últimos 10 %.
- Primeiro corte em ~1,9 s.
- Transições: corte seco (dominante), chicote, fusão rápida (1,7/min), flash branco raro (0,9/min). Quadros segurados ~5/min em momentos de suspense.

## 8. Efeitos que se repetem
- Rótulo com linha-guia e número grande ("160", "80 kg", "0,16 s", "1,00 atm"), branco ou amarelo, fonte arredondada.
- Medidas: régua, seta de força ("+10", "×8"), contador (tempo, dB, °C), barra de medidor.
- Partículas: poeira dourada, faíscas, bolhas, vapor, letras flutuando sobre objetos.
- Poderes (v21): grito = anéis de choque transparentes saindo da boca + rachaduras se espalhando no vidro quadro a quadro; levitação = contorno brilhante e corpo subindo devagar; raio-x azul; gelo; feixes de energia. Vilão gigante pode ser 3D detalhado contracenando com heróis 2D.
- Personagem "fantasma" translúcido azul para comparar (pessoa média, intangível, invisível).
- Quadro de impacto: silhuetas claras sobre linhas radiais em 1–2 quadros.
- Inset redondo (lupa) mostrando detalhe; tela dividida ao meio com linha de luz para comparar.
- Telas: celular na mão com app de vídeo e views; ficha "CONFIDENCIAL"; notebook com loja.

## 9. Legendas
- CAIXA ALTA, fonte condensada bold (ex.: Roboto Condensed 800), branca, contorno escuro #1a110c com ~12 % do tamanho da letra + sombra deslocada.
- 2–3 palavras (média 2,9); 0,8 s por bloco (0,63–1,0); ~68 blocos por minuto; troca exatamente na fala.
- Letra com ~3 % da altura da tela; bloco com ~46 % da largura.
- Posição: terço inferior é o padrão (centro a 70–80 % da altura em 41 % das legendas; 60–70 % em 24 %). Sobe para 15–30 % (topo) quando o rosto ou a ação estão embaixo. Nunca cobrir o rosto.
- Destaque: uma palavra-chave ou número em amarelo-dourado #ffc21f em ~42 % dos blocos.
- Entrada: pop sutil de 97 % para 100 % em 2 quadros (sem quique exagerado).
- Falas de personagem entre aspas.

## 10. Áudio
- −14 LUFS integrado (−14,3 a −14,0); LRA ~3,7 LU; pico −0,8 dBTP.
- Graves ~29 % da energia; banda de voz ~44 %.
- ~1,6 eventos sonoros por segundo (whoosh, impacto, pop em cada corte e efeito), sempre baixos por baixo da voz.
- Narração contínua com música de fundo e ducking.
- Voz oficial (ID-001): voz sintética LICENCIADA, criada a partir de uma descrição de características gerais (masculina, 25–35 anos, médio-grave e quente, ~111 Hz, rápida ~5,5 sílabas/s, expressiva, português do Brasil com "tu" e vocabulário gaúcho). NUNCA clonar a voz das referências ou de qualquer pessoa sem autorização por escrito. Fornecedor recomendado: ElevenLabs Voice Design, sujeito ao teste de amostra. Candidata atual (26/11/2026, escolhida pelo diretor, ainda não aprovada como ID-001): MiniMax `Portuguese_CaptivatingStoryteller`, gerada pelo diretor no site MiniMax Audio e finalizada em `narracao/pos/` (−16 LUFS na narração; mix final −14 LUFS). EP02: narração com a voz do próprio diretor (autorizada por ele), tratada com o preset `narracao/pos/preset_ep02_voz_diretor.json` (`NARRACAO_PRESET=`), que contém os agudos da voz grave.

## 12. Referência v22 (05/12/2026): cenário, aproximação e efeitos — o alvo dos próximos vídeos
Pedido do diretor: "nos próximos vídeos seja exatamente parecido os detalhes do cenário, a aproximação da câmera nos personagens, os efeitos". Medição e notas em `docs/dados/referencias/v22/` (`notes.md`); nossa medição do EP10 v2 com a mesma ferramenta em `docs/dados/referencias/nossos/ep10_v2/`. Copiar o ESTILO, nunca o personagem, o @ do criador, a história ou interface de rede social.

| Medida | v22 | EP10 v2 (nosso) | Alvo |
|---|---|---|---|
| Cortes por minuto | ~35 (filtrado; o pulso do brilho engana o detector) | 25 | 31–35 |
| Plano mediano | 1,5 s | 2,2 s | 1,5–1,7 s |
| Crash-zoom / chicote / pull-out forte | ~15 % / ~10 % / ~8 % dos planos | 0 / 0 / 0 | ≥ 1 de cada a cada 15–20 s |
| Push-in | +8,8 %/s | +5,5 %/s | 6–9 %/s, ease-out |
| Brilho (luma) | 0,53 | 0,70 | 0,50–0,56 |
| Saturação | 0,41 | 0,29 | 0,38–0,44 |
| Vinheta (canto ÷ centro) | 0,60 | 0,78 | 0,58–0,64 |
| Sombra L / a / b | 20 / +6,7 / −11,7 | 35 / +3,4 / −4,3 | sombra mais escura e roxa |
| Luz alta b (calor) | +27 | +18,5 | +20 a +27 |
| Movimento local (personagem/efeito) | 1,29 | 0,69 | ≥ 1,0 |
| Legenda: duração / largura do bloco | 0,79 s / 45 % | 1,36 s / 69 % | 0,8 s / ~46 % (blocos mais curtos) |
| Áudio: LUFS / graves | −14,0 / 39 % | −15,7 / 16 % | −14 / trilha com mais grave, voz por cima |

- **Aproximação (contagem visual dos 71 planos):** ~27 % close (cabeça e ombros, rosto com 40–60 % da largura, câmera na altura do peito olhando um pouco para cima, alto da cabeça a 5–15 % do topo, legenda sobre o peito), ~21 % médio, ~30 % aberto/plongée com multidão, ~23 % insert/detalhe (inclui super close do olho). Plano por cima do ombro (ombro/cabeça desfocados em primeiro plano) nos diálogos e confrontos.
- **Cenário:** rua noturna azul-roxa com janelas quentes, asfalto molhado com poças refletindo, portas de aço com pichação genérica, toldos listrados, postes, fios, cartazes colados, carros e vans, prédio com estandartes coloridos, vitrines com interior. Multidões de 30–60 figurantes variados. Profundidade de campo forte (fundo bem desfocado nos closes). Textura de papel leve na pele e na roupa; contorno de luz colorida (rim) na silhueta. Flashback dentro de moldura oval escura.
- **Efeitos:** aura que contorna a silhueta e PULSA; partículas/vagalumes subindo; linhas de energia no corpo; rachadura com luz no chão; campo de força; fogo 2D com faíscas; flash branco raro; tremida forte nos impactos (~35 trechos/min). Transições especiais em momentos-chave (no máximo 2–3 por vídeo): tela rasgando como vidro, cena virando desenho a lápis, quadro dentro de rolo de filme, fade para branco.
- **Antes de usar como padrão:** fazer uma cena de prova com esses alvos (grade de cor nova, closes baixos com desfoque, cenário mais carregado, efeitos) e apresentar ao diretor lado a lado com o padrão atual. `LUZ=ref` continua o padrão aprovado até ele decidir.
- **Regra do diretor (05/12/2026): TODOS os cenários no nível de detalhe das referências** ("quero que mantenha os detalhes de todos os cenários igual aos vídeos de referência"). Em toda rua/bairro: componente `detalhe_urbano` (`cenografia/componentes/detalhe_v22.py`: pichação genérica nas portas de aço, rodapés e muretas; cartazes colados; estandartes; sujeira e manchas no chão) além de postes, fios, toldos, carros e vitrines. Nada de fachada lisa e rua limpa. Pichação e cartaz sempre genéricos (formas, sem marca nem nome de terceiros); a única marca legível é "MODO CURIOSO".
- **Por que a v22 parece "mais viva" (medido, 05/12/2026):** principalmente LUZ e separação figura-fundo (fundo mais escuro e frio, personagem quente e claro, contorno de luz) e VOLUME no personagem (lado iluminado e lado na sombra); o foco raso ajuda, mas é secundário. Movimento: o corpo nunca para (balanço lento do tronco, peso trocando de pé, braços com atraso), a câmera nunca para (aproximação contínua + flutuação), autocorrelação do movimento 0,36 × 0,15 nossa (movimentos mais longos e contínuos, menos "pose e para").
- **`LUZ=v22` (PROPOSTA, EP12 em diante até o diretor decidir):** `producoes/ep12_muro_parte2/codigo/estilo_v22.py` — grade (bloom 0,38, saturação ×1,12, sombra roxa, vinheta e grão no acabamento), `volume()` no personagem por cima do X1 (sem mexer no rig), `foco()` pela profundidade de cada pixel (fundo suave atrás do personagem em foco; o ator do primeiro plano no "por cima do ombro" desfocado), `acabamento()` (vinheta forte, aberração leve nas bordas, papel e grão), `crash()` e `chicote()` com giro. No `cenas_ep12.py`: corpo vivo em `_parado_natural` (tronco ±2°, peso ±1,8 cm, braços pendulares; a cabeça compensa e fica quase parada), câmera com +2,5 %/s contínuos além do movimento do plano e flutuação de ±5 px, vertigem no espanto, flashback em moldura oval sépia.

## 13. Referência v23 (06/12/2026): a EDIÇÃO — etiquetas, lupa, rastro, legenda que se move
Pedido do diretor: "analisar quadro por quadro e manter as edições exatamente como os vídeos de referência utilizam". Medição e notas em `docs/dados/referencias/v23/` (`notes.md`). Mesmo estilo da v22 (cidade noturna azul, janelas quentes, closes, OTS). Copiar o ESTILO, nunca os personagens, o @ do criador ou a história.

| Medida | v23 | v22 |
|---|---|---|
| Planos/min (detector) · plano mediano | 43,9 · 1,33 s (chicotes inflam a contagem) | 34,6 (filtrado) · 1,5 s |
| Push-in · crash-zoom · chicote · giro (planos) | 39 · 12 · 8 · 9 de 81 | quase todo plano · ~15 % |
| Tremida | 42 trechos/min, só nos impactos | 35/min |
| Luma · saturação · vinheta | 0,42 · 0,49 · 0,47 | 0,53 · 0,41 · 0,60 |
| Sombra L/a/b · luz alta L/a/b | 12/+12/−22 · 60/+13/+17 | 20/+7/−12 · 80/·/+27 |
| Legendas: palavras · s/bloco · destaque | 2,8 · 0,70 · 36 % | 3,5 · 0,79 · 26 % |
| Legenda no terço de baixo / meio / alto | 66 % / 22 % / 12 % | ~todas embaixo |
| Áudio | −14,1 LUFS, voz 39,9 % | −14,0 LUFS |

- **Etiqueta de dado** quando a narração cita número, medida ou nome de coisa: texto branco pequeno com a unidade junto do objeto, sem caixa, com pop, fio fino opcional (`graficos_ep12.etiqueta`). Ex.: "70 kg", "35 mil N", "5,1°".
- **Lupa circular** com o detalhe ampliado e borda branca fina (`graficos_ep12.lupa`, aplicada no quadro final pelo `_lupa` do plano); **anéis de mira/impacto** em volta do personagem nos momentos fortes (`graficos_ep12.aneis`).
- **Rastro de movimento** em corrida, salto e queda: 3 cópias semitransparentes do corpo nos instantes anteriores (`com_rastro` no `cenas_ep12.py`) + linhas de velocidade.
- **Transformação numa só tomada** (1 s) emendada num chicote com borrão; estilhaço de vidro/clarão no impacto; parede explodindo com destroços na direção da câmera; super close do olho.
- **Câmera**: ease-out na maioria dos planos (chega rápido e assenta), push-in contínuo ~5 %/s, tilt para cima para o gigante, crash-zoom/chicote/tremida só nos impactos.
- **Legenda que se move**: sobe para o meio/alto quando o rosto ou a ação está no terço de baixo (nunca cobre o rosto).
- **Final de série**: gancho de suspense com personagem misterioso ("segue aí pra ver… na parte N").
- **Paralaxe de velocidade**: nuvens/objetos de primeiro plano passando rápido quando o personagem corre num cenário vazio (`graficos_ep12.nuvens_passando`).

## 14. Referência v24 (09/12/2026): ATUAÇÃO — olhos, expressões, peso, boca na fala
Arquivo `snaptik_7716399568790818055_v3.mp4`; medidas e notas em `docs/dados/referencias/v24/` (`notes.md`). Só o estilo:
personagens, @ do criador, história e painéis com nomes são de outro criador e não se copiam.

| | v24 | v23 | v22 |
|---|---|---|---|
| cortes/min · plano mediano | 35,4 · 1,37 s | 43,9 · 1,33 s | 46,3 · 1,17 s |
| push-in | 74 % dos planos, +5,1 %/s | 48 % | 49 % |
| crash-zoom · chicote | 4 · 2 | 12 · 8 | 14 · 9 |
| tremida | 37/min | 42/min | 35/min |
| luma · sat · vinheta | 0,49 · 0,43 · 0,67 | 0,42 · 0,49 · 0,47 | 0,53 · 0,41 · 0,60 |
| movimento local | 1,03 | 2,35 | 1,29 |
| legenda | y 0,65, 3,6 palavras, 0,72 s | y 0,74 | y 0,71 |

- **Olho com branco visível sempre** (esclera pequena + pupila + brilho); no susto cresce; pálpebra corta o branco; "> <" no esforço;
  fechado no pensar/doer. Choro: lágrimas escorrendo, olho marejado, bochecha e nariz corados, boca tremendo.
- **Boca acompanha a fala** (troca de forma a cada 2–3 quadros), piscadas e olhar dirigidos; o rosto nunca fica congelado.
- **Peso**: agachar, inclinar e tremer ao levantar; carga como contrapeso; preparação antes do susto, passa do ponto e acomoda.
- Câmera chegando em quase todo plano; mergulho rápido só no susto/impacto; planos de emoção de 2–4 s.
- Raio-X/rótulo no corpo quando a narração explica algo físico; POV e por cima do ombro nas conversas.
- **Situação (09/12/2026): APROVADO pelo diretor** (atuação v24 "Aprovo"; acabamento HD com as variantes D e E "Assim está bom"). Padrão dos
  próximos episódios: rosto v24 com olho chamativo (`rosto_v24.ativar(True, chamativo=True)`), boca na fala, lágrima, "> <";
  acabamento HD (`personagens/elenco_v2/acabamento_hd.py`: malha, sarja, pespontos, gola canelada, cabelo em mechas/cachos, sombra da
  silhueta que segue o gesto, manga até 70 % do braço com sombra, dobras e manchas leves, tênis detalhado; `final_hd` e desfoque de
  movimento vetorial); câmera que APROXIMA por ênfase sem corte (revelação ~×3,6, emoção ~×4,6, decisão ~×4,0; abre para o corpo na ação),
  sem flutuação nem sacudida, e nenhum tremor no rosto ou no corpo. Prova de referência: `producoes/prova_hd/`. O olho ARREGALADO continua
  só no susto.
- **Camiseta comprida e tênis por personagem (variante F, APROVADA 09/12/2026, "Aprovo também")**: a camiseta desce 0,17 H abaixo da
  cintura (`CAMISA` no `acabamento_hd.py`); tênis em 4 modelos nossos (corrida, cano alto, skate, robusto) por personagem (`TENIS_ELENCO`
  ou `esp["tenis_modelo"]`), com marca só em símbolo próprio (raio, lupa, seta dupla, hexágono). Nunca marca de terceiros.
- **Lente cinematográfica (APROVADA 09/12/2026, "Aprovei assim")**: o fundo desfoca conforme a câmera se aproxima do personagem, como
  nas referências (medido: close 4,9–5,5 px de gaussiano equivalente em 1080; plano geral ~1 px). Módulo `cenografia/nucleo/lente_cine.py`:
  raio = 24 px × (px por m no foco ÷ 1650)² × |1 − foco/distância|, bokeh de disco em luz linear, sem halo, rampa contínua com o zoom,
  primeiro plano desfocado por cima (OTS). No `render_cena`, no lugar de `V22.foco`:
  `LC.aplicar(img, z, al, fm, LC.px_por_m_placa(Pc.f, camr["zoom"], fm))`.

## 15. Decupagem reversa das três referências (09/12/2026): MONTAGEM plano a plano

Feita olhando todos os planos da v22 (95), da v23 (81) e da v24 (82). Documento: `docs/dados/referencias/DECUPAGEM_REVERSA_REFERENCIAS.md`. Ferramenta: `tools/analise/decupagem_reversa.py VIDEO SHOTS_JSON SAIDA`.

| | duração mediana | planos ≤ 0,4 s | planos ≥ 2,5 s |
|---|---|---|---|
| v22 | 1,17 s | 27 % | 13 |
| v23 | 1,33 s | 16 % | 9 |
| v24 | 1,37 s | 5 % | 17 |
| nosso EP10 v2 | 2,20 s | 1 plano | 16 |

Escala na v24: close 27 %, plano médio 23 %, americano 23 %, geral 13 %, insert 13 %. O plano geral só situa.

O que fazer (montagem, câmera e gráficos; não mexe em personagem nem em rig):
- **Rajada de 3–5 cortes de 0,2–0,33 s**, câmera parada, pose mudando um pouco a cada corte, nas frases de ênfase (2 a 4 por vídeo). Alternar com planos de respiro de 2,5–4,8 s.
- **Legenda no alto** quando o rosto ou a ação ocupa o meio e a parte de baixo do quadro.
- **Por cima do ombro em todo diálogo**, com cabeça desfocada em primeiro plano; o personagem do fundo desfoca quando o da frente fala.
- **Sequência de emoção em 3 planos:** close falando → close mais perto com a emoção → médio ou americano com o gesto do corpo.
- **Mergulho com lupa circular** até o insert explicativo e saída fechando a lupa.
- **Rótulo curto ancorado no ponto da ação** ("70 kg", força com comparação, um sentido).
- **Quadro de impacto** de 2 quadros (silhueta com raios) ou estrela + anel + poeira, com a câmera parada no impacto.
- **Transições com motivo:** clarão da cor do poder, íris para flashback, chicote com borrão, desfoque total, zoom para dentro da boca ou do olho.
- **Personagem novo em um plano** de 0,9–1,3 s, com push-in e pose que o define. A mesma reação repetida em vários personagens, um plano curto para cada.
- **Insert de mão em POV** para objeto com informação, com fundo desfocado.
- **Plano final de respiro** de 2,5–4,8 s com o gancho da próxima parte.

O rosto das três (olho com branco em quase todo close, lágrima, "> <", rubor) foi aprovado em 09/12/2026 (rosto v24 + olho chamativo). O olho ARREGALADO continua só no susto.

## 11. Checklist antes de entregar
1. Gancho dentro do 1º segundo, quebrado em 3–5 legendas.
2. Pelo menos 6 números reais na tela, cada um com rótulo grande.
3. Plano mediano entre 1,5 e 2,0 s; nenhum plano parado sem câmera, salvo suspense.
4. Push-in na maioria dos planos, com ease-out.
5. Sombras roxo-azuladas, luz quente motivada, vinheta, grão.
6. Legendas: 2–3 palavras, amarelo em ~4 de cada 10, sem cobrir rosto.
7. −14 LUFS, efeitos baixos, voz sem aceleração.
8. Marca d'água exatamente "MODO CURIOSO" (maiúsculas) + camisetas com exatamente "Modo Curioso" (M e C maiúsculos) + toda marca dentro do cenário com exatamente "MODO CURIOSO" (ID-004).
9. Nenhum personagem, logo ou pessoa real de terceiros.
10. Final com "Segue aí" + gancho de parte 2 ou pergunta para comentário.
11. Personagem:
    - elenco v2.1 (`ELENCO=v2 ATUACAO=natural LUZ=ref`), cópias dos rigs oficiais;
    - 0 cotovelos invertidos (`verificar_cotovelos.py`);
    - 0 quadros visíveis com braço, cotovelo ou mão cruzando o corpo, ou mão no rosto (`braco_cruzando`);
    - 0 planos com tremor contínuo (`tremor`);
    - pé de apoio sem deslize;
    - estampa legível de frente e em 3/4.
12. Marca dentro do cenário ("MODO CURIOSO") nunca cortada nem coberta pelo personagem ou por objetos: oclusão medida quadro a quadro = 0.
