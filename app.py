# -*- coding: utf-8 -*-
"""
CNAB Parser - Aplicação Web

Ponto de entrada da aplicação.
Execute: python app.py
Acesse: http://localhost:5000
"""

from flask import Flask, render_template, request, jsonify, send_file
from datetime import datetime
import io
import os

from cnab_parser import processar_retorno, NOMES_BANCOS
from cnab_parser.generators import gerar_cnab240
from cnab_parser.importers import importar_excel
from cnab_parser.models import Remessa

app = Flask(__name__, template_folder='web/templates', static_folder='web/static')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB


# =============================================================================
# PÁGINAS
# =============================================================================

@app.route('/')
def index():
    """Página principal."""
    return render_template('index.html', bancos=NOMES_BANCOS)


# =============================================================================
# API - RETORNO
# =============================================================================

@app.route('/api/processar', methods=['POST'])
def api_processar_retorno():
    """Processa arquivo de retorno CNAB."""
    try:
        if 'arquivo' not in request.files:
            return jsonify({'sucesso': False, 'erro': 'Nenhum arquivo enviado'}), 400
        
        file = request.files['arquivo']
        if file.filename == '':
            return jsonify({'sucesso': False, 'erro': 'Nome de arquivo vazio'}), 400
        
        # Ler conteúdo
        conteudo_bytes = file.read()
        
        # Tentar diferentes encodings
        conteudo = None
        for encoding in ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']:
            try:
                conteudo = conteudo_bytes.decode(encoding)
                break
            except:
                continue
        
        if conteudo is None:
            conteudo = conteudo_bytes.decode('utf-8', errors='ignore')
        
        # Processar
        resultado = processar_retorno(conteudo, file.filename)
        
        if not resultado.get('sucesso'):
            return jsonify(resultado), 400
        
        return jsonify(resultado)
        
    except Exception as e:
        return jsonify({'sucesso': False, 'erro': f'Erro interno: {str(e)}'}), 500


# =============================================================================
# API - REMESSA
# =============================================================================

@app.route('/api/validar-remessa', methods=['POST'])
def api_validar_remessa():
    """Valida arquivo Excel para geração de remessa."""
    try:
        if 'arquivo' not in request.files:
            return jsonify({'sucesso': False, 'erro': 'Nenhum arquivo enviado'}), 400
        
        file = request.files['arquivo']
        conteudo = file.read()
        
        remessas, erros = importar_excel(conteudo)
        erros_str = [str(e) for e in erros]
        
        if erros:
            return jsonify({
                'sucesso': False,
                'erros': erros_str,
                'remessas': [r.to_dict() for r in remessas] if remessas else []
            })
        
        # Validar cada remessa
        todas_validas = True
        for remessa in remessas:
            validacao = remessa.validar()
            if not validacao['valido']:
                todas_validas = False
                erros_str.extend(validacao['erros'])
        
        return jsonify({
            'sucesso': todas_validas,
            'erros': erros_str,
            'remessas': [r.to_dict() for r in remessas],
            'quantidade_beneficiarios': len(remessas),
            'total_titulos': sum(r.quantidade_titulos for r in remessas)
        })
        
    except Exception as e:
        return jsonify({'sucesso': False, 'erro': f'Erro: {str(e)}'}), 500


@app.route('/api/gerar-remessa', methods=['POST'])
def api_gerar_remessa():
    """Gera arquivo(s) de remessa CNAB a partir de Excel."""
    try:
        if 'arquivo' not in request.files:
            return jsonify({'sucesso': False, 'erro': 'Nenhum arquivo enviado'}), 400
        
        file = request.files['arquivo']
        conteudo = file.read()
        
        # Importar dados
        remessas, erros = importar_excel(conteudo)
        erros_str = [str(e) for e in erros]
        
        if not remessas:
            return jsonify({'sucesso': False, 'erros': erros_str}), 400
        
        # Validar todas
        for remessa in remessas:
            validacao = remessa.validar()
            if not validacao['valido']:
                return jsonify({
                    'sucesso': False,
                    'erros': validacao['erros']
                }), 400
        
        data = datetime.now().strftime('%d%m%Y')
        
        # Se apenas uma remessa, retorna arquivo direto
        if len(remessas) == 1:
            remessa = remessas[0]
            conteudo_cnab = gerar_cnab240(remessa)
            nome_arquivo = f"remessa_{remessa.beneficiario.banco}_{data}_{remessa.sequencial:02d}.rem"
            
            buffer = io.BytesIO()
            buffer.write(conteudo_cnab.encode('latin-1'))
            buffer.seek(0)
            
            return send_file(
                buffer,
                as_attachment=True,
                download_name=nome_arquivo,
                mimetype='text/plain'
            )
        
        # Múltiplas remessas: gerar ZIP
        import zipfile
        
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zf:
            for i, remessa in enumerate(remessas, start=1):
                conteudo_cnab = gerar_cnab240(remessa)
                # Nome único por beneficiário
                nome_benef = remessa.beneficiario.nome[:15].replace(' ', '_')
                nome_arquivo = f"remessa_{remessa.beneficiario.banco}_{nome_benef}_{data}.rem"
                zf.writestr(nome_arquivo, conteudo_cnab.encode('latin-1'))
        
        zip_buffer.seek(0)
        
        return send_file(
            zip_buffer,
            as_attachment=True,
            download_name=f"remessas_{data}.zip",
            mimetype='application/zip'
        )
        
    except Exception as e:
        return jsonify({'sucesso': False, 'erro': f'Erro: {str(e)}'}), 500


# =============================================================================
# API - EXPORTAÇÃO
# =============================================================================

