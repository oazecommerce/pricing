# Guia de Implementação - Sistema de Pricing

**Data:** 24 de novembro de 2025  
**Versão:** 1.1 (Atualizado com concorrentes reais)

---

## 📋 Concorrentes Configurados

O sistema está configurado para monitorar os seguintes concorrentes do mercado brasileiro de moda feminina:

| Concorrente | Posicionamento | Segmento | URL |
|-------------|----------------|----------|-----|
| **Shoulder** | Médio | Moda Feminina Contemporânea | https://www.shoulder.com.br |
| **Le Lis Blanc** | Premium | Moda Feminina Premium | https://www.lelis.com.br |
| **Animale** | Premium | Moda Feminina Sofisticada | https://animale.com.br |
| **Maria Filó** | Médio-Alto | Moda Feminina Contemporânea | https://www.mariafilo.com.br |
| **Farm** | Médio-Alto | Moda Feminina Lifestyle | https://www.farmrio.com.br |
| **Fillity** | Médio-Alto | Moda Feminina Elegante | https://fillity.com.br |

---

## 🎯 Estrutura de Posicionamento

O sistema classifica os concorrentes em três níveis de posicionamento:

### Premium
Marcas com foco em sofisticação, design autoral e materiais nobres. Faixa de preço mais elevada, público com alto poder aquisitivo.

- **Le Lis Blanc**: Referência nacional em moda feminina de alto padrão
- **Animale**: Marca icônica com DNA urbano-chic e design sofisticado

### Médio-Alto
Marcas que equilibram qualidade, design e preço acessível. Público que busca moda contemporânea com bom custo-benefício.

- **Maria Filó**: Estética delicada com brasilidade nas estampas
- **Farm**: Lifestyle brasileiro com estampas exclusivas e coloridas
- **Fillity**: Elegância moderna e versatilidade

### Médio
Marcas com foco em acessibilidade e variedade de produtos. Público amplo que busca moda de qualidade a preços competitivos.

- **Shoulder**: Moda descomplicada e de qualidade para mulheres urbanas

---

## 📦 Categorias de Produtos Configuradas

O sistema está preparado para analisar as seguintes categorias de produtos:

### Por Subgrupo

| Subgrupo | Quantidade de Variações | Faixa de Preço Estimada |
|----------|-------------------------|-------------------------|
| **Blusa** | 5 materiais | R$ 89,90 - R$ 899,90 |
| **Vestido** | 5 materiais | R$ 199,90 - R$ 1.999,90 |
| **Calça** | 4 materiais | R$ 199,90 - R$ 2.499,90 |
| **Saia** | 4 materiais | R$ 149,90 - R$ 1.499,90 |
| **Casaco** | 2 materiais | R$ 299,90 - R$ 2.499,90 |
| **Jaqueta** | 2 materiais | R$ 249,90 - R$ 3.999,90 |
| **Short** | 3 materiais | R$ 129,90 - R$ 699,90 |
| **Macacão** | 3 materiais | R$ 279,90 - R$ 1.299,90 |
| **Conjunto** | 3 materiais | R$ 249,90 - R$ 1.999,90 |

### Por Matéria-Prima

- **Malha**: Peças versáteis e atemporais
- **Linho**: Foco em coleções de verão
- **Seda**: Produtos premium e sofisticados
- **Tricot**: Coleções de inverno
- **Viscose**: Peças fluidas e confortáveis
- **Jeans**: Básicos atemporais
- **Alfaiataria**: Peças estruturadas e elegantes
- **Couro**: Produtos premium de inverno
- **Lã**: Casacos e peças de frio

---

## 🚀 Passos para Implementação

### Passo 1: Criar o Dataset no BigQuery

```sql
CREATE SCHEMA pricing_system
OPTIONS(
  location="southamerica-east1",  -- São Paulo
  description="Sistema de Pricing e Inteligência Competitiva - Moda Feminina"
);
```

### Passo 2: Executar Scripts de Estrutura

Execute os scripts na seguinte ordem:

1. **`bigquery_schema.sql`** - Cria toda a estrutura de tabelas e views
2. **`insert_concorrentes.sql`** - Insere os 6 concorrentes e 30 categorias

### Passo 3: Validar a Estrutura

Execute a query de validação:

```sql
-- Verificar estrutura criada
SELECT 
  table_name,
  table_type,
  ROUND(size_bytes / 1024 / 1024, 2) as size_mb
FROM `pricing_system.INFORMATION_SCHEMA.TABLES`
ORDER BY table_name;
```

### Passo 4: Configurar Pipeline de Coleta

Agora você pode configurar seu pipeline de coleta de dados (web scraping, API, etc.) para popular a tabela `produtos_concorrentes` com dados dos 6 concorrentes.

**Campos obrigatórios para cada produto:**

