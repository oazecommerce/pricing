-- ==============================================================================================
-- Script para adicionar a coluna additional_images na tabela dim_products existente
-- ==============================================================================================

-- Adicionar a coluna additional_images
ALTER TABLE `dim_products`
ADD COLUMN IF NOT EXISTS additional_images ARRAY<STRING> OPTIONS(description="URLs das imagens adicionais do produto");

-- Verificar se a coluna foi adicionada
SELECT column_name, data_type, description
FROM `INFORMATION_SCHEMA.COLUMN_FIELD_PATHS`
WHERE table_name = 'dim_products'
ORDER BY ordinal_position;
