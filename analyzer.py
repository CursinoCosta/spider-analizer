import streamlit as st
import json
import graphviz

st.set_page_config(page_title="Spider DB Explorer", layout="wide")

# ==========================================
# 1. FUNÇÕES BASE (CACHE E PROCESSAMENTO)
# ==========================================
@st.cache_data
def load_spider_data(queries_path="dev_with_difficulty.json", tables_path="tables.json"):
    with open(queries_path, 'r', encoding='utf-8') as f:
        queries_data = json.load(f)
    with open(tables_path, 'r', encoding='utf-8') as f:
        tables_data = json.load(f)
    return queries_data, tables_data

def get_db_info(db_id, tables_data):
    return next((db for db in tables_data if db['db_id'] == db_id), None)

def get_schema_text(db_info):
    schema = {}
    table_names = db_info['table_names_original']
    column_names = db_info['column_names_original']
    
    for i, t_name in enumerate(table_names):
        cols = [col[1] for col in column_names if col[0] == i]
        schema[t_name] = cols
    return schema

def draw_schema_graph(db_info):
    graph = graphviz.Digraph(engine='dot')
    graph.attr(rankdir='LR', size='8,5')
    
    table_names = db_info['table_names_original']
    column_names = db_info['column_names_original']
    foreign_keys = db_info.get('foreign_keys', [])

    for i, t_name in enumerate(table_names):
        cols = [col[1] for col in column_names if col[0] == i]
        label = f"<<TABLE BORDER='0' CELLBORDER='1' CELLSPACING='0' CELLPADDING='4'>"
        label += f"<TR><TD BGCOLOR='lightgrey'><B>{t_name}</B></TD></TR>"
        for c in cols:
            label += f"<TR><TD PORT='{c}'>{c}</TD></TR>"
        label += "</TABLE>>"
        graph.node(str(i), label=label, shape='none')

    for fk in foreign_keys:
        col_idx_src, col_idx_tgt = fk[0], fk[1]
        table_src_idx = column_names[col_idx_src][0]
        table_tgt_idx = column_names[col_idx_tgt][0]
        col_src_name = column_names[col_idx_src][1]
        col_tgt_name = column_names[col_idx_tgt][1]
        
        graph.edge(
            f"{table_src_idx}:{col_src_name}", 
            f"{table_tgt_idx}:{col_tgt_name}", 
            label="FK", fontsize="10", color="blue"
        )
    return graph

# ==========================================
# 2. INICIALIZAÇÃO DE DADOS
# ==========================================
try:
    queries_data, tables_data = load_spider_data()
except FileNotFoundError:
    st.error("Arquivos dev_with_difficulty.json ou tables.json não encontrados.")
    st.stop()

db_ids = sorted(list(set(item['db_id'] for item in queries_data)))

# ==========================================
# 3. BARRA LATERAL (FILTROS)
# ==========================================
st.sidebar.header("Filtros")

selected_dbs = st.sidebar.multiselect(
    "Selecione o(s) Banco(s) de Dados:", 
    options=db_ids,
    default=["concert_singer"]
)

dificuldades = ["Todas", "easy", "medium", "hard", "extra"]
selected_diff = st.sidebar.selectbox("Dificuldade da Query:", dificuldades)

# ==========================================
# 4. EXIBIÇÃO DE SCHEMAS E RELACIONAMENTOS
# ==========================================
st.title("🕷️ Spider: Schemas e Queries")

if selected_dbs:
    st.header("Estrutura dos Bancos de Dados")
    tabs = st.tabs(selected_dbs)
    
    for idx, db_id in enumerate(selected_dbs):
        with tabs[idx]:
            db_info = get_db_info(db_id, tables_data)
            if db_info:
                col_graph, col_text = st.columns([2, 1])
                
                with col_graph:
                    st.markdown("**Diagrama de Relacionamentos (Graphviz)**")
                    if not db_info.get('foreign_keys'):
                        st.info("Sem chaves estrangeiras (Foreign Keys).")
                    graph = draw_schema_graph(db_info)
                    st.graphviz_chart(graph)
                
                with col_text:
                    st.markdown("**Schema em Formato Texto**")
                    schema_txt = get_schema_text(db_info)
                    for table, cols in schema_txt.items():
                        st.markdown(f"📦 **{table}**")
                        st.caption(f"↳ {', '.join(cols)}")
            else:
                st.error(f"Metadados não encontrados para {db_id}.")
    st.divider()

# ==========================================
# 5. FILTRAR E EXIBIR QUERIES
# ==========================================
st.header("Explorador de Queries")

filtered_queries = queries_data

if selected_dbs:
    filtered_queries = [q for q in filtered_queries if q['db_id'] in selected_dbs]
else:
    st.info("💡 Nenhum banco selecionado. Exibindo queries de **TODOS** os bancos.")

if selected_diff != "Todas":
    filtered_queries = [q for q in filtered_queries if q.get('difficulty', 'easy') == selected_diff]

st.caption(f"{len(filtered_queries)} queries encontradas com os filtros atuais.")

for q in filtered_queries:
    diff = q.get('difficulty', 'UNKNOWN').upper()
    
    # Extrai o ID que acabamos de injetar (com fallback caso falhe)
    q_id = q.get('query_id', 'SEM-ID')
    
    # Adiciona o ID de forma destacada no título
    titulo = f"🆔 {q_id} | [{q['db_id']}] [{diff}] {q['question']}"
    
    with st.expander(titulo, expanded=False):
        st.code(q['query'], language='sql')