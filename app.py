"""Dashboard interativo de vendas do Comercial Aliança."""

from itertools import combinations
from pathlib import Path
import unicodedata

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import pandas as pd
import streamlit as st

ARQUIVO = Path(__file__).parent / "base_simulada.csv"
DIAS = [
    "Segunda-feira",
    "Terça-feira",
    "Quarta-feira",
    "Quinta-feira",
    "Sexta-feira",
    "Sábado",
    "Domingo",
]
CORES = ["#18a999", "#6c63ff", "#ff8a65", "#4d96ff", "#f4b942", "#8b5cf6"]

CATALOGO = [
    ("Pão francês", "Padaria", 0.7),
    ("Pão doce", "Padaria", 1.5),
    ("Pão de forma", "Padaria", 7.5),
    ("Bolo (fatia)", "Padaria", 4.0),
    ("Rosca", "Padaria", 2.5),
    ("Salgado assado", "Padaria", 5.0),
    ("Arroz 1kg", "Cesta básica", 6.5),
    ("Feijão 1kg", "Cesta básica", 8.5),
    ("Açúcar 1kg", "Cesta básica", 4.8),
    ("Óleo de soja 900ml", "Cesta básica", 7.9),
    ("Farinha de mandioca 500g", "Cesta básica", 4.5),
    ("Flocão de milho 500g", "Cesta básica", 3.2),
    ("Fécula de mandioca 500g", "Cesta básica", 5.5),
    ("Macarrão 500g", "Cesta básica", 4.2),
    ("Café 250g", "Cesta básica", 9.9),
    ("Sal 1kg", "Cesta básica", 2.8),
    ("Ovos (unidade)", "Cesta básica", 1.1),
    ("Leite 1L", "Cesta básica", 5.5),
    ("Detergente 500ml", "Limpeza", 2.8),
    ("Sabão em pó 800g", "Limpeza", 9.5),
    ("Água sanitária 1L", "Limpeza", 4.5),
    ("Desinfetante 500ml", "Limpeza", 4.0),
    ("Esponja de cozinha", "Limpeza", 1.8),
    ("Amaciante 2L", "Limpeza", 11.9),
    ("Sabão em barra", "Limpeza", 2.5),
    ("Saco de lixo", "Limpeza", 5.5),
    ("Vassoura", "Limpeza", 14.0),
    ("Refrigerante 2L", "Bebidas", 9.5),
    ("Refrigerante lata", "Bebidas", 5.0),
    ("Suco de caixinha", "Bebidas", 2.5),
    ("Água mineral 500ml", "Bebidas", 2.0),
    ("Achocolatado caixinha", "Bebidas", 3.5),
    ("Bala (unidade)", "Doces e snacks", 0.25),
    ("Chiclete", "Doces e snacks", 0.5),
    ("Pirulito", "Doces e snacks", 0.5),
    ("Paçoca", "Doces e snacks", 1.0),
    ("Biscoito recheado", "Doces e snacks", 3.5),
    ("Salgadinho", "Doces e snacks", 4.5),
    ("Chocolate", "Doces e snacks", 5.0),
    ("Sabonete", "Higiene", 2.2),
    ("Papel higiênico (4 un)", "Higiene", 5.9),
    ("Creme dental", "Higiene", 4.8),
]


def chave_produto(valores: pd.Series) -> pd.Series:
    return (
        valores.str.strip()
        .str.lower()
        .str.normalize("NFKD")
        .str.encode("ascii", "ignore")
        .str.decode("ascii")
        .str.replace(r"\s+", " ", regex=True)
        .str.replace(r"(\d) (kg|g|ml|l|un)\b", r"\1\2", regex=True)
    )


def converter_numero(valores: pd.Series) -> pd.Series:
    valores = valores.astype("string").str.replace("R$", "", regex=False)
    valores = valores.str.replace(" ", "", regex=False)
    tem_virgula = valores.str.contains(",", na=False)
    valores.loc[tem_virgula] = valores.loc[tem_virgula].str.replace(
        ".", "", regex=False
    )
    valores = valores.str.replace(",", ".", regex=False)
    return pd.to_numeric(valores, errors="coerce")


