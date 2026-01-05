# -*- coding: utf-8 -*-
"""
Gerador de arquivos CNAB 240.

Gera arquivo de remessa no formato CNAB 240 posições (Febraban).
"""

from datetime import date
from typing import List

from cnab_parser.models import Remessa, Titulo, Beneficiario


class GeradorCNAB240:
    """Gerador de arquivos CNAB 240."""
    
    def __init__(self, remessa: Remessa):
        self.remessa = remessa
        self.linhas: List[str] = []
        self.sequencial_registro = 0
    
    def gerar(self) -> str:
        """
        Gera o arquivo de remessa.
        
        Returns:
            String com o conteúdo do arquivo
        """
        self.linhas = []
        self.sequencial_registro = 0
        
        # Header do arquivo
        self.linhas.append(self._header_arquivo())
        
        # Header do lote
        self.linhas.append(self._header_lote())
        
        # Detalhes (segmentos P, Q, R para cada título)
        for titulo in self.remessa.titulos:
            self.linhas.append(self._segmento_p(titulo))
            self.linhas.append(self._segmento_q(titulo))
            if self._tem_segmento_r(titulo):
                self.linhas.append(self._segmento_r(titulo))
        
        # Trailer do lote
        self.linhas.append(self._trailer_lote())
        
        # Trailer do arquivo
        self.linhas.append(self._trailer_arquivo())
        
        return '\r\n'.join(self.linhas) + '\r\n'
    
    def _header_arquivo(self) -> str:
        """Gera header do arquivo (registro tipo 0)."""
        b = self.remessa.beneficiario
        d = self.remessa.data_geracao
        
        linha = (
            f"{b.banco}"                          # 001-003: Código banco
            f"0000"                               # 004-007: Lote (0000 para header)
            f"0"                                  # 008: Tipo registro (0 = header arquivo)
            f"{' ' * 9}"                          # 009-017: Brancos
            f"{b.tipo_inscricao}"                 # 018: Tipo inscrição (1=CPF, 2=CNPJ)
            f"{b.cpf_cnpj:>14}"                   # 019-032: CPF/CNPJ
            f"{b.convenio:<20}"                   # 033-052: Código convênio
            f"{b.agencia:>5}"                     # 053-057: Agência
            f"{b.agencia_dv or ' '}"              # 058: DV agência
            f"{b.conta:>12}"                      # 059-070: Conta
            f"{b.conta_dv or ' '}"                # 071: DV conta
            f" "                                  # 072: DV agência/conta
            f"{b.nome:<30}"                       # 073-102: Nome empresa
            f"{'BANCO DO BRASIL':<30}"            # 103-132: Nome banco (fixo por enquanto)
            f"{' ' * 10}"                         # 133-142: Brancos
            f"1"                                  # 143: Código remessa (1=remessa)
            f"{d.strftime('%d%m%Y')}"             # 144-151: Data geração
            f"{self.remessa.hora_geracao}"        # 152-157: Hora geração
            f"{self.remessa.sequencial:>06}"     # 158-163: NSA
            f"083"                                # 164-166: Versão layout
            f"{'0' * 5}"                          # 167-171: Densidade
            f"{' ' * 20}"                         # 172-191: Reservado banco
            f"{' ' * 20}"                         # 192-211: Reservado empresa
            f"{' ' * 29}"                         # 212-240: Brancos
        )
        return linha[:240]
    
    def _header_lote(self) -> str:
        """Gera header do lote (registro tipo 1)."""
        b = self.remessa.beneficiario
        
        linha = (
            f"{b.banco}"                          # 001-003: Código banco
            f"0001"                               # 004-007: Lote
            f"1"                                  # 008: Tipo registro (1 = header lote)
            f"R"                                  # 009: Tipo operação (R=remessa)
            f"01"                                 # 010-011: Tipo serviço (01=cobrança)
            f"  "                                 # 012-013: Forma lançamento
            f"042"                                # 014-016: Versão layout lote
            f" "                                  # 017: Branco
            f"{b.tipo_inscricao}"                 # 018: Tipo inscrição
            f"{b.cpf_cnpj:>15}"                   # 019-033: CPF/CNPJ
            f"{b.convenio:<20}"                   # 034-053: Código convênio
            f"{b.agencia:>5}"                     # 054-058: Agência
            f"{b.agencia_dv or ' '}"              # 059: DV agência
            f"{b.conta:>12}"                      # 060-071: Conta
            f"{b.conta_dv or ' '}"                # 072: DV conta
            f" "                                  # 073: DV agência/conta
            f"{b.nome:<30}"                       # 074-103: Nome empresa
            f"{' ' * 40}"                         # 104-143: Mensagem 1
            f"{' ' * 40}"                         # 144-183: Mensagem 2
            f"{self.remessa.sequencial:>08}"     # 184-191: Número remessa
            f"{self.remessa.data_geracao.strftime('%d%m%Y')}"  # 192-199: Data gravação
            f"{'0' * 8}"                          # 200-207: Data crédito
            f"{' ' * 33}"                         # 208-240: Brancos
        )
        return linha[:240]
    
    def _segmento_p(self, titulo: Titulo) -> str:
        """Gera segmento P (dados do título)."""
        self.sequencial_registro += 1
        b = self.remessa.beneficiario
        
        # Nosso número formatado para BB (17 posições)
        nosso_numero = f"{b.convenio:>7}{titulo.nosso_numero:>10}"
        
        linha = (
            f"{b.banco}"                          # 001-003: Código banco
            f"0001"                               # 004-007: Lote
            f"3"                                  # 008: Tipo registro (3 = detalhe)
            f"{self.sequencial_registro:>05}"    # 009-013: Nº sequencial
            f"P"                                  # 014: Código segmento
            f" "                                  # 015: Branco
            f"01"                                 # 016-017: Código movimento (01=entrada)
            f"{b.agencia:>5}"                     # 018-022: Agência
            f"{b.agencia_dv or ' '}"              # 023: DV agência
            f"{b.conta:>12}"                      # 024-035: Conta
            f"{b.conta_dv or ' '}"                # 036: DV conta
            f" "                                  # 037: DV agência/conta
            f"{nosso_numero:<20}"                 # 038-057: Nosso número
            f"{b.carteira}"                       # 058: Carteira
            f"1"                                  # 059: Forma cadastro (1=com cadastro)
            f"1"                                  # 060: Tipo documento (1=tradicional)
            f"2"                                  # 061: Emissão boleto (2=cliente)
            f"2"                                  # 062: Distribuição (2=cliente)
            f"{titulo.seu_numero:<15}"            # 063-077: Seu número
            f"{titulo.vencimento.strftime('%d%m%Y')}"  # 078-085: Vencimento
            f"{titulo.valor_centavos:>015}"      # 086-100: Valor
            f"{'0' * 5}"                          # 101-105: Agência cobradora
            f" "                                  # 106: DV agência cobradora
            f"{titulo.especie:>02}"               # 107-108: Espécie
            f"{titulo.aceite}"                    # 109: Aceite
            f"{titulo.data_emissao.strftime('%d%m%Y')}"  # 110-117: Data emissão
            f"0"                                  # 118: Código juros (0=isento)
            f"{'0' * 8}"                          # 119-126: Data juros
            f"{'0' * 15}"                         # 127-141: Valor juros
            f"0"                                  # 142: Código desconto
            f"{'0' * 8}"                          # 143-150: Data desconto
            f"{'0' * 15}"                         # 151-165: Valor desconto
            f"{'0' * 15}"                         # 166-180: Valor IOF
            f"{'0' * 15}"                         # 181-195: Valor abatimento
            f"{titulo.seu_numero:<25}"            # 196-220: Identificação título
            f"0"                                  # 221: Código protesto
            f"00"                                 # 222-223: Prazo protesto
            f"1"                                  # 224: Código baixa (1=baixar)
            f"030"                                # 225-227: Prazo baixa
            f"09"                                 # 228-229: Código moeda (09=real)
            f"{'0' * 10}"                         # 230-239: Contrato
            f" "                                  # 240: Branco
        )
        return linha[:240]
    
    def _segmento_q(self, titulo: Titulo) -> str:
        """Gera segmento Q (dados do pagador)."""
        self.sequencial_registro += 1
        b = self.remessa.beneficiario
        p = titulo.pagador
        
        linha = (
            f"{b.banco}"                          # 001-003: Código banco
            f"0001"                               # 004-007: Lote
            f"3"                                  # 008: Tipo registro
            f"{self.sequencial_registro:>05}"    # 009-013: Nº sequencial
            f"Q"                                  # 014: Código segmento
            f" "                                  # 015: Branco
            f"01"                                 # 016-017: Código movimento
            f"{p.tipo_inscricao}"                 # 018: Tipo inscrição pagador
            f"{p.cpf_cnpj:>15}"                   # 019-033: CPF/CNPJ pagador
            f"{p.nome:<40}"                       # 034-073: Nome pagador
            f"{p.endereco:<40}"                   # 074-113: Endereço
            f"{p.bairro:<15}"                     # 114-128: Bairro
            f"{p.cep[:5]:>5}"                     # 129-133: CEP
            f"{p.cep[5:]:>3}"                     # 134-136: Sufixo CEP
            f"{p.cidade:<15}"                     # 137-151: Cidade
            f"{p.uf:>2}"                          # 152-153: UF
            f"0"                                  # 154: Tipo inscrição sacador
            f"{'0' * 15}"                         # 155-169: CPF/CNPJ sacador
            f"{' ' * 40}"                         # 170-209: Nome sacador
            f"000"                                # 210-212: Código banco correspondente
            f"{' ' * 20}"                         # 213-232: Nosso nº correspondente
            f"{' ' * 8}"                          # 233-240: Brancos
        )
        return linha[:240]
    
    def _tem_segmento_r(self, titulo: Titulo) -> bool:
        """Verifica se título precisa de segmento R."""
        return (titulo.desconto_valor > 0 or titulo.multa > 0 or 
                titulo.juros_mora > 0 or titulo.mensagem)
    
    def _segmento_r(self, titulo: Titulo) -> str:
        """Gera segmento R (dados adicionais)."""
        self.sequencial_registro += 1
        b = self.remessa.beneficiario
        
        # Calcular data da multa (dia seguinte ao vencimento)
        multa_data = titulo.vencimento.strftime('%d%m%Y') if titulo.multa > 0 else '0' * 8
        multa_valor = int(titulo.multa * 100) if titulo.multa > 0 else 0
        
        linha = (
            f"{b.banco}"                          # 001-003: Código banco
            f"0001"                               # 004-007: Lote
            f"3"                                  # 008: Tipo registro
            f"{self.sequencial_registro:>05}"    # 009-013: Nº sequencial
            f"R"                                  # 014: Código segmento
            f" "                                  # 015: Branco
            f"01"                                 # 016-017: Código movimento
            f"0"                                  # 018: Código desconto 2
            f"{'0' * 8}"                          # 019-026: Data desconto 2
            f"{'0' * 15}"                         # 027-041: Valor desconto 2
            f"0"                                  # 042: Código desconto 3
            f"{'0' * 8}"                          # 043-050: Data desconto 3
            f"{'0' * 15}"                         # 051-065: Valor desconto 3
            f"{'2' if titulo.multa > 0 else '0'}" # 066: Código multa
            f"{multa_data}"                       # 067-074: Data multa
            f"{multa_valor:>015}"                # 075-089: Valor/% multa
            f"{' ' * 10}"                         # 090-099: Informação ao pagador
            f"{' ' * 40}"                         # 100-139: Mensagem 3
            f"{' ' * 40}"                         # 140-179: Mensagem 4
            f"{' ' * 20}"                         # 180-199: Brancos
            f"{'0' * 8}"                          # 200-207: Código ocorrência pagador
            f"{'0' * 3}"                          # 208-210: Código banco débito
            f"{'0' * 5}"                          # 211-215: Código agência débito
            f" "                                  # 216: DV agência
            f"{'0' * 12}"                         # 217-228: Conta corrente débito
            f" "                                  # 229: DV conta
            f" "                                  # 230: DV agência/conta
            f"0"                                  # 231: Aviso débito automático
            f"{' ' * 9}"                          # 232-240: Brancos
        )
        return linha[:240]
    
    def _trailer_lote(self) -> str:
        """Gera trailer do lote (registro tipo 5)."""
        b = self.remessa.beneficiario
        qtd_registros = self.sequencial_registro + 2  # +2 (header lote + trailer lote)
        
        linha = (
            f"{b.banco}"                          # 001-003: Código banco
            f"0001"                               # 004-007: Lote
            f"5"                                  # 008: Tipo registro (5 = trailer lote)
            f"{' ' * 9}"                          # 009-017: Brancos
            f"{qtd_registros:>06}"               # 018-023: Qtd registros lote
            f"{len(self.remessa.titulos):>06}"   # 024-029: Qtd títulos cobrança simples
            f"{self.remessa.valor_total_centavos:>017}"  # 030-046: Valor total
            f"{'0' * 6}"                          # 047-052: Qtd títulos vinculada
            f"{'0' * 17}"                         # 053-069: Valor vinculada
            f"{'0' * 6}"                          # 070-075: Qtd títulos caucionada
            f"{'0' * 17}"                         # 076-092: Valor caucionada
            f"{'0' * 6}"                          # 093-098: Qtd títulos descontada
            f"{'0' * 17}"                         # 099-115: Valor descontada
            f"{' ' * 8}"                          # 116-123: Nº aviso lançamento
            f"{' ' * 117}"                        # 124-240: Brancos
        )
        return linha[:240]
    
    def _trailer_arquivo(self) -> str:
        """Gera trailer do arquivo (registro tipo 9)."""
        b = self.remessa.beneficiario
        qtd_registros = len(self.linhas) + 1  # +1 para o próprio trailer
        
        linha = (
            f"{b.banco}"                          # 001-003: Código banco
            f"9999"                               # 004-007: Lote (9999 para trailer)
            f"9"                                  # 008: Tipo registro (9 = trailer arquivo)
            f"{' ' * 9}"                          # 009-017: Brancos
            f"000001"                             # 018-023: Qtd lotes
            f"{qtd_registros:>06}"               # 024-029: Qtd registros arquivo
            f"{'0' * 6}"                          # 030-035: Qtd contas conciliação
            f"{' ' * 205}"                        # 036-240: Brancos
        )
        return linha[:240]


def gerar_cnab240(remessa: Remessa) -> str:
    """
    Função de conveniência para gerar CNAB 240.
    
    Args:
        remessa: Objeto Remessa com os dados
        
    Returns:
        String com conteúdo do arquivo
    """
    gerador = GeradorCNAB240(remessa)
    return gerador.gerar()
