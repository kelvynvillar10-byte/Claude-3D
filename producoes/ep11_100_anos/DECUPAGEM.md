# EP11 — "E se você voltasse 100 anos no passado no Brasil?" — decupagem cena por cena

Narração do diretor (MiniMax, voz "Kelvyn2"), tratada no padrão expressivo: **648,7 s** (10 min 49 s), 137 frases.
É um **formato especial (vídeo longo)**, pedido do diretor: "fazer esse vídeo longo, bem detalhado e sem erros, analisar
cena por cena e fazer ser bem interessante".

## Como a narração foi analisada
- 137 frases alinhadas palavra a palavra (Whisper + texto do roteiro). Tempos abaixo = tempos da voz final.
- Diferenças fala × roteiro (só de pronúncia, nenhuma de conteúdo): "pra" por "para a", "entregue" por "entrega",
  "Arthur" por "Artur", alguns "o"/"a" a mais. Um trecho que o Whisper marcou como "não falado" ("ser a solução", 243 s)
  **foi conferido pela energia da voz**: está falado (243,35–244,35 s); só o alinhamento estava espremido.
- Pausas: 3 suspeitas revisadas à mão (pausa do ponto em 244 s mantida; 0,2 s em "no tempo | não seria"; a pausa
  dramática "1926… ou continuar" mantida). Maior pausa interna 0,5 s. QA da narração 14/14.
- A narração é contínua (quase sem respiro): o ritmo da imagem vem dos **cortes nas palavras-chave**.

## Princípios desta decupagem
1. **Tudo o que a narração diz aparece na tela no momento em que é dito** (mapa fala → imagem pelos tempos das palavras).
2. **O "você" é o Dudu** (EP10), de camiseta turquesa "Modo Curioso", jeans e tênis: a roupa de hoje no meio de 1926 é a
   piada visual e o fio condutor. Todo o resto do elenco veste figurino de época (`personagens/elenco_v2/elenco_ep11.py`).
3. **Contraste 2026 × 1926**: cada "não existe…" vira um ícone de hoje (genérico, sem marca) que é riscado.
   Netflix, YouTube, TikTok, WhatsApp e Google aparecem só falados e na legenda: na imagem, ícones genéricos, sem logotipo.
4. **Ritmo**: planos de 1,5–4 s; insert gráfico entre planos de cenário para descansar o olho; câmera sempre se movendo
   (aproximação, travelling, panorâmica).
5. **Fatos**: nada de número que a narração não diz. Linhas do tempo só com as datas faladas (1888, 1926, 1928, 1943) e
   as da República Velha (1889–1930). Artur Bernardes só em manchete de jornal, sem retrato. Abolição e desigualdade
   racial com imagem simbólica e respeitosa (corrente partida, caminho com barreiras), nunca caricatura.
6. Regras fixas: olho branco só no susto (lista `SUSTO`: a máquina do tempo); sem mão nas costas; caminhada de perfil;
   sentado de corpo inteiro só de perfil; mão e braço nunca atravessam cama, banco ou mesa (`mao_no_apoio`).

## Cenários
| Cenário (novo) | Câmeras | Usado em |
|---|---|---|
| **Quarto de 1926** (manhã e noite): cama de ferro, colchão de palha, parede caiada, janela de madeira sem cortina, folhinha "1926", bacia e jarro, baú, lamparina | Q_cama, Q_geral, Q_janela, Q_parede · noite: Q_cama_noite, Q_geral_noite | B2, B13, B14 |
| **Capital de 1926**: rua de paralelepípedo com trilhos e fiação de bonde, calçada de pedra portuguesa, casarões ecléticos com sacada, lojas com toldo, café com mesas, lampiões, bonde elétrico, automóvel antigo, praça com coreto, fachada de cinema, palacete | C_porta, C_geral, C_calcada, C_bonde, C_cafe, C_alto, C_palacete, C_praca, C_cinema · noite: C_noite | B1, B3, B5, B8–B12 |
| **Cidade pequena**: rua de terra, casas térreas coloniais, igreja ao fundo, venda "SECOS E MOLHADOS", casebre de pau a pique, campinho de futebol | P_geral, P_rua, P_baixo, P_alto, P_casebre, P_venda, P_campo · noite: P_noite | B4, B6, B7, B10, B13 |
| **Fazenda de café**: morros com fileiras de café, terreiro, casa-sede ao longe | F_geral, F_perto | B5, B6, B9 |
| **Venda (interior)**: balcão, prateleiras, sacos de arroz/feijão/farinha/milho, balança, carne-seca pendurada, latas | V_balcao, V_sacos, V_geral | B7 |
| **Fábrica**: galpão de tijolo com telhado em serra e chaminés; interior com fileiras de máquinas | I_ext, I_int | B9 |
| **Consultório e farmácia**: armário de vidros, maca, balcão | K_consult | B11 |
| **Oficina do relojoeiro**: bancada, relógios na parede, a máquina do tempo | O_oficina, O_maquina | B15, B16 |
| Reaproveitados (hoje, 2026) | quarto do EP09, rua do EP08 | B1, B14 |

