# Minissérie "E se Matheus pudesse ver o futuro de qualquer pessoa?", EP4 (final)

Planejamento aprovado pelo diretor em 14/12/2026 ("Pode seguir"), com as 9 decisões propostas, inclusive o final **A**: termina na fala "onde o futuro não foi feito para ser controlado", com o cartão "FIM DA MINISSÉRIE".

## Vídeo (v1)
- `export/MC_ms_futuro_ep04_v1.mp4`: __DUR__ s, 1080×1920, 30 qps, __NQ__ quadros, h264 + aac.
- O arquivo tem ~__MB__ MB e fica fora do git. Está versionado em partes de 16 s em `export/partes/` (corte sem recodificar; cada parte abaixo de 100 MB).
- Folha de contato: `saida/folha_contato_1qps.jpg`. Mapa fala → imagem: `saida/mapa_fala_imagem.json`. Planos: `saida/planos.json`.
- Planejamento plano a plano: `planejamento/PLANEJAMENTO.md` (74 planos).
- O roteiro foi seguido sem cortes nem alterações (`narracao_texto.txt`).

## Continuidade e encerramento
- O mesmo Matheus dos EPs 1 a 3 e o mesmo Rafael. O QA `rafael_mesmo_visual` confere a especificação em 673 quadros amostrados.
- O Matheus do futuro é o do EP3 e só existe dentro da visão. Ele nunca arregala o olho e o relógio rachado dele nunca acende (QA em 182 quadros).
- O Matheus criança (o mesmo topete, rosto e camiseta vinho, em pequeno) e a pessoa misteriosa de capuz aparecem só nas lembranças em âmbar, sem moldura. O rosto da figura nunca aparece.
- **Sem gancho para um quinto episódio:** depois que o poder some (P68), o relógio do Matheus nunca mais acende. A pessoa misteriosa e o Matheus do futuro não voltam. O QA `sem_gancho` confere do P53 ao fim (1.278 atores amostrados, 0 ocorrências).

## Cenários
- Reaproveitados: o centro de manhã (`CEN_*`), a rua do banco à noite (`BAN_*`), o centro destruído (`DES_*`) e a calçada das lembranças (`TAR_*`).
- Novos (`cenografia/componentes/maquina_ms04.py`, placas em `codigo/placas_ms04.py`):
  - a câmara da máquina (`MAQ_*`): núcleo de 9 m na gaiola, anéis, cabos, console e escada em caracol;
  - a tampa de serviço na calçada (`CEN_tampa`).
- Os estados da máquina (ligada, sobrecarga, desligada) mudam só pelos pesos de luz, com a mesma placa.

## Padrão
- Ligado por padrão (tudo aprovado):
  - elenco v2.1 com atuação natural;
  - rosto v24 com olho chamativo;
  - acabamento HD;
  - lente cinematográfica;
  - mãos naturais (`MN.vivo` em toda pose).
- Regras aplicadas:
  - a vista de quem anda segue o passo;
  - braço de gesto por forma anatômica, com `ik_estavel`;
  - segurar outro personagem com `_ponto_de` + `_segura` + `_media`;
  - olho branco só nos sustos aprovados (P23, P29, P46).

## Ajustes de encenação em relação ao planejamento
- P11: o Rafael é visto de 3/4 por trás, andando na calçada do meio (`TAR_medio`). Na calçada mais perto, o pan travava na borda e os dois ficavam fora do quadro.
- P12: o encontro foi para mais perto da câmera, pelo mesmo motivo.
- A pessoa misteriosa em silhueta fica em 3/4: de perfil, a silhueta lisa lia como um poste.
- P19: o Rafael olha para baixo e para o lado, com os dedos inquietos, em vez de coçar a nuca. O braço erguido cobria o rosto dos dois lados.
- P46: o Matheus criança aparece atrás do console (`MAQ_ots`), e não na escada. A câmera da escada olha para cima e o plano ficava vazio.
- P49 e P59: vistos de lado (`MAQ_lado`). No `MAQ_console`, a alavanca ficava fora da placa.
- P50: o núcleo pulsando é visto de cima (`MAQ_geral`). No close, ele estourava em branco dentro da visão.
- P53: o Matheus olha o relógio com o punho solto e o mostrador para a câmera. Com a mão aberta virada para a frente, o gesto lia como um aceno.

## Correções antes do render
Achadas nos quadros de teste em resolução cheia e no pré-QA:
- Luz:
  - o núcleo estourava em branco: os pesos de luz da máquina foram baixados (ligada 0,8, sobrecarga 1,15);
  - a lembrança noturna (`BAN_perfil`) parecia de dia: exposição −0,5;
  - as telas do console saíam brancas: ganharam um desenho próprio por cima.
- Mãos:
  - P57: as mãos do Rafael não alcançavam a alça da tampa; ele chegou mais perto e se inclina;
  - P61: as mãos saíam do quadro (alavanca mais curta no insert).
- Objetos tapando personagem:
  - P59: o volante da válvula cobria o Rafael (ficou menor e mais baixo);
  - P02: a lupa tapava o rosto do Rafael.
- Personagem fora do quadro: P24 (a figura entra na luz dos faróis), P56, P57, P64, P70 e P71 (o Rafael colado na câmera cobria o quadro).
- Tremor:
  - P03: o passo curto ficou mais longo e mais lento;
  - P08: um figurante mudou de ritmo;
  - P51: a respiração do Matheus do futuro ficou mais lenta;
  - P53: o gesto do relógio virou uma curva só, sem trocar de pose no meio.
- `mao_no_apoio`: o Matheus descendo pelo alçapão (P58) fica dentro do buraco, recortado pela abertura. O QA não conta quem desce por uma abertura.
- **Pré-QA final: 12/12** (`_cache/preqa.log`).

## Áudio
- Narração do diretor (MiniMax Audio, voz dele) tratada em `narracao/edicoes/ms_futuro_ep04_narracao/`: 157,97 s, preset expressivo e emoção dirigida.
  - As 2 exclamações foram levadas a +1,6 e +1,9 dB.
  - "FIM DA MINISSÉRIE." ficou no nível falado, porque é um título.
- Master: −15,5 LUFS, pico −1,0 dBTP, LRA 3,0 LU, **sem limitador**. A voz não tem compressão.
- Expressividade no master: pior mudança +0,4 dB (tolerância ±1 dB).
- Trilha procedural (`codigo/audio_ms04.py`):
  - pulso de suspense;
  - caixinha de música nas lembranças;
  - tom suspenso no congelamento;
  - zumbido da máquina subindo com a sobrecarga;
  - percussão de 96 a 158 BPM no desligamento;
  - **meio segundo de silêncio** na "explosão" evitada (124,52–125,02 s);
  - tema quente em Dó maior com o acorde final.
- 132 efeitos sonoros: chuva, alarme, apagão, alavanca, válvula, tampa, passos no metal, vapor, implosão e o brilho do poder saindo.
- A voz fica acima da trilha no mínimo 14,0 dB, com mediana de 29,0 dB.
- **Áudio não ouvido por mim** (só medido).

## QA (`codigo/qa_ms04.py`)
__QA__

## Limitações
- **Duração __DUR__ s**, acima dos 120 s da diretriz: a narração tem 158 s e nada do roteiro foi cortado.
- O elenco novo (Matheus criança e a pessoa misteriosa) segue como PROPOSTA em `personagens/elenco_v2/elenco_ms_futuro.py`.
- O Whisper escreve "Mateus" e "ajudá -lo"/"desligá -la". Isso está só na transcrição; o áudio não foi mexido.
