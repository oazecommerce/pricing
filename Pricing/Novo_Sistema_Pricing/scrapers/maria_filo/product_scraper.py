#!/usr/bin/env python3
"""
Sistema de Scraping - Maria Filó (VERSÃO CORRIGIDA)
Extrai informações de produtos do JSON embutido no HTML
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

class MariaFiloScraper:
    """Scraper para produtos da Maria Filó com extração de JSON embutido"""
    
    def __init__(self):
        self.concorrente_id = 'MARIAFILO'
        self.base_url = 'https://www.mariafilo.com.br'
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
        if any(x in texto_analise for x in ['SANDÁLIA', 'SANDALIA', 'TÊNIS', 'TENIS', 'BOTA', 'SAPATILHA', 'MOCASSIM', 'RASTEIRA', 'CHINELO', 'CLOG', 'SAPATO', 'CALCADO', 'CALÇADO', 'SCARPIN', 'MULE', 'WODEN']):
            return 'Acessórios', 'Calçados'
        if any(x in texto_analise for x in ['CINTO', 'FAIXA']):
            return 'Acessórios', 'Cintos'
        if any(x in texto_analise for x in ['LENÇO', 'ECHARPE', 'CACHECOL']):
            return 'Acessórios', 'Lenços'
        if any(x in texto_analise for x in ['ANEL', 'ALIANÇA', 'ALIANCA']):
            return 'Acessórios', 'Anéis'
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
        if any(x in texto_analise for x in ['CALÇA', 'CALCA', 'PANTALONA', 'PANTCOURT', 'JEANS', 'LEGGING']):
            return 'Partes de baixo', 'Calças'
        if any(x in texto_analise for x in ['SAIA', 'PAREO', 'PAREÔ']):
            return 'Partes de baixo', 'Saias'
        if any(x in texto_analise for x in ['SHORT', 'BERMUDA', 'CICLISTA']):
            return 'Partes de baixo', 'Shorts e Bermudas'
            
        # --- PARTES DE CIMA ---
        # Ordem importa: Jaquetas e Casacos pega itens específicos antes de cair em Blusas
        if any(x in texto_analise for x in ['BLAZER', 'CASACO', 'JAQUETA', 'CARDIGÃ', 'CARDIGAN', 'COLETE', 'KIMONO', 'PONCHO', 'PELERINE', 'KAFTAN', 'BOMBER', 'PARKA', 'TRENCH', 'SOBRETUDO', 'SUÉTER', 'SUETER', 'PULLOVER', 'TRICOT']):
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
        return f"MARIAFILO_{produto_id}"
    
    def limpar_preco(self, preco_texto: str) -> Optional[float]:
        """Converte texto de preço para float"""
        if not preco_texto:
            return None
        
        # Remove R$, espaços e converte vírgula para ponto
        preco_limpo = re.sub(r'[R$\s]', '', preco_texto)
        preco_limpo = preco_limpo.replace('.', '').replace(',', '.')
        
        try:
            return float(preco_limpo)
        except ValueError:
            return None
    
    def extrair_json_embutido(self, html: str) -> Dict:
        """
        Extrai dados estruturados do JSON embutido no HTML
        O site usa Next.js e armazena dados do produto em JSON dentro do HTML
        """
        dados_json = {}
        
        # Extrair Composição (com escapes opcionais)
        pattern = r'Composição\\?":\[\\?"([^"\\]+?)\\?"\]'
        match = re.search(pattern, html)
        if match:
            dados_json['composicao'] = match.group(1)
        
        # Extrair productName
        pattern = r'"productName":"([^"]+)"'
        match = re.search(pattern, html)
        if match:
            dados_json['nome'] = match.group(1)
        
        # Extrair productReference
        pattern = r'"productReference":"([^"]+)"'
        match = re.search(pattern, html)
        if match:
            dados_json['referencia'] = match.group(1)
        
        # Extrair categories (primeira categoria é a mais específica)
        pattern = r'"categories":\[([^\]]+)\]'
        match = re.search(pattern, html)
        if match:
            categories_str = match.group(1)
            categories = re.findall(r'"([^"]+)"', categories_str)
            if categories:
                # A primeira categoria é a mais específica: /Loja/Roupas/Jaqueta e Casaco/
                primeira_cat = categories[0]
                partes = [p for p in primeira_cat.split('/') if p]
                dados_json['categorias'] = partes
                if len(partes) >= 2:
                    dados_json['grupo'] = partes[1]
                if len(partes) >= 3:
                    dados_json['subgrupo'] = partes[2]
        
        # Extrair Grupo (do campo específico)
        pattern = r'Grupo\\?":\[\\?"([^"\\]+?)\\?"\]'
        match = re.search(pattern, html)
        if match:
            dados_json['grupo_especifico'] = match.group(1)
        
        # Extrair Cor
        pattern = r'Cor\\?":\[\\?"([^"\\]+?)\\?"\]'
        match = re.search(pattern, html)
        if match:
            dados_json['cor'] = match.group(1)
        
        # Extrair Linha
        pattern = r'Linha\\?":\[\\?"([^"\\]+?)\\?"\]'
        match = re.search(pattern, html)
        if match:
            dados_json['linha'] = match.group(1)
        
        return dados_json
    
    def extrair_nome_produto(self, soup: BeautifulSoup) -> str:
        """
        Extrai nome do produto usando seletor CSS específico
        Seletor: #pdpmaininfo > div.PDP_pdp-main__info-main-content__tsyVq > div.PDP_pdp-main__info-subsection__ygEoI.PDP_subsection-product-info__x7kgn > div.PDP_header__d0XTl > div > div > div > h1
        """
        # Tentar seletor específico primeiro
        h1 = soup.select_one('#pdpmaininfo div.PDP_pdp-main__info-main-content__tsyVq div.PDP_subsection-product-info__x7kgn div.PDP_header__d0XTl h1')
        if h1:
            return h1.get_text(strip=True)
        
        # Fallback: qualquer h1 na página
        h1 = soup.find('h1')
        return h1.get_text(strip=True) if h1 else ''
    
    def extrair_precos(self, soup: BeautifulSoup) -> tuple:
        """
        Extrai preços usando seletores CSS específicos
        Preço original: #pdpmaininfo > div.PDP_pdp-main__info-main-content__tsyVq > div.PDP_pdp-main__info-subsection__ygEoI.PDP_subsection-product-info__x7kgn > div.styles-module_productIn__NFEln > div > div > span.styles-module_originalPrice__aaM84
        Preço desconto: #pdpmaininfo > div.PDP_pdp-main__info-main-content__tsyVq > div.PDP_pdp-main__info-subsection__ygEoI.PDP_subsection-product-info__x7kgn > div.styles-module_productIn__NFEln > div > div > span.styles-module_discountPrice__FYMz-
        """
        preco_original = None
        preco_desconto = None
        
        # Tentar seletores específicos
        preco_original_elem = soup.select_one('#pdpmaininfo span.styles-module_originalPrice__aaM84')
        if preco_original_elem:
            preco_original = self.limpar_preco(preco_original_elem.get_text(strip=True))
        
        preco_desconto_elem = soup.select_one('#pdpmaininfo span.styles-module_discountPrice__FYMz-')
        if preco_desconto_elem:
            preco_desconto = self.limpar_preco(preco_desconto_elem.get_text(strip=True))
        
        # Se não encontrou preço de desconto, buscar por classes alternativas
        if not preco_desconto:
            # Buscar qualquer span com preço dentro da área de produto
            produto_info = soup.select_one('#pdpmaininfo div.styles-module_productIn__NFEln')
            if produto_info:
                # Buscar todos os spans com texto de preço
                spans_preco = produto_info.find_all('span', string=re.compile(r'R\$\s*[\d.,]+'))
                precos_encontrados = []
                for span in spans_preco:
                    preco_texto = span.get_text(strip=True)
                    preco_valor = self.limpar_preco(preco_texto)
                    if preco_valor and preco_valor > 50:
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
        
        # Se encontrou apenas preço original, usar como ambos
        if preco_original and not preco_desconto:
            preco_desconto = preco_original
        elif preco_desconto and not preco_original:
            preco_original = preco_desconto
        
        return preco_original, preco_desconto
    
    def extrair_breadcrumb(self, soup: BeautifulSoup) -> tuple:
        """
        Extrai breadcrumb (grupo e subgrupo) usando seletores CSS específicos
        Breadcrumb: body > main > div.PDP_pdp__7TPd9 > div.styles-module_bread-crumb-wrapper__AJoEP.PDP_breadcrumb__p0L6z.PDP_breadcrumbs-desktop__91ktO > ul
        Grupo: body > main > div.PDP_pdp__7TPd9 > div.styles-module_bread-crumb-wrapper__AJoEP.PDP_breadcrumb__p0L6z.PDP_breadcrumbs-desktop__91ktO > ul > li:nth-child(2)
        Subgrupo: body > main > div.PDP_pdp__7TPd9 > div.styles-module_bread-crumb-wrapper__AJoEP.PDP_breadcrumb__p0L6z.PDP_breadcrumbs-desktop__91ktO > ul > li:nth-child(3) > span.styles-module_bread-crumb-item__label__7q9zk > a
        """
        grupo = ''
        subgrupo = ''
        
        # Buscar breadcrumb
        breadcrumb_ul = soup.select_one('div.PDP_breadcrumbs-desktop__91ktO ul')
        
        if breadcrumb_ul:
            # Extrair grupo (2º item)
            grupo_li = breadcrumb_ul.select_one('li:nth-child(2)')
            if grupo_li:
                # Tentar pegar o texto do link ou span
                grupo_link = grupo_li.find('a')
                if grupo_link:
                    grupo = grupo_link.get_text(strip=True)
                else:
                    # Se não tem link, pegar o texto direto
                    grupo = grupo_li.get_text(strip=True)
            
            # Extrair subgrupo (3º item)
            subgrupo_elem = breadcrumb_ul.select_one('li:nth-child(3) span.styles-module_bread-crumb-item__label__7q9zk a')
            if subgrupo_elem:
                subgrupo = subgrupo_elem.get_text(strip=True)
            else:
                # Fallback: pegar o 3º item inteiro
                subgrupo_li = breadcrumb_ul.select_one('li:nth-child(3)')
                if subgrupo_li:
                    subgrupo_link = subgrupo_li.find('a')
                    if subgrupo_link:
                        subgrupo = subgrupo_link.get_text(strip=True)
                    else:
                        subgrupo = subgrupo_li.get_text(strip=True)
        
        return grupo, subgrupo
    
    def extrair_imagens(self, soup: BeautifulSoup) -> List[str]:
        """
        Extrai todas as imagens do produto
        Seletor do carrossel: body > main > div.PDP_pdp__7TPd9 > div.PDP_pdp-main__cejdw > div.PDP_pdp-main__gallery-wrapper__6bNVV > div.Carousel-module_carousel-root__s0eXF.PDP_gallery-carousel-modifier__2pL0h > div.Carousel-module_carousel-scroller__-O8VL
        Imagem: #carousel-item-0 > img (e variações)
        """
        imagens = []
        
        # Buscar no carrossel específico
        carousel = soup.select_one('div.PDP_pdp-main__gallery-wrapper__6bNVV div.Carousel-module_carousel-scroller__-O8VL')
        
        if carousel:
            # Buscar todas as imagens dentro do carrossel
            imgs = carousel.find_all('img')
            for img in imgs:
                img_url = self._extrair_url_imagem(img)
                if img_url and img_url not in imagens:
                    imagens.append(img_url)
        
        # Fallback: buscar imagens do produto em qualquer lugar
        if not imagens:
            # Tentar extrair do JSON-LD (mais confiável)
            for script in soup.find_all('script', type='application/ld+json'):
                try:
                    json_data = json.loads(script.string)
                    if 'image' in json_data:
                        if isinstance(json_data['image'], list):
                            for img_url in json_data['image']:
                                if 'mariafilo.vteximg.com.br/arquivos/ids/' in img_url:
                                    if img_url not in imagens:
                                        imagens.append(img_url)
                        elif isinstance(json_data['image'], str) and 'mariafilo.vteximg.com.br/arquivos/ids/' in json_data['image']:
                            if json_data['image'] not in imagens:
                                imagens.append(json_data['image'])
                except:
                    pass
        
        # Fallback: buscar todas as imagens do produto
        if not imagens:
            for img in soup.find_all('img'):
                img_url = self._extrair_url_imagem(img)
                if img_url and img_url not in imagens:
                    imagens.append(img_url)
        
        return imagens
    
    def _extrair_url_imagem(self, img) -> Optional[str]:
        """Extrai URL de uma tag img"""
        img_url = None
        
        # Tentar extrair de srcset primeiro (melhor qualidade)
        srcset = img.get('srcset', '')
        if srcset and 'mariafilo.vteximg.com.br/arquivos/ids/' in srcset:
            # Extrair URL do srcset (pegar a versão 2x se disponível)
            srcset_parts = srcset.split(',')
            for part in reversed(srcset_parts):  # Começar pelo final (maior resolução)
                if '?url=' in part:
                    url_match = re.search(r'\?url=([^&]+)', part)
                    if url_match:
                        from urllib.parse import unquote
                        img_url = unquote(url_match.group(1))
                        # Limpar parâmetros
                        img_url = re.sub(r'\?v=\d+$', '', img_url)
                        break
        
        # Se não encontrou no srcset, tentar src
        if not img_url:
            src = img.get('src', '') or img.get('data-src', '')
            if src and ('mariafilo.vteximg.com.br/arquivos/ids/' in src or 'mariafilo.vtexassets.com/arquivos/ids/' in src):
                if '?url=' in src:
                    url_match = re.search(r'\?url=([^&]+)', src)
                    if url_match:
                        from urllib.parse import unquote
                        img_url = unquote(url_match.group(1))
                        img_url = re.sub(r'\?v=\d+$', '', img_url)
                elif src.startswith('http'):
                    img_url = re.sub(r'\?v=\d+$', '', src)
        
        return img_url
    
    def extrair_dados_produto(self, url: str) -> Dict:
        """
        Extrai todos os dados de um produto usando JSON embutido e seletores CSS
        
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
            html_text = response.text
            
            # Extrair dados básicos
            dados = {
                'produto_id': self.extrair_produto_id(url),
                'concorrente_id': self.concorrente_id,
                'data_coleta': datetime.now().isoformat(),
                'url_produto': url,
            }
            
            # EXTRAIR DADOS DO JSON EMBUTIDO (mais confiável)
            dados_json = self.extrair_json_embutido(html_text)
            
            # NOME DO PRODUTO - priorizar JSON, fallback para seletor CSS
            dados['nome_produto'] = dados_json.get('nome') or self.extrair_nome_produto(soup)
            
            # PREÇOS - usando seletores CSS específicos
            preco_original, preco_desconto = self.extrair_precos(soup)
            dados['preco_de'] = preco_original
            dados['preco_por'] = preco_desconto
            
            # BREADCRUMB (CATEGORIA) - priorizar JSON, fallback para seletor CSS
            grupo_raw = ""
            subgrupo_raw = ""
            
            if dados_json.get('grupo') and dados_json.get('subgrupo'):
                grupo_raw = dados_json['grupo']
                subgrupo_raw = dados_json['subgrupo']
            else:
                grupo_raw, subgrupo_raw = self.extrair_breadcrumb(soup)
            
            # NORMALIZAÇÃO DE CATEGORIA
            # Usa o nome do produto e as categorias encontradas para padronizar
            grupo_norm, subgrupo_norm = self.normalizar_categoria(dados['nome_produto'], subgrupo_raw or grupo_raw)
            
            dados['grupo'] = grupo_norm
            dados['subgrupo'] = subgrupo_norm
            dados['categoria_original'] = f"{grupo_raw} > {subgrupo_raw}"
            
            # COMPOSIÇÃO - do JSON embutido
            dados['composicao'] = dados_json.get('composicao', '')
            
            # CAMPOS ADICIONAIS DO JSON
            dados['cor'] = dados_json.get('cor', '')
            dados['linha'] = dados_json.get('linha', '')
            dados['grupo_especifico'] = dados_json.get('grupo_especifico', '')
            
            # IMAGENS - usando seletor específico do carrossel
            imagens = self.extrair_imagens(soup)
            dados['foto_url'] = imagens[0] if imagens else ''
            dados['fotos_adicionais'] = imagens[1:] if len(imagens) > 1 else []
            
            # Referência do produto - priorizar JSON
            dados['referencia'] = dados_json.get('referencia', '')
            if not dados['referencia']:
                ref_elem = soup.find(string=re.compile(r'Ref:'))
                if ref_elem:
                    ref_match = re.search(r'Ref:\s*([^\s]+)', ref_elem)
                    dados['referencia'] = ref_match.group(1) if ref_match else ''
            
            # Descrição
            dados['descricao_completa'] = dados['nome_produto']
            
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
                'composicao': dados.get('composicao')
            }
            
            campos_faltantes = [campo for campo, valor in campos_criticos.items() if not valor]
            
            if campos_faltantes:
                print(f"⚠ AVISO: Campos faltantes: {', '.join(campos_faltantes)}")
            else:
                print(f"✓ Produto completo: {dados['nome_produto']} | {dados['grupo']} > {dados['subgrupo']} | R$ {dados['preco_por']} | {dados['composicao'][:30]}...")
            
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
        
        print(f"\n{'='*60}")
        print(f"Iniciando scraping de {total} produtos da Maria Filó")
        print(f"{'='*60}\n")
        
        for i, url in enumerate(urls, 1):
            print(f"[{i}/{total}] ", end='')
            
            produto = self.extrair_dados_produto(url)
            produtos.append(produto)
            
            # Delay entre requisições para não sobrecarregar o servidor
            if i < total:
                time.sleep(delay)
        
        # Estatísticas
        sucesso = sum(1 for p in produtos if p.get('sucesso', False))
        falhas = total - sucesso
        
        # Estatísticas de campos vazios
        if sucesso > 0:
            produtos_sucesso = [p for p in produtos if p.get('sucesso', False)]
            campos_vazios = {
                'nome_produto': sum(1 for p in produtos_sucesso if not p.get('nome_produto')),
                'preco_por': sum(1 for p in produtos_sucesso if not p.get('preco_por')),
                'grupo': sum(1 for p in produtos_sucesso if not p.get('grupo')),
                'subgrupo': sum(1 for p in produtos_sucesso if not p.get('subgrupo')),
                'composicao': sum(1 for p in produtos_sucesso if not p.get('composicao')),
            }
            
            print(f"\n{'='*60}")
            print(f"Scraping concluído!")
            print(f"Total: {total} | Sucesso: {sucesso} | Falhas: {falhas}")
            print(f"\nCampos vazios (produtos com sucesso):")
            for campo, count in campos_vazios.items():
                percentual = (count * 100 // sucesso) if sucesso > 0 else 0
                status = "✓" if count == 0 else "⚠"
                print(f"  {status} {campo}: {count}/{sucesso} ({percentual}%)")
            print(f"{'='*60}\n")
        else:
            print(f"\n{'='*60}")
            print(f"Scraping concluído!")
            print(f"Total: {total} | Sucesso: {sucesso} | Falhas: {falhas}")
            print(f"{'='*60}\n")
        
        return produtos
    
    def salvar_json(self, produtos: List[Dict], arquivo: str = 'produtos_mariafilo.json'):
        """Salva produtos em arquivo JSON"""
        with open(arquivo, 'w', encoding='utf-8') as f:
            json.dump(produtos, f, ensure_ascii=False, indent=2)
        print(f"Dados salvos em: {arquivo}")
    
    def salvar_jsonl(self, produtos: List[Dict], arquivo: str = 'produtos_mariafilo.jsonl'):
        """Salva produtos em arquivo JSONL (uma linha por produto)"""
        with open(arquivo, 'w', encoding='utf-8') as f:
            for produto in produtos:
                f.write(json.dumps(produto, ensure_ascii=False) + '\n')
        print(f"Dados salvos em: {arquivo}")
    
    def salvar_csv(self, produtos: List[Dict], arquivo: str = 'produtos_mariafilo.csv'):
        """Salva produtos em arquivo CSV"""
        import csv
        
        if not produtos:
            print("Nenhum produto para salvar")
            return
        
        # Campos para o CSV
        campos = [
            'produto_id', 'concorrente_id', 'data_coleta', 'url_produto',
            'nome_produto', 'descricao_completa', 'composicao', 'referencia',
            'preco_de', 'preco_por', 'grupo', 'subgrupo', 'cor', 'linha',
            'foto_url', 'ativo'
        ]
        
        with open(arquivo, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=campos, extrasaction='ignore')
            writer.writeheader()
            
            for produto in produtos:
                if produto.get('sucesso', False):
                    writer.writerow(produto)
        
        print(f"CSV salvo em: {arquivo}")


def main():
    """Função principal para teste"""
    
    # Exemplo de uso
    scraper = MariaFiloScraper()
    
    # URLs de teste
    urls_teste = [
        'https://www.mariafilo.com.br/av-jaqueta-sarja-bolsos-e-pala-cru-15-25699-0061/p',
        'https://www.mariafilo.com.br/bata-detalhe-botao-denin-15-25479-09236/p',
        'https://www.mariafilo.com.br/bata-estampa-blues-est-blues---15-23927-51854/p',
    ]
    
    # Processar produtos
    produtos = scraper.processar_lista_urls(urls_teste, delay=1.0)
    
    # Salvar resultados
    scraper.salvar_json(produtos, 'produtos_mariafilo_fixed.json')
    scraper.salvar_jsonl(produtos, 'produtos_mariafilo_fixed.jsonl')
    scraper.salvar_csv(produtos, 'produtos_mariafilo_fixed.csv')
    
    # Exibir produtos extraídos
    print("\n" + "="*80)
    print("RESUMO DOS PRODUTOS EXTRAÍDOS")
    print("="*80)
    for produto in produtos:
        if produto.get('sucesso'):
            print(f"\n📦 {produto.get('nome_produto')}")
            print(f"   Categoria: {produto.get('grupo')} > {produto.get('subgrupo')}")
            print(f"   Preço: R$ {produto.get('preco_de')} → R$ {produto.get('preco_por')}")
            print(f"   Composição: {produto.get('composicao')}")
            print(f"   Cor: {produto.get('cor')}")
            print(f"   Linha: {produto.get('linha')}")
            print(f"   Imagens: {len(produto.get('fotos_adicionais', [])) + (1 if produto.get('foto_url') else 0)}")
            print(f"   Ref: {produto.get('referencia')}")


if __name__ == '__main__':
    main()


# Função wrapper para compatibilidade com o runner.py e Schema do BigQuery
def scrape(url: str):
    scraper = MariaFiloScraper()
    raw_data = scraper.extrair_dados_produto(url)
    
    # Mapeamento de chaves (Português -> Schema BigQuery em Inglês)
    bq_data = {
        "product_id": raw_data.get("produto_id"),
        "sku": raw_data.get("produto_id"),
        "competitor_id": raw_data.get("concorrente_id"),
        "name": raw_data.get("nome_produto"),
        "price_original": raw_data.get("preco_de"),
        "price_final": raw_data.get("preco_por"),
        "category_group": raw_data.get("grupo"),
        "category_raw": raw_data.get("categoria_original"),
        "category_normalized": raw_data.get("subgrupo"),
        "material_raw": raw_data.get("composicao"),
        "color": raw_data.get("cor"),
        "line": raw_data.get("linha"),
        "description": raw_data.get("descricao_completa"),
        "image_url": raw_data.get("foto_url"),
        "additional_images": raw_data.get("fotos_adicionais", []),
        "url": raw_data.get("url_produto"),
        "reference": raw_data.get("referencia"),
        "captured_at": raw_data.get("data_coleta"),
        "sucesso": raw_data.get("sucesso", False),
        "erro": raw_data.get("erro")
    }
    return bq_data