Carroça e cavalo, galinhas e fumaça das chaminés: desenho 2D no compositor (de perfil).

## Planos (≈ 175)
Tempos aproximados (s). Cada linha é um plano; "insert" = gráfico 2D próprio.

### B1 — Gancho (0–34,2 s)
| Plano | Tempo | Fala | Imagem |
|---|---|---|---|
| A01 | 0,0–3,9 | "E se você voltasse 100 anos no passado no Brasil?" | Rua de hoje (EP08): o Dudu anda olhando o celular; a câmera se aproxima |
| A02 | 3,9–6,0 | "Imagine acordar amanhã…" | Quarto de hoje (EP09): o Dudu dorme; o celular vibra |
| A03 | 6,0–8,0 | "…voltou exatamente 100 anos no tempo" | Insert: calendário girando de 2026 até 1926 num túnel de tempo |
| A04 | 8,0–9,5 | "Mas não é qualquer viagem…" | Insert: o túnel acelera, o Dudu (silhueta) cai girando |
| A05 | 9,6–13,1 | "Você acordou no Brasil de 1926." | C_alto: a capital de 1926 de cima, bonde passando; carimbo "1926" |
| A06a | 13,4–15,9 | "Não existe internet," | Insert: ícone de rede sem fio → riscado |
| A06b | 15,9–17,6 | "não existe celular," | C_calcada (close): o Dudu ergue o celular, tela "sem sinal" |
| A06c | 17,6–19,4 | "não existe televisão na sua casa" | Insert: televisão → riscada |
| A06d | 19,4–21,5 | "…aplicativos para pedir comida" | Insert: celular com sacola e moto de entrega → riscado |
| A07a | 21,6–24,6 | "E o pior: você não tem dinheiro," | C_calcada: o Dudu procura nos bolsos; moedas riscadas |
| A07b | 24,6–26,0 | "não conhece ninguém" | C_geral: senhores e senhoras de 1926 passam sem olhar para ele |
| A07c | 26,0–28,9 | "…sobreviver nesse mundo completamente diferente" | C_alto: afasta e sobe, o Dudu pequeno no meio da rua |
| A08a | 29,3–30,1 | "Mas calma…" | Close do Dudu respirando fundo |
| A08b | 30,2–34,2 | "…pode ser muito mais surpreendente do que imagina" | C_bonde: o bonde chega tocando a sineta; o Dudu sorri, curioso |