@app.route('/api/exportar-excel', methods=['POST'])
def api_exportar_excel():
    """Exporta resultado do retorno para Excel."""
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment
    except ImportError:
        return jsonify({'sucesso': False, 'erro': 'openpyxl não instalado'}), 500
    
    try:
        dados = request.get_json()
        
        if not dados or not dados.get('sucesso'):
            return jsonify({'sucesso': False, 'erro': 'Dados inválidos'}), 400
        
        wb = Workbook()
        
        # Estilos
        header_font = Font(bold=True, color='FFFFFF')
        header_fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
        liquidado_fill = PatternFill(start_color='C6EFCE', end_color='C6EFCE', fill_type='solid')
        rejeitado_fill = PatternFill(start_color='FFC7CE', end_color='FFC7CE', fill_type='solid')
        
        # Aba Resumo
        ws = wb.active
        ws.title = "Resumo"
        
        arquivo = dados.get('arquivo', {})
        ws.append(['INFORMAÇÕES DO ARQUIVO'])
        ws.append(['Arquivo', arquivo.get('nome', '-')])
        ws.append(['Banco', f"{arquivo.get('banco', '')} - {arquivo.get('banco_nome', '')}"])
        ws.append(['Layout', arquivo.get('layout', '-')])
        ws.append(['Data', arquivo.get('data_geracao', '-')])
        ws.append([])
        
        resumo = dados.get('resumo', {})
        ws.append(['RESUMO'])
        ws.append(['Total', resumo.get('total_registros', 0)])
        ws.append(['Valor Total', f"R$ {resumo.get('valor_total', 0):,.2f}"])
        
        # Aba Detalhes
        ws2 = wb.create_sheet("Detalhes")
        headers = ['Status', 'Nosso Número', 'Seu Número', 'Pagador', 'Valor', 
                   'Valor Pago', 'Vencimento', 'Crédito', 'Ocorrência']
        ws2.append(headers)
        
        for col, cell in enumerate(ws2[1], 1):
            cell.font = header_font
            cell.fill = header_fill
        
        for reg in dados.get('registros', []):
            row = [
                reg.get('status', '').upper(),
                reg.get('nosso_numero', ''),
                reg.get('seu_numero', ''),
                reg.get('pagador', {}).get('nome', '') if isinstance(reg.get('pagador'), dict) else '',
                reg.get('valor', 0),
                reg.get('valor_pago', 0),
                reg.get('vencimento', ''),
                reg.get('data_credito', ''),
                reg.get('ocorrencia_descricao', ''),
            ]
            ws2.append(row)
        
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        
        nome = f"retorno_cnab_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        return send_file(
            buffer,
            as_attachment=True,
            download_name=nome,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        
    except Exception as e:
        return jsonify({'sucesso': False, 'erro': str(e)}), 500


@app.route('/api/exportar-json', methods=['POST'])
def api_exportar_json():
    """Exporta resultado para JSON."""
    dados = request.get_json()
    return jsonify(dados)


# =============================================================================
# API - UTILITÁRIOS
# =============================================================================

@app.route('/api/bancos', methods=['GET'])
def api_bancos():
    """Lista bancos suportados."""
    return jsonify({'sucesso': True, 'bancos': NOMES_BANCOS})


@app.route('/api/template-remessa')
def api_template_remessa():
    """Download do template Excel para remessa."""
    template_path = os.path.join(os.path.dirname(__file__), 'examples', 'modelo_remessa.xlsx')
    
    if os.path.exists(template_path):
        return send_file(template_path, as_attachment=True)
    
    # Gerar template básico se não existir
    try:
        from openpyxl import Workbook
        
        wb = Workbook()
        
        # Aba Beneficiario
        ws1 = wb.active
        ws1.title = "Beneficiario"
        dados_benef = [
            ['Campo', 'Valor'],
            ['cpf_cnpj', '00.000.000/0001-00'],
            ['nome', 'EMPRESA EXEMPLO LTDA'],
            ['banco', '001'],
            ['agencia', '1234-5'],
            ['conta', '12345-6'],
            ['convenio', '1234567'],
            ['carteira', '17'],
        ]
        for row in dados_benef:
            ws1.append(row)
        
        # Aba Titulos
        ws2 = wb.create_sheet("Titulos")
        headers = ['nosso_numero', 'seu_numero', 'valor', 'vencimento', 
                   'cpf_cnpj_pagador', 'nome_pagador', 'endereco_pagador',
                   'bairro_pagador', 'cep_pagador', 'cidade_pagador', 'uf_pagador',
                   'multa', 'juros']
        ws2.append(headers)
        
        # Linha exemplo
        ws2.append([
            '12345', 'NF-001', '150.00', '15/01/2026',
            '123.456.789-00', 'CLIENTE EXEMPLO', 'RUA EXEMPLO, 100',
            'CENTRO', '01234-567', 'SAO PAULO', 'SP', '2', '1'
        ])
        
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        
        return send_file(
            buffer,
            as_attachment=True,
            download_name='modelo_remessa.xlsx',
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        
    except Exception as e:
        return jsonify({'erro': str(e)}), 500


# =============================================================================
# MAIN
# =============================================================================

if __name__ == '__main__':
    print("=" * 60)
    print("CNAB Parser v2.0")
    print("=" * 60)
    print("Funcionalidades:")
    print("  - Parser de retorno (CNAB 240/400)")
    print("  - Gerador de remessa (CNAB 240)")
    print("  - Importação via Excel")
    print("  - Exportação Excel/JSON")
    print("=" * 60)
    print("Acesse: http://localhost:5000")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
