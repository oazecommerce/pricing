# Sistema de Pricing e Inteligência Competitiva (V2)

Este diretório contém a versão organizada e implementada do sistema de pricing.

## Estrutura de Pastas

- **docs/**: Documentação técnica, guias de implementação e checklists.
- **sql/**: Scripts SQL para criação do schema no BigQuery e queries analíticas.
- **etl/**: Scripts para carga de dados (Load) no Data Warehouse.
- **scrapers/**: Scripts de extração de dados (Web Scraping) organizados por concorrente.
  - **maria_filo/**: Scraper completo para o site Maria Filó.

## Como Começar

1.  **Configurar Banco de Dados**:
    - Execute o script `sql/bigquery_schema.sql` no BigQuery.

2.  **Coletar Dados (Maria Filó)**:
    - Navegue até `scrapers/maria_filo/`.
    - Execute `python sitemap_crawler.py --base https://www.mariafilo.com.br` para mapear URLs.
    - Execute `python runner.py` para extrair os dados dos produtos.

3.  **Carregar Dados**:
    - Edite `etl/load_to_bigquery.py` com suas credenciais.
    - Execute `python etl/load_to_bigquery.py`.

4.  **Analisar**:
    - Utilize as queries em `sql/pricing_queries.sql` para gerar insights.

## Documentação Completa

Consulte a pasta `docs/` para detalhes sobre arquitetura, pipeline e manutenção.
