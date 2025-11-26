-- ==============================================================================================
-- Script para adicionar as colunas de preço e moeda na tabela dim_products
-- ==============================================================================================

-- Adicionar coluna price_original (preço "de")
ALTER TABLE `dim_products`
ADD COLUMN IF NOT EXISTS price_original NUMERIC OPTIONS(description="Preço original sem desconto");

-- Adicionar coluna price_final (preço "por")
ALTER TABLE `dim_products`
ADD COLUMN IF NOT EXISTS price_final NUMERIC OPTIONS(description="Preço final com desconto");

-- Adicionar coluna captured_at (timestamp da coleta)
ALTER TABLE `dim_products`
ADD COLUMN IF NOT EXISTS captured_at TIMESTAMP OPTIONS(description="Data e hora da coleta dos dados");

-- Verificar as colunas adicionadas
SELECT column_name, data_type, is_nullable, description
FROM `INFORMATION_SCHEMA.COLUMN_FIELD_PATHS`
WHERE table_name = 'dim_products'
ORDER BY ordinal_position;
