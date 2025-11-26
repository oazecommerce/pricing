-- ==============================================================================================
-- BigQuery Schema for Competitor Pricing & Intelligence System
-- ==============================================================================================

-- 1. Dataset Creation (Exemplo, assumindo que o dataset será criado manualmente ou via Terraform)
-- CREATE SCHEMA IF NOT EXISTS `pricing_intelligence` OPTIONS(location='US');

-- ==============================================================================================
-- 2. Dimension Tables
-- ==============================================================================================

-- Tabela de Concorrentes
CREATE TABLE IF NOT EXISTS `dim_competitors` (
    competitor_id STRING OPTIONS(description="Identificador único do concorrente"),
    competitor_name STRING NOT NULL OPTIONS(description="Nome do concorrente"),
    base_url STRING OPTIONS(description="URL base do site do concorrente"),
    market_segment STRING OPTIONS(description="Segmento de mercado (ex: Fast Fashion, Luxury)"),
    active BOOLEAN DEFAULT TRUE OPTIONS(description="Status do concorrente no monitoramento"),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
OPTIONS(
    description="Tabela dimensional contendo informações cadastrais dos concorrentes monitorados."
);



-- Tabela de Produtos (SCD Type 1 ou 2 - aqui simplificado para estado atual com campos de IA)
CREATE TABLE IF NOT EXISTS `dim_products` (
    product_id STRING OPTIONS(description="Identificador único do produto (Hash da URL ou SKU+Concorrente)"),
    competitor_id STRING NOT NULL OPTIONS(description="FK para dim_competitors"),
    sku STRING OPTIONS(description="SKU do produto no site do concorrente"),
    name STRING NOT NULL OPTIONS(description="Nome do produto"),
    description STRING OPTIONS(description="Descrição completa do produto"),
    url STRING NOT NULL OPTIONS(description="URL da página do produto"),
    image_url STRING OPTIONS(description="URL da imagem principal"),
    additional_images ARRAY<STRING> OPTIONS(description="URLs das imagens adicionais do produto"),
    
    -- Campos de Categorização (Raw vs Normalized)
    category_raw STRING OPTIONS(description="Categoria extraída diretamente do site"),
    category_normalized STRING OPTIONS(description="Categoria normalizada para análise interna"),
    
    -- Campos Enriquecidos por IA
    material_raw STRING OPTIONS(description="Texto bruto sobre composição/material"),
    material_ai_class STRING OPTIONS(description="Classificação padronizada da matéria-prima via IA"),
    style_ai_tags ARRAY<STRING> OPTIONS(description="Tags de estilo geradas por IA (ex: 'Boho', 'Casual')"),
    
    first_seen_at TIMESTAMP OPTIONS(description="Data da primeira coleta"),
    last_seen_at TIMESTAMP OPTIONS(description="Data da última coleta válida")
)
PARTITION BY DATE(first_seen_at)
CLUSTER BY competitor_id, category_normalized
OPTIONS(
    description="Tabela dimensional de produtos contendo dados brutos e enriquecidos por IA."
);

-- ==============================================================================================
-- 3. Fact Tables
-- ==============================================================================================

-- Tabela de Histórico de Preços
CREATE TABLE IF NOT EXISTS `fact_price_history` (
    price_check_id STRING OPTIONS(description="ID único da verificação de preço"),
    product_id STRING NOT NULL OPTIONS(description="FK para dim_products"),
    competitor_id STRING NOT NULL OPTIONS(description="FK para dim_competitors"),
    
    price_original FLOAT64 OPTIONS(description="Preço 'de' (sem desconto)"),
    price_final FLOAT64 NOT NULL OPTIONS(description="Preço 'por' (com desconto)"),
    discount_percentage FLOAT64 OPTIONS(description="Percentual de desconto calculado"),
    currency STRING DEFAULT 'BRL',
    
    is_available BOOLEAN DEFAULT TRUE OPTIONS(description="Disponibilidade de estoque no momento da coleta"),
    
    captured_at TIMESTAMP NOT NULL OPTIONS(description="Data e hora da coleta")
)
PARTITION BY DATE(captured_at)
CLUSTER BY competitor_id, product_id
OPTIONS(
    description="Tabela de fatos contendo o histórico de preços e disponibilidade dos produtos."
);

-- ==============================================================================================
-- 4. Search Indexes
-- ==============================================================================================

-- Índice de busca para otimizar queries textuais em nome e descrição
CREATE SEARCH INDEX IF NOT EXISTS `idx_product_search`
ON `dim_products` (name, description, material_raw);

-- ==============================================================================================
-- 5. Materialized Views
-- ==============================================================================================

-- View Materializada para Preço Médio Diário por Categoria e Concorrente
-- Otimiza dashboards de monitoramento diário
CREATE MATERIALIZED VIEW IF NOT EXISTS `mv_daily_category_prices`
OPTIONS (enable_refresh = true, refresh_interval_minutes = 60)
AS (
    SELECT
        DATE(f.captured_at) as price_date,
        p.competitor_id,
        p.category_normalized,
        AVG(f.price_final) as avg_price,
        MIN(f.price_final) as min_price,
        MAX(f.price_final) as max_price,
        APPROX_COUNT_DISTINCT(f.product_id) as product_count
    FROM
        `fact_price_history` f
    JOIN
        `dim_products` p ON f.product_id = p.product_id
    GROUP BY
        1, 2, 3
);

-- View Materializada para Análise de Matéria-Prima (IA)
CREATE MATERIALIZED VIEW IF NOT EXISTS `mv_material_pricing_analysis`
OPTIONS (enable_refresh = true, refresh_interval_minutes = 60)
AS (
    SELECT
        DATE(f.captured_at) as price_date,
        p.material_ai_class,
        AVG(f.price_final) as avg_price
    FROM
        `fact_price_history` f
    JOIN
        `dim_products` p ON f.product_id = p.product_id
    WHERE
        p.material_ai_class IS NOT NULL
    GROUP BY
        1, 2
);
