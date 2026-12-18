#!/usr/bin/env python3
"""EP13 "sem água" — decupagem (fonte das tabelas do PLANEJAMENTO.md). Uso: .venv/bin/python decupagem_ep13.py > tabelas.md
Cada plano: (início em s, fala, imagem, câmera/transição); o fim é o início do seguinte (o último vai até FIM).
Tempos das palavras: narracao/edicoes/ep13_sem_agua_narracao/voz_palavras.json. O corte cai antes da palavra-chave, nunca nela."""
SEQ = [
 ("1. A torneira seca (gancho)", [
  (0.00, "\"Imagina…\"", "Super close: o olho do protagonista abre na cama; sol da manhã pela persiana (quarto do EP09).", "Push-in."),
  (0.90, "\"…acordar amanhã,\"", "O protagonista, de PERFIL, senta na beira da cama, espreguiça e boceja.", "Pull-out curto."),
  (1.62, "\"…ir até o banheiro,\"", "Banheiro: o protagonista entra de perfil, coçando a cabeça, escova de dentes na mão.", "Travelling acompanhando."),
  (2.85, "\"…abrir a torneira…\"", "Por cima do ombro, no espelho: a mão do protagonista gira o registro da pia (mão do próprio lado).", "Push-in."),
  (3.75, "\"…para escovar os dentes...\"", "Insert da pia: a escova com pasta parada debaixo da bica, esperando.", "Push-in lento (suspense)."),
  (5.00, "\"e não sair…\"", "**Rajada 1:** da bica sai só um sopro de ar; uma gota pendurada treme e não cai.", "Crash-zoom."),
  (5.60, "\"…absolutamente…\"", "**Rajada 2:** a mão gira o registro até o fim; o cano dá um estalo seco.", "Corte seco."),
  (6.38, "\"…nada!\"", "Close do protagonista (**susto**): a escova parada na boca.", "Tremida leve."),
 ]),
 ("2. A notícia", [
  (7.50, "\"No começo, tu pensa que é só uma manutenção…\"", "O protagonista dá de ombros (\"neutro\"), larga a escova no copo e vai à janela do banheiro.", "Plano médio, arco curto."),
  (9.40, "\"…no bairro.\"", "Rua da E6 de manhã: cones laranja e um cavalete na esquina; um vizinho abre a torneira do jardim e nada sai.", "Pan lento."),
  (10.75, "\"Mas aí pega o celular…\"", "Quarto: o protagonista sentado de PERFIL na beira da cama pega o celular (pega certa, polegar na tela) e o ergue ao lado do rosto.", "Push-in."),
  (12.60, "\"…e descobre uma notícia…\"", "Por cima do ombro: a tela mostra uma manchete genérica de app de notícias (\"CRISE DE ABASTECIMENTO\").", "Crash-zoom na manchete."),
  (13.60, "\"…assustadora:\"", "Close do protagonista (\"preocupacao\"); a luz da tela no rosto.", "Push-in lento."),
  (15.05, "\"…o Brasil inteiro está enfrentando…\"", "Mapa 2.5D do Brasil (do EP03): as regiões passam de azul para marrom-seco, uma a uma.", "Pull-out."),
  (17.20, "\"…uma crise de abastecimento.\"", "Insert azul-marinho: a rede de canos sob uma cidade; a água para de correr nos canos, trecho a trecho.", "Travelling ao longo dos canos."),
  (19.00, "\"Não existe água chegando às casas…\"", "Rua da E6 vista do alto: as caixas d'água nos telhados; o nível de uma delas (em corte) no fundo.", "Tilt para baixo."),
  (21.20, "\"…de milhões de pessoas.\"", "Plano geral do centro (da minissérie) de manhã; rótulo \"MILHÕES DE PESSOAS SEM ÁGUA\".", "Pull-out amplo."),
 ]),
 ("3. Dia 1 e dia 3", [
  (22.80, "\"No primeiro dia,\"", "Insert do **contador de dias**: o calendário de parede vira para \"DIA 1\" (fio condutor do episódio).", "Push-in curto."),
  (23.90, "\"…todo mundo fica tranquilo.\"", "Rua: vizinhos conversando na calçada, um de xícara na mão, outro rindo (tempos desencontrados); o protagonista passa de perfil.", "Travelling lateral."),
  (25.45, "\"Afinal, deve voltar logo, né?\"", "O protagonista no portão, de 3/4, dá de ombros com um meio sorriso e olha a caixa d'água.", "Push-in."),
  (27.75, "\"Mas passam…\"", "Contador: a folha voa, DIA 2, DIA 3 (a luz da janela muda de tarde para manhã).", "Corte seco."),
  (28.85, "\"…três dias...\"", "Banheiro: o protagonista de novo diante da pia; abre a torneira devagar, esperançoso (pausa dramática de 0,68 s).", "Push-in lento."),
  (30.45, "\"…e nada!\"", "Insert da bica seca: o sopro de ar levanta um fiapo de poeira; a cabeça do protagonista cai de lado (\"aflito\").", "Crash-zoom."),
 ]),
 ("4. O supermercado", [
  (31.70, "\"Tu vai ao supermercado…\"", "Supermercado (cenário novo): o protagonista entra apressado pela porta automática, de perfil.", "Travelling."),
  (32.85, "\"…comprar algumas garrafas,\"", "Corredor com a placa suspensa \"ÁGUA\": o protagonista anda de costas em direção a ela (passo em profundidade).", "Push-in."),
  (34.40, "\"…mas encontra as prateleiras…\"", "Revelação: as gôndolas vazias, só etiquetas de preço e o plástico rasgado de um fardo.", "Pan pela gôndola."),
  (36.05, "\"…completamente vazias.\"", "Close do protagonista (\"preocupacao\") olhando de cima a baixo das prateleiras.", "Push-in curto."),
  (38.00, "\"Todo mundo teve a mesma ideia.\"", "Plano aberto: carrinhos lotados de garrafas passam pelo corredor (figurantes, velocidades diferentes); o último fardo é levado na frente dele.", "Pan acompanhando."),
 ]),
 ("5. Dia 5: cada gota", [
  (40.00, "\"No quinto dia,\"", "Contador: \"DIA 5\"; o calendário já tem riscos de caneta nos dias anteriores.", "Push-in curto."),
  (41.05, "\"…tomar banho começa a virar um luxo.\"", "Box do chuveiro: o chuveiro seco; no chão, um balde pequeno com um dedo de água e uma caneca; o protagonista (vestido, toalha no ombro) olha o balde. Um brilho dourado passa pela caneca.", "Tilt do chuveiro ao balde."),
  (43.60, "\"As pessoas passam a economizar cada gota.\"", "Macro: uma gota escorre da caneca para uma bacia; a câmera desacelera com ela.", "Câmera lenta, push-in."),
  (46.65, "\"Restaurantes fecham,\"", "**Rajada 1:** centro: a porta de aço de um restaurante desce; placa \"FECHADO\".", "Corte seco, tilt para baixo."),
  (48.00, "\"…escolas suspendem as aulas…\"", "**Rajada 2:** fachada de escola com o portão acorrentado e o cartaz \"AULAS SUSPENSAS\".", "Corte seco, push-in."),
  (49.70, "\"…e até os hospitais…\"", "**Rajada 3:** fachada de hospital (cruz verde), fila na porta.", "Corte seco."),
  (50.75, "\"…começam a enfrentar dificuldades…\"", "Na porta do hospital: um funcionário de jaleco descarrega galões de uma caminhonete; aviso \"ATENDIMENTO REDUZIDO\".", "Push-in lento."),
 ]),
 ("6. A descarga", [
  (54.35, "\"E aquela descarga que tu dava sem pensar duas vezes?\"", "Lembrança rápida (cor mais clara e saturada, borda suave): o protagonista aperta a descarga sem olhar, distraído com o celular; a água desce.", "Fusão curta, push-in."),
  (57.30, "\"Agora tu precisa pensar muito bem…\"", "Hoje: o protagonista diante do vaso, de 3/4, a mão parada sobre o botão, olhos apertados (\"pensativo\"), uma gota de suor.", "Aproximação de ênfase (×3,6)."),
  (59.40, "\"…antes de apertar.\"", "Insert: o dedo encosta no botão e recua; a caixa acoplada em corte mostra quase nada de água. (gag)", "Corte seco."),
 ]),
 ("7. Dia 7: caminhões-pipa e filas", [
  (60.50, "\"Uma semana depois,\"", "Contador: \"DIA 7\".", "Push-in curto."),
  (61.70, "\"…caminhões-pipa começam…\"", "Rua: um caminhão-pipa genérico (tanque branco, faixa azul, \"ÁGUA POTÁVEL\") entra na rua levantando poeira.", "Câmera baixa, travelling."),
  (63.45, "\"…a abastecer os bairros.\"", "O motorista abre o registro; a mangueira enche um balde, a água espirra brilhando.", "Push-in."),
  (65.05, "\"Filas enormes…\"", "Do alto: a fila dobra a esquina, gente com baldes e galões.", "Grua subindo."),
  (66.75, "\"…se formam nas ruas.\"", "O protagonista chega ao fim da fila, de perfil, com dois galões vazios; solta o ar.", "Travelling lateral."),
  (67.95, "\"Pessoas carregam baldes,\"", "**Rajada 1:** mãos segurando baldes (pega certa na alça).", "Corte seco."),
  (69.85, "\"…galões…\"", "**Rajada 2:** um vizinho com o galão no ombro passa pela câmera.", "Chicote curto."),
  (70.55, "\"…e qualquer recipiente que possa guardar água.\"", "**Gag:** na fila, um senhor com uma panela, uma moça com uma banheirinha de bebê, um menino com um vaso de planta vazio.", "Pan ao longo da fila."),
 ]),
 ("8. O dinheiro", [
  (73.40, "\"E o mais assustador é que o dinheiro…\"", "Na fila, o protagonista olha o celular (\"preocupacao\"); o vento passa.", "Push-in."),
  (75.00, "\"…começa a perder importância.\"", "Uma nota de dinheiro genérica (desenho nosso, sem efígie real) rola pela sarjeta seca; as pessoas passam por cima com os baldes, ninguém pega.", "Câmera rente ao chão."),
  (77.20, "\"Porque tu pode ter milhões na conta,\"", "Insert do celular: app de banco genérico com o saldo \"R$ 1.000.000,00\" (ilustrativo).", "Crash-zoom no número."),
  (79.45, "\"…mas, se não tiver água para beber,\"", "O protagonista, de 3/4, vira a garrafa vazia na boca; nada cai (\"aflito\").", "Push-in."),
  (82.05, "\"…esses milhões não vão resolver muita coisa.\"", "Por cima do ombro do motorista: o protagonista mostra o celular; o motorista balança a cabeça e aponta o fim da fila.", "Push-in sobre o ombro."),
 ]),
 ("9. Dia 15: a comida", [
  (84.85, "\"Depois de quinze dias,\"", "Contador: \"DIA 15\"; o papel do calendário já amarelado pela luz quente.", "Push-in curto."),
  (86.55, "\"…a situação fica ainda pior.\"", "Rua mais seca: plantas murchas, poeira no ar, céu alaranjado; o protagonista de costas com o galão vazio.", "Pull-out lento."),
  (88.80, "\"A produção de alimentos começa a ser afetada.\"", "Campo (cenário novo): milharal seco até o horizonte, cerca, um açude quase vazio.", "Tilt para baixo."),
  (91.45, "\"Plantações secam,\"", "Close do chão: a rachadura cresce no barro; uma folha de milho murcha e cai.", "Push-in."),
  (93.05, "\"…animais sofrem…\"", "Ao longe, gado magro em silhueta perto do açude seco (tom sério, nada gráfico).", "Câmera baixa, push-in lento."),
  (93.95, "\"…e os preços dos alimentos disparam.\"", "Supermercado: a etiqueta de preço troca R$ 4,99 → R$ 19,90 → R$ 39,90 (ilustrativo), seta vermelha subindo.", "Crash-zoom."),
  (96.35, "\"A água potável passa a ser tratada…\"", "A última garrafa d'água numa prateleira vazia; uma mão se aproxima com cuidado.", "Push-in lento."),
  (98.45, "\"…como ouro.\"", "A garrafa numa vitrine com cadeado, luz dourada e brilho; a mão a segura como joia.", "Arco lento."),
 ]),
 ("10. Dia 30: o Brasil", [
  (100.20, "\"E depois de um mês,\"", "Contador: \"DIA 30\"; o calendário inteiro riscado.", "Push-in curto."),
  (101.60, "\"…o Brasil que tu conhece já não é mais o mesmo.\"", "Mapa 2.5D do Brasil todo seco, os rios apagados.", "Pull-out."),
  (104.55, "\"Cidades inteiras enfrentam dificuldades.\"", "O centro seco: lojas fechadas, poeira, uma fila na esquina.", "Grua."),
  (107.05, "\"As pessoas precisam mudar completamente seus hábitos.\"", "Casa do protagonista: bacias espalhadas pelo chão, garrafas PET cheias enfileiradas; ele passa com um balde.", "Pull-out."),
  (110.30, "\"Lavar roupa,\"", "**Rajada 1:** o protagonista esfrega a camiseta numa bacia rasa.", "Corte seco."),
  (111.65, "\"…cozinhar,\"", "**Rajada 2:** uma panela com um dedo de água no fogão.", "Corte seco."),
  (112.65, "\"…tomar banho…\"", "**Rajada 3:** a caneca sobre o balde no box.", "Corte seco."),
  (113.75, "\"…e até escovar os dentes…\"", "**Rajada 4:** no espelho, o protagonista escova os dentes com um copinho de água.", "Corte seco."),
  (115.10, "\"…se tornam desafios diários.\"", "O protagonista senta no degrau da porta, de PERFIL, e enxuga a testa (\"exausto\").", "Pull-out."),
 ]),
 ("11. A parte mais assustadora", [
  (117.45, "\"E sabe qual seria a parte mais assustadora?\"", "Close do protagonista olhando para a câmera (\"preocupacao\"); a luz cai e a vinheta fecha.", "Aproximação de ênfase (×3,6)."),
  (120.35, "\"A água não é apenas algo que sai da torneira.\"", "Insert em fundo azul-marinho: a torneira; uma gota sai e fica parada no ar.", "Push-in até a gota."),
  (122.95, "\"Ela está por trás de praticamente tudo…\"", "A câmera atravessa a gota: dentro dela, linhas de cano se espalham como raízes até as bordas do quadro.", "Mergulho."),
  (125.40, "\"…que mantém nossa sociedade funcionando:\"", "Pull-out: os canos acendem e desenham uma cidade inteira por dentro da gota.", "Pull-out."),
  (127.30, "\"…alimentos,\"", "**Rajada 1:** na ponta de um cano, uma espiga de milho acende.", "Corte seco."),
  (128.25, "\"…hospitais,\"", "**Rajada 2:** uma cruz de hospital acende.", "Corte seco."),
  (129.10, "\"…energia…\"", "**Rajada 3:** uma barragem com turbina; um raio sobe pelo fio.", "Corte seco."),
  (129.65, "\"…e indústria.\"", "**Rajada 4:** uma fábrica com engrenagem girando; pull-out mostra os quatro ligados à gota.", "Pull-out."),
  (130.65, "\"Sem água, não é apenas o banho que acaba...\"", "A gota esvazia; os canos apagam de dentro para fora e os quatro ícones se apagam, um por um.", "Push-in lento."),
  (134.25, "\"…é praticamente a vida como conhecemos…\"", "O centro ainda em movimento: figurantes andando, um ônibus passando, o semáforo trocando (tudo em tom seco).", "Travelling lento."),
  (136.75, "\"…que começa a parar.\"", "O semáforo apaga, o ônibus para, os figurantes param; a câmera desacelera até a imagem congelar.", "Pull-out até parar."),
 ]),
 ("12. O recado e a pergunta", [
  (138.85, "\"Então, da próxima vez que tu abrir uma torneira…\"", "Fusão para a luz normal: o protagonista, no banheiro claro, abre a torneira e a água sai (\"sorriso\", alívio).", "Fusão, push-in."),
  (141.15, "\"…e sair água normalmente,\"", "Macro: a água escorrendo pela mão, com brilho.", "Câmera lenta."),
  (142.60, "\"…lembra de uma coisa:\"", "O protagonista olha para a câmera e ergue um dedo (do próprio lado).", "Push-in."),
  (144.05, "\"Talvez tu esteja desperdiçando…\"", "O protagonista escovando com a torneira aberta, a água correndo à toa; ele repara e para.", "Plano médio."),
  (145.85, "\"…justamente um dos recursos mais valiosos…\"", "Ele fecha a torneira; a última gota fica pendurada e brilha como diamante.", "Push-in até a gota."),
  (147.55, "\"…que existem no planeta.\"", "Insert: a Terra no espaço, azul.", "Pull-out."),
  (150.05, "\"Porque dinheiro pode acabar e ser recuperado...\"", "A nota de dinheiro da sarjeta sobe ao vento e volta a uma carteira; um cofrinho enche de moedas.", "Câmera acompanhando a nota."),
  (153.05, "\"Mas sem água, ninguém consegue sobreviver.\"", "Uma gota cai em câmera lenta sobre o barro rachado; a trilha para.", "Push-in lento."),
  (156.45, "\"E aí, tu conseguiria passar 30 dias sem água encanada?\"", "Close do protagonista olhando para a câmera, sobrancelha erguida (\"curioso\"); o contador \"30 DIAS\" aparece ao lado com um ponto de interrogação e fica até o fim.", "Push-in lento; segura 2 s no fim."),
 ]),
]
FIM = 163.00

