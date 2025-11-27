#!/usr/bin/env python3
"""
Sistema de Extração de URLs - Shoulder
Extrai URLs de produtos a partir dos sitemaps XML
Remove duplicatas automaticamente
"""

import requests
import xml.etree.ElementTree as ET
from urllib.parse import urljoin, urlparse
import re
from typing import Set, List
import csv

class ShoulderSitemapCrawler:
    """Crawler para extrair URLs de produtos dos sitemaps da Shoulder"""
    
    def __init__(self, base_url: str = 'https://www.shoulder.com.br'):
        self.base_url = base_url
        self.sitemap_url = f'{base_url}/sitemap.xml'
        self.urls_produtos = set()  # Usar set para remover duplicatas automaticamente
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def extrair_urls_sitemap(self, sitemap_url: str) -> List[str]:
        """Extrai URLs de um sitemap XML"""
        print(f"Processando: {sitemap_url}")
        
        try:
            response = self.session.get(sitemap_url, timeout=30)
            response.raise_for_status()
            
            root = ET.fromstring(response.content)
            
            # Namespace do sitemap
            ns = {'ns': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
            
            urls = []
            
            # Buscar por <loc> tags
            for loc in root.findall('.//ns:loc', ns):
                url = loc.text.strip()
                urls.append(url)
            
            # Se não encontrou com namespace, tentar sem
            if not urls:
                for loc in root.findall('.//loc'):
                    url = loc.text.strip()
                    urls.append(url)
            
            return urls
            
        except Exception as e:
            print(f"Erro ao processar {sitemap_url}: {str(e)}")
            return []
    
    def eh_url_produto(self, url: str) -> bool:
        """Verifica se a URL é de um produto"""
        """Verifica se a URL é de um produto"""
        # Regra estrita: Apenas URLs que contêm "/produto" são consideradas produtos
        # Exemplo: https://www.shoulder.com.br/produto/nome-do-produto
        if "/produto" in url:
            return True
            
        return False
    
    def processar_sitemap_principal(self):
        """Processa o sitemap principal e encontra sub-sitemaps"""
        print(f"Iniciando extração de URLs da Shoulder...")
        print(f"Sitemap principal: {self.sitemap_url}\n")
        
        urls_sitemap = self.extrair_urls_sitemap(self.sitemap_url)
        
        if not urls_sitemap:
            print("⚠ Nenhuma URL encontrada no sitemap principal")
            return
        
        print(f"Encontradas {len(urls_sitemap)} URLs no sitemap principal\n")
        
        # Processar cada URL
        for url in urls_sitemap:
            # Se for um sitemap XML, processar recursivamente
            if url.endswith('.xml') or '/sitemap' in url:
                sub_urls = self.extrair_urls_sitemap(url)
                for sub_url in sub_urls:
                    if self.eh_url_produto(sub_url):
                        self.urls_produtos.add(sub_url)
            
            # Se for URL de produto, adicionar diretamente
            elif self.eh_url_produto(url):
                self.urls_produtos.add(url)
        
        print(f"\n✅ Total de URLs únicas de produtos: {len(self.urls_produtos)}")
    
    def salvar_urls(self, arquivo_txt: str, arquivo_csv: str):
        """Salva as URLs em arquivos TXT e CSV"""
        urls_ordenadas = sorted(list(self.urls_produtos))
        
        # Salvar em TXT
        with open(arquivo_txt, 'w', encoding='utf-8') as f:
            for url in urls_ordenadas:
                f.write(f"{url}\n")
        
        print(f"✅ URLs salvas em: {arquivo_txt}")
        
        # Salvar em CSV
        with open(arquivo_csv, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['url'])
            for url in urls_ordenadas:
                writer.writerow([url])
        
        print(f"✅ URLs salvas em: {arquivo_csv}")
    
    def executar(self, saida_txt: str = 'shoulder_produtos.txt', 
                 saida_csv: str = 'shoulder_produtos.csv'):
        """Executa o processo completo de extração"""
        self.processar_sitemap_principal()
        
        if self.urls_produtos:
            self.salvar_urls(saida_txt, saida_csv)
            print(f"\n📊 Resumo:")
            print(f"   Total de URLs: {len(self.urls_produtos)}")
            print(f"   Duplicatas removidas automaticamente")
        else:
            print("\n⚠ Nenhuma URL de produto encontrada")


def main():
    """Função principal"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Extrator de URLs de produtos da Shoulder')
    parser.add_argument('--base', default='https://www.shoulder.com.br', help='URL base do site')
    parser.add_argument('--saida', default='shoulder_produtos', help='Prefixo dos arquivos de saída')
    parser.add_argument('--verbose', action='store_true', help='Exibir logs detalhados')
    
    args = parser.parse_args()
    
    crawler = ShoulderSitemapCrawler(base_url=args.base)
    crawler.executar(
        saida_txt=f'{args.saida}.txt',
        saida_csv=f'{args.saida}.csv'
    )


if __name__ == '__main__':
    main()