### B2 — O despertar (34,4–55,7 s)
| B01 | 34,4–37,6 | "Você abre os olhos esperando encontrar seu quarto de sempre." | Q_cama: deitado de perfil (braços por cima do colchão), abre os olhos |
| B02 | 37,8–39,3 | "Mas alguma coisa está errada." | Q_cama: senta na cama, desconfiado (expressão "curioso") |
| B03a | 39,4–41,0 | "O colchão é diferente," | Q_cama (close): a mão aperta o colchão de palha (por cima dele); palha estala |
| B03b | 41,0–42,6 | "o quarto é simples" | Q_geral: parede caiada, baú, bacia e jarro |
| B03c | 42,6–44,6 | "e a luz entra pela janela sem cortinas modernas." | Q_janela: janela de madeira aberta, feixe de sol com poeira |
| B04 | 44,9–47,4 | "Você olha para a parede procurando seu celular." | Q_parede: sentado de perfil, olha a parede (sem tomada); contorno pontilhado do celular |
| B05 | 47,6–48,8 | "Mas ele não está lá." | Q_parede (close): no criado, só uma lamparina |
| B06 | 48,9–50,9 | "Na verdade, não existe celular." | Close de frente (cintura para cima): preocupado |
| B07a | 51,1–53,4 | "Você se levanta…" | Q_geral: levanta e anda de perfil até a parede |
| B07b | 53,4–55,7 | "…em uma casa brasileira de 1926." | Insert/close: a folhinha na parede com "1926" |

### B3 — A rua (55,7–77,0 s)
| C01 | 55,7–58,0 | "Ao sair na rua," | C_porta: o Dudu sai pela porta do casarão para a calçada |
| C02 | 58,0–60,2 | "…chama sua atenção é o silêncio." | C_geral: rua calma; o som de ambiente quase some; ele olha em volta |
| C03a | 60,4–62,6 | "Não existem carros passando a todo instante," | Insert: lembrança da rua de hoje com trânsito → riscada |
| C03b | 62,6–64,8 | "motos fazendo barulho" | Insert: moto → riscada |
| C03c | 64,8–67,0 | "ou pessoas olhando para telas enquanto caminham." | C_calcada: em 1926 as pessoas andam de cabeça erguida e se cumprimentam |
| C04a | 67,3–70,9 | "bondes elétricos circulando pelos trilhos," | C_bonde: o bonde passa na frente da câmera, faísca na alavanca |
| C04b | 70,9–73,4 | "carroças puxadas por animais" | C_geral: carroça puxada por cavalo atravessa |
| C04c | 73,4–76,9 | "e automóveis que ainda são novidade…" | C_geral: o automóvel antigo passa; senhores viram a cabeça |

### B4 — A cidade pequena (77,3–95,5 s)
| D01 | 77,3–80,6 | "Nas cidades menores, a paisagem é ainda mais diferente." | P_geral: rua de terra, casas térreas, igreja ao fundo; a câmera desce |
| D02 | 80,8–83,4 | "Ruas de terra, animais," | P_baixo: galinhas ciscando, carroça levantando poeira |
| D03 | 83,4–85,6 | "casas simples" | P_casebre: casa de pau a pique; a lavradora varre a porta |
| D04 | 85,6–89,7 | "…tarefas do dia a dia sem a tecnologia…" | P_rua: o lavrador passa de perfil carregando um balde d'água |
| D05 | 90,0–93,9 | "E você percebe uma coisa: você não está apenas em outro século." | P_rua: o Dudu para no meio da rua; aproximação lenta |
| D06 | 94,1–95,5 | "Você está em outro mundo." | P_alto: a câmera sobe; o Dudu pequeno na cidade |

### B5 — A capital, as roupas e a desigualdade (95,7–142,5 s)
| E01 | 95,7–97,7 | "Você começa a caminhar pela cidade." | C_calcada: anda de perfil pela calçada de pedra portuguesa |
| E02 | 97,8–101,4 | "Se estiver em uma grande capital, como São Paulo ou Rio de Janeiro," | Insert: mapa do Brasil, alfinetes em São Paulo e no Rio |
| E03a | 101,4–104,4 | "encontrará construções antigas, bondes," | C_alto: panorâmica nos casarões; bonde ao fundo |
| E03b | 104,4–106,2 | "lojas, cafés" | C_cafe: senhores sentados (de perfil) no café, xícaras |
| E03c | 106,2–108,4 | "e pessoas vestidas de maneira muito diferente." | C_calcada: o Dudu olha a própria camiseta, depois os outros |
| E04 | 108,7–114,4 | "Os homens costumam usar chapéus, paletós e roupas sociais…" | C_calcada: senhor de palheta passa e tira o chapéu; close no paletó |
| E05 | 114,7–121,3 | "As mulheres… vestidos, saias e chapéus." | C_calcada: senhora e moça de cloche passam conversando |
| E06 | 121,5–123,4 | "Mas existe uma diferença ainda maior." | Close do Dudu ficando sério |
| E07 | 123,6–125,3 | "A vida era muito mais desigual." | Insert: tela dividida palacete × casebre |
| E08a | 125,5–129,0 | "Enquanto algumas famílias viviam em casas luxuosas," | C_palacete: casal rico no portão, automóvel |
| E08b | 129,0–132,4 | "outras enfrentavam condições extremamente difíceis, com moradias precárias" | P_casebre: casebre de pau a pique, lavradora na porta |
| E08c | 132,4–135,3 | "e pouco acesso a serviços básicos." | Insert: torneira seca, balde, lampião (sem água encanada nem luz) |
| E09 | 135,4–138,8 | "E não pense que todo mundo vivia como nos filmes antigos." | Insert: fotograma de filme antigo (baile elegante) que se rasga |
| E10 | 139,2–142,5 | "A realidade da maioria dos brasileiros era muito mais dura." | F_perto: lavrador com enxada sob o sol, suor |