def br(x, n=2): return f"{x:.{n}f}".replace(".", ",")
planos = [p for _, L in SEQ for p in L]
fins = [p[0] for p in planos[1:]] + [FIM]
out = []; k = 0; resumo = []
for nome, L in SEQ:
    t0 = L[0][0]; t1 = fins[k + len(L) - 1]
    out.append(f"\n### Sequência {nome} ({br(t0)}–{br(t1)} s · {br(t1 - t0, 1)} s)")
    out.append("| # | Tempo | Dur. | Fala | Imagem | Câmera / transição |\n|---|---|---|---|---|---|")
    for (t, fala, img, cam) in L:
        e = fins[k]; k += 1; assert e > t, (k, t, e)
        out.append(f"| {k:02d} | {br(t)}–{br(e)} | {br(e - t, 1)} | {fala} | {img} | {cam} |")
    resumo.append((nome, t0, t1, len(L)))
out.append("\n### Resumo das durações\n| Sequência | Tempo | Duração | Planos |\n|---|---|---|---|")
for nome, a, b, n in resumo:
    out.append(f"| {nome} | {br(a, 1)}–{br(b, 1)} | {br(b - a, 1)} s | {n} |")
out.append(f"| **Total** | | **{br(FIM, 1)} s** | **{len(planos)}** |")
import statistics
d = [e - p[0] for p, e in zip(planos, fins)]
print("\n".join(out))
print(f"\n<!-- planos {len(planos)}, mediana {statistics.median(d):.2f}, curtos<1.2 {sum(x<1.2 for x in d)}, >3 {sum(x>3 for x in d)}, max {max(d):.2f} -->")
