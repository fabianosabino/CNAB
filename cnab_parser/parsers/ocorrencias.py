# ============================================================================
# Tabela de Ocorrências CNAB
# ============================================================================
# Códigos de ocorrência por banco para arquivos de retorno
# ============================================================================

# Status normalizados para saída
STATUS_LIQUIDADO = 'liquidado'
STATUS_REJEITADO = 'rejeitado'
STATUS_ENTRADA = 'entrada'
STATUS_BAIXA = 'baixa'
STATUS_ALTERACAO = 'alteracao'
STATUS_OUTROS = 'outros'

# ============================================================================
# CNAB 400 - OCORRÊNCIAS PADRÃO FEBRABAN
# ============================================================================

OCORRENCIAS_400_PADRAO = {
    '02': {'descricao': 'Entrada confirmada', 'status': STATUS_ENTRADA},
    '03': {'descricao': 'Entrada rejeitada', 'status': STATUS_REJEITADO},
    '04': {'descricao': 'Transferência de carteira/entrada', 'status': STATUS_ENTRADA},
    '05': {'descricao': 'Transferência de carteira/baixa', 'status': STATUS_BAIXA},
    '06': {'descricao': 'Liquidação normal', 'status': STATUS_LIQUIDADO},
    '07': {'descricao': 'Liquidação parcial', 'status': STATUS_LIQUIDADO},
    '08': {'descricao': 'Liquidação em cartório', 'status': STATUS_LIQUIDADO},
    '09': {'descricao': 'Baixa simples', 'status': STATUS_BAIXA},
    '10': {'descricao': 'Baixa por ter sido liquidado', 'status': STATUS_BAIXA},
    '11': {'descricao': 'Em ser - arquivo de títulos pendentes', 'status': STATUS_OUTROS},
    '12': {'descricao': 'Abatimento concedido', 'status': STATUS_ALTERACAO},
    '13': {'descricao': 'Abatimento cancelado', 'status': STATUS_ALTERACAO},
    '14': {'descricao': 'Vencimento alterado', 'status': STATUS_ALTERACAO},
    '15': {'descricao': 'Baixa rejeitada', 'status': STATUS_REJEITADO},
    '16': {'descricao': 'Instrução rejeitada', 'status': STATUS_REJEITADO},
    '17': {'descricao': 'Alteração de dados rejeitada', 'status': STATUS_REJEITADO},
    '19': {'descricao': 'Confirmação de recebimento de instrução', 'status': STATUS_ALTERACAO},
    '20': {'descricao': 'Confirmação de recebimento de protesto', 'status': STATUS_OUTROS},
    '21': {'descricao': 'Confirmação de recebimento de sustação', 'status': STATUS_OUTROS},
    '23': {'descricao': 'Entrada de título em cartório', 'status': STATUS_OUTROS},
    '24': {'descricao': 'Entrada rejeitada por CEP irregular', 'status': STATUS_REJEITADO},
    '27': {'descricao': 'Baixa rejeitada - título não existe', 'status': STATUS_REJEITADO},
    '28': {'descricao': 'Débito de tarifas/custas', 'status': STATUS_OUTROS},
    '29': {'descricao': 'Ocorrência do sacado', 'status': STATUS_OUTROS},
    '30': {'descricao': 'Alteração de dados - nova entrada', 'status': STATUS_ALTERACAO},
    '32': {'descricao': 'Instrução de protesto', 'status': STATUS_OUTROS},
    '33': {'descricao': 'Confirmação de pedido de alteração', 'status': STATUS_ALTERACAO},
    '34': {'descricao': 'Retirado de cartório e manutenção', 'status': STATUS_OUTROS},
    '35': {'descricao': 'Desagendamento do débito automático', 'status': STATUS_OUTROS},
}

