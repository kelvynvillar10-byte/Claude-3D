# Prova de acabamento HD (09/12/2026), PROPOSTA aguardando aprovação do diretor

Pedido do diretor ao aprovar a atuação v24:
- roupas mais detalhadas como na referência;
- imagem com cara de HD;
- cor dos personagens e do cenário;
- silhueta e cabelo bem encaixado;
- movimentos fluidos, sem cortes grotescos;
- sombra de acordo com o gesto.

Autorização: "se for necessário alterar pode alterar, só quero que fique parecido".

## O que foi visto na referência (v24, quadros em resolução cheia, planos 12 e 21)
- Os personagens da referência também são 2,5D (desenho com sombreado suave), como os nossos.
- Medi a resolução e o bitrate: as duas têm 1080×1920, e a referência tem só 1,55 Mbit/s, contra 3,6 Mbit/s do nosso EP10. Então a "cara de HD" não vem da resolução nem do bitrate. Vem da densidade de detalhe:
  - tecido com textura visível (malha em "V" no blusão);
  - gola canelada, barra com pesponto, costuras com linha de contraste;
  - mechas e cachos em dois tons;
  - imagem limpa, sem grão.
- Medido (luma e saturação médias, quadro reduzido a 270×480):

  | | luma | saturação |
  |---|---|---|
  | referência | 0,52–0,55 | 0,41–0,45 |
  | nosso B | 0,48–0,50 | 0,33–0,39 |

## B × C
- **B** = aprovado: rosto v24 e atuação da `producoes/prova_atuacao_v24`, LUZ=v22.
- **C** = B + acabamento HD (`personagens/elenco_v2/acabamento_hd.py`, na cópia do personagem, ligável com `HD.ativar`):
  1. **Tecido**:
     - malha de jérsei na camiseta, sarja diagonal no jeans, lona no tênis;
     - a textura segue o osso: gira e escala com o membro;
     - em plano aberto ela vira a cor média (mipmap), sem cintilar.
  2. **Costura e acabamento**:
     - gola canelada, barra e manga com pesponto;
     - no jeans: bolsos, braguilha, cós e costuras da perna com linha mostarda, e passadores;
     - vincos no flanco, no joelho e acima da barra.
  3. **Cabelo**:
     - crespo: cachos em dois tons (vão escuro, brilho do lado da luz) e borda irregular de cachos na silhueta;
     - liso: mechas com separação escura e fio claro.
  4. **Sombra da silhueta real** (`SombraSilhueta`):
     - o desenho do ator é projetado no chão, então o braço que levanta levanta a sombra;
     - tem também a sombra de contato sob os pés;
     - é aplicada no fundo, antes do personagem;
     - hoje a sombra é uma elipse fixa desenhada por cima da imagem.
  5. **Atraso das articulações**: antebraço +2 quadros, mão +3 e cabeça +1,5 em relação ao braço e ao tronco. É a continuidade do movimento, sem estalo de pose.
  6. **Desfoque de movimento vetorial** (no vídeo): fluxo óptico entre t e t + 1/60 s, cada pixel borrado ao longo do próprio movimento, rastro limitado a 8 px. A 1ª tentativa, média de 3 subquadros, criou cópias fantasma (estampa triplicada) e foi descartada.
  7. **Imagem final**:
     - sem grão nem papel;
     - saturação +22 % e meios-tons mais claros;
     - nitidez só nas bordas (superfície lisa não ganha ruído);
     - x264 crf 14, tune animation.

Arquivos em `saida/`:
- `B_x_C_*.jpg`: quadros lado a lado;
- `B_*.png` e `C_*.png`: resolução cheia;
- `prova_hd_B_x_C.mp4`: 8 s lado a lado;
- `prova_hd_C_tela_cheia.mp4`: o C em 1080×1920.

Uso: `.venv/bin/python producoes/prova_hd/prova_hd.py [--quadros] [--video]` (precisa da placa MUR_calcada do EP12 no cache).

## Limitações e o que não foi feito
- Acessórios (colar, fone, pulseira, chaveiro) existem na referência, mas são do figurino daquele criador: não copiei. Se o diretor quiser acessórios próprios para os nossos personagens, é uma decisão de figurino à parte.
- A sombra projetada supõe o ator em pé no chão. Para sentado, deitado ou voando, ela precisa ser desligada ou adaptada na integração.
- Cenário: a prova usa a mesma placa (calçada do EP12). Mais detalhe no cenário (neon, objetos, profundidade) é trabalho de cenografia por episódio.
- Avaliação visual feita por mim nos quadros. Não há áudio.
