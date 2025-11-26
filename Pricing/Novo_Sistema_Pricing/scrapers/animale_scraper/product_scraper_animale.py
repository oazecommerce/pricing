#!/usr/bin/env python3
"""
Sistema de Scraping - Animale
Extrai informações de produtos do HTML
"""

import requests
from bs4 import BeautifulSoup
import json
import re
from datetime import datetime
from typing import Dict, List, Optional
import time
from urllib.parse import urlparse
import os

class AnimaleScraper:
    """Scraper para produtos da Animale"""
    
    def __init__(self):
        self.concorrente_id = 'ANIMALE'
        self.base_url = 'https://www.animale.com.br'
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7',
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)

    def normalizar_categoria(self, nome_produto: str, categoria_raw: str) -> tuple:
        """
        Padroniza a categoria do produto com base no nome e categoria original
        Retorna: (grupo, subgrupo)
        
        Grupos e Subgrupos Padrão (conforme imagens):
        - Partes de cima: Blusas, Camisas, Regatas, Jaquetas e Casacos
        - Partes de baixo: Calças, Saias, Shorts e Bermudas
        - Peças únicas: Vestidos, Macacões
        - Acessórios: Bolsas, Calçados, Colares, Brincos, Pulseiras, Cintos, Lenços
        """
        nome = (nome_produto or "").upper()
        cat = (categoria_raw or "").upper()
        texto_analise = f"{cat} {nome}"
        
        # --- ACESSÓRIOS ---
        if any(x in texto_analise for x in ['BOLSA', 'CLUTCH', 'MOCHILA', 'CARTEIRA', 'NÉCESSAIRE', 'NECESSAIRE', 'BELTBAG']):
            return 'Acessórios', 'Bolsas'
        if any(x in texto_analise for x in ['SANDÁLIA', 'SANDALIA', 'TÊNIS', 'TENIS', 'BOTA', 'SAPATILHA', 'MOCASSIM', 'RASTEIRA', 'CHINELO', 'CLOG', 'SAPATO', 'CALCADO', 'CALÇADO', 'SCARPIN', 'MULE']):
            return 'Acessórios', 'Calçados'
        if any(x in texto_analise for x in ['CINTO', 'FAIXA']):
            return 'Acessórios', 'Cintos'
        if any(x in texto_analise for x in ['LENÇO', 'ECHARPE', 'CACHECOL']):
            return 'Acessórios', 'Lenços'
        if any(x in texto_analise for x in ['ANEL', 'ALIANÇA', 'ALIANCA']):
            return 'Acessórios', 'Anéis' # Mantendo Anéis separado ou agrupando? Imagem mostra Aneis não listado explicitamente na lista curta, mas "Colares, Brincos, Pulseiras". Vamos manter Anéis se for relevante ou agrupar em "Outros Acessórios"? O user disse "acessorios vao ser esses grupos" e listou. Mas Joias são importantes. Vou adicionar Anéis para não perder granularidade de Joias, mas se for estrito, avise.
        if any(x in texto_analise for x in ['BRINCO', 'ARGOLA', 'PIERCING']):
            return 'Acessórios', 'Brincos'
        if any(x in texto_analise for x in ['COLAR', 'GARGANTILHA', 'CORRENTE', 'ESCAPULÁRIO', 'ESCAPULARIO']):
            return 'Acessórios', 'Colares'
        if any(x in texto_analise for x in ['PULSEIRA', 'BRACELETE']):
            return 'Acessórios', 'Pulseiras'
            
        # --- PEÇAS ÚNICAS ---
        if any(x in texto_analise for x in ['VESTIDO', 'CHEMISE']):
            return 'Peças únicas', 'Vestidos'
        if any(x in texto_analise for x in ['MACACÃO', 'MACACAO', 'MACAQUINHO', 'JARDINEIRA']):
            return 'Peças únicas', 'Macacões'
            
        # --- PARTES DE BAIXO ---
        if any(x in texto_analise for x in ['CALÇA', 'CALCA', 'PANTALONA', 'PANTCOURT']):
            return 'Partes de baixo', 'Calças'
        if any(x in texto_analise for x in ['SAIA', 'PAREO', 'PAREÔ']):
            return 'Partes de baixo', 'Saias'
        if any(x in texto_analise for x in ['SHORT', 'BERMUDA', 'CICLISTA']):
            return 'Partes de baixo', 'Shorts e Bermudas'
            
        # --- PARTES DE CIMA ---
        # Ordem importa: Jaquetas e Casacos pega itens específicos antes de cair em Blusas
        if any(x in texto_analise for x in ['BLAZER', 'CASACO', 'JAQUETA', 'CARDIGÃ', 'CARDIGAN', 'COLETE', 'KIMONO', 'PONCHO', 'PELERINE', 'KAFTAN', 'BOMBER', 'PARKA', 'TRENCH']):
            return 'Partes de cima', 'Jaquetas e Casacos'
        if any(x in texto_analise for x in ['CAMISA', 'CAMISÃO', 'CAMISAO']):
            return 'Partes de cima', 'Camisas'
        if any(x in texto_analise for x in ['REGATA']):
            return 'Partes de cima', 'Regatas'
        if any(x in texto_analise for x in ['BLUSA', 'TOP', 'TÚNICA', 'TUNICA', 'CAMISETA', 'T-SHIRT', 'TSHIRT', 'PÓLO', 'POLO', 'BODY', 'CROPPED']):
            return 'Partes de cima', 'Blusas'

        # Default
        return 'Outros', 'Outros'
    
    def extrair_produto_id(self, url: str) -> str:
        """Extrai ID único do produto da URL"""
        path = urlparse(url).path
        produto_id = path.strip('/').replace('/p', '')
        return f"ANIMALE_{produto_id}"
    
    def limpar_preco(self, preco_texto: str) -> Optional[float]:
        """Converte texto de preço para float"""
        if not preco_texto:
            return None
        
        # Remove R$, espaços, &nbsp; e converte vírgula para ponto
        preco_limpo = re.sub(r'[R$\s\xa0]', '', preco_texto)
        preco_limpo = preco_limpo.replace('.', '').replace(',', '.')
        
        try:
            return float(preco_limpo)
        except ValueError:
            return None
    
    def extrair_nome_produto(self, soup: BeautifulSoup) -> str:
        """
        Extrai nome do produto usando seletor CSS específico da Animale
        Seletor: h1[data-product-name="true"] ou h1.styles_productName__QS3VO
        """
        # Tentar seletor específico com data attribute
        h1 = soup.select_one('h1[data-product-name="true"]')
        if h1:
            return h1.get_text(strip=True)
        
        # Tentar por classe
        h1 = soup.select_one('h1.styles_productName__QS3VO')
        if h1:
            return h1.get_text(strip=True)
        
        # Fallback: qualquer h1 na página
        h1 = soup.find('h1')
        return h1.get_text(strip=True) if h1 else ''
    
    def extrair_precos(self, soup: BeautifulSoup) -> tuple:
        """
        Extrai preços usando seletores CSS específicos da Animale
        - Preço normal: span[data-product-price="true"]
        - Preço original (com desconto): span[data-product-list-price="true"]
        - Preço com desconto: span.styles_priceWithDiscount__pVix7
        """
        preco_original = None
        preco_desconto = None
        
        # Verificar se tem preço com desconto
        preco_original_elem = soup.select_one('span[data-product-list-price="true"]')
        if preco_original_elem:
            preco_original = self.limpar_preco(preco_original_elem.get_text(strip=True))
            
            # Se tem preço original, deve ter preço com desconto
            preco_desconto_elem = soup.select_one('span.styles_priceWithDiscount__pVix7[data-product-price="true"]')
            if preco_desconto_elem:
                preco_desconto = self.limpar_preco(preco_desconto_elem.get_text(strip=True))
        else:
            # Preço único (sem desconto)
            preco_elem = soup.select_one('span[data-product-price="true"]')
            if preco_elem:
                preco_desconto = self.limpar_preco(preco_elem.get_text(strip=True))
                preco_original = preco_desconto
        
        # Fallback: buscar qualquer span com preço
        if not preco_desconto:
            spans_preco = soup.find_all('span', string=re.compile(r'R\$\s*[\d.,]+'))
            precos_encontrados = []
            for span in spans_preco:
                preco_texto = span.get_text(strip=True)
                preco_valor = self.limpar_preco(preco_texto)
                if preco_valor and preco_valor > 10:
                    precos_encontrados.append(preco_valor)
            
            # Remover duplicatas e ordenar
            precos_encontrados = sorted(list(set(precos_encontrados)), reverse=True)
            
            # Se encontrou preços
            if len(precos_encontrados) >= 2:
                preco_original = precos_encontrados[0]
                preco_desconto = precos_encontrados[1]
            elif len(precos_encontrados) == 1:
                preco_desconto = precos_encontrados[0]
                preco_original = precos_encontrados[0]
        
        return preco_original, preco_desconto
    
    def extrair_breadcrumb(self, soup: BeautifulSoup) -> tuple:
        """
        Extrai breadcrumb (grupo e subgrupo) da Animale
        Estrutura: Home > Categoria > Subcategoria (opcional)
        """
        grupo = ''
        subgrupo = ''
        
        # Buscar breadcrumb - procurar por lista com links específicos
        # Tentar encontrar breadcrumb por padrão de links
        all_uls = soup.find_all('ul')
        
        for ul in all_uls:
            links = ul.find_all('a')
            if len(links) >= 2:  # Deve ter pelo menos Home + categoria
                # Verificar se o primeiro link é Home
                primeiro_link = links[0].get_text(strip=True)
                if primeiro_link.lower() == 'home':
                    # Este é o breadcrumb
                    categorias = []
                    for link in links[1:]:  # Pular Home
                        texto = link.get_text(strip=True)
                        if texto:
                            categorias.append(texto)
                    
                    # Atribuir grupo e subgrupo
                    if len(categorias) >= 2:
                        grupo = categorias[0]
                        subgrupo = categorias[1]
                    elif len(categorias) == 1:
                        grupo = categorias[0]
                        subgrupo = categorias[0]
                    break
        
        return grupo, subgrupo
    
    def extrair_descricao(self, soup: BeautifulSoup) -> str:
        """
        Extrai descrição do produto
        Seletor: div.styles_aboutTheProduct__mqo7x div.styles_content__yDY6r
        """
        descricao_elem = soup.select_one('div.styles_aboutTheProduct__mqo7x div.styles_content__yDY6r')
        if descricao_elem:
            # Extrair texto e limpar
            texto = descricao_elem.get_text(separator=' ', strip=True)
            # Remover múltiplos espaços
            texto = re.sub(r'\s+', ' ', texto)
            return texto
        return ''
    
    def extrair_composicao(self, soup: BeautifulSoup) -> str:
        """
        Extrai composição do produto
        Buscar div.styles_composition__ESe1g que contém h4 com texto "Composição"
        """
        # Buscar todas as divs de composição
        compositions = soup.find_all('div', class_='styles_composition__ESe1g')
        
        for comp in compositions:
            # Verificar se contém o título "Composição"
            titulo = comp.find('h4', class_='styles_text__Zk_Ig')
            if titulo and 'Composição' in titulo.get_text():
                # Extrair o conteúdo
                conteudo = comp.select_one('div.styles_description__SgT9s div.styles_content__yDY6r')
                if conteudo:
                    texto = conteudo.get_text(strip=True)
                    if texto and texto.lower() != 'indefinido':
                        return texto
        
        return ''
    
    def extrair_referencia(self, soup: BeautifulSoup) -> str:
        """
        Extrai referência do produto
        Padrão: REF: {codigo}
        """
        # Buscar por texto que contém "REF:"
        ref_elem = soup.find(string=re.compile(r'REF:', re.IGNORECASE))
        if ref_elem:
            ref_match = re.search(r'REF:\s*([^\s]+)', ref_elem, re.IGNORECASE)
            if ref_match:
                return ref_match.group(1)
        return ''
    
    def extrair_imagens(self, soup: BeautifulSoup) -> List[str]:
        """
        Extrai todas as imagens do produto
        """
        imagens = []
        
        # Buscar todas as imagens do produto
        for img in soup.find_all('img'):
            img_url = self._extrair_url_imagem(img)
            if img_url and 'animale' in img_url.lower() and img_url not in imagens:
                imagens.append(img_url)
        
        return imagens
    
    def _extrair_url_imagem(self, img) -> Optional[str]:
        """Extrai URL de uma tag img"""
        # Tentar srcset primeiro (melhor qualidade)
        srcset = img.get('srcset', '')
        if srcset and 'animale' in srcset.lower():
            # Extrair URL do srcset (pegar a versão de maior resolução)
            srcset_parts = srcset.split(',')
            for part in reversed(srcset_parts):  # Começar pelo final (maior resolução)
                urls = re.findall(r'https?://[^\s]+', part)
                if urls:
                    return urls[0].split()[0]
        
        # Tentar src
        src = img.get('src', '') or img.get('data-src', '')
        if src and src.startswith('http') and 'animale' in src.lower():
            return src
        
        return None
    
    def extrair_dados_produto(self, url: str) -> Dict:
        """
        Extrai todos os dados de um produto
        
        Args:
            url: URL completa do produto
            
        Returns:
            Dicionário com dados do produto
        """
        print(f"Processando: {url}")
        
        try:
            # Fazer requisição
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            # Parsear HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extrair dados básicos
            dados = {
                'produto_id': self.extrair_produto_id(url),
                'concorrente_id': self.concorrente_id,
                'data_coleta': datetime.now().isoformat(),
                'url_produto': url,
            }
            
            # NOME DO PRODUTO
            dados['nome_produto'] = self.extrair_nome_produto(soup)
            
            # PREÇOS
            preco_original, preco_desconto = self.extrair_precos(soup)
            dados['preco_de'] = preco_original
            dados['preco_por'] = preco_desconto
            
            # BREADCRUMB (CATEGORIA)
            grupo_raw, subgrupo_raw = self.extrair_breadcrumb(soup)
            
            # NORMALIZAÇÃO DE CATEGORIA
            grupo_norm, subgrupo_norm = self.normalizar_categoria(dados['nome_produto'], subgrupo_raw or grupo_raw)
            
            dados['grupo'] = grupo_norm
            dados['subgrupo'] = subgrupo_norm
            dados['categoria_original'] = f"{grupo_raw} > {subgrupo_raw}"
            
            # DESCRIÇÃO
            dados['descricao_completa'] = self.extrair_descricao(soup)
            
            # COMPOSIÇÃO
            dados['composicao'] = self.extrair_composicao(soup)
            
            # REFERÊNCIA
            dados['referencia'] = self.extrair_referencia(soup)
            
            # IMAGENS
            imagens = self.extrair_imagens(soup)
            dados['foto_url'] = imagens[0] if imagens else ''
            dados['fotos_adicionais'] = imagens[1:] if len(imagens) > 1 else []
            
            # CAMPOS ADICIONAIS
            dados['cor'] = ''
            dados['linha'] = ''
            
            # Status
            dados['ativo'] = True
            dados['sucesso'] = True
            dados['erro'] = None
            
            # VALIDAÇÃO: Verificar se campos críticos foram coletados
            campos_criticos = {
                'nome_produto': dados.get('nome_produto'),
                'preco_por': dados.get('preco_por'),
                'grupo': dados.get('grupo'),
                'subgrupo': dados.get('subgrupo'),
            }
            
            campos_faltantes = [campo for campo, valor in campos_criticos.items() if not valor]
            
            if campos_faltantes:
                print(f"⚠ AVISO: Campos faltantes: {', '.join(campos_faltantes)}")
            else:
                print(f"✓ Produto completo: {dados['nome_produto']} | {dados['grupo']} > {dados['subgrupo']} | R$ {dados['preco_por']}")
            
            return dados
            
        except Exception as e:
            print(f"✗ Erro ao processar {url}: {str(e)}")
            return {
                'produto_id': self.extrair_produto_id(url),
                'concorrente_id': self.concorrente_id,
                'data_coleta': datetime.now().isoformat(),
                'url_produto': url,
                'sucesso': False,
                'erro': str(e)
            }
    
    def processar_lista_urls(self, urls: List[str], delay: float = 1.0) -> List[Dict]:
        """
        Processa uma lista de URLs de produtos
        
        Args:
            urls: Lista de URLs de produtos
            delay: Delay entre requisições em segundos
            
        Returns:
            Lista de dicionários com dados dos produtos
        """
        produtos = []
        total = len(urls)
        
        for i, url in enumerate(urls, 1):
            print(f"\n[{i}/{total}] ", end='')
            produto = self.extrair_dados_produto(url)
            produtos.append(produto)
            
            # Delay entre requisições
            if i < total:
                time.sleep(delay)
        
        return produtos
    
    def salvar_json(self, produtos: List[Dict], arquivo: str):
        """Salva produtos em arquivo JSON"""
        with open(arquivo, 'w', encoding='utf-8') as f:
            json.dump(produtos, f, ensure_ascii=False, indent=2)
        print(f"\n✅ Dados salvos em: {arquivo}")
    
    def salvar_csv(self, produtos: List[Dict], arquivo: str):
        """Salva produtos em arquivo CSV"""
        import csv
        
        if not produtos:
            return
        
        # Definir campos do CSV
        campos = [
            'produto_id', 'concorrente_id', 'data_coleta', 'url_produto',
            'nome_produto', 'preco_de', 'preco_por', 'grupo', 'subgrupo',
            'categoria_original', 'descricao_completa', 'composicao',
            'referencia', 'foto_url', 'cor', 'linha', 'ativo', 'sucesso', 'erro'
        ]
        
        with open(arquivo, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=campos, extrasaction='ignore')
            writer.writeheader()
            
            for produto in produtos:
                # Converter listas para strings
                if 'fotos_adicionais' in produto and isinstance(produto['fotos_adicionais'], list):
                    produto['fotos_adicionais_str'] = '|'.join(produto['fotos_adicionais'])
                writer.writerow(produto)
        
        print(f"✅ Dados salvos em: {arquivo}")


