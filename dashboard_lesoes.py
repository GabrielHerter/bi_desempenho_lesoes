import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="BI Futebol - Trajetória Pós-Lesão", layout="wide")

@st.cache_data(ttl=600)
def carregar_dados_db():
    engine = create_engine('postgresql://postgres:postgres@localhost:5432/bi_futebol')
    return pd.read_sql("SELECT * FROM desempenho_lesoes", engine)

try:
    df = carregar_dados_db()
except Exception as e:
    st.error("Falha ao conectar no PostgreSQL.")
    st.stop()

st.title("BI Esportivo: A Trajetória da Recuperação")
st.markdown("Acompanhando a disponibilidade física e técnica do jogador ao longo de 2 anos após uma lesão severa.")

jogador_selecionado = st.sidebar.selectbox("Selecione o Atleta:", df['jogador'].unique())
df_filtrado = df[df['jogador'] == jogador_selecionado].iloc[0]

fases = ['Pré-Lesão', 'Ano 1 (Retorno)', 'Ano 2 (Consolidação)']
temporadas = [df_filtrado['temporada_antes'], df_filtrado['temporada_depois_1'], df_filtrado['temporada_depois_2']]
jogos = [df_filtrado['jogos_antes'], df_filtrado['jogos_depois_1'], df_filtrado['jogos_depois_2']]
gols = [df_filtrado['gols_antes'], df_filtrado['gols_depois_1'], df_filtrado['gols_depois_2']]
medias = [df_filtrado['media_gols_antes'], df_filtrado['media_gols_depois_1'], df_filtrado['media_gols_depois_2']]

st.subheader(f"Visão Geral: {jogador_selecionado}")
st.write(f"**Lesão Sofrida:** {df_filtrado['lesao']}")

col1, col2 = st.columns(2)
variacao_final_jogos = (((jogos[2] - jogos[0]) / jogos[0]) * 100) if jogos[0] > 0 else 0
variacao_final_media = (((medias[2] - medias[0]) / medias[0]) * 100) if medias[0] > 0 else 0

col1.metric("Recuperação Física (Jogos no Ano 2 vs Pré-Lesão)", int(jogos[2]), f"{variacao_final_jogos:.1f}%")
col2.metric("Recuperação Técnica (Média Ano 2 vs Pré-Lesão)", medias[2], f"{variacao_final_media:.1f}%")

st.divider()

col_grafico1, col_grafico2 = st.columns(2)

with col_grafico1:
    st.markdown("Linha do Tempo: Volume de Jogos")
    fig1 = go.Figure()
    fig1.add_trace(go.Scatter(
        x=temporadas, y=jogos, mode='lines+markers+text',
        name='Partidas', text=[int(j) for j in jogos], textposition='top center',
        line=dict(color='#1f77b4', width=4), marker=dict(size=10)
    ))
    fig1.update_layout(yaxis_title="Quantidade de Jogos", xaxis_title="Temporadas", margin=dict(t=30))
    st.plotly_chart(fig1, use_container_width=True)

with col_grafico2:
    st.markdown("Linha do Tempo: Média de Gols")
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(
        x=temporadas, y=medias, mode='lines+markers+text',
        name='Gols/Jogo', text=medias, textposition='top center',
        line=dict(color='#d62728', width=4), marker=dict(size=10)
    ))
    fig2.update_layout(yaxis_title="Média (Gols por Jogo)", xaxis_title="Temporadas", margin=dict(t=30))
    st.plotly_chart(fig2, use_container_width=True)

st.divider()

st.markdown("Evolução Absoluta: Gols x Jogos")
df_timeline = pd.DataFrame({
    'Temporada': temporadas * 2,
    'Métrica': ['Partidas'] * 3 + ['Gols Marcados'] * 3,
    'Valor': list(jogos) + list(gols)
})

fig3 = px.bar(df_timeline, x='Temporada', y='Valor', color='Métrica', barmode='group', text='Valor')
fig3.update_traces(textposition='outside')
fig3.update_layout(margin=dict(t=30))
st.plotly_chart(fig3, use_container_width=True)