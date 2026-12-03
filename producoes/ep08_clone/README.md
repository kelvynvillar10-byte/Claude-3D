# EP08 — "O clone do José"

**Status:** produzido a pedido do diretor (03/12/2026: "Isso, Claude, pode produzir o vídeo"). **v1 entregue, aguardando avaliação do diretor.**

Padrão aprovado em 03/12/2026, ligado por padrão em `codigo/cenas_ep08.py`:
- `ELENCO=v2`: elenco v2.1;
- `ATUACAO=natural`: pose a pose, sem tremor, nenhum braço cruzando;
- `LUZ=ref`: luz e brilho das referências.

Também segue as regras do diretor:
- olho branco arregalado só em susto ou espanto (lista `SUSTO`);
- nenhuma mão dobrada nas costas;
- caminhada que precisa se ler como passo é feita de perfil;
- narração expressiva com emoção dirigida.

**Vídeo: `export/MC_ep08_clone_v1.mp4`** (137,4 s, 1080×1920, 30 qps, 4.123 quadros)
- QA: **21/22 (única falha: duração)** (`saida/qa_relatorio.json`)
- Folha de contato: `saida/folha_contato_1qps.jpg`
- Mapa fala → imagem: `saida/mapa_fala_imagem.json`

## Narração
- A narração é do diretor, tratada em `narracao/edicoes/ep08_narracao/`: 135,8 s, QA 14/14, preset expressivo, emoção dirigida. Texto em `narracao_texto.txt`.
- A voz entra na mixagem **sem compressão e sem ganho por frase**: é o mesmo arquivo `voz_final.wav`.
- **Expressividade medida no master** (`saida/audio_qa.json`): cada uma das 33 frases é comparada com a mediana das frases, na voz e no master, nos quadros em que a voz está ativa.
  - Diferença máxima: 0,8 dB (frase 22), dentro do limite de ±1 dB.
  - Os gritos continuam acima da mediana no master: +3,8 dB (frase 15) e +5,4 dB (frase 16).
- Master: −15,9 LUFS, pico −1,0 dBTP, LRA 4,8 LU, **sem limitador**. O ganho do master é o menor entre −14 LUFS e o pico em −1 dBTP. Como os gritos têm pico alto, o pico limitou e o master ficou em −15,9 LUFS, não em −14.
- Trilha procedural:
  - dó maior a 104 BPM, que vira lá menor e mais lenta a partir das malas na calçada (R46);
  - abaixa 10 dB sob a voz; os efeitos abaixam 5 dB.
- 126 efeitos sonoros (`saida/sfx.json`).

## Elenco (PROPOSTA, aguardando aprovação do diretor)
Todos no estilo do elenco v2.1, em `personagens/elenco_v2/elenco_ep08.py`. Nenhum rig aprovado foi alterado.
- **José**: camiseta verde-oliva "Modo Curioso" em casa; uniforme azul "Modo Curioso" no trabalho.
- **O clone**: idêntico ao José, como diz a narração. Quem é quem se lê pela roupa e pela história: o clone fica com o uniforme e, promovido, usa terno com patch "Modo Curioso".
- **A esposa**: cabelo longo ondulado, camiseta coral "Modo Curioso".
- **O chefe**: grisalho, de bigode, terno cinza com patch "Modo Curioso".

## Cenários (reaproveitados)
- **Sala do EP02**, com as 7 câmeras: sofá, TV, mesa, porta. À noite, o céu escurece.
- **Gabinete do EP04**: a sala do chefe, a mesa do José e a do clone.
- **Rua aprovada da E6** com um **sobrado** novo no lote de y 4 a 12 (muro, portão, varanda no 2º andar). Câmeras novas:
  - CASA_a: calçada, muro e portão;
  - CASA_b: a varanda vista de baixo;
  - CORRE: a calçada da corrida.
- A placa RUA (câmera do EP04) foi renderizada mas não entrou no corte; a corrida ficou na CORRE.

## Decupagem (64 planos, mediana 1,83 s, 28 cortes/min)
1. **A ideia** (0–9,3 s; A01, A01b, B02, B03): o José exausto no trabalho, a pilha de papel crescendo e o calendário virando; no sofá, a lâmpada da ideia; uma cópia translúcida sai dele e vai trabalhar.
2. **A compra** (9,3–18,9 s; C04–C07): o notebook no sofá, o anúncio das cópias, o pagamento ("fortuna", notas voando), a cartela "3 dias" e a caixa na porta que se abre com o clone (susto).
3. **Idênticos** (18,9–25,2 s; D08–D11): os dois lado a lado, a mesma voz e o mesmo jeito de andar.
4. **O combinado** (25,2–30,0 s; E12–E14): a lista da rotina, o uniforme entregue e o José apontando a porta.
5. **A vida boa** (30,0–38,4 s; F15–F19): dormindo até tarde, o videogame, a pizza no sofá.
6. **O clone no trabalho** (38,4–43,6 s; G20–G22): os papéis passam para a pilha de "feito", o gráfico sobe e o chefe aplaude.
7. **As coisas ficam estranhas** (43,6–60,2 s; H23–J30): os dias passando no sofá; a esposa compara; o clone lava a louça, arruma, faz compras e entrega flores; o José dá de ombros.
8. **O flagra** (60,2–70,1 s; K31–L34b): o José chega com o salgadinho e encontra os dois abraçados no sofá (susto); o grito "QUE PALHAÇADA É ESSA?".
9. **A resposta dela** (70,1–83,7 s; M35–N38): a esposa responde e aponta o que o clone faz; o José destruído; a decisão de expulsar o clone.
10. **O bilhete** (83,7–98,0 s; O39–P43): a manhã, o bilhete na mesa e o susto lendo; as mãos na cabeça; a corrida até a empresa.
11. **O gerente** (98,0–101,3 s; Q44, Q44b): o chefe aperta a mão do clone de terno, com a placa "GERENTE"; o José de boca aberta (susto).
12. **As malas** (101,3–121,8 s; R45–T52b): a volta para casa, as malas na calçada (susto), a esposa no portão e o clone na varanda gritando "IRMÃO, PODE FICAR TRANQUILO!".
13. **A moral** (121,8–137,4 s; U53–U55): o José na calçada com as malas, ao entardecer, e a câmera se afastando; o crachá riscado; a varanda, o clone pisca e a casa e a família riscadas ("versão melhorada").

