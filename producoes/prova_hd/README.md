# Prova de acabamento HD (09/12/2026), APROVADA pelo diretor (variantes D, E, F e a lente cinematográfica)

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

## Variante D (09/12/2026): olho chamativo, câmera que destaca e nenhum tremor

Pedido do diretor depois da prova C: "os olhos da referência parecem ser mais chamativos e a aproximação da câmera em diversos momentos dá um destaque; eles não usam esse tremor nos personagens, são movimentos mais naturais de acordo com a história". PROPOSTA, comparada lado a lado com o B aprovado.

1. **Olho chamativo** (`rosto_v24.ativar(True, chamativo=True)`; sem o parâmetro, o olho v24 aprovado continua igual):
   - olho maior (0,078 × 0,088 H) com branco quente e sombra suave;
   - íris grande castanho-mel com anel escuro, anel claro e pupila;
   - dois brilhos (um grande, um pequeno);
   - pálpebra superior grossa e escura, linha inferior fina;
   - no susto o branco cresce e a íris diminui; no esforço e de olho fechado vale o desenho v24 ("> <").
2. **Aproximação de câmera por ênfase** (`zoom_D`), sem corte e sem tranco:
   - fala: plano médio aproximando devagar (×1,5 → ×1,64);
   - "ELE VIU!": avanço rápido com freio suave (0,4 s) até o rosto (×3,3, assentando em ×3,6);
   - choro: chega devagar até o close das lágrimas (×4,6);
   - esforço: abre em 0,6 s para mostrar o corpo reagindo (×2,6);
   - "NÃO DESISTIU": avança de novo no rosto decidido (×4,0);
   - quanto mais perto, mais o enquadramento sobe para o rosto, que fica no terço de cima.
3. **Nenhum tremor**:
   - câmera dirigida só pelo zoom acima (sem flutuação de câmera na mão nem sacudida);
   - no susto o olhar fica parado; no choro a boca fica fixa, só com a respiração lenta; no esforço a vibração do corpo saiu e a boca não pulsa;
   - o corpo só se move pela atuação (antecipação, passar do ponto e acomodar) com o atraso das articulações do C.
4. Acabamento HD do C mantido (tecido, cabelo, sombra da silhueta, cor, desfoque de movimento vetorial).

Arquivos em `saida/`:
- `B_x_D_*.jpg` e `D_*.png`: quadros em 0,6 / 2,55 / 4,6 / 6,3 / 7,4 s;
- `prova_hd_B_x_D.mp4`: 8 s lado a lado;
- `prova_hd_D_tela_cheia.mp4`: o D em 1080×1920.

Uso: `.venv/bin/python producoes/prova_hd/prova_hd.py --quadros-d` ou `--video-d --de 0 --ate 240 --suf ""`.

Limitação: no close ×4–4,6 o fundo é a placa ampliada e fica desfocado. Funciona como profundidade de campo, mas não é uma câmera nova do Blender. Num episódio, closes assim podem pedir a placa renderizada mais perto.

**Situação: APROVADO pelo diretor em 09/12/2026 ("Assim está bom"): acabamento HD com as variantes D e E (manga de 70 %) é o padrão dos próximos episódios. O EP12 não ganha v2.**

## Variante E (09/12/2026): manga comprida com sombra, dobras e manchas; tênis detalhado

Pedido do diretor: "mangas da camiseta mais compridas com as sombras, dobras e algumas manchas; em futuros personagens pode fazer com acessórios também, tênis". PROPOSTA. É a D com estas mudanças no `acabamento_hd.py` (só com `HD.ativar(True)`; desligado, o personagem volta ao desenho aprovado):

1. **Manga comprida** (`MANGA = {"frac": 0.70, "folga": 0.036}`; 1ª versão 0,46, alongada a pedido do diretor: "mangas mais compridas"):
   - vai até 70 % do braço, quase no cotovelo (a antiga ia a ~25 %), com a mesma cúpula de ombro da v2.1;
   - fica um pouco solta na barra (a largura sai do próprio braço, então vale para qualquer personagem do elenco v2);
   - personagem de manga longa (terno, jaleco) não muda.
2. **Sombras**:
   - a manga projeta uma sombra no braço logo abaixo da barra;
   - há sombra de volume do lado de dentro da manga;
   - a barra dobrada fica mais escura, com aresta clara e pesponto.
