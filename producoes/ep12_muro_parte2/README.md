# EP12: "A cidade dividida por um muro, Parte 2"

**Status:** v1 produzida em 09/12/2026, com o roteiro e a narração do diretor (ElevenLabs). **Aguardando avaliação.**
A continuação da Parte 1 (EP10):
- Dudu descobre o Seu Sebastião na mansão;
- o plano do muro e a fuga;
- a revelação na rua e o muro de mentiras caindo;
- a união dos dois lados e a pergunta final.

## Vídeo
- `export/MC_ep12_muro_parte2_v1.mp4`: 141,2 s, 1080×1920, 30 qps, 4.237 quadros, h264 + aac.
- Ele tem 227 MB e fica fora do git: está versionado em 3 partes em `export/partes/` (corte sem recodificar).
- Folha de contato: `saida/folha_contato_1qps.jpg`. Mapa fala → imagem: `saida/mapa_fala_imagem.json`.

## Padrão
- `ELENCO=v2` e `ATUACAO=natural` (aprovados).
- `LUZ=v22` (PROPOSTA de 05/12/2026): fundo mais escuro e cheio, vinheta, volume e contorno de luz, foco pela profundidade, corpo vivo, câmera em aproximação contínua com crash/chicote.
- Elenco: Dudu e Sebastião (`elenco_ep10.py`) e 12 moradores novos (`personagens/elenco_v2/elenco_ep12.py`), todos PROPOSTA.
- Regras seguidas, todas medidas no pré-QA e no QA:
  - olho branco arregalado só nos sustos (D07, T43);
  - nenhum braço cruzando;
  - mão e braço nunca atravessam um apoio;
  - caminhada e corrida de perfil;
  - sem tremor.

## Áudio
- Narração tratada em `narracao/edicoes/ep12_narracao/` (138,9 s, preset expressivo e emoção dirigida).
- Master: −15,9 LUFS, pico −1,0 dBTP, LRA 6,8 LU, **sem limitador**. A voz não tem compressão.
- Expressividade no master: pior mudança +0,6 dB (frase 27; tolerância ±1 dB).
- Falas com emoção: frase 16 +4,0 dB, frase 19 +5,3 dB, frase 21 +3,1 dB.
- Trilha procedural por trecho:
  - suspense na sala;
  - pulso na fuga;
  - riser na revelação;
  - silêncio;
  - estrondo do muro;
  - Dó maior na união.
- A trilha tem ducking de −12 dB sob a voz; a voz fica acima da trilha no mínimo 12,8 dB, com mediana de 25,4 dB.
- 119 efeitos. **Áudio não ouvido por mim** (só medido).

## QA (`codigo/qa_ep12.py`)
Resultado na 2ª rodada: ver `saida/qa_relatorio.json`. Falhas conhecidas:
- **duração**: 141,2 s, acima dos 120 s da diretriz, porque a narração tem 138,9 s;
- **gancho**: o 1º corte cai em 2,07 s (limite 2,0 s);
- **movimento_personagens**: 70 % dos quadros com ação visível, e o plano com menos ação tem 2 %. Só 29 % dos quadros trocam a pose do corpo: é a pose segurada da atuação natural aprovada. O diretor ainda não decidiu sobre isso.

Na 1ª rodada o `mapa_fala_imagem` falhou por erro de anotação. Na palavra "tijolos" a tela já mostra o W52 (os tijolos caindo), mas o mapa apontava o W51. Corrigi a anotação; a imagem não mudou.

## Limitações
- **Esta v1 NÃO tem**:
  - o rosto v24 (aprovado pelo diretor em 09/12/2026, depois de este render começar);
  - o acabamento HD em prova (`producoes/prova_hd/`);
  - os recursos de montagem da decupagem reversa: rajadas de cortes curtos, legenda no alto, lupa, rótulo ancorado.
- A placa MUR_base não mostra a multidão inteira: a multidão foi desenhada por cima (até 40 moradores mais silhuetas).
- Proposta: refazer o EP12 como **v2** com o rosto v24 e o acabamento HD, depois da avaliação da prova HD.
