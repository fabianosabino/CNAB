# -*- coding: utf-8 -*-
"""Parsers de arquivos CNAB."""

from cnab_parser.parsers.detector import detectar_arquivo, detectar_layout, detectar_banco
from cnab_parser.parsers.cnab400 import processar_cnab400
from cnab_parser.parsers.cnab240 import processar_cnab240
from cnab_parser.parsers.ocorrencias import (
    obter_ocorrencia, 
    obter_motivo_rejeicao, 
    obter_nome_banco,
    NOMES_BANCOS
)

__all__ = [
    'detectar_arquivo',
    'detectar_layout',
    'detectar_banco',
    'processar_cnab400',
    'processar_cnab240',
    'obter_ocorrencia',
    'obter_motivo_rejeicao',
    'obter_nome_banco',
    'NOMES_BANCOS',
]
