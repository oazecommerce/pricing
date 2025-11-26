# Sistema de Pricing e Inteligência Competitiva - BigQuery

**Versão:** 1.0  
**Data:** 24 de novembro de 2025  
**Autor:** Manus AI

---

## 📋 Visão Geral

Este repositório contém uma solução completa para criação de um **Sistema de Pricing e Inteligência Competitiva** utilizando o Google BigQuery. O sistema foi desenvolvido especificamente para o setor de varejo de moda, permitindo monitorar preços, estratégias de desconto e portfólio de produtos dos concorrentes.

---

## 🎯 Objetivos do Sistema

O sistema permite que sua empresa:

- **Monitore preços** de produtos dos concorrentes em tempo real
- **Analise estratégias de desconto** e promoções do mercado
- **Identifique oportunidades** de posicionamento de preço
- **Detecte gaps** no portfólio de produtos
- **Tome decisões baseadas em dados** com análises estatísticas avançadas
- **Acompanhe tendências** de preço ao longo do tempo

---

## 📦 Arquivos Incluídos

| Arquivo | Descrição |
|---------|-----------|
| `prompt.md` | Prompt completo para criação do sistema (pode ser usado com IA) |
| `bigquery_schema.sql` | Scripts DDL para criação de todas as tabelas e views no BigQuery |
| `pricing_queries.sql` | Conjunto de queries analíticas prontas para uso |
| `insert_concorrentes.sql` | **[NOVO]** Scripts de inserção dos 6 concorrentes reais e 30 categorias |
| `GUIA_IMPLEMENTACAO.md` | **[NOVO]** Guia completo de implementação com concorrentes configurados |
| `technical_documentation.md` | Documentação técnica completa do sistema |
| `pricing_system_architecture.md` | Análise de requisitos e design da arquitetura |
| `README.md` | Este arquivo com instruções de uso |

---

## 🚀 Como Implementar

### Pré-requisitos

- Conta no Google Cloud Platform (GCP)
- Acesso ao BigQuery
- Conhecimentos básicos de SQL
- Pipeline de coleta de dados (web scraping ou API)

### Passo 1: Criar o Dataset no BigQuery

```sql
CREATE SCHEMA pricing_system
OPTIONS(
  location="us",
  description="Sistema de Pricing e Inteligência Competitiva"
);
```

### Passo 2: Executar os Scripts de Criação

Execute os scripts na seguinte ordem:

1. **`bigquery_schema.sql`** - Cria toda a estrutura de tabelas e views:
   - 5 tabelas principais
   - 1 tabela materializada
   - 2 views auxiliares
   - 1 procedure para atualização de histórico

2. **`insert_concorrentes.sql`** - Insere os dados de configuração:
   - 6 concorrentes reais (Shoulder, Le Lis Blanc, Animale, Maria Filó, Farm, Fillity)
   - 30 categorias de produtos (combinações de subgrupo + matéria-prima)

### Passo 3: Validar a Configuração

Verifique se os concorrentes foram inseridos corretamente:

```sql
SELECT * FROM `pricing_system.concorrentes` ORDER BY posicionamento DESC;
```

### Passo 4: Configurar a Ingestão de Dados

Configure seu pipeline de coleta de dados para popular a tabela `produtos_concorrentes`. Os dados devem incluir:

**Informações do Site:**
- Foto (URL)
- Descrição (nome do produto)
- Composição (descrição completa)
- Preço De
- Preço Por
- Subgrupo (Blusa, Vestido, Calça, etc)

**Informações Geradas por IA:**
- Grupo - Matéria Prima (Jeans, Linho, Couro, Malha, Tricot, etc)

### Passo 5: Executar as Queries de Análise

Utilize as queries do arquivo `pricing_queries.sql` para começar a extrair insights. As queries estão organizadas em 6 categorias:

1. Análises de Preço por Categoria
2. Análises de Desconto e Promoções
3. Análise de Tendências e Histórico
4. Análise de Portfólio e Gap de Produtos
5. Recomendações de Pricing
6. Dashboards e KPIs

---

## 💡 Exemplos de Uso

### Exemplo 1: Verificar Preço Médio por Categoria

```sql
SELECT
  subgrupo,
  grupo_materia_prima,
  ROUND(AVG(preco_por), 2) as preco_medio,
  COUNT(*) as total_produtos
FROM `pricing_system.produtos_concorrentes`
WHERE ativo = TRUE
  AND data_coleta >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 30 DAY)
GROUP BY subgrupo, grupo_materia_prima
ORDER BY preco_medio DESC;
```

### Exemplo 2: Identificar Produtos com Maiores Descontos

```sql
SELECT
  nome_produto,
  subgrupo,
  preco_de,
  preco_por,
  desconto_percentual
FROM `pricing_system.produtos_concorrentes`
WHERE tem_desconto = TRUE
  AND ativo = TRUE
ORDER BY desconto_percentual DESC
LIMIT 20;
```

---

## 📊 Estrutura de Dados

### Tabelas Principais

| Tabela | Propósito | Particionamento |
|--------|-----------|-----------------|
| `produtos_concorrentes` | Dados de produtos coletados | Por `data_coleta` (diário) |
| `concorrentes` | Cadastro de concorrentes | Não particionada |
| `historico_precos` | Histórico de alterações de preço | Por `data_registro` (diário) |
| `categorias` | Taxonomia de categorias | Não particionada |
| `analise_imagens` | Análise de imagens por IA | Não particionada |

### Views Materializadas

- **`metricas_pricing`**: Agregações pré-calculadas de métricas de pricing por dia, concorrente e categoria

---

## ⚙️ Otimizações Implementadas

O sistema foi otimizado para performance e custo no BigQuery:

1. **Particionamento por Data**: Reduz o volume de dados escaneados em queries com filtro temporal
2. **Clustering**: Acelera queries que filtram por concorrente, subgrupo ou matéria-prima
3. **Tabelas Materializadas**: Pré-agregam métricas frequentemente consultadas
4. **Campos Calculados**: Evitam cálculos repetitivos em queries
5. **Search Index**: Otimiza buscas textuais em nome e descrição de produtos

---

## 📈 Próximos Passos Recomendados

1. **Integração com BI**: Conecte o BigQuery a ferramentas como Looker, Power BI ou Tableau
2. **Automação**: Configure jobs agendados para atualização automática dos dados
3. **Machine Learning**: Implemente modelos de predição de preços e detecção de anomalias
4. **Alertas**: Configure alertas para mudanças significativas de preço
5. **APIs**: Crie APIs para consumo dos dados por outras aplicações

---

## 🔒 Considerações de Segurança

- Configure controle de acesso baseado em roles (IAM)
- Implemente auditoria de queries
- Defina políticas de retenção de dados
- Garanta conformidade com LGPD/GDPR

---

## 📞 Suporte

Para dúvidas ou sugestões sobre este sistema, consulte a documentação técnica completa no arquivo `technical_documentation.md`.

---

**Desenvolvido com ❤️ por Manus AI**