### B6 — O Brasil rural (142,7–158,5 s)
| F01 | 142,7–145,5 | "O Brasil ainda era predominantemente rural." | Insert: mapa do Brasil coberto de campos; poucas cidades (sem números) |
| F02a | 145,9–149,0 | "Grande parte da população trabalhava na agricultura," | F_geral: morros de café, lavradores colhendo |
| F02b | 149,0–151,7 | "…ligadas à produção de café." | Insert: galho com cerejas de café, sacas empilhadas |
| F03a | 152,0–155,3 | "E se você tivesse nascido em uma família pobre do campo," | P_casebre: família na porta do casebre |
| F03b | 155,3–158,5 | "…uma vida de trabalho pesado desde muito cedo." | F_perto: o sol atravessa o céu depressa; o lavrador continua |

### B7 — Comida (158,8–220,4 s)
| G01 | 158,8–162,0 | "…seu estômago começa a reclamar." | P_rua: o Dudu anda cansado, mão na barriga, "ronco" desenhado |
| G02 | 162,2–164,2 | "Você procura algum lugar para comer." | P_rua: olha para um lado e para o outro |
| G03 | 164,4–165,7 | "E encontra uma venda." | P_venda: a fachada "SECOS E MOLHADOS" |
| G04 | 166,1–170,7 | "Nada de aplicativo, entrega em poucos minutos ou pagamento por aproximação." | Insert: 3 ícones riscados no tempo de cada palavra |
| G05 | 170,9–175,1 | "Você precisa entrar, conversar com o comerciante…" | V_balcao: entra de perfil; Seu Bento cumprimenta atrás do balcão |
| G06 | 175,2–182,1 | "O arroz, o feijão, a farinha, o milho…" | V_sacos: sacos abertos; cada um acende na sua palavra |
| G07 | 182,4–189,7 | "…carne, ovos, legumes e frutas." | Insert: ícones de comida entrando um a um |
| G08 | 189,9–191,4 | "Mas existe um detalhe importante." | V_balcao: Seu Bento levanta o dedo |
| G09 | 191,9–194,4 | "A conservação dos alimentos era muito mais difícil." | V_geral: carne-seca pendurada, barril de sal |
| G10 | 194,7–199,8 | "Geladeiras domésticas ainda não faziam parte…" | Insert: geladeira → riscada |
| G11 | 199,9–206,9 | "consumidos rapidamente, preparados na hora ou conservados por métodos tradicionais." | Insert: relógio correndo, fogão a lenha, sal e banha |
| G12 | 207,0–209,0 | "E se você quisesse uma bebida gelada?" | V_balcao: o Dudu suando se abana; balão com copo gelado |
| G13 | 209,3–209,9 | "Boa sorte!" | Close: Seu Bento ri |
| G14 | 210,3–214,4 | "…abrir a geladeira e pegar uma lata de refrigerante." | Insert: porta da geladeira abre no vazio; lata genérica riscada |
| G15 | 214,7–220,4 | "…facilidades mais simples da sua cozinha atual." | Insert: micro-ondas, liquidificador, torneira se apagando; o Dudu triste |

