# Estruturação dos dados

**Centro Universitário Santo Agostinho (UNIFSA)**
ACE: Análise Inteligente de Dados · Comercial Aliança · 2026.2

## 1. Objetivo

Este documento define como os dados do Comercial Aliança são organizados para a análise: a estrutura da planilha, o tipo de cada campo, as regras de validade e os erros que o tratamento precisa resolver.

## 2. Estrutura da planilha

Os dados ficam em uma única planilha (`base_simulada.csv`), com uma linha para cada produto vendido. Um mesmo cupom (`id_venda`) reúne todas as linhas dos produtos comprados juntos. O caixa do dia e o lucro do dia anterior se repetem em todas as linhas do mesmo dia, para que cada linha carregue o contexto do fechamento. O preço de referência do catálogo também fica na planilha, em cada linha, para permitir a conferência dos valores.

## 3. Dicionário de dados

| Campo | Descrição | Tipo | Regra de validade |
|---|---|---|---|
| `id_venda` | Identificador do cupom | Qualitativo nominal | Identifica o cupom |
| `data` | Data da venda | Data | Entre 01/08/2026 e 30/09/2026 |
| `dia_semana` | Dia da semana da venda | Qualitativo nominal | Um dos sete dias, calculado a partir de `data` |
| `categoria` | Categoria do produto | Qualitativo nominal | Uma das 6 categorias do catálogo |
| `produto` | Nome do produto | Qualitativo nominal | Um dos 42 produtos do catálogo |
| `quantidade` | Unidades vendidas | Quantitativo discreto | Inteiro maior que zero |
| `valor_unitario` | Preço de uma unidade (R$) | Quantitativo contínuo | Maior que zero, com duas casas decimais |
| `valor_total` | Total do item (R$) | Quantitativo contínuo | Igual a `quantidade` × `valor_unitario` |
| `preco_referencia` | Preço de referência do catálogo (R$) | Quantitativo contínuo | Igual ao preço do catálogo |
| `caixa_do_dia` | Caixa fechado no dia (R$) | Quantitativo contínuo | Igual em todas as linhas do mesmo dia |
| `lucro_do_dia_anterior` | Lucro do dia anterior (R$) | Quantitativo contínuo | Igual em todas as linhas do dia; vazio no primeiro dia |

## 4. Decisões de estruturação

O comércio funciona de segunda a domingo, com movimento menor no domingo. O dia da semana é mantido na planilha, mas deve ser conferido com a data. Os registros do caderno da proprietária não são usados. A lista de produtos simula a da loja e fica guardada no código do tratamento, não em uma tabela separada.
