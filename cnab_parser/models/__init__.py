# -*- coding: utf-8 -*-
"""
Modelos de dados do CNAB Parser.

Classes:
    - Pagador: Dados do pagador (sacado)
    - Beneficiario: Dados do beneficiário (cedente)
    - Titulo: Título de cobrança
    - Remessa: Arquivo de remessa
    - Retorno: Arquivo de retorno processado
"""

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from typing import Optional, List

from cnab_parser.validators.documentos import validar_cpf_cnpj, formatar_cpf_cnpj


# =============================================================================
# PAGADOR
# =============================================================================

@dataclass
class Pagador:
    """Representa o pagador (sacado) de um título."""
    
    cpf_cnpj: str
    nome: str
    endereco: str
    cep: str
    cidade: str
    uf: str
    bairro: str = ""
    email: Optional[str] = None
    
    def __post_init__(self):
        self.cpf_cnpj = ''.join(filter(str.isdigit, self.cpf_cnpj))
        self.cep = ''.join(filter(str.isdigit, self.cep))
        self.uf = self.uf.upper().strip()[:2]
        self.nome = self.nome.strip()[:40]
        self.endereco = self.endereco.strip()[:40]
        self.bairro = self.bairro.strip()[:15]
        self.cidade = self.cidade.strip()[:15]
    
    @property
    def tipo_inscricao(self) -> str:
        return '1' if len(self.cpf_cnpj) == 11 else '2'
    
    @property
    def cpf_cnpj_formatado(self) -> str:
        return formatar_cpf_cnpj(self.cpf_cnpj)
    
    def validar(self) -> List[str]:
        erros = []
        valido, msg = validar_cpf_cnpj(self.cpf_cnpj)
        if not valido:
            erros.append(msg)
        if not self.nome:
            erros.append("Nome do pagador é obrigatório")
        if not self.endereco:
            erros.append("Endereço do pagador é obrigatório")
        if len(self.cep) != 8:
            erros.append(f"CEP deve ter 8 dígitos (encontrado: {len(self.cep)})")
        if not self.cidade:
            erros.append("Cidade do pagador é obrigatória")
        ufs = ['AC','AL','AP','AM','BA','CE','DF','ES','GO','MA','MT','MS',
               'MG','PA','PB','PR','PE','PI','RJ','RN','RS','RO','RR','SC','SP','SE','TO']
        if self.uf not in ufs:
            erros.append(f"UF inválida: {self.uf}")
        return erros
    
    def to_dict(self) -> dict:
        return {
            'cpf_cnpj': self.cpf_cnpj,
            'cpf_cnpj_formatado': self.cpf_cnpj_formatado,
            'tipo_inscricao': self.tipo_inscricao,
            'nome': self.nome,
            'endereco': self.endereco,
            'bairro': self.bairro,
            'cep': self.cep,
            'cidade': self.cidade,
            'uf': self.uf,
            'email': self.email
        }


# =============================================================================
# BENEFICIÁRIO
# =============================================================================

BANCOS = {
    '001': 'Banco do Brasil', '033': 'Santander', '104': 'Caixa Econômica Federal',
    '237': 'Bradesco', '341': 'Itaú', '748': 'Sicredi', '756': 'Sicoob', '136': 'Unicred',
}

