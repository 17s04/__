import os
import requests
import re
import multiprocessing
from src.main.controllers import Controller
from src.main.arguments import parse_args


def clear_console():
    """Clear the console screen."""
    os.system('cls' if os.name == 'nt' else 'clear')


def parse_geonode(url):
    """Parse GeoNode's JSON API response into ip:port format."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        return [f"{p['ip']}:{p['port']}" for p in data.get('data', [])]
    except Exception as e:
        print(f"[-] Error fetching GeoNode: {e}")
        return []


def get_content_from_sources():
    """
    Makes HTTP requests to the sources, retrieves the content, parses the content for
    proxy information, removes duplicates, and sorts the proxies.
    """
    plain_text_sources = [
        # ProxyScrape
        'https://api.proxyscrape.com/v2/?request=getproxies&protocol=http&timeout=10000&country=all&ssl=all&anonymity=all',
        'https://api.proxyscrape.com/v3/free-proxy-list/get?request=displayproxies&protocol=http&proxy_format=ipport&format=text',
        # ErcinDedeoglu
        'https://raw.githubusercontent.com/ErcinDedeoglu/proxies/main/proxies/https.txt',
        'https://raw.githubusercontent.com/ErcinDedeoglu/proxies/main/proxies/http.txt',
        # TheSpeedX
        'https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt',
        'https://raw.githubusercontent.com/TheSpeedX/SOCKS-List/master/http.txt',
        # sunny9577
        'https://raw.githubusercontent.com/sunny9577/proxy-scraper/master/proxies.txt',
        # clarketm
        'https://raw.githubusercontent.com/clarketm/proxy-list/master/proxy-list-raw.txt',
        # jetkai
        'https://raw.githubusercontent.com/jetkai/proxy-list/main/online-proxies/txt/proxies-http.txt',
        # mmpx12
        'https://raw.githubusercontent.com/mmpx12/proxy-list/master/http.txt',
        # roosterkid
        'https://raw.githubusercontent.com/roosterkid/openproxylist/main/HTTPS_RAW.txt',
        # monosans
        'https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/http.txt',
        'https://raw.githubusercontent.com/monosans/proxy-list/main/proxies_anonymous/http.txt',
        # ShiftyTR
        'https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/http.txt',
        'https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/https.txt',
        # HyperBeats
        'https://raw.githubusercontent.com/HyperBeats/proxy-list/main/http.txt',
        # rdavydov
        'https://raw.githubusercontent.com/rdavydov/proxy-list/main/proxies/http.txt',
        # zevtyardt
        'https://raw.githubusercontent.com/zevtyardt/proxy-list/main/http.txt',
        # saisuiu
        'https://raw.githubusercontent.com/saisuiu/Lionkings-Http-Proxys-Proxies/main/free.txt',
        # proxifly
        'https://raw.githubusercontent.com/proxifly/free-proxy-list/main/proxies/protocols/http/data.txt',
        # casals-ar
        'https://raw.githubusercontent.com/casals-ar/proxy-list/main/http.txt',
        # prxchk
        'https://raw.githubusercontent.com/prxchk/proxy-list/main/http.txt',
        # ALIILAPRO
        'https://raw.githubusercontent.com/ALIILAPRO/Proxy/main/http.txt',
        # volodichev
        'https://raw.githubusercontent.com/volodichev/proxy-list/main/http.txt',
        # officialputuid
        'https://raw.githubusercontent.com/officialputuid/KangProxy/KangProxy/http/http.txt',
        # yemixzy
        'https://raw.githubusercontent.com/yemixzy/proxy-list/main/proxies/http.txt',
        # rx443
        'https://raw.githubusercontent.com/rx443/proxy-list/main/online/http.txt',
        # vakhov
        'https://raw.githubusercontent.com/vakhov/fresh-proxy-list/master/http.txt',
        # elliottophellia
        'https://raw.githubusercontent.com/elliottophellia/yakumo/master/results/http/global/http_checked.txt',
        # andigwandi
        'https://raw.githubusercontent.com/andigwandi/free-proxy/main/proxy_list.txt',
        # mertguvencli
        'https://raw.githubusercontent.com/mertguvencli/http-proxy-list/main/proxy-list/data.txt',
        # almroot
        'https://raw.githubusercontent.com/almroot/proxylist/master/list.txt',
        # aslisk
        'https://raw.githubusercontent.com/aslisk/proxyhttps/main/https.txt',
        # B4RC0DE
        'https://raw.githubusercontent.com/B4RC0DE-TM/proxy-list/main/HTTP.txt',
        # zloi-user
        'https://raw.githubusercontent.com/zloi-user/hideip.me/main/http.txt',
        'https://raw.githubusercontent.com/zloi-user/hideip.me/main/https.txt',
        # hookzof
        'https://raw.githubusercontent.com/hookzof/socks5_list/master/proxy.txt',
        # proxyspace
        'https://proxyspace.pro/http.txt',
        'https://proxyspace.pro/https.txt',
        # openproxylist
        'https://openproxylist.xyz/http.txt',
        # proxy-list.download
        'https://www.proxy-list.download/api/v1/get?type=http',
        'https://www.proxy-list.download/api/v1/get?type=https',
        # proxyscan
        'https://www.proxyscan.io/download?type=http',
        # proxy11
        'https://proxy11.com/api/downloadproxy.php?type=http&country=all',
        # fatezero
        'https://raw.githubusercontent.com/fatezero/cc_proxy/main/http.txt',
        # manuGMG
        'https://raw.githubusercontent.com/manuGMG/proxy-365/main/HTTPS.txt',
        # caliphdev
        'https://raw.githubusercontent.com/caliphdev/Proxy-List/master/http.txt',
        # Zaeem20
        'https://raw.githubusercontent.com/Zaeem20/FREE_PROXIES_LIST/master/http.txt',
        'https://raw.githubusercontent.com/Zaeem20/FREE_PROXIES_LIST/master/https.txt',
        # TupleType
        'https://raw.githubusercontent.com/TupleType/awesome-proxies/main/proxies.txt',
        # KnightChaser
        'https://raw.githubusercontent.com/KnightChaser/easy-proxy-list/main/proxy/http.txt',
        # hanwayTech
        'https://raw.githubusercontent.com/hanwayTech/free-proxy-list/main/http.txt',
        # dpangestuw
        'https://raw.githubusercontent.com/dpangestuw/Free-Proxy/main/http_proxies.txt',
        # Nspired
        'https://raw.githubusercontent.com/Nspired1/proxy-list/main/http.txt',
        # saschazesiger
        'https://raw.githubusercontent.com/saschazesiger/Free-Proxies/master/proxies/http.txt',
        # BlackSnowDot
        'https://raw.githubusercontent.com/BlackSnowDot/proxylist-update-every-minute/main/http.txt',
        'https://raw.githubusercontent.com/BlackSnowDot/proxylist-update-every-minute/main/https.txt',
        # Marcus Wallberg
        'https://raw.githubusercontent.com/MarcusWallberg/scrape/main/http.txt',
        # im-razvan
        'https://raw.githubusercontent.com/im-razvan/proxy_list/main/http.txt',
        # Wiseman
        'https://raw.githubusercontent.com/Wiseman-Suporte/ProxyList/main/http.txt',
    ]

    json_sources = [
        'https://proxylist.geonode.com/api/proxy-list?limit=500&page=1&sort_by=lastChecked&sort_type=desc&protocols=http,https&filterUpTime=80',
        'https://proxylist.geonode.com/api/proxy-list?limit=500&page=2&sort_by=lastChecked&sort_type=desc&protocols=http,https&filterUpTime=80',
        'https://proxylist.geonode.com/api/proxy-list?limit=500&page=3&sort_by=lastChecked&sort_type=desc&protocols=http,https&filterUpTime=80',
        'https://proxylist.geonode.com/api/proxy-list?limit=500&page=4&sort_by=lastChecked&sort_type=desc&protocols=http,https&filterUpTime=80',
    ]

    proxies = []
    regex = r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}:\d+"

    print("\n[*] Scraping plain text sources...\n")
    for url in plain_text_sources:
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            found = re.findall(regex, response.text)
            proxies += found
            label = url.split('/')[4] if len(url.split('/')) > 4 else url
            print(f"  [+] {label[:60]:<60} → {len(found)} proxies")
        except requests.RequestException as e:
            label = url.split('/')[4] if len(url.split('/')) > 4 else url
            print(f"  [-] {label[:60]:<60} → Failed ({e})")

    print("\n[*] Scraping GeoNode JSON sources...\n")
    for url in json_sources:
        found = parse_geonode(url)
        proxies += found
        page = url.split('page=')[1].split('&')[0]
        print(f"  [+] GeoNode page {page:<5} → {len(found)} proxies")

    # Deduplicate and sort
    proxies = list(set(proxies))
    proxies.sort()

    with open('proxies.txt', 'w') as f:
        for proxy in proxies:
            f.write(proxy + "\n")

    print(f"\n[✓] Total unique proxies scraped: {len(proxies)}")
    return proxies


def get_proxies_option():
    while True:
        user_choice = input(
            "\nDo you want to auto-scrape proxies from sources (1) "
            "or use proxies from 'proxies.txt' (2)? Enter 1 or 2: "
        )
        if user_choice in ['1', '2']:
            return int(user_choice)
        else:
            print("Invalid choice. Please enter 1 or 2.")


def create_proxies_file():
    """Creates an empty 'proxies.txt' file."""
    with open('proxies.txt', 'w') as f:
        f.write('')


# Check if 'proxies.txt' exists and create it if not
if not os.path.exists('proxies.txt'):
    create_proxies_file()


if __name__ == "__main__":
    choice = get_proxies_option()

    if choice == 1:
        proxies = get_content_from_sources()
        clear_console()
    elif choice == 2:
        try:
            with open('proxies.txt', 'r') as file:
                proxies = [line.strip() for line in file if line.strip()]
            print(f"[✓] Loaded {len(proxies)} proxies from proxies.txt")
        except FileNotFoundError:
            print("Error: 'proxies.txt' not found. Please make sure the file exists with proxy data.")
            exit(1)

    # Run the main controller logic
    multiprocessing.freeze_support()
    controller = Controller(arguments=parse_args())

    try:
        controller.join_workers()
    except KeyboardInterrupt:
        pass