## O que foi corrigido antes do render (pré-QA de atuação)
- **Tremor:**
  - o "jogando" do EP02 balança os braços a ~3 Hz. Agora o corpo vai a 30 % desse ritmo e só os polegares seguem rápidos;
  - o aplauso do chefe foi para a metade da velocidade;
  - a pizza vai à boca uma vez, sem ficar em loop;
  - o manuseio dos papéis ficou mais lento.
- **Mãos na cabeça (P42):** a IK trocava de solução no meio da subida (cotovelo pulando). Agora a subida interpola os ângulos até a pose final.
- **De costas (F17, K32):** braços soltos, um pouco abertos, sem mão por cima das costas. O `pose()` inverte o sinal dos braços de costas; isso foi levado em conta.
- **Olho branco:** a esposa começava o I29 com "surpresa" por 2 quadros; agora começa com "sorriso".
- **Controle:** é desenhado entre as mãos de verdade, porque o corpo do elenco v2 é mais largo que o do EP02.
- **Enquadramento:**
  - no gabinete, o José e o clone ficam sentados atrás da mesa;
  - na corrida, o José passa pelo centro da placa e à frente do vaso;
  - no R46, o José para ao lado das malas;
  - na varanda, o corpo é cortado na linha inclinada do corrimão da frente, e o clone e a esposa saem pela porta-janela.

## QA
**QA: 21/22** (`saida/qa_relatorio.json`). A única falha é a duração.
- **Vídeo:** 137,4 s, 1080×1920, 30 qps, 4.123 quadros. A contagem do render bate com o esperado. Um processo foi morto por falta de memória no render e o trecho que faltou foi refeito.
- **Atuação (padrão novo):**
  - sem tremor em 81 planos × personagem;
  - 0 braço cruzando em 5.031 poses de pé;
  - 0 cotovelo invertido em 10.188 braços;
  - pé de apoio sem deslizar (0,00 mm).
- **Olho branco** em 146 de 4.920 rostos visíveis (3 %), só nos 5 sustos:
  - C07: a caixa se abre;
  - K32b: o flagra;
  - O41b: o bilhete;
  - Q44b: o gerente;
  - R46: as malas.
- **Movimento:** ação visível em 86 % dos quadros e câmera em movimento em 100 %. O plano com menos ação tem 14 %. A troca de pose do corpo aparece em 35 % dos quadros (pose segurada da atuação natural).
- **Ritmo:** mediana 1,83 s, 28 cortes/min.
- **Gancho:** a fala começa em 0,15 s e o 1º corte vem em 1,77 s.
- **Mapa fala → imagem:** 66 palavras-chave, cada uma no plano certo.
- **Legendas:** 147 blocos, no máximo 3 palavras.
- **Marca e estampas:** marca d'água "MODO CURIOSO"; estampas e patches exatamente "Modo Curioso".
- **Áudio:**
  - −16,0 LUFS medido no MP4 (−15,9 na mixagem), pico −1,0 dBTP, sem limitador;
  - expressividade preservada: pior frase com +0,8 dB de diferença;
  - gritos no master: +3,8, +5,4 e +3,0 dB acima da mediana.
- **Conferi nos quadros:** a folha de contato e os planos refeitos (A01, F17, R46, T52b, a varanda, a corrida e o gabinete).
- **Export:** recodificado em H.264 (CRF 20, 3,6 Mbps, 66 MB), na mesma faixa do EP07.

## Limitações
- **Duração: 137,4 s, acima dos 120 s da diretriz.** A narração do diretor tem 135,8 s. Nada foi cortado nem acelerado, como no EP04 a EP06.
- **Master em −15,9 LUFS** (não −14), porque não há limitador e os gritos mandam no pico. Fica para decisão do diretor: subir com limitador, o que achata os gritos, ou manter.
- **Sentado de frente:** os adultos altos sentados de frente se liam como em pé. Esses planos usam o assento mais alto e enquadramento da cintura para cima. De perfil (C3_lado) o sentado se lê bem.
- **A borda do compositor** (decisão do diretor de não corrigir) aparece em brilhos semitransparentes. Por isso tirei o brilho do notebook e recortei o da caixa.
- O elenco é uma **proposta**: José, clone, esposa e chefe aguardam a aprovação da aparência.
- Não ouvi o vídeo. O áudio foi medido (loudness, pico, expressividade), não escutado.
