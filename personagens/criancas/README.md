# Elenco do EP05 — Heitor forte, Jubileu, Davi e o vilão (PROPOSTA, 02/12/2026)

Pedido do diretor no EP05: "fazer o Heitor e os personagens com os braços um pouco mais forte e as pernas também".
Os nomes Jubileu e Davi vêm do roteiro do diretor. A aparência é proposta do Claude e aguarda aprovação.

- **Nenhum rig aprovado foi alterado.** `rig_crianca.py` carrega cópias próprias, como o rig adulto já faz:
  - **Heitor forte:** cópia do rig oficial v2.2. Só as formas dos membros engrossam: braço, antebraço, coxa, canela, manga e barra. Cabeça, rosto, tronco, estampa, ossos, IK, ciclos e a regra do cotovelo são os do v2.2.
    - Larguras (em H), original → forte: braço 0,19/0,165 → 0,25/0,215; antebraço 0,165/0,13 → 0,215/0,168; coxa 0,34/0,29 → 0,41/0,345; canela 0,29/0,27 → 0,345/0,315.
    - Mão 6 % maior.
  - **Jubileu** (terra): 10–12 anos, 1,32 m, pele negra, crespo com volume no alto, camiseta verde-musgo "Modo Curioso", calça cáqui e tênis branco com faixa verde. É o mais baixo e o mais largo dos três.
  - **Davi** (voo): 10–12 anos, 1,46 m, pele clara, cabelo loiro-escuro espetado, olhos verdes, camiseta vermelha "Modo Curioso", jeans escuro e tênis com faixa vermelha.
  - **Vilão:** adulto, 1,95 m, armadura escura de placas com núcleo e linhas de luz roxa (#a86bff), capacete com o rosto aberto, manoplas, botas e o **patch bordado "Modo Curioso"** no peito (ID-002: figurino que não é camiseta leva patch). Expressões novas: `sorriso_mau` e `ameaca`.
  - Jubileu e Davi usam o rig adulto v1.1 com proporções de criança (4 H, as mesmas do Heitor). Os dois cabelos novos (`crespo_alto`, `espetado`) e o capacete são desenhados aqui.
- **Modelos:** `modelos.json`.
- **Folhas:** `folhas/folha_elenco_ep05.png` (inclui o Heitor v2.2 ao lado do Heitor forte, para comparar), `folhas/folha_vistas_*.png` e `folhas/folha_expressoes_*.png`. Para regerar: `../../.venv/bin/python folhas.py`.

Limitações:
- Nas vistas espelhadas, o lado do cabelo espetado e do crespo troca (mesma limitação do Heitor).
- O capacete do vilão no perfil cobre a orelha e parte da nuca. É intencional, mas ele lê como "capuz".
