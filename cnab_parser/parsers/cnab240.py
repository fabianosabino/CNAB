# ============================================================================
# Parser CNAB 240
# ============================================================================
# Parser para arquivos de retorno CNAB 240 (Cobrança)
# ============================================================================

from datetime import datetime
from .ocorrencias import obter_ocorrencia, obter_motivo_rejeicao, obter_nome_banco


def parse_data_240(data_str):
    """
    Converte data no formato DDMMAAAA para ISO.
    """
    if not data_str or not data_str.strip() or data_str.strip() == '00000000':
        return None
    
    data_str = data_str.strip()
    
    try:
        if len(data_str) == 8:
            dia = data_str[0:2]
            mes = data_str[2:4]
            ano = data_str[4:8]
            return f"{ano}-{mes}-{dia}"
    except:
        pass
    
    return None


def parse_valor_240(valor_str, decimais=2):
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


def parse_header_arquivo_240(linha, codigo_banco):
    """
    Parse do header de arquivo CNAB 240 (registro tipo 0).
    """
    header = {
        'codigo_banco': linha[0:3],
        'lote': linha[3:7],
        'tipo_registro': linha[7:8],
        'tipo_inscricao': linha[17:18],
        'numero_inscricao': linha[18:32].strip(),
        'convenio': linha[32:52].strip(),
        'agencia': linha[52:57].strip(),
        'digito_agencia': linha[57:58],
        'conta': linha[58:70].strip(),
        'digito_conta': linha[70:71],
        'nome_empresa': linha[72:102].strip(),
        'nome_banco': linha[102:132].strip(),
        'arquivo_codigo': linha[142:143],
        'data_geracao': parse_data_240(linha[143:151]),
        'hora_geracao': linha[151:157],
        'sequencial': linha[157:163].strip(),
        'versao_layout': linha[163:166],
        'densidade': linha[166:171].strip(),
    }
    
    return header


def parse_header_lote_240(linha, codigo_banco):
    """
    Parse do header de lote CNAB 240 (registro tipo 1).
    """
    header_lote = {
        'codigo_banco': linha[0:3],
        'lote': linha[3:7],
        'tipo_registro': linha[7:8],
        'tipo_operacao': linha[8:9],
        'tipo_servico': linha[9:11],
        'versao_layout_lote': linha[13:16],
        'tipo_inscricao': linha[17:18],
        'numero_inscricao': linha[18:33].strip(),
        'convenio': linha[33:53].strip(),
        'agencia': linha[53:58].strip(),
        'digito_agencia': linha[58:59],
        'conta': linha[59:71].strip(),
        'digito_conta': linha[71:72],
        'nome_empresa': linha[73:103].strip(),
        'mensagem1': linha[103:143].strip(),
        'mensagem2': linha[143:183].strip(),
        'numero_remessa': linha[183:191].strip(),
        'data_gravacao': parse_data_240(linha[191:199]),
        'data_credito': parse_data_240(linha[199:207]),
    }
    
    return header_lote


def parse_segmento_t_240(linha, codigo_banco):
    """
    Parse do segmento T CNAB 240 (identificação do título).
    """
    registro = {
        'segmento': 'T',
        'codigo_banco': linha[0:3],
        'lote': linha[3:7],
        'tipo_registro': linha[7:8],
        'numero_registro': linha[8:13].strip(),
        'segmento_codigo': linha[13:14],
        'codigo_movimento': linha[15:17].strip(),
        
        'agencia': linha[17:22].strip(),
        'digito_agencia': linha[22:23],
        'conta': linha[23:35].strip(),
        'digito_conta': linha[35:36],
        
        'nosso_numero': linha[37:57].strip(),
        'carteira': linha[57:58],
        'seu_numero': linha[58:73].strip(),
        'data_vencimento': parse_data_240(linha[73:81]),
        'valor_titulo': parse_valor_240(linha[81:96]),
        
        'banco_cobrador': linha[96:99].strip(),
        'agencia_cobradora': linha[99:104].strip(),
        'digito_agencia_cobradora': linha[104:105],
        
        'identificacao_titulo': linha[105:130].strip(),
        'codigo_moeda': linha[130:132].strip(),
        
        'tipo_inscricao_sacado': linha[132:133],
        'numero_inscricao_sacado': linha[133:148].strip(),
        'nome_sacado': linha[148:188].strip(),
        
        'numero_contrato': linha[188:198].strip(),
        'valor_tarifa': parse_valor_240(linha[198:213]),
        'motivo_ocorrencia': linha[213:223].strip(),
    }
    
    codigo_ocorrencia = registro['codigo_movimento']
    ocorrencia_info = obter_ocorrencia(codigo_banco, '240', codigo_ocorrencia)
    registro['ocorrencia_codigo'] = codigo_ocorrencia
    registro['ocorrencia_descricao'] = ocorrencia_info['descricao']
    registro['status'] = ocorrencia_info['status']
    
    registro['erros'] = []
    if registro['status'] == 'rejeitado' and registro['motivo_ocorrencia']:
        motivos = registro['motivo_ocorrencia']
        for i in range(0, len(motivos), 2):
            motivo = motivos[i:i+2].strip()
            if motivo and motivo != '00' and motivo != '  ':
                desc = obter_motivo_rejeicao(codigo_banco, motivo)
                registro['erros'].append(desc)
    
    return registro


