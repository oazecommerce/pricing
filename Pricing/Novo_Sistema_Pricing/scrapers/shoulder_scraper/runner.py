import json
import concurrent.futures
import os
import sys
from tqdm import tqdm
import product_scraper

# Configurações
INPUT_FILE = "shoulder_produtos.txt"
OUTPUT_FILE = "shoulder_data.jsonl"
MAX_WORKERS = 4  # Playwright consome mais recursos, manter baixo

def process_url(url):
    try:
        url = url.strip()
        if not url:
            return None
            
        # Chama a função scrape do módulo product_scraper
        # Cada chamada cria uma nova instância do Playwright/Browser
        result = product_scraper.scrape(url)
        return result
        
    except Exception as e:
        return {"sucesso": False, "erro": str(e), "url": url}

def main():
    # Verifica se o arquivo de entrada existe
    if not os.path.exists(INPUT_FILE):
        print(f"Erro: Arquivo {INPUT_FILE} não encontrado.")
        print("Execute 'python sitemap_crawler.py' primeiro.")
        sys.exit(1)

    # Lê as URLs
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        urls = [line.strip() for line in f if line.strip()]

    # Argumentos de linha de comando para teste
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--limit', type=int, help='Limitar número de produtos')
    args = parser.parse_args()

    if args.limit:
        urls = urls[:args.limit]
        print(f"Limitando a {args.limit} produtos para teste.")

    print(f"Iniciando scraping de {len(urls)} produtos com {MAX_WORKERS} workers...")

    results = []
    errors = []

    # Processamento paralelo com ProcessPoolExecutor (melhor para Playwright)
    # ThreadPoolExecutor pode causar problemas com Playwright sync se não gerenciado corretamente
    # Mas como estamos criando uma instância nova por chamada, ThreadPoolExecutor *pode* funcionar,
    # porém ProcessPoolExecutor garante isolamento total.
    # Vamos tentar ThreadPoolExecutor primeiro pois é mais leve, mas com poucas threads.
    # Se der erro, mudamos para ProcessPoolExecutor.
    # ATENÇÃO: Playwright objects are not thread-safe. 
    # Mas como instanciamos TUDO dentro da função (dentro da thread), deve ser seguro.
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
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
