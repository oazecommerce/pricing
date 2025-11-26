# Estrutura HTML da Animale - Análise para Scraping

## Informações Fornecidas pelo Usuário

### Nome do Produto
**Seletor CSS**: `#informationsContainer > h1`
**HTML**: `<h1 class="styles_productName__QS3VO" data-product-name="true">Calça De Algodão Com Bordados Na Barra</h1>`

### Preços

#### Preço sem desconto:
**Seletor CSS**: `#informationsContainer > div.styles_container__3OKll > div.styles_pricesRow__wA1Ji`
**HTML**: `<div class="styles_pricesRow__wA1Ji"><span class="styles_price__TgMPV" data-product-price="true">R$&nbsp;1.698,00</span></div>`

#### Preço com desconto:
**HTML**: 
```html
<div class="styles_pricesRow__wA1Ji">
  <span class="styles_listPrice__sNKs_" data-product-list-price="true">R$&nbsp;458,00</span>
  <span class="styles_priceWithDiscount__pVix7" data-product-price="true">R$&nbsp;274,80</span>
  <span class="styles_discount__D2BgQ null">40% off</span>
</div>
```

### Descrição do Produto
**HTML**:
```html
<div class="styles_description__SgT9s" style="height: 236px;">
  <div class="styles_content__yDY6r">
    Calça Lisa com cintura média, shape reto, pences frontais e fechamento por zíper nas costas. 
    A barra arredondada apresenta bordados com proposta artesanal.<br>
    <br>
    Detalhes:<br>
    - Shape reto;<br>
    - Cintura média;<br>
    - Fechamento por zíper nas costas;<br>
    - Barra arredondada;<br>
    - Bordados;<br>
    - A cor do produto nas fotos pode sofrer alteração em decorrência do uso de flash.<br>
  </div>
</div>
```

### Composição
**HTML**:
```html
<div class="styles_composition__ESe1g">
  <div class="styles_titleArea__qbF1E">
    <h4 class="styles_text__Zk_Ig">Composição</h4>
    <svg>...</svg>
  </div>
  <div class="styles_description__SgT9s" style="height: 36px;">
    <div class="styles_content__yDY6r">Indefinido</div>
  </div>
</div>
```

### Breadcrumb (Grupo e Subgrupo)

#### Exemplo 1 - Categoria única:
```html
<ul>
  <li><a href="/">Home</a></li>
  <svg>...</svg>
  <li><a href="/new-collection/calca">Calça</a></li>
</ul>
```

#### Exemplo 2 - Categoria com subcategoria:
```html
<ul>
  <li><a href="/">Home</a></li>
  <svg>...</svg>
  <li><a href="/new-collection/acessorios">Acessórios</a></li>
  <svg>...</svg>
  <li><a href="/new-collection/acessorios/calcado">Calçado</a></li>
</ul>
```

## Informações Observadas no Browser

### Produto Testado: Anel Amour
**URL**: https://www.animale.com.br/anel-amour-ouro-amarelo-12-02-2235-0100/p

### Estrutura Observada:

1. **Nome do Produto**: "Anel Amour"
2. **Referência**: REF: 12.02.2235_0100
3. **Preço**: R$ 7.980,00 ou 12x de R$ 665,00
4. **Breadcrumb**: Home > Animale Oro > Anéis
5. **Descrição**: 
   - Ouro Amarelo 18K
   - Dimensões: 23x18mm
   - Por utilizarmos pedras naturais, elas estão sujeitas a variação de cor.
6. **Composição**: Indefinido

## Seletores CSS Identificados

### Nome do Produto
- `h1.styles_productName__QS3VO[data-product-name="true"]`
- Ou: `#informationsContainer > h1`

### Preços
- **Preço normal**: `span.styles_price__TgMPV[data-product-price="true"]`
- **Preço original (com desconto)**: `span.styles_listPrice__sNKs_[data-product-list-price="true"]`
- **Preço com desconto**: `span.styles_priceWithDiscount__pVix7[data-product-price="true"]`
- **Desconto**: `span.styles_discount__D2BgQ`

### Descrição
- Container: `div.styles_aboutTheProduct__mqo7x`
- Conteúdo: `div.styles_description__SgT9s div.styles_content__yDY6r`

### Composição
- Container: `div.styles_composition__ESe1g`
- Título: `h4.styles_text__Zk_Ig` (contém "Composição")
- Conteúdo: `div.styles_description__SgT9s div.styles_content__yDY6r`

### Breadcrumb
- Container: `ul` (dentro de breadcrumb)
- Links: `li > a`

### Referência
- Padrão: "REF: {codigo}"

## Estratégia de Extração

1. **Nome**: Buscar por `h1[data-product-name="true"]` ou `h1.styles_productName__QS3VO`
2. **Preços**: 
   - Verificar se existe `span[data-product-list-price="true"]` (preço original)
   - Se sim, pegar também `span.styles_priceWithDiscount__pVix7` (preço com desconto)
   - Se não, pegar apenas `span[data-product-price="true"]` (preço único)
3. **Descrição**: Buscar `div.styles_aboutTheProduct__mqo7x` e extrair texto de `div.styles_content__yDY6r`
4. **Composição**: Buscar `div.styles_composition__ESe1g` e extrair texto de `div.styles_content__yDY6r`
5. **Breadcrumb**: Extrair todos os links `li > a` do breadcrumb (exceto "Home")
6. **Imagens**: Buscar todas as imagens do produto no carrossel