@dataclass
class Beneficiario:
    """Representa o beneficiário (cedente) dos títulos."""
    
    cpf_cnpj: str
    nome: str
    banco: str
    agencia: str
    conta: str
    convenio: str
    carteira: str
    agencia_dv: str = ""
    conta_dv: str = ""
    variacao_carteira: str = ""
    codigo_beneficiario: str = ""
    
    def __post_init__(self):
        self.cpf_cnpj = ''.join(filter(str.isdigit, self.cpf_cnpj))
        self.banco = ''.join(filter(str.isdigit, self.banco)).zfill(3)
        
        # Separar DV da agência
        ag = self.agencia.replace('-', '').replace('.', '').strip()
        if len(ag) > 4 and not self.agencia_dv:
            self.agencia = ag[:-1]
            self.agencia_dv = ag[-1]
        else:
            self.agencia = ''.join(filter(str.isdigit, ag))
        
        # Separar DV da conta
        ct = self.conta.replace('-', '').replace('.', '').strip()
        if not self.conta_dv and len(ct) > 5:
            self.conta = ct[:-1]
            self.conta_dv = ct[-1]
        else:
            self.conta = ct
        
        self.nome = self.nome.strip()[:30]
    
    @property
    def tipo_inscricao(self) -> str:
        return '1' if len(self.cpf_cnpj) == 11 else '2'
    
    @property
    def banco_nome(self) -> str:
        return BANCOS.get(self.banco, f'Banco {self.banco}')
    
    def validar(self) -> List[str]:
        erros = []
        valido, msg = validar_cpf_cnpj(self.cpf_cnpj)
        if not valido:
            erros.append(f"Beneficiário: {msg}")
        if not self.nome:
            erros.append("Nome do beneficiário é obrigatório")
        if self.banco not in BANCOS:
            erros.append(f"Banco {self.banco} não suportado")
        if not self.agencia:
            erros.append("Agência é obrigatória")
        if not self.conta:
            erros.append("Conta é obrigatória")
        if not self.convenio:
            erros.append("Convênio é obrigatório")
        if not self.carteira:
            erros.append("Carteira é obrigatória")
        return erros
    
    def to_dict(self) -> dict:
        return {
            'cpf_cnpj': self.cpf_cnpj,
            'nome': self.nome,
            'banco': self.banco,
            'banco_nome': self.banco_nome,
            'agencia': self.agencia,
            'agencia_dv': self.agencia_dv,
            'conta': self.conta,
            'conta_dv': self.conta_dv,
            'convenio': self.convenio,
            'carteira': self.carteira,
        }


# =============================================================================
# TÍTULO
# =============================================================================

@dataclass
class Titulo:
    """Representa um título de cobrança (boleto)."""
    
    nosso_numero: str
    valor: Decimal
    vencimento: date
    pagador: Pagador
    seu_numero: str = ""
    especie: str = "DM"
    aceite: str = "N"
    data_emissao: Optional[date] = None
    juros_mora: Decimal = field(default_factory=lambda: Decimal("0"))
    multa: Decimal = field(default_factory=lambda: Decimal("0"))
    desconto_valor: Decimal = field(default_factory=lambda: Decimal("0"))
    desconto_data: Optional[date] = None
    instrucao1: str = ""
    instrucao2: str = ""
    mensagem: str = ""
    
    # Campos de retorno
    valor_pago: Decimal = field(default_factory=lambda: Decimal("0"))
    data_credito: Optional[date] = None
    ocorrencia_codigo: str = ""
    ocorrencia_descricao: str = ""
    status: str = ""
    erros: List[str] = field(default_factory=list)
    tarifa: Decimal = field(default_factory=lambda: Decimal("0"))
    
    def __post_init__(self):
        if isinstance(self.valor, (int, float, str)):
            self.valor = Decimal(str(self.valor))
        if isinstance(self.vencimento, str):
            self.vencimento = self._parse_date(self.vencimento)
        if self.data_emissao is None:
            self.data_emissao = date.today()
        elif isinstance(self.data_emissao, str):
            self.data_emissao = self._parse_date(self.data_emissao)
        
        self.nosso_numero = str(self.nosso_numero).strip()
        self.seu_numero = str(self.seu_numero).strip()[:15]
    
    @staticmethod
    def _parse_date(date_str: str) -> date:
        for fmt in ['%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y', '%d%m%Y']:
            try:
                return datetime.strptime(date_str.strip(), fmt).date()
            except ValueError:
                continue
        raise ValueError(f"Formato de data inválido: {date_str}")
    
    @property
    def valor_centavos(self) -> int:
        return int(self.valor * 100)
    
    def validar(self) -> List[str]:
        erros = []
        if not self.nosso_numero:
            erros.append("Nosso número é obrigatório")
        if self.valor <= 0:
            erros.append(f"Valor deve ser maior que zero")
        if not self.vencimento:
            erros.append("Data de vencimento é obrigatória")
        if self.pagador:
            erros.extend(self.pagador.validar())
        else:
            erros.append("Dados do pagador são obrigatórios")
        return erros
    
    def to_dict(self) -> dict:
        return {
            'nosso_numero': self.nosso_numero,
            'seu_numero': self.seu_numero,
            'valor': float(self.valor),
            'vencimento': self.vencimento.isoformat() if self.vencimento else None,
            'data_emissao': self.data_emissao.isoformat() if self.data_emissao else None,
            'pagador': self.pagador.to_dict() if self.pagador else None,
            'valor_pago': float(self.valor_pago),
            'data_credito': self.data_credito.isoformat() if self.data_credito else None,
            'ocorrencia_codigo': self.ocorrencia_codigo,
            'ocorrencia_descricao': self.ocorrencia_descricao,
            'status': self.status,
            'erros': self.erros,
        }


