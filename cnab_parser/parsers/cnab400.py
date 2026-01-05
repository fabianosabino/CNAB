# ============================================================================
# Parser CNAB 400
# ============================================================================
# Parser para arquivos de retorno CNAB 400 (Cobrança)
# ============================================================================

from datetime import datetime
from .ocorrencias import obter_ocorrencia, obter_motivo_rejeicao, obter_nome_banco


def parse_data_400(data_str):
    """
    Converte data no formato DDMMAA ou DDMMAAAA para ISO.
    """
    if not data_str or not data_str.strip() or data_str.strip() == '000000':
        return None
    
    data_str = data_str.strip()
    
    try:
        if len(data_str) == 6:
            dia = data_str[0:2]
            mes = data_str[2:4]
            ano = data_str[4:6]
            ano_int = int(ano)
            if ano_int < 50:
                ano_completo = f"20{ano}"
            else:
                ano_completo = f"19{ano}"
            return f"{ano_completo}-{mes}-{dia}"
        elif len(data_str) == 8:
            dia = data_str[0:2]
            mes = data_str[2:4]
            ano = data_str[4:8]
            return f"{ano}-{mes}-{dia}"
    except:
        pass
    
    return None


def parse_valor_400(valor_str, decimais=2):
    """
    Converte valor CNAB (sem separador) para float.
    """
    if not valor_str or not valor_str.strip():
        return 0.0
    
    try:
        valor_int = int(valor_str.strip())
        return valor_int / (10 ** decimais)
    except:
        return 0.0


def parse_registro_detalhe_400(linha, codigo_banco):
    """
    Faz parse de um registro de detalhe CNAB 400 (padrão Febraban).
    """
    if len(linha) < 400:
        linha = linha.ljust(400)
    
    registro = {}
    
    registro['tipo_registro'] = linha[0:1]
    registro['tipo_inscricao_empresa'] = linha[1:3]
    registro['inscricao_empresa'] = linha[3:17].strip()
    
    registro['agencia'] = linha[17:21].strip()
    registro['zeros'] = linha[21:23]
    registro['conta'] = linha[23:30].strip()
    registro['dac'] = linha[30:31]
    
    registro['uso_empresa'] = linha[37:62].strip()
    registro['nosso_numero'] = linha[62:70].strip()
    registro['seu_numero'] = linha[116:126].strip()
    
    codigo_ocorrencia = linha[108:110].strip()
    registro['ocorrencia_codigo'] = codigo_ocorrencia
    
    ocorrencia_info = obter_ocorrencia(codigo_banco, '400', codigo_ocorrencia)
    registro['ocorrencia_descricao'] = ocorrencia_info['descricao']
    registro['status'] = ocorrencia_info['status']
    
    registro['data_ocorrencia'] = parse_data_400(linha[110:116])
    registro['data_vencimento'] = parse_data_400(linha[146:152])
    registro['data_credito'] = parse_data_400(linha[175:181])
    
    registro['valor_titulo'] = parse_valor_400(linha[152:165])
    registro['valor_tarifa'] = parse_valor_400(linha[181:188])
    registro['valor_outras_despesas'] = parse_valor_400(linha[188:201])
    registro['valor_juros'] = parse_valor_400(linha[201:214])
    registro['valor_iof'] = parse_valor_400(linha[214:227])
    registro['valor_abatimento'] = parse_valor_400(linha[227:240])
    registro['valor_desconto'] = parse_valor_400(linha[240:253])
    registro['valor_pago'] = parse_valor_400(linha[253:266])
    registro['valor_juros_mora'] = parse_valor_400(linha[266:279])
    registro['valor_outros_creditos'] = parse_valor_400(linha[279:292])
    
    registro['banco_cobrador'] = linha[165:168].strip()
    registro['agencia_cobradora'] = linha[168:173].strip()
    registro['especie'] = linha[173:175].strip()
    registro['sacado_nome'] = linha[318:358].strip()
    
    registro['erros'] = []
    if registro['status'] == 'rejeitado':
        motivos_str = linha[318:328]
        for i in range(0, 10, 2):
            motivo = motivos_str[i:i+2].strip()
            if motivo and motivo != '00':
                desc_motivo = obter_motivo_rejeicao(codigo_banco, motivo)
                registro['erros'].append(desc_motivo)
    
    registro['sequencial'] = linha[394:400].strip()
    
    return registro