### B8 — Comunicação e notícias (220,9–282,1 s)
| H01 | 220,9–222,8 | "Agora você precisa encontrar alguém." | C_geral: o Dudu na rua olhando em volta |
| H02 | 222,9–225,4 | "Mas como vai fazer isso sem WhatsApp?" | Close: o celular com um balão de conversa genérico e "sem conexão" |
| H03a | 225,8–229,6 | "…se comunicavam principalmente pessoalmente," | C_calcada: dois senhores conversam e gesticulam |
| H03b | 229,6–231,6 | "por cartas" | Insert: envelope com selo |
| H03c | 231,6–235,0 | "e por telefone, quando tinham acesso a esse serviço." | Insert: telefone de parede de manivela |
| H04 | 235,3–240,0 | "O telefone… longe de ser algo disponível para todo mundo." | Insert: cidade à noite com poucas casas com telefone |
| H05 | 240,3–243,7 | "…outra cidade, uma carta poderia ser a solução." | Insert: mapa com duas cidades e o envelope viajando |
| H06 | 243,7–246,4 | "E não era só mandar uma mensagem." | Insert: "enviar" do celular × envelope |
| H07a | 246,5–248,0 | "Era escrever," | Close: a pena escrevendo |
| H07b | 248,0–249,0 | "entregar aos serviços postais" | Insert: a carta entrando na caixa de correio |
| H07c | 249,0–250,0 | "e esperar." | Insert: folhinha virando |
| H08 | 250,5–255,2 | "…sua namorada dizendo: 'Amor, estou chegando.'" | Insert: a carta escrita à mão "Amor, estou chegando." |
| H09 | 255,3–258,1 | "E a resposta só aparecer vários dias depois." | Insert: dias passando; a Lia lê a carta na porta de casa e sorri |
| H10 | 258,4–265,4 | "Sem visualização, sem áudio de três minutos… 'Você está online e não me responde por quê?'" | Insert: celular com os tiques, o áudio de 3:00 e o balão da pergunta |
| H11 | 265,6–268,0 | "Mas existe algo ainda mais curioso." | Close do Dudu, curioso |
| H12 | 268,1–270,3 | "As notícias não chegavam em tempo real." | Insert: selo "AO VIVO" riscado |
| H13 | 270,5–275,6 | "…sem saber o que estava acontecendo em outra região do país." | Insert: mapa com regiões apagadas e "?" |
| H14a | 276,0–279,3 | "Os jornais impressos" | C_calcada: o jornaleiro com a pilha de jornais (cabeçalho "MODO CURIOSO") |
| H14b | 279,3–282,1 | "e o rádio… meios de informação." | Insert: rádio de madeira com ondas saindo |

### B9 — Trabalho (282,3–338,5 s)
| I01 | 282,3–284,7 | "Agora chegou a hora de conseguir dinheiro." | C_calcada: o Dudu vira os bolsos vazios |
| I02 | 284,9–286,6 | "Você procura um emprego." | I_ext: o portão da fábrica com a placa "PRECISA-SE" |
| I03 | 287,0–293,0 | "…currículo pela internet, videochamada, carteira de trabalho digital." | Insert: 3 ícones riscados |
| I04 | 293,2–295,7 | "A realidade era completamente diferente." | I_ext: chaminés soltando fumaça, operários entrando |
| I05a–e | 296,0–305,7 | "…agricultura… lavouras, fábricas, oficinas e comércios… milhões de pessoas." | Montagem rápida: F_geral, F_perto, I_int, oficina (O_oficina), P_venda; bonequinhos se multiplicando |
| I06 | 305,9–310,6 | "…a industrialização estava avançando, especialmente em São Paulo." | Insert: mapa com São Paulo e chaminés crescendo |
| I07 | 310,8–313,8 | "Mas as condições de trabalho podiam ser muito difíceis." | I_int: o operário exausto na máquina |
| I08 | 314,1–320,1 | "Jornadas longas, pouca proteção e direitos… muito diferentes…" | Insert: relógio de ponto girando, faísca, balança desequilibrada |
| I09 | 320,4–321,5 | "E tem outro detalhe." | Close do Dudu erguendo a sobrancelha |
| I10 | 321,7–325,8 | "A Consolidação das Leis do Trabalho, a famosa CLT, ainda não existia." | Insert: documento "CLT" só em contorno pontilhado |
| I11 | 326,1–329,4 | "Ela só seria criada em 1943." | Insert: linha do tempo 1926 → 1943 com carimbo |
| I12a | 329,7–334,0 | "…se você reclamasse que estava trabalhando demais," | I_int: o Dudu reclama, gesticulando |
| I12b | 334,0–338,5 | "…aquele mundo não era para quem gostava de direitos trabalhistas." | I_ext: o capataz aponta o portão; o Dudu sai de perfil |

