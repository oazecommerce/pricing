# Animale Scraper - Sistema de Extração de Produtos

Sistema completo para extração de URLs e dados de produtos da Animale.

## 📋 Arquivos do Projeto

### 1. Extração de URLs do Sitemap

**Arquivo**: `sitemap_crawler_animale.py`

**Descrição**: Extrai todas as URLs de produtos a partir dos sitemaps XML da Animale.

**Uso**:
```bash
python3.11 sitemap_crawler_animale.py --verbose
```

**Parâmetros**:
- `--base`: URL base do site (default: https://www.animale.com.br)
- `--saida`: Prefixo dos arquivos de saída (default: animale_produtos)
- `--verbose`: Exibir logs detalhados
- `--fallback-start`: Índice inicial para fallback (default: 0)
- `--fallback-fails`: Parar fallback após N falhas consecutivas (default: 3)

**Saída**:
- `animale_produtos.txt`: Lista de URLs (uma por linha)
- `animale_produtos.csv`: Lista de URLs em formato CSV

**Resultado**: 4.194 URLs de produtos extraídas

---

### 2. Scraping de Dados dos Produtos

**Arquivo**: `product_scraper_animale.py`

**Descrição**: Extrai dados detalhados de cada produto a partir das URLs.

**Uso**:
```bash
python3.11 product_scraper_animale.py --urls-file animale_produtos.txt --output animale_dados --delay 1.5
```

**Parâmetros**:
- `--urls-file`: Arquivo com lista de URLs (obrigatório)
- `--output`: Prefixo dos arquivos de saída (default: animale_produtos_scraped)
- `--delay`: Delay entre requisições em segundos (default: 1.0)
- `--limit`: Limitar número de produtos a processar (opcional)

**Saída**:
- `{output}.json`: Dados em formato JSON
- `{output}.csv`: Dados em formato CSV

---

## 📊 Dados Extraídos

### Campos Principais

| Campo | Descrição | Exemplo |
|-------|-----------|---------|
| `produto_id` | ID único do produto | `ANIMALE_blusa-alca-ruffles-azul-sky-52-13-6447-07514` |
| `concorrente_id` | ID do concorrente | `ANIMALE` |
| `data_coleta` | Data e hora da coleta | `2025-11-25T07:24:56.887643` |
| `url_produto` | URL completa do produto | `https://www.animale.com.br/...` |
| `nome_produto` | Nome do produto | `Blusa Alca Ruffles` |
| `preco_de` | Preço original | `598.0` |
| `preco_por` | Preço final (com desconto) | `598.0` |
| `grupo` | Categoria principal (normalizada) | `Partes de cima` |
| `subgrupo` | Subcategoria (normalizada) | `Blusas` |
| `categoria_original` | Categoria original do site | `Animale Jeans > Blusa` |
| `descricao_completa` | Descrição do produto | `100% Viscose` |
| `composicao` | Composição do material | `100% Viscose` |
| `referencia` | Código de referência | `52.13.6447_07514` |
| `foto_url` | URL da foto principal | `https://...` |
| `fotos_adicionais` | Lista de URLs de fotos adicionais | `[...]` |
| `cor` | Cor do produto | `` |
| `linha` | Linha do produto | `` |
| `ativo` | Status do produto | `true` |
| `sucesso` | Sucesso na extração | `true` |
| `erro` | Mensagem de erro (se houver) | `null` |

---

## 🎯 Categorização de Produtos

O scraper normaliza automaticamente as categorias dos produtos em:

### Joias
- Anéis
- Brincos
- Colares
- Pulseiras

### Acessórios
- Bolsas
- Calçados
- Cintos
- Lenços

### Peças Únicas
- Vestidos
- Macacões

### Partes de Baixo
- Calças
- Saias
- Shorts e Bermudas

### Partes de Cima
- Jaquetas e Casacos
- Camisas
- Regatas
- Blusas

---

## 🔍 Estrutura HTML Identificada

### Nome do Produto
- Seletor: `h1[data-product-name="true"]` ou `h1.styles_productName__QS3VO`

### Preços
- **Preço normal**: `span[data-product-price="true"]`
- **Preço original (com desconto)**: `span[data-product-list-price="true"]`
- **Preço com desconto**: `span.styles_priceWithDiscount__pVix7`

### Descrição
- Container: `div.styles_aboutTheProduct__mqo7x`
- Conteúdo: `div.styles_content__yDY6r`

### Composição
- Container: `div.styles_composition__ESe1g`
- Título: `h4.styles_text__Zk_Ig` (contém "Composição")
- Conteúdo: `div.styles_description__SgT9s div.styles_content__yDY6r`

### Breadcrumb
- Estrutura: `ul > li > a` (primeiro link é "Home")

---

## 📈 Estatísticas da Extração

### Sitemap
- **Sitemaps encontrados**: 5 (product-0.xml até product-4.xml)
- **URLs extraídas**: 4.194 produtos únicos
- **Taxa de sucesso**: 100%

### Testes do Scraper
- **Produtos testados**: 6
- **Taxa de sucesso**: 100%
- **Campos extraídos**: 19 campos por produto

---

## 🚀 Próximos Passos

### 1. Executar Scraping Completo
```bash
# Executar com delay de 1.5s entre requisições para evitar bloqueio
python3.11 product_scraper_animale.py \
  --urls-file animale_produtos.txt \
  --output animale_completo \
  --delay 1.5
```

### 2. Processar em Lotes (Recomendado)
```bash
# Dividir em lotes de 500 produtos
split -l 500 animale_produtos.txt animale_batch_

# Processar cada lote
for batch in animale_batch_*; do
  python3.11 product_scraper_animale.py \
    --urls-file $batch \
    --output "animale_${batch}" \
    --delay 1.5
done
```

### 3. Consolidar Resultados
```python
import json
import glob

# Consolidar todos os JSONs
all_products = []
for file in glob.glob("animale_batch_*.json"):
    with open(file, 'r') as f:
        products = json.load(f)
        all_products.extend(products)

# Salvar consolidado
with open("animale_completo_consolidado.json", 'w') as f:
    json.dump(all_products, f, ensure_ascii=False, indent=2)
```

---

## ⚠️ Observações Importantes

1. **Rate Limiting**: Use um delay adequado entre requisições (recomendado: 1.5-2 segundos)
2. **Timeout**: O scraper tem timeout de 30 segundos por requisição
3. **Retry**: Sistema de retry automático para erros 403, 429, 500, 502, 503, 504
4. **User-Agent**: O scraper usa um User-Agent de navegador real
5. **Imagens**: Muitas imagens SVG são ícones do site, não fotos de produtos

---

## 📝 Logs e Monitoramento

O scraper exibe logs em tempo real:
- ✓ Produto completo: indica sucesso na extração
- ⚠ AVISO: indica campos faltantes
- ✗ Erro: indica falha na extração

Exemplo:
```
[1/5] Processando: https://www.animale.com.br/...
✓ Produto completo: Blusa Alca Ruffles | Partes de cima > Blusas | R$ 598.0
```

---

## 🛠️ Dependências

```bash
pip3 install requests beautifulsoup4
```

---

## 📧 Suporte

Para dúvidas ou problemas, consulte a documentação técnica em `animale_html_structure.md`.
