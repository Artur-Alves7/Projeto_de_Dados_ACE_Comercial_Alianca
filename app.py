"""Ponto de entrada do Streamlit. Só carrega a base; a análise entra depois."""

from pathlib import Path

import pandas as pd
import streamlit as st

ARQUIVO = Path(__file__).parent / "base_simulada.csv"

st.set_page_config(page_title="Comercial Aliança", layout="wide")
st.title("Comercial Aliança")
st.caption("Ambiente pronto. A análise entra nesta página.")

try:
    base = pd.read_csv(ARQUIVO, dtype=str, encoding="utf-8-sig")
except FileNotFoundError:
    st.error(f"Arquivo não encontrado: {ARQUIVO.name}")
    st.stop()

st.write(f"{len(base)} linhas carregadas de `{ARQUIVO.name}`.")
st.dataframe(base, use_container_width=True)
