# Prova visual "3D cartoon cinematográfico" (06/12/2026) — PROPOSTA, aguardando aprovação do diretor

Pedido do diretor: evoluir o acabamento (contorno luminoso com rim light e glow, luz principal/preenchimento/contraluz, sombras
e luz indireta, profundidade de campo, cenário com planos, câmera cinematográfica) **sem recriar, substituir ou alterar os
personagens oficiais**, e provar antes de integrar.

## Estrutura atual estudada (o que já existia e foi mantido)
| Sistema | Onde | Situação |
|---|---|---|
| Cenários 3D (Blender, Cycles/Eevee) com luz do sol, céu e luzes artificiais em camadas (céu/longe/meio/perto) | `cenografia/nucleo/`, placas `.cache/cenografia/` | mantido |
| Personagens: rigs oficiais v2.1 (desenho vetorial 2.5D feito por código, sombreado suave) | `personagens/elenco_v2/`, `personagens/heitor/rig_v2/` | **intocado** |
| Tom de luz X1 (cor da luz da cena no personagem, aprovado) | `personagens/heitor/extensoes/x1_tom_de_luz/` | mantido |
| Compositor: profundidade por pixel, sombras de contato, bloom, grade de cor | `cenografia/nucleo/compositor.py`, `atores_ep02.compor` | mantido |
| LUZ=v22 (proposta do EP12): volume, contorno simples, foco raso, vinheta | `producoes/ep12_muro_parte2/codigo/estilo_v22.py` | mantido |
| Câmera: travelling/zoom/flutuação, crash-zoom, chicote | `cenas_ep12.py` (`cam`, `_pos_estado`, `quadro`) | mantido |

## O que a proposta C (`LUZ=cine`, `estilo_cine.py`) acrescenta — só luz e composição
- **Luz principal** com terminador suave (lado da luz mais claro e quente).
- **Preenchimento**: a sombra recebe a cor do ambiente (azul/lilás) em vez de escurecer para cinza.
- **Contraluz (rim light)** que segue a silhueta EXTERNA inteira, mais largo do lado oposto à principal e em cima (ombros, cabeça),
  com **glow** suave que vaza só para fora da silhueta (não acende o vão entre as pernas nem entre braço e corpo).
- **Luz rebatida do chão** no terço de baixo do corpo e **oclusão** nas reentrâncias.
- **Luz volumétrica**: raios suaves a partir das fontes fortes do cenário (janela, poste, sol), por trás do personagem.
- Profundidade de campo, sombras de contato, câmera: os do sistema atual.

## Resultado (medido em `saida/medidas.json`)
- **Fidelidade do personagem: silhueta idêntica nos três acabamentos (IoU do alfa = 1,0)**; mesmo rig, mesma pose, mesmos
  rosto/olhos/cabelo/roupa/proporção. Só muda a luz que cada pixel recebe.
- Personagem mais claro que no padrão (L 119,5 × 103,6 em Lab 0–255) e mais destacado do fundo (diferença de luma
  personagem − entorno −0,079 × −0,137 no padrão). Neste cenário o fundo atrás dele é uma janela acesa: o personagem ainda fica
  um pouco mais escuro que o entorno imediato.
- Arquivos: `saida/comparacao_A_B_C.jpg` (A padrão aprovado · B v22 · C cine), `saida/contorno_zoom_A_B_C.jpg` (rosto e contorno
  ampliados), `saida/prova_A_x_C.mp4` (4 s com a câmera aproximando, A à esquerda, C à direita), PNGs em resolução cheia.

## Limitações (o que NÃO foi feito, e por quê)
- **Personagens "totalmente modelados em 3D"** (item 1 do pedido) não foi feito: os personagens oficiais do canal são rigs
  vetoriais 2.5D desenhados por código. Fazer modelos 3D seria recriar os personagens, o que a regra absoluta do mesmo pedido
  proíbe. Precisa de decisão do diretor (ver a pergunta na entrega).
- Reflexos e iluminação global no personagem são aproximados na composição (o personagem não está dentro do Blender).
- Avaliação visual feita por mim nos quadros; o áudio não se aplica.

Uso: `.venv/bin/python producoes/prova_cine/prova_cine.py [--video]` (precisa da placa MUR_calcada do EP12 no cache).
