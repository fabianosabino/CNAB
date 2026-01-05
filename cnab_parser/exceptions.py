# -*- coding: utf-8 -*-
"""
Exceções customizadas para o CNAB Parser.
"""

from typing import Optional, List


class CNABError(Exception):
    """Exceção base para todos os erros do CNAB Parser."""
    
    def __init__(self, mensagem: str, detalhes: Optional[dict] = None):
        self.mensagem = mensagem
        self.detalhes = detalhes or {}
        super().__init__(self.mensagem)
    
    def to_dict(self) -> dict:
        return {
            'erro': self.__class__.__name__,
            'mensagem': self.mensagem,
            'detalhes': self.detalhes
        }


class ParserError(CNABError):
    """Erros durante o parsing de arquivos."""
    pass


class LayoutNaoSuportado(ParserError):
    """Layout CNAB não suportado."""
    
    def __init__(self, layout: str, banco: Optional[str] = None):
        detalhes = {'layout': layout}
        if banco:
            detalhes['banco'] = banco
        super().__init__(
            f"Layout '{layout}' não suportado" + (f" para o banco {banco}" if banco else ""),
            detalhes
        )


class ArquivoInvalido(ParserError):
    """Arquivo não é um CNAB válido."""
    
    def __init__(self, motivo: str, linha: Optional[int] = None):
        detalhes = {'motivo': motivo}
        if linha:
            detalhes['linha'] = linha
        super().__init__(
            f"Arquivo inválido: {motivo}" + (f" (linha {linha})" if linha else ""),
            detalhes
        )


class ValidacaoError(CNABError):
    """Erros de validação de dados."""
    
    def __init__(self, mensagem: str, campo: Optional[str] = None, valor: Optional[str] = None):
        detalhes = {}
        if campo:
            detalhes['campo'] = campo
        if valor:
            detalhes['valor'] = valor
        super().__init__(mensagem, detalhes)


class CampoObrigatorioFaltando(ValidacaoError):
    """Campo obrigatório não preenchido."""
    
    def __init__(self, campo: str, linha: Optional[int] = None):
        msg = f"Campo obrigatório '{campo}' não preenchido"
        if linha:
            msg += f" (linha {linha})"
        super().__init__(msg, campo=campo)
        if linha:
            self.detalhes['linha'] = linha


class CPFInvalido(ValidacaoError):
    """CPF inválido."""
    def __init__(self, cpf: str):
        super().__init__(f"CPF inválido: {cpf}", campo='cpf', valor=cpf)


class CNPJInvalido(ValidacaoError):
    """CNPJ inválido."""
    def __init__(self, cnpj: str):
        super().__init__(f"CNPJ inválido: {cnpj}", campo='cnpj', valor=cnpj)


class DataInvalida(ValidacaoError):
    """Data inválida."""
    def __init__(self, data: str, motivo: str = "formato inválido"):
        super().__init__(f"Data inválida ({motivo}): {data}", campo='data', valor=data)


class ValorInvalido(ValidacaoError):
    """Valor monetário inválido."""
    def __init__(self, valor: str, motivo: str = "deve ser maior que zero"):
        super().__init__(f"Valor inválido ({motivo}): {valor}", campo='valor', valor=valor)


class GeracaoError(CNABError):
    """Erros durante a geração de arquivos."""
    pass


class DadosInsuficientes(GeracaoError):
    """Dados insuficientes para gerar o arquivo."""
    def __init__(self, campos_faltando: List[str]):
        super().__init__(
            f"Dados insuficientes. Campos faltando: {', '.join(campos_faltando)}",
            {'campos_faltando': campos_faltando}
        )


class BancoNaoSuportado(GeracaoError):
    """Banco não suportado para geração."""
    def __init__(self, banco: str):
        super().__init__(f"Banco '{banco}' não suportado para geração", {'banco': banco})


class ImportacaoError(CNABError):
    """Erros durante importação de dados."""
    pass


class PlanilhaInvalida(ImportacaoError):
    """Planilha Excel com formato inválido."""
    def __init__(self, motivo: str, aba: Optional[str] = None):
        detalhes = {'motivo': motivo}
        if aba:
            detalhes['aba'] = aba
        super().__init__(
            f"Planilha inválida: {motivo}" + (f" (aba '{aba}')" if aba else ""),
            detalhes
        )


class LinhaInvalida(ImportacaoError):
    """Linha da planilha com dados inválidos."""
    def __init__(self, linha: int, erros: List[str]):
        super().__init__(
            f"Linha {linha} com erros: {'; '.join(erros)}",
            {'linha': linha, 'erros': erros}
        )