def parse_registro_detalhe_itau_400(linha):
    """
    Parser específico para detalhe Itaú CNAB 400.
    """
    if len(linha) < 400:
        linha = linha.ljust(400)
    
    registro = {}
    
    registro['tipo_registro'] = linha[0:1]
    registro['tipo_inscricao_empresa'] = linha[1:3]
    registro['inscricao_empresa'] = linha[3:17].strip()
    registro['agencia'] = linha[17:21].strip()
    registro['conta'] = linha[23:30].strip()
    registro['dac'] = linha[30:31]
    
    registro['nosso_numero'] = linha[85:93].strip()
    registro['uso_empresa'] = linha[37:62].strip()
    registro['seu_numero'] = linha[116:126].strip()
    registro['carteira'] = linha[82:85].strip()
    
    codigo_ocorrencia = linha[108:110].strip()
    registro['ocorrencia_codigo'] = codigo_ocorrencia
    
    ocorrencia_info = obter_ocorrencia('341', '400', codigo_ocorrencia)
    registro['ocorrencia_descricao'] = ocorrencia_info['descricao']
    registro['status'] = ocorrencia_info['status']
    
    registro['data_ocorrencia'] = parse_data_400(linha[110:116])
    registro['data_vencimento'] = parse_data_400(linha[146:152])
    registro['data_credito'] = parse_data_400(linha[295:301])
    
    registro['valor_titulo'] = parse_valor_400(linha[152:165])
    registro['valor_tarifa'] = parse_valor_400(linha[175:188])
    registro['valor_iof'] = parse_valor_400(linha[214:227])
    registro['valor_abatimento'] = parse_valor_400(linha[227:240])
    registro['valor_desconto'] = parse_valor_400(linha[240:253])
    registro['valor_pago'] = parse_valor_400(linha[253:266])
    registro['valor_juros_mora'] = parse_valor_400(linha[266:279])
    registro['valor_outros_creditos'] = parse_valor_400(linha[279:292])
    
    registro['sacado_nome'] = linha[324:354].strip()
    
    registro['erros'] = []
    if registro['status'] == 'rejeitado':
        motivo1 = linha[377:379].strip()
        motivo2 = linha[379:381].strip()
        motivo3 = linha[381:383].strip()
        motivo4 = linha[383:385].strip()
        
        for motivo in [motivo1, motivo2, motivo3, motivo4]:
            if motivo and motivo != '00':
                desc = obter_motivo_rejeicao('341', motivo)
                registro['erros'].append(desc)
    
    registro['sequencial'] = linha[394:400].strip()
    
    return registro


def parse_registro_detalhe_bradesco_400(linha):
    """
    Parser específico para detalhe Bradesco CNAB 400.
    """
    if len(linha) < 400:
        linha = linha.ljust(400)
    
    registro = {}
    
    registro['tipo_registro'] = linha[0:1]
    registro['tipo_inscricao_empresa'] = linha[1:3]
    registro['inscricao_empresa'] = linha[3:17].strip()
    registro['agencia'] = linha[20:24].strip()
    registro['conta'] = linha[24:31].strip()
    registro['dac'] = linha[31:32]
    
    registro['nosso_numero'] = linha[70:82].strip()
    registro['carteira'] = linha[82:85].strip()
    registro['seu_numero'] = linha[116:126].strip()
    
    codigo_ocorrencia = linha[108:110].strip()
    registro['ocorrencia_codigo'] = codigo_ocorrencia
    
    ocorrencia_info = obter_ocorrencia('237', '400', codigo_ocorrencia)
    registro['ocorrencia_descricao'] = ocorrencia_info['descricao']
    registro['status'] = ocorrencia_info['status']
    
    registro['data_ocorrencia'] = parse_data_400(linha[110:116])
    registro['data_vencimento'] = parse_data_400(linha[146:152])
    registro['data_credito'] = parse_data_400(linha[175:181])
    
    registro['valor_titulo'] = parse_valor_400(linha[152:165])
    registro['valor_despesa_cobranca'] = parse_valor_400(linha[181:188])
    registro['valor_outras_despesas'] = parse_valor_400(linha[188:201])
    registro['valor_juros'] = parse_valor_400(linha[201:214])
    registro['valor_iof'] = parse_valor_400(linha[214:227])
    registro['valor_abatimento'] = parse_valor_400(linha[227:240])
    registro['valor_desconto'] = parse_valor_400(linha[240:253])
    registro['valor_pago'] = parse_valor_400(linha[253:266])
    registro['valor_juros_mora'] = parse_valor_400(linha[266:279])
    registro['valor_outros_creditos'] = parse_valor_400(linha[279:292])
    
    registro['sacado_nome'] = linha[324:370].strip()
    
    registro['erros'] = []
    if registro['status'] == 'rejeitado':
        motivos_str = linha[318:328]
        for i in range(0, 10, 2):
            motivo = motivos_str[i:i+2].strip()
            if motivo and motivo != '00':
                desc = obter_motivo_rejeicao('237', motivo)
                registro['erros'].append(desc)
    
    registro['sequencial'] = linha[394:400].strip()
    
    return registro