def parse_segmento_u_240(linha, codigo_banco):
    """
    Parse do segmento U CNAB 240 (complemento - valores).
    """
    registro = {
        'segmento': 'U',
        'codigo_banco': linha[0:3],
        'lote': linha[3:7],
        'tipo_registro': linha[7:8],
        'numero_registro': linha[8:13].strip(),
        'segmento_codigo': linha[13:14],
        'codigo_movimento': linha[15:17].strip(),
        
        'valor_juros': parse_valor_240(linha[17:32]),
        'valor_multa': parse_valor_240(linha[32:47]),
        'valor_desconto': parse_valor_240(linha[47:62]),
        'valor_abatimento': parse_valor_240(linha[62:77]),
        'valor_iof': parse_valor_240(linha[77:92]),
        'valor_pago': parse_valor_240(linha[92:107]),
        'valor_liquido': parse_valor_240(linha[107:122]),
        'valor_outras_despesas': parse_valor_240(linha[122:137]),
        'valor_outros_creditos': parse_valor_240(linha[137:152]),
        
        'data_ocorrencia': parse_data_240(linha[152:160]),
        'data_credito': parse_data_240(linha[160:168]),
        
        'codigo_ocorrencia_sacado': linha[168:172].strip(),
        'data_ocorrencia_sacado': parse_data_240(linha[172:180]),
        'valor_ocorrencia_sacado': parse_valor_240(linha[180:195]),
        
        'complemento_ocorrencia': linha[195:215].strip(),
        'banco_correspondente': linha[215:218].strip(),
        'nosso_numero_banco_correspondente': linha[218:238].strip(),
    }
    
    return registro


def parse_trailer_lote_240(linha):
    """
    Parse do trailer de lote CNAB 240 (registro tipo 5).
    """
    trailer = {
        'codigo_banco': linha[0:3],
        'lote': linha[3:7],
        'tipo_registro': linha[7:8],
        'quantidade_registros': int(linha[17:23].strip() or 0),
        'quantidade_titulos_cobranca': int(linha[23:29].strip() or 0),
        'valor_total_titulos': parse_valor_240(linha[29:46]),
        'quantidade_titulos_cobranca_caucionada': int(linha[46:52].strip() or 0),
        'valor_total_titulos_caucionada': parse_valor_240(linha[52:69]),
        'quantidade_titulos_cobranca_descontada': int(linha[69:75].strip() or 0),
        'valor_total_titulos_descontada': parse_valor_240(linha[75:92]),
    }
    
    return trailer


def parse_trailer_arquivo_240(linha):
    """
    Parse do trailer de arquivo CNAB 240 (registro tipo 9).
    """
    trailer = {
        'codigo_banco': linha[0:3],
        'lote': linha[3:7],
        'tipo_registro': linha[7:8],
        'quantidade_lotes': int(linha[17:23].strip() or 0),
        'quantidade_registros': int(linha[23:29].strip() or 0),
    }
    
    return trailer