### B10 — Lazer (338,9–395,2 s)
| J01 | 338,9–343,2 | "…você finalmente quer descansar." | C_praca: fim de tarde; o Dudu senta num banco (de perfil) |
| J02 | 343,4–347,8 | "Mas não existe Netflix, YouTube, TikTok ou videogame." | Insert: 4 ícones genéricos riscados, um por nome |
| J03 | 348,0–349,9 | "Então, o que as pessoas faziam?" | C_praca: o Dudu olha em volta |
| J04a | 350,2–352,4 | "…frequentavam praças, conversava com amigos," | C_praca: pessoas passeando em volta do coreto, conversando |
| J04b | 352,4–354,6 | "participava de festas, ia a teatros, bailes" | Insert: bandeirinhas, cortina de teatro, casal dançando (silhuetas) |
| J04c | 354,6–356,8 | "e cinemas." | C_cinema: a fachada do cinema acesa |
| J05 | 356,9–360,1 | "O futebol já era uma paixão nacional em crescimento." | P_campo: jogo no campinho de terra, torcida |
| J06 | 360,3–367,0 | "Os cinemas… e os filmes mudos…" | C_cinema: gente entrando; insert: a tela em preto e branco |
| J07 | 367,3–373,8 | "…assistir a uma história sem os diálogos falados…" | Insert: sala escura, cartela de diálogo, pianista; o Dudu de costas na plateia |
| J08 | 374,0–377,1 | "A música era outra parte importante…" | Insert: gramofone com notas; coreto com banda |
| J09 | 377,3–381,1 | "O rádio começava a transformar…" | Insert: ondas do rádio cobrindo a cidade |
| J10 | 381,5–385,6 | "E se você tivesse dinheiro e acesso…" | C_cinema: o senhor de palheta compra o ingresso; moedas |
| J11 | 385,9–390,4 | "Mas, se fosse uma pessoa pobre…" | C_cinema: o operário olha de fora; a porta se fecha |
| J12 | 390,6–395,2 | "…dependia… de onde você morava e de quanto dinheiro tinha." | Insert: capital × cidade pequena, pilha de moedas |

### B11 — Saúde (395,8–452,6 s)
| K01 | 395,8–398,3 | "Agora imagine que você fica doente." | Q_cama: deitado, abatido, compressa na testa |
| K02 | 398,6–405,6 | "Uma simples infecção… problema muito sério." | Insert: bactérias se multiplicando no microscópio; remédio de hoje some |
| K03 | 405,9–412,5 | "A medicina já tinha avançado… mas ainda não contava com muitos dos recursos atuais." | K_consult: o doutor ausculta com o estetoscópio |
| K04 | 412,8–419,1 | "Os antibióticos modernos… ainda não estavam disponíveis…" | K_consult: armário de vidros; insert: cápsula em contorno pontilhado |
| K05 | 419,4–427,9 | "A penicilina só seria descoberta em 1928…" | Insert: placa de Petri com o fungo; linha do tempo 1926 → 1928 → "depois" |
| K06 | 428,3–433,7 | "Vacinas e medidas de saúde pública já existiam, mas o acesso… desigual." | Insert: seringa; mapa com poucos postos |
| K07 | 433,9–442,5 | "…médicos, medicamentos e condições adequadas de higiene." | Insert: três ícones longe, estrada comprida |
| K08 | 442,5–447,3 | "…nem tudo era mais simples antigamente." | Q_janela: o Dudu pensativo na janela |
| K09 | 447,7–450,0 | "Algumas coisas eram até mais tranquilas." | C_praca: tarde calma, pombos |
| K10 | 450,3–452,6 | "Mas outras poderiam colocar sua vida em risco." | Q_cama_noite: escurece; vinheta |

