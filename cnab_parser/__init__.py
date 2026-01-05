# -*- coding: utf-8 -*-
"""
CNAB Parser - Biblioteca para processamento de arquivos CNAB.

Funcionalidades:
- Parser de arquivos de retorno (CNAB 240 e 400)
- Gerador de arquivos de remessa (CNAB 240)
- Validação de dados (CPF, CNPJ, etc)
- Importação de dados via Excel

Exemplo de uso - Parser de retorno:
    >>> from cnab_parser import processar_retorno
    >>> resultado = processar_retorno(conteudo_arquivo)
    >>> print(resultado['resumo'])

Exemplo de uso - Gerador de remessa:
    >>> from cnab_parser import Remessa, Beneficiario, Titulo, Pagador
    >>> from cnab_parser.generators import gerar_cnab240
    >>> remessa = Remessa(beneficiario=..., titulos=[...])
    >>> conteudo = gerar_cnab240(remessa)

Exemplo de uso - Importação Excel:
    >>> from cnab_parser.importers import importar_excel
    >>> remessa, erros = importar_excel('arquivo.xlsx')
"""

__version__ = '2.0.0'
__author__ = 'Fabiano Sabino'

# Models
from cnab_parser.models import (
    Pagador,
    Beneficiario,
    Titulo,
    Remessa,
    Retorno,
)

# Exceptions
from cnab_parser.exceptions import (
    CNABError,
    ParserError,
    LayoutNaoSuportado,
    ArquivoInvalido,
    ValidacaoError,
    GeracaoError,
    ImportacaoError,
)

# Parsers
from cnab_parser.parsers import (
    detectar_layout,
    detectar_banco,
    processar_cnab240,
    processar_cnab400,
)

from cnab_parser.parsers.ocorrencias import NOMES_BANCOS, obter_nome_banco

# Validators
from cnab_parser.validators import (
    validar_cpf,
    validar_cnpj,
    validar_cpf_cnpj,
    formatar_cpf_cnpj,
)


def processar_retorno(conteudo: str, nome_arquivo: str = '') -> dict:
    """
    Processa arquivo de retorno CNAB.
    
    Detecta automaticamente o layout (240 ou 400) e o banco.
    
    Args:
        conteudo: Conteúdo do arquivo como string
        nome_arquivo: Nome do arquivo (opcional)
        
    Returns:
        Dicionário com resultado do processamento
    """
    from cnab_parser.parsers.detector import detectar_arquivo
    from cnab_parser.parsers.cnab240 import processar_cnab240
    from cnab_parser.parsers.cnab400 import processar_cnab400
    
    try:
        info = detectar_arquivo(conteudo)
        
        if not info.get('sucesso'):
            return {
                'sucesso': False,
                'erro': info.get('erro', 'Não foi possível detectar o arquivo')
            }
        
        codigo_banco = info.get('codigo_banco', info.get('banco', ''))
        
        if info['layout'] == '240':
            resultado = processar_cnab240(conteudo, codigo_banco)
        elif info['layout'] == '400':
            resultado = processar_cnab400(conteudo, codigo_banco)
        else:
            return {
                'sucesso': False,
                'erro': f"Layout {info['layout']} não suportado"
            }
        
        # Adicionar info do arquivo
        if resultado.get('sucesso'):
            resultado['arquivo']['nome'] = nome_arquivo
            resultado['arquivo']['banco'] = codigo_banco
            resultado['arquivo']['banco_nome'] = obter_nome_banco(codigo_banco)
            resultado['arquivo']['layout'] = f"CNAB {info['layout']}"
        
        return resultado
        
    except Exception as e:
        return {
            'sucesso': False,
            'erro': str(e)
        }


def processar_arquivo(caminho: str) -> dict:
    """
    Processa arquivo de retorno a partir do caminho.
    
    Tenta diferentes encodings automaticamente.
    
    Args:
        caminho: Caminho do arquivo
        
    Returns:
        Dicionário com resultado
    """
    import os
    
    nome = os.path.basename(caminho)
    
    # Tentar diferentes encodings
    conteudo = None
    for encoding in ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']:
        try:
            with open(caminho, 'r', encoding=encoding) as f:
                conteudo = f.read()
            break
        except:
            continue
    
    if conteudo is None:
        return {
            'sucesso': False,
            'erro': 'Não foi possível ler o arquivo'
        }
    
    return processar_retorno(conteudo, nome)


__all__ = [
    # Version
    '__version__',
    
    # Models
    'Pagador',
    'Beneficiario', 
    'Titulo',
    'Remessa',
    'Retorno',
    
    # Exceptions
    'CNABError',
    'ParserError',
    'ValidacaoError',
    'GeracaoError',
    'ImportacaoError',
    
    # Functions
    'processar_retorno',
    'processar_arquivo',
    'validar_cpf',
    'validar_cnpj',
    'validar_cpf_cnpj',
    
    # Constants
    'NOMES_BANCOS',
]
