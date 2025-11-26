-- ==============================================================================================
-- Script para inserir os concorrentes na tabela dim_competitors
-- ==============================================================================================

-- Inserir concorrente Maria Filó
INSERT INTO `dim_competitors` (
    competitor_id,
    competitor_name,
    base_url,
    market_segment,
    active,
    created_at
) VALUES (
    'MARIAFILO',
    'Maria Filó',
    'https://www.mariafilo.com.br',
    'Médio-Alto',
    TRUE,
    CURRENT_TIMESTAMP()
);

-- Inserir outros concorrentes (preparados para futuro)
INSERT INTO `dim_competitors` (
    competitor_id,
    competitor_name,
    base_url,
    market_segment,
    active,
    created_at
) VALUES 
(
    'SHOULDER',
    'Shoulder',
    'https://www.shoulder.com.br',
    'Médio',
    TRUE,
    CURRENT_TIMESTAMP()
),
(
    'LELIS',
    'Le Lis Blanc',
    'https://www.lelis.com.br',
    'Premium',
    TRUE,
    CURRENT_TIMESTAMP()
),
(
    'ANIMALE',
    'Animale',
    'https://animale.com.br',
    'Premium',
    TRUE,
    CURRENT_TIMESTAMP()
),
(
    'FARM',
    'Farm Rio',
    'https://www.farmrio.com.br',
    'Médio-Alto',
    TRUE,
    CURRENT_TIMESTAMP()
),
(
    'FILLITY',
    'Fillity',
    'https://fillity.com.br',
    'Médio-Alto',
    TRUE,
    CURRENT_TIMESTAMP()
);

-- Verificar os concorrentes inseridos
SELECT 
    competitor_id,
    competitor_name,
    market_segment,
    active,
    created_at
FROM `dim_competitors`
ORDER BY market_segment DESC, competitor_name;
