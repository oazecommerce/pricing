-- ==============================================================================================
-- Script para alterar as colunas de preço de NUMERIC para FLOAT64
-- ==============================================================================================

-- IMPORTANTE: BigQuery não permite alterar o tipo de uma coluna diretamente
-- Você precisa DELETAR a tabela e recriar, ou criar colunas novas

-- Opção 1: Deletar e recriar a tabela (CUIDADO: perde os dados!)
DROP TABLE IF EXISTS `dim_products`;

-- Recriar a tabela com os tipos corretos
CREATE TABLE `dim_products` (
    product_id STRING OPTIONS(description="Identificador único do produto"),
    competitor_id STRING NOT NULL OPTIONS(description="FK para dim_competitors"),
    sku STRING OPTIONS(description="SKU do produto no site do concorrente"),
    name STRING NOT NULL OPTIONS(description="Nome do produto"),
    description STRING OPTIONS(description="Descrição completa do produto"),
    url STRING NOT NULL OPTIONS(description="URL da página do produto"),
    image_url STRING OPTIONS(description="URL da imagem principal"),
    additional_images ARRAY<STRING> OPTIONS(description="URLs das imagens adicionais do produto"),
    
    -- Campos de Categorização
    category_raw STRING OPTIONS(description="Categoria extraída diretamente do site"),
    category_normalized STRING OPTIONS(description="Categoria normalizada para análise interna"),
    
    -- Campos Enriquecidos por IA
    material_raw STRING OPTIONS(description="Texto bruto sobre composição/material"),
    material_ai_class STRING OPTIONS(description="Classificação padronizada da matéria-prima via IA"),
    style_ai_tags ARRAY<STRING> OPTIONS(description="Tags de estilo geradas por IA"),
    
    -- Campos de preço (FLOAT64)
    price_original FLOAT64 OPTIONS(description="Preço original sem desconto"),
    price_final FLOAT64 OPTIONS(description="Preço final com desconto"),
    
    -- Timestamps
    first_seen_at TIMESTAMP OPTIONS(description="Data da primeira coleta"),
    last_seen_at TIMESTAMP OPTIONS(description="Data da última coleta válida"),
    captured_at TIMESTAMP OPTIONS(description="Data e hora da coleta dos dados")
)
PARTITION BY DATE(captured_at)
CLUSTER BY competitor_id, category_normalized
OPTIONS(
    description="Tabela dimensional de produtos com preços em FLOAT64"
);
