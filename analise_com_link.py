import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import plotly.express as px

# 1. Configurações de Conexão (Mesma lógica anterior)
def get_connection():
    usuario = 'data_iesb'
    senha = 'iesb'
    host = 'bigdata.dataiesb.com'
    banco = 'iesb'
    return create_engine(f'postgresql://{usuario}:{senha}@{host}:5432/{banco}')

# Cache para não sobrecarregar o banco de dados a cada clique
@st.cache_data
def carregar_dados():
    engine = get_connection()
    # Usando a tabela de amostra conforme a imagem (amos_per)
    query = """
    SELECT nome_uf_prova, tp_lingua, nota_mt_matematica, nota_lc_linguagens_e_codigos 
    FROM ed_enem_2024_resultados_amos_per
    """
    return pd.read_sql(query, engine)

# --- Interface Streamlit ---
st.set_page_config(page_title="Análise ENEM 2024", layout="wide")
st.title("📊 Análise de Resultados - ENEM 2024")

df = carregar_dados()

# --- Barra Lateral (Filtros) ---
st.sidebar.header("Filtros de Pesquisa")

# Filtro 1: Seleção de UF
lista_ufs = sorted(df['nome_uf_prova'].unique().tolist())
ufs_selecionadas = st.sidebar.multiselect("Selecione as UFs:", lista_ufs, default=lista_ufs[:5])

# Filtro 2: Faixa de Notas (Slider)
faixa_notas = st.sidebar.slider("Selecione a faixa de notas (Matemática):", 0.0, 1000.0, (0.0, 1000.0))

# Aplicando os filtros no dataframe
df_filtrado = df[
    (df['nome_uf_prova'].isin(ufs_selecionadas)) & 
    (df['nota_mt_matematica'] >= faixa_notas[0]) & 
    (df['nota_mt_matematica'] <= faixa_notas[1])
]

# --- Conteúdo Principal ---
col1, col2 = st.columns(2)

with col1:
    st.subheader("Distribuição de Frequência: UF")
    fig_uf = px.bar(df_filtrado['nome_uf_prova'].value_counts().reset_index(), 
                    x='nome_uf_prova', y='count', title="Candidatos por UF selecionada")
    st.plotly_chart(fig_uf, use_container_width=True)

with col2:
    st.subheader("Distribuição de Frequência: Língua")
    # Mapeando os códigos para nomes
    df_filtrado['Lingua'] = df_filtrado['tp_lingua'].map({0: 'Inglês', 1: 'Espanhol'})
    fig_lingua = px.pie(df_filtrado, names='Lingua', title="Opção de Língua Estrangeira")
    st.plotly_chart(fig_lingua, use_container_width=True)

st.divider()

# --- Estatísticas e Gráficos de Notas ---
st.subheader("📈 Análise de Notas (Matemática e Linguagens)")

aba1, aba2 = st.tabs(["Histogramas", "Box Plots"])

with aba1:
    col_h1, col_h2 = st.columns(2)
    with col_h1:
        fig_hist_mt = px.histogram(df_filtrado, x="nota_mt_matematica", nbins=30, 
                                   title="Histograma: Matemática", color_discrete_sequence=['#3498db'])
        st.plotly_chart(fig_hist_mt, use_container_width=True)
    with col_h2:
        fig_hist_lc = px.histogram(df_filtrado, x="nota_lc_linguagens_e_codigos", nbins=30, 
                                   title="Histograma: Linguagens", color_discrete_sequence=['#e74c3c'])
        st.plotly_chart(fig_hist_lc, use_container_width=True)

with aba2:
    col_b1, col_b2 = st.columns(2)
    with col_b1:
        fig_box_mt = px.box(df_filtrado, y="nota_mt_matematica", title="Boxplot: Matemática", points="all")
        st.plotly_chart(fig_box_mt, use_container_width=True)
    with col_b2:
        fig_box_lc = px.box(df_filtrado, y="nota_lc_linguagens_e_codigos", title="Boxplot: Linguagens", points="all")
        st.plotly_chart(fig_box_lc, use_container_width=True)

# Exibindo Estatísticas Descritivas
st.write("### Resumo Estatístico")
st.dataframe(df_filtrado[['nota_mt_matematica', 'nota_lc_linguagens_e_codigos']].describe().T)