# ============================================================================
# ITAÚ - CNAB 400
# ============================================================================
OCORRENCIAS_ITAU_400 = {
    '02': {'descricao': 'Entrada confirmada', 'status': STATUS_ENTRADA},
    '03': {'descricao': 'Entrada rejeitada', 'status': STATUS_REJEITADO},
    '04': {'descricao': 'Alteração de dados - nova entrada', 'status': STATUS_ALTERACAO},
    '05': {'descricao': 'Alteração de dados - baixa', 'status': STATUS_BAIXA},
    '06': {'descricao': 'Liquidação normal', 'status': STATUS_LIQUIDADO},
    '07': {'descricao': 'Liquidação parcial', 'status': STATUS_LIQUIDADO},
    '08': {'descricao': 'Baixa por pagamento direto', 'status': STATUS_BAIXA},
    '09': {'descricao': 'Baixa por protesto', 'status': STATUS_BAIXA},
    '10': {'descricao': 'Baixa por ter sido protestado', 'status': STATUS_BAIXA},
    '11': {'descricao': 'Títulos em ser', 'status': STATUS_OUTROS},
    '12': {'descricao': 'Abatimento concedido', 'status': STATUS_ALTERACAO},
    '13': {'descricao': 'Abatimento cancelado', 'status': STATUS_ALTERACAO},
    '14': {'descricao': 'Vencimento alterado', 'status': STATUS_ALTERACAO},
    '15': {'descricao': 'Baixa rejeitada', 'status': STATUS_REJEITADO},
    '16': {'descricao': 'Instrução rejeitada', 'status': STATUS_REJEITADO},
    '17': {'descricao': 'Alteração rejeitada', 'status': STATUS_REJEITADO},
    '18': {'descricao': 'Cobrança contratual - instrução', 'status': STATUS_OUTROS},
    '19': {'descricao': 'Confirmação de instrução de protesto', 'status': STATUS_OUTROS},
    '20': {'descricao': 'Confirmação de sustar protesto', 'status': STATUS_OUTROS},
    '21': {'descricao': 'Aguardando autorização para protesto', 'status': STATUS_OUTROS},
    '22': {'descricao': 'Título enviado a cartório', 'status': STATUS_OUTROS},
    '23': {'descricao': 'Entrada de título em cartório', 'status': STATUS_OUTROS},
    '24': {'descricao': 'Entrada rejeitada - CEP irregular', 'status': STATUS_REJEITADO},
    '25': {'descricao': 'Confirmação de recebimento de protesto', 'status': STATUS_OUTROS},
    '26': {'descricao': 'Protestado', 'status': STATUS_OUTROS},
    '27': {'descricao': 'Baixa rejeitada - título não existe', 'status': STATUS_REJEITADO},
    '28': {'descricao': 'Débito de tarifas', 'status': STATUS_OUTROS},
    '29': {'descricao': 'Ocorrência do pagador', 'status': STATUS_OUTROS},
    '30': {'descricao': 'Alteração de dados', 'status': STATUS_ALTERACAO},
    '32': {'descricao': 'Código IOF inválido', 'status': STATUS_REJEITADO},
    '33': {'descricao': 'Confirmação de pedido de alteração', 'status': STATUS_ALTERACAO},
    '34': {'descricao': 'Retirado de cartório', 'status': STATUS_OUTROS},
    '35': {'descricao': 'Confirmação de recebimento de cancelamento', 'status': STATUS_OUTROS},
    '36': {'descricao': 'Liquidação em cartório', 'status': STATUS_LIQUIDADO},
    '59': {'descricao': 'Baixa por crédito em conta', 'status': STATUS_BAIXA},
    '76': {'descricao': 'Liquidação de boleto cooperativa', 'status': STATUS_LIQUIDADO},
    '77': {'descricao': 'Liquidação de boleto cooperativa - em ser', 'status': STATUS_LIQUIDADO},
}

MOTIVOS_REJEICAO_ITAU = {
    '03': 'CEP inválido ou não informado',
    '04': 'Sigla do estado inválida',
    '05': 'Data de vencimento inválida ou não informada',
    '06': 'Valor do título inválido ou não informado',
    '07': 'Agência/conta/dígito inválidos',
    '08': 'Nosso número inválido',
    '09': 'Nosso número duplicado',
    '10': 'Carteira inválida',
    '13': 'Identificação da emissão do boleto inválida',
    '16': 'Data de vencimento anterior à data de emissão',
    '18': 'Vencimento fora do prazo de operação',
    '20': 'Valor do título menor que 2,00',
    '21': 'Espécie do título inválida',
    '24': 'Data de emissão inválida',
    '38': 'Prazo para protesto inválido',
    '44': 'Agência beneficiário não prevista',
    '45': 'Nome do pagador não informado',
    '46': 'Tipo/número de inscrição do pagador inválidos',
    '47': 'Endereço do pagador não informado',
    '48': 'CEP inválido',
    '50': 'CEP referente a banco correspondente',
    '63': 'Entrada para título já cadastrado',
}