### B12 — Política e sociedade (452,9–512,6 s)
| L01a | 452,9–456,2 | "Enquanto você tenta se adaptar, descobre…" | C_calcada: o jornaleiro grita "Extra!"; o Dudu pega o jornal |
| L01b | 456,2–459,5 | "…governado pelo presidente Artur Bernardes." | Insert: jornal "MODO CURIOSO", manchete "PRESIDENTE ARTUR BERNARDES" (sem retrato) |
| L02 | 459,7–463,1 | "…grande instabilidade política." | Insert: manchetes tremendo, nuvens sobre um palácio genérico |
| L03 | 463,4–469,7 | "…tensões e movimentos de oposição… estado de sítio…" | Insert: manchete "ESTADO DE SÍTIO", mapa rachando |
| L04 | 469,8–472,6 | "A República Velha ainda não tinha chegado ao fim." | Insert: linha do tempo 1889 — 1926 — 1930 |
| L05a | 472,9–478,0 | "O voto… mulheres não tinham direito ao voto nacional," | Insert: urna; a figura de mulher barrada |
| L05b | 478,0–482,8 | "…grande parte da população masculina também ficava excluída…" | Insert: fila de homens, a maioria em cinza |
| L06 | 482,9–487,3 | "…profundas desigualdades sociais e raciais." | Insert: balança desequilibrada |
| L07a | 487,6–491,6 | "A escravidão havia sido abolida em 1888," | Insert: linha do tempo 1888, corrente que se parte |
| L07b | 491,6–498,6 | "…discriminação e enormes barreiras sociais e econômicas." | Insert: caminho com barreiras à frente |
| L08 | 498,9–507,7 | "…roupas antigas, carros diferentes e construções históricas." | C_calcada / C_geral / C_alto: os três no tempo de cada palavra |
| L09 | 507,8–512,6 | "Seria viver em uma sociedade com regras e oportunidades completamente diferentes." | C_alto: entardecer, a câmera sobe |

### B13 — Em casa, à noite (513,0–571,3 s)
| M01 | 513,0–516,0 | "Agora imagine chegar em casa depois de tudo isso." | C_noite: o Dudu volta pela rua dos lampiões |
| M02 | 516,2–517,4 | "Você está cansado." | Q_cama_noite: senta na cama (de perfil), exausto |
| M03 | 517,6–523,3 | "banho quente, vídeo, amigos, pedir comida" | Q_cama_noite: balões de pensamento com os 4 ícones |
| M04 | 523,4–526,0 | "Mas nada disso funciona como você conhece." | Os balões estouram; o Dudu murcha |
| M05 | 526,3–532,5 | "O abastecimento de água, a eletricidade e o saneamento variavam…" | Insert: mapa com os três ícones mudando de região para região |
| M06 | 532,6–538,2 | "Em algumas áreas urbanas… iluminação elétrica…" | C_noite: os lampiões elétricos acesos |
| M07 | 538,4–541,8 | "Em outras, a infraestrutura seria bastante limitada." | P_noite: só a luz de lamparina nas janelas |
| M08 | 542,0–545,0 | "Não existiria ar-condicionado…" | Q_cama_noite: o Dudu se abana; ícone riscado |
| M09 | 545,1–547,8 | "Não existiria GPS…" | Insert: alfinete de mapa riscado |
| M10 | 548,0–550,7 | "Não existiria Google…" | Insert: barra de busca riscada |
| M11 | 550,8–553,9 | "…teria que pedir informação para alguém." | C_geral: o Dudu pergunta; o senhor de feltro aponta o caminho |
| M12 | 554,0–557,0 | "Mas talvez a maior dificuldade fosse outra." | Q_cama_noite: pensativo; a lamparina tremula |
| M13 | 557,2–564,2 | "…a quantidade absurda de informações e estímulos…" | Insert: tempestade de notificações girando, depois calma |
| M14a–d | 564,3–571,3 | "Sem notificações. Sem redes sociais. Sem vídeos curtos. Sem ficar olhando para uma tela…" | 4 cartões rápidos, um por frase; no último a mão vai ao bolso e para |