def processar_cnab240(conteudo, codigo_banco):
    """
    Processa arquivo CNAB 240 completo.
    
    Args:
        conteudo: String com conteúdo do arquivo
        codigo_banco: Código do banco (ex: '001')
    
    Returns:
        dict com estrutura padronizada
    """
    linhas = conteudo.replace('\r\n', '\n').replace('\r', '\n').split('\n')
    linhas = [l for l in linhas if l.strip()]
    
    if not linhas:
        return {'sucesso': False, 'erro': 'Arquivo vazio'}
    
    resultado = {
        'arquivo': {
            'layout': 'CNAB240',
            'banco': codigo_banco,
            'banco_nome': obter_nome_banco(codigo_banco),
            'tipo': 'cobranca',
        },
        'header_arquivo': None,
        'header_lote': None,
        'registros': [],
        'trailer_lote': None,
        'trailer_arquivo': None,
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
    
    registro_atual = None
    
    for linha in linhas:
        if len(linha) < 14:
            continue
        
        tipo = linha[7:8]
        
        if tipo == '0':
            resultado['header_arquivo'] = parse_header_arquivo_240(linha, codigo_banco)
            resultado['arquivo']['data_geracao'] = resultado['header_arquivo'].get('data_geracao')
            resultado['arquivo']['nome_empresa'] = resultado['header_arquivo'].get('nome_empresa')
            resultado['arquivo']['sequencial'] = resultado['header_arquivo'].get('sequencial')
            
        elif tipo == '1':
            resultado['header_lote'] = parse_header_lote_240(linha, codigo_banco)
            
        elif tipo == '3':
            segmento = linha[13:14]
            
            if segmento == 'T':
                if registro_atual:
                    resultado['registros'].append(registro_atual)
                    atualizar_resumo_240(resultado['resumo'], registro_atual)
                
                registro_atual = parse_segmento_t_240(linha, codigo_banco)
                
            elif segmento == 'U':
                segmento_u = parse_segmento_u_240(linha, codigo_banco)
                
                if registro_atual:
                    registro_atual['valor_juros'] = segmento_u.get('valor_juros', 0)
                    registro_atual['valor_multa'] = segmento_u.get('valor_multa', 0)
                    registro_atual['valor_desconto'] = segmento_u.get('valor_desconto', 0)
                    registro_atual['valor_abatimento'] = segmento_u.get('valor_abatimento', 0)
                    registro_atual['valor_iof'] = segmento_u.get('valor_iof', 0)
                    registro_atual['valor_pago'] = segmento_u.get('valor_pago', 0)
                    registro_atual['valor_liquido'] = segmento_u.get('valor_liquido', 0)
                    registro_atual['data_ocorrencia'] = segmento_u.get('data_ocorrencia')
                    registro_atual['data_credito'] = segmento_u.get('data_credito')
                    
        elif tipo == '5':
            resultado['trailer_lote'] = parse_trailer_lote_240(linha)
            
        elif tipo == '9':
            resultado['trailer_arquivo'] = parse_trailer_arquivo_240(linha)
    
    if registro_atual:
        resultado['registros'].append(registro_atual)
        atualizar_resumo_240(resultado['resumo'], registro_atual)
    
    for key in resultado['resumo']:
        if isinstance(resultado['resumo'][key], dict):
            resultado['resumo'][key]['valor'] = round(resultado['resumo'][key]['valor'], 2)
        elif isinstance(resultado['resumo'][key], float):
            resultado['resumo'][key] = round(resultado['resumo'][key], 2)
    
    resultado['sucesso'] = True
    return resultado


def atualizar_resumo_240(resumo, registro):
    """
    Atualiza o resumo com dados de um registro.
    """
    status = registro.get('status', 'outros')
    valor = registro.get('valor_titulo', 0) or 0
    valor_pago = registro.get('valor_pago', 0) or 0
    
    resumo['total_registros'] += 1
    resumo['valor_total'] += valor
    
    if status == 'liquidado':
        resumo['liquidados']['quantidade'] += 1
        resumo['liquidados']['valor'] += valor_pago or valor
    elif status == 'rejeitado':
        resumo['rejeitados']['quantidade'] += 1
        resumo['rejeitados']['valor'] += valor
    elif status == 'entrada':
        resumo['entradas']['quantidade'] += 1
        resumo['entradas']['valor'] += valor
    elif status == 'baixa':
        resumo['baixas']['quantidade'] += 1
        resumo['baixas']['valor'] += valor
    elif status == 'alteracao':
        resumo['alteracoes']['quantidade'] += 1
        resumo['alteracoes']['valor'] += valor
    else:
        resumo['outros']['quantidade'] += 1
        resumo['outros']['valor'] += valor
