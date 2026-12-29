# EP04 — "E se o Julius fosse presidente do Brasil?"

**Status:** produzido com autorização do diretor (02/12/2026: "Pode produzir"), **aguardando avaliação do diretor**.

**Vídeo: `export/MC_ep04_presidente_economico_v1.mp4`** (139,9 s, 1080×1920, 30 qps, −14,0 LUFS, QA 15/16).
**QA:** `saida/qa_relatorio.json` · **Folha de contato:** `saida/folha_contato_1qps.jpg` · **Mapa fala → imagem:** `saida/mapa_fala_imagem.json`.

## Decisões deste episódio
- **Roteiro e voz:** texto do diretor, narrado com a voz do próprio diretor (MiniMax Audio,
  `…Kelvyn_Villar_Rodrigues_100.mp3`), tratada com `NARRACAO_PRESET=narracao/pos/preset_ep02_voz_diretor.json`.
- **Personagem Julius** (decisão do diretor: esse nome, careca, negro, alto e forte, sem barba e sem óculos), em
  `personagens/adultos/` (chave `presidente`). O nome vem de personagem de terceiros por decisão do diretor; o desenho é do canal
  (rig adulto, terno com patch "Modo Curioso"), sem copiar a arte da série nem o rosto de ator. Elenco de apoio novo: Ministro Rui,
  Ministra Lúcia, Ministro da Economia, médico e médica; a jornalista é a Jandira; o aluno é o Heitor (rig v2.2, intacto).
- **Marcas e nomes:** a narração cita "Palácio do Planalto", "Palácio da Alvorada" e "Chris" (é a fala do diretor).
  Na imagem não há marca de terceiros: o palácio é um prédio modernista genérico, sem a arquitetura real.
- **Números reais:** só um, "203 milhões de brasileiros", que vem do Censo 2022 (IBGE), com o mapa da malha oficial do IBGE
  (material do EP03). A conta "R$ 99…,99" é piada, com valor fictício, e o rótulo diz isso.

## Narração (`narracao/edicoes/ep04_narracao/`, QA 13/13)
136,6 s de fala (original de 140,5 s; pausas encurtadas, nenhuma acima de 0,6 s), −16,0 LUFS, pico −1,8 dBTP, nenhuma palavra
cortada ou acelerada, tom preservado (+0,00 %). Destaques da direção: higiênico, 38, milhões, marmita, decorar, descarga, branco,
renunciando, shopping.

## Cenários (Blender, `cenografia/componentes/governo_ep04.py`, `codigo/placas_ep04.py`)
São 9 placas:
- gabinete (2 enquadramentos);
- sala de reunião (2);
- sala de aula;
- quarto de hospital;
- sala de imprensa com púlpito;
- palácio genérico à noite, com as janelas acesas no grupo de luz "artificial";
- rua aprovada da E6, com o ponto de ônibus.

A hora do dia é reiluminação no compositor: dia, noite, escuro, luzes apagando com pisca e relâmpago.

Correções feitas a partir dos quadros de teste:
- O tapete listrado do gabinete gerava padrão serrilhado; a listra foi suavizada.
- As salas internas ganharam exposição (reunião +0,4/0,45; coletiva +0,6).
- O ar-condicionado ficava fora do quadro das duas placas do gabinete; o plano virou insert 2D animado.

## Decupagem e animação (76 planos, `codigo/cenas_ep04.py`)
- Mapa fala → imagem com 47 palavras-chave, cada uma com a ação no plano em que é dita.
- **Cortes de câmera dentro da cena** (`corte()`): planos longos ganharam um segundo enquadramento da mesma ação, como numa edição
  multicâmera. O resultado é mediana de 1,82 s e 32 cortes/min.
- **Vida de atuação** (`ator()`, fora do rig): a cabeça acena acompanhando a fala e o tronco balança, então ninguém fica congelado.
  Uma trava impede que o balanço inverta um cotovelo quando a mão está presa por IK.
- **Ministros sentados** desenhados numa camada por cima quando há alguém em pé atrás da mesa. Assim o encosto não engole o corpo
  deles e a mesa continua cobrindo as pernas do Julius.
- Inserts 2D (`codigo/graficos_ep04.py`): papel higiênico, passagens canceladas, ar-condicionado, impressora proibida,
  Bolsa Economia, moedas, mapa do Brasil (IBGE), descarga, calendário, conta, shopping e a cartela final.

