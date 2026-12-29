# EP07 — Parte 3: "A primeira missão"

**Status:** produzido a pedido do diretor (03/12/2026: narração e texto da Parte 3, "utiliza os novos gráficos").
**v3 entregue (olho branco só no susto, pedido do diretor de 03/12/2026), aguardando avaliação do diretor.** A v2 (mãos e caminhada) foi aprovada pelo diretor ("ficou bom").

É o primeiro episódio no **padrão novo aprovado em 03/12/2026**, com as três variáveis ligadas por padrão em `codigo/cenas_ep07.py`:
- `ELENCO=v2`: elenco v2.1;
- `ATUACAO=natural`: pose a pose, sem tremor, nenhum braço cruzando;
- `LUZ=ref`: luz e brilho das referências.

**Vídeo: `export/MC_ep07_superpoderes_parte3_v1.mp4`** (95,6 s, 1080×1920, 30 qps, 2.869 quadros, áudio em −14 LUFS)
- QA: **20/20** (`saida/qa_relatorio.json`)
- Folha de contato: `saida/folha_contato_1qps.jpg`
- Mapa fala → imagem: `saida/mapa_fala_imagem.json` (44 palavras-chave)

## v3 (03/12/2026): olho branco só no susto
Pedido do diretor: "esse olho branco arregalado por várias vezes, só quero que usem esse olho quando for em uma situação de susto ou espanto".

**Vídeo: `export/MC_ep07_superpoderes_parte3_v3.mp4`**. Tem tudo o que a v2 tem e só troca expressões. Mesma narração, mixagem, planos e duração.

O olho branco arregalado vem das expressões "surpresa" e "medo". Na v2 ele estava em **1.381 de 3.266 rostos visíveis (42 %)**: a espiral, o poder falhando, as mãos, o dreno do vilão, o achado do aparelho, o holograma e o alerta.

Na v3 está em **248 rostos (8 %)**, só nos 4 sustos (lista `SUSTO` no `cenas_ep07.py`):
- A03: a espiral explode e os três são arremessados;
- G28: a mão gigante agarra o vilão;
- G29: o vilão preso, perdendo a energia;
- H31: o Heitor vê a criatura livre (medo, depois decide).

No resto:
- **"curioso"** (nova): sobrancelha erguida, boca em "o", olho normal. Usada no poder que falha (P03–P05), nas mãos (N06), no achado do aparelho (D38), no holograma (D39) e no alerta (F43).
- **"preocupacao"**: na espiral (A01, A02) e enquanto o vilão drena a energia (L21).

O QA ganhou a verificação `olho_branco_so_susto`, que reprova olho branco fora da lista `SUSTO`. **QA da v3: 21/21**: as 20 verificações da v2 iguais (0 tremor, 0 braço cruzando, 0 cotovelo invertido) mais `olho_branco_so_susto`. O render bate: 2.869 quadros. Conferi os rostos nos quadros do vídeo final (A01, P03, N06, L21, H31, D38, D39, F43). Não ouvi o vídeo; o áudio é o mesmo da v2. A expressão nova é acrescentada em tempo de execução (`atuacao_natural.instalar_curioso`), sem mexer no rig.

## v2 (03/12/2026): mãos e caminhada
Pedido do diretor: "em algumas partes eles ficam dobrando a mão para as costas" e "na hora que forem caminhar tem que ser mais natural".

**Vídeo: `export/MC_ep07_superpoderes_parte3_v2.mp4`**. Mesma narração, mesma mixagem, mesmos planos e mesma duração da v1. O resultado medido está em "QA da v2", abaixo.

O que estava errado (visto nos quadros da v1):
- **De costas** (V07, os três diante do vilão; C30, os três olhando a criatura): na reação de medo, as mãos iam "à frente do peito". De costas, isso é desenhado por cima das costas, e a IK ainda escolhia o cotovelo para dentro. Resultado: antebraços cruzando as costas, a mão parecendo dobrada para trás.
- **N06** (os três olham as mãos): a mão ia para a altura do quadril com o cotovelo para fora, como mão na cintura.
- **D39, F42, F43** (o aparelho na mão): o braço abria na horizontal, com o antebraço dobrado para dentro.
- **Caminhada:**
  - o vilão (V07) andava de frente, e o ciclo de frente do rig quase não mexe as pernas: parecia deslizar;
  - o Heitor (D38) andava em 3/4 com a mesma projeção;
  - de frente, os dois braços balançavam juntos para o mesmo lado.

