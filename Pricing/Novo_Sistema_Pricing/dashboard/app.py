import streamlit as st
import pandas as pd
from google.cloud import bigquery
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

# Configuração da página
st.set_page_config(
    page_title="Dashboard de Pricing - Maria Filó",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Configuração do BigQuery
PROJECT_ID = "oaz-bigquery"
DATASET_ID = "pricing_intelligence"

@st.cache_resource
def get_bigquery_client():
    return bigquery.Client(project=PROJECT_ID)

@st.cache_data(ttl=3600)
def run_query(query):
    client = get_bigquery_client()
    return client.query(query).to_dataframe()

# Header
st.title("📊 Dashboard de Pricing e Inteligência Competitiva")
st.markdown("---")

# Sidebar - Filtros
with st.sidebar:
    st.header("🔍 Filtros")
    
    # Filtro de período
    periodo = st.selectbox(
        "📅 Período",
        ["Hoje", "Últimos 7 dias", "Últimos 30 dias", "Customizado"]
    )
    
    if periodo == "Customizado":
        data_inicio = st.date_input("Data início")
        data_fim = st.date_input("Data fim")
    else:
        if periodo == "Hoje":
            dias = 0
        elif periodo == "Últimos 7 dias":
            dias = 7
        else:
            dias = 30
        data_inicio = datetime.now() - timedelta(days=dias)
        data_fim = datetime.now()
    
    # Filtro de concorrentes
    st.subheader("🏢 Concorrentes")
    
    query_concorrentes = f"""
    SELECT DISTINCT competitor_id, competitor_name 
    FROM `{PROJECT_ID}.{DATASET_ID}.dim_competitors`
    WHERE active = TRUE
    ORDER BY competitor_name
    """
    
    try:
        df_concorrentes = run_query(query_concorrentes)
        todos_concorrentes = st.checkbox("Selecionar Todos", value=True)
        
        if todos_concorrentes:
            concorrentes_selecionados = df_concorrentes['competitor_id'].tolist()
        else:
            concorrentes_selecionados = st.multiselect(
                "Escolha os concorrentes",
                options=df_concorrentes['competitor_id'].tolist(),
                format_func=lambda x: df_concorrentes[df_concorrentes['competitor_id']==x]['competitor_name'].values[0],
                default=df_concorrentes['competitor_id'].tolist()
            )
    except Exception as e:
        st.error(f"Erro ao carregar concorrentes: {e}")
        concorrentes_selecionados = []
    
    # Filtro de Grupo de Categoria (Macro)
    st.subheader("📂 Grupos de Categoria")
    
    try:
        query_grupos = f"""
        SELECT DISTINCT category_group 
        FROM `{PROJECT_ID}.{DATASET_ID}.dim_products`
        WHERE category_group IS NOT NULL
        ORDER BY 1
        """
        df_grupos = run_query(query_grupos)
        
        todos_grupos = st.checkbox("Selecionar Todos os Grupos", value=True)
        
        if todos_grupos:
            grupos_selecionados = df_grupos['category_group'].tolist()
        else:
            grupos_selecionados = st.multiselect(
                "Filtrar por Grupo",
                options=df_grupos['category_group'].tolist(),
                default=df_grupos['category_group'].tolist()
            )
    except Exception as e:
        st.error(f"Erro ao carregar grupos: {e}")
        grupos_selecionados = []

    # Filtro de Subgrupo (Micro) - Dinâmico baseado no Grupo
    if grupos_selecionados:
        grupos_str = "', '".join(grupos_selecionados)
        query_subgrupos = f"""
        SELECT DISTINCT category_normalized 
        FROM `{PROJECT_ID}.{DATASET_ID}.dim_products`
        WHERE category_group IN ('{grupos_str}')
          AND category_normalized IS NOT NULL
        ORDER BY 1
        """
        try:
            df_subgrupos = run_query(query_subgrupos)
            subgrupos_selecionados = st.multiselect(
                "Filtrar por Subgrupo (Opcional)",
                options=df_subgrupos['category_normalized'].tolist(),
                default=[]
            )
        except:
            subgrupos_selecionados = []
    else:
        subgrupos_selecionados = []


# KPIs
st.header("📈 Indicadores Principais")

col1, col2, col3, col4 = st.columns(4)

# Query para KPIs
concorrentes_str = "', '".join(concorrentes_selecionados)
grupos_str = "', '".join(grupos_selecionados)

# Base WHERE clause para reutilização
where_clause = f"""
    competitor_id IN ('{concorrentes_str}')
    AND category_group IN ('{grupos_str}')
    AND captured_at >= TIMESTAMP('{data_inicio}')
    AND captured_at <= TIMESTAMP('{data_fim}')
"""

if subgrupos_selecionados:
    subgrupos_str = "', '".join(subgrupos_selecionados)
    where_clause += f" AND category_normalized IN ('{subgrupos_str}')"

query_kpis = f"""
SELECT
    COUNT(DISTINCT product_id) as total_produtos,
    COUNT(DISTINCT competitor_id) as total_marcas,
    ROUND(AVG(price_final), 2) as preco_medio,
    ROUND(AVG((price_original - price_final) / NULLIF(price_original, 0) * 100), 2) as desconto_medio
FROM `{PROJECT_ID}.{DATASET_ID}.dim_products`
WHERE {where_clause}
"""

try:
    df_kpis = run_query(query_kpis)
    
    with col1:
        st.metric(
            label="Total de Produtos",
            value=f"{int(df_kpis['total_produtos'].values[0]):,}",
            delta="+45"
        )
    
    with col2:
        st.metric(
            label="Marcas Monitoradas",
            value=int(df_kpis['total_marcas'].values[0])
        )
    
    with col3:
        st.metric(
            label="Preço Médio",
            value=f"R$ {df_kpis['preco_medio'].values[0]:.2f}"
        )
    
    with col4:
        desconto = df_kpis['desconto_medio'].values[0]
        st.metric(
            label="Desconto Médio",
            value=f"{desconto:.1f}%" if desconto else "N/A"
        )
except Exception as e:
    st.error(f"Erro ao carregar KPIs: {e}")

st.markdown("---")

# Seção 1: Análise Macro (Por Grupo)
st.header("📊 Análise Macro: Distribuição por Grupo")

query_macro = f"""
SELECT
    category_group as grupo,
    competitor_id as concorrente,
    COUNT(DISTINCT product_id) as total_skus
FROM `{PROJECT_ID}.{DATASET_ID}.dim_products`
WHERE {where_clause}
GROUP BY 1, 2
ORDER BY 3 DESC
"""

try:
    df_macro = run_query(query_macro)
    
    fig_macro = px.bar(
        df_macro,
        x="grupo",
        y="total_skus",
        color="concorrente",
        barmode="group",
        title="Mix de Produtos por Grupo e Concorrente",
        text_auto=True
    )
    st.plotly_chart(fig_macro, use_container_width=True)
    
except Exception as e:
    st.error(f"Erro na análise macro: {e}")

st.markdown("---")

# Seção 2: Análise de Sortimento (Micro)
st.header("🛍️ Análise de Sortimento (SKUs por Subgrupo)")

query_sortimento = f"""
SELECT
    p.category_normalized as categoria,
    c.competitor_name as concorrente,
    COUNT(DISTINCT p.product_id) as total_skus
FROM `{PROJECT_ID}.{DATASET_ID}.dim_products` p
JOIN `{PROJECT_ID}.{DATASET_ID}.dim_competitors` c 
    ON p.competitor_id = c.competitor_id
WHERE {where_clause.replace('competitor_id', 'p.competitor_id').replace('category_group', 'p.category_group').replace('category_normalized', 'p.category_normalized').replace('captured_at', 'p.captured_at')}
GROUP BY categoria, concorrente
ORDER BY categoria, total_skus DESC
"""

try:
    df_sortimento = run_query(query_sortimento)
    
    # Pivot para criar tabela
    pivot_sortimento = df_sortimento.pivot(
        index='categoria',
        columns='concorrente',
        values='total_skus'
    ).fillna(0)
    
    # Adicionar percentuais
    pivot_sortimento_pct = pivot_sortimento.div(pivot_sortimento.sum(axis=0), axis=1) * 100
    
    # Formatar para exibição
    pivot_display = pivot_sortimento.astype(int).astype(str) + " (" + pivot_sortimento_pct.round(1).astype(str) + "%)"
    
    st.dataframe(pivot_display, use_container_width=True)
    
except Exception as e:
    st.error(f"Erro ao carregar sortimento: {e}")

st.markdown("---")

# Seção 3: Análise de Precificação
st.header("💰 Análise de Precificação Detalhada")

query_precificacao = f"""
SELECT
    p.category_group as grupo,
    p.category_normalized as categoria,
    c.competitor_name as concorrente,
    MIN(p.price_final) as preco_min,
    AVG(p.price_final) as preco_medio,
    MAX(p.price_final) as preco_max,
    COUNT(DISTINCT p.product_id) as total_skus
FROM `{PROJECT_ID}.{DATASET_ID}.dim_products` p
JOIN `{PROJECT_ID}.{DATASET_ID}.dim_competitors` c 
    ON p.competitor_id = c.competitor_id
WHERE {where_clause.replace('competitor_id', 'p.competitor_id').replace('category_group', 'p.category_group').replace('category_normalized', 'p.category_normalized').replace('captured_at', 'p.captured_at')}
    AND p.price_final IS NOT NULL
GROUP BY grupo, categoria, concorrente
ORDER BY grupo, categoria, concorrente
"""

try:
    df_precificacao = run_query(query_precificacao)
    
    # Criar abas por Grupo para organizar a visualização
    grupos_unicos = sorted(df_precificacao['grupo'].unique())
    
    if not grupos_unicos:
        st.warning("Sem dados de precificação para os filtros selecionados.")
    else:
        tabs = st.tabs(grupos_unicos)
        
        for i, grupo in enumerate(grupos_unicos):
            with tabs[i]:
                st.subheader(f"Análise: {grupo}")
                
                df_grupo = df_precificacao[df_precificacao['grupo'] == grupo]
                categorias_grupo = df_grupo['categoria'].unique()
                
                # Grid de gráficos
                cols_per_row = 2
                for j in range(0, len(categorias_grupo), cols_per_row):
                    cols = st.columns(cols_per_row)
                    
                    for k, categoria in enumerate(categorias_grupo[j:j+cols_per_row]):
                        with cols[k]:
                            df_cat = df_grupo[df_grupo['categoria'] == categoria]
                            
                            fig = go.Figure()
                            
                            for _, row in df_cat.iterrows():
                                # Linha vertical (min-max)
                                fig.add_trace(go.Scatter(
                                    x=[row['concorrente'], row['concorrente']],
                                    y=[row['preco_min'], row['preco_max']],
                                    mode='lines',
                                    line=dict(color='lightgray', width=2),
                                    showlegend=False,
                                    hoverinfo='skip'
                                ))
                                
                                # Ponto médio
                                fig.add_trace(go.Scatter(
                                    x=[row['concorrente']],
                                    y=[row['preco_medio']],
                                    mode='markers',
                                    marker=dict(size=12, color='#5B9BD5'),
                                    name=row['concorrente'],
                                    showlegend=False,
                                    hovertemplate=f"<b>{row['concorrente']}</b><br>" +
                                                f"Mín: R$ {row['preco_min']:.2f}<br>" +
                                                f"Médio: R$ {row['preco_medio']:.2f}<br>" +
                                                f"Máx: R$ {row['preco_max']:.2f}<br>" +
                                                f"SKUs: {int(row['total_skus'])}<extra></extra>"
                                ))
                            
                            fig.update_layout(
                                title=f"{categoria}",
                                xaxis_title="",
                                yaxis_title="Preço (R$)",
                                height=350,
                                margin=dict(l=20, r=20, t=40, b=20),
                                hovermode='closest'
                            )
                            
                            st.plotly_chart(fig, use_container_width=True)
except Exception as e:
    st.error(f"Erro ao carregar precificação: {e}")

st.markdown("---")

# Seção 4: Análise de Distribuição de Preços (Boxplot)
st.header("📦 Distribuição de Preços - Análise Estatística")

st.markdown("""
**O que é um Boxplot?**

Um boxplot mostra a distribuição estatística dos preços e é formado por **5 pontos principais**:

1. **Mínimo (Min)** → Menor valor sem outliers
2. **Q1 – Primeiro quartil (25%)** → 25% dos produtos custam menos que este valor
3. **Mediana (Q2 – 50%)** → Ponto central da distribuição
4. **Q3 – Terceiro quartil (75%)** → 75% dos produtos custam menos que este valor
5. **Máximo (Max)** → Maior valor sem outliers

**Outliers** são mostrados como pontos individuais - produtos com preços muito acima ou abaixo da curva normal.
""")

# Filtro para selecionar categorias específicas
try:
    query_cats_boxplot = f"""
    SELECT DISTINCT category_normalized, category_group
    FROM `{PROJECT_ID}.{DATASET_ID}.dim_products`
    WHERE {where_clause.replace('competitor_id', 'competitor_id').replace('category_group', 'category_group').replace('category_normalized', 'category_normalized').replace('captured_at', 'captured_at')}
        AND category_normalized IS NOT NULL
    ORDER BY category_group, category_normalized
    """
    df_cats_box = run_query(query_cats_boxplot)
    
    if not df_cats_box.empty:
        categorias_box = st.multiselect(
            "Selecione as Categorias para Análise",
            options=df_cats_box['category_normalized'].tolist(),
            default=df_cats_box['category_normalized'].tolist()[:5] if len(df_cats_box) >= 5 else df_cats_box['category_normalized'].tolist()
        )
        
        if categorias_box:
            cats_str = "', '".join(categorias_box)
            
            query_boxplot = f"""
            SELECT
                p.category_normalized as categoria,
                c.competitor_name as concorrente,
                p.price_final as preco,
                p.name as produto
            FROM `{PROJECT_ID}.{DATASET_ID}.dim_products` p
            JOIN `{PROJECT_ID}.{DATASET_ID}.dim_competitors` c 
                ON p.competitor_id = c.competitor_id
            WHERE {where_clause.replace('competitor_id', 'p.competitor_id').replace('category_group', 'p.category_group').replace('category_normalized', 'p.category_normalized').replace('captured_at', 'p.captured_at')}
                AND p.price_final IS NOT NULL
                AND p.category_normalized IN ('{cats_str}')
            """
            
            df_boxplot = run_query(query_boxplot)
            
            if not df_boxplot.empty:
                fig_box = px.box(
                    df_boxplot, 
                    x="categoria", 
                    y="preco", 
                    color="concorrente",
                    points="outliers",  # Mostrar apenas outliers como pontos
                    title="Distribuição de Preços por Categoria e Concorrente",
                    hover_data=["produto"],
                    labels={
                        "preco": "Preço (R$)",
                        "categoria": "Categoria",
                        "concorrente": "Concorrente"
                    }
                )
                
                fig_box.update_layout(
                    yaxis_title="Preço (R$)",
                    xaxis_title="Categoria",
                    legend_title="Concorrente",
                    height=600,
                    hovermode='closest'
                )
                
                st.plotly_chart(fig_box, use_container_width=True)
                
                # Estatísticas detalhadas
                st.subheader("📊 Estatísticas Detalhadas")
                
                stats_data = []
                for concorrente in df_boxplot['concorrente'].unique():
                    for categoria in categorias_box:
                        df_subset = df_boxplot[
                            (df_boxplot['concorrente'] == concorrente) & 
                            (df_boxplot['categoria'] == categoria)
                        ]
                        
                        if not df_subset.empty:
                            stats_data.append({
                                'Concorrente': concorrente,
                                'Categoria': categoria,
                                'Mínimo': f"R$ {df_subset['preco'].min():.2f}",
                                'Q1 (25%)': f"R$ {df_subset['preco'].quantile(0.25):.2f}",
                                'Mediana (50%)': f"R$ {df_subset['preco'].median():.2f}",
                                'Q3 (75%)': f"R$ {df_subset['preco'].quantile(0.75):.2f}",
                                'Máximo': f"R$ {df_subset['preco'].max():.2f}",
                                'N° Produtos': len(df_subset)
                            })
                
                if stats_data:
                    df_stats = pd.DataFrame(stats_data)
                    st.dataframe(df_stats, use_container_width=True)
            else:
                st.warning("Sem dados para os filtros selecionados.")
        else:
            st.info("Selecione pelo menos uma categoria para visualizar a análise.")
    else:
        st.warning("Sem categorias disponíveis para os filtros selecionados.")
        
except Exception as e:
    st.error(f"Erro ao carregar Boxplot: {e}")

st.markdown("---")

# Footer
st.caption(f"Última atualização: {datetime.now().strftime('%d/%m/%Y às %H:%M')}")