# ============================================================================
# BRADESCO - CNAB 400
# ============================================================================
OCORRENCIAS_BRADESCO_400 = {
    '02': {'descricao': 'Entrada confirmada', 'status': STATUS_ENTRADA},
    '03': {'descricao': 'Entrada rejeitada', 'status': STATUS_REJEITADO},
    '06': {'descricao': 'Liquidação normal', 'status': STATUS_LIQUIDADO},
    '09': {'descricao': 'Baixado automaticamente via arquivo', 'status': STATUS_BAIXA},
    '10': {'descricao': 'Baixado conforme instruções', 'status': STATUS_BAIXA},
    '11': {'descricao': 'Títulos em ser - em aberto', 'status': STATUS_OUTROS},
    '12': {'descricao': 'Abatimento concedido', 'status': STATUS_ALTERACAO},
    '13': {'descricao': 'Abatimento cancelado', 'status': STATUS_ALTERACAO},
    '14': {'descricao': 'Vencimento alterado', 'status': STATUS_ALTERACAO},
    '15': {'descricao': 'Liquidação em cartório', 'status': STATUS_LIQUIDADO},
    '16': {'descricao': 'Título pago em cheque - aguardando', 'status': STATUS_OUTROS},
    '17': {'descricao': 'Liquidação após baixa ou não registrado', 'status': STATUS_LIQUIDADO},
    '18': {'descricao': 'Acerto de depositária', 'status': STATUS_OUTROS},
    '19': {'descricao': 'Confirmação de recebimento de instrução', 'status': STATUS_ALTERACAO},
    '20': {'descricao': 'Confirmação de recebimento de protesto', 'status': STATUS_OUTROS},
    '21': {'descricao': 'Entrada de título em cartório', 'status': STATUS_OUTROS},
    '22': {'descricao': 'Entrada rejeitada - CEP irregular', 'status': STATUS_REJEITADO},
    '23': {'descricao': 'Baixa de título protestado', 'status': STATUS_BAIXA},
    '25': {'descricao': 'Protesto sustado - título baixado', 'status': STATUS_BAIXA},
    '26': {'descricao': 'Instrução rejeitada', 'status': STATUS_REJEITADO},
    '27': {'descricao': 'Confirmação de pedido de alteração', 'status': STATUS_ALTERACAO},
    '28': {'descricao': 'Débito de tarifas', 'status': STATUS_OUTROS},
    '29': {'descricao': 'Ocorrência do pagador', 'status': STATUS_OUTROS},
    '30': {'descricao': 'Alteração de dados rejeitada', 'status': STATUS_REJEITADO},
    '32': {'descricao': 'Instrução de protesto', 'status': STATUS_OUTROS},
    '33': {'descricao': 'Sustação de protesto', 'status': STATUS_OUTROS},
    '34': {'descricao': 'Transferência de carteira', 'status': STATUS_OUTROS},
}

MOTIVOS_REJEICAO_BRADESCO = {
    '02': 'Código do registro detalhe inválido',
    '03': 'Código da ocorrência inválida',
    '04': 'Código de ocorrência não permitida para a carteira',
    '05': 'Código de ocorrência não numérico',
    '07': 'Agência/conta/dígito inválidos',
    '08': 'Nosso número inválido',
    '09': 'Nosso número duplicado',
    '10': 'Carteira inválida',
    '13': 'Identificação da emissão do boleto inválida',
    '16': 'Data de vencimento inválida',
    '18': 'Vencimento fora do prazo de operação',
    '20': 'Valor do título inválido',
    '21': 'Espécie do título inválida',
    '22': 'Espécie não permitida para a carteira',
    '24': 'Data de emissão inválida',
    '38': 'Prazo para protesto inválido',
    '44': 'Agência beneficiário não prevista',
    '45': 'Nome do pagador inválido',
    '46': 'Tipo/número de inscrição do pagador inválidos',
    '47': 'Endereço do pagador não informado',
    '48': 'CEP inválido',
}

