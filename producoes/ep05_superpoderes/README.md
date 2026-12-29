# EP05 — "E se Heitor, Jubileu e Davi acordassem com superpoderes?" (Parte 1)

**Status:** produzido a pedido do diretor (02/12/2026: roteiro + narração, "faça bem editado e bem feito"). **Aguardando avaliação do diretor.**

**Vídeo: `export/MC_ep05_superpoderes_v1.mp4`** (131,5 s, 1080×1920, 30 qps, −14,0 LUFS)
- QA: `saida/qa_relatorio.json`
- Folha de contato: `saida/folha_contato_1qps.jpg`
- Mapa fala → imagem: `saida/mapa_fala_imagem.json`

## Pedidos do diretor neste episódio e o que foi feito
| Pedido | O que foi feito |
|---|---|
| "Os personagens não precisam ficar mexendo a cabeça o tempo todo" | Saiu a "vida" de aceno contínuo do EP04. A cabeça só se mexe nas ações, nas trocas de vista e na respiração (ângulo médio 2,3°). O dinamismo vem de ações com intenção, somadas à pose em 46 planos de reação (tabela `MOV` em `codigo/cenas_ep05.py`): guarda de luta saltitando, tremor de medo, gesto acompanhando a fala do vilão, mãos tremendo de energia, troca de peso |
| "Sem erros de imagem igual à do Julius (personagens em cima da mesa)" | Nesta decupagem ninguém fica atrás de móvel. Cada personagem tem uma única profundidade e fica na frente dos objetos que poderiam cobri-lo. As pedras e o pilar de pedra entram na camada do personagem, atrás dele; a poeira vai por cima da composição. Tudo foi conferido nos quadros de teste (cinco rodadas de correção antes do render final) |
| "Bem editado, com boas expressões" | 75 planos, com mediana de 1,67 s. A expressão troca dentro do plano nas batidas da fala (ex.: sonolento → neutro, pensativo → surpresa, medo → alegria, sorriso → ameaça) |
| "Heitor e os personagens com braços e pernas mais fortes" | Membros mais grossos em todo o elenco, **sem mexer no rig aprovado** (cópias próprias em `personagens/criancas/`; comparação lado a lado em `personagens/criancas/folhas/folha_elenco_ep05.png`) |

## Elenco (PROPOSTA, `personagens/criancas/README.md`)
- **Heitor forte** (eletricidade): o rig v2.2 com membros mais grossos.
- **Jubileu** (terra): 1,32 m, pele negra, crespo com volume no alto, camiseta verde-musgo.
- **Davi** (voo): 1,46 m, loiro-escuro espetado, camiseta vermelha.
- **O vilão:** 1,95 m, armadura escura com luz roxa, capacete aberto, patch bordado "Modo Curioso" no peito.

Todos usam a estampa ou o patch exatamente "Modo Curioso". O visual do Jubileu, do Davi e do vilão foi proposto por mim e **precisa da sua aprovação**.

## Narração (`narracao/edicoes/ep05_narracao/`, QA 13/13)
Voz do diretor (MiniMax Audio), tratada com o preset `preset_ep02_voz_diretor.json`. Original de 132,25 s, final de 129,67 s. Nenhuma palavra cortada ou acelerada, tom preservado.

Diferenças entre o texto enviado e o que foi falado:
- O título "E se Heitor, Jubileu e Davi…" **não é falado**: o áudio começa em "Tudo começou…".
- Foi falado "**Fui eu** quem deu esses poderes", e não "Eu fui quem deu".

O texto da legenda segue o que foi falado. A pausa de 1,45 s em "Ele tentou… novamente" virou 0,35 s, uma batida de suspense dentro do teto de 0,7 s.

## Cenários (Blender, `codigo/placas_ep05.py`)
São 14 placas:
- os 3 quartos (cores e roupa de cama de cada um);
- o quintal (2 câmeras);
- a rua aprovada da E6 de manhã e ao entardecer (4 câmeras);
- o centro da cidade (a mesma malha de ruas com uma linha de prédios altos; 3 câmeras).

O apagão é reiluminação no compositor: o grupo de luz "artificial" pisca e apaga.

## Efeitos dos poderes (`codigo/graficos_ep05.py`, desenho 2D próprio)
As cores seguem as famílias aprovadas na E8:

| Poder | Efeito |
|---|---|
| Eletricidade (ciano, núcleo branco) | raio fractal redesenhado a 15 Hz, arcos na mão, faíscas |
| Terra | pedras facetadas subindo do chão, morro, rachaduras, cratera com torrões, detritos, poeira |
| Voo | poses da extensão aprovada X2, corpo inclinado no cruzeiro, anel de vento na decolagem, linhas de velocidade, contador de altitude |
| Vilão (roxo) | núcleo do peito brilhando, orbe na mão, espiral envolvendo os três |

Também há uma explosão ao longe (clarão, bola de fogo, coluna de fumaça e onda de choque).

Inserts:
- a mensagem no celular ("NÚMERO DESCONHECIDO", digitada);
- a frase final na tela preta, com a silhueta gigante de olhos roxos (o "verdadeiro dono", gancho da Parte 2);
- a cartela "PARTE 2 / SEGUE AÍ!".

