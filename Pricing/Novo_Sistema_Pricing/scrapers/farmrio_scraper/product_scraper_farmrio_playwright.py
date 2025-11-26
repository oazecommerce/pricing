#!/usr/bin/env python3
"""
Sistema de Scraping - Farm Rio (com Playwright)
Extrai informações de produtos usando Playwright para conteúdo dinâmico
Playwright é mais rápido e eficiente que Selenium
"""

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
from bs4 import BeautifulSoup
import json
import re
from datetime import datetime
from typing import Dict, List, Optional
import time
from urllib.parse import urlparse

class FarmRioPlaywrightScraper:
    """Scraper para produtos da Farm Rio usando Playwright"""
    
    def __init__(self, headless: bool = True):
        self.concorrente_id = 'FARMRIO'
        self.base_url = 'https://www.farmrio.com.br'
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
    
    def normalizar_categoria(self, nome_produto: str, categoria_raw: str) -> tuple:
        """Padroniza a categoria do produto"""
        nome = (nome_produto or "").upper()
        cat = (categoria_raw or "").upper()
        texto_analise = f"{cat} {nome}"
        
        # ACESSÓRIOS
        if any(x in texto_analise for x in ['BOLSA', 'CLUTCH', 'MOCHILA', 'CARTEIRA', 'NÉCESSAIRE', 'NECESSAIRE']):
            return 'Acessórios', 'Bolsas'
        if any(x in texto_analise for x in ['SANDÁLIA', 'SANDALIA', 'TÊNIS', 'TENIS', 'BOTA', 'SAPATILHA', 'CHINELO', 'RASTEIRA']):
            return 'Acessórios', 'Calçados'
        if any(x in texto_analise for x in ['COLAR', 'GARGANTILHA', 'CORRENTE', 'BRINCO', 'ARGOLA', 'PULSEIRA']):
            return 'Acessórios', 'Joias'
        if any(x in texto_analise for x in ['CINTO', 'FAIXA']):
            return 'Acessórios', 'Cintos'
        if any(x in texto_analise for x in ['LENÇO', 'ECHARPE', 'CACHECOL', 'VISEIRA', 'CHAPÉU', 'CHAPEU']):
            return 'Acessórios', 'Lenços e Chapéus'
            
        # PEÇAS ÚNICAS
        if any(x in texto_analise for x in ['VESTIDO']):
            return 'Peças únicas', 'Vestidos'
        if any(x in texto_analise for x in ['MACACÃO', 'MACACAO', 'MACAQUINHO']):
            return 'Peças únicas', 'Macacões'
            
        # PARTES DE BAIXO
        if any(x in texto_analise for x in ['CALÇA', 'CALCA', 'JEANS', 'PANTALONA']):
            return 'Partes de baixo', 'Calças'
        if any(x in texto_analise for x in ['SAIA']):
            return 'Partes de baixo', 'Saias'
        if any(x in texto_analise for x in ['SHORT', 'BERMUDA']):
            return 'Partes de baixo', 'Shorts e Bermudas'
            
        # PARTES DE CIMA
        if any(x in texto_analise for x in ['JAQUETA', 'CASACO', 'BLAZER', 'COLETE', 'KIMONO', 'CARDIGAN', 'SUÉTER', 'SUETER']):
            return 'Partes de cima', 'Jaquetas e Casacos'
        if any(x in texto_analise for x in ['CAMISA']):
            return 'Partes de cima', 'Camisas'
        if any(x in texto_analise for x in ['BLUSA', 'TOP', 'BODY', 'CROPPED', 'REGATA']):
            return 'Partes de cima', 'Blusas'
            
        # PRAIA
        if any(x in texto_analise for x in ['BIQUINI', 'BIKINI', 'MAIÔ', 'MAIO', 'SUNGA']):
            return 'Praia', 'Moda Praia'
            
        # Fallback
        if cat and len(cat) < 30:
            return 'Outros', cat.title()
            
        return 'Outros', 'Outros'
    
    def extrair_produto_id(self, url: str) -> str:
        """Extrai ID único do produto da URL"""
        path = urlparse(url).path
        produto_id = path.strip('/').replace('/p', '')
        return f"FARMRIO_{produto_id}"
    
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
            time.sleep(1)
            
            # Obter HTML renderizado
            html = self.page.content()
            soup = BeautifulSoup(html, 'html.parser')
            
            # Extrair dados básicos
            dados = {
                'produto_id': self.extrair_produto_id(url),
                'concorrente_id': self.concorrente_id,
                'data_coleta': datetime.now().isoformat(),
                'url_produto': url,
            }
            
            # NOME DO PRODUTO
            h1 = soup.find('h1')
            dados['nome_produto'] = h1.get_text(strip=True) if h1 else ''
            
            # PREÇOS
            preco_original = None
            preco_desconto = None
            
            # Buscar preço original (com line-through)
            preco_original_elem = soup.find('span', id='list-price')
            if preco_original_elem:
                preco_original = self.limpar_preco(preco_original_elem.get_text(strip=True))
            
            # Buscar preço com desconto
            preco_desconto_elem = soup.find('span', id='price')
            if preco_desconto_elem:
                preco_desconto = self.limpar_preco(preco_desconto_elem.get_text(strip=True))
            
            # Fallback para preços
            if not preco_desconto:
                spans_preco = soup.find_all('span', string=re.compile(r'R\$\s*[\d.,]+'))
                precos = []
                for span in spans_preco:
                    preco_valor = self.limpar_preco(span.get_text(strip=True))
                    if preco_valor and preco_valor > 10:
                        precos.append(preco_valor)
                
                precos = sorted(list(set(precos)), reverse=True)
                if len(precos) >= 2:
                    preco_original = precos[0]
                    preco_desconto = precos[1]
                elif len(precos) == 1:
                    preco_desconto = precos[0]
                    preco_original = precos[0]
            
            if preco_desconto and not preco_original:
                preco_original = preco_desconto
            elif preco_original and not preco_desconto:
                preco_desconto = preco_original
            
            dados['preco_de'] = preco_original
            dados['preco_por'] = preco_desconto
            
            # BREADCRUMB
            grupo_raw = ''
            subgrupo_raw = ''
            
            breadcrumb_links = soup.find_all('a', href=True)
            categorias = []
            for link in breadcrumb_links:
                texto = link.get_text(strip=True).lower()
                href = link.get('href', '')
                if '/produtos/' in href and texto not in ['home', '']:
                    categorias.append(link.get_text(strip=True))
            
            categorias = list(dict.fromkeys(categorias))
            
            if len(categorias) >= 2:
                grupo_raw = categorias[0]
                subgrupo_raw = categorias[1]
            elif len(categorias) == 1:
                grupo_raw = categorias[0]
                subgrupo_raw = categorias[0]
            
            # NORMALIZAÇÃO
            grupo_norm, subgrupo_norm = self.normalizar_categoria(dados['nome_produto'], subgrupo_raw or grupo_raw)
            
            dados['grupo'] = grupo_norm
            dados['subgrupo'] = subgrupo_norm
            dados['categoria_original'] = f"{grupo_raw} > {subgrupo_raw}"
            
            # DESCRIÇÃO
            desc_p = soup.find('p', class_=re.compile(r'text-sm.*text-black.*font-light'))
            dados['descricao_completa'] = desc_p.get_text(separator=' ', strip=True) if desc_p else ''
            dados['descricao_completa'] = re.sub(r'\s+', ' ', dados['descricao_completa'])
            
            # COMPOSIÇÃO
            comp_text = ''
            for elem in soup.find_all(string=re.compile(r'Composição', re.IGNORECASE)):
                parent = elem.find_parent()
                if parent:
                    next_div = parent.find_next('div')
                    if next_div:
                        texto = next_div.get_text(strip=True)
                        if texto and len(texto) > 5 and 'composição' not in texto.lower():
                            comp_text = texto
                            break
            
            dados['composicao'] = comp_text
            
            # REFERÊNCIA
            ref_text = soup.find(string=re.compile(r'ref\s+\d', re.IGNORECASE))
            if ref_text:
                ref_match = re.search(r'ref\s+([^\s]+)', ref_text, re.IGNORECASE)
                dados['referencia'] = ref_match.group(1) if ref_match else ''
            else:
                dados['referencia'] = ''
            
            # IMAGENS
            imagens = []
            for img in soup.find_all('img'):
                src = img.get('src', '') or img.get('data-src', '')
                if src and 'lojafarm.vteximg.com.br' in src:
                    src = re.sub(r'\?v=\d+$', '', src)
                    if src not in imagens and not any(x in src for x in ['icon', 'logo', 'svg']):
                        imagens.append(src)
                
                srcset = img.get('srcset', '')
                if srcset and 'lojafarm.vteximg.com.br' in srcset:
                    urls = re.findall(r'https?://[^\s]+', srcset)
                    for url_img in urls:
                        url_img = url_img.split()[0]
                        url_img = re.sub(r'\?v=\d+$', '', url_img)
                        if url_img not in imagens and not any(x in url_img for x in ['icon', 'logo', 'svg']):
                            imagens.append(url_img)
            
            dados['foto_url'] = imagens[0] if imagens else ''
            dados['fotos_adicionais'] = imagens[1:] if len(imagens) > 1 else []
            
            # CAMPOS ADICIONAIS
            dados['cor'] = ''
            dados['linha'] = ''
            dados['ativo'] = True
            dados['sucesso'] = True
            dados['erro'] = None
            
            # VALIDAÇÃO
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
                if 'fotos_adicionais' in produto and isinstance(produto['fotos_adicionais'], list):
                    produto['fotos_adicionais_str'] = '|'.join(produto['fotos_adicionais'])
                writer.writerow(produto)
        
        print(f"✅ Dados salvos em: {arquivo}")


def main():
    """Função principal"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Scraper de produtos da Farm Rio (Playwright)')
    parser.add_argument('--urls-file', required=True, help='Arquivo com lista de URLs')
    parser.add_argument('--output', default='farmrio_produtos_scraped', help='Prefixo dos arquivos de saída')
    parser.add_argument('--delay', type=float, default=1.5, help='Delay entre requisições (segundos)')
    parser.add_argument('--limit', type=int, help='Limitar número de produtos a processar')
    parser.add_argument('--no-headless', action='store_true', help='Executar browser visível')
    
    args = parser.parse_args()
    
    # Ler URLs
    with open(args.urls_file, 'r', encoding='utf-8') as f:
        urls = [line.strip() for line in f if line.strip()]
    
    if args.limit:
        urls = urls[:args.limit]
    
    print(f"📋 Total de URLs a processar: {len(urls)}")
    
    # Criar scraper e processar
    with FarmRioPlaywrightScraper(headless=not args.no_headless) as scraper:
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
