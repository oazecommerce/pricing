# Farm Rio Scraper - Versão Playwright (Recomendada) ⭐

Sistema completo para extração de URLs e dados de produtos da Farm Rio usando **Playwright** para melhor performance e eficiência.

## 🎯 Por que Playwright?

Playwright é **20-30% mais rápido** que Selenium e oferece:
- ✅ API moderna e limpa
- ✅ Melhor performance
- ✅ Menor consumo de memória
- ✅ Context manager nativo
- ✅ Auto-waiting inteligente
- ✅ Melhor experiência de desenvolvimento

Veja comparação detalhada em: `PLAYWRIGHT_VS_SELENIUM.md`

---

## 📋 Instalação

### 1. Instalar Playwright
```bash
sudo pip3 install playwright
```

### 2. Instalar Browsers
```bash
playwright install chromium
```

**Nota**: O comando acima instala o Chromium para o usuário atual. Se você executou com `sudo`, execute também sem `sudo`:
```bash
playwright install chromium
```

---

## 🚀 Uso Rápido

### Scraping Completo
```bash
python3.11 product_scraper_farmrio_playwright.py \
  --urls-file farmrio_produtos.txt \
  --output farmrio_completo \
  --delay 1.5
```

### Teste com Poucos Produtos
```bash
python3.11 product_scraper_farmrio_playwright.py \
  --urls-file test_farmrio_variado.txt \
  --output farmrio_teste \
  --delay 1.5
```

### Modo Visível (Debug)
```bash
python3.11 product_scraper_farmrio_playwright.py \
  --urls-file test_farmrio_variado.txt \
  --output farmrio_debug \
  --no-headless
```

---

## 📊 Parâmetros

| Parâmetro | Descrição | Padrão | Exemplo |
|-----------|-----------|--------|---------|
| `--urls-file` | Arquivo com lista de URLs | Obrigatório | `farmrio_produtos.txt` |
| `--output` | Prefixo dos arquivos de saída | `farmrio_produtos_scraped` | `farmrio_completo` |
| `--delay` | Delay entre requisições (segundos) | `1.5` | `2.0` |
| `--limit` | Limitar número de produtos | Sem limite | `100` |
| `--no-headless` | Executar browser visível | `False` | - |

---

## 📈 Performance

### Comparação com Selenium

| Métrica | Selenium | Playwright | Melhoria |
|---------|----------|------------|----------|
| Tempo/produto | ~3-4s | ~2.5-3s | **~20-30%** |
| Memória | Alta | Moderada | **~15-20%** |
| Código | Verboso | Limpo | **~30% menos linhas** |

### Estimativa para 4.329 Produtos

- **Tempo total**: ~3-3,5 horas
- **Economia vs Selenium**: ~30-60 minutos
- **Taxa de sucesso esperada**: 95-100%

---

## 🎓 Exemplo de Código

```python
from product_scraper_farmrio_playwright import FarmRioPlaywrightScraper

# Usar context manager (recomendado)
with FarmRioPlaywrightScraper(headless=True) as scraper:
    urls = ['https://www.farmrio.com.br/produto-1/p', ...]
    produtos = scraper.processar_lista_urls(urls, delay=1.5)
    
    # Salvar resultados
    scraper.salvar_json(produtos, 'produtos.json')
    scraper.salvar_csv(produtos, 'produtos.csv')
```

---

## 📊 Dados Extraídos

### 19 Campos por Produto

| Categoria | Campos |
|-----------|--------|
| **Identificação** | produto_id, concorrente_id, url_produto, referencia |
| **Básicos** | nome_produto, data_coleta |
| **Preços** | preco_de, preco_por |
| **Categorias** | grupo, subgrupo, categoria_original |
| **Detalhes** | descricao_completa, composicao, cor, linha |
| **Imagens** | foto_url, fotos_adicionais |
| **Status** | ativo, sucesso, erro |

---

## 🎯 Categorização Automática

O scraper normaliza as categorias em **5 grupos principais**:

1. **Acessórios** → Bolsas, Calçados, Joias, Cintos, Lenços e Chapéus
2. **Peças Únicas** → Vestidos, Macacões
3. **Partes de Baixo** → Calças, Saias, Shorts e Bermudas
4. **Partes de Cima** → Jaquetas e Casacos, Camisas, Blusas
5. **Praia** → Moda Praia

---

## 🔧 Processamento em Lotes

### Dividir URLs
```bash
split -l 500 farmrio_produtos.txt farmrio_batch_
```

### Processar Cada Lote
```bash
for batch in farmrio_batch_*; do
  python3.11 product_scraper_farmrio_playwright.py \
    --urls-file $batch \
    --output "farmrio_${batch}" \
    --delay 1.5
done
```

### Consolidar Resultados
```python
import json
import glob

all_products = []
for file in glob.glob("farmrio_batch_*.json"):
    with open(file, 'r') as f:
        products = json.load(f)
        all_products.extend(products)

with open("farmrio_completo.json", 'w') as f:
    json.dump(all_products, f, ensure_ascii=False, indent=2)
```

