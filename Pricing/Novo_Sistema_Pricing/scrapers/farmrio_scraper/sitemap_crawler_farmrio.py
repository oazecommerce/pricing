import argparse
import gzip
import re
import sys
from typing import List, Set
from urllib.parse import urlparse
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from xml.etree import ElementTree as ET

DEFAULT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
    "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1",
}

def build_session():
    s = requests.Session()
    retries = Retry(
        total=5,
        connect=3,
        read=3,
        backoff_factor=0.5,
        status_forcelist=[403, 429, 500, 502, 503, 504],
        allowed_methods=["GET", "HEAD"],
        raise_on_status=False,
    )
    s.mount("https://", HTTPAdapter(max_retries=retries))
    s.mount("http://", HTTPAdapter(max_retries=retries))
    s.headers.update(DEFAULT_HEADERS)
    return s

def fetch_xml(session: requests.Session, url: str, timeout: int = 30) -> bytes:
    r = session.get(url, timeout=timeout)
    if r.status_code != 200:
        raise RuntimeError(f"GET {url} -> {r.status_code}")
    content = r.content
    # tenta descomprimir se vier gz
    if r.headers.get("Content-Encoding", "").lower() == "gzip" or url.endswith(".gz"):
        try:
            content = gzip.decompress(content)
        except Exception:
            pass
    return content

def parse_xml_for_locs(xml_bytes: bytes) -> List[str]:
    root = ET.fromstring(xml_bytes)
    ns = ""
    if root.tag.startswith("{"):
        ns = root.tag.split("}")[0] + "}"
    locs = []
    # tenta urlset
    for u in root.findall(f".//{ns}url"):
        loc = u.find(f"{ns}loc")
        if loc is not None and loc.text:
            locs.append(loc.text.strip())
    return locs

def parse_xml_for_sitemaps(xml_bytes: bytes) -> List[str]:
    root = ET.fromstring(xml_bytes)
    ns = ""
    if root.tag.startswith("{"):
        ns = root.tag.split("}")[0] + "}"
    locs = []
    # sitemapindex
    for sm in root.findall(f".//{ns}sitemap"):
        loc = sm.find(f"{ns}loc")
        if loc is not None and loc.text:
            locs.append(loc.text.strip())
    return locs

def discover_product_sitemaps(session: requests.Session, base: str, verbose: bool) -> List[str]:
    """
    1) tenta sitemap index em /sitemap.xml (e variações)
    2) filtra URLs que parecem ser 'product-*.xml'
    """
    base = base.rstrip("/")
    candidates = [
        f"{base}/sitemap.xml",
        f"{base}/sitemap_index.xml",
        f"{base}/sitemap-index.xml",
        f"{base}/sitemap/sitemap.xml",
        f"{base}/sitemap/sitemap-index.xml",
    ]
    product_maps = []
    for sm in candidates:
        try:
            xml = fetch_xml(session, sm)
            maps = parse_xml_for_sitemaps(xml)
            if verbose:
                print(f"[index] {sm}: {len(maps)} entradas")
            for m in maps:
                # Ajustado para Farm Rio: /sitemap/product-N.xml
                if re.search(r"/sitemap/product-\d+\.xml(\.gz)?$", m):
                    product_maps.append(m)
        except Exception as e:
            if verbose:
                print(f"[index] falha {sm}: {e}")
            continue
    # uniq preservando ordem
    seen = set()
    out = []
    for m in product_maps:
        if m not in seen:
            out.append(m)
            seen.add(m)
    
    # Hardcoded known sitemaps for Farm Rio (product-0 até product-4)
    known_sitemaps = [
        f"{base}/sitemap/product-0.xml",
        f"{base}/sitemap/product-1.xml",
        f"{base}/sitemap/product-2.xml",
        f"{base}/sitemap/product-3.xml",
        f"{base}/sitemap/product-4.xml",
    ]
    for km in known_sitemaps:
        if km not in out:
            out.append(km)

    return out

def fallback_guess_sitemaps(session: requests.Session, base: str, start: int, max_consecutive_fail: int, verbose: bool) -> List[str]:
    """
    Tenta /sitemap/product-0.xml, product-1.xml, ... até acumular N falhas seguidas.
    """
    base = base.rstrip("/")
    found = []
    fails = 0
    i = start
    while fails < max_consecutive_fail:
        url = f"{base}/sitemap/product-{i}.xml"
        try:
            _ = fetch_xml(session, url)
            found.append(url)
            if verbose:
                print(f"[fallback] OK -> {url}")
            fails = 0
        except Exception as e:
            if verbose:
                print(f"[fallback] FAIL -> {url} ({e})")
            fails += 1
        i += 1
    return found

