#!/usr/bin/env python3
"""
Sistema de Scraping - Shoulder (com Playwright)
Extrai informações de produtos usando Playwright
Nomes de colunas normalizados para BigQuery
"""

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
from bs4 import BeautifulSoup
import json
import re
from datetime import datetime
from typing import Dict, List, Optional
import time
from urllib.parse import urlparse

class ShoulderPlaywrightScraper:
    """Scraper para produtos da Shoulder usando Playwright"""
    
    # Mapeamento de nomes de campos para BigQuery
    BIGQUERY_FIELDS = {
        'product_id': 'product_id',
        'competitor_id': 'competitor_id',
        'url': 'url',
        'name': 'name',
        'sku': 'sku',
        'reference': 'reference',
        'price_original': 'price_original',
        'price_final': 'price_final',
        'description': 'description',
        'material_raw': 'material_raw',
        'material_ai_class': 'material_ai_class',
        'category_raw': 'category_raw',
        'category_group': 'category_group',
        'category_normalized': 'category_normalized',
        'style_ai_tags': 'style_ai_tags',
        'color': 'color',
        'line': 'line',
        'image_url': 'image_url',
        'additional_images': 'additional_images',
        'captured_at': 'captured_at',
        'first_seen_at': 'first_seen_at',
        'last_seen_at': 'last_seen_at',
        'sucesso': 'sucesso',
        'erro': 'erro'
    }
    
    def __init__(self, headless: bool = True):
        self.competitor_id = 'SHOULDER'
        self.base_url = 'https://www.shoulder.com.br'
        self.headless = headless
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        
    def __enter__(self):
        """Context manager entry"""
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(
            headless=self.headless,
            args=['--no-sandbox', '--disable-dev-shm-usage']
        )
        self.context = self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        self.page = self.context.new_page()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        if self.page:
            self.page.close()
        if self.context:
            self.context.close()
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
    
    def extrair_categoria_do_nome(self, nome_produto: str) -> str:
        """Extrai a categoria do nome do produto (sempre o primeiro termo)"""
        if not nome_produto:
            return ''
        
        # A categoria é sempre o primeiro termo antes do espaço
        partes = nome_produto.split()
        if partes:
            return partes[0]
        
        return ''
    
    def normalizar_categoria(self, categoria_raw: str) -> tuple:
        """Padroniza a categoria do produto"""
        cat = (categoria_raw or "").upper()
        
        # ACESSÓRIOS
        if any(x in cat for x in ['BOLSA', 'CLUTCH', 'MOCHILA', 'CARTEIRA']):
            return 'Acessórios', 'Bolsas'
        if any(x in cat for x in ['SANDÁLIA', 'SANDALIA', 'TÊNIS', 'TENIS', 'BOTA', 'SAPATILHA', 'CHINELO', 'SAPATO']):
            return 'Acessórios', 'Calçados'
        if any(x in cat for x in ['COLAR', 'GARGANTILHA', 'CORRENTE', 'BRINCO', 'ARGOLA', 'PULSEIRA', 'ANEL']):
            return 'Acessórios', 'Joias'
        if any(x in cat for x in ['CINTO', 'FAIXA']):
            return 'Acessórios', 'Cintos'
        if any(x in cat for x in ['LENÇO', 'ECHARPE', 'CACHECOL']):
            return 'Acessórios', 'Lenços'
            
        # PEÇAS ÚNICAS
        if any(x in cat for x in ['VESTIDO']):
            return 'Peças únicas', 'Vestidos'
        if any(x in cat for x in ['MACACÃO', 'MACACAO', 'MACAQUINHO']):
            return 'Peças únicas', 'Macacões'
            
        # PARTES DE BAIXO
        if any(x in cat for x in ['CALÇA', 'CALCA', 'JEANS', 'PANTALONA']):
            return 'Partes de baixo', 'Calças'
        if any(x in cat for x in ['SAIA']):
            return 'Partes de baixo', 'Saias'
        if any(x in cat for x in ['SHORT', 'BERMUDA']):
            return 'Partes de baixo', 'Shorts e Bermudas'
            
        # PARTES DE CIMA
        if any(x in cat for x in ['JAQUETA', 'CASACO', 'BLAZER', 'COLETE']):
            return 'Partes de cima', 'Jaquetas e Casacos'
        if any(x in cat for x in ['CAMISA']):
            return 'Partes de cima', 'Camisas'
        if any(x in cat for x in ['BLUSA', 'TOP', 'BODY', 'CROPPED', 'REGATA']):
            return 'Partes de cima', 'Blusas'
            
        # Fallback
        if cat and len(cat) < 30:
            return 'Outros', cat.title()
            
        return 'Outros', 'Outros'
    
    def extrair_produto_id(self, url: str) -> str:
        """Extrai ID único do produto da URL"""
        # Exemplo: https://www.shoulder.com.br/produto/blusa-acetinada-151239
        match = re.search(r'-(\d+)$', url)
        if match:
            return f"SHOULDER_{match.group(1)}"
        
        # Fallback: usar o path completo
        path = urlparse(url).path.strip('/').replace('produto/', '')
        return f"SHOULDER_{path}"
    
    def limpar_preco(self, preco_texto: str) -> Optional[float]:
        """Converte texto de preço para float"""
        if not preco_texto:
            return None
        
        preco_limpo = re.sub(r'[R$\s\xa0]', '', preco_texto)
        preco_limpo = preco_limpo.replace('.', '').replace(',', '.')
        
        try:
            return float(preco_limpo)
        except ValueError:
            return None
    
    def clicar_e_extrair_conteudo(self, seletor_botao: str, seletor_conteudo: str) -> str:
        """Clica em um botão e extrai o conteúdo revelado"""
        try:
            # Tentar clicar no botão
            self.page.click(seletor_botao, timeout=3000)
            time.sleep(0.5)
            
            # Extrair conteúdo
            elemento = self.page.query_selector(seletor_conteudo)
            if elemento:
                return elemento.inner_text().strip()
        except:
            pass
        
        return ''
    
    def extrair_dados_produto(self, url: str) -> Dict:
        """Extrai todos os dados de um produto"""
        print(f"Processando: {url}")
        
        try:
            # Navegar para a página
            self.page.goto(url, wait_until='domcontentloaded', timeout=30000)
            
            # Aguardar carregamento do h1
            try:
                self.page.wait_for_selector('h1', timeout=10000)
            except PlaywrightTimeout:
                pass
            
            # Aguardar um pouco mais para garantir renderização
            time.sleep(1.5)
            
            # Obter HTML renderizado
            html = self.page.content()
            soup = BeautifulSoup(html, 'html.parser')
            
            # Timestamp
            now = datetime.now().isoformat()
            
            # Extrair dados básicos
            dados = {
                'product_id': self.extrair_produto_id(url),
                'competitor_id': self.competitor_id,
                'url': url,
                'captured_at': now,
                'first_seen_at': now,
                'last_seen_at': now,
            }

            # Verificar se é página 404
            if "Erro 404" in self.page.title() or self.page.query_selector("text=Parece que não encontramos peças"):
                print(f"⚠ Página 404 (Produto não encontrado): {url}")
                return {
                    'product_id': self.extrair_produto_id(url),
                    'competitor_id': self.competitor_id,
                    'url': url,
                    'captured_at': now,
                    'sucesso': False,
                    'erro': "404 - Produto não encontrado"
                }

            # NOME DO PRODUTO
            # Seletor: h1 dentro de div específica
            h1 = soup.find('h1')
            nome_produto = h1.get_text(strip=True) if h1 else ''
            dados['name'] = nome_produto
            
            # CATEGORIA (extraída do nome - sempre o primeiro termo)
            categoria_raw = self.extrair_categoria_do_nome(nome_produto)
            dados['category_raw'] = categoria_raw
            
            # NORMALIZAÇÃO DE CATEGORIA
            grupo, subgrupo = self.normalizar_categoria(categoria_raw)
            dados['category_group'] = grupo
            dados['category_normalized'] = subgrupo
            
            # PREÇOS
            # Seletor: #product-prices-div > div > span
            preco_original = None
            preco_final = None
            
            # Buscar todos os spans de preço
            spans_preco = soup.select('#product-prices-div span')
            precos = []
            
            for span in spans_preco:
                texto = span.get_text(strip=True)
                if 'R$' in texto:
                    preco_valor = self.limpar_preco(texto)
                    if preco_valor and preco_valor > 10:
                        precos.append(preco_valor)
            
            # Se tem 2 preços, o maior é o original e o menor é o final
            if len(precos) >= 2:
                precos_sorted = sorted(precos, reverse=True)
                preco_original = precos_sorted[0]
                preco_final = precos_sorted[1]
            elif len(precos) == 1:
                preco_final = precos[0]
                preco_original = precos[0]
            
            dados['price_original'] = preco_original
            dados['price_final'] = preco_final
            
            # DESCRIÇÃO
            # Clicar no botão "Sobre" e extrair conteúdo
            descricao = ''
            try:
                # Tentar encontrar e clicar no botão "Sobre"
                botao_sobre = self.page.query_selector('button[aria-label="sobre"]')
                if botao_sobre:
                    botao_sobre.click()
                    time.sleep(0.5)
                    
                    # Extrair conteúdo da descrição
                    conteudo_sobre = self.page.query_selector('#content-information ul.about')
                    if conteudo_sobre:
                        descricao = conteudo_sobre.inner_text().strip()
                        # Limpar quebras de linha extras
                        descricao = re.sub(r'\n\s*\n', '\n', descricao)
            except:
                pass
            
            dados['description'] = descricao
            
            # COMPOSIÇÃO
            # Clicar no botão "Composição" e extrair conteúdo
            composicao = ''
            try:
                # Tentar encontrar e clicar no botão "Composição"
                botao_comp = self.page.query_selector('button[aria-label="Composição"]')
                if botao_comp:
                    botao_comp.click()
                    time.sleep(0.5)
                    
                    # Extrair conteúdo da composição
                    conteudo_comp = self.page.query_selector('#content-information div.composition')
                    if conteudo_comp:
                        composicao = conteudo_comp.inner_text().strip()
            except:
                pass
            
            dados['material_raw'] = composicao
            dados['material_ai_class'] = ''  # Para classificação futura com IA
            
            # SKU e REFERÊNCIA
            # Extrair do ID do produto
            match = re.search(r'-(\d+)$', url)
            if match:
                dados['sku'] = match.group(1)
                dados['reference'] = match.group(1)
            else:
                dados['sku'] = ''
                dados['reference'] = ''
            
            # IMAGENS
            imagens = []
            
            # Buscar todas as imagens do produto
            for img in soup.find_all('img'):
                src = img.get('src', '') or img.get('data-src', '')
                if src and 'fbitsstatic.net' in src and '/img/p/' in src:
                    # Limpar parâmetros de URL
                    src = re.sub(r'\?.*$', '', src)
                    if src not in imagens and not any(x in src for x in ['icon', 'logo']):
                        imagens.append(src)
            
            dados['image_url'] = imagens[0] if imagens else ''
            dados['additional_images'] = imagens[1:] if len(imagens) > 1 else []
            
            # COR e LINHA
            dados['color'] = ''
            dados['line'] = ''
            
            # TAGS DE ESTILO (para IA futura)
            dados['style_ai_tags'] = []
            
            # STATUS
            dados['sucesso'] = True
            dados['erro'] = None
            
            # VALIDAÇÃO
            campos_criticos = {
                'name': dados.get('name'),
                'price_final': dados.get('price_final'),
                'category_group': dados.get('category_group'),
            }
            
            campos_faltantes = [campo for campo, valor in campos_criticos.items() if not valor]
            
            if campos_faltantes:
                print(f"⚠ AVISO: Campos faltantes: {', '.join(campos_faltantes)}")
                # Regra de negócio: Se não tem nome, não podemos categorizar, então é falha
                if 'name' in campos_faltantes:
                    dados['sucesso'] = False
                    dados['erro'] = f"Campos faltantes: {', '.join(campos_faltantes)}"
            else:
                print(f"✓ Produto completo: {dados['name']} | {dados['category_group']} > {dados['category_normalized']} | R$ {dados['price_final']}")
            
            return dados
            
        except Exception as e:
            print(f"✗ Erro ao processar {url}: {str(e)}")
            now = datetime.now().isoformat()
            return {
                'product_id': self.extrair_produto_id(url),
                'competitor_id': self.competitor_id,
                'url': url,
                'captured_at': now,
                'first_seen_at': now,
                'last_seen_at': now,
                'sucesso': False,
                'erro': str(e)
            }
    
    def processar_lista_urls(self, urls: List[str], delay: float = 1.5) -> List[Dict]:
        """Processa uma lista de URLs de produtos"""
        produtos = []
        total = len(urls)
        
        for i, url in enumerate(urls, 1):
            print(f"\n[{i}/{total}] ", end='')
            produto = self.extrair_dados_produto(url)
            produtos.append(produto)
            
            if i < total:
                time.sleep(delay)
        
        return produtos
    
    @staticmethod
    def salvar_json(produtos: List[Dict], arquivo: str):
        """Salva produtos em arquivo JSON"""
        with open(arquivo, 'w', encoding='utf-8') as f:
            json.dump(produtos, f, ensure_ascii=False, indent=2)
        print(f"\n✅ Dados salvos em: {arquivo}")
    
    @staticmethod
    def salvar_csv(produtos: List[Dict], arquivo: str):
        """Salva produtos em arquivo CSV"""
        import csv
        
        if not produtos:
            return
        
        # Campos na ordem do BigQuery
        campos = [
            'product_id', 'competitor_id', 'url', 'name', 'sku', 'reference',
            'price_original', 'price_final', 'description', 'material_raw',
            'material_ai_class', 'category_raw', 'category_group',
            'category_normalized', 'style_ai_tags', 'color', 'line',
            'image_url', 'captured_at', 'first_seen_at', 'last_seen_at',
            'sucesso', 'erro'
        ]
        
        with open(arquivo, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=campos, extrasaction='ignore')
            writer.writeheader()
            
            for produto in produtos:
                # Converter listas para strings
                if 'additional_images' in produto and isinstance(produto['additional_images'], list):
                    produto['additional_images_str'] = '|'.join(produto['additional_images'])
                if 'style_ai_tags' in produto and isinstance(produto['style_ai_tags'], list):
                    produto['style_ai_tags_str'] = '|'.join(produto['style_ai_tags'])
                
                writer.writerow(produto)
        
        print(f"✅ Dados salvos em: {arquivo}")