### B14 — Saudade e felicidade (571,6–610,7 s)
| N01 | 571,6–576,8 | "Depois de passar alguns dias… começa a sentir falta da sua vida." | Q_janela (noite): o Dudu na janela, triste; folhinha virando |
| N02 | 577,1–586,2 | "família, casa, comida, tecnologia… pequenas coisas…" | Insert: retratos de lembrança entrando um por palavra |
| N03 | 586,5–588,5 | "Mas também percebe algo curioso." | Q_janela (dia): ele olha para fora |
| N04 | 588,7–591,8 | "…tinham suas próprias formas de felicidade." | C_praca: a Lia e a moça rindo |
| N05a | 592,4–595,0 | "Conversavam, encontravam amigos," | C_praca: dois senhores se cumprimentam tirando o chapéu |
| N05b | 595,0–597,3 | "construíam famílias" | C_praca: casal passeando |
| N05c | 597,3–599,8 | "e aproveitavam os momentos…" | C_praca: banda no coreto, pessoas paradas ouvindo |
| N06 | 600,0–605,3 | "Não significa que a vida fosse melhor. Nem que fosse pior…" | Insert: balança 1926 × 2026 oscilando até o equilíbrio |
| N07 | 606,1–610,7 | "…o mundo mudou de uma maneira gigantesca em apenas 100 anos." | Insert: a rua de 1926 vira a rua de hoje numa cortina; "100 ANOS" |

### B15 — A máquina do tempo (611,1–635,2 s)
| O01 | 611,1–613,3 | "E agora imagine uma última coisa." | O_oficina: oficina escura, relógios tiquetaqueando |
| O02a | 613,5–616,5 | "Você finalmente encontra uma máquina do tempo" | O_maquina: a máquina acende; o Dudu espantado (SUSTO) |
| O02b | 616,5–619,1 | "…a oportunidade de voltar para 2026." | Insert: mostrador girando até 2026 |
| O03 | 619,4–621,0 | "Mas, antes de entrar, alguém pergunta:" | O_oficina: o relojoeiro sai da sombra |
| O04a | 621,0–624,6 | "'Se você pudesse escolher, gostaria de viver'" | O_oficina (close): o relojoeiro pergunta |
| O04b | 624,6–628,5 | "'em 1926 ou continuar vivendo em 2026?'" | Insert: tela dividida 1926 × 2026 com o Dudu no meio |
| O05 | 629,0–635,2 | "Porque, depois de conhecer aquele Brasil, talvez você nunca mais olhasse…" | O_maquina: o Dudu olha para trás, emocionado, na luz do portal |

### B16 — Chamada final (635,3–648,7 s)
| P01 | 635,3–638,5 | "E agora eu quero saber de você:" | O_maquina: o Dudu vira para a câmera |
| P02 | 638,5–642,3 | "Se pudesse passar uma semana no Brasil de 1926, você teria coragem?" | Insert: cartela "UMA SEMANA EM 1926: VOCÊ TERIA CORAGEM?" |
| P03 | 642,5–648,7 | "Comenta aqui embaixo e segue o Modo Curioso…" | Insert: balão de comentário e SEGUIR; o Dudu acena e entra no portal; cartela "MODO CURIOSO" |

## Áudio (plano)
- Voz sem compressão (padrão expressivo), master sem limitador.
- Trilha procedural de época, suave e abaixo da voz (como no EP10): piano e violão em ritmo de choro lento,
  com variações por bloco (sépia e leve na rua; grave na desigualdade e na saúde; caixinha de relógio na máquina do tempo).
- Efeitos: sineta e trilho do bonde, cascos e carroça, buzina de fom-fom, galinhas, campainha da venda, pena no papel,
  carimbo do correio, tique dos relógios, chiado de rádio, projetor de cinema, apito de fábrica, "risco" nos ícones.
