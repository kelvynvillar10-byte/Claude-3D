"""Teste da expressividade dirigida (03/12/2026): a narração do EP08, aprovada pelo diretor, é "achatada" de propósito
(gritos −6 dB, fala exclamada −3 dB) e passa pelo fluxo com o preset expressivo. Passa se os trechos voltam ao nível mínimo
da referência (QA emocao_dirigida) e se a narração original do EP08 não recebe ganho (já está no padrão).
Uso: NARRACAO_PRESET=narracao/pos/preset_expressivo.json .venv/bin/python narracao/pos/testes/teste_emocao.py"""
import json, os, shutil, sys, tempfile
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
os.environ.setdefault("NARRACAO_PRESET", str(AQUI.parent / "preset_expressivo.json"))
import audio as AU, direcao_edicao as DE, processar as PR   # noqa: E402

REF = AQUI.parent.parent / "edicoes" / "ep08_narracao"
TEXTO = AQUI.parent.parent.parent / "producoes" / "ep08_clone" / "narracao_texto.txt"


def main():
    an = json.loads((REF / "analise.json").read_text()); pal = json.loads((REF / "palavras_original.json").read_text())
    texto = (REF / "texto.txt").read_text(); y = AU.ler(REF / "original" / an["arquivo"]); SR = 48000
    g = np.ones(len(y))
    for t in DE.trechos_emocao(texto, pal):
        a = int((pal[t["i0"]]["ini"] - 0.02) * SR); b = int((pal[t["i1"]]["fim"] + 0.02) * SR)
        g[a:b] = 10 ** ((-6 if t["tipo"] == "grito" else -3) / 20)
    tmp = Path(tempfile.mkdtemp()); plana = tmp / "plana.wav"; AU.gravar_wav((y * g).astype(np.float32), plana)
    try:
        PR.analisar(plana, TEXTO.read_text(), "plana", base=tmp)
        dj = tmp / "plana" / "direcao_edicao.json"; d = json.loads(dj.read_text()); d["revisado"] = True; dj.write_text(json.dumps(d))
        PR.finalizar("plana", base=tmp)
        R = json.loads((tmp / "plana" / "qa.json").read_text())["verificacoes"]
        ok_emo = next(r for r in R if r["verificacao"] == "emocao_dirigida")
        ref_emo = an.get("emocao") or []
        sem_ganho_ref = all(t["db"] == 0 for t in ref_emo) if ref_emo else None
        print(("OK   " if ok_emo["ok"] else "FALHA"), "áudio achatado:", ok_emo["detalhe"])
        print(("OK   " if sem_ganho_ref else "FALHA"), "referência do EP08 sem ganho:", [(t["tipo"], t["nivel_rel_db"], t["db"]) for t in ref_emo])
        todas = [r for r in R if not r["ok"]]
        print(f"QA do áudio achatado: {len(R) - len(todas)}/{len(R)}" + (f" · falhas: {[r['verificacao'] for r in todas]}" if todas else ""))
        return 0 if ok_emo["ok"] and sem_ganho_ref and not todas else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
