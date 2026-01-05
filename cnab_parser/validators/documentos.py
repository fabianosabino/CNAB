# -*- coding: utf-8 -*-
"""Validadores de documentos (CPF, CNPJ, CEP)."""

from typing import Tuple
import re


def validar_cpf(cpf: str) -> Tuple[bool, str]:
    """Valida CPF."""
    cpf = ''.join(filter(str.isdigit, cpf))
    
    if len(cpf) != 11:
        return False, f"CPF deve ter 11 dígitos (encontrado: {len(cpf)})"
    
    if cpf == cpf[0] * 11:
        return False, "CPF inválido (sequência repetida)"
    
    # Primeiro dígito
    soma = sum(int(cpf[i]) * (10 - i) for i in range(9))
    resto = soma % 11
    dv1 = 0 if resto < 2 else 11 - resto
    
    if int(cpf[9]) != dv1:
        return False, "CPF inválido (dígito verificador incorreto)"
    
    # Segundo dígito
    soma = sum(int(cpf[i]) * (11 - i) for i in range(10))
    resto = soma % 11
    dv2 = 0 if resto < 2 else 11 - resto
    
    if int(cpf[10]) != dv2:
        return False, "CPF inválido (dígito verificador incorreto)"
    
    return True, "CPF válido"


def validar_cnpj(cnpj: str) -> Tuple[bool, str]:
    """Valida CNPJ."""
    cnpj = ''.join(filter(str.isdigit, cnpj))
    
    if len(cnpj) != 14:
        return False, f"CNPJ deve ter 14 dígitos (encontrado: {len(cnpj)})"
    
    if cnpj == cnpj[0] * 14:
        return False, "CNPJ inválido (sequência repetida)"
    
    # Primeiro dígito
    pesos1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    soma = sum(int(cnpj[i]) * pesos1[i] for i in range(12))
    resto = soma % 11
    dv1 = 0 if resto < 2 else 11 - resto
    
    if int(cnpj[12]) != dv1:
        return False, "CNPJ inválido (dígito verificador incorreto)"
    
    # Segundo dígito
    pesos2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    soma = sum(int(cnpj[i]) * pesos2[i] for i in range(13))
    resto = soma % 11
    dv2 = 0 if resto < 2 else 11 - resto
    
    if int(cnpj[13]) != dv2:
        return False, "CNPJ inválido (dígito verificador incorreto)"
    
    return True, "CNPJ válido"


def validar_cpf_cnpj(documento: str) -> Tuple[bool, str]:
    """Valida CPF ou CNPJ automaticamente."""
    documento = ''.join(filter(str.isdigit, documento))
    
    if len(documento) == 11:
        return validar_cpf(documento)
    elif len(documento) == 14:
        return validar_cnpj(documento)
    else:
        return False, f"Documento deve ter 11 (CPF) ou 14 (CNPJ) dígitos (encontrado: {len(documento)})"


def formatar_cpf(cpf: str) -> str:
    """Formata CPF com máscara."""
    cpf = ''.join(filter(str.isdigit, cpf))
    if len(cpf) != 11:
        return cpf
    return f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}"


def formatar_cnpj(cnpj: str) -> str:
    """Formata CNPJ com máscara."""
    cnpj = ''.join(filter(str.isdigit, cnpj))
    if len(cnpj) != 14:
        return cnpj
    return f"{cnpj[:2]}.{cnpj[2:5]}.{cnpj[5:8]}/{cnpj[8:12]}-{cnpj[12:]}"


def formatar_cpf_cnpj(documento: str) -> str:
    """Formata CPF ou CNPJ automaticamente."""
    documento = ''.join(filter(str.isdigit, documento))
    if len(documento) == 11:
        return formatar_cpf(documento)
    elif len(documento) == 14:
        return formatar_cnpj(documento)
    return documento


def validar_cep(cep: str) -> Tuple[bool, str]:
    """Valida CEP."""
    cep = ''.join(filter(str.isdigit, cep))
    
    if len(cep) != 8:
        return False, f"CEP deve ter 8 dígitos (encontrado: {len(cep)})"
    
    if cep[:5] == '00000':
        return False, "CEP inválido"
    
    return True, "CEP válido"


def formatar_cep(cep: str) -> str:
    """Formata CEP com máscara."""
    cep = ''.join(filter(str.isdigit, cep))
    if len(cep) != 8:
        return cep
    return f"{cep[:5]}-{cep[5:]}"
