# Estruturação dos dados

## 1. Identificação

- **Instituição:** Centro Universitário Santo Agostinho — UNIFSA
- **Título:** Estruturação dos dados
- **Atividade:** ACE — Análise Inteligente de Dados
- **Base analisada:** Comercial Aliança
- **Período acadêmico:** 2026.2

## 2. Objetivo

Registrar como os dados do Comercial Aliança são organizados para análise, descrevendo a estrutura da planilha, o tipo de cada campo, as regras de validação e os problemas que o tratamento precisa resolver.

## 3. Estrutura da planilha

- Os dados ficam em uma única planilha: [`base_simulada.csv`](../base_simulada.csv).
- Cada linha representa um produto vendido.
- Um mesmo cupom (`id_venda`) reúne todas as linhas dos produtos comprados juntos.
- O caixa do dia e o lucro do dia anterior se repetem em todas as linhas daquele mesmo dia, para que cada linha carregue o contexto do fechamento.
- O preço de referência do catálogo também fica em cada linha, permitindo a conferência dos valores.

## 4. Dicionário de dados

| Campo | Descrição | Tipo | Regra de validação |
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

## 5. Decisões de estruturação

- O comércio funciona de segunda a domingo.
- O movimento é menor no domingo.
- O campo `dia_semana` é mantido na planilha, mas deve ser conferido com a data.
- Os registros do caderno da proprietária não são utilizados.
- A lista de produtos é simulada como a da loja, fica guardada no código do tratamento e não em uma tabela separada. O catálogo está na Parte 1 do notebook [`Projeto_Grupo_Comercial_Alianca.ipynb`](../Projeto_Grupo_Comercial_Alianca.ipynb).

## 6. Regras e pontos de atenção para o tratamento

- Validar se `data` está dentro do período informado.
- Conferir se `dia_semana` corresponde à data.
- Verificar se `categoria` pertence às seis categorias previstas.
- Verificar se `produto` pertence aos 42 produtos previstos.
- Garantir que `quantidade` seja um número inteiro maior que zero.
- Garantir que `valor_unitario` seja maior que zero e tenha duas casas decimais.
- Conferir o cálculo de `valor_total`.
- Conferir `preco_referencia` com o preço do catálogo.
- Verificar a consistência de `caixa_do_dia` entre as linhas da mesma data.
- Verificar a consistência de `lucro_do_dia_anterior` entre as linhas da mesma data, respeitando a ausência de valor no primeiro dia.
