# Farm Rio Scraper - Sistema de Extração de Produtos

Sistema completo para extração de URLs e dados de produtos da Farm Rio.

## 📋 Arquivos do Projeto

### 1. Extração de URLs do Sitemap

**Arquivo**: `sitemap_crawler_farmrio.py`

**Descrição**: Extrai todas as URLs de produtos a partir dos sitemaps XML da Farm Rio.

**Uso**:
```bash
python3.11 sitemap_crawler_farmrio.py --verbose
```

**Parâmetros**:
- `--base`: URL base do site (default: https://www.farmrio.com.br)
- `--saida`: Prefixo dos arquivos de saída (default: farmrio_produtos)
- `--verbose`: Exibir logs detalhados
- `--fallback-start`: Índice inicial para fallback (default: 0)
- `--fallback-fails`: Parar fallback após N falhas consecutivas (default: 3)

**Saída**:
- `farmrio_produtos.txt`: Lista de URLs (uma por linha)
- `farmrio_produtos.csv`: Lista de URLs em formato CSV

**Resultado**: 4.329 URLs de produtos extraídas

---

### 2. Scraping de Dados dos Produtos (com Selenium)

**Arquivo**: `product_scraper_farmrio_selenium.py`

**Descrição**: Extrai dados detalhados de cada produto usando Selenium para capturar conteúdo dinâmico renderizado via JavaScript.

**Por que Selenium?**: A Farm Rio usa renderização dinâmica (JavaScript) para carregar o conteúdo dos produtos, então é necessário usar um navegador automatizado para capturar os dados corretamente.

**Uso**:
```bash
python3.11 product_scraper_farmrio_selenium.py --urls-file farmrio_produtos.txt --output farmrio_dados --delay 2
```

**Parâmetros**:
- `--urls-file`: Arquivo com lista de URLs (obrigatório)
- `--output`: Prefixo dos arquivos de saída (default: farmrio_produtos_scraped)
- `--delay`: Delay entre requisições em segundos (default: 2.0)
- `--limit`: Limitar número de produtos a processar (opcional)
- `--no-headless`: Executar browser visível (para debug)

**Saída**:
- `{output}.json`: Dados em formato JSON
- `{output}.csv`: Dados em formato CSV

**Requisitos**:
```bash
sudo pip3 install selenium
```

---

## 📊 Dados Extraídos

### Campos Principais

| Campo | Descrição | Exemplo |
|-------|-----------|---------|
| `produto_id` | ID único do produto | `FARMRIO_blusa-alca-estampada-lineia-lineia_verde-tribo-346348-52767` |
| `concorrente_id` | ID do concorrente | `FARMRIO` |
| `data_coleta` | Data e hora da coleta | `2025-11-25T12:41:50.441766` |
| `url_produto` | URL completa do produto | `https://www.farmrio.com.br/...` |
| `nome_produto` | Nome do produto | `Blusa Alça Estampada Lineia` |
| `preco_de` | Preço original | `298.0` |
| `preco_por` | Preço final (com desconto) | `149.0` |
| `grupo` | Categoria principal (normalizada) | `Partes de cima` |
| `subgrupo` | Subcategoria (normalizada) | `Blusas` |
| `categoria_original` | Categoria original do site | `Ver tudo > Tudo com 50% OFF` |
| `descricao_completa` | Descrição do produto | `blusa alça estampada lineia...` |
| `composicao` | Composição do material | `100% Algodão` |
| `referencia` | Código de referência | `346348_52767` |
| `foto_url` | URL da foto principal | `https://lojafarm.vteximg.com.br/...` |
| `fotos_adicionais` | Lista de URLs de fotos adicionais | `[...]` |
| `cor` | Cor do produto | `` |
| `linha` | Linha do produto | `` |
| `ativo` | Status do produto | `true` |
| `sucesso` | Sucesso na extração | `true` |
| `erro` | Mensagem de erro (se houver) | `null` |

---

## 🎯 Categorização de Produtos

O scraper normaliza automaticamente as categorias dos produtos em:

### Acessórios
- Bolsas
- Calçados
- Joias
- Cintos
- Lenços e Chapéus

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
- Blusas

### Praia
- Moda Praia

---

## 🔍 Estrutura HTML Identificada

### Nome do Produto
- Tag: `h1`

### Preços
- **Preço original**: `span#list-price`
- **Preço com desconto**: `span#price`

### Descrição
- Tag: `p` com classes `text-sm text-black font-light`

### Composição
- Busca por texto "Composição" e extrai conteúdo do próximo elemento

### Referência
- Padrão: `ref {codigo}`

### Breadcrumb
- Links com `/produtos/` no href

### Imagens
- Domínio: `lojafarm.vteximg.com.br`
- Extrai de `src` e `srcset`

---

## 📈 Estatísticas da Extração

### Sitemap
- **Sitemaps encontrados**: 5 (product-0.xml até product-4.xml)
- **URLs extraídas**: 4.329 produtos únicos
- **Taxa de sucesso**: 100%

### Testes do Scraper
- **Produtos testados**: 4
- **Taxa de sucesso**: 100%
- **Campos extraídos**: 19 campos por produto

---

## 🚀 Próximos Passos

### 1. Executar Scraping Completo
```bash
# Executar com delay de 2s entre requisições
python3.11 product_scraper_farmrio_selenium.py \
  --urls-file farmrio_produtos.txt \
  --output farmrio_completo \
  --delay 2
```

### 2. Processar em Lotes (Recomendado)
```bash
# Dividir em lotes de 500 produtos
split -l 500 farmrio_produtos.txt farmrio_batch_

# Processar cada lote
for batch in farmrio_batch_*; do
  python3.11 product_scraper_farmrio_selenium.py \
    --urls-file $batch \
    --output "farmrio_${batch}" \
    --delay 2
done
```

### 3. Consolidar Resultados
```python
import json
import glob

# Consolidar todos os JSONs
all_products = []
for file in glob.glob("farmrio_batch_*.json"):
    with open(file, 'r') as f:
        products = json.load(f)
        all_products.extend(products)

# Salvar consolidado
with open("farmrio_completo_consolidado.json", 'w') as f:
    json.dump(all_products, f, ensure_ascii=False, indent=2)
```

---

## ⚠️ Observações Importantes

1. **Selenium**: O scraper usa Selenium/Chrome para capturar conteúdo dinâmico
2. **Rate Limiting**: Use um delay adequado entre requisições (recomendado: 2-3 segundos)
3. **Timeout**: O scraper tem timeout de 30 segundos por página
4. **Headless Mode**: Por padrão, o browser roda em modo headless (sem interface gráfica)
5. **Memória**: Selenium consome mais memória que requests simples
6. **Tempo**: O scraping completo levará aproximadamente 2,5-3 horas

---

## 📝 Logs e Monitoramento

O scraper exibe logs em tempo real:
- ✓ Produto completo: indica sucesso na extração
- ⚠ AVISO: indica campos faltantes
- ✗ Erro: indica falha na extração

Exemplo:
```
[1/4] Processando: https://www.farmrio.com.br/...
✓ Produto completo: Blusa Alça Estampada Lineia | Partes de cima > Blusas | R$ 149.0
```

---

## 🛠️ Dependências

```bash
# Instalar Selenium
sudo pip3 install selenium

# Instalar BeautifulSoup (já disponível)
pip3 install beautifulsoup4
```

**Nota**: O Chrome/Chromium já está instalado no ambiente sandbox.

---

## 🔧 Troubleshooting

### Erro: "No module named 'selenium'"
```bash
sudo pip3 install selenium
```

### Erro: "Chrome not found"
O Chrome já está instalado no sandbox. Se houver problemas, verifique:
```bash
which chromium-browser
which google-chrome
```

### Scraper muito lento
Aumente o delay entre requisições:
```bash
--delay 3
```

### Produtos sem dados
Alguns produtos podem estar fora de estoque ou removidos. Isso é normal.

---

## 📧 Suporte

Para dúvidas ou problemas, consulte:
- `farmrio_sitemap_info.md` - Análise do sitemap
- `farmrio_variado_test.json` - Exemplos de dados extraídos

---

## 🎓 Exemplos de Dados Extraídos

### Exemplo 1: Blusa
```json
{
  "nome_produto": "Blusa Alça Estampada Lineia",
  "preco_de": 298.0,
  "preco_por": 149.0,
  "grupo": "Partes de cima",
  "subgrupo": "Blusas",
  "composicao": "100% Algodão",
  "descricao_completa": "blusa alça estampada lineia..."
}
```

### Exemplo 2: Bolsa
```json
{
  "nome_produto": "Bolsa Artesanal Estampada Abacaxi",
  "preco_por": 399.0,
  "grupo": "Acessórios",
  "subgrupo": "Bolsas",
  "referencia": "317477_2276"
}
```

---

**Data de Conclusão**: 25 de Novembro de 2025  
**Status do Projeto**: ✅ Concluído e Pronto para Uso
