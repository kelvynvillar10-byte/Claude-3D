# Pós-produção da narração (fluxo aprovado em 26/11/2026)

O diretor gera a narração no site **MiniMax Audio** com a voz `Portuguese_CaptivatingStoryteller` e envia o áudio junto com o
texto exato. Este módulo transforma esse áudio na narração final do Modo Curioso. **Nada aqui chama API nem gasta créditos.**

## Passo a passo
```
# 0. (opcional, antes de gerar) ficha de geração por trecho: intenção, velocidade, volume, tom, emoção e pausa sugerida
.venv/bin/python narracao/pos/processar.py ficha roteiro.txt --saida ficha.md

# 1. análise: copia o original (intacto, com SHA-256), mede, alinha as palavras e grava o RASCUNHO da direção
.venv/bin/python narracao/pos/processar.py analisar narracao_do_site.mp3 --texto roteiro.txt --nome ep01_narracao

# 2. o Claude revisa narracao/edicoes/ep01_narracao/direcao_edicao.json frase a frase e marca "revisado": true

# 3. finalização: edição, tratamento, tempos finais, marcações, QA e relatório
.venv/bin/python narracao/pos/processar.py finalizar ep01_narracao
```

## Entregas (`narracao/edicoes/<nome>/`)
| Arquivo | O que é |
|---|---|
| `original/` | o áudio enviado, sem nenhuma alteração, e o `SHA256.txt` |
| `voz_final.wav` | narração final, 48 kHz, 24 bits |
| `voz_final.mp3` | a mesma narração em 320 kbps, para ouvir e revisar |
| `voz_palavras.json` | início e fim de cada palavra **no áudio final** |
| `marcacoes.json` | frases e intenções, destaques, pausas, cortes visuais, impactos, espaços para efeitos sonoros e transições |
| `conferencia_sincronia.mp4` | narração final com legendas de 2–3 palavras tiradas do `voz_palavras.json`, para conferir a sincronia (não é a legenda final) |
| `relatorio.md` | análise, direção, cada edição com o motivo, tratamento aplicado, QA e limitações |
| `analise.json`, `direcao_edicao.json`, `qa.json`, `imagens/` | dados de apoio: forma de onda e espectro, antes e depois |

## Padrão EXPRESSIVO (diretor, 03/12/2026): `preset_expressivo.json`
Pedido do diretor, com a narração do EP08 gerada por ele no ElevenLabs (eleven_v4): "manter como padrão as expressividades em cada ponto e também quando solicitou o grito ele falou mais alto".
```
NARRACAO_PRESET=narracao/pos/preset_expressivo.json .venv/bin/python narracao/pos/processar.py analisar <audio> --texto <texto> --nome <nome>
NARRACAO_PRESET=narracao/pos/preset_expressivo.json .venv/bin/python narracao/pos/processar.py finalizar <nome>
```
- **Direção:** o rascunho já sai em modo expressivo (`direcao_edicao.expressivo`): sem destaque, sem ganho por frase e com as pausas da gravação (`pausa_original`), só com o teto de 0,7 s. A intenção de cada frase continua anotada para as marcações do vídeo.
- **Tratamento:** filtro de graves em 70 Hz, cliques e ruído só se a medição pedir, nenhuma equalização de timbre, sem compressão. Ganho até −19 LUFS e limitador de pico verdadeiro em −1,5 dBTP.
- **Por que −19 LUFS** (medido no EP08): o grito "QUE PALHAÇADA É ESSA?" estava 4,8 dB acima da mediana das frases.

  | Alvo | Grito (frase 15) | Faixa de loudness |
  |---|---|---|
  | original | +4,8 dB | 5,2 LU |
  | −16 LUFS | +2,6 dB (o limitador achatou 2,2 dB) | 4,1 LU |
  | −19 LUFS | +3,8 dB | 4,8 LU |

  O 2º grito ("EU SOU O VERDADEIRO!") fica igual nos dois: +5,5 dB.
- **QA `expressividade_preservada`:** nível de cada frase em relação à mediana das frases, no original e no final; reprova acima de ±1 dB de mudança. Nos presets antigos, com compressão, só informa. No teste F0, o `preset_v1` achata a frase mais forte em 2,1 dB.

### Emoção dirigida (diretor, 03/12/2026: "por mais que eu mande um áudio sem emoção, coloque essa emoção nos pontos")
- **Referência:** a narração do EP08, que o diretor aprovou como padrão.
  - gritos (texto em MAIÚSCULAS): +5,4 e +4,0 dB acima da mediana das frases;
  - fala citada com exclamação: +3,0 dB.
- **Na análise** (`trechos_emocao`), o texto marca:
  - grito: 2 ou mais palavras seguidas em MAIÚSCULAS;
  - fala exclamada: entre aspas e terminada em "!".
- O nível de cada trecho é medido contra a mediana das frases. Quem ficar abaixo do mínimo da referência sobe até ele:
  - grito: +3,5 dB;
  - fala exclamada: +1,5 dB;
  - margem de 0,6 dB para o limitador, no máximo +6 dB.
