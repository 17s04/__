import os
import requests
import re
import multiprocessing
from src.main.controllers import Controller
from src.main.arguments import parse_args

def clear_console():
    os.system('cls' if os.name == 'nt' else 'clear')

def get_content_from_sources():
    """
    Fetches proxies from 20+ public sources, deduplicates, and writes to proxies.txt.
    """
    sources = [
        # ProxyScrape
        'https://api.proxyscrape.com/v2/?request=getproxies&protocol=http&timeout=10000&country=all&ssl=all&anonymity=all',
        'https://api.proxyscrape.com/v3/free-proxy-list/get?request=getproxies&protocol=http&proxy_format=protocolipport&format=text&timeout=20000',
        # TheSpeedX
        'https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt',
        'https://raw.githubusercontent.com/TheSpeedX/SOCKS-List/master/http.txt',
        # ErcinDedeoglu
        'https://raw.githubusercontent.com/ErcinDedeoglu/proxies/main/proxies/http.txt',
        'https://raw.githubusercontent.com/ErcinDedeoglu/proxies/main/proxies/https.txt',
        # sunny9577
        'https://raw.githubusercontent.com/sunny9577/proxy-scraper/master/proxies.txt',
        # monosans
        'https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/http.txt',
        'https://raw.githubusercontent.com/monosans/proxy-list/main/proxies_anonymous/http.txt',
        # clarketm
        'https://raw.githubusercontent.com/clarketm/proxy-list/master/proxy-list-raw.txt',
        # jetkai
        'https://raw.githubusercontent.com/jetkai/proxy-list/main/online-proxies/txt/proxies-http.txt',
        'https://raw.githubusercontent.com/jetkai/proxy-list/main/online-proxies/txt/proxies-https.txt',
        # roosterkid
        'https://raw.githubusercontent.com/roosterkid/openproxylist/main/HTTPS_RAW.txt',
        # mertguvencli
        'https://raw.githubusercontent.com/mertguvencli/http-proxy-list/main/proxy-list/data.txt',
        # ShiftyTR
        'https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/http.txt',
        'https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/https.txt',
        # HyperBeats
        'https://raw.githubusercontent.com/HyperBeats/proxy-list/main/http.txt',
        # hendrikbgr
        'https://raw.githubusercontent.com/hendrikbgr/Free-Proxy-Repo/master/proxy_list.txt',
        # B4RC0D3
        'https://raw.githubusercontent.com/B4RC0D3/TMP/main/HTTP.txt',
        # Anonym0usWork1221
        'https://raw.githubusercontent.com/Anonym0usWork1221/Free-Proxies/main/proxy_files/http_proxies.txt',
        'https://raw.githubusercontent.com/Anonym0usWork1221/Free-Proxies/main/proxy_files/https_proxies.txt',
        # free-proxy-list.net
        'https://free-proxy-list.net/',
        # proxy-list.download
        'https://www.proxy-list.download/api/v1/get?type=http',
        'https://www.proxy-list.download/api/v1/get?type=https',
        # openproxylist
        'https://openproxylist.xyz/http.txt',
        # github.com/zloi-user
        'https://raw.githubusercontent.com/zloi-user/hideip.me/main/http.txt',
    ]

    ip_port_re = re.compile(r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}:\d{2,5}\b')

    # Merge with any proxies already in proxies.txt
    existing = set()
    if os.path.exists('proxies.txt'):
        with open('proxies.txt', 'r') as f:
            for line in f:
                line = line.strip()
                if line:
                    existing.add(line)

    proxies = set(existing)
    success = 0

    for url in sources:
        try:
            response = requests.get(url, timeout=12, headers={'User-Agent': 'Mozilla/5.0'})
            response.raise_for_status()
            found = ip_port_re.findall(response.text)
            proxies.update(found)
            if found:
                success += 1
                print(f"  [+] {len(found):>5} proxies  <- {url.split('/')[2]}")
        except requests.RequestException as e:
            print(f"  [-] Failed: {url.split('/')[2]}")

    proxies = sorted(proxies)
    with open('proxies.txt', 'w') as f:
        for proxy in proxies:
            f.write(proxy + '\n')

    print(f"\n[*] {len(proxies):,} unique proxies saved to proxies.txt ({success}/{len(sources)} sources OK)\n")
    return proxies


def load_ids_from_file(path='ids.txt'):
    """Load group IDs from ids.txt (one ID per line). Returns sorted unique list."""
    if not os.path.exists(path):
        print(f"[!] ERROR: {path} not found. Create it with one group ID per line.")
        exit(1)

    ids = []
    with open(path, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                try:
                    ids.append(int(line))
                except ValueError:
                    pass

    if not ids:
        print(f"[!] ERROR: {path} is empty or has no valid IDs.")
        exit(1)

    ids = sorted(set(ids))
    print(f"[*] Loaded {len(ids):,} group IDs from {path}")
    return ids


def get_proxies_option():
    print("\n[Proxy Options]")
    print("  1) Auto-scrape proxies from 25+ sources")
    print("  2) Use existing proxies.txt")
    while True:
        choice = input("\nEnter 1 or 2: ").strip()
        if choice in ('1', '2'):
            return int(choice)
        print("  Invalid — enter 1 or 2.")


if not os.path.exists('proxies.txt'):
    open('proxies.txt', 'w').close()


if __name__ == '__main__':
    print("[*] Lako Finder — ids.txt mode\n")

    # --- Proxies ---
    choice = get_proxies_option()
    if choice == 1:
        print("\n[*] Scraping proxies...\n")
        proxies = get_content_from_sources()
        clear_console()
    else:
        try:
            with open('proxies.txt', 'r') as f:
                proxies = [line.strip() for line in f if line.strip()]
            if not proxies:
                print("[!] proxies.txt is empty — switching to auto-scrape...\n")
                proxies = get_content_from_sources()
                clear_console()
            else:
                print(f"[*] Loaded {len(proxies):,} proxies from proxies.txt\n")
        except FileNotFoundError:
            print("[!] proxies.txt not found — switching to auto-scrape...\n")
            proxies = get_content_from_sources()
            clear_console()

    # --- IDs from ids.txt only ---
    ids = load_ids_from_file('ids.txt')

    # --- Run ---
    multiprocessing.freeze_support()
    controller = Controller(arguments=parse_args(ids))

    try:
        controller.join_workers()
    except KeyboardInterrupt:
        pass