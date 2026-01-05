# -*- coding: utf-8 -*-
"""
Importador de planilhas Excel para geração de remessas CNAB.

Estrutura esperada:
- Aba Beneficiarios: Lista de cedentes com campo 'id' como chave
- Aba Titulos: Lista de títulos com 'beneficiario_id' como FK

Gera uma remessa por beneficiário.
"""

from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import List, Tuple, Optional, Dict
import io

from cnab_parser.models import Beneficiario, Pagador, Titulo, Remessa
from cnab_parser.exceptions import PlanilhaInvalida, LinhaInvalida


class ErroImportacao:
    """Representa um erro de importação."""
    
    def __init__(self, codigo: str, mensagem: str, linha: int = None, aba: str = None):
        self.codigo = codigo
        self.mensagem = mensagem
        self.linha = linha
        self.aba = aba
    
    def __str__(self):
        loc = ""
        if self.aba:
            loc += f"[{self.aba}]"
        if self.linha:
            loc += f" Linha {self.linha}:"
        return f"{loc} {self.codigo} - {self.mensagem}".strip()


class ImportadorExcel:
    """Importa dados de planilha Excel para gerar remessas."""
    
    def __init__(self):
        self.erros: List[ErroImportacao] = []
        self.avisos: List[str] = []
        self.beneficiarios: Dict[str, Beneficiario] = {}
    
    def importar(self, arquivo) -> Tuple[List[Remessa], List[ErroImportacao]]:
        """
        Importa planilha e cria lista de Remessas (uma por beneficiário).
        
        Args:
            arquivo: Caminho do arquivo, bytes ou file-like
            
        Returns:
            Tupla (lista de Remessa, lista de erros)
        """
        try:
            import openpyxl
        except ImportError:
            return [], [ErroImportacao("IMPORT_ERROR", "Biblioteca openpyxl não instalada")]
        
        self.erros = []
        self.avisos = []
        self.beneficiarios = {}
        
        # Abrir arquivo
        try:
            if isinstance(arquivo, bytes):
                wb = openpyxl.load_workbook(io.BytesIO(arquivo))
            elif hasattr(arquivo, 'read'):
                wb = openpyxl.load_workbook(arquivo)
            else:
                wb = openpyxl.load_workbook(arquivo)
        except Exception as e:
            return [], [ErroImportacao("ARQUIVO_INVALIDO", f"Erro ao abrir: {str(e)}")]
        
        # Carregar beneficiários
        self._carregar_beneficiarios(wb)
        
        if not self.beneficiarios:
            if not self.erros:
                self.erros.append(ErroImportacao("SEM_BENEFICIARIOS", "Nenhum beneficiário válido encontrado", aba="Beneficiarios"))
            return [], self.erros
        
        # Carregar títulos agrupados por beneficiário
        titulos_por_benef = self._carregar_titulos(wb)
        
        if not titulos_por_benef:
            if not self.erros:
                self.erros.append(ErroImportacao("SEM_TITULOS", "Nenhum título válido encontrado", aba="Titulos"))
            return [], self.erros
        
        # Criar remessas
        remessas = []
        for benef_id, titulos in titulos_por_benef.items():
            if benef_id in self.beneficiarios and titulos:
                remessa = Remessa(
                    beneficiario=self.beneficiarios[benef_id],
                    titulos=titulos,
                    layout=240
                )
                remessas.append(remessa)
        
        return remessas, self.erros
    
    def _encontrar_aba(self, wb, nomes_possiveis: List[str]):
        """Encontra aba por lista de nomes possíveis."""
        for nome in nomes_possiveis:
            if nome in wb.sheetnames:
                return wb[nome]
        return None
    
    def _mapear_colunas(self, cabecalho: List[str], mapeamento: Dict[str, List[str]]) -> Dict[str, int]:
        """Mapeia colunas do cabeçalho para índices."""
        resultado = {}
        cabecalho_lower = [str(c).lower().strip().replace(' ', '_') if c else '' for c in cabecalho]
        
        for campo, aliases in mapeamento.items():
            for i, col in enumerate(cabecalho_lower):
                if col in aliases:
                    resultado[campo] = i
                    break
        
        return resultado
    
    def _carregar_beneficiarios(self, wb):
        """Carrega beneficiários da planilha."""
        aba = self._encontrar_aba(wb, ['Beneficiarios', 'Beneficiário', 'beneficiarios', 'Cedentes', 'cedentes'])
        
        if not aba:
            self.erros.append(ErroImportacao("ABA_NAO_ENCONTRADA", "Aba 'Beneficiarios' não encontrada"))
            return
        
        # Encontrar linha do header
        header_row = None
        for row_idx, row in enumerate(aba.iter_rows(min_row=1, max_row=10, values_only=True), start=1):
            row_lower = [str(c).lower().strip() if c else '' for c in row]
            if 'id' in row_lower or 'cpf_cnpj' in row_lower:
                header_row = row_idx
                cabecalho = list(row)
                break
        
        if not header_row:
            self.erros.append(ErroImportacao("HEADER_NAO_ENCONTRADO", "Cabeçalho não encontrado", aba="Beneficiarios"))
            return
        
        # Mapear colunas
        mapa = {
            'id': ['id', 'codigo', 'cod', 'identificador'],
            'cpf_cnpj': ['cpf_cnpj', 'cnpj', 'cpf', 'documento'],
            'nome': ['nome', 'razao_social', 'razão_social', 'empresa'],
            'banco': ['banco', 'cod_banco', 'codigo_banco'],
            'agencia': ['agencia', 'agência', 'ag'],
            'conta': ['conta', 'conta_corrente', 'cc'],
            'convenio': ['convenio', 'convênio', 'cod_convenio'],
            'carteira': ['carteira', 'cod_carteira'],
        }
        
        colunas = self._mapear_colunas(cabecalho, mapa)
        
        # Validar colunas obrigatórias
        obrigatorias = ['cpf_cnpj', 'nome', 'banco', 'agencia', 'conta', 'convenio', 'carteira']
        faltando = [c for c in obrigatorias if c not in colunas]
        if faltando:
            self.erros.append(ErroImportacao("COLUNAS_FALTANDO", f"Colunas obrigatórias: {', '.join(faltando)}", aba="Beneficiarios"))
            return
        
        tem_id = 'id' in colunas
        
        # Ler dados
        for row_idx, row in enumerate(aba.iter_rows(min_row=header_row+1, values_only=True), start=header_row+1):
            if not any(row):
                continue
            
            def get_val(campo):
                if campo in colunas:
                    val = row[colunas[campo]]
                    return str(val).strip() if val is not None else ''
                return ''
            
            # Ignorar linhas que parecem ser notas ou texto
            cpf_cnpj_val = get_val('cpf_cnpj')
            if not cpf_cnpj_val or len(cpf_cnpj_val) < 5:
                continue
            
            # Se o campo cpf_cnpj tem letras (exceto X usado em alguns casos), provavelmente é nota
            cpf_cnpj_limpo = ''.join(c for c in cpf_cnpj_val if c.isdigit())
            if len(cpf_cnpj_limpo) < 8:
                continue
            
            if tem_id:
                benef_id = get_val('id')
            else:
                benef_id = f"BENEF_{row_idx - header_row}"
            
            if not benef_id:
                benef_id = f"BENEF_{row_idx - header_row}"
            
            if benef_id in self.beneficiarios:
                self.erros.append(ErroImportacao("ID_DUPLICADO", f"ID '{benef_id}' duplicado", linha=row_idx, aba="Beneficiarios"))
                continue
            
            try:
                beneficiario = Beneficiario(
                    cpf_cnpj=get_val('cpf_cnpj'),
                    nome=get_val('nome'),
                    banco=get_val('banco'),
                    agencia=get_val('agencia'),
                    conta=get_val('conta'),
                    convenio=get_val('convenio'),
                    carteira=get_val('carteira'),
                )
                
                erros_val = beneficiario.validar()
                if erros_val:
                    for e in erros_val:
                        self.erros.append(ErroImportacao("VALIDACAO", e, linha=row_idx, aba="Beneficiarios"))
                    continue
                
                self.beneficiarios[benef_id] = beneficiario
                
            except Exception as e:
                self.erros.append(ErroImportacao("ERRO_PROCESSAMENTO", str(e), linha=row_idx, aba="Beneficiarios"))
    
    def _carregar_titulos(self, wb) -> Dict[str, List[Titulo]]:
        """Carrega títulos agrupados por beneficiário."""
        aba = self._encontrar_aba(wb, ['Titulos', 'Títulos', 'titulos', 'Boletos', 'boletos'])
        
        if not aba:
            self.erros.append(ErroImportacao("ABA_NAO_ENCONTRADA", "Aba 'Titulos' não encontrada"))
            return {}
        
        # Encontrar header
        header_row = None
        for row_idx, row in enumerate(aba.iter_rows(min_row=1, max_row=10, values_only=True), start=1):
            row_lower = [str(c).lower().strip() if c else '' for c in row]
            if 'nosso_numero' in row_lower or 'valor' in row_lower:
                header_row = row_idx
                cabecalho = list(row)
                break
        
        if not header_row:
            self.erros.append(ErroImportacao("HEADER_NAO_ENCONTRADO", "Cabeçalho não encontrado", aba="Titulos"))
            return {}
        
        mapa = {
            'beneficiario_id': ['beneficiario_id', 'beneficiário_id', 'cedente_id', 'id_beneficiario'],
            'nosso_numero': ['nosso_numero', 'nosso_número', 'nossonumero'],
            'seu_numero': ['seu_numero', 'seu_número', 'seunumero', 'numero_documento'],
            'valor': ['valor', 'valor_titulo', 'vlr'],
            'vencimento': ['vencimento', 'data_vencimento', 'dt_vencimento'],
            'cpf_cnpj': ['cpf_cnpj', 'cpf_cnpj_pagador', 'documento', 'documento_pagador'],
            'nome': ['nome', 'nome_pagador', 'pagador', 'sacado'],
            'endereco': ['endereco', 'endereço', 'endereco_pagador'],
            'bairro': ['bairro', 'bairro_pagador'],
            'cep': ['cep', 'cep_pagador'],
            'cidade': ['cidade', 'cidade_pagador'],
            'uf': ['uf', 'uf_pagador', 'estado'],
            'multa': ['multa', 'multa_perc', 'multa_percentual'],
            'juros': ['juros', 'juros_perc', 'juros_mora'],
        }
        
        colunas = self._mapear_colunas(cabecalho, mapa)
        
        obrigatorias = ['nosso_numero', 'valor', 'vencimento', 'cpf_cnpj', 'nome', 'endereco', 'cep', 'cidade', 'uf']
        faltando = [c for c in obrigatorias if c not in colunas]
        if faltando:
            self.erros.append(ErroImportacao("COLUNAS_FALTANDO", f"Colunas obrigatórias: {', '.join(faltando)}", aba="Titulos"))
            return {}
        
        tem_benef_id = 'beneficiario_id' in colunas
        benef_padrao = list(self.beneficiarios.keys())[0] if len(self.beneficiarios) == 1 else None
        
        if not tem_benef_id and not benef_padrao:
            self.erros.append(ErroImportacao("COLUNA_FK_OBRIGATORIA", "Coluna 'beneficiario_id' obrigatória quando há múltiplos beneficiários", aba="Titulos"))
            return {}
        
        nossos_numeros: Dict[str, set] = {}
        titulos_por_benef: Dict[str, List[Titulo]] = {}
        
        for row_idx, row in enumerate(aba.iter_rows(min_row=header_row+1, values_only=True), start=header_row+1):
            if not any(row):
                continue
            
            def get_val(campo, default=''):
                if campo in colunas:
                    val = row[colunas[campo]]
                    return val if val is not None else default
                return default
            
            # Verificar se parece ser linha de dados
            nosso_num_check = str(get_val('nosso_numero')).strip()
            valor_check = get_val('valor')
            
            # Se nosso_numero vazio ou muito longo (provavelmente texto), pular
            if not nosso_num_check or len(nosso_num_check) > 25:
                continue
            
            # Se valor não parece número, pular
            try:
                if isinstance(valor_check, str):
                    valor_check = valor_check.replace('R$', '').replace('.', '').replace(',', '.').strip()
                    if not valor_check:
                        continue
                float(valor_check)
            except (ValueError, TypeError):
                continue
            
            if tem_benef_id:
                benef_id = str(get_val('beneficiario_id')).strip()
            else:
                benef_id = benef_padrao
            
            if not benef_id:
                self.erros.append(ErroImportacao("BENEF_NAO_INFORMADO", "beneficiario_id não informado", linha=row_idx, aba="Titulos"))
                continue
            
            if benef_id not in self.beneficiarios:
                self.erros.append(ErroImportacao("BENEF_NAO_ENCONTRADO", f"Beneficiário '{benef_id}' não existe na aba Beneficiarios", linha=row_idx, aba="Titulos"))
                continue
            
            erros_linha = []
            
            nosso_numero = str(get_val('nosso_numero')).strip()
            if not nosso_numero:
                erros_linha.append("nosso_numero obrigatório")
            else:
                if benef_id not in nossos_numeros:
                    nossos_numeros[benef_id] = set()
                if nosso_numero in nossos_numeros[benef_id]:
                    erros_linha.append(f"nosso_numero '{nosso_numero}' duplicado para este beneficiário")
                else:
                    nossos_numeros[benef_id].add(nosso_numero)
            
            valor_raw = get_val('valor', 0)
            try:
                if isinstance(valor_raw, str):
                    valor_raw = valor_raw.replace('R$', '').replace('.', '').replace(',', '.').strip()
                valor = Decimal(str(valor_raw))
                if valor <= 0:
                    erros_linha.append("valor deve ser maior que zero")
            except (InvalidOperation, ValueError):
                erros_linha.append("valor inválido")
                valor = Decimal('0')
            
            venc_raw = get_val('vencimento')
            vencimento = None
            try:
                if isinstance(venc_raw, datetime):
                    vencimento = venc_raw.date()
                elif isinstance(venc_raw, date):
                    vencimento = venc_raw
                elif isinstance(venc_raw, str) and venc_raw.strip():
                    for fmt in ['%d/%m/%Y', '%Y-%m-%d', '%d-%m-%Y', '%d.%m.%Y']:
                        try:
                            vencimento = datetime.strptime(venc_raw.strip(), fmt).date()
                            break
                        except ValueError:
                            continue
                    if not vencimento:
                        erros_linha.append("vencimento: use formato DD/MM/AAAA")
                else:
                    erros_linha.append("vencimento obrigatório")
            except Exception:
                erros_linha.append("vencimento inválido")
            
            if not vencimento:
                vencimento = date.today()
            
            cpf_cnpj_pag = str(get_val('cpf_cnpj')).strip()
            nome_pag = str(get_val('nome')).strip()
            endereco_pag = str(get_val('endereco')).strip()
            bairro_pag = str(get_val('bairro')).strip()
            cep_pag = str(get_val('cep')).strip()
            cidade_pag = str(get_val('cidade')).strip()
            uf_pag = str(get_val('uf')).strip().upper()
            
            if not cpf_cnpj_pag:
                erros_linha.append("cpf_cnpj obrigatório")
            if not nome_pag:
                erros_linha.append("nome obrigatório")
            if not endereco_pag:
                erros_linha.append("endereco obrigatório")
            if not cep_pag:
                erros_linha.append("cep obrigatório")
            if not cidade_pag:
                erros_linha.append("cidade obrigatória")
            if not uf_pag:
                erros_linha.append("uf obrigatória")
            
            if erros_linha:
                self.erros.append(ErroImportacao("VALIDACAO", "; ".join(erros_linha), linha=row_idx, aba="Titulos"))
                continue
            
            try:
                pagador = Pagador(
                    cpf_cnpj=cpf_cnpj_pag,
                    nome=nome_pag,
                    endereco=endereco_pag,
                    bairro=bairro_pag,
                    cep=cep_pag,
                    cidade=cidade_pag,
                    uf=uf_pag,
                )
                
                erros_pag = pagador.validar()
                if erros_pag:
                    self.erros.append(ErroImportacao("VALIDACAO", "; ".join(erros_pag), linha=row_idx, aba="Titulos"))
                    continue
                
                titulo = Titulo(
                    nosso_numero=nosso_numero,
                    seu_numero=str(get_val('seu_numero')).strip(),
                    valor=valor,
                    vencimento=vencimento,
                    pagador=pagador,
                )
                
                multa = get_val('multa', 0)
                if multa:
                    try:
                        titulo.multa = Decimal(str(multa).replace(',', '.'))
                    except:
                        pass
                
                juros = get_val('juros', 0)
                if juros:
                    try:
                        titulo.juros_mora = Decimal(str(juros).replace(',', '.'))
                    except:
                        pass
                
                if benef_id not in titulos_por_benef:
                    titulos_por_benef[benef_id] = []
                titulos_por_benef[benef_id].append(titulo)
                
            except Exception as e:
                self.erros.append(ErroImportacao("ERRO_PROCESSAMENTO", str(e), linha=row_idx, aba="Titulos"))
        
        return titulos_por_benef


def importar_excel(arquivo) -> Tuple[List[Remessa], List[ErroImportacao]]:
    """
    Importa Excel e retorna lista de remessas (uma por beneficiário).
    """
    importador = ImportadorExcel()
    return importador.importar(arquivo)


def importar_excel_simples(arquivo) -> Tuple[Optional[Remessa], List[str]]:
    """
    Versão simplificada - retorna primeira remessa.
    Mantida para compatibilidade com código existente.
    """
    remessas, erros = importar_excel(arquivo)
    erros_str = [str(e) for e in erros]
    
    if remessas:
        return remessas[0], erros_str
    return None, erros_str