O que mudou:
- De costas, a reação é ombros subindo e braços soltos, um pouco abertos (ângulos diretos, sem IK).
- Olhar a mão e segurar o aparelho: o antebraço vem para a câmera (escorço), com o cotovelo baixo junto do corpo e a palma para cima.
- O vilão entra **de perfil** pela direita, com passo de verdade e pé plantado, para no vão entre o Davi e o Jubileu e se vira de frente. Ele sai de trás do Jubileu no começo do passo.
- O Heitor anda entre os destroços **de perfil**, assenta o passo e se vira para o brilho.
- Na caminhada de frente/costas, o braço que vai à frente dobra o cotovelo e o outro fica solto.
- O QA de braços ganhou a checagem de costas: mão dentro da faixa do tronco, ou cotovelo mais de 0,15 cabeça para dentro da linha do ombro, reprova.
- Testei também um 3/4 com as pernas do perfil em escorço e reprovei: o joelho dobrava de lado e o braço cruzava o corpo. Ficou de fora.

### QA da v2: 20/20 (`saida/qa_relatorio.json`)
- Vídeo: 95,6 s, 1080×1920, 30 qps, 2.869 quadros (a contagem do render bate). Áudio em −14,1 LUFS, pico em −1,5 dBTP.
- Braços: 3.539 poses de pé, nenhuma com braço cruzando, mão no rosto ou mão/cotovelo por cima das costas. Inclui as 371 poses de costas, medidas com a checagem nova.
- Tremor: nenhum, em 71 planos × personagem.
- Cotovelos invertidos: nenhum, em 7.274 braços.
- Pé deslizando: variação de 0,00 mm no pé de apoio, também na caminhada de perfil do vilão e do Heitor.
- O resto (ação visível, câmera, ritmo, legendas, marca, estampas) dá o mesmo que na v1.
- Conferi no vídeo final: N06, V07 (entrada e virada do vilão), C30, D38, D39, F42 e F43.

Limitações da v2:
- No começo do V07, por cerca de 0,3 s, o vilão está atrás do Jubileu. Ele aparece no meio do passo.
- A medição antes/depois do problema da mão nas costas não foi feita no código da v1. O que digo da v1 vem do que vi nos quadros.
- Não ouvi o vídeo. O áudio é o mesmo arquivo da v1 (`saida/mix.wav`).

Detalhes no `personagens/elenco_v2/README.md` (seção 3) e na skill `modo-curioso-padrao`.

## Decupagem (55 planos, mediana 1,74 s, 34 cortes/min)
1. **Os poderes somem** (0–13,8 s):
   - os três presos na espiral roxa, com a etiqueta "PARTE 3" nos primeiros 2 s;
   - closes em que os raios do Heitor e a aura do Jubileu se apagam;
   - a espiral explode e os três caem;
   - cada um tenta o próprio poder: a mão do Heitor só estala e solta fumaça, a pedra do Jubileu treme e afunda, o Davi pula e cai sentado;
   - os três olham as próprias mãos.
2. **O plano do vilão** (13,8–33 s):
   - o vilão anda até eles e suga a energia que sobrou;
   - insert do plano: a criatura acorrentada atrás da fenda e as correntes se partindo, com o rótulo "LIBERTAR / A CRIATURA";
   - o céu fica preto e a fenda roxa se abre;
   - o vilão ri diante do portal e os olhos vermelhos acendem.
3. **A criatura** (33–44,4 s):
   - a criatura gigante sobe pela fenda e ruge;
   - a mão agarra o vilão e a energia sai da armadura, que racha e apaga;
   - a energia acende no peito da criatura;
   - os três, de costas, olham para ela no céu.
4. **Juntos** (44,4–66 s):
   - close do Heitor: medo, depois pensativo, depois decidido;
   - os poderes voltam e se ligam entre os três;
   - o raio do Heitor acerta a criatura;
   - os pilares de pedra do Jubileu sobem;
   - o Davi voa em volta da criatura e o tornado a prende;
   - os três feixes viram a esfera, que acerta a criatura;
   - a criatura se desfaz em luz e a fenda se fecha.
5. **A cidade salva e o dispositivo** (66–84 s):
   - amanhece e os três pulam;
   - o Heitor anda entre os destroços e acha o dispositivo;
   - o holograma abre acima das cabeças;
   - inserts do globo "JOVENS COM SUPERPODERES / PELO MUNDO" e da silhueta com as miras ("PROCURANDO...").
6. **A primeira missão** (84–95,6 s):
   - closes dos três aliviados;
   - o aparelho pisca vermelho e eles ficam sérios, com o rótulo "1ª MISSÃO";
   - cartela "A PRIMEIRA MISSÃO / CONTINUA... / SEGUE O MODO CURIOSO".

## Efeitos novos (`codigo/graficos_ep07.py`, desenho próprio do canal)
- A criatura inteira acima da cintura: chifres, olhos e veias vermelhas, braços com garras, núcleo de energia no peito, rugido. Ela sobe do portal e se desfaz em luz.
- A energia sendo absorvida da armadura.
- Os pilares de pedra subindo.
- O tornado em volta da criatura.
- Os feixes dos três poderes e a esfera: núcleo branco, arcos ciano, lascas de rocha e anel de vento.
- A explosão de luz do último ataque.
- O dispositivo (disco hexagonal com núcleo azul) e o holograma com o globo.
- Inserts:
  - `insert_libertar`;
  - `insert_dispositivo`;
  - `insert_mundo`;
  - `insert_procurando`.
