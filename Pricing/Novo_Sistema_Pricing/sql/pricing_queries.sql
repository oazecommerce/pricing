-- ==============================================================================================
-- Analytical Queries for Pricing Intelligence
-- ==============================================================================================

-- 1. Análise de Preço Médio por Categoria e Matéria-Prima
-- Objetivo: Entender como o preço varia dependendo da composição do produto.
SELECT
    p.category_normalized,
    p.material_ai_class,
    ROUND(AVG(f.price_final), 2) as avg_price,
    ROUND(MIN(f.price_final), 2) as min_price,
    ROUND(MAX(f.price_final), 2) as max_price,
    COUNT(DISTINCT p.product_id) as total_products
FROM
    `dim_products` p
JOIN
    `fact_price_history` f ON p.product_id = f.product_id
WHERE
    f.captured_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY) -- Últimos 30 dias
    AND p.material_ai_class IS NOT NULL
GROUP BY
    1, 2
ORDER BY
    1, 3 DESC;


-- 2. Comparativo de Posicionamento de Preço entre Concorrentes
-- Objetivo: Comparar a média de preço de categorias similares entre diferentes concorrentes.
SELECT
    p.category_normalized,
    c.competitor_name,
    ROUND(AVG(f.price_final), 2) as avg_price,
    ROUND(APPROX_QUANTILES(f.price_final, 100)[OFFSET(50)], 2) as median_price
FROM
    `fact_price_history` f
JOIN
    `dim_products` p ON f.product_id = p.product_id
JOIN
    `dim_competitors` c ON p.competitor_id = c.competitor_id
WHERE
    f.captured_at = (SELECT MAX(captured_at) FROM `fact_price_history`) -- Snapshot mais recente
GROUP BY
    1, 2
ORDER BY
    1, 3 DESC;


-- 3. Análise de Estratégias de Desconto (Markdown)
-- Objetivo: Identificar quais concorrentes estão sendo mais agressivos nos descontos.
SELECT
    c.competitor_name,
    p.category_normalized,
    COUNT(DISTINCT CASE WHEN f.discount_percentage > 0 THEN f.product_id END) as products_on_sale,
    COUNT(DISTINCT f.product_id) as total_products,
    ROUND(COUNT(DISTINCT CASE WHEN f.discount_percentage > 0 THEN f.product_id END) / COUNT(DISTINCT f.product_id) * 100, 2) as pct_portfolio_on_sale,
    ROUND(AVG(CASE WHEN f.discount_percentage > 0 THEN f.discount_percentage END), 2) as avg_discount_depth
FROM
    `fact_price_history` f
JOIN
    `dim_products` p ON f.product_id = p.product_id
JOIN
    `dim_competitors` c ON p.competitor_id = c.competitor_id
WHERE
    f.captured_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
GROUP BY
    1, 2
ORDER BY
    5 DESC;


-- 4. Identificação de Produtos com Maior Volatilidade de Preço
-- Objetivo: Encontrar produtos que mudam de preço com frequência (Dynamic Pricing).
WITH PriceChanges AS (
    SELECT
        product_id,
        STDDEV(price_final) as price_stddev,
        AVG(price_final) as price_avg,
        COUNT(DISTINCT price_final) as distinct_price_points
    FROM
        `fact_price_history`
    WHERE
        captured_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 90 DAY)
    GROUP BY
        1
)
SELECT
    p.name,
    c.competitor_name,
    pc.distinct_price_points,
    ROUND(pc.price_stddev, 2) as stddev,
    ROUND((pc.price_stddev / pc.price_avg) * 100, 2) as coefficient_of_variation_pct
FROM
    PriceChanges pc
JOIN
    `dim_products` p ON pc.product_id = p.product_id
JOIN
    `dim_competitors` c ON p.competitor_id = c.competitor_id
WHERE
    pc.distinct_price_points > 1
ORDER BY
    5 DESC
LIMIT 100;


-- 5. Análise de Gap de Portfólio (Assortment Gap)
-- Objetivo: Identificar categorias onde um concorrente tem presença forte e outros não.
SELECT
    p.category_normalized,
    c.competitor_name,
    COUNT(DISTINCT p.product_id) as product_count,
    ROUND(COUNT(DISTINCT p.product_id) / SUM(COUNT(DISTINCT p.product_id)) OVER (PARTITION BY p.category_normalized), 2) * 100 as share_of_shelf
FROM
    `dim_products` p
JOIN
    `dim_competitors` c ON p.competitor_id = c.competitor_id
WHERE
    p.last_seen_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
GROUP BY
    1, 2
ORDER BY
    1, 3 DESC;


-- 6. Recomendações de Faixas de Preço (Price Bands)
-- Objetivo: Sugerir faixas de preço para um produto baseado na concorrência (Market Based Pricing).
-- Variável: 'Vestido Floral' (Exemplo de filtro por busca textual usando Search Index se disponível, ou LIKE)
SELECT
    'Vestido Floral' as search_term,
    APPROX_QUANTILES(f.price_final, 100)[OFFSET(10)] as p10_cheap,
    APPROX_QUANTILES(f.price_final, 100)[OFFSET(25)] as p25_economy,
    APPROX_QUANTILES(f.price_final, 100)[OFFSET(50)] as p50_market_avg,
    APPROX_QUANTILES(f.price_final, 100)[OFFSET(75)] as p75_premium,
    APPROX_QUANTILES(f.price_final, 100)[OFFSET(90)] as p90_luxury
FROM
    `fact_price_history` f
JOIN
    `dim_products` p ON f.product_id = p.product_id
WHERE
    f.captured_at >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
    AND (LOWER(p.name) LIKE '%vestido floral%' OR LOWER(p.description) LIKE '%vestido floral%');