def carregar_base() -> tuple[pd.DataFrame, dict[str, int]]:
    base = pd.read_csv(ARQUIVO, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    linhas_lidas = len(base)
    base = base.apply(lambda coluna: coluna.str.strip())
    base = base.replace(["", "-", "sem data"], pd.NA)

    base["quantidade"] = base["quantidade"].str.replace("un", "", regex=False).str.strip()
    colunas_numericas = [
        "quantidade",
        "valor_unitario",
        "valor_total",
        "preco_referencia",
        "caixa_do_dia",
        "lucro_do_dia_anterior",
    ]
    for coluna in colunas_numericas:
        base[coluna] = converter_numero(base[coluna])

    duplicadas = int(base.duplicated().sum())
    base = base.drop_duplicates().reset_index(drop=True)

    data = pd.to_datetime(base["data"], format="%Y-%m-%d", errors="coerce")
    data = data.fillna(
        pd.to_datetime(base["data"], format="%d/%m/%Y", errors="coerce")
    )
    data = data.fillna(
        pd.to_datetime(base["data"], format="%d-%m-%y", errors="coerce")
    )
    datas_invalidas = int(data.isna().sum())
    base = base.loc[data.notna()].copy()
    base["data"] = data.loc[data.notna()].dt.normalize()
    base["dia_semana"] = base["data"].dt.dayofweek.map(dict(enumerate(DIAS)))

    catalogo = pd.DataFrame(
        CATALOGO, columns=["produto_catalogo", "categoria_catalogo", "preco_catalogo"]
    )
    catalogo["chave"] = chave_produto(catalogo["produto_catalogo"])
    base["chave"] = chave_produto(base["produto"])
    produtos = catalogo.set_index("chave")
    base["produto"] = base["chave"].map(produtos["produto_catalogo"])
    base["categoria"] = base["chave"].map(produtos["categoria_catalogo"])
    sem_catalogo = int(base["produto"].isna().sum())
    base = base.dropna(subset=["produto"]).drop(columns=["chave"])

    sem_id = int(base["id_venda"].isna().sum())
    base = base.dropna(subset=["id_venda"]).copy()
    base["preco_referencia"] = base["preco_referencia"].fillna(
        base["produto"].map(
            catalogo.set_index("produto_catalogo")["preco_catalogo"]
        )
    )
    base["quantidade"] = base["quantidade"].astype(float)
    base["quantidade"] = base["quantidade"].fillna(
        base["valor_total"] / base["valor_unitario"]
    ).round()
    base["valor_unitario"] = base["valor_unitario"].fillna(
        base["valor_total"] / base["quantidade"]
    ).round(2)
    base["valor_unitario"] = base["valor_unitario"].fillna(
        base.groupby("produto")["valor_unitario"].transform("median")
    )
    base["quantidade"] = base["quantidade"].fillna(
        base.groupby("produto")["quantidade"].transform("median")
    ).round()
    base["valor_total"] = base["valor_total"].fillna(
        base["quantidade"] * base["valor_unitario"]
    ).round(2)

    quantidade_invalida = int((base["quantidade"] <= 0).sum())
    base = base.loc[base["quantidade"] > 0].copy()

    grupo = base.groupby("produto")["valor_unitario"]
    q1 = grupo.transform(lambda serie: serie.quantile(0.25))
    q3 = grupo.transform(lambda serie: serie.quantile(0.75))
    iqr = q3 - q1
    limite_inferior = q1 - 1.5 * iqr
    limite_superior = q3 + 1.5 * iqr
    base["outlier"] = (base["valor_unitario"] < limite_inferior) | (
        base["valor_unitario"] > limite_superior
    )
    base["valor_unitario"] = base["valor_unitario"].clip(
        lower=limite_inferior, upper=limite_superior
    )
    base["valor_total"] = (base["quantidade"] * base["valor_unitario"]).round(2)

    base = base.sort_values(["data", "id_venda", "produto"]).reset_index(drop=True)
    qualidade = {
        "Linhas lidas": linhas_lidas,
        "Duplicatas removidas": duplicadas,
        "Datas inválidas": datas_invalidas,
        "Produtos fora do catálogo": sem_catalogo,
        "Sem identificador de cupom": sem_id,
        "Quantidade inválida": quantidade_invalida,
        "Linhas analisadas": len(base),
        "Preços tratados como outliers": int(base["outlier"].sum()),
    }
    return base, qualidade


def moeda(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def formatar_eixo_moeda(valor: float, _posicao: int) -> str:
    return f"R$ {valor:,.0f}".replace(",", ".")


def estilo_grafico(figura: plt.Figure, eixo: plt.Axes) -> None:
    figura.patch.set_facecolor("#ffffff")
    eixo.set_facecolor("#ffffff")
    eixo.spines[["top", "right", "left"]].set_visible(False)
    eixo.spines["bottom"].set_color("#e8edf2")
    eixo.tick_params(colors="#667085", labelsize=9)
    eixo.grid(axis="y", color="#edf1f5", linewidth=0.8)
    eixo.set_axisbelow(True)


st.set_page_config(
    page_title="Comercial Aliança | Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stApp { background: #f5f7fb; color: #17212f; }
    [data-testid="stHeader"] { background: rgba(245,247,251,.9); }
    [data-testid="stSidebar"] { background: #111827; }
    [data-testid="stSidebar"] * { color: #e5e7eb; }
    [data-testid="stSidebar"] [data-baseweb="select"] * { color: #17212f; }
    .block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1440px; }
    .dashboard-kicker { color: #178f83; font-size: .76rem; font-weight: 800;
        letter-spacing: .16em; text-transform: uppercase; margin-bottom: .35rem; }
    .dashboard-subtitle { color: #687386; font-size: 1rem; margin-top: -.5rem; }
    .metric-card { background: #fff; border: 1px solid #e8edf3; border-radius: 16px;
        padding: 1.1rem 1.25rem; min-height: 122px; box-shadow: 0 5px 18px rgba(20,35,60,.04); }
    .metric-label { color: #778195; font-size: .83rem; font-weight: 600; }
    .metric-value { color: #17212f; font-size: 1.65rem; font-weight: 750;
        letter-spacing: -.04em; margin-top: .45rem; }
    .section-heading { color: #17212f; font-size: 1.12rem; font-weight: 700;
        letter-spacing: -.02em; margin: 1.1rem 0 .1rem; }
    .section-caption { color: #778195; font-size: .84rem; margin: 0 0 .8rem; }
    div[data-testid="stVerticalBlockBorderWrapper"] { border-color: #e8edf3; }
    </style>
    """,
    unsafe_allow_html=True,
)

try:
    base, qualidade = carregar_base()
except FileNotFoundError:
    st.error(f"Arquivo não encontrado: {ARQUIVO.name}")
    st.stop()

if base.empty:
    st.error("Não há registros válidos para montar o dashboard.")
    st.stop()

min_data = base["data"].min().date()
max_data = base["data"].max().date()
categorias = ["Todas"] + sorted(base["categoria"].dropna().unique().tolist())

with st.sidebar:
    st.markdown("## 📊 Comercial Aliança")
    st.caption("Painel de desempenho de vendas")
    st.markdown("---")
    st.markdown("### Filtros")
    intervalo = st.date_input(
        "Período",
        value=(min_data, max_data),
        min_value=min_data,
        max_value=max_data,
        format="DD/MM/YYYY",
    )
    categoria_escolhida = st.selectbox("Categoria", categorias)
    st.markdown("---")
    st.caption(
        "Os indicadores seguem o tratamento descrito no notebook: "
        "padronização de produtos, remoção de registros inválidos e "
        "tratamento de preços extremos por produto."
    )

if isinstance(intervalo, tuple):
    inicio, fim = intervalo
    if len(intervalo) == 1:
        fim = inicio
else:
    inicio = fim = intervalo

filtrado = base.loc[
    base["data"].dt.date.between(inicio, fim)
].copy()
if categoria_escolhida != "Todas":
    filtrado = filtrado.loc[filtrado["categoria"] == categoria_escolhida]

st.markdown('<div class="dashboard-kicker">Visão geral • Varejo</div>', unsafe_allow_html=True)
st.title("Desempenho de vendas")
st.markdown(
    '<div class="dashboard-subtitle">Acompanhe faturamento, produtos e '
    "comportamento das vendas no período selecionado.</div>",
    unsafe_allow_html=True,
)

if filtrado.empty:
    st.info("Não há vendas para os filtros selecionados.")
    st.stop()

faturamento = float(filtrado["valor_total"].sum())
cupons = int(filtrado["id_venda"].nunique())
unidades = int(filtrado["quantidade"].sum())
media_diaria = float(filtrado.groupby("data")["valor_total"].sum().mean())
ticket_medio = faturamento / cupons if cupons else 0

metricas = [
    ("Faturamento", moeda(faturamento)),
    ("Cupons", f"{cupons:,}".replace(",", ".")),
    ("Ticket médio", moeda(ticket_medio)),
    ("Unidades vendidas", f"{unidades:,}".replace(",", ".")),
]
colunas_metricas = st.columns(4)
for coluna, (rotulo, valor) in zip(colunas_metricas, metricas):
    coluna.markdown(
        f'<div class="metric-card"><div class="metric-label">{rotulo}</div>'
        f'<div class="metric-value">{valor}</div></div>',
        unsafe_allow_html=True,
    )

st.markdown('<div class="section-heading">Evolução do faturamento</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-caption">Vendas por dia e média móvel de 7 dias</div>',
    unsafe_allow_html=True,
)
diario = filtrado.groupby("data")["valor_total"].sum().sort_index()
serie_diaria = diario.asfreq("D", fill_value=0)
media_movel = serie_diaria.rolling(7, min_periods=1).mean()
figura, eixo = plt.subplots(figsize=(12, 3.8))
estilo_grafico(figura, eixo)
eixo.fill_between(serie_diaria.index, serie_diaria.values, color="#18a999", alpha=0.10)
eixo.plot(serie_diaria.index, serie_diaria.values, color="#18a999", linewidth=1.8, label="Faturamento diário")
eixo.plot(media_movel.index, media_movel.values, color="#6c63ff", linewidth=2.2, label="Média móvel (7 dias)")
eixo.yaxis.set_major_formatter(FuncFormatter(formatar_eixo_moeda))
eixo.legend(frameon=False, loc="upper left", ncol=2, fontsize=9)
eixo.set_xlabel("")
eixo.set_ylabel("")
figura.autofmt_xdate()
figura.tight_layout()
st.pyplot(figura)
plt.close(figura)

coluna_categorias, coluna_semana = st.columns(2)
with coluna_categorias:
    st.markdown('<div class="section-heading">Faturamento por categoria</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Participação das categorias no período</div>', unsafe_allow_html=True)
    por_categoria = (
        filtrado.groupby("categoria")["valor_total"].sum().sort_values(ascending=True)
    )
    figura, eixo = plt.subplots(figsize=(6.3, 4.0))
    estilo_grafico(figura, eixo)
    eixo.grid(axis="x", color="#edf1f5", linewidth=0.8)
    eixo.grid(axis="y", visible=False)
    eixo.barh(por_categoria.index, por_categoria.values, color=CORES[: len(por_categoria)], height=0.62)
    eixo.xaxis.set_major_formatter(FuncFormatter(formatar_eixo_moeda))
    eixo.set_xlabel("")
    eixo.set_ylabel("")
    figura.tight_layout()
    st.pyplot(figura)
    plt.close(figura)

with coluna_semana:
    st.markdown('<div class="section-heading">Ritmo por dia da semana</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Faturamento médio por dia, conforme a análise do notebook</div>', unsafe_allow_html=True)
    por_dia = (
        filtrado.groupby("data")
        .agg(faturamento=("valor_total", "sum"), dia_semana=("dia_semana", "first"))
        .groupby("dia_semana")["faturamento"]
        .mean()
        .reindex(DIAS)
        .dropna()
    )
    figura, eixo = plt.subplots(figsize=(6.3, 4.0))
    estilo_grafico(figura, eixo)
    eixo.grid(axis="x", visible=False)
    eixo.bar(por_dia.index, por_dia.values, color="#6c63ff", width=0.62)
    eixo.yaxis.set_major_formatter(FuncFormatter(formatar_eixo_moeda))
    eixo.tick_params(axis="x", rotation=28)
    eixo.set_xlabel("")
    eixo.set_ylabel("")
    figura.tight_layout()
    st.pyplot(figura)
    plt.close(figura)

coluna_abc, coluna_combos = st.columns(2)
with coluna_abc:
    st.markdown('<div class="section-heading">Curva ABC de produtos</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Produtos que mais contribuem para o faturamento</div>', unsafe_allow_html=True)
    abc = (
        filtrado.groupby("produto")["valor_total"]
        .sum()
        .sort_values(ascending=False)
        .rename("faturamento")
        .to_frame()
    )
    abc["participacao"] = abc["faturamento"] / abc["faturamento"].sum() * 100
    abc["acumulado"] = abc["participacao"].cumsum()
    abc["classe"] = abc["acumulado"].apply(
        lambda acumulado: "A" if acumulado <= 80 else ("B" if acumulado <= 95 else "C")
    )
    top_abc = abc.head(12).sort_values("faturamento")
    cores_abc = {"A": "#18a999", "B": "#6c63ff", "C": "#bac3d1"}
    figura, eixo = plt.subplots(figsize=(6.3, 4.0))
    estilo_grafico(figura, eixo)
    eixo.grid(axis="x", color="#edf1f5", linewidth=0.8)
    eixo.grid(axis="y", visible=False)
    eixo.barh(
        top_abc.index,
        top_abc["faturamento"],
        color=[cores_abc[classe] for classe in top_abc["classe"]],
        height=0.62,
    )
    eixo.xaxis.set_major_formatter(FuncFormatter(formatar_eixo_moeda))
    eixo.set_xlabel("")
    eixo.set_ylabel("")
    figura.tight_layout()
    st.pyplot(figura)
    plt.close(figura)
    st.caption("Classes: A até 80% do faturamento acumulado, B até 95% e C no restante.")

with coluna_combos:
    st.markdown('<div class="section-heading">Produtos comprados juntos</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Combinações mais frequentes nos mesmos cupons</div>', unsafe_allow_html=True)
    cupons_por_produto = filtrado.groupby("id_venda")["produto"].apply(
        lambda produtos: sorted(set(produtos))
    )
    contagem_pares: dict[tuple[str, str], int] = {}
    for produtos in cupons_por_produto:
        for par in combinations(produtos, 2):
            contagem_pares[par] = contagem_pares.get(par, 0) + 1
    pares = sorted(contagem_pares.items(), key=lambda item: item[1], reverse=True)[:8]
    if pares:
        tabela_pares = pd.DataFrame(
            [
                {
                    "Combinação": f"{par[0]} + {par[1]}",
                    "Cupons": quantidade,
                    "% dos cupons": f"{quantidade / cupons:.1%}",
                }
                for par, quantidade in pares
            ]
        )
        st.dataframe(tabela_pares, hide_index=True, width="stretch", height=330)
    else:
        st.info("Não há cupons com mais de um produto no filtro selecionado.")

st.markdown('<div class="section-heading">Produtos em destaque</div>', unsafe_allow_html=True)
st.markdown('<div class="section-caption">Ranking de faturamento e unidades no período</div>', unsafe_allow_html=True)
ranking = (
    filtrado.groupby("produto")
    .agg(faturamento=("valor_total", "sum"), unidades=("quantidade", "sum"))
    .sort_values("faturamento", ascending=False)
    .head(10)
    .reset_index()
    .rename(
        columns={
            "produto": "Produto",
            "faturamento": "Faturamento",
            "unidades": "Unidades",
        }
    )
)
st.dataframe(
    ranking.style.format({"Faturamento": moeda, "Unidades": "{:,.0f}"}),
    hide_index=True,
    width="stretch",
)

with st.expander("Qualidade e tratamento da base"):
    st.caption(
        "A origem tem registros inconsistentes. O dashboard replica a limpeza "
        "e o tratamento de outliers por produto feitos no notebook."
    )
    st.dataframe(
        pd.DataFrame(
            [{"Etapa": etapa, "Linhas": quantidade} for etapa, quantidade in qualidade.items()]
        ),
        hide_index=True,
        width="stretch",
    )
    st.caption(f"Média diária no filtro: {moeda(media_diaria)}")
