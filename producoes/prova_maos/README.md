# Prova "mãos naturais" (10/12/2026) — APROVADA pelo diretor ("Ficou bom assim, pode aprovar"), versão B, padrão dos próximos episódios

Pedidos do diretor:
- "coloque unhas nas mãos e que segure objetos de forma correta, os personagens podem ter movimentos mais naturais também sem parecer robô, se possível os dedos podem se mexer também durante as cenas sem fazer movimentos aleatórios";
- "os movimentos dos braços também suavizados, não quero personagens estáticos, analisar bem as referências quadro a quadro para chegar nesse padrão".

Tudo fica fora do rig (o rig v2.2 está intacto). O módulo novo é `personagens/elenco_v2/maos_naturais.py`, na cópia do personagem, e liga e desliga:
- `MN.instalar(P)` e `MN.ativar(True)` ligam;
- `MN.ativar(False)` volta exatamente ao desenho de hoje.

## O que foi medido nas referências

### Visto quadro a quadro (v24)

Quadros vistos:
- 39,6 s: pinça segurando a pedra;
- 13 s: mão no peito no "comigo";
- 17,5 s: mão no peito;
- 96 s: palma aberta com a moeda;
- 12,3 s: gesto "então fica" → "comigo".

O que se vê neles:
- **Unha:**
  - é uma placa clara e rosada na ponta da última falange, com borda fina, e cobre cerca de 60 % da largura do dedo;
  - aparece no dorso e de lado;
  - na palma não aparece.
- **Pega:**
  - na pinça, a pedra fica entre a polpa do polegar e a do indicador, e os outros dedos ficam dobrados atrás;
  - na palma, a moeda fica apoiada no meio da mão.
- **Mão no peito:**
  - os dedos ficam um pouco separados, em leque: o indicador é o menos dobrado e o mínimo o mais dobrado;
  - durante a fala, a mão escorrega devagar pelo peito. A pose não congela.
- **Troca de gesto:** a mão sai e chega em vários quadros intermediários, sem estalo.

### Medido com `tools/analise/movimento_personagem.py --pele --ref` (ferramenta nova)

O que a ferramenta mede:
- o fluxo óptico só nos pixels de pele abaixo de 42 % da altura (braços e mãos), descontada a câmera;
- `--ref`: só a pele com a cor da pele do rosto do mesmo quadro. Sem isso, a caixa laranja, o chão bege e os livros do fundo (parados, com cor de pele) entravam na conta e davam o braço como "parado" mesmo se mexendo; com isso, a máscara pega o antebraço e a mão;
- "parado" = menos de 0,12 px por quadro, num quadro de 270×480;
- "continuidade" = autocorrelação do movimento com 3 quadros de atraso: valor alto quer dizer movimento longo e contínuo, valor baixo quer dizer "pose e para".

| Planos com gesto | braço/mão parado | maior parada | movimento médio | continuidade |
|---|---|---|---|---|
| v24 (10 planos com gesto) | 20 % | 0,67 s | 0,41 px/q | +0,45 |
| nosso MS01 EP1 v2 (8 closes) | 15 % | 0,63 s | 0,98 px/q | +0,33 |

(Sem `--ref`: v24 12 %, 0,63 s; EP1 22 %, 0,73 s; prova HD F 29 %, 0,53 s, 1,76 px/q, +0,13.)

Leitura: na referência o braço quase nunca para e se mexe POUCO e de forma contínua (movimento médio 0,41 px/q). O nosso EP1 se mexe muito de uma vez (o dobro) e a continuidade é menor: mais "pose e para".

## A × B (mesma cena e mesma coreografia; Matheus no cenário do EP1, de manhã)

- **A** = padrão aprovado de hoje:
  - rosto v24 chamativo, HD e lente;
  - mão do rig;
  - celular desenhado por cima da mão aberta, como no EP1.