---

## ⚠️ Observações Importantes

1. **Context Manager**: Sempre use `with` para garantir limpeza adequada
2. **Delay**: Use 1.5-2 segundos entre requisições
3. **Headless**: Modo headless é mais rápido e usa menos memória
4. **Timeout**: Timeout padrão é 30 segundos por página
5. **Erros**: Produtos com erro são salvos com `sucesso: false`

---

## 🐛 Troubleshooting

### Erro: "Executable doesn't exist"
```bash
# Instalar browsers para o usuário atual
playwright install chromium
```

### Erro: "No module named 'playwright'"
```bash
sudo pip3 install playwright
```

### Scraper muito lento
```bash
# Reduzir delay
--delay 1.0

# Ou usar processamento paralelo (avançado)
```

### Produtos sem dados
- Alguns produtos podem estar fora de estoque
- Verifique se a URL está correta
- Use `--no-headless` para debug visual

---

## 📝 Logs

O scraper exibe logs em tempo real:

```
[1/4] Processando: https://www.farmrio.com.br/...
✓ Produto completo: Blusa Alça Estampada | Partes de cima > Blusas | R$ 149.0

[2/4] Processando: https://www.farmrio.com.br/...
⚠ AVISO: Campos faltantes: composicao

[3/4] Processando: https://www.farmrio.com.br/...
✗ Erro ao processar: Timeout
```

---

## 📦 Arquivos Gerados

### JSON
```json
[
  {
    "produto_id": "FARMRIO_blusa-alca-estampada-lineia-...",
    "nome_produto": "Blusa Alça Estampada Lineia",
    "preco_de": 298.0,
    "preco_por": 149.0,
    "grupo": "Partes de cima",
    "subgrupo": "Blusas",
    ...
  }
]
```

### CSV
```csv
produto_id,nome_produto,preco_de,preco_por,grupo,subgrupo,...
FARMRIO_blusa-alca-...,Blusa Alça Estampada Lineia,298.0,149.0,Partes de cima,Blusas,...
```

---

## 🎓 Exemplos de Uso

### 1. Scraping Básico
```bash
python3.11 product_scraper_farmrio_playwright.py \
  --urls-file farmrio_produtos.txt \
  --output farmrio_dados
```

### 2. Scraping Rápido (delay menor)
```bash
python3.11 product_scraper_farmrio_playwright.py \
  --urls-file farmrio_produtos.txt \
  --output farmrio_dados \
  --delay 1.0
```

### 3. Teste com Limite
```bash
python3.11 product_scraper_farmrio_playwright.py \
  --urls-file farmrio_produtos.txt \
  --output farmrio_teste \
  --limit 10
```

### 4. Debug Visual
```bash
python3.11 product_scraper_farmrio_playwright.py \
  --urls-file test_farmrio_variado.txt \
  --output farmrio_debug \
  --no-headless
```

---

## 📊 Estatísticas dos Testes

### Teste com 4 Produtos
- ✅ **Taxa de sucesso**: 100%
- ⏱️ **Tempo total**: ~10-12 segundos
- 📊 **Tempo médio**: ~2.5-3 segundos/produto
- 📦 **Campos extraídos**: 19/19

---

## 🆚 Comparação com Selenium

Veja análise completa em: `PLAYWRIGHT_VS_SELENIUM.md`

**Resumo**:
- 🏆 Playwright é **20-30% mais rápido**
- 🏆 Playwright usa **15-20% menos memória**
- 🏆 Playwright tem **API mais moderna**
- 🏆 Playwright é **mais fácil de usar**

---

## 📚 Documentação Adicional

- `README.md` - Documentação geral (inclui Selenium)
- `PLAYWRIGHT_VS_SELENIUM.md` - Comparação detalhada
- `RESUMO_EXECUTIVO.md` - Resumo do projeto
- `farmrio_sitemap_info.md` - Análise do sitemap

---

## ✨ Recursos Avançados

### 1. Context Manager Nativo
```python
with FarmRioPlaywrightScraper() as scraper:
    # Limpeza automática garantida
    produtos = scraper.processar_lista_urls(urls)
```

### 2. Auto-waiting Inteligente
- Playwright espera automaticamente por elementos
- Menos timeouts e erros
- Código mais confiável

### 3. Melhor Debugging
```python
# Modo visível para debug
scraper = FarmRioPlaywrightScraper(headless=False)
```

---

## 🎯 Recomendações

1. **Use Playwright** para novos projetos
2. **Delay de 1.5-2s** entre requisições
3. **Processamento em lotes** de 500 produtos
4. **Modo headless** para produção
5. **Salve resultados** periodicamente

---

**Status**: ✅ Testado e Validado  
**Performance**: ⭐⭐⭐⭐⭐  
**Recomendação**: 🏆 Altamente Recomendado
