#!/usr/bin/env python3
"""EP14 "a Terra parando de girar" — decupagem (fonte das tabelas do PLANEJAMENTO.md). Uso: .venv/bin/python decupagem_ep14.py > tabelas.md
Cada plano: (início em s, fala, imagem, câmera/transição); o fim é o início do seguinte (o último vai até FIM).
Tempos das palavras: narracao/edicoes/ep14_terra_parada_narracao/voz_palavras.json (números conferidos pela energia da voz).
O corte cai antes da palavra-chave, nunca nela. Convenção do episódio: LESTE = DIREITA DA TELA (voo, objetos, vento, mar, mapa)."""
SEQ = [
 ("1. O sorvete e o freio (gancho)", [
  (0.00, "\"Imagina tu…\"", "Close do Heitor lambendo uma casquinha de sorvete, feliz (\"sorriso\"); sol da manhã no centro.", "Push-in."),
  (0.93, "\"…andando na rua,\"", "Calçada do centro: o Heitor anda de PERFIL para a direita, sorvete na mão (pega própria); figurantes passando em tempos desencontrados.", "Travelling lateral acompanhando."),
  (2.30, "\"…tomando um sorvete…\"", "Insert da casquinha: uma gota escorre pela bola e pinga na calçada.", "Push-in lento."),
  (4.01, "\"e, do nada,\"", "Plano geral do centro, do alto: carros, ônibus, gente; tudo normal (respiro antes do susto).", "Grua lenta."),
  (4.81, "\"…a Terra…\"", "**Rajada 1:** insert: a Terra no espaço girando.", "Corte seco."),
  (5.22, "\"…PARA…\"", "**Rajada 2:** a Terra trava com um solavanco; quadro de impacto (contorno tremido, linhas de parada).", "Crash-zoom + tremida."),
  (5.61, "\"…de girar.\"", "**Rajada 3:** close do Heitor (**susto**): o sorvete parado a um dedo da boca.", "Crash-zoom."),
 ]),
 ("2. Tu nem sente", [
  (6.60, "\"Tu acha que nada ia mudar, né?\"", "Volta à calçada (chicote de rebobinar): o Heitor dá de ombros (\"curioso\") e lambe o sorvete de novo.", "Chicote, plano médio."),
  (8.55, "\"Afinal, tu nem sente ela girando.\"", "Insert: a Terra girando devagar; um Heitor miniatura em pé sobre o Brasil, tranquilo, nem percebe.", "Arco lento em volta do globo."),
 ]),
 ("3. A velocidade do chão", [
  (10.70, "\"Agora mesmo, aqui no Brasil,\"", "O globo se aproxima do Brasil; um alfinete \"VOCÊ ESTÁ AQUI\" crava no mapa.", "Push-in no globo."),
  (12.70, "\"…o chão embaixo do teu pé…\"", "Câmera rente ao chão: o tênis do Heitor (o cano alto com a lupa) pisa a calçada; linhas de movimento sutis no piso.", "Câmera baixa, travelling."),
  (14.25, "\"…está andando a uns mil e quinhentos quilômetros por hora.\"", "Insert do globo: seta curva no Brasil, rótulo \"≈ 1.500 km/h\" e um velocímetro que sobe até lá.", "Push-in no rótulo."),
  (17.60, "\"E tu vai junto com ele.\"", "Calçada: o Heitor anda; a calçada, ele e a rua inteira deslizam juntos para a direita (seta grande no fundo).", "Pull-out lateral."),
 ]),
 ("4. O chão para, tu não", [
  (19.10, "\"Se a Terra freia de uma vez,\"", "Insert: a Terra freia com faíscas e marcas de freio no espaço (cartum).", "Tremida curta."),
  (21.05, "\"…o chão para…\"", "Close dos pés na calçada: o chão para seco; o quadro congela meio segundo (silêncio, pausa de 0,62 s).", "Congela."),
  (22.45, "\"…mas tu não.\"", "O Heitor tomba para a direita, os pés saem do chão; o sorvete fica parado no ar atrás dele.", "Corte seco, câmera fica."),
  (23.60, "\"Tu sai voando pro leste,\"", "Voo (poses X2): o Heitor de PERFIL, deitado no ar para a direita, roupa e cabelo ao vento; a rua passa lá embaixo; rótulo \"LESTE →\".", "Câmera acompanha no ar."),
  (25.18, "\"…mais rápido que o som!\"", "Anéis de choque e cone de vapor em volta dele; rótulo \"> 1.235 km/h\" (som).", "Crash-zoom."),
  (26.75, "\"É como bater de carro a cinquenta por hora…\"", "Insert: um carro de teste genérico com um boneco de teste bate numa barreira; rótulo \"50 km/h\".", "Câmera lenta."),
  (29.80, "\"…só que com quase…\"", "Barra de energia subindo, com o 50 km/h embaixo.", "Push-in."),
  (30.84, "\"…MIL vezes mais força.\"", "Quadro de impacto: \"× 900\" cresce e trinca a tela.", "Crash-zoom + tremida."),
 ]),
 ("5. Tudo voa", [
  (32.85, "\"E não é só tu.\"", "No ar, o Heitor olha para trás (\"aflito\").", "Plano médio no ar."),
  (33.58, "\"Carro,\"", "**Rajada 1:** um carro sai do asfalto e voa para a direita, girando.", "Corte seco."),
  (34.27, "\"…ônibus,\"", "**Rajada 2:** um ônibus voa de lado, para a direita.", "Chicote."),
  (35.10, "\"…árvore,\"", "**Rajada 3:** uma árvore arrancada com raiz e terra.", "Corte seco."),
  (35.60, "\"…tudo que não está bem preso no chão sai disparado.\"", "Plano geral do centro: lixeiras, cadeiras de bar, bicicleta, placas, tudo voando para a direita com poeira; os prédios ficam (presos no chão).", "Pull-out amplo."),
 ]),
 ("6. O vento", [
  (38.90, "\"O ar também não para.\"", "Céu: as nuvens disparam para a direita; uma bandeira estica na horizontal.", "Pan rápido."),
  (40.52, "\"Vira um vento de mil e quinhentos quilômetros por hora.\"", "Rua: toldos arrancados, papéis e folhas na horizontal; rótulo \"1.500 km/h\".", "Câmera baixa, tremida leve."),
  (43.75, "\"Quase QUATRO vezes a rajada mais forte que já mediram no planeta.\"", "Insert: duas barras: \"408 km/h, maior rajada já medida\" e \"1.500 km/h\" crescendo até \"× 3,7\".", "Push-in na barra maior."),
 ]),
 ("7. O mar foge", [
  (48.70, "\"E o mar?\"", "Mapa de desenho nosso: o Atlântico entre o Brasil (esquerda) e a África (direita), mar calmo.", "Push-in."),
  (49.64, "\"Aqui no Brasil, ele faria o contrário do que tu imagina:\"", "Na costa brasileira, uma onda gigante \"esperada\" aparece riscada; ponto de interrogação.", "Push-in na costa."),
  (53.12, "\"…ia fugir da praia,\"", "A água recua da costa, uma faixa de areia aparece, barquinhos encalhados.", "Câmera rente à costa."),
  (54.86, "\"…correndo na direção da África.\"", "A massa de água corre para a direita, seta grande até a costa da África.", "Pull-out acompanhando a seta."),
 ]),
 ("8. Duzentos gramas", [
  (56.90, "\"Ah, e sem o giro, tu ainda ficaria um pouquinho mais pesado.\"", "O Heitor cai sentado na rua bagunçada, despenteado; uma balança de banheiro desliza até ele e ele sobe nela.", "Plano médio, câmera assenta."),
  (61.23, "\"Uns duzentos gramas…\"", "Insert da balança: o visor gira e marca \"+200 g\".", "Crash-zoom no visor."),
  (62.67, "\"…a mais.\"", "Close do Heitor indignado (\"aflito\") olhando para a câmera (gag).", "Corte seco."),
 ]),
 ("9. Os polos", [
  (63.48, "\"Sabe quem ia ficar de boa?\"", "Close do Heitor erguendo a sobrancelha (\"curioso\").", "Push-in."),
  (65.43, "\"Só quem estivesse exatamente em cima do Polo Norte…\"", "Globo: a câmera sobe até o Polo Norte; rótulo \"0 km/h\".", "Tilt para cima no globo."),
  (68.35, "\"…ou do Polo Sul.\"", "O globo gira até o Polo Sul; rótulo \"0 km/h\".", "Chicote."),
  (69.45, "\"Lá, o chão praticamente não se mexe.\"", "Gag do planetinha: no topo do globo, um personagem de gorro sentado de PERFIL numa cadeira de praia no gelo, com uma caneca fumegante, enquanto coisas voam ao redor.", "Arco lento."),
 ]),
 ("10. Um dia de um ano", [
  (72.37, "\"Mas o pior vem depois.\"", "Close do Heitor (\"preocupacao\"); a luz cai e a vinheta fecha.", "Aproximação de ênfase (×3,6)."),
  (74.53, "\"Com a Terra parada, um dia não dura mais vinte e quatro horas…\"", "Insert: relógio de 24 h; os ponteiros giram e travam.", "Push-in."),
  (78.50, "\"…dura um ano inteiro.\"", "Calendário: 365 folhas voam de uma vez; rótulo \"1 DIA = 1 ANO\".", "Pull-out."),
  (80.46, "\"Seis meses de sol direto na cabeça…\"", "Centro ao meio-dia, sol a pino parado: ondas de calor, o Heitor suando, o sorvete derrete na mão.", "Tilt do sol ao Heitor."),
  (83.36, "\"…e seis meses de noite.\"", "O mesmo lugar à noite, estrelas; o Heitor de lanterna, tremendo de frio.", "Fusão rápida, mesma câmera."),
 ]),
 ("11. Calma", [
  (85.28, "\"Calma:\"", "A luz normal volta; o Heitor solta o ar, mão no peito.", "Fusão, plano médio."),
  (86.05, "\"…a Terra está freando de verdade,\"", "Insert: a Terra girando, um freio minúsculo encostado nela (cartum).", "Push-in."),
  (88.15, "\"…mas tão devagar que o dia fica só uns dois milésimos de segundo…\"", "Cronômetro: \"+0,002 s\".", "Crash-zoom no número."),
  (92.08, "\"…mais longo a cada cem anos.\"", "O contador de anos passa de 2026 para 2126; o cronômetro anda um tiquinho; o Heitor ri aliviado (\"sorriso\").", "Pull-out."),
 ]),
 ("12. Comenta e parte 2", [
  (94.30, "\"E aí, onde tu ia querer estar quando a Terra parasse?\"", "Calçada de manhã: o Heitor com um sorvete novo olha para a câmera; atrás, três balões: rua, polo, avião.", "Push-in lento."),
  (97.45, "\"Comenta aí!\"", "O Heitor aponta para a câmera (mão do próprio lado); ícone de comentário.", "Push-in curto."),
  (98.55, "\"E segue aí pra ver, na parte dois,\"", "O Heitor acena e aponta para cima; etiqueta \"PARTE 2\".", "Pull-out."),
  (101.10, "\"…o que acontece com os oceanos.\"", "Plano de respiro: a Terra escura parada, os oceanos escorrendo em direção aos polos; suspense, segura até o fim.", "Push-in lento; segura 1,5 s."),
 ]),
]
FIM = 104.80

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
if __name__ == "__main__":
    print("\n".join(out))
    print(f"\n<!-- planos {len(planos)}, mediana {statistics.median(d):.2f}, curtos<1.2 {sum(x<1.2 for x in d)}, >3 {sum(x>3 for x in d)}, max {max(d):.2f} -->")
