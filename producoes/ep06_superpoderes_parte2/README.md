# EP06 — Parte 2: "O verdadeiro dono dos poderes"

**Status:** produzido a pedido do diretor (02/12/2026: roteiro + narração, "fazer bem detalhado e bem expressivo, algo
cinematográfico"). **Aguardando avaliação do diretor.**

**Vídeo: `export/MC_ep06_superpoderes_parte2_v1.mp4`** (149,8 s, 1080×1920, 30 qps, −14,0 LUFS)
- QA: `saida/qa_relatorio.json`
- Folha de contato: `saida/folha_contato_1qps.jpg`
- Mapa fala → imagem: `saida/mapa_fala_imagem.json`

## O que a Parte 2 tem de novo (cinematográfico)
- **Câmera:**
  - quadro de impacto (silhuetas claras sobre azul-marinho com linhas radiais) no arremesso, no golpe do Davi, na explosão roxa e quando a mão agarra o vilão;
  - giro de câmera (dutch angle) no riso do vilão e no "e o mais assustador";
  - crash-zooms nos olhos da criatura;
  - câmera baixa olhando o céu para o portal;
  - vista alta para a luta inteira;
  - corte de abertura em "DONO": crash-zoom nos olhos vermelhos da silhueta (prévia da criatura);
  - cortes de câmera dentro das cenas: 82 planos, com mediana de 1,81 s.
- **Luz:** a cidade escurece. A noite fica roxa com a energia do vilão, o céu fica preto com nuvens girando, e o final ganha luz vermelha no peito dos três.
- **Efeitos novos** (`codigo/graficos_ep06.py`, desenho próprio):
  - a fenda roxa no céu, com borda elétrica e vazio interno;
  - a sombra gigante de chifres e os olhos vermelhos;
  - a mão gigante com garras e veias de energia;
  - a armadura rachando, com estilhaços;
  - a onda de choque roxa;
  - o poder que falha (estalo cinza e fumacinha);
  - a energia sendo sugada dos três;
  - a luz vermelha pulsando no peito.
- **Inserts:**
  - "EXPERIMENTO": holograma com os três ligados ao núcleo da armadura;
  - os poderes conectados: três esferas que se aproximam, com o rótulo "×3, JUNTOS = MAIS FORTES";
  - a criatura presa: acorrentada no vazio, com o rótulo "MILHARES DE ANOS".
- **Abertura e fechamento:** abre com a cartela "PARTE 2 / O VERDADEIRO DONO DOS PODERES" (o título é falado) e fecha com "CONTINUA NA PARTE 3! / SEGUE O MODO CURIOSO".
- **Atuação:**
  - os três caem e se levantam;
  - o Davi pula, tenta voar e cai sentado;
  - o Jubileu se ajoelha com as mãos no chão;
  - o Davi mergulha e acerta o vilão;
  - o vilão recua, ri de braços abertos e é agarrado e puxado para dentro da fenda;
  - os três ficam paralisados de medo e a luz vermelha acende no peito de cada um;
  - movimento com intenção nos planos de reação (tabela `MOV`), sem aceno contínuo de cabeça. Quem está caído se debate, quem está no ar balança, o vilão agarrado esperneia; os cortes herdam o movimento do plano-pai.

## Narração (`narracao/edicoes/ep06_narracao/`, QA 13/13)
Voz do diretor, original de 150,4 s, final de 147,5 s de fala.
- Nenhuma palavra cortada nem acelerada, e o tom foi preservado.
- O texto bate com o falado (o Whisper só escreve "Eitor").

## Cenários
Reaproveitam o centro da cidade do EP05 (`CEN_a`, `CEN_b`, `CEN_longe`) e ganham duas câmeras novas (`codigo/placas_ep06.py`):
- `CEN_ceu`: baixa, olhando o céu entre os prédios;
- `CEN_alto`: vista de cima da rua.

O céu escurecendo é reiluminação no compositor: o grupo "céu" cai e ganha tinta roxa, e as nuvens são desenhadas por cima.

## Áudio (`codigo/audio_ep06.py`)
- Voz e a mesma trilha de aventura do EP05, para dar continuidade à série. A trilha fica mais contida nos momentos de suspense.
- 128 efeitos procedurais: zumbido de energia, explosões, tremores, pedras, decolagem, vento, impacto, trovão, drone grave no portal.
- Master em −14,0 LUFS.

## Reproduzir
```
.venv/bin/python producoes/ep06_superpoderes_parte2/codigo/placas_ep06.py
TRABALHADORES=3 SEGMENTOS=12 MAX_PLACAS=3 .venv/bin/python producoes/ep06_superpoderes_parte2/codigo/cenas_ep06.py
.venv/bin/python producoes/ep06_superpoderes_parte2/codigo/audio_ep06.py
ffmpeg -i producoes/ep06_superpoderes_parte2/_cache/video_sem_audio.mp4 -i producoes/ep06_superpoderes_parte2/saida/mix.wav -map 0:v -map 1:a \
  -c:v libx264 -preset slow -crf 22 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest \
  producoes/ep06_superpoderes_parte2/export/MC_ep06_superpoderes_parte2_v1.mp4
.venv/bin/python producoes/ep06_superpoderes_parte2/codigo/qa_ep06.py producoes/ep06_superpoderes_parte2/export/MC_ep06_superpoderes_parte2_v1.mp4
```

## QA (`saida/qa_relatorio.json`) — 16/17
| Verificação | Resultado medido |
|---|---|
| Formato | 1080×1920 · 30 qps · H.264 + AAC |
| **Duração** | **FALHA: 149,8 s** (narração de 147,5 s + cartela final); a diretriz pede 60–120 s |
| Ritmo | 82 planos · mediana 1,81 s · 32 cortes/min · 3 planos acima de 3 s |
| Movimento dos personagens | 99 % dos quadros com ação visível; plano com menos ação: 86 % (1ª rodada: 72 %, corrigido antes da entrega) |
| Câmera | em movimento em 99 % dos quadros |
| Mapa fala → imagem | 44 palavras-chave no plano certo |
| Cotovelos | 13.298 braços verificados, 0 invertidos |
| Rig do Heitor v2.2 | intacto (o elenco usa cópias) |
| Pés | 0,00 mm de deslize no ciclo |
| Loudness | −14,0 LUFS · pico −1,5 dBTP |
| Números na tela | 2 rótulos grandes |
| Legendas | 148 blocos · média 2,5 palavras · máx. 3 · amarelo em 45 % |
| Identidade | marca d'água "MODO CURIOSO"; estampa/patch "Modo Curioso" em todo o elenco |
| Gancho | título falado a partir de 0,15 s; 1º corte em 1,86 s |
| Cabeça | sem aceno contínuo (ângulo médio 2,5°) |
| Final | cartela CONTINUA NA PARTE 3 / SEGUE O MODO CURIOSO |

## Limitações (honestas)
1. **Duração de cerca de 2 min 30 s**, acima do formato principal de 1 a 2 min. Só a narração tem 147,5 s. Pela regra, não acelero nem corto informação. Fica para você decidir se a Parte 2 é um "formato especial" ou se o roteiro encurta.
2. **Poucos números reais na tela** (só "×3" e "milhares de anos"). O roteiro é de ação e mistério, e não forcei ciência onde ela não cabe.
3. **A criatura é só silhueta, olhos e mão**, de propósito, para guardar a revelação para a Parte 3. O desenho da mão é chapado (braço escuro com veias e garras).
4. **Personagens deitados** são o rig girado no 2D (cair de costas vira cair de lado). A leitura é boa na vista alta e fraca de perto.
5. **A rachadura que corre até o vilão** é uma linha 2D sobre o asfalto, e a "pedra que não sobe" é uma pedra pequena que treme e afunda.
6. **A vista de cima da cidade** (`CEN_longe`) mostra o portal pequeno no céu. O plano principal do portal é o de câmera baixa.
7. O elenco (Jubileu, Davi, vilão, Heitor forte) continua como **proposta** aguardando a sua aprovação.
