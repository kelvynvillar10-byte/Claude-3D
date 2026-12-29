#!/bin/bash
# Fila única do Blender (uma por vez, falta de memória): prévias de todas as placas e depois as definitivas.
cd "$(dirname "$0")/../../.."
.venv/bin/python producoes/ms_futuro_ep01/codigo/placas_ms01.py --previa
.venv/bin/python producoes/ms_futuro_ep01/codigo/placas_ms01.py --so='CEN_*,CARRO_*,TAR_*,CRE_*,BAN_*,AVE_*,C1_geral,C2_sofa,C3_lado,C4_ombro'
echo FILA_FIM