**Pista plantada:** um brilho roxo pisca na janela dos três quartos de manhã. Ele se explica quando o vilão diz "Fui eu quem deu esses poderes".

**Por que não usei o núcleo de efeitos da E8 direto:** ele é amarrado a um personagem por plano (o Heitor) e custa ~6 s por quadro. Aqui há três crianças com poderes no mesmo plano. Os efeitos 2D próprios seguem as mesmas cores e fases e custam ~1 s por quadro.

## Números na tela (8 rótulos)
- 30.000 °C (temperatura de um raio);
- 2.700 kg (1 m³ de rocha);
- 3 superpoderes;
- 1 bilhão de joules (energia de um raio);
- cratera de 6 m;
- altitude de 0 a 12 m;
- 12 m ≈ prédio de 4 andares;
- 1,95 m (o vilão).

## Áudio (`codigo/audio_ep05.py`)
- Voz e trilha de aventura procedural (Ré menor, 112 BPM). A trilha some na tela preta e volta na cartela.
- 134 efeitos procedurais ligados às ações: estalos, raio, transformador apagando, tremor, pedras, decolagem, vento, explosão, energia roxa, vibração e notificação do celular, palmas e batida na cabeça.
- Ducking de 9 dB na música e de 4 dB nos efeitos sob a voz.
- Master em −14,0 LUFS, com pico de −1,5 dBTP.

## Reproduzir
```
.venv/bin/python producoes/ep05_superpoderes/codigo/placas_ep05.py     # placas (cache em .cache/cenografia, ~4 min cada)
TRABALHADORES=3 SEGMENTOS=12 MAX_PLACAS=3 .venv/bin/python producoes/ep05_superpoderes/codigo/cenas_ep05.py
.venv/bin/python producoes/ep05_superpoderes/codigo/audio_ep05.py      # saida/mix.wav (depois de saida/planos.json)
ffmpeg -i producoes/ep05_superpoderes/_cache/video_sem_audio.mp4 -i producoes/ep05_superpoderes/saida/mix.wav -map 0:v -map 1:a \
  -c:v libx264 -preset slow -crf 22 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest \
  producoes/ep05_superpoderes/export/MC_ep05_superpoderes_v1.mp4
.venv/bin/python producoes/ep05_superpoderes/codigo/qa_ep05.py producoes/ep05_superpoderes/export/MC_ep05_superpoderes_v1.mp4
```

## QA (`saida/qa_relatorio.json`) — 16/17
| Verificação | Resultado medido |
|---|---|
| Formato | 1080×1920 · 30 qps · H.264 + AAC |
| **Duração** | **FALHA: 131,5 s** (narração de 129,2 s + cartela final); a diretriz pede 60–120 s |
| Ritmo | 75 planos · mediana 1,67 s · 34 cortes/min · 3 planos acima de 3 s (a mensagem, a frase final e a cartela) |
| Movimento dos personagens | 97 % dos quadros com ação visível; plano com menos ação: 56 % |
| Câmera | em movimento em 100 % dos quadros |
| Mapa fala → imagem | 61 palavras-chave no plano certo |
| Cotovelos | 10.494 braços verificados, 0 invertidos |
| Rig do Heitor v2.2 | intacto (o elenco usa cópias) |
| Pés | 0,00 mm de deslize no ciclo |
| Loudness | −14,0 LUFS · pico −1,5 dBTP |
| Números na tela | 8 rótulos grandes |
| Legendas | 136 blocos · média 2,5 palavras · máx. 3 · amarelo em 39 % |
| Identidade | marca d'água "MODO CURIOSO"; estampa/patch "Modo Curioso" em todo o elenco |
| Cabeça | sem aceno contínuo (ângulo médio 2,3°) |
| Final | cartela PARTE 2 / SEGUE AÍ! |

## Limitações (honestas)
1. **Duração de 131,5 s**, acima do formato principal de 1 a 2 min. A narração tem 129,2 s de fala, e a regra é não acelerar nem cortar informação. Para caber em 120 s, o roteiro precisaria perder cerca de 12 s, por exemplo a frase "Em poucos minutos, os três perceberam…" e a recapitulação "Heitor controlava… Davi podia voar". Fica para você decidir.
2. **O título "E se…" não é falado** no áudio enviado. O vídeo abre com "Tudo começou…". Se quiser o gancho "E se…" no 1º segundo (padrão do canal), basta gerar só essa frase e eu encaixo.
3. **Personagens pequenos em alguns planos abertos** (quintal visto de cima, rua alta). É escolha de escala para mostrar a cratera, o pilar e o bairro, mas em tela de celular eles ficam miúdos.
4. **O movimento com intenção é um padrão repetido** (guarda, medo, fala…) por tipo. Em planos vizinhos com o mesmo tipo, o ritmo pode parecer parecido.
5. **O vilão de perfil:** o capacete lê como "capuz". **As vistas espelhadas** trocam o lado do cabelo (mesma limitação do Heitor).
6. **Trilha e efeitos sonoros continuam procedurais**: a biblioteca de música e SFX ainda é pendência do diretor.