def parse_header_400(linha, codigo_banco):
    """
    Faz parse do header CNAB 400.
    """
    header = {
        'tipo_registro': linha[0:1],
        'tipo_operacao': linha[1:2],
        'literal_retorno': linha[2:9].strip(),
        'codigo_servico': linha[9:11],
        'literal_servico': linha[11:26].strip(),
        'codigo_empresa': linha[26:46].strip(),
        'nome_empresa': linha[46:76].strip(),
        'codigo_banco': linha[76:79],
        'nome_banco': linha[79:94].strip(),
        'data_geracao': parse_data_400(linha[94:100]),
        'densidade': linha[100:105].strip(),
        'numero_aviso': linha[105:117].strip(),
        'sequencial': linha[394:400].strip(),
    }
    
    return header


def parse_trailer_400(linha):
    """
    Faz parse do trailer CNAB 400.
    """
    trailer = {
        'tipo_registro': linha[0:1],
        'tipo_operacao': linha[1:2],
        'codigo_servico': linha[2:4],
        'codigo_banco': linha[4:7],
        'sequencial': linha[394:400].strip(),
    }
    
    return trailer


def processar_cnab400(conteudo, codigo_banco):
    """
    Processa arquivo CNAB 400 completo.
    
    Args:
        conteudo: String com conteúdo do arquivo
        codigo_banco: Código do banco (ex: '341')
    
    Returns:
        dict com estrutura padronizada
    """
    linhas = conteudo.replace('\r\n', '\n').replace('\r', '\n').split('\n')
    linhas = [l for l in linhas if l.strip()]
    
    if not linhas:
        return {'sucesso': False, 'erro': 'Arquivo vazio'}
    
    resultado = {
        'arquivo': {
            'layout': 'CNAB400',
            'banco': codigo_banco,
            'banco_nome': obter_nome_banco(codigo_banco),
            'tipo': 'cobranca',
        },
        'header': None,
        'registros': [],
        'trailer': None,
        'resumo': {
            'total_registros': 0,
            'valor_total': 0.0,
            'liquidados': {'quantidade': 0, 'valor': 0.0},
            'rejeitados': {'quantidade': 0, 'valor': 0.0},
            'entradas': {'quantidade': 0, 'valor': 0.0},
            'baixas': {'quantidade': 0, 'valor': 0.0},
            'alteracoes': {'quantidade': 0, 'valor': 0.0},
            'outros': {'quantidade': 0, 'valor': 0.0},
        }
    }
    
    if codigo_banco == '341':
        parse_detalhe = parse_registro_detalhe_itau_400
    elif codigo_banco == '237':
        parse_detalhe = parse_registro_detalhe_bradesco_400
    else:
        parse_detalhe = lambda l: parse_registro_detalhe_400(l, codigo_banco)
    
    for linha in linhas:
        if len(linha) < 10:
            continue
        
        tipo = linha[0:1]
        
        if tipo == '0':
            resultado['header'] = parse_header_400(linha, codigo_banco)
            resultado['arquivo']['data_geracao'] = resultado['header'].get('data_geracao')
            resultado['arquivo']['nome_empresa'] = resultado['header'].get('nome_empresa')
            resultado['arquivo']['sequencial'] = resultado['header'].get('sequencial')
            
        elif tipo == '1':
            registro = parse_detalhe(linha)
            resultado['registros'].append(registro)
            
            status = registro.get('status', 'outros')
            valor = registro.get('valor_titulo', 0) or 0
            valor_pago = registro.get('valor_pago', 0) or 0
            
            resultado['resumo']['total_registros'] += 1
            resultado['resumo']['valor_total'] += valor
            
            if status == 'liquidado':
                resultado['resumo']['liquidados']['quantidade'] += 1
                resultado['resumo']['liquidados']['valor'] += valor_pago or valor
            elif status == 'rejeitado':
                resultado['resumo']['rejeitados']['quantidade'] += 1
                resultado['resumo']['rejeitados']['valor'] += valor
            elif status == 'entrada':
                resultado['resumo']['entradas']['quantidade'] += 1
                resultado['resumo']['entradas']['valor'] += valor
            elif status == 'baixa':
                resultado['resumo']['baixas']['quantidade'] += 1
                resultado['resumo']['baixas']['valor'] += valor
            elif status == 'alteracao':
                resultado['resumo']['alteracoes']['quantidade'] += 1
                resultado['resumo']['alteracoes']['valor'] += valor
            else:
                resultado['resumo']['outros']['quantidade'] += 1
                resultado['resumo']['outros']['valor'] += valor
                
        elif tipo == '9':
            resultado['trailer'] = parse_trailer_400(linha)
    
    for key in resultado['resumo']:
        if isinstance(resultado['resumo'][key], dict):
            resultado['resumo'][key]['valor'] = round(resultado['resumo'][key]['valor'], 2)
        elif isinstance(resultado['resumo'][key], float):
            resultado['resumo'][key] = round(resultado['resumo'][key], 2)
    
    resultado['sucesso'] = True
    return resultado
