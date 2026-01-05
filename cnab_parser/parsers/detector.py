# ============================================================================
# Detector de Banco e Layout CNAB
# ============================================================================
# Detecta automaticamente o banco e layout (240/400) de um arquivo CNAB
# ============================================================================

from .ocorrencias import obter_nome_banco


def detectar_layout(linha):
    """
    Detecta o layout CNAB pelo tamanho da linha.
    
    Args:
        linha: Primeira linha do arquivo
    
    Returns:
        '240' ou '400'
    """
    linha_limpa = linha.rstrip('\r\n')
    tamanho = len(linha_limpa)
    
    if tamanho == 240:
        return '240'
    elif tamanho == 400:
        return '400'
    elif tamanho > 350:
        return '400'
    elif tamanho > 200:
        return '240'
    else:
        return '400'


def detectar_banco(conteudo: str) -> str:
    """
    Detecta o código do banco no arquivo CNAB.
    
    Args:
        conteudo: Conteúdo do arquivo
        
    Returns:
        Código do banco (3 dígitos) ou string vazia
    """
    linhas = conteudo.replace('\r\n', '\n').split('\n')
    if not linhas:
        return ''
    
    primeira = linhas[0]
    layout = detectar_layout(primeira)
    
    if layout == '240':
        banco, _ = detectar_banco_cnab240(conteudo)
    else:
        banco, _ = detectar_banco_cnab400(conteudo)
    
    return banco or ''


def detectar_banco_cnab400(conteudo):
    """
    Detecta o banco em arquivo CNAB 400.
    
    Posição no header (tipo 0):
    - 76-79: Código do banco (padrão Febraban)
    """
    linhas = conteudo.split('\n')
    if not linhas:
        return None, 'Arquivo vazio'
    
    header = linhas[0]
    
    if len(header) < 80:
        return None, 'Header muito curto'
    
    tipo_registro = header[0:1]
    if tipo_registro != '0':
        return None, 'Primeiro registro não é header'
    
    codigo_banco = header[76:79].strip()
    
    if not codigo_banco or not codigo_banco.isdigit():
        codigo_banco = header[79:82].strip()
    
    if not codigo_banco or not codigo_banco.isdigit():
        return None, 'Código do banco não identificado'
    
    return codigo_banco.zfill(3), None


def detectar_banco_cnab240(conteudo):
    """
    Detecta o banco em arquivo CNAB 240.
    
    Header de arquivo (tipo 0):
    - Posição 1-3: Código do banco
    """
    linhas = conteudo.split('\n')
    if not linhas:
        return None, 'Arquivo vazio'
    
    header = linhas[0]
    
    if len(header) < 10:
        return None, 'Header muito curto'
    
    codigo_banco = header[0:3].strip()
    
    if not codigo_banco or not codigo_banco.isdigit():
        return None, 'Código do banco não identificado'
    
    return codigo_banco.zfill(3), None


def detectar_tipo_arquivo(conteudo, layout):
    """
    Detecta se é arquivo de remessa ou retorno.
    
    CNAB 400:
    - Posição 2 do header: 1=Remessa, 2=Retorno
    
    CNAB 240:
    - Posição 143: 1=Remessa, 2=Retorno
    """
    linhas = conteudo.split('\n')
    if not linhas:
        return 'desconhecido'
    
    header = linhas[0]
    
    if layout == '400':
        if len(header) > 1:
            tipo = header[1:2]
            if tipo == '1':
                return 'remessa'
            elif tipo == '2':
                return 'retorno'
    elif layout == '240':
        if len(header) > 143:
            tipo = header[142:143]
            if tipo == '1':
                return 'remessa'
            elif tipo == '2':
                return 'retorno'
    
    return 'desconhecido'


def extrair_info_header_400(header, codigo_banco):
    """
    Extrai informações do header CNAB 400.
    """
    info = {
        'tipo_registro': header[0:1],
        'tipo_operacao': header[1:2],
        'literal_remessa': header[2:9].strip(),
        'codigo_servico': header[9:11],
        'literal_servico': header[11:26].strip(),
        'codigo_empresa': header[26:46].strip(),
        'nome_empresa': header[46:76].strip(),
        'codigo_banco': header[76:79],
        'nome_banco': header[79:94].strip(),
        'data_gravacao': header[94:100],
        'densidade': header[100:105].strip(),
        'sequencial_arquivo': header[394:400].strip() if len(header) >= 400 else '',
    }
    
    if info['data_gravacao'] and len(info['data_gravacao']) == 6:
        info['data_gravacao_fmt'] = f"{info['data_gravacao'][0:2]}/" \
                                    f"{info['data_gravacao'][2:4]}/" \
                                    f"{info['data_gravacao'][4:6]}"
    else:
        info['data_gravacao_fmt'] = info['data_gravacao']
    
    return info


def extrair_info_header_240(header, codigo_banco):
    """
    Extrai informações do header de arquivo CNAB 240.
    """
    info = {
        'codigo_banco': header[0:3],
        'lote_servico': header[3:7],
        'tipo_registro': header[7:8],
        'tipo_inscricao': header[17:18],
        'numero_inscricao': header[18:32].strip(),
        'convenio': header[32:52].strip(),
        'agencia': header[52:57],
        'digito_agencia': header[57:58],
        'conta': header[58:70],
        'digito_conta': header[70:71],
        'nome_empresa': header[72:102].strip(),
        'nome_banco': header[102:132].strip(),
        'codigo_arquivo': header[142:143],
        'data_geracao': header[143:151],
        'hora_geracao': header[151:157],
        'sequencial_arquivo': header[157:163],
        'versao_layout': header[163:166],
    }
    
    if info['data_geracao'] and len(info['data_geracao']) == 8:
        info['data_geracao_fmt'] = f"{info['data_geracao'][0:2]}/" \
                                   f"{info['data_geracao'][2:4]}/" \
                                   f"{info['data_geracao'][4:8]}"
    else:
        info['data_geracao_fmt'] = info['data_geracao']
    
    return info


def detectar_arquivo(conteudo):
    """
    Função principal que detecta todas as características do arquivo CNAB.
    
    Args:
        conteudo: String com conteúdo do arquivo
    
    Returns:
        dict com informações detectadas ou erro
    """
    if not conteudo or not conteudo.strip():
        return {
            'sucesso': False,
            'erro': 'Arquivo vazio'
        }
    
    conteudo = conteudo.replace('\r\n', '\n').replace('\r', '\n')
    linhas = conteudo.split('\n')
    primeira_linha = linhas[0] if linhas else ''
    
    layout = detectar_layout(primeira_linha)
    
    if layout == '400':
        codigo_banco, erro = detectar_banco_cnab400(conteudo)
        if codigo_banco:
            info_header = extrair_info_header_400(primeira_linha, codigo_banco)
    else:
        codigo_banco, erro = detectar_banco_cnab240(conteudo)
        if codigo_banco:
            info_header = extrair_info_header_240(primeira_linha, codigo_banco)
    
    if not codigo_banco:
        return {
            'sucesso': False,
            'erro': erro or 'Banco não identificado'
        }
    
    tipo_arquivo = detectar_tipo_arquivo(conteudo, layout)
    total_linhas = len([l for l in linhas if l.strip()])
    
    return {
        'sucesso': True,
        'layout': layout,
        'codigo_banco': codigo_banco,
        'nome_banco': obter_nome_banco(codigo_banco),
        'tipo_arquivo': tipo_arquivo,
        'tipo_servico': 'cobranca',
        'total_linhas': total_linhas,
        'header': info_header,
    }
