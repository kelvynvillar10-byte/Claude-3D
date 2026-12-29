# Decupagem reversa da v24, plano a plano

Vídeo: `snaptik_7716399568790818055_v3.mp4` (138,9 s, 82 planos). Feita em 09/12/2026 a pedido do diretor ("análise bem profunda… o máximo parecido possível").

**Como foi feita**
- Medido pela ferramenta `tools/analise/decupagem_reversa.py`: tempo, duração, movimento e zoom de câmera (vindos do `shots.json` do vref), foco (nitidez do centro ÷ borda) e fração de pele.
- Folhas: `decupagem/planos_01.jpg` … `planos_09.jpg`, com 3 quadros por plano (15, 50 e 85 %).
- Visto, olhando as 9 folhas plano a plano: escala, composição, ação do corpo, rosto, efeito e transição. A classificação está em `decupagem/classificacao.py`.
- Não verificado: o som de cada plano (não ouvido) e o movimento entre os 3 quadros amostrados.

Copiamos só o ESTILO. Personagens, nomes, @ do criador, cartões e história são do outro criador e não entram nos nossos vídeos.

## 1. Números que saem da decupagem

| escala | planos | % dos planos | % do tempo | duração mediana |
|---|---|---|---|---|
| close (cabeça e ombros) + super close | 22 | 27 % | 22 % | 1,2 s |
| plano médio (cintura para cima) | 19 | 23 % | 26 % | 1,7 s |
| americano / ajoelhado inteiro | 19 | 23 % | 23 % | 1,2 s |
| geral (corpo inteiro com ambiente) | 11 | 13 % | 15 % | 1,9 s |
| insert (mão, objeto, papel, anatomia) | 11 | 13 % | 13 % | 1,4 s |

- **Três quartos do vídeo é rosto e meio corpo** (close + médio + americano = 73 % dos planos). O plano geral aparece só para situar (doca, rua, porta voando) e dura um pouco mais.
- Planos com rosto chorando: 8. Com esforço "> <": 8. Com surpresa (olhos grandes): 5.
- Cartões de interface (HUD) em 8 planos e raio-X com rótulo em 4.
- Por cima do ombro (OTS): 4. Fundo desfocado de propósito (DOF): 5. Dois personagens no quadro: 6.
- Chicote: 2. Crash-zoom: 3.
- Câmera: em quase todo plano há push-in (aproximação lenta, +3 a +16 %). Pull-out forte só para revelar (−21 %, −35 %, −56 %). Plano totalmente parado só em 6, todos curtos (0,2 a 1,1 s).

## 2. A gramática que se repete (o que copiar)

1. **Sequência de emoção em 3 planos:** close falando → close mais perto com a emoção (choro, susto) → plano médio ou americano com o gesto do corpo (mão no peito, ajoelhar). Exemplos: 11 → 14 → 15 e 20 → 21 → 22.
2. **Toda frase importante tem gesto de mão:** palma para cima (7 planos), mão no peito (3), apontar para si, enxugar lágrima ou nariz com o antebraço ou a mão. A mão entra no quadro do close, perto do rosto.
3. **O esforço se lê no corpo inteiro:**
   - agacha dobrando os joelhos antes de erguer (37);
   - a carga muda de ombro, com o corpo inclinado para o lado oposto (contrapeso, 42);
   - pernas tremem (38);
   - rosto "> <" durante toda a carga e olhos abrindo no alívio (40).