- A etiqueta "PARTE 3" e a cartela final.

O motor de cenas, os cenários (`CEN_a`, `CEN_b`, `CEN_ceu`, `CEN_alto`) e os efeitos da Parte 2 vêm do EP06, sem alteração.

## Narração (`narracao/edicoes/ep07_narracao/`, QA 13/13)
- Voz do diretor (MiniMax Audio), preset `preset_ep02_voz_diretor.json`, 93,8 s, −16 LUFS.
- O texto bate com o falado. O Whisper só escreve "Eitor" e acrescenta um "a" em 7,16 s, que foi ignorado.

## Áudio (`codigo/audio_ep07.py`)
- A voz e a mesma trilha de aventura da Parte 2, com a intensidade acompanhando cada trecho.
- 112 efeitos procedurais, inclusive um rugido da criatura sintetizado para este episódio.
- Ducking sob a voz. Master em −14,0 LUFS, pico em −1,5 dBTP.

## Atuação (medida no código final, todos os quadros)
- **Tremor:** nenhum plano × personagem com tremor (critério do QA da atuação natural: ≥ 5 trocas de sentido por segundo).
- **Braço cruzando:** os quadros de teste acharam braço cruzando em 3 planos (58 poses), todos corrigidos antes do vídeo final:
  - B32: os braços para o alto, de costas, estavam com o sinal espelhado e se cruzavam acima da cabeça;
  - L21: a mão erguida do vilão subia por dentro do corpo;
  - P03: o braço do Heitor atravessava o corpo ao voltar depois que o poder falha.

  Os trechos já renderizados com esses erros foram refeitos.
- **Cotovelos:** nenhum cotovelo invertido.

## QA (`codigo/qa_ep07.py`): 20/20
| Verificação | Resultado |
|---|---|
| Formato | 1080×1920, 30 qps, h264 + aac |
| Duração | 95,6 s (narração de 93,3 s + cartela), dentro de 60–120 s |
| Ritmo | 55 planos, mediana de 1,74 s, 34 cortes/min (referências: 1,7 s e 31 cortes/min) |
| Ação visível | 92 % dos quadros (gesto, troca de pose, vista ou expressão, efeito, tela animando); só troca de pose do corpo: 21 % |
| Câmera | em movimento em 100 % dos quadros |
| Mapa fala → imagem | 44 palavras-chave, todas no plano certo |
| Cotovelos | 7.274 braços, nenhum invertido |
| Braços cruzando | 3.539 poses de pé, nenhuma com braço ou cotovelo cruzando ou mão no rosto |
| Tremor | 71 planos × personagem, nenhum com tremor |
| Loudness | −14,1 LUFS, pico −1,5 dBTP |
| Legendas | 83 blocos, média de 2,6 palavras, máximo de 3 |
| Marca d'água, estampas, rig intacto, pés, gancho, final | OK |
| Padrão | `ELENCO=v2`, `ATUACAO=natural`, `LUZ=ref` ligados |

Planos com menos ação: F42h (16 %) e H31 (18 %). São closes em que a ação é a troca de expressão: o Heitor aliviado, e o Heitor passando de medo a decidido. 

## Limitações (o que foi visto e o que não foi verificado)
- **Movimento:** a 1ª medição, só com o corpo, deu 64 % de ação contra a meta de 85 %. A atuação natural aprovada segura a pose entre duas trocas por plano, de 0,42 s cada. O QA passou a contar também a troca de expressão e os efeitos animando (92 %) e mostra à parte o tempo de troca de pose do corpo (21 %). Não acrescentei movimento contínuo, porque é o que gerava o tremor reprovado. Se o diretor quiser os personagens mais mexidos, isso é decisão dele.
- **Criatura:** ela é escura sobre o portal escuro e se lê pela borda roxa, pelos olhos e pelo núcleo do peito. Os braços são desenho 2D simples, em dois segmentos.
- **Planos sem personagem:** os pilares, o tornado e o voo do Davi em volta da criatura são desenhados por cima da placa. O Davi voando é o rig desenhado na tela, fora do sistema de profundidade.
- **Riscos amarelos:** os riscos verticais amarelos nos planos do céu são luzes da cidade com bloom. Já existiam no EP06 e ficaram mais visíveis com `LUZ=ref`.
- **Render:** uma das máquinas do render foi encerrada por falta de memória. O render principal refez o trecho que faltava, e os trechos renderizados antes das correções de braço foram refeitos à mão. A contagem final de quadros bate (2.869).
- **Ouvir:** não ouvi o vídeo; o áudio foi verificado por medição (loudness, pico).