# =============================================================================
# REMESSA
# =============================================================================

@dataclass
class Remessa:
    """Representa um arquivo de remessa completo."""
    
    beneficiario: Beneficiario
    titulos: List[Titulo]
    layout: int = 240
    sequencial: int = 1
    data_geracao: Optional[date] = None
    hora_geracao: Optional[str] = None
    
    def __post_init__(self):
        if self.data_geracao is None:
            self.data_geracao = date.today()
        if self.hora_geracao is None:
            self.hora_geracao = datetime.now().strftime("%H%M%S")
    
    @property
    def quantidade_titulos(self) -> int:
        return len(self.titulos)
    
    @property
    def valor_total(self) -> Decimal:
        return sum(t.valor for t in self.titulos)
    
    def validar(self) -> dict:
        erros = []
        erros.extend([f"Beneficiário: {e}" for e in self.beneficiario.validar()])
        
        if not self.titulos:
            erros.append("Remessa deve conter pelo menos um título")
        else:
            nossos = set()
            for i, t in enumerate(self.titulos, 1):
                for e in t.validar():
                    erros.append(f"Título {i}: {e}")
                if t.nosso_numero in nossos:
                    erros.append(f"Título {i}: Nosso número duplicado ({t.nosso_numero})")
                nossos.add(t.nosso_numero)
        
        return {'valido': len(erros) == 0, 'erros': erros}
    
    def to_dict(self) -> dict:
        return {
            'beneficiario': self.beneficiario.to_dict(),
            'titulos': [t.to_dict() for t in self.titulos],
            'layout': self.layout,
            'sequencial': self.sequencial,
            'quantidade_titulos': self.quantidade_titulos,
            'valor_total': float(self.valor_total),
        }


# =============================================================================
# RETORNO
# =============================================================================

@dataclass
class Retorno:
    """Representa um arquivo de retorno processado."""
    
    nome_arquivo: str = ""
    banco: str = ""
    banco_nome: str = ""
    layout: str = ""
    data_geracao: Optional[date] = None
    sequencial: str = ""
    nome_empresa: str = ""
    titulos: List[Titulo] = field(default_factory=list)
    
    def resumo_por_status(self) -> dict:
        resumo = {
            'total_registros': len(self.titulos),
            'valor_total': float(sum(t.valor for t in self.titulos)),
            'liquidados': {'quantidade': 0, 'valor': 0.0},
            'rejeitados': {'quantidade': 0, 'valor': 0.0},
            'entradas': {'quantidade': 0, 'valor': 0.0},
            'baixas': {'quantidade': 0, 'valor': 0.0},
        }
        
        for t in self.titulos:
            cat = {'liquidado': 'liquidados', 'rejeitado': 'rejeitados',
                   'entrada': 'entradas', 'baixa': 'baixas'}.get(t.status)
            if cat:
                resumo[cat]['quantidade'] += 1
                resumo[cat]['valor'] += float(t.valor_pago if cat == 'liquidados' else t.valor)
        
        return resumo
    
    def to_dict(self) -> dict:
        return {
            'sucesso': True,
            'arquivo': {
                'nome': self.nome_arquivo,
                'banco': self.banco,
                'banco_nome': self.banco_nome,
                'layout': self.layout,
                'data_geracao': self.data_geracao.isoformat() if self.data_geracao else None,
                'sequencial': self.sequencial,
                'nome_empresa': self.nome_empresa,
            },
            'resumo': self.resumo_por_status(),
            'registros': [t.to_dict() for t in self.titulos],
        }
