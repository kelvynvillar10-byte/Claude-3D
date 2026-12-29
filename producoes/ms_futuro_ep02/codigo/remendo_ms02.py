"""Encaixa trechos re-renderizados no vídeo sem áudio, quadro a quadro, sem refazer o episódio inteiro.
Uso: remendo_ms02.py VIDEO_BASE SAIDA trecho.mp4:QUADRO_INICIAL [...]
Lê os dois vídeos em RGB, troca os quadros dos trechos e codifica uma vez com os mesmos parâmetros do render (libx264 crf 15, animation)."""
import subprocess, sys
import numpy as np

W, H, FPS = 1080, 1920, 30
TAM = W * H * 3


def ler(path):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(TAM)
        if len(b) < TAM:
            break
        yield b
    p.wait()


def main():
    base, saida, *trechos = sys.argv[1:]
    troca = {}
    for t in trechos:
        arq, n0 = t.rsplit(":", 1)
        for i, q in enumerate(ler(arq)):
            troca[int(n0) + i] = q
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-tune", "animation", "-pix_fmt", "yuv420p", saida], stdin=subprocess.PIPE)
    n = trocados = 0
    for q in ler(base):
        if n in troca:
            q = troca[n]; trocados += 1
        ff.stdin.write(q); n += 1
    ff.stdin.close(); ff.wait()
    print(f"ok: {saida} · {n} quadros · {trocados} trocados (esperado {len(troca)})")
    assert trocados == len(troca)


if __name__ == "__main__":
    main()