- **B** = A + `maos_naturais`:
  1. **Unha** em todos os dedos. No dorso fica na ponta e encurta com o escorço do dedo dobrado. De lado fica na borda das costas do dedo. Na palma não aparece. Tem também vincos nas juntas e tendões suaves no dorso.
  2. **Pega correta do celular** (`MN.Celular` + `MN.pega_celular`):
     - a palma fica atrás do aparelho e as pontas dos dedos aparecem na borda de trás, com unha;
     - o polegar fica na frente, por cima da borda da tela, e desliza para rolar a tela, que rola junto;
     - o aparelho fica em pé na tela, qualquer que seja o ângulo da mão;
     - cada objeto informa a ordem das camadas: o que fica atrás dele e o que fica na frente.
  3. **Dedos vivos, sempre motivados** (sem ruído aleatório):
     - leque de repouso;
     - na troca de gesto, os dedos chegam em sequência: o indicador primeiro (0,03 s) e o mínimo por último (0,09 s), passando um pouco do ponto e assentando;
     - os dedos relaxam até 3° no ritmo da respiração;
     - no gesto segurado, os dedos relaxam aos poucos.
  4. **Braço vivo** (`MN.vivo`):
     - cada articulação tem um atraso: braço 0,05 s, antebraço 0,08 s e punho 0,11 s, com acomodação no punho;
     - na pose segurada, o braço afunda devagar com o peso (até 5° no braço e 7° no antebraço) e acompanha a respiração (3,1 s) e a troca de peso (3,8 s) com atraso de uma articulação para a outra (braço ±4,6°, antebraço até ±11°, punho até ±16°, somando as duas ondas);
     - os dois lados ficam fora de sincronia.

### Medido no vídeo da prova (9 s, 270 quadros, mesma ferramenta e mesmos critérios da referência)

| | braço/mão parado | maior parada | movimento médio | continuidade |
|---|---|---|---|---|
| A (hoje) | 47 % | 1,63 s | 0,44 px/q | +0,55 |
| **B (mãos naturais)** | **20 %** | **0,50 s** | **0,59 px/q** | **+0,63** |
| v24 (alvo) | 20 % | 0,67 s | 0,41 px/q | +0,45 |

Por trecho, no B: fala 15 % (A 28 %), celular 14 % (A 49 %), virar a tela e sorrir 30 % (A 62 %).

Nas poses (270 quadros): B com braço parado (< 0,15°/quadro) em 2 % dos quadros, maior parada de 0,13 s e dedos mudando em 54 % dos quadros. A: 57 %, 2,63 s e 2 %.

QA nos 270 quadros de A e de B: 0 braço cruzando, 0 cotovelo invertido, nenhum tremor (no máximo 3 trocas de sentido por segundo; o limite é 5).

**Calibração.** A 1ª versão (movimento de respiração de ±1,4° a ±3°) mexia as poses, mas na tela quase não aparecia. Medida antiga do vídeo: B 59 % parado, igual ao A. Subi a amplitude e somei a troca de peso, já na 2ª versão (a deste vídeo).

Coreografia:

| Tempo | O que acontece |
|---|---|
| 0–2,6 s | fala: palma aberta → mão no peito, que escorrega devagar |
| 2,6–3,4 s | a mão desce e a outra traz o celular |
| 3,4–6,0 s | olha o celular; o polegar rola a tela duas vezes |
| 6,0–7,2 s | vira a tela e o polegar toca (anel); a outra mão apresenta do próprio lado, sem cruzar o corpo |
| 7,2–9,0 s | sorri |

## Arquivos

- `saida/prova_maos_A_x_B.mp4`: lado a lado.
- `saida/prova_maos_B_tela_cheia.mp4`: o B em 1080×1920.
- `saida/A_x_B_*.jpg` e `saida/B_*.png`: quadros.

Uso: `.venv/bin/python producoes/prova_maos/prova_maos.py [--t 1.6,4.1] | [--video [n0 n1 sufixo]]`

## Limitações (o que NÃO foi feito)

- A pega correta foi feita só para o celular, que é o objeto da minissérie. Pistola, copo, papel e pinça seguem o mesmo sistema de camadas, mas ainda não têm desenho próprio. A pistola entra no EP2 junto com a regra "arma aponta para o alvo".
- O `MN.vivo` ainda não está ligado no motor da minissérie: depois da aprovação, ele entra no `ator()` dos episódios novos.
- O afundar da pose segurada detecta a parada pela pose bruta. Gestos muito lentos, abaixo de 2,5° em 0,15 s, contam como "segurado".
- Áudio: a prova não tem som.
