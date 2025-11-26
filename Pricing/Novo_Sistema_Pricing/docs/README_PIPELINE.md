# Pipeline de Ingestão de Dados - Maria Filó

Este documento descreve o fluxo completo para extrair dados do concorrente Maria Filó e carregá-los no BigQuery.

## Pré-requisitos

1.  Python 3.8+ instalado.
2.  Bibliotecas instaladas:
    ```bash
    pip install requests beautifulsoup4 tqdm google-cloud-bigquery
    ```
3.  Acesso ao GCP configurado (`gcloud auth application-default login`).

## Passo 1: Descoberta de URLs (Sitemap)

O primeiro passo é mapear todas as URLs de produtos disponíveis no site.

**Script:** `webscrapping_concorrente/maria filo/mariafilo_all_sitemap_link.py`

**Comando:**
```bash
cd "webscrapping_concorrente/maria filo"
python mariafilo_all_sitemap_link.py --base https://www.mariafilo.com.br
```

**Saída:** Arquivo `produtos_todos.txt` contendo a lista de URLs.

## Passo 2: Extração de Dados (Scraping)

Este passo acessa cada URL listada, extrai as informações detalhadas (preço, SKU, descrição, fotos) e salva em formato JSONL.

**Script:** `webscrapping_concorrente/maria filo/mariafilo_runner.py`

**Comando:**
```bash
# Ainda na pasta webscrapping_concorrente/maria filo
python mariafilo_runner.py
```

**Saída:** Arquivo `mariafilo_data.jsonl`.

## Passo 3: Carga no BigQuery

Carrega os dados extraídos para a tabela de staging ou final no BigQuery.

**Script:** `load_to_bigquery.py` (na raiz da pasta Pricing)

**Configuração:**
Edite o arquivo `load_to_bigquery.py` e ajuste as variáveis `PROJECT_ID` e `DATASET_ID` conforme seu ambiente GCP.

**Comando:**
```bash
cd ../.. # Voltar para a raiz Pricing
python load_to_bigquery.py
```

## Estrutura dos Dados Extraídos

O JSON gerado possui a seguinte estrutura, compatível com o schema do BigQuery:

```json
{
  "product_id": "15-23573-0001",
  "sku": "15-23573-0001",
  "competitor_id": "MARIAFILO",
  "name": "Camisa Básica Algodão Branco",
  "price_original": 499.00,
  "price_final": 359.00,
  "currency": "BRL",
  "category_raw": "Blusas",
  "material_raw": "Algodão",
  "description": "Descrição completa...",
  "image_url": "https://...",
  "additional_images": ["https://...", "https://..."],
  "url": "https://www.mariafilo.com.br/...",
  "captured_at": "2025-11-24T10:45:00.000000"
}
```