def same_host(url: str, host: str) -> bool:
    try:
        return urlparse(url).netloc.lower() == host.lower()
    except Exception:
        return False

def main():
    ap = argparse.ArgumentParser(description="Extrair todas as URLs de produto de todos os sitemaps 'product-*.xml' da Farm Rio e consolidar em um arquivo.")
    ap.add_argument("--base", default="https://www.farmrio.com.br", help="Base URL (default: https://www.farmrio.com.br)")
    ap.add_argument("--saida", default="farmrio_produtos", help="Prefixo do arquivo de saída (gera .txt e .csv)")
    ap.add_argument("--verbose", action="store_true", help="Logs detalhados")
    ap.add_argument("--fallback-start", type=int, default=0, help="Índice inicial para fallback (default: 0)")
    ap.add_argument("--fallback-fails", type=int, default=3, help="Parar fallback após N falhas consecutivas (default: 3)")
    args = ap.parse_args()

    base = args.base.rstrip("/")
    host = urlparse(base).netloc
    session = build_session()

    # 1) Descobrir sitemaps de produto via sitemap index
    if args.verbose:
        print("[1/4] Descobrindo sitemaps de produto via sitemap index…")
    product_sitemaps = discover_product_sitemaps(session, base, args.verbose)

    # 2) Fallback por iteração (product-0.xml, product-1.xml, …)
    if not product_sitemaps:
        if args.verbose:
            print("[2/4] Nenhum sitemap de produto no index. Iniciando fallback…")
        product_sitemaps = fallback_guess_sitemaps(
            session, base, start=args.fallback_start, max_consecutive_fail=args.fallback_fails, verbose=args.verbose
        )

    # uniq preservando ordem
    seen = set()
    product_sitemaps = [u for u in product_sitemaps if not (u in seen or seen.add(u))]
    print(f"[3/4] Sitemaps de produto encontrados: {len(product_sitemaps)}")
    if args.verbose:
        for u in product_sitemaps:
            print("  -", u)

    # 3) Extrair todas as URLs <loc> de cada sitemap
    all_urls: Set[str] = set()
    total_sitemaps_ok = 0
    for sm in product_sitemaps:
        try:
            xml = fetch_xml(session, sm)
            locs = parse_xml_for_locs(xml)
            # filtra só mesmo host e terminações /p (padrão Farm Rio)
            for loc in locs:
                if same_host(loc, host) and loc.rstrip("/").endswith("/p"):
                    # Remove query string e trailing slash
                    clean_url = loc.split("?")[0].rstrip("/")
                    all_urls.add(clean_url)
            total_sitemaps_ok += 1
            if args.verbose:
                print(f"[parse] {sm}: {len(locs)} URLs (acumulado: {len(all_urls)})")
        except Exception as e:
            if args.verbose:
                print(f"[parse] erro lendo {sm}: {e}")

    print(f"[4/4] URLs de produto únicas: {len(all_urls)} (sitemaps OK: {total_sitemaps_ok}/{len(product_sitemaps)})")

    # 4) Salvar em TXT e CSV
    prefix = args.saida.rsplit(".", 1)[0]
    txt_path = f"{prefix}.txt"
    csv_path = f"{prefix}.csv"

    sorted_urls = sorted(all_urls)
    with open(txt_path, "w", encoding="utf-8") as f:
        for u in sorted_urls:
            f.write(u + "\n")

    with open(csv_path, "w", encoding="utf-8") as f:
        f.write("url\n")
        for u in sorted_urls:
            f.write(u + "\n")

    print(f"✅ Salvo: {txt_path} e {csv_path}")
    # Amostra
    print(f"\n📋 Amostra das primeiras 10 URLs:")
    for u in sorted_urls[:10]:
        print("  -", u)
    
    if len(sorted_urls) > 10:
        print(f"\n📋 Amostra das últimas 5 URLs:")
        for u in sorted_urls[-5:]:
            print("  -", u)

if __name__ == "__main__":
    sys.exit(main())
