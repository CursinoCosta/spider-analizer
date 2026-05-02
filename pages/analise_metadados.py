import streamlit as st
import json
import pandas as pd
import os

st.set_page_config(page_title="Análise de Metadados", layout="wide")

st.title("📊 Análise Analítica dos Metadados (Spider)")
st.markdown("Visão geral sobre a distribuição estrutural e de queries de cada banco de dados do benchmark.")

# ==========================================
# 1. CARREGAMENTO DOS DADOS
# ==========================================
@st.cache_data
def load_data():
    # O Streamlit executa a partir da raiz, então os arquivos estão no diretório atual
    with open("dev_with_difficulty.json", 'r', encoding='utf-8') as f:
        queries = json.load(f)
    with open("tables.json", 'r', encoding='utf-8') as f:
        tables = json.load(f)
    return queries, tables

try:
    queries_data, tables_data = load_data()
except FileNotFoundError:
    st.error("Arquivos de dados não encontrados na raiz do projeto. Certifique-se de ter rodado o script de dificuldade.")
    st.stop()

# ==========================================
# 2. PROCESSAMENTO E AGREGAÇÃO (PANDAS)
# ==========================================
# 2.1. Extrair métricas de Estrutura (Tabelas)
db_stats = []
for db in tables_data:
    db_id = db['db_id']
    num_tables = len(db['table_names_original'])
    # Subtrai 1 para ignorar a coluna especial '*' do Spider
    num_cols = len(db['column_names_original']) - 1 
    num_fks = len(db.get('foreign_keys', []))
    
    db_stats.append({
        'Banco de Dados': db_id,
        'Qtd Tabelas': num_tables,
        'Qtd Colunas': num_cols,
        'Média Colunas/Tabela': round(num_cols / num_tables, 1) if num_tables > 0 else 0,
        'Chaves Estrangeiras': num_fks
    })

df_db = pd.DataFrame(db_stats)

# 2.2. Extrair métricas de Queries
query_stats = []
for q in queries_data:
    query_stats.append({
        'Banco de Dados': q['db_id'],
        'Dificuldade': q.get('difficulty', 'unknown').capitalize()
    })

df_q = pd.DataFrame(query_stats)

# 2.3. Agregar contagens de dificuldade por banco
df_q_agg = df_q.groupby(['Banco de Dados', 'Dificuldade']).size().unstack(fill_value=0)
df_q_agg['Total Queries'] = df_q_agg.sum(axis=1)

# Descobrir a dificuldade mais frequente (Moda)
df_q_agg['Dificuldade Mais Frequente'] = df_q.groupby('Banco de Dados')['Dificuldade'].agg(lambda x: x.value_counts().index[0])
df_q_agg = df_q_agg.reset_index()

# 2.4. Mesclar as duas tabelas
df_final = pd.merge(df_db, df_q_agg, on='Banco de Dados', how='left')
# Preencher com 0 os bancos que por acaso não tiverem queries no conjunto dev
df_final = df_final.fillna(0)

# Garantir que colunas de dificuldade existam, mesmo que vazias
for diff in ['Easy', 'Medium', 'Hard', 'Extra']:
    if diff not in df_final.columns:
        df_final[diff] = 0

# Reordenar as colunas para melhor leitura
col_order = [
    'Banco de Dados', 'Total Queries', 'Easy', 'Medium', 'Hard', 'Extra', 
    'Dificuldade Mais Frequente', 'Qtd Tabelas', 'Qtd Colunas', 
    'Média Colunas/Tabela', 'Chaves Estrangeiras'
]
df_final = df_final[[col for col in col_order if col in df_final.columns]]

# Ordenar por Total de Queries decrescente
df_final = df_final.sort_values(by='Total Queries', ascending=False).reset_index(drop=True)

# ==========================================
# 3. INTERFACE VISUAL
# ==========================================

# 3.1. KPIs Globais
st.header("Métricas Globais")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total de Bancos", len(df_final))
col2.metric("Total de Queries", int(df_final['Total Queries'].sum()))
col3.metric("Total de Tabelas", int(df_final['Qtd Tabelas'].sum()))
# Encontra a dificuldade predominante em todo o dataset
moda_global = df_q['Dificuldade'].mode()[0]
col4.metric("Dificuldade Predominante Global", moda_global)

st.divider()

# 3.2. Gráfico Top 15 Bancos
st.header("Top 15 Bancos com Mais Queries")
st.markdown("Distribuição do nível de dificuldade das queries nos bancos mais povoados.")

df_top15 = df_final.head(15).set_index('Banco de Dados')[['Easy', 'Medium', 'Hard', 'Extra']]

# Definindo as cores em hexadecimal na ordem exata das colunas:
# Easy (Verde), Medium (Amarelo/Dourado), Hard (Laranja), Extra (Vermelho)
cores_customizadas = ["#4CAF50", "#DDB333", "#FF0000", "#000000"]

st.bar_chart(
    df_top15, 
    use_container_width=True,
    color=cores_customizadas
)

st.divider()

# 3.3. Tabela Detalhada
st.header("Detalhamento por Banco de Dados")
st.markdown("Use a tabela abaixo para ordenar, explorar ou buscar por métricas específicas.")

# Exibe o dataframe interativo do Streamlit
st.dataframe(
    df_final,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Total Queries": st.column_config.NumberColumn(format="%d"),
        "Easy": st.column_config.NumberColumn(format="%d"),
        "Medium": st.column_config.NumberColumn(format="%d"),
        "Hard": st.column_config.NumberColumn(format="%d"),
        "Extra": st.column_config.NumberColumn(format="%d"),
        "Qtd Tabelas": st.column_config.NumberColumn(format="%d"),
        "Qtd Colunas": st.column_config.NumberColumn(format="%d"),
        "Chaves Estrangeiras": st.column_config.NumberColumn(format="%d"),
    }
)