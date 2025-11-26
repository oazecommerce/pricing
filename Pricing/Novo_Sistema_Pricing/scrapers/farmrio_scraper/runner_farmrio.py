import json
import concurrent.futures
import os
import sys
from tqdm import tqdm
import threading
from product_scraper_farmrio_playwright import FarmRioPlaywrightScraper

# Configurações
INPUT_FILE = "farmrio_produtos.txt"
OUTPUT_FILE = "farmrio_data.jsonl"
MAX_WORKERS = 4  # Playwright é mais leve, podemos tentar 4

# Thread-local storage para reutilizar sessões/browsers
thread_local = threading.local()

def get_scraper():
    if not hasattr(thread_local, "scraper"):
        # Inicializa o scraper com headless=True
        scraper = FarmRioPlaywrightScraper(headless=True)
        scraper.__enter__() # Inicia o browser
        thread_local.scraper = scraper
    return thread_local.scraper

def process_url(url):
    try:
        url = url.strip()
        if not url:
            return None
            
        scraper = get_scraper()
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
    except Exception as e:
        return {"sucesso": False, "erro": str(e), "url": url}

def main():
    # Verifica se o arquivo de entrada existe
    if not os.path.exists(INPUT_FILE):
        print(f"Erro: Arquivo {INPUT_FILE} não encontrado.")
        sys.exit(1)

    # Lê as URLs
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        urls = [line.strip() for line in f if line.strip()]

    print(f"Iniciando scraping de {len(urls)} produtos com {MAX_WORKERS} browsers (Playwright)...")

    results = []
    errors = []

    # Processamento paralelo
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            # Cria a barra de progresso
            futures = {executor.submit(process_url, url): url for url in urls}
            
            with open(OUTPUT_FILE, "w", encoding="utf-8") as f_out:
                for future in tqdm(concurrent.futures.as_completed(futures), total=len(urls)):
                    result = future.result()
                    if result:
                        if not result.get("sucesso"):
                            errors.append(result)
                        else:
                            # Escreve imediatamente no arquivo (JSONL)
                            f_out.write(json.dumps(result, ensure_ascii=False) + "\n")
                            f_out.flush()
    finally:
        pass

    print(f"\nConcluído!")
    print(f"Dados salvos em: {OUTPUT_FILE}")
    print(f"Total processado com sucesso: {len(urls) - len(errors)}")
    print(f"Erros: {len(errors)}")

    if errors:
        with open("scraping_errors.json", "w", encoding="utf-8") as f_err:
            json.dump(errors, f_err, ensure_ascii=False, indent=2)
        print("Erros salvos em scraping_errors.json")

if __name__ == "__main__":
    main()
