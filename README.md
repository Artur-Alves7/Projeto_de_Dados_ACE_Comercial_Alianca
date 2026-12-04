# Projeto de Dados – Comercial Aliança

Projeto da ACE de **Análise Inteligente de Dados** (UNIFSA, 2026.2).

A ideia foi pegar os dados de vendas de um comércio de bairro, o Comercial Aliança, tratar tudo o que estava bagunçado na planilha e depois tirar algumas análises que ajudem a dona da loja a entender melhor as vendas. No final também fizemos um dashboard em Streamlit para mostrar os resultados de um jeito mais visual.

> A base usada é **simulada**. Montamos ela parecida com a realidade da loja (mesmos produtos, mesmo tipo de erro de anotação), mas os valores não são as vendas reais.

## O que tem no repositório

```
├── base_simulada.csv                       # base de vendas (ago/2026 a set/2026)
├── Projeto_Grupo_Comercial_Alianca.ipynb   # notebook com todo o tratamento e as análises
├── app.py                                  # dashboard em Streamlit
├── requirements.txt                        # bibliotecas usadas
└── docs/
    └── estrutura-dos-dados.md              # dicionário de dados e regras de validação
```

## Sobre a base

São pouco mais de 2 mil linhas, cobrindo de 01/08/2026 a 30/09/2026. Cada linha é um produto vendido, e as linhas com o mesmo `id_venda` são do mesmo cupom. A loja tem 42 produtos divididos em 6 categorias (Padaria, Cesta básica, Limpeza, Bebidas, Doces e snacks e Higiene).

A planilha veio com vários problemas de propósito, do tipo que aparece quando alguém anota as vendas na mão:

- datas em formatos diferentes (`2026-08-01`, `01/08/2026`, `01-08-26`) e algumas vazias
- valores com vírgula, com ponto e com "R$" na frente
- quantidade escrita como "2 un"
- nome do produto com e sem acento, com espaço sobrando, com letra maiúscula etc.
- linhas repetidas
- campos faltando e alguns preços muito fora do normal

O dicionário de dados completo, com o tipo de cada campo e as regras de validação, está em [`docs/estrutura-dos-dados.md`](docs/estrutura-dos-dados.md).

## Como foi feito

O notebook foi dividido em 6 partes e cada integrante ficou com uma. A base vai passando de uma parte pra outra, na ordem.

| Parte | O que faz | Responsável |
|---|---|---|
| 1. Base e conversão de tipos | Lê o arquivo, monta o catálogo de produtos, converte os números e tira as linhas repetidas | Ícaro |
| 2. Datas e caixa diário | Padroniza as datas, recalcula o dia da semana e deixa um valor de caixa por dia | Caio |
| 3. Textos e categorias | Padroniza os nomes dos produtos e pega a categoria certa no catálogo | João Manoel |
| 4. Valores nulos | Vê onde tem nulo e decide se remove a linha ou recupera o valor | Ryan |
| 5. Outliers e integração | Estatística descritiva, tratamento de outliers e montagem da base final | Erick |
| 6. Análise e resultados | Curva ABC, sazonalidade, produtos comprados juntos e previsão simples | Artur |

Algumas decisões que tomamos no tratamento:

- **Linha sem data, sem produto reconhecido ou com quantidade zero/negativa sai da base.** Não tem como saber quando foi a venda ou o que foi vendido, então não dava pra corrigir. Mas tudo que sai fica guardado com o motivo, pra no final mostrar quanto foi removido em cada etapa.
- **Valor faltando é recuperado pela conta quando dá.** Se tem `valor_total` e `quantidade`, o `valor_unitario` sai da divisão. Só quando não dá pela conta usamos a mediana do produto.
- **Outliers foram detectados pelo IQR, calculado por produto.** Calcular pela base toda não faz sentido, porque uma vassoura e uma bala têm preços completamente diferentes. O Z-score entrou só pra conferir. Os preços fora do limite foram truncados (e não apagados), porque a venda aconteceu, só o preço que foi anotado errado.
- **Conferência com o caixa.** No final comparamos a soma das vendas de cada dia com o `caixa_do_dia` anotado, pra ver se o tratamento não distorceu o faturamento.

Rodando o tratamento na base atual, ficou assim:

| Etapa | Linhas |
|---|---|
| Linhas lidas | 2096 |
| Duplicatas removidas | 32 |
| Datas inválidas ou vazias | 15 |
| Produto fora do catálogo | 42 |
| Quantidade zero ou negativa | 13 |
| **Linhas que ficaram para análise** | **1994** |

Além disso, 20 preços foram tratados como outliers.

## Análises

Na parte 6 fizemos:

- **Curva ABC**: quais produtos somam 80% do faturamento (classe A), até 95% (B) e o resto (C).
- **Sazonalidade por dia da semana**: média de vendas e de faturamento em cada dia. Sexta e sábado são os dias mais fortes, e o mais fraco acabou sendo a segunda-feira, não o domingo como a gente imaginava no começo.
- **Produtos comprados juntos**: quais pares de produtos aparecem mais no mesmo cupom. Isso pode ajudar a decidir o que deixar perto um do outro na prateleira.
- **Previsão simples**: média por dia da semana e média móvel de 7 dias pra ver a tendência.

Alguns números da base tratada: são 599 cupons em 61 dias, com faturamento total de cerca de R$ 15 mil. A Cesta básica é a categoria que mais fatura, e os produtos que mais vendem em valor são Feijão 1kg, Refrigerante 2L e Café 250g.

O notebook também exporta os resultados em CSV (`base_integrada.csv`, `curva_abc.csv`, `produtos_comprados_juntos.csv` e `sazonalidade_dia_semana.csv`).

## Dashboard

O `app.py` faz o mesmo tratamento do notebook e mostra tudo num painel com:

- faturamento, número de cupons, ticket médio e unidades vendidas
- gráfico do faturamento por dia com média móvel de 7 dias
- faturamento por categoria e por dia da semana
- curva ABC e tabela dos produtos comprados juntos
- ranking dos 10 produtos que mais faturaram
- um resumo da limpeza da base (quantas linhas saíram em cada etapa)

Dá pra filtrar por período e por categoria na barra lateral.

## Como rodar

### Notebook

O notebook foi feito no **Google Colab**. Ele usa o `files.upload()` do Colab pra carregar a base, então o jeito mais fácil é:

1. Abrir o `Projeto_Grupo_Comercial_Alianca.ipynb` no Colab
2. Rodar a primeira célula e enviar o arquivo `base_simulada.csv` quando pedir
3. Rodar o resto das células em ordem

Se quiser rodar no Jupyter local, é só trocar o `files.upload()` por `pd.read_csv('base_simulada.csv', ...)` na primeira célula.

### Dashboard

Precisa de Python 3.10 ou mais novo.

```bash
git clone https://github.com/Artur-Alves7/Projeto_de_Dados_ACE_Comercial_Alianca.git
cd Projeto_de_Dados_ACE_Comercial_Alianca

python -m venv .venv
source .venv/bin/activate        # no Windows: .venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

Depois é só abrir o endereço que aparecer no terminal (normalmente `http://localhost:8501`).

## Tecnologias

- Python
- pandas e NumPy
- Matplotlib
- Streamlit
- Google Colab

## Equipe

- Artur
- Caio
- Erick
- Ícaro
- João Manoel
- Ryan

---

Projeto feito para a disciplina de Análise Inteligente de Dados – Centro Universitário Santo Agostinho (UNIFSA).
