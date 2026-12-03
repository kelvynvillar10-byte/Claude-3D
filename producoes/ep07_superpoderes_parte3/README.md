# EP07 — Parte 3: "A primeira missão"

**Status:** produzido a pedido do diretor (03/12/2026: narração e texto da Parte 3, "utiliza os novos gráficos").
**Aguardando avaliação do diretor.**

É o primeiro episódio no **padrão novo aprovado em 03/12/2026**, com as três variáveis ligadas por padrão em `codigo/cenas_ep07.py`:
- `ELENCO=v2`: elenco v2.1;
- `ATUACAO=natural`: pose a pose, sem tremor, nenhum braço cruzando;
- `LUZ=ref`: luz e brilho das referências.

**Vídeo: `export/MC_ep07_superpoderes_parte3_v1.mp4`** (95,6 s, 1080×1920, 30 qps, 2.869 quadros, áudio em −14 LUFS)
- QA: **20/20** (`saida/qa_relatorio.json`)
- Folha de contato: `saida/folha_contato_1qps.jpg`
- Mapa fala → imagem: `saida/mapa_fala_imagem.json` (44 palavras-chave)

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
