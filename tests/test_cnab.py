# -*- coding: utf-8 -*-
"""
Testes unitários do CNAB Parser.

Execute: python -m pytest tests/ -v
"""

import pytest
from datetime import date
from decimal import Decimal

from cnab_parser.validators import validar_cpf, validar_cnpj, validar_cpf_cnpj, formatar_cpf_cnpj
from cnab_parser.models import Pagador, Beneficiario, Titulo, Remessa
from cnab_parser.parsers import detectar_layout


# =============================================================================
# TESTES DE VALIDADORES
# =============================================================================

class TestValidadorCPF:
    """Testes de validação de CPF."""
    
    def test_cpf_valido(self):
        valido, _ = validar_cpf('52998224725')
        assert valido is True
    
    def test_cpf_invalido_digito(self):
        valido, _ = validar_cpf('52998224720')
        assert valido is False
    
    def test_cpf_sequencia_repetida(self):
        valido, _ = validar_cpf('11111111111')
        assert valido is False
    
    def test_cpf_tamanho_errado(self):
        valido, _ = validar_cpf('1234567890')
        assert valido is False
    
    def test_cpf_com_mascara(self):
        valido, _ = validar_cpf('529.982.247-25')
        assert valido is True


class TestValidadorCNPJ:
    """Testes de validação de CNPJ."""
    
    def test_cnpj_valido(self):
        valido, _ = validar_cnpj('11222333000181')
        assert valido is True
    
    def test_cnpj_invalido_digito(self):
        valido, _ = validar_cnpj('11222333000100')
        assert valido is False
    
    def test_cnpj_sequencia_repetida(self):
        valido, _ = validar_cnpj('11111111111111')
        assert valido is False
    
    def test_cnpj_com_mascara(self):
        valido, _ = validar_cnpj('11.222.333/0001-81')
        assert valido is True


class TestValidadorCPFCNPJ:
    """Testes de validação automática CPF/CNPJ."""
    
    def test_detecta_cpf(self):
        valido, msg = validar_cpf_cnpj('52998224725')
        assert valido is True
    
    def test_detecta_cnpj(self):
        valido, msg = validar_cpf_cnpj('11222333000181')
        assert valido is True
    
    def test_tamanho_invalido(self):
        valido, msg = validar_cpf_cnpj('12345')
        assert valido is False


class TestFormatadores:
    """Testes de formatação de documentos."""
    
    def test_formatar_cpf(self):
        assert formatar_cpf_cnpj('52998224725') == '529.982.247-25'
    
    def test_formatar_cnpj(self):
        assert formatar_cpf_cnpj('11222333000181') == '11.222.333/0001-81'


# =============================================================================
# TESTES DE MODELOS
# =============================================================================

class TestPagador:
    """Testes do modelo Pagador."""
    
    def test_criar_pagador(self):
        p = Pagador(
            cpf_cnpj='529.982.247-25',
            nome='João Silva',
            endereco='Rua Teste, 100',
            cep='01234-567',
            cidade='São Paulo',
            uf='SP'
        )
        assert p.cpf_cnpj == '52998224725'
        assert p.cep == '01234567'
        assert p.uf == 'SP'
    
    def test_tipo_inscricao_cpf(self):
        p = Pagador(
            cpf_cnpj='52998224725',
            nome='Teste',
            endereco='Rua',
            cep='12345678',
            cidade='Cidade',
            uf='SP'
        )
        assert p.tipo_inscricao == '1'
    
    def test_tipo_inscricao_cnpj(self):
        p = Pagador(
            cpf_cnpj='11222333000181',
            nome='Empresa',
            endereco='Rua',
            cep='12345678',
            cidade='Cidade',
            uf='SP'
        )
        assert p.tipo_inscricao == '2'
    
    def test_validar_pagador_valido(self):
        p = Pagador(
            cpf_cnpj='52998224725',
            nome='João Silva',
            endereco='Rua Teste, 100',
            cep='01234567',
            cidade='São Paulo',
            uf='SP'
        )
        erros = p.validar()
        assert len(erros) == 0
    
    def test_validar_pagador_cpf_invalido(self):
        p = Pagador(
            cpf_cnpj='12345678901',
            nome='João Silva',
            endereco='Rua Teste, 100',
            cep='01234567',
            cidade='São Paulo',
            uf='SP'
        )
        erros = p.validar()
        assert len(erros) > 0


class TestBeneficiario:
    """Testes do modelo Beneficiario."""
    
    def test_criar_beneficiario(self):
        b = Beneficiario(
            cpf_cnpj='11.222.333/0001-81',
            nome='Empresa Teste',
            banco='001',
            agencia='1234-5',
            conta='12345-6',
            convenio='1234567',
            carteira='17'
        )
        assert b.cpf_cnpj == '11222333000181'
        assert b.banco == '001'
    
    def test_banco_nome(self):
        b = Beneficiario(
            cpf_cnpj='11222333000181',
            nome='Teste',
            banco='001',
            agencia='1234',
            conta='12345',
            convenio='123',
            carteira='17'
        )
        assert b.banco_nome == 'Banco do Brasil'


class TestTitulo:
    """Testes do modelo Titulo."""
    
    def test_criar_titulo(self):
        pagador = Pagador(
            cpf_cnpj='52998224725',
            nome='João',
            endereco='Rua',
            cep='12345678',
            cidade='SP',
            uf='SP'
        )
        t = Titulo(
            nosso_numero='12345',
            valor=Decimal('100.50'),
            vencimento=date(2026, 1, 15),
            pagador=pagador
        )
        assert t.valor == Decimal('100.50')
        assert t.valor_centavos == 10050
    
    def test_valor_string(self):
        pagador = Pagador(
            cpf_cnpj='52998224725',
            nome='João',
            endereco='Rua',
            cep='12345678',
            cidade='SP',
            uf='SP'
        )
        t = Titulo(
            nosso_numero='12345',
            valor='200.75',
            vencimento=date(2026, 1, 15),
            pagador=pagador
        )
        assert t.valor == Decimal('200.75')


class TestRemessa:
    """Testes do modelo Remessa."""
    
    def test_criar_remessa(self):
        benef = Beneficiario(
            cpf_cnpj='11222333000181',
            nome='Empresa',
            banco='001',
            agencia='1234',
            conta='12345',
            convenio='1234567',
            carteira='17'
        )
        pagador = Pagador(
            cpf_cnpj='52998224725',
            nome='João',
            endereco='Rua',
            cep='12345678',
            cidade='SP',
            uf='SP'
        )
        titulo = Titulo(
            nosso_numero='001',
            valor=Decimal('100'),
            vencimento=date(2026, 1, 15),
            pagador=pagador
        )
        remessa = Remessa(
            beneficiario=benef,
            titulos=[titulo]
        )
        
        assert remessa.quantidade_titulos == 1
        assert remessa.valor_total == Decimal('100')


# =============================================================================
# TESTES DE PARSERS
# =============================================================================

class TestDetector:
    """Testes de detecção de layout."""
    
    def test_detectar_layout_240(self):
        linha = 'X' * 240
        assert detectar_layout(linha) == '240'
    
    def test_detectar_layout_400(self):
        linha = 'X' * 400
        assert detectar_layout(linha) == '400'
    
    def test_detectar_layout_com_crlf(self):
        linha = 'X' * 240 + '\r\n'
        assert detectar_layout(linha) == '240'


# =============================================================================
# MAIN
# =============================================================================

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