```json
{
  "produto_id": "SHOULDER_PROD_001",
  "concorrente_id": "SHOULDER",
  "data_coleta": "2025-11-24T10:30:00Z",
  "foto_url": "https://...",
  "nome_produto": "Blusa Manga Curta Básica",
  "descricao_completa": "Blusa em malha de algodão...",
  "preco_de": 129.90,
  "preco_por": 99.90,
  "subgrupo": "Blusa",
  "grupo_materia_prima": "Malha"
}
```

---

## 📊 Queries Prontas para Análise

Após popular os dados, você pode usar as queries do arquivo `pricing_queries.sql` para análises como:

### Análise 1: Comparação de Preços entre Concorrentes

```sql
SELECT
  c.nome_concorrente,
  p.subgrupo,
  COUNT(*) as qtd_produtos,
  ROUND(AVG(p.preco_por), 2) as preco_medio,
  ROUND(AVG(p.desconto_percentual), 2) as desconto_medio
FROM `pricing_system.produtos_concorrentes` p
INNER JOIN `pricing_system.concorrentes` c ON p.concorrente_id = c.concorrente_id
WHERE p.ativo = TRUE
  AND p.data_coleta >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
GROUP BY c.nome_concorrente, p.subgrupo
ORDER BY p.subgrupo, preco_medio DESC;
```

### Análise 2: Posicionamento por Categoria

```sql
SELECT
  subgrupo,
  grupo_materia_prima,
  
  -- Shoulder
  ROUND(AVG(CASE WHEN concorrente_id = 'SHOULDER' THEN preco_por END), 2) as shoulder_preco,
  
  -- Le Lis Blanc
  ROUND(AVG(CASE WHEN concorrente_id = 'LELIS' THEN preco_por END), 2) as lelis_preco,
  
  -- Animale
  ROUND(AVG(CASE WHEN concorrente_id = 'ANIMALE' THEN preco_por END), 2) as animale_preco,
  
  -- Maria Filó
  ROUND(AVG(CASE WHEN concorrente_id = 'MARIAFILO' THEN preco_por END), 2) as mariafilo_preco,
  
  -- Farm
  ROUND(AVG(CASE WHEN concorrente_id = 'FARM' THEN preco_por END), 2) as farm_preco,
  
  -- Fillity
  ROUND(AVG(CASE WHEN concorrente_id = 'FILLITY' THEN preco_por END), 2) as fillity_preco

FROM `pricing_system.produtos_concorrentes`
WHERE ativo = TRUE
  AND data_coleta >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
GROUP BY subgrupo, grupo_materia_prima
ORDER BY subgrupo, grupo_materia_prima;
```

---

## 🔄 Manutenção e Atualização

### Atualização Diária de Dados

Configure um job agendado no BigQuery para executar diariamente:

```sql
-- Atualizar histórico de preços
CALL `pricing_system.sp_atualizar_historico_precos`();

-- Atualizar última coleta dos concorrentes
UPDATE `pricing_system.concorrentes`
SET ultima_coleta = CURRENT_TIMESTAMP()
WHERE concorrente_id IN (
  SELECT DISTINCT concorrente_id 
  FROM `pricing_system.produtos_concorrentes`
  WHERE DATE(data_coleta) = CURRENT_DATE()
);
```

### Adicionar Novos Concorrentes

Para adicionar um novo concorrente:

```sql
INSERT INTO `pricing_system.concorrentes` (
  concorrente_id, 
  nome_concorrente, 
  segmento, 
  posicionamento, 
  url_site, 
  ativo, 
  pais, 
  regiao
) VALUES (
  'NOVO_CONC', 
  'Nome do Concorrente', 
  'Segmento', 
  'Premium', -- ou 'Médio-Alto', 'Médio'
  'https://www.site.com.br', 
  TRUE, 
  'BR', 
  'Nacional'
);
```

---

## 📈 Próximos Passos Recomendados

1. **Configurar Coleta Automatizada**: Desenvolver scrapers ou integrar APIs para coleta automática de dados
2. **Criar Dashboards**: Conectar o BigQuery ao Looker Studio ou Power BI
3. **Configurar Alertas**: Implementar alertas para mudanças significativas de preço
4. **Análise de Imagens**: Integrar Vision API para análise automática de fotos dos produtos
5. **Machine Learning**: Desenvolver modelos de predição de preços e recomendação

---

## 💡 Dicas de Uso

- **Particionamento**: Sempre use filtros de data nas queries para aproveitar o particionamento
- **Clustering**: Filtre por `concorrente_id`, `subgrupo` ou `grupo_materia_prima` para melhor performance
- **Custos**: Use a view materializada `metricas_pricing` para análises agregadas e reduzir custos
- **Histórico**: Mantenha pelo menos 90 dias de histórico para análises de tendência

---

**Sistema pronto para implementação!** 🚀