3. **Dobras**: três rugas curtas saindo da axila, duas diagonais no meio da manga e uma dobra de compressão acima da barra. Cada uma tem o vinco escuro e o fio de luz embaixo.
4. **Manchas leves**, fixas no tecido (não piscam):
   - na manga, um desbotado e uma sujeirinha;
   - no tronco, longe da estampa, dois desbotados e uma sujeirinha perto da barra.
   - Força ajustável: `FORCA["manchas"]` e `FORCA["dobras"]`.
5. **Tênis**:
   - 22 % mais largo e 12 % mais alto, crescendo a partir do chão (a sola continua apoiada), para aparecer embaixo da barra do jeans;
   - colarinho acolchoado, lingueta no calcanhar, ilhoses, pesponto da biqueira e do contraforte;
   - aresta clara e friso na sola, brilho e um arranhado leve.

Arquivos em `saida/`:
- `E_2.55s.png`, `E_4.60s.png`: manga;
- `E_tenis_0.60s.png`: pés em close;
- `E_tenis_antes_depois.jpg`: o tênis isolado (em cima o atual, embaixo o novo; a linha vermelha é o chão);
- `prova_hd_E_tela_cheia.mp4`: o E em 1080×1920;
- `prova_hd_D_x_E.mp4`: D e E lado a lado (manga de 46 %);
- `prova_hd_manga_antes_x_nova.mp4`: manga de 46 % × manga de 70 %.

Acessórios: o diretor liberou para personagens FUTUROS. Eles serão desenhados por nós, como figurino próprio de cada personagem (ex.: relógio, boné, mochila), sem copiar os da referência. Nenhum acessório nesta prova.

## Variante F (09/12/2026): camiseta mais comprida e tênis diferentes por personagem, com marcas próprias
**APROVADA pelo diretor em 09/12/2026 ("Aprovo também") como padrão dos próximos episódios.**


Pedido do diretor: "pode fazer a camiseta maior também, dá impressão que a camiseta é curta para o personagem; pode pôr alguns tênis diferentes nos personagens com marcas neles". PROPOSTA, no `acabamento_hd.py` (só com `HD.ativar(True)`):

1. **Camiseta comprida** (`CAMISA = {"ext": 0.17, "abre": 0.025}`):
   - a barra desce 0,17 H abaixo da cintura, cobre o cós e o alto do quadril e abre um pouco embaixo;
   - a emenda com a camiseta original é suave (máscara em gradiente) e não aparece em close;
   - a barra mantém o pesponto duplo;
   - vale só para quem usa camiseta (terno, jaleco e armadura não mudam).
2. **Tênis por personagem** (`TENIS_ELENCO`): quatro modelos desenhados por nós.

   | Modelo | Características | Personagens |
   |---|---|---|
   | corrida | faixa curva | Dudu (branco/laranja), Lucas (azul) |
   | cano alto | contraforte e círculo com a marca | Heitor (vermelho), Mãe (lilás) |
   | skate | sola grossa com friso | Davi (preto), Esposa (branco/coral) |
   | robusto | sola ondulada em dois tons | Jubileu (cinza/verde) |

   - Personagem novo pode escolher o modelo por `esp["tenis_modelo"]`.
   - Sapato social e chinelo não mudam.
3. **Marcas**: só símbolos próprios do canal, sem texto: raio, lupa, seta dupla, hexágono.
   - Nenhuma marca de terceiros (Nike, Adidas, Puma, Converse, Vans etc.), pela regra do canal.
   - Ficam na lateral da biqueira, porque a barra do jeans cai sobre o meio do tênis.

Arquivos em `saida/`:
- `roupa_frente_antes_x_depois.jpg` e `roupa_tres_quartos_antes_x_depois.jpg`: o elenco de camiseta, antes e depois;
- `tenis_close.jpg`: os tênis de cada personagem em 3/4, perfil e frente;
- `F_camiseta_cintura.png`: a camiseta comprida no cenário, em close na cintura;
- `prova_hd_F_tela_cheia.mp4`: a cena de prova com tudo.

Uso: `.venv/bin/python producoes/prova_hd/prova_roupa.py`.

## Lente cinematográfica (09/12/2026): fundo desfocado quando a câmera se aproxima
Pedido do diretor: "fazer exatamente como os vídeos de referência quando tem uma certa aproximação dos personagens o desfoque do fundo, quero algo profissional e bem cinematográfico". **APROVADA pelo diretor em 09/12/2026 ("Aprovei assim") como padrão dos próximos episódios.**

