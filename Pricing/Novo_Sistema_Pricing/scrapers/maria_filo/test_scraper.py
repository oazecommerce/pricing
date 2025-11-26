import json
import product_scraper

# Teste com 50 produtos
def test_scraper():
    # Ler as primeiras 50 URLs do arquivo
    with open("produtos_todos.txt", "r", encoding="utf-8") as f:
        urls = [line.strip() for line in f if line.strip()][:50]
    
    print(f"Testando scraper com {len(urls)} produtos...\n")
    
    produtos = []
    sucesso = 0
    falhas = 0
    
    for i, url in enumerate(urls, 1):
        print(f"[{i}/{len(urls)}] Processando...")
        try:
            produto = product_scraper.scrape(url)
            produtos.append(produto)
            
            if produto.get('sucesso'):
                sucesso += 1
                print(f"✓ {produto.get('name', 'N/A')} - R$ {produto.get('price_final', 'N/A')}")
            else:
                falhas += 1
                print(f"✗ Erro: {produto.get('erro', 'Desconhecido')}")
        except Exception as e:
            falhas += 1
            print(f"✗ Exceção: {str(e)}")
    
    # Salvar resultados do teste
    with open("teste_50_produtos.jsonl", "w", encoding="utf-8") as f:
        for p in produtos:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    
    print(f"\n{'='*60}")
    print(f"Teste concluído!")
    print(f"Total: {len(urls)} | Sucesso: {sucesso} | Falhas: {falhas}")
    print(f"Taxa de sucesso: {(sucesso/len(urls)*100):.1f}%")
    print(f"Resultados salvos em: teste_50_produtos.jsonl")
    print(f"{'='*60}\n")
    
    # Exibir exemplo do primeiro produto
    if produtos and produtos[0].get('sucesso'):
        print("Exemplo do primeiro produto extraído:")
        print(json.dumps(produtos[0], indent=2, ensure_ascii=False))

if __name__ == "__main__":
    test_scraper()