## Áudio (`codigo/audio_ep04.py`)
Voz do diretor + marchinha cômica procedural (Fá maior, 104 BPM; mais contida na crise e na renúncia) + 135 efeitos procedurais
ligados às ações:
- fanfarra, interruptores, impressora, erro, descarga, gole, trovão, sirene, registradora;
- whooshes nos cortes em chicote.

Ducking de 9 dB sob a voz. Master −14,0 LUFS, pico −1,5 dBTP.

## Reproduzir
```
.venv/bin/python producoes/ep04_presidente_economico/codigo/placas_ep04.py          # placas (cache em .cache/cenografia)
.venv/bin/python producoes/ep04_presidente_economico/codigo/audio_ep04.py           # saida/mix.wav (depois de saida/planos.json)
TRABALHADORES=3 SEGMENTOS=12 MAX_PLACAS=2 .venv/bin/python producoes/ep04_presidente_economico/codigo/cenas_ep04.py
ffmpeg -i producoes/ep04_presidente_economico/_cache/video_sem_audio.mp4 -i producoes/ep04_presidente_economico/saida/mix.wav -map 0:v -map 1:a \
  -c:v libx264 -preset slow -crf 22 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest \
  producoes/ep04_presidente_economico/export/MC_ep04_presidente_economico_v1.mp4
.venv/bin/python producoes/ep04_presidente_economico/codigo/qa_ep04.py producoes/ep04_presidente_economico/export/MC_ep04_presidente_economico_v1.mp4
```

## QA (`saida/qa_relatorio.json`) — 15/16
| Verificação | Resultado medido |
|---|---|
| Formato | 1080×1920 · 30 qps · H.264 + AAC |
| **Duração** | **FALHA: 139,9 s** (narração 136,6 s + cartela final); a diretriz pede 60–120 s |
| Ritmo | 76 planos · mediana 1,82 s · 32 cortes/min · 1 plano acima de 3 s |
| Movimento dos personagens | 91 % dos quadros com ação visível; plano com menos ação: 63 % |
| Câmera | em movimento em 100 % dos quadros |
| Mapa fala → imagem | 47 palavras-chave no plano certo |
| Cotovelos | 10.892 braços verificados, 0 invertidos |
| Rig do Heitor | intacto |
| Pés | 0,00 mm de deslize no ciclo (Julius anda a 0,68 m/s) |
| Loudness | −14,0 LUFS · pico −1,5 dBTP |
| Números na tela | 9 rótulos grandes |
| Legendas | 151 blocos · média 2,5 palavras · máx. 3 · amarelo em 28 % |
| Identidade | marca d'água "MODO CURIOSO"; patch "Modo Curioso" em todo o elenco |
| Gancho / final | "E se…" no 1º segundo, 1º corte em 0,96 s · cartela COMENTA AÍ / SEGUE AÍ! |

## Limitações (honestas)
1. **Duração de 139,9 s**, acima do formato principal de 1 a 2 min. A narração do diretor tem 136,6 s de fala já com as pausas
   encurtadas, e a regra é não acelerar a voz nem cortar informação. Para caber em 120 s, o roteiro precisaria perder cerca de 20 s
   (por exemplo, uma das medidas). Fica para o diretor decidir.
2. **Movimento medido sobe com a "vida de atuação"** (aceno de cabeça e balanço do tronco): sem ela eram 63 % dos quadros.
   A ação dramática continua concentrada nos gestos de cada plano; o aceno contínuo pode parecer repetitivo em planos longos.
3. **Ministros sentados de perfil:** o rig 2D faz a pose sentada por encurtamento. Em alguns enquadramentos eles parecem
   ajoelhados, e quando há alguém em pé atrás da mesa ficam desenhados por cima das cadeiras próximas.
4. **Palácio:** as janelas acesas estouram um pouco (brilho forte) nos planos noturnos. Nos planos das luzes apagando (J20, J55b)
   não há personagem: o movimento é a própria luz piscando e a câmera.
5. **Placa dourada do púlpito** sem texto (brasão genérico).
6. **Trilha e efeitos** continuam procedurais (a biblioteca de música e SFX é pendência do diretor).
7. **Render:** o container reiniciou no meio do 1º render; os trechos completos foram aproveitados e só os 3 que faltavam foram
   refeitos. A versão final foi renderizada inteira de novo depois das correções do QA. Contagem conferida: 4.198 quadros.