**Medido nas referências.** Só recortes de fundo, sem personagem, cartão ou legenda. Desfoque em px de gaussiano equivalente, numa tela de 1080 de largura. Régua: razão de energia de gradiente, calibrada com um fundo nosso nítido borrado em valores conhecidos.

| quadro | desfoque do fundo |
|---|---|
| v24 close 1,0 s / 35,3 s / 51,0 s | 4,9 / 5,4 / 5,3 px |
| v22 close 0,6 s | 5,5 px |
| v22 plano médio/geral 86,5 s | 1,4 px |
| v24, mediana por escala (faixa do alto, sem planos com cartão) | geral 0,8 · médio 1,4 · americano 1,8 · close 1,7 (p75 3,3) |

- Conclusão: o fundo borra muito no close e quase nada no plano geral. Até uma parede logo atrás do personagem borra no close (v24 51,0 s).
- O que mede menos que o visto: na v24 a faixa do alto de muitos closes tem cabelo ou cartão nítido, o que puxa a mediana por escala para baixo. Os recortes escolhidos à mão são o número confiável.

**O que a lente faz** (`cenografia/nucleo/lente_cine.py`, módulo novo; o foco do EP12 não foi alterado):
1. **Desfoque proporcional à aproximação.** O raio do desfoque cresce com o quadrado do tamanho do personagem na tela, como uma lente mais longa no close. A conta é raio = 24 px × (px por metro no foco ÷ 1650)² × |1 − foco/distância|.
   - Plano geral: fundo praticamente nítido.
   - Close: o fundo borra como na referência.
   - O chão junto aos pés fica na distância do foco e continua nítido.
2. **Bokeh de disco**, não gaussiano, feito em luz linear.
   - A luz forte pesa mais na média: janela e luz viram mancha redonda, sem desbotar a cor.
   - Na 1ª tentativa a janela ficou branca; isso foi corrigido.
3. **Sem halo.** O fundo é borrado só com pixels de fundo, então a cor do personagem não vaza. A borda do cabelo foi conferida em 100 %.
4. **Rampa contínua.** O raio vem do zoom de cada quadro, então a aproximação suave da câmera abre o desfoque suavemente.
5. **Primeiro plano** (mais perto que o foco) espalha por cima da cena, para planos por cima do ombro. A cena de prova não tem primeiro plano, então isso só foi testado em imagem sintética.

**Medido na prova**, mesma régua, no fundo de tijolo sem a marca d'água:

| tempo | zoom | atual | lente |
|---|---|---|---|
| 0,6 s | 1,5 | 0,4 | 0,0 |
| 2,55 s | 3,3 | 3,2 | 4,3 |
| 4,6 s | 4,1 | 4,3 | 5,9 |
| 6,3 s | 2,6 | 3,4 | 3,4 |
| 7,4 s | 4,0 | 4,2 | 5,7 |

- A referência fica em 4,9–5,5 nos closes, já com a compressão do TikTok.
- A 1ª calibração (R_REF 30) deu 6,2 no close; por isso ficou 24.
- O "atual" já tem um amaciamento do zoom digital da placa, mas ele não é desfoque de lente: no atual o tijolo ainda se lê no close.

Arquivos em `saida/`:
- `lente_antes_x_depois_*.jpg`: atual × lente nova, por quadro;
- `prova_hd_lente_tela_cheia.mp4`: a cena com a lente;
- `prova_hd_F_x_lente.mp4`: lado a lado, atual × lente.

Ligar numa produção nova: no `render_cena`, no lugar de `V22.foco(...)`, use `LC.aplicar(img, z, al, fm, LC.px_por_m_placa(Pc.f, camr["zoom"], fm))`.

Uso na prova: `prova_hd.py --quadros-l` e `prova_hd.py --video-l --de N --ate M --suf _a`.

## Limitações e o que não foi feito
- Acessórios (colar, fone, pulseira, chaveiro) existem na referência, mas são do figurino daquele criador: não copiei. Se o diretor quiser acessórios próprios para os nossos personagens, é uma decisão de figurino à parte.
- A sombra projetada supõe o ator em pé no chão. Para sentado, deitado ou voando, ela precisa ser desligada ou adaptada na integração.
- Cenário: a prova usa a mesma placa (calçada do EP12). Mais detalhe no cenário (neon, objetos, profundidade) é trabalho de cenografia por episódio.
- Avaliação visual feita por mim nos quadros. Não há áudio.
