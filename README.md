# CNAB Parser

[![CI](https://github.com/fabianosabino/cnab-parser/actions/workflows/ci.yml/badge.svg)](https://github.com/fabianosabino/cnab-parser/actions/workflows/ci.yml)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Biblioteca Python para processamento de arquivos CNAB (Centro Nacional de Automação Bancária) nos formatos 240 e 400 posições.

## Visão do Projeto

Este projeto nasceu da necessidade de simplificar o processamento de arquivos CNAB 
bancários, que tradicionalmente exige conhecimento técnico profundo dos layouts.

**Objetivo:** Democratizar o acesso a ferramentas financeiras através de uma 
interface intuitiva e API robusta.

**Decisões Técnicas:**
- Flask: Escolhido pela simplicidade e flexibilidade
- Arquitetura modular: Facilita extensão para novos formatos
- Validação em tempo real: Reduz erros na origem

## Funcionalidades

- **Parser de Retorno**: Processa arquivos de retorno bancário (CNAB 240/400)
- **Gerador de Remessa**: Cria arquivos de remessa (CNAB 240)
- **Importação Excel**: Importa dados de planilhas para gerar remessas
- **Validação**: Valida CPF, CNPJ, CEP e dados bancários
- **Interface Web**: Aplicação Flask para uso via navegador
- **API REST**: Endpoints para integração com outros sistemas

## Bancos Suportados

| Banco | Código | Retorno 240 | Retorno 400 | Remessa 240 |
|-------|--------|-------------|-------------|-------------|
| Banco do Brasil | 001 | ✅ | ✅ | ✅ |
| Santander | 033 | ✅ | ✅ | 🔜 |
| Caixa | 104 | ✅ | ✅ | 🔜 |
| Bradesco | 237 | ✅ | ✅ | 🔜 |
| Itaú | 341 | ✅ | ✅ | 🔜 |
| Sicredi | 748 | ✅ | ✅ | 🔜 |
| Sicoob | 756 | ✅ | ✅ | 🔜 |

## Instalação

```bash
# Instalação básica (apenas parser)
pip install cnab-parser

# Com suporte a Excel
pip install cnab-parser[excel]

# Com interface web
pip install cnab-parser[web]

# Instalação completa
pip install cnab-parser[all]
```

### Instalação via repositório

```bash
git clone https://github.com/fabianosabino/cnab-parser.git
cd cnab-parser
pip install -e .[all]
```

## Uso Rápido

### Parser de Retorno

```python
from cnab_parser import processar_retorno

# Processar arquivo de retorno
with open('retorno.ret', 'r', encoding='latin-1') as f:
    conteudo = f.read()

resultado = processar_retorno(conteudo, 'retorno.ret')

if resultado['sucesso']:
    print(f"Banco: {resultado['arquivo']['banco_nome']}")
    print(f"Layout: {resultado['arquivo']['layout']}")
    print(f"Total títulos: {resultado['resumo']['total_registros']}")
    
    for titulo in resultado['registros']:
        print(f"  {titulo['nosso_numero']}: {titulo['status']} - R$ {titulo['valor']}")
```

### Gerador de Remessa

```python
from cnab_parser import Beneficiario, Pagador, Titulo, Remessa
from cnab_parser.generators import gerar_cnab240

# Dados do beneficiário (cedente)
beneficiario = Beneficiario(
    cpf_cnpj='11.222.333/0001-81',
    nome='MINHA EMPRESA LTDA',
    banco='001',
    agencia='1234-5',
    conta='12345-6',
    convenio='1234567',
    carteira='17'
)

# Dados do pagador (sacado)
pagador = Pagador(
    cpf_cnpj='123.456.789-00',
    nome='CLIENTE EXEMPLO',
    endereco='RUA DAS FLORES, 100',
    bairro='CENTRO',
    cep='01234-567',
    cidade='SAO PAULO',
    uf='SP'
)

# Criar título
titulo = Titulo(
    nosso_numero='0000001',
    seu_numero='NF-001',
    valor='150.00',
    vencimento='2026-01-15',
    pagador=pagador
)

# Criar remessa
remessa = Remessa(
    beneficiario=beneficiario,
    titulos=[titulo]
)

# Validar
validacao = remessa.validar()
if not validacao['valido']:
    print("Erros:", validacao['erros'])
else:
    # Gerar arquivo
    conteudo = gerar_cnab240(remessa)
    
    with open('remessa.rem', 'w', encoding='latin-1') as f:
        f.write(conteudo)
```

### Importação de Excel

```python
from cnab_parser.importers import importar_excel
from cnab_parser.generators import gerar_cnab240

# Importar dados da planilha
remessa, erros = importar_excel('dados.xlsx')

if erros:
    print("Erros encontrados:")
    for erro in erros:
        print(f"  - {erro}")
else:
    # Gerar arquivo
    conteudo = gerar_cnab240(remessa)
    with open('remessa.rem', 'w', encoding='latin-1') as f:
        f.write(conteudo)
```

### Interface Web

```bash
# Iniciar servidor
python app.py

# Acessar: http://localhost:5000
```

## Estrutura da Planilha Excel

A planilha deve conter duas abas:

### Aba "Beneficiario"

| Campo | Valor |
|-------|-------|
| cpf_cnpj | 11.222.333/0001-81 |
| nome | EMPRESA EXEMPLO |
| banco | 001 |
| agencia | 1234-5 |
| conta | 12345-6 |
| convenio | 1234567 |
| carteira | 17 |

### Aba "Titulos"

| nosso_numero | valor | vencimento | cpf_cnpj_pagador | nome_pagador | endereco_pagador | cep_pagador | cidade_pagador | uf_pagador |
|--------------|-------|------------|------------------|--------------|------------------|-------------|----------------|------------|
| 0001 | 150.00 | 15/01/2026 | 123.456.789-00 | CLIENTE 1 | RUA A, 100 | 01234-567 | SAO PAULO | SP |
| 0002 | 200.00 | 20/01/2026 | 987.654.321-00 | CLIENTE 2 | RUA B, 200 | 04567-890 | RIO DE JANEIRO | RJ |

## API REST

### Processar Retorno

```bash
curl -X POST http://localhost:5000/api/processar \
  -F "arquivo=@retorno.ret"
```

### Gerar Remessa

```bash
curl -X POST http://localhost:5000/api/gerar-remessa \
  -F "arquivo=@dados.xlsx" \
  --output remessa.rem
```

### Download Template

```bash
curl http://localhost:5000/api/template-remessa \
  --output modelo_remessa.xlsx
```

## Estrutura do Projeto

```
cnab-parser/
├── cnab_parser/           # Biblioteca principal
│   ├── __init__.py        # Exports públicos
│   ├── exceptions.py      # Exceções customizadas
│   ├── models/            # Modelos de dados
│   ├── parsers/           # Parsers de retorno
│   ├── generators/        # Geradores de remessa
│   ├── validators/        # Validadores
│   └── importers/         # Importadores (Excel)
├── web/                   # Aplicação Flask
│   ├── templates/         # HTML templates
│   └── static/            # CSS, JS
├── tests/                 # Testes unitários
├── examples/              # Arquivos de exemplo
├── app.py                 # Entry point web
├── pyproject.toml         # Configuração do pacote
└── README.md
```

## Desenvolvimento

```bash
# Clonar repositório
git clone https://github.com/fabianosabino/cnab-parser.git
cd cnab-parser

# Criar ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Instalar dependências de desenvolvimento
pip install -e .[dev]

# Executar testes
pytest tests/ -v

# Executar testes com cobertura
pytest tests/ -v --cov=cnab_parser --cov-report=html

# Verificar tipos
mypy cnab_parser/

# Verificar estilo
flake8 cnab_parser/
```

## Contribuindo

1. Fork o projeto
2. Crie sua branch (`git checkout -b feature/nova-funcionalidade`)
3. Commit suas mudanças (`git commit -m 'Adiciona nova funcionalidade'`)
4. Push para a branch (`git push origin feature/nova-funcionalidade`)
5. Abra um Pull Request

## Licença

MIT License - veja [LICENSE](LICENSE) para detalhes.

## Referências

- [Layout CNAB 240 - Febraban](https://portal.febraban.org.br)
- [Layout CNAB 400 - Febraban](https://portal.febraban.org.br)
- [Documentação Banco do Brasil](https://www.bb.com.br)

---

Desenvolvido por [Fabiano Sabino](https://github.com/fabianosabino)
