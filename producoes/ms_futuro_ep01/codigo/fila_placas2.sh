#!/bin/bash
# Fila única do Blender (2ª rodada): só as placas definitivas que os planos usam; CEN_close refeita com a câmera mais afastada.
cd "$(dirname "$0")/../../.."
.venv/bin/python producoes/ms_futuro_ep01/codigo/placas_ms01.py --so='CEN_close,CEN_ots,CEN_ponto,TAR_geral,TAR_calcada,TAR_cruza,TAR_ots,CRE_calcada,CRE_ots,BAN_geral,BAN_fachada,BAN_porta,BAN_vidro,BAN_rua,BAN_interior,BAN_chao,AVE_geral,AVE_rua,CARRO_*,C2_sofa,C3_lado'
echo FILA_FIM
