# Documentação Técnica - Sistema de Pricing e Inteligência Competitiva

## 1. Visão Geral
Este documento descreve a arquitetura e o modelo de dados do Sistema de Pricing e Inteligência Competitiva desenvolvido no Google BigQuery. O objetivo do sistema é armazenar, processar e analisar dados de preços e produtos de concorrentes no varejo de moda, permitindo insights estratégicos.

## 2. Arquitetura de Dados
A solução utiliza o **Google BigQuery** como Data Warehouse devido à sua capacidade de processamento de petabytes e arquitetura serverless.

### Fluxo de Dados (Conceitual)
1.  **Coleta (Scraping)**: Dados brutos são coletados dos sites dos concorrentes.
2.  **Enriquecimento (AI)**: Descrições e imagens são processadas por modelos de IA para classificar materiais e estilos.
3.  **Ingestão**: Dados são carregados nas tabelas do BigQuery.
4.  **Transformação**: Views Materializadas agregam dados para performance.
5.  **Análise**: Dashboards e queries consomem as tabelas e views.

## 3. Modelo de Dados (Schema)

O modelo segue uma arquitetura **Star Schema** modificada para BigQuery (desnormalização onde apropriado para performance).

### 3.1 Tabelas Dimensionais

#### `dim_competitors`
Armazena o cadastro dos concorrentes monitorados.
- **Chave Primária**: `competitor_id`
- **Campos Importantes**: `base_url`, `market_segment`.

#### `dim_products`
Tabela central de produtos. Contém tanto dados brutos (extraídos do site) quanto dados enriquecidos.
- **Chave Primária**: `product_id`
- **Otimização**:
    - **Particionamento**: Por data de criação (`first_seen_at`) para facilitar o gerenciamento do ciclo de vida dos dados.
    - **Clustering**: Por `competitor_id` e `category_normalized` para acelerar filtros comuns.
- **Campos de IA**: `material_ai_class`, `style_ai_tags`.

### 3.2 Tabelas de Fatos

#### `fact_price_history`
Registra cada observação de preço coletada ao longo do tempo. Permite análise de tendências e volatilidade.
- **Granularidade**: Um registro por produto por coleta.
1.  **Posicionamento de Preço**: Compare sua média de preço com a do mercado para ajustar sua estratégia (Premium vs Custo).
2.  **Detecção de Descontos**: Monitore quando concorrentes iniciam liquidações agressivas.
3.  **Oportunidades de Portfólio**: Identifique categorias "quentes" onde concorrentes têm muitos produtos e você poucos.

## 5. Manutenção e Evolução
- **Novos Concorrentes**: Basta inserir na `dim_competitors`.
- **Novas Tags de IA**: Adicionar colunas na `dim_products` ou usar um campo `JSON` para flexibilidade.
- **Expurgo de Dados**: O particionamento facilita dropar partições antigas se necessário para controle de custos.
