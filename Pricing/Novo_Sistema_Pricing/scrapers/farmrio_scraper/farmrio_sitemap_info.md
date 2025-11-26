# Análise do Sitemap da Farm Rio

## Estrutura do Sitemap

O sitemap da Farm Rio (https://www.farmrio.com.br/sitemap.xml) possui a seguinte estrutura:

### Sitemaps Disponíveis:
- **deco.xml**: Decoração
- **brand-0.xml**: Marcas
- **category-0.xml**: Categorias
- **product-0.xml até product-4.xml**: Produtos (5 arquivos)

### Padrão de URLs de Produtos:

As URLs de produtos seguem o padrão:
```
https://www.farmrio.com.br/{nome-do-produto}-{codigo}/p
```

Exemplos:
- https://www.farmrio.com.br/sand-patch-trio-lenco-multicolorido-306800-2276/p
- https://www.farmrio.com.br/blusa-cropped-manga-tricot-brasil-multicolorido-286943-2276/p
- https://www.farmrio.com.br/vestido-elaborado-bordado-mexirica-53246/p

### Padrão de Identificação:
- Todas as URLs de produtos terminam com `/p`
- O padrão regex para filtrar seria: `/p$`

## Informações Fornecidas pelo Usuário

### Nome do Produto
**Seletor CSS**: `#\32 758172062-0000 > div > div.lg\:flex.bg-white.relative > div.w-full.lg\:w-1\/3 > div > h1`
**HTML**: `<h1 data-out-of-stock-hide="true" class="font-light text-2xl leading-tight px-6 lg:px-0 max-w-[300px] lg:max-w-full text-primary">Saia Cobogó Babados</h1>`

### Preços
**Container**: `div.flex.flex-row.gap-3.lg:gap-1.items-center.mt-[32px]`

**Preço original (com desconto)**:
```html
<span id="list-price" class="line-through text-base-content text-base leading-[18px] lg:text-sm">R$&nbsp;898</span>
```

**Preço com desconto**:
```html
<span id="price" data-has-discount="true" class="font-light leading-[18px] text-base data-[has-discount=false]:lg:text-lg data-[has-discount=false]:lg:leading-6 data-[has-discount=false]:text-primary data-[has-discount=true]:text-error-content">R$&nbsp;628,60</span>
```

### Descrição
**HTML**:
```html
<p class="mt-4 lg:mt-6 text-sm lg:text-xs text-black font-light px-6 lg:px-0 first-letter:uppercase">
saia cobogó babados. confeccionada em tecido leve, apresenta caimento fluido com camadas de babados delicados e um toque de franjas que elevam qualquer produção. cintura com elástico confortável, é perfeita para momentos casuais ou ocasiões especiais. uma peça única que se destaca pela originalidade e charme. FARM RIO original - alto verão 26. <br>
este produto faz parte do movimento <strong>Buena Gente:</strong> da América-Latina, com amor y calor. FARM Rio. este produto faz parte da coleção-cápsula <strong>Tierra de Mil Colores</strong>, no movimento Buena Gente: da América-Latina, com amor y calor. FARM Rio.
</p>
```

### Composição
**HTML**:
```html
<li id="" data-rules="{&quot;type&quot;:&quot;BasedOnProperty&quot;,&quot;propertyName&quot;:&quot;Composição&quot;,&quot;useAsContent&quot;:true}" data-fresh-key="Composição" class="message-li px-6 lg:px-0">
  <div style="margin-left:undefinedpx;" class="flex items-center gap-2">
    <p class="text-base">Composição</p>
  </div>
  <div class="text-sm mt-3 leading-6">70% Algodão 30% Viscose Forro 100% Algodão</div>
</li>
```

### Breadcrumb (Subgrupo)
**Seletor**: `#\32 758172062-0000 > div > div.lg\:flex.bg-white.relative > div.w-full.lg\:w-1\/3 > div > div.font-galano.text-xs.font-light.lowercase > ul > li:nth-child(3) > a`
**HTML**: `<a href="https://www.farmrio.com.br/produtos/saia">Saia</a>`

### Imagem
**HTML**:
```html
<img style="aspect-ratio:708 / 1062;" 
     src="https://lojafarm.vteximg.com.br/arquivos/ids/3713883/354920_54651_1-SAIA-BABADOS-USIACURI-ARTESANAL.jpg?v=638977814173370000" 
     alt="Saia Cobogó Babados" 
     width="708" 
     height="1062" 
     loading="eager" 
     data-fresh-disable-lock="true" 
     srcset="https://lojafarm.vteximg.com.br/arquivos/ids/3713883-708-1062/354920_54651_1-SAIA-BABADOS-USIACURI-ARTESANAL.jpg?v=638977814173370000 708w, https://lojafarm.vteximg.com.br/arquivos/ids/3713883-1416-2124/354920_54651_1-SAIA-BABADOS-USIACURI-ARTESANAL.jpg?v=638977814173370000 1416w" 
     class="w-full h-full object-cover">
```

## Adaptações Necessárias no Código:

1. **Base URL**: `https://www.farmrio.com.br`
2. **Padrão de sitemap de produtos**: `/sitemap/product-{N}.xml` (onde N vai de 0 a 4)
3. **Regex de filtro**: Ajustar para capturar URLs que terminam com `/p`
4. **Número de sitemaps**: 5 arquivos (product-0 até product-4)

## Seletores CSS Identificados

### Nome do Produto
- `h1[data-out-of-stock-hide="true"]`
- Classe: `font-light text-2xl leading-tight`

### Preços
- **Preço original**: `span#list-price`
- **Preço com desconto**: `span#price[data-has-discount="true"]`

### Descrição
- Tag: `p` com classes `mt-4 lg:mt-6 text-sm lg:text-xs text-black font-light`

### Composição
- `li[data-fresh-key="Composição"]`
- Conteúdo: `div.text-sm.mt-3.leading-6`

### Breadcrumb
- Container: `div.font-galano.text-xs.font-light.lowercase > ul`
- Links: `li > a`

### Imagens
- Tag: `img` com `srcset` contendo URLs do domínio `lojafarm.vteximg.com.br`