4. **Explicação por raio-X:** o corpo fica azul translúcido, com ossos ou nervos desenhados e uma etiqueta curta ("cálcio", "nervo", "extensor"), sem tirar o personagem do quadro (38, 45, 46, 48).
5. **Insert anatômico com mergulho:** close da boca ou do olho, depois zoom para dentro e o insert desenhado (cérebro, cordas vocais), com crash-zoom (3 → 4, 31, 76 → 77).
6. **Insert de mão em POV** para objetos com informação (moeda e papel, corte na palma, mãos curando): 52, 54, 56. A mão ocupa a tela, com fundo desfocado.
7. **Papel ou documento em insert com DOF forte e dedo apontando** (66, 68). O texto do papel é curto e legível.
8. **Cortes de diálogo com OTS:** as costas de um em primeiro plano, desfocadas, e o outro no meio do quadro (57, 60, 63, 65). O personagem do fundo fica desfocado quando o da frente fala (69).
9. **Profundidade com coisas passando na frente:** figurantes desfocados atravessam o primeiro plano (29); desfoque em primeiro plano no plano geral (16).
10. **Cartões de interface (HUD) com pop** para nome, idade, poder, regras e barra de fôlego, sempre no alto do quadro, translúcidos, entrando com escala (20–23, 28–30, 57, 79–80). *Para nós: só se o tema tiver "ficha"; com texto nosso e "MODO CURIOSO" na marca.*
11. **Contador fixo no canto** durante a sequência de tensão (11–27). Na virada, o contador vai para o centro e desfoca o resto (27).
12. **Golpe ou impacto:** estrela de impacto, anel de choque no chão, poeira, câmera parada no plano do impacto (75). Antes dele, câmera em movimento (73–74).
13. **Plano do lugar vazio** (mesa e prato, sem gente) para a ausência (13).
14. **Reflexo** (na poça, invertido) para o momento de "olhar para si" (19).
15. **Gancho final** em plano geral noturno, com o herói andando na direção do conflito (82).

## 3. Rosto e atuação (visto nos quadros)

- Olho com branco e pupila grande em quase todos os closes. Brilho na pupila. Pálpebra de cima corta o olho na tristeza e no tédio (64: piscada lenta do cobrador).
- Choro: lágrima em filete do olho até a bochecha, por vários planos seguidos (14–30), e boca para baixo.
- Esforço: olhos "> <", boca apertada e dentes à mostra. Volta ao olho normal no alívio.
- Rubor nas bochechas da irmã (57, 70) para vergonha e medo.
- Machucado contínuo entre planos: sangue no nariz (33, 47, 58–61) e corte na mão (54–56). Fica de um plano para o outro.
- Pisca em closes longos (5, 59, 64).
- Mão na cintura + garra erguida = pose de decisão, repetida (12, 71, 81).

## 4. Diferenças para o nosso EP12 (plano atual) e o que mudar

| item | v24 | EP12 hoje | mudar |
|---|---|---|---|
| cortes/min | 35 | ~32 (74 planos com os subcortes em 138,9 s) | ok |
| close + médio + americano | 73 % | menos closes, mais plano geral (medir no render) | mais closes de reação nos trechos de emoção (sequência de 3 planos) |
| choro com lágrima | 8 planos | 1 menção, sem lágrima desenhada | precisa do rosto v24 (PROPOSTA na demonstração) |
| esforço "> <" | 8 planos | sem | idem (expressão `esforco` da demonstração) |
| gesto de mão na fala | quase todo plano | `gesto_fala` genérico | palma para cima, mão no peito, enxugar: novos gestos (PROPOSTA) |
| OTS em diálogo | 4 | 0 | usar nos diálogos Dudu × Sebastião |
| DOF / primeiro plano desfocado | 5 + 2 | pouco | desfocar o 2º personagem e o primeiro plano |
| insert de mão POV | 3 | 0 | ouro na mão, cenoura na mão |
| raio-X com rótulo | 4 | 0 | só onde o roteiro explicar o corpo |
| impacto (estrela, anel, poeira) | sim | poeira só | anel e estrela no impacto |
| push-in em quase todo plano | sim | sim | ok |

O que depende de aprovação: rosto v24 (lágrima, esforço, olho com branco fora do susto), *lip flap* e gestos novos. Hoje a regra "olho branco arregalado só em susto" continua valendo até o diretor decidir sobre a demonstração.

## 5. Tabela plano a plano