def main():
    """Função principal"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Scraper de produtos da Shoulder (Playwright)')
    parser.add_argument('--urls-file', required=True, help='Arquivo com lista de URLs')
    parser.add_argument('--output', default='shoulder_produtos_scraped', help='Prefixo dos arquivos de saída')
    parser.add_argument('--delay', type=float, default=1.5, help='Delay entre requisições (segundos)')
    parser.add_argument('--limit', type=int, help='Limitar número de produtos a processar')
    parser.add_argument('--no-headless', action='store_true', help='Executar browser visível')
    
    args = parser.parse_args()
    
    # Ler URLs
    with open(args.urls_file, 'r', encoding='utf-8') as f:
        urls = [line.strip() for line in f if line.strip() and line.strip().startswith('http')]
    
    if args.limit:
        urls = urls[:args.limit]
    
    print(f"📋 Total de URLs a processar: {len(urls)}")
    
    # Criar scraper e processar
    with ShoulderPlaywrightScraper(headless=not args.no_headless) as scraper:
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

# Função wrapper para compatibilidade com o runner.py e Schema do BigQuery
def scrape(url: str):
    """
    Função wrapper que instancia o scraper e extrai dados de uma única URL.
    Usada pelo runner.py para processamento paralelo/sequencial.
    """
    # Instanciar scraper (headless=True por padrão)
    # Nota: Playwright sync não é thread-safe se compartilharmos a instância,
    # mas aqui estamos criando uma nova instância por chamada (por thread/processo).
    with ShoulderPlaywrightScraper(headless=True) as scraper:
        raw_data = scraper.extrair_dados_produto(url)
        
        # Mapeamento de chaves (Schema BigQuery)
        bq_data = {
            "product_id": raw_data.get("product_id"),
            "sku": raw_data.get("sku"),
            "competitor_id": raw_data.get("competitor_id"),
            "name": raw_data.get("name"),
            "price_original": raw_data.get("price_original"),
            "price_final": raw_data.get("price_final"),
            "category_group": raw_data.get("category_group"),
            "category_raw": raw_data.get("category_raw"),
            "category_normalized": raw_data.get("category_normalized"),
            "material_raw": raw_data.get("material_raw"),
            "color": raw_data.get("color"),
            "line": raw_data.get("line"),
            "description": raw_data.get("description"),
            "image_url": raw_data.get("image_url"),
            "additional_images": raw_data.get("additional_images", []),
            "url": raw_data.get("url"),
            "reference": raw_data.get("reference"),
            "captured_at": raw_data.get("captured_at"),
            "sucesso": raw_data.get("sucesso", False),
            "erro": raw_data.get("erro")
        }
        return bq_data