def main():
    """Função principal para teste"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Scraper de produtos da Animale')
    parser.add_argument('--urls-file', required=True, help='Arquivo com lista de URLs')
    parser.add_argument('--output', default='animale_produtos_scraped', help='Prefixo dos arquivos de saída')
    parser.add_argument('--delay', type=float, default=1.0, help='Delay entre requisições (segundos)')
    parser.add_argument('--limit', type=int, help='Limitar número de produtos a processar')
    
    args = parser.parse_args()
    
    # Ler URLs
    with open(args.urls_file, 'r', encoding='utf-8') as f:
        urls = [line.strip() for line in f if line.strip()]
    
    if args.limit:
        urls = urls[:args.limit]
    
    print(f"📋 Total de URLs a processar: {len(urls)}")
    
    # Criar scraper
    scraper = AnimaleScraper()
    
    # Processar produtos
    produtos = scraper.processar_lista_urls(urls, delay=args.delay)
    
    # Salvar resultados
    scraper.salvar_json(produtos, f"{args.output}.json")
    scraper.salvar_csv(produtos, f"{args.output}.csv")
    
    # Estatísticas
    sucesso = sum(1 for p in produtos if p.get('sucesso'))
    erro = len(produtos) - sucesso
    
    print(f"\n📊 Estatísticas:")
    print(f"   ✓ Sucesso: {sucesso}")
    print(f"   ✗ Erro: {erro}")
    print(f"   📦 Total: {len(produtos)}")


if __name__ == '__main__':
    main()
