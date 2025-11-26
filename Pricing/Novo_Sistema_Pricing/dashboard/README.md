# Dashboard de Pricing - Guia de Uso

## 🚀 Como Executar

### 1. Criar Ambiente Virtual (venv)

**Windows PowerShell:**
```powershell
# Navegar até a pasta do dashboard
cd c:\Users\Matheus\Documents\Pricing\Novo_Sistema_Pricing\dashboard

# Criar ambiente virtual
python -m venv venv

# Ativar o ambiente virtual
.\venv\Scripts\Activate.ps1

# Se der erro de execução de scripts, execute primeiro:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

**Windows CMD:**
```cmd
# Criar ambiente virtual
python -m venv venv

# Ativar o ambiente virtual
venv\Scripts\activate.bat
```

### 2. Instalar Dependências

```bash
pip install -r requirements.txt
```

### 3. Configurar Autenticação GCP

```bash
gcloud auth application-default login
```

### 4. Executar o Dashboard

```bash
streamlit run app.py
```

O dashboard abrirá automaticamente no navegador em `http://localhost:8501`

### 5. Desativar o Ambiente Virtual (quando terminar)

```bash
deactivate
```

## 📊 Funcionalidades

### Filtros Disponíveis
- **Período**: Hoje, Últimos 7 dias, Últimos 30 dias ou Customizado
- **Concorrentes**: Seleção múltipla de marcas

### Seções do Dashboard

1. **KPIs Principais**
   - Total de Produtos
   - Marcas Monitoradas
   - Preço Médio
   - Desconto Médio

2. **Análise de Sortimento**
   - Tabela dinâmica com SKUs por categoria
   - Percentual de representatividade

3. **Análise de Precificação**
   - Gráficos de range de preços por categoria
   - Visualização de min/médio/max
   - Tooltip com detalhes ao passar o mouse

## 🎨 Personalização

Para alterar cores ou layout, edite o arquivo `app.py`:
- Cores dos gráficos: linha 212 (`color='#5B9BD5'`)
- Layout: `st.set_page_config()` no início do arquivo

## 🔧 Troubleshooting

### Erro ao ativar venv no PowerShell
Se receber erro de política de execução:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Erro de autenticação GCP
Certifique-se de ter executado:
```bash
gcloud auth application-default login
```

### Dashboard não carrega dados
Verifique se:
1. O BigQuery está configurado corretamente
2. As tabelas `dim_products` e `dim_competitors` existem
3. Há dados carregados nas tabelas

## 📝 Notas

- Os dados são atualizados automaticamente do BigQuery
- Cache de 1 hora para otimizar performance
- Responsivo para diferentes tamanhos de tela
- Requer Python 3.8 ou superior