- **Áudio que já vem com emoção não muda.** No EP08, os três trechos ficaram com ganho 0.
- **QA `emocao_dirigida`:** cada trecho no final fica a no máximo 1 dB abaixo do mínimo.
- **Teste:** `testes/teste_emocao.py`, com a narração do EP08 "achatada" de propósito (gritos −6 dB, fala exclamada −3 dB).
  - Os gritos voltaram de −0,4 e −2,1 dB para +3,7 e +3,4 dB.
  - QA 15/15.
- **Limite honesto:** isso devolve o **volume** da emoção, não a interpretação. Um grito lido calmo fica mais alto, mas continua calmo: o timbre e a entonação são os gravados, e o tom nunca é mudado.
- **Para o grito ter a voz de grito:** gere já com emoção no ElevenLabs, com o texto em MAIÚSCULAS e exclamação. As marcações de emoção entre colchetes do modelo v3/v4, como [angry] e [shouting], podem ajudar; confira os nomes aceitos no site.

## O que a edição faz e o que não faz
- **Faz:**
  - pausas por intenção (tabela em `direcao_edicao.py`);
  - destaque de até 2 dB em palavras-chave;
  - nível por frase de até ±2 dB;
  - tratamento condicional: graves, cliques, ruído, equalização, de-esser, compressão moderada e loudness;
  - transições suaves, só dentro das pausas.
- **Não faz:**
  - não muda o conteúdo falado;
  - não acelera nem desacelera;
  - não muda o tom;
  - não corta palavras: o QA confere que cada palavra é idêntica ao original, fora o ganho dirigido;
  - não adiciona efeitos sonoros.
- **Limite honesto:** a edição não cria interpretação que não foi gravada. Quando uma frase sai monótona, o relatório marca e recomenda gerar de novo só aquela frase.

## Regras de pausa (aprovadas)
- **Tetos por intenção:**
  - suspense e revelação: até 0,7 s;
  - surpresa: até 0,5 s;
  - ação: até 0,15 s.
- **Nunca ≥ 0,8 s.**
- **Vírgulas:** mantêm a pausa natural, dentro de uma faixa que depende da intenção.
- **Pausa sem pontuação:** acima de 0,25 s é inadequada e vira 0,10 s.
- **Início e fim:** 0,15 s no início e 0,50 s no final.
- **Respirações:** ficam quando cabem na pausa-alvo.

## Tratamento (`preset_v1.json`, a "assinatura sonora")
| Etapa | Quando entra | Ajuste |
|---|---|---|
| Filtro de graves | sempre | 75 Hz |
| Remoção de cliques | só se houver cliques | — |
| Redução de ruído | só se o piso das pausas passar de −65 dBFS | leve |
| Equalização | sempre | corpo +1,5 dB em 150 Hz; lama −1,5 dB em 320 Hz; presença +1,5 dB em 3,5 kHz; ar +1 dB em 10 kHz (sem o "ar" quando a sibilância já está alta) |
| De-esser | só se a sibilância estiver alta | — |
| Compressão | sempre | 2,5:1 |
| Loudness | sempre | ganho fixo até −16 LUFS e limitador de pico verdadeiro em −1,5 dBTP |

Na F2, os ajustes são calibrados com a escuta do diretor. O atraso de cada filtro é medido e compensado, então os tempos das palavras valem para o arquivo final.

## Alinhamento de palavras
**Principal: Whisper local** (`faster-whisper`, modelo "medium", CPU, sem API e sem créditos). Aprovado pelo diretor em 26/11/2026.
1. Transcreve o que foi falado, com o tempo de cada palavra.
2. Compara com o texto informado. Se o áudio não tiver exatamente o roteiro, as diferenças aparecem no terminal e no relatório. Sem texto, usa a própria transcrição.
3. Ajusta os tempos pelas pausas medidas: nenhuma palavra começa ou termina dentro de um silêncio.

A edição só mexe no **silêncio medido** dentro de cada pausa, então as caudas das palavras ficam intactas.

Na 1ª narração real do EP01, o Whisper rodado de novo no áudio FINAL encontrou as 235 palavras, com diferença de início de 96 ms no p90.

O modelo (~1,5 GB) é baixado do Hugging Face no primeiro uso de cada container novo. A rede do ambiente libera `huggingface.co`, `us.aws.cdn.hf.co` e os servidores de download do HF.

**Reserva (sem modelos externos, usada no teste F0):**
- referência do espeak-ng com tempos exatos;
- DTW com mediana de 3 vozes, ancorado nas pausas reais.

Funciona bem em vozes parecidas com a referência. Na voz real da MiniMax, errou trechos inteiros quando o texto não era exatamente o falado.

## Teste
`.venv/bin/python narracao/pos/testes/teste_f0.py`. O teste roda o fluxo inteiro com uma narração sintética "estragada" de propósito: outra voz, tom deslocado, pausa de 1,1 s no meio da frase, ruído, clique e MP3 de 44,1 kHz. O exemplo de saída fica em `testes/saidas/f0_exemplo/`, sem o WAV.