# ============================================================================
# BANCO DO BRASIL - CNAB 240
# ============================================================================
OCORRENCIAS_BB_240 = {
    '02': {'descricao': 'Entrada confirmada', 'status': STATUS_ENTRADA},
    '03': {'descricao': 'Entrada rejeitada', 'status': STATUS_REJEITADO},
    '04': {'descricao': 'Transferência de carteira/entrada', 'status': STATUS_ENTRADA},
    '05': {'descricao': 'Transferência de carteira/baixa', 'status': STATUS_BAIXA},
    '06': {'descricao': 'Liquidação', 'status': STATUS_LIQUIDADO},
    '09': {'descricao': 'Baixa', 'status': STATUS_BAIXA},
    '11': {'descricao': 'Títulos em carteira - em ser', 'status': STATUS_OUTROS},
    '12': {'descricao': 'Abatimento concedido', 'status': STATUS_ALTERACAO},
    '13': {'descricao': 'Abatimento cancelado', 'status': STATUS_ALTERACAO},
    '14': {'descricao': 'Vencimento alterado', 'status': STATUS_ALTERACAO},
    '17': {'descricao': 'Liquidação após baixa', 'status': STATUS_LIQUIDADO},
    '19': {'descricao': 'Confirmação de instrução de protesto', 'status': STATUS_OUTROS},
    '20': {'descricao': 'Confirmação de sustação de protesto', 'status': STATUS_OUTROS},
    '23': {'descricao': 'Entrada de título em cartório', 'status': STATUS_OUTROS},
    '24': {'descricao': 'Entrada rejeitada - Loss', 'status': STATUS_REJEITADO},
    '25': {'descricao': 'Baixa de título protestado', 'status': STATUS_BAIXA},
    '26': {'descricao': 'Instrução rejeitada', 'status': STATUS_REJEITADO},
    '27': {'descricao': 'Confirmação de alteração de dados', 'status': STATUS_ALTERACAO},
    '28': {'descricao': 'Débito de tarifas', 'status': STATUS_OUTROS},
}

# ============================================================================
# SANTANDER - CNAB 240
# ============================================================================
OCORRENCIAS_SANTANDER_240 = {
    '02': {'descricao': 'Entrada confirmada', 'status': STATUS_ENTRADA},
    '03': {'descricao': 'Entrada rejeitada', 'status': STATUS_REJEITADO},
    '04': {'descricao': 'Transferência de carteira/entrada', 'status': STATUS_ENTRADA},
    '05': {'descricao': 'Transferência de carteira/baixa', 'status': STATUS_BAIXA},
    '06': {'descricao': 'Liquidação', 'status': STATUS_LIQUIDADO},
    '09': {'descricao': 'Baixa', 'status': STATUS_BAIXA},
    '11': {'descricao': 'Títulos em carteira - em ser', 'status': STATUS_OUTROS},
    '12': {'descricao': 'Abatimento concedido', 'status': STATUS_ALTERACAO},
    '13': {'descricao': 'Abatimento cancelado', 'status': STATUS_ALTERACAO},
    '14': {'descricao': 'Vencimento alterado', 'status': STATUS_ALTERACAO},
    '17': {'descricao': 'Liquidação após baixa', 'status': STATUS_LIQUIDADO},
    '19': {'descricao': 'Confirmação de instrução de protesto', 'status': STATUS_OUTROS},
    '20': {'descricao': 'Confirmação de sustação de protesto', 'status': STATUS_OUTROS},
    '23': {'descricao': 'Entrada de título em cartório', 'status': STATUS_OUTROS},
    '24': {'descricao': 'Entrada rejeitada - Loss', 'status': STATUS_REJEITADO},
    '25': {'descricao': 'Baixa de título protestado', 'status': STATUS_BAIXA},
    '26': {'descricao': 'Instrução rejeitada', 'status': STATUS_REJEITADO},
    '27': {'descricao': 'Confirmação de alteração de dados', 'status': STATUS_ALTERACAO},
    '28': {'descricao': 'Débito de tarifas', 'status': STATUS_OUTROS},
}

# ============================================================================
# CAIXA - CNAB 240
# ============================================================================
OCORRENCIAS_CAIXA_240 = {
    '02': {'descricao': 'Entrada confirmada', 'status': STATUS_ENTRADA},
    '03': {'descricao': 'Entrada rejeitada', 'status': STATUS_REJEITADO},
    '04': {'descricao': 'Transferência de carteira/entrada', 'status': STATUS_ENTRADA},
    '05': {'descricao': 'Transferência de carteira/baixa', 'status': STATUS_BAIXA},
    '06': {'descricao': 'Liquidação', 'status': STATUS_LIQUIDADO},
    '07': {'descricao': 'Confirmação de recebimento de instrução de desconto', 'status': STATUS_ALTERACAO},
    '08': {'descricao': 'Confirmação de recebimento de cancelamento de desconto', 'status': STATUS_ALTERACAO},
    '09': {'descricao': 'Baixa', 'status': STATUS_BAIXA},
    '12': {'descricao': 'Abatimento concedido', 'status': STATUS_ALTERACAO},
    '13': {'descricao': 'Abatimento cancelado', 'status': STATUS_ALTERACAO},
    '14': {'descricao': 'Vencimento alterado', 'status': STATUS_ALTERACAO},
    '19': {'descricao': 'Confirmação de instrução de protesto', 'status': STATUS_OUTROS},
    '20': {'descricao': 'Confirmação de sustação de protesto', 'status': STATUS_OUTROS},
    '23': {'descricao': 'Entrada de título em cartório', 'status': STATUS_OUTROS},
    '25': {'descricao': 'Baixa de título protestado', 'status': STATUS_BAIXA},
    '26': {'descricao': 'Instrução rejeitada', 'status': STATUS_REJEITADO},
    '27': {'descricao': 'Confirmação de alteração de dados', 'status': STATUS_ALTERACAO},
    '28': {'descricao': 'Débito de tarifas', 'status': STATUS_OUTROS},
    '30': {'descricao': 'Alteração de dados rejeitada', 'status': STATUS_REJEITADO},
    '36': {'descricao': 'Baixa rejeitada', 'status': STATUS_REJEITADO},
}

