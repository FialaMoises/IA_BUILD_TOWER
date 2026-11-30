#!/usr/bin/env python3
"""Verifica as emendas do plano-sequência (usado pelo editor-de-quadros).

Compara o ÚLTIMO quadro de cada capítulo com o PRIMEIRO do seguinte, na ordem
da linha do tempo. Uma emenda boa tem diferença média baixa (mesma imagem);
uma emenda ruim é um corte seco visível quando o usuário para em cima dela.

Uso:
  python ferramentas/emendas.py site/f2k pano1 pano2 pano3 entrada cap4 ponteb cap5 pontec cap6

Saída: diferença média (0-255) por emenda.  < 6 ok · 6-15 atenção · > 15 corte.
Requisitos: pip install pillow numpy
"""
import sys, os
import numpy as np
from PIL import Image

def carregar(p):
    return np.asarray(Image.open(p).convert('L').resize((320, 180)), dtype=np.int16)

raiz, caps = sys.argv[1], sys.argv[2:]
pior = 0
for a, b in zip(caps, caps[1:]):
    fa = sorted(f for f in os.listdir(os.path.join(raiz, a)) if f.endswith('.webp'))
    fb = sorted(f for f in os.listdir(os.path.join(raiz, b)) if f.endswith('.webp'))
    d = float(np.abs(carregar(os.path.join(raiz, a, fa[-1])) - carregar(os.path.join(raiz, b, fb[0]))).mean())
    pior = max(pior, d)
    st = 'ok' if d < 6 else ('ATENÇÃO' if d < 15 else 'CORTE')
    print(f'{a:>10} -> {b:<10} diferença {d:5.1f}  {st}')
sys.exit(1 if pior >= 15 else 0)
