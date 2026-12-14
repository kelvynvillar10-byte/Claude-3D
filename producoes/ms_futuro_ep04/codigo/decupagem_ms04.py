"""MS EP4 — decupagem (fonte das tabelas do PLANEJAMENTO.md). Uso: .venv/bin/python decupagem_ms04.py > tabelas.md
Cada plano: (início em s, fala, imagem, câmera/transição); o fim é o início do seguinte (o último vai até FIM)."""
SEQ = [
 ("1. A pergunta", [
  (0.00, "\"Matheus ficou olhando para Rafael,\"", "Manhã no centro, continuação direta do fim do EP3: close do Matheus (\"preocupação\") de 3/4; o Rafael desfocado ao fundo, ainda com o sorriso estranho.", "Push-in lento."),
  (2.26, "\"…sem entender como ele sabia sobre aquela visão.\"", "Por cima do ombro do Matheus: o Rafael sorri. Um reflexo branco da visão do EP3 (o Matheus do futuro na rua vazia) passa pela lupa oval e some.", "Lupa abre e fecha."),
  (5.20, "\"Então perguntou:\"", "Os dois de perfil: o Matheus dá um passo à frente e encara o amigo (olhar antes de mover).", "Plano médio, push-in."),
  (6.60, "\"Como tu sabe quem eu encontrei?\"", "Close do Matheus falando (boca mexendo), sobrancelha erguida.", "Push-in."),
  (8.60, "\"E o que está escondendo de mim?\"", "Por cima do ombro do Rafael: o Matheus abre a mão (do próprio lado); o sorriso do Rafael se desfaz.", "Push-in sobre o ombro."),
  (10.40, "\"Rafael abaixou a cabeça\"", "Close do Rafael: o sorriso some, o olhar desce, a cabeça baixa devagar.", "Tilt curto para baixo."),
  (12.10, "\"…e respirou fundo.\"", "Plano médio do Rafael: os ombros sobem e descem (respiração funda); ele solta o ar.", "Push-in lento."),
 ]),
 ("2. A revelação", [
  (13.70, "\"Depois de alguns segundos, revelou:\"", "Respiro: plano aberto da calçada, os dois parados; figurantes passam ao fundo em tempos desencontrados; um ônibus cruza.", "Pull-out lento."),
  (15.75, "\"Porque eu já passei por tudo isso, Matheus...\"", "Close do Rafael falando, sério (\"preocupação\"), ergue os olhos para o amigo.", "Aproximação de ênfase (×3,6)."),
  (18.70, "\"Matheus ficou completamente confuso.\"", "Close do Matheus (\"curioso\"): recua o rosto, pisca duas vezes.", "Pull-out curto."),
 ]),
 ("3. A lembrança do Rafael", [
  (21.20, "\"Rafael explicou que, alguns anos antes,\"", "Transição de memória: uma onda sai do olho do Rafael e a imagem vira **lembrança em âmbar** (sépia quente, grão e vinheta; sem moldura oval, para não confundir com as visões). Tarde dourada: o Rafael anda de perfil pela calçada. Rótulo pequeno \"ALGUNS ANOS ANTES\".", "Fusão em âmbar, travelling lateral."),
  (24.00, "\"…também tinha encontrado uma pessoa misteriosa\"", "No fim da rua, contra o sol: a **pessoa misteriosa** de capuz, parada; o Rafael para.", "Push-in lento."),
  (25.95, "\"…que conseguia prever o futuro.\"", "Plano médio da figura (rosto sempre no escuro do capuz): a mão se ergue e um anel ciano se abre em volta dela.", "Push-in."),
  (28.00, "\"Essa pessoa havia dado a ele uma missão:\"", "Os dois de perfil: a figura põe a mão no ombro do Rafael (pega certa); ele escuta (\"curioso\").", "Plano médio."),
  (31.15, "\"…encontrar alguém…\"", "Close do Rafael na lembrança: o olhar firme.", "Push-in curto."),
  (32.70, "\"…capaz de enxergar o futuro…\"", "Lupa oval em âmbar: uma multidão; um garoto de costas se acende ciano no meio dela (o Matheus, sem mostrar o rosto).", "Lupa abre."),
  (34.55, "\"…e ajudá-lo a impedir uma grande tragédia.\"", "Dentro da lupa: o centro destruído do EP2 (fogo laranja, em âmbar escuro); o Rafael fecha a mão.", "Pull-out, lupa fecha."),
  (38.35, "\"E esse alguém era Matheus.\"", "Corte casado: o rosto do Rafael na lembrança vira o rosto do Rafael de agora, olhando o amigo; contraplano do Matheus (\"curioso\").", "Corte casado e push-in."),
 ]),
 ("4. O segredo", [
  (40.20, "\"Mas havia um detalhe que Rafael ainda não tinha contado...\"", "Respiro: o Rafael desvia o olhar e coça a nuca (mão do próprio lado); o Matheus espera.", "Arco lento."),
  (43.90, "\"O poder de Matheus não apareceu por acaso.\"", "Insert do pulso do Matheus: o relógio acende ciano e a ponta dos dedos brilha fraco.", "Push-in lento."),
  (47.10, "\"Tudo começou quando ele sofreu…\"", "Lembrança em âmbar, **noite de chuva** na rua do banco: o **Matheus criança** quica uma bola na calçada molhada.", "Fusão em âmbar, push-in."),
  (48.80, "\"…um acidente misterioso…\"", "**Rajada 1:** a bola escapa e rola para a rua; faróis acendem ao fundo.", "Corte seco."),
  (50.00, "\"…ainda criança.\"", "**Rajada 2:** a criança corre atrás da bola e vira para os faróis (susto).", "Corte seco, crash-zoom."),
  (51.45, "\"Naquele dia, uma pessoa desconhecida…\"", "Tudo **congela**: gotas de chuva paradas no ar. A figura de capuz entra na luz dos faróis.", "A câmera para; push-in lento."),
  (53.80, "\"…salvou sua vida…\"", "A figura puxa a criança para a calçada; o carro passa borrado atrás deles.", "Chicote curto."),
  (55.05, "\"…e deixou algo dentro dele:\"", "Close: a mão da figura encosta na testa da criança; uma luz ciano entra.", "Push-in."),
  (57.25, "\"…a capacidade de enxergar…\"", "Super close do olho da criança: a íris acende ciano com o anel.", "Mergulho curto."),
  (58.80, "\"…possibilidades do futuro.\"", "Corte casado: o olho da criança vira o olho do Matheus de hoje; abre para o close dele no centro, de manhã.", "Corte casado e pull-out."),
 ]),
 ("5. \"Foi planejado?\"", [
  (61.30, "\"Matheus ficou assustado e perguntou:\"", "Close do Matheus (susto): olha as próprias mãos.", "Tremida leve."),
  (63.80, "\"Então quer dizer que tudo isso foi planejado?\"", "Por cima do ombro do Rafael: o Matheus fala com as mãos abertas (boca mexendo).", "Push-in sobre o ombro."),
  (66.40, "\"Rafael respondeu:\"", "O Rafael balança a cabeça devagar.", "Plano fixo com push-in curto."),
  (67.95, "\"Não exatamente.\"", "Close do Rafael falando.", "Push-in."),
  (69.70, "\"Mas existe uma coisa que tu ainda não sabe...\"", "O Rafael chega mais perto e baixa a voz; o Matheus inclina a cabeça.", "Aproximação de ênfase (×4,0), respiro."),
 ]),
 ("6. A outra visão", [
  (72.70, "\"Naquele instante,\"", "Insert: o relógio do Matheus acende ciano de repente.", "Crash-zoom."),
  (74.00, "\"…Matheus começou a ter outra visão.\"", "Super close do olho (\"preocupação\"), anel ciano e onda de distorção.", "**Mergulho na pupila.**"),
  (75.95, "\"A cidade estava destruída novamente.\"", "A visão azul na moldura oval: o centro destruído de cima dos telhados, fogo laranja.", "Câmera flutuando."),
  (78.55, "\"Mas dessa vez ele viu…\"", "Na rua destruída: o Matheus (dentro da visão) anda entre os escombros; o asfalto racha e a rachadura brilha ciano por baixo.", "Travelling."),
  (80.05, "\"…o que realmente provocava a tragédia.\"", "A câmera mergulha pela rachadura e atravessa o chão (terra, canos, escuro).", "Mergulho vertical."),
  (82.50, "\"Era uma enorme máquina…\"", "**Revelação da máquina:** de baixo, o núcleo de energia gigante na gaiola, anéis girando.", "Tilt para cima."),
  (83.75, "\"…escondida debaixo da cidade,\"", "Plano geral da câmara: concreto antigo, canos, cabos subindo para o teto.", "Pull-out."),
  (85.50, "\"…que estava causando…\"", "**Rajada 1:** a energia sobe pelos cabos até o teto.", "Corte seco."),
  (86.60, "\"…explosões…\"", "**Rajada 2:** em cima, a cidade: uma explosão.", "Corte seco, tremida."),
  (87.20, "\"…e apagões.\"", "**Rajada 3:** a cidade dos telhados apaga bairro por bairro.", "Corte seco."),
  (88.40, "\"E diante dela estava…\"", "Por cima do ombro de alguém de costas no console, com a máquina à frente.", "Push-in lento."),
  (89.90, "\"…seu próprio eu do futuro!\"", "A figura vira: o **Matheus do futuro**, o rosto iluminado de ciano.", "Crash-zoom."),
  (92.50, "\"Matheus entendeu tudo.\"", "Close do Matheus jovem dentro da visão (susto); a compreensão no rosto.", "Push-in."),
 ]),
 ("7. Controlar tudo", [
  (94.20, "\"Seu eu do futuro havia tentado controlar…\"", "No console: o Matheus do futuro mexe nos controles; as telas mostram dezenas de molduras ovais (futuros).", "Travelling lateral."),
  (96.90, "\"…cada acontecimento,\"", "Insert das telas: ovais com cenas dos EPs 1 e 2 (a senhora, o carro, o banco) piscando.", "Push-in."),
  (98.20, "\"…mudar cada destino…\"", "Ele empurra uma alavanca; uma oval troca de cor.", "Plano fixo, push-in curto."),
  (99.90, "\"…e impedir todos os problemas.\"", "O núcleo pulsa mais forte e os anéis aceleram.", "Push-in."),
  (102.30, "\"Mas, ao tentar controlar tudo, acabou provocando…\"", "**Sobrecarga:** o núcleo fica vermelho, faíscas no console; o velho segura o console com as duas mãos (esforço).", "Tremida crescente."),
  (105.85, "\"…justamente a destruição que queria evitar.\"", "Uma onda de energia sai da máquina, sobe pela cidade e vira o centro destruído do EP2 (a mesma câmera).", "Fusão (respiro)."),
 ]),
 ("8. A escolha e a descida", [
  (108.50, "\"Matheus percebeu que precisava fazer diferente.\"", "Clarão de saída: de volta ao centro, de manhã. O Matheus ofegante olha o relógio.", "Chicote curto."),
  (111.75, "\"Em vez de tentar prever cada detalhe,\"", "Insert: o relógio tenta acender e o anel começa a abrir; o Matheus cobre o relógio com a outra mão e o anel se fecha.", "Push-in."),
  (113.60, "\"…decidiu confiar nas próprias escolhas…\"", "Close do Matheus (decisão); olha para o Rafael e acena com a cabeça.", "Aproximação de ênfase (×4,0)."),
  (115.90, "\"…e agir para desligar a máquina.\"", "Os dois correm de perfil pela calçada. A cidade em perigo: o chão treme, o semáforo e os letreiros apagam, vapor sai do bueiro, um transformador solta faíscas, gente corre.", "Travelling lateral."),
  (117.90, "\"Com a ajuda de Rafael,\"", "Na calçada: o Rafael puxa a alça de uma tampa de serviço (esforço \"> <\"); luz ciano vaza pelas frestas.", "Push-in."),
  (119.65, "\"…encontrou a entrada secreta…\"", "A tampa abre: a escada em caracol desce para a luz ciano; os dois descem.", "Tilt para baixo."),
  (121.30, "\"…e conseguiu desligá-la…\"", "**Rajada 1:** no console, o Matheus puxa a alavanca; o Rafael gira a válvula.", "Corte seco."),
  (122.75, "\"…segundos antes…\"", "**Rajada 2:** o núcleo vermelho racha; giroflex e alarme.", "Corte seco, tremida."),
  (123.78, "\"…de uma grande…\"", "**Rajada 3:** as quatro mãos juntas na alavanca.", "Corte seco."),
  (124.40, "\"…explosão.\"", "O núcleo se apaga: clarão, a energia implode para dentro e tudo escurece.", "Clarão e silêncio."),
 ]),
 ("9. A cidade salva", [
  (125.40, "\"A cidade foi salva!\"", "De volta à rua, de manhã: o tremor para, o vapor some, o semáforo e os letreiros voltam a acender; as pessoas comemoram (tempos desencontrados).", "Grua subindo."),
 ]),
 ("10. O poder desaparece", [
  (127.30, "\"Depois de tudo, Matheus percebeu…\"", "Fim de tarde dourado no centro: os dois saem caminhando de perfil, sujos de poeira, cansados.", "Travelling lateral."),
  (129.35, "\"…que seus olhos já não brilhavam mais.\"", "Close do reflexo do Matheus numa vitrine: o último brilho ciano sai do olho e se apaga.", "Push-in lento."),
  (131.80, "\"Ele tentou tocar em Rafael para ver seu futuro...\"", "De perfil: o Matheus põe a mão no ombro do Rafael; o anel tenta abrir e se desfaz no ar.", "Plano médio."),
  (134.90, "\"Mas não conseguiu enxergar absolutamente nada.\"", "Close do Matheus (\"curioso\"): espera, pisca; nada acontece.", "Push-in lento."),
  (138.30, "\"Seu poder havia desaparecido.\"", "Insert: o brilho escorre do relógio, que vira um relógio de ponteiros comum, marcando os segundos; partículas ciano sobem para o céu do pôr do sol.", "Tilt para cima (respiro)."),
 ]),
 ("11. O final", [
  (142.20, "\"E, pela primeira vez, Matheus estava tranquilo…\"", "Close do Matheus com um sorriso tranquilo, luz dourada de contorno.", "Push-in lento."),
  (144.90, "\"…sem saber o que aconteceria no dia seguinte.\"", "Os dois caminham de perfil entre os passantes do fim de tarde.", "Travelling lateral."),
  (147.60, "\"Porque finalmente entendeu que o futuro…\"", "Por cima do ombro do Rafael: o Matheus fala com o amigo (boca mexendo).", "Push-in sobre o ombro."),
  (150.00, "\"…não existe para ser controlado...\"", "**Close do Matheus dizendo a frase** (boca mexendo), sorriso leve; o Rafael sorri de volta.", "Aproximação de emoção (×3,6)."),
  (152.45, "\"Ele existe para ser construído através das nossas escolhas.\"", "Os dois de perfil diante do pôr do sol: **o Matheus continua dizendo a frase** ao amigo (boca mexendo). No fim dela, os dois voltam a caminhar e a câmera sobe por cima dos telhados; a cidade acende as luzes do anoitecer.", "Plano médio e grua subindo."),
  (156.40, "\"FIM DA MINISSÉRIE.\"", "Cartão \"FIM DA MINISSÉRIE\" e \"MODO CURIOSO\" sobre a cidade ao anoitecer.", "Escurecer."),
 ]),
]
FIM = 160.50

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
print(f"\n<!-- planos {len(planos)}, mediana {statistics.median(d):.2f}, curtos<1.2 {sum(x<1.2 for x in d)}, >3 {sum(x>3 for x in d)} -->")