# ============================================================================
# MAPEAMENTO BANCO -> TABELA DE OCORRÊNCIAS
# ============================================================================
MAPA_OCORRENCIAS = {
    # CNAB 400
    '341_400': OCORRENCIAS_ITAU_400,
    '237_400': OCORRENCIAS_BRADESCO_400,
    
    # CNAB 240
    '001_240': OCORRENCIAS_BB_240,
    '033_240': OCORRENCIAS_SANTANDER_240,
    '104_240': OCORRENCIAS_CAIXA_240,
}

MAPA_MOTIVOS_REJEICAO = {
    '341': MOTIVOS_REJEICAO_ITAU,
    '237': MOTIVOS_REJEICAO_BRADESCO,
}


def obter_ocorrencia(codigo_banco, layout, codigo_ocorrencia):
    """
    Obtém descrição e status de uma ocorrência.
    
    Args:
        codigo_banco: Código do banco (ex: '341')
        layout: '240' ou '400'
        codigo_ocorrencia: Código da ocorrência (ex: '06')
    
    Returns:
        dict com 'descricao' e 'status'
    """
    cod = str(codigo_ocorrencia).zfill(2)
    
    chave = f'{codigo_banco}_{layout}'
    tabela = MAPA_OCORRENCIAS.get(chave)
    
    if tabela and cod in tabela:
        return tabela[cod]
    
    if cod in OCORRENCIAS_400_PADRAO:
        return OCORRENCIAS_400_PADRAO[cod]
    
    return {
        'descricao': f'Ocorrência {cod} - Não catalogada',
        'status': STATUS_OUTROS
    }


def obter_motivo_rejeicao(codigo_banco, codigo_motivo):
    """
    Obtém descrição do motivo de rejeição.
    
    Args:
        codigo_banco: Código do banco (ex: '341')
        codigo_motivo: Código do motivo (ex: '03')
    
    Returns:
        String com descrição do motivo
    """
    tabela = MAPA_MOTIVOS_REJEICAO.get(codigo_banco, {})
    return tabela.get(str(codigo_motivo).zfill(2), f'Motivo {codigo_motivo}')


# ============================================================================
# NOMES DOS BANCOS
# ============================================================================
NOMES_BANCOS = {
    '001': 'Banco do Brasil',
    '033': 'Santander',
    '104': 'Caixa Econômica Federal',
    '237': 'Bradesco',
    '341': 'Itaú Unibanco',
    '356': 'Banco Real',
    '389': 'Banco Mercantil do Brasil',
    '399': 'HSBC',
    '422': 'Safra',
    '453': 'Banco Rural',
    '633': 'Banco Rendimento',
    '652': 'Itaú Unibanco Holding',
    '707': 'Banco Daycoval',
    '745': 'Citibank',
    '748': 'Sicredi',
    '756': 'Sicoob',
    '041': 'Banrisul',
    '070': 'BRB',
    '077': 'Banco Inter',
    '136': 'Unicred',
    '212': 'Banco Original',
    '260': 'Nu Pagamentos (Nubank)',
    '290': 'PagSeguro',
    '323': 'Mercado Pago',
    '336': 'C6 Bank',
    '380': 'PicPay',
    '403': 'Cora',
}


def obter_nome_banco(codigo):
    """Retorna nome do banco pelo código."""
    return NOMES_BANCOS.get(str(codigo).zfill(3), f'Banco {codigo}')