| # | tempo | dur | escala | composição | câmera (medida) | corpo | rosto | efeito/gráfico | saída |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.0–1.9 | 1.90 | C | frontal, centro | push-in +18% | parado, ombros sobem | choque, boca aberta | - | corte |
| 2 | 1.9–2.5 | 0.60 | C | frontal, mais perto | tilt baixo + crash-zoom +48% | recuo de cabeça | choque maior | crash-zoom | corte |
| 3 | 2.5–2.7 | 0.20 | SC | olho | parada -0% | - | olho arregalado | - | zoom para dentro do olho |
| 4 | 2.7–5.6 | 2.90 | INS | cérebro | push-in +20% | - | - | insert anatômico | corte |
| 5 | 5.6–6.1 | 0.53 | C | frontal | pull-out -9% | cabeça inclina | pisca, boca 'o' | - | corte |
| 6 | 6.1–6.9 | 0.73 | PM | frontal | push-in +3% | mão aberta levantada ('espera') | sobrancelha erguida | - | corte |
| 7 | 6.9–9.6 | 2.73 | PM | 3/4 | push-in +9% | palmas para cima alternando | fala, sobrancelhas mexendo | - | corte |
| 8 | 9.6–12.1 | 2.47 | PM | de costas | push-in +6% | vira a cabeça | - | painel HUD | corte |
| 9 | 12.1–13.5 | 1.47 | PM | frontal | push-in +7% | mão no peito ('comigo') | fala firme | - | corte |
| 10 | 13.5–16.9 | 3.40 | PM | 3/4 | push-in +3% | gesto de mão | fala | painel HUD | corte |
| 11 | 16.9–20.6 | 3.67 | PM | 3/4 -> frontal (pan) | pan esq + push-in +15% | palma para cima, depois mão no peito | triste -> boca aberta | contador de tempo no canto | corte |
| 12 | 20.6–22.6 | 2.03 | PA | frontal, cidade atrás | push-in +3% | garra erguida, mão na cintura | fala, leve sorriso | contador | corte |
| 13 | 22.6–23.7 | 1.10 | INS | mesa vazia, prato | push-in +10% | - | - | cutaway do lugar vazio (ausência) | corte |
| 14 | 23.7–25.2 | 1.50 | PM | frontal | push-in +5% | palma para cima | choro (lágrimas) | contador | corte |
| 15 | 25.2–27.1 | 1.87 | G | de cima, ajoelhado na poça | tilt cima + push-in +3% | cai de joelhos, tilt acompanha | olhos fechados, choro | ondas na água | corte |
| 16 | 27.1–27.8 | 0.73 | G | de longe, desfoque na frente | parada +2% | ajoelhado, parado | choro | número '2' gigante vermelho | corte |
| 17 | 27.8–29.8 | 1.93 | PA | frontal, ajoelhado | push-in +3% | mão aponta para si | fala, lágrimas | - | corte |
| 18 | 29.8–30.9 | 1.17 | PM | frontal | push-in +2% | mão aberta no peito | choro forte | - | corte |
| 19 | 30.9–34.1 | 3.20 | C | reflexo na poça (imagem invertida, moldura de água) | push-in +8% | - | choro, olhar para si | reflexo | corte |
| 20 | 34.1–34.8 | 0.70 | C | frontal, bem perto | push-in +4% | - | choro, olhos grandes | cartão 'nome' entra com pop | corte |
| 21 | 34.8–36.1 | 1.23 | C | frontal, rosto enche a tela | push-in +7% | - | olhos arregalados com lágrimas | cartão | corte |
| 22 | 36.1–37.9 | 1.87 | PM | frontal (pull-out revela) | pull-out -21% | - | choro | cartão 'Poder: copiar' completa | corte |
| 23 | 37.9–39.1 | 1.17 | PA | de cima (tilt), pull-out | tilt cima + pull-out -16% | ajoelhado | choro | cartão | corte |
| 24 | 39.1–40.4 | 1.33 | INS | macro da mão segurando a pedra | push-in +13% | dedos giram a pedra | - | brilho, fundo desfocado (DOF forte) | corte |
| 25 | 40.4–43.5 | 3.10 | G | frontal, corpo inteiro | push-in +14% | braço com contorno branco (cópia) | neutro | contorno/eco no braço | corte |
| 26 | 43.5–43.8 | 0.23 | C | frontal | parada +0% | - | sobrancelha franzida | - | corte |
| 27 | 43.8–47.3 | 3.57 | C -> PA | tilt + pull-out -56% | tilt cima + pull-out forte -56% | levanta | decidido | termina em desfoque com o contador no centro | desfoque |
| 28 | 47.3–48.4 | 1.03 | PA | frontal | push-in +11% | enxuga lágrima com o antebraço | olhos fechados | cartão 'II' entra | corte |
| 29 | 48.4–50.3 | 1.93 | PA | frontal, gente passando na frente desfocada | push-in +3% | ajoelhado | triste | figurantes em primeiro plano | corte |
| 30 | 50.3–52.1 | 1.77 | C | frontal | push-in +11% | sentado, braços apoiados | decidido, sobrancelha baixa | cartão 'I' com gota | corte |
| 31 | 52.1–54.2 | 2.10 | INS | cérebro com sonda | crash-zoom +44% | - | - | crash-zoom, brilho | flash |
| 32 | 54.2–54.4 | 0.20 | INS -> C | transição | pull-out -9% | mão na testa | dor | flash de transição | corte |
| 33 | 54.4–56.9 | 2.53 | C | frontal | push-in +9% | mão na testa, depois no queixo | dor, nariz sangrando | sangue no nariz | corte |
| 34 | 56.9–59.6 | 2.73 | G | de trás, andando nos trilhos | pan esq + tilt baixo + push-in +14% | caminha de costas | - | estabelecimento (doca) | corte |
| 35 | 59.6–60.4 | 0.73 | PM | grupo de 4 | push-in +6% | riem, corpos balançam | riso | - | corte |
| 36 | 60.4–62.6 | 2.23 | PM | 3/4, chefe | push-in +6% | aponta com o polegar, palma | bravo, fala | garra entra no quadro | corte |
| 37 | 62.6–64.0 | 1.40 | G | lateral baixo | pull-out + giro -7% | agacha, dobra joelhos, ergue a caixa | esforço '> <' | giro de câmera | corte |
| 38 | 64.0–71.5 | 7.53 | PA | frontal | tilt baixo + push-in +8% | carrega a caixa, pernas tremem | esforço '> <' | raio-X dos ossos + rótulo 'cálcio' | corte |
| 39 | 71.5–73.2 | 1.70 | PM | frontal | push-in +13% | garra embaixo da carga | esforço '> <' | - | corte |
| 40 | 73.2–74.4 | 1.20 | PM | 3/4 | push-in +5% | caixa no ombro | alívio, olhos abertos | - | corte |
| 41 | 74.4–76.8 | 2.33 | PM | 3/4, colega atrás | push-in + giro +4% | anda com tora no ombro, inclina | esforço -> alívio | colega reage ao fundo | corte |
| 42 | 76.8–79.2 | 2.40 | G | frontal | push-in +13% | carga no outro ombro, corpo inclinado (contrapeso) | esforço | - | corte |
| 43 | 79.2–80.8 | 1.63 | PA | chicote entre dois | chicote + tilt baixo + push-in +11% | golpe na sucata | surpresa -> esforço | chicote (whip pan) até o colega | chicote |
| 44 | 80.8–81.9 | 1.13 | C | frontal | push-in +4% | garra levantada | esforço '> <' | - | corte |
| 45 | 81.9–85.4 | 3.50 | PM | 3/4 | push-in +19% | braço estendido | concentrado | raio-X dos nervos + rótulo 'nervo' | corte |
| 46 | 85.4–89.5 | 4.07 | PM | pan + tilt até o colega | pan esq + tilt cima + crash-zoom +42% | gesto, colega golpeia | - | raio-X + rótulo 'extensor' | corte |
| 47 | 89.5–90.6 | 1.07 | C | frontal | push-in +3% | enxuga o nariz com a mão | bravo, nariz sangrando | sangue | corte |
| 48 | 90.6–91.5 | 0.97 | C | 3/4 | push-in +7% | garra abre (raio-X) | surpresa -> decidido | raio-X da pinça | corte |
| 49 | 91.5–94.2 | 2.67 | PA | chicote | chicote +2% | esmaga sucata | esforço | chicote até o colega | chicote |
| 50 | 94.2–94.7 | 0.50 | PM | frontal entre pilhas | push-in +3% | dá de ombros, palma para cima | meio sorriso | - | corte |
| 51 | 94.7–95.4 | 0.73 | PA | dois (chefe com prancheta) | push-in +4% | chefe aponta, Dudu escuta | chefe bravo | quadro 'vagas' no fundo | corte |
| 52 | 95.4–97.7 | 2.30 | INS | POV mão com moeda + papel | pan esq + tilt baixo + pull-out forte -35% | mão abre | - | papel 'vencido', garra entra | corte |
| 53 | 97.7–99.0 | 1.27 | G | porta de casa, irmã de costas na frente | pan esq + push-in + giro +13% | entra com sacola | neutro | - | corte |
| 54 | 99.0–100.4 | 1.37 | INS | POV mão com curativo | tilt cima + push-in +5% | mão gira | - | corte na palma | corte |
| 55 | 100.4–101.8 | 1.43 | PA | dois de perfil | push-in +14% | irmã segura a mão dele | preocupada | - | corte |
| 56 | 101.8–104.2 | 2.43 | INS | mãos dela sobre a palma | push-in + giro +4% | mãos se movem | - | brilho de cura, corte fecha | corte |
| 57 | 104.2–107.2 | 2.97 | C | por cima do ombro dele (OTS) | push-in +16% | - | irmã: rubor, olhos grandes | cartão da irmã (mãos, valor) | corte |
| 58 | 107.2–108.6 | 1.37 | C | frontal | push-in +16% | - | surpresa (olhos arregalados) | sangue no nariz | corte |
| 59 | 108.6–109.5 | 0.93 | C | 3/4, pan | pan dir + push-in +9% | mão gesticula | fala, pisca | - | corte |
| 60 | 109.5–111.6 | 2.13 | C | OTS dela (costas em primeiro plano) | push-in +14% | - | fala firme | - | corte |
| 61 | 111.6–112.5 | 0.87 | PA | dois de perfil | push-in +4% | segura o braço dela | fala firme / ela surpresa | - | corte |
| 62 | 112.5–113.3 | 0.83 | PM | dois olhando a porta | parada +0% | viram a cabeça juntos | surpresa | luz com poeira | corte |
| 63 | 113.3–114.4 | 1.10 | PA | OTS dele (costas) -> cobrador na porta | push-in +9% | - | cobrador sério | - | corte |
| 64 | 114.4–115.4 | 0.93 | C | frontal cobrador | push-in +3% | - | pisca devagar, sem falar | - | corte |
| 65 | 115.4–116.4 | 1.07 | PA | OTS | push-in +6% | cobrador mostra papel | sério | - | corte |
| 66 | 116.4–117.3 | 0.90 | INS | papel com dedo apontando | push-in +3% | dedo bate | - | DOF forte, fundo desfocado | corte |
| 67 | 117.3–118.5 | 1.17 | PA | pan + tilt | pan esq + tilt baixo + push-in +13% | cobrador mostra outro papel | sério | - | corte |
| 68 | 118.5–119.2 | 0.73 | INS | contrato | push-in +9% | - | - | DOF forte | corte |
| 69 | 119.2–120.2 | 0.97 | PA | cobrador na frente, Dudu atrás desfocado | push-in +4% | cobrador olha para o lado | sério | DOF em dois planos | corte |
| 70 | 120.2–121.2 | 1.03 | PA | frontal irmã | pan esq + tilt cima +2% | mão no peito | medo, rubor | - | corte |
| 71 | 121.2–122.4 | 1.20 | PA | contra-plongée leve | push-in +16% | ergue a garra, mão na cintura | bravo | - | corte |
| 72 | 122.4–123.6 | 1.20 | C | frontal cobrador | push-in +10% | peito infla | boca abrindo | linhas de ar entrando na boca | corte |
| 73 | 123.6–124.7 | 1.10 | PA | pan + pull-out | pan esq + pull-out -11% | grito; Dudu e porta voam | grito | porta voando | corte |
| 74 | 124.7–125.6 | 0.90 | G | rua, de longe | pan esq + push-in +4% | voa para trás com a porta | susto | - | corte |
| 75 | 125.6–126.7 | 1.07 | G | rua | parada -0% | cai, impacto | dor | estrela de impacto, anel de choque, poeira | corte |
| 76 | 126.7–127.0 | 0.33 | C | frontal, boca enche a tela | parada +0% | grito | grito | zoom para dentro da garganta | match cut |
| 77 | 127.0–129.7 | 2.63 | INS | cordas vocais | tilt cima + crash-zoom + giro +93% | - | - | insert anatômico, crash-zoom +93% | corte |
| 78 | 129.7–132.4 | 2.70 | G | porta, irmã ao fundo desfocada | tilt baixo + push-in +32% | cobrador parado | sério | DOF | corte |
| 79 | 132.4–134.2 | 1.80 | PA | nos escombros | push-in +10% | levanta, garra pronta | bravo | cartão 'fôlego' com barra caindo | corte |
| 80 | 134.2–135.8 | 1.67 | C | frontal cobrador | push-in +7% | - | boca aberta, ofegante | barra de fôlego vazia | corte |
| 81 | 135.8–136.3 | 0.47 | PM | frontal | parada +0% | garra erguida, mão na cintura | decidido, nariz cortado | - | corte |
| 82 | 136.3–138.9 | 2.63 | G | rua inteira à noite | push-in +4% | Dudu anda até a porta | - | gancho para a parte 3 | fim |
