#!/bin/bash
# Fila única do Blender (3ª rodada, 09/12/2026): todas as placas que os planos usam, com a pátina de fachada e chão
# (componente "patina": desgaste no material das paredes + decalques) pedida pelo diretor.
cd "$(dirname "$0")/../../.."
.venv/bin/python producoes/ms_futuro_ep01/codigo/placas_ms01.py --so='CEN_calcada,CEN_medio,CEN_geral,CEN_ponto,CEN_close,CEN_rua,CEN_ots,TAR_ots,TAR_geral,TAR_cruza,TAR_calcada,CRE_ots,CRE_calcada,BAN_rua,BAN_interior,BAN_porta,BAN_chao,BAN_vidro,BAN_geral,BAN_fachada,AVE_geral,AVE_rua,C3_lado,C2_sofa,CARRO_*'
echo FILA_FIM
