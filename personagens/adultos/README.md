# Juca e Jandira — rig adulto (v1 aprovado em 27/11/2026; v1.1 APROVADO em 27/11/2026: braço mais baixo)

Personagens do EP02 ("E se a sua namorada te desse um videogame…"). Nomes definidos pelo diretor em 27/11/2026; aparência proposta pelo Claude.

- **Rig:** `rig_adulto.py` carrega uma cópia própria do rig oficial do Heitor v2.1 (`heitor_v2`, `animacao`, `gestos`) por personagem e troca só paleta, proporções de adulto (5 H), ossos, larguras, cabelo, tronco, calça e calçado. **O rig do Heitor não foi alterado.** Esqueleto, IK, mãos de 5 dedos, rosto, expressões, caminhada/corrida e a regra do cotovelo são os do v2.1.
- **Modelos:** `modelos.json` (paleta hex, proporções, ossos, larguras).
- **Juca:** ~28 anos, pele morena, cabelo crespo curto, barba rala, camiseta verde "Modo Curioso", moletom cinza, chinelo.
- **Jandira:** ~27 anos (em cena, 94 % da altura do Juca), cabelo longo ondulado com risca lateral, cílios, camiseta roxa "Modo Curioso", jeans, tênis branco com faixa roxa.
- **Expressões novas:** `vidrado` (olhos arregalados no jogo), `irritada`, `desconfiada`; parâmetros de rosto `olheira` e `barba` (0–1) para a passagem de tempo.
- **Poses e objetos do EP02:** `poses.py` (sentado jogando, segurando a caixa, braços cruzados; controle, caixa de presente e console genéricos, sem marca).
- **Folhas:** `folhas/folha_modelo_*.png`, `folhas/folha_expressoes_*.png`, `folhas/folha_poses_ep02.png`. Regerar: `../../.venv/bin/python folhas.py && ../../.venv/bin/python folha_poses.py` (a segunda também confere os cotovelos: 0 invertidos nas 6 poses).

Limitações: o cabelo da Jandira não balança ainda (fica para a animação); as vistas espelhadas trocam o lado da risca do cabelo (mesma limitação do Heitor); o controle de perfil é um desenho frontal comprimido (trapaça 2D).

## v1.1 — APROVADA pelo diretor em 27/11/2026 (pedido depois do EP02): só o braço mais baixo
1ª tentativa (ombro do corpo mais baixo, pescoço mais longo) **recusada pelo diretor: "o antes está melhor, seria somente
abaixar um pouco mais o braço para o ombro não ficar muito em cima"**. Versão atual da proposta:
- corpo, pescoço e tronco **iguais à v1 aprovada**;
- só o **encaixe do braço** desce 0,10 H (`ombro_braco` 3,62 H; a linha do ombro da camiseta continua em 3,72 H): a manga
  deixa de subir acima da linha do ombro;
- o topo arredondado do braço começa 0,06 H abaixo da junta (fica escondido dentro da manga).
Antes × depois: `folhas/proposta_v1_1_ombros_antes_depois.jpg`. Folhas regeneradas; 0 cotovelos invertidos nas poses do EP02.
Obs.: o EP02 foi renderizado com a v1; renderizar o EP02 de novo agora usaria a v1.1.

## Julius (o presidente) — PROPOSTA (02/12/2026)
Personagem **original** do canal para o episódio "E se … fosse presidente do Brasil?". Pedido do diretor: "careca, negro, alto e
forte". **Não é cópia** de personagem de terceiros nem da aparência de um ator (regra fixa do canal): traços próprios —
barba curta grisalha, óculos de aro escuro, terno azul-marinho, gravata vinho e patch bordado "Modo Curioso" no peito (ID-002).
Rig adulto v1.1 com: `cabelo: careca` (brilho no topo), `oculos`, `roupa: terno` (camisa branca em V, gravata, lapelas,
botões), `manga_longa` (punho da camisa), `calca: social` (cinto com fivela), sapato preto, `barba_forma: curta`, ombros e braços
mais largos, mãos 25 % maiores; em cena, 1,90 m. Parâmetro de rosto novo `palido` (0–1) para o "ficou branco".
Folhas: `folhas/folha_modelo_presidente.png`, `folhas/folha_expressoes_presidente.png`.

**Atualização (02/12/2026, decisão do diretor):** nome "Julius", **sem barba e sem óculos**. Registro: o nome é o de um
personagem de série de terceiros; o diretor decidiu usá-lo (na fala e no nome do personagem). O desenho continua sendo do
canal (estilo, figurino de presidente, patch "Modo Curioso"), sem reproduzir a arte da série nem o rosto de um ator.
