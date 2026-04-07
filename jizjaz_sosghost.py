import requests
from bs4 import BeautifulSoup
import argparse
import re
from urllib.parse import urlparse, urljoin
import sys
import time
import random

# Definisi Warna ANSI
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

# Daftar platform media sosial populer dan pola URL-nya
PLATFORMS = {
    "Instagram": r"instagram\.com/([a-zA-Z0-9_.]+)",
    "Facebook": r"facebook\.com/([a-zA-Z0-9_.]+)",
    "GitHub": r"github\.com/([a-zA-Z0-9_-]+)",
    "TikTok": r"tiktok\.com/@([a-zA-Z0-9_.]+)",
    "LinkedIn": r"linkedin\.com/in/([a-zA-Z0-9_-]+)",
    "YouTube": r"youtube\.com/(c/|user/|@)([a-zA-Z0-9_-]+)",
    "Discord": r"discord\.gg/([a-zA-Z0-9_-]+)",
    "Telegram": r"t\.me/([a-zA-Z0-9_]+)"
}

# Header yang meniru Browser Chrome asli
BROWSER_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'Accept-Language': 'en-US,en;q=0.9',
    'Accept-Encoding': 'gzip, deflate, br',
    'DNT': '1',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
    'Sec-Fetch-Dest': 'document',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-Site': 'none',
    'Sec-Fetch-User': '?1',
}

def get_links(session, url):
    print(f"{Colors.BLUE}[*]{Colors.RESET} Menjelajahi (Crawling): {Colors.CYAN}{url}{Colors.RESET}...")
    try:
        headers = BROWSER_HEADERS.copy()
        response = session.get(url, headers=headers, timeout=20)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        links = set()
        for a in soup.find_all('a', href=True):
            absolute_link = urljoin(url, a['href'])
            links.add(absolute_link)
            
        return links
    except Exception as e:
        print(f"{Colors.RED}[!] Gagal mengakses target: {e}{Colors.RESET}")
        return []

def check_account_status(session, platform, link, target_url):
    """
    Fungsi stealthy dengan Deep Inspection untuk mendeteksi Soft 404.
    """
    try:
        delay = random.uniform(1.5, 3.5)
        print(f"{Colors.YELLOW}[*]{Colors.RESET} Menunggu {delay:.2f}s (Stealth Mode)... checking {Colors.BOLD}{platform}{Colors.RESET}")
        time.sleep(delay)

        headers = BROWSER_HEADERS.copy()
        headers['Referer'] = target_url
        
        resp = session.get(link, headers=headers, timeout=15, allow_redirects=True)
        
        # 1. Cek Status Code Dasar
        if resp.status_code == 404:
            return f"{Colors.RED}VULNERABLE (404 Not Found){Colors.RESET}", True
        
        # 2. Deep Inspection: Menganalisis Konten (Menangani Soft 404)
        soup = BeautifulSoup(resp.text, 'html.parser')
        page_title = soup.title.string.lower() if soup.title else ""
        page_text = resp.text.lower()
        
        indicators = {
            "Instagram": ["page not found", "isn't available", "halaman tidak tersedia"],
            "Facebook": ["halaman ini tidak tersedia", "content isn't available", "halaman tidak ditemukan", "log in to facebook"],
            "Twitter/X": ["account doesn't exist", "this account is suspended", "halaman ini tidak ada"],
            "YouTube": ["this account has been terminated", "channel does not exist"],
            "GitHub": ["404", "find anything"]
        }

        # Title Check
        title_blacklist = ["page not found", "404", "halaman tidak ditemukan", "log in", "login"]
        for black_title in title_blacklist:
            if black_title in page_title:
                return f"{Colors.RED}VULNERABLE (Title Match: {page_title.strip()}){Colors.RESET}", True

        # Keyword Check
        if platform in indicators:
            for keyword in indicators[platform]:
                if keyword in page_text:
                    return f"{Colors.RED}VULNERABLE (Soft 404: '{keyword}'){Colors.RESET}", True

        # 3. Cek Redirect ke Halaman Login
        final_url = resp.url.lower()
        if "login" in final_url or "checkpoint" in final_url:
            return f"{Colors.YELLOW}SUSPICIOUS (Redirect to Login){Colors.RESET}", False

        # Jika lolos semua pengecekan
        if resp.status_code == 200:
            return f"{Colors.GREEN}ALIVE (HTTP 200 & Verified){Colors.RESET}", False
        
        return f"{Colors.GREEN}ALIVE (HTTP {resp.status_code}){Colors.RESET}", False
    
    except Exception as e:
        return f"{Colors.YELLOW}ERROR ({str(e)[:25]}...){Colors.RESET}", False

def run_scanner(target_url):
    session = requests.Session()
    all_links = get_links(session, target_url)
    
    if not all_links:
        print(f"{Colors.RED}[!] Tidak ada link yang ditemukan untuk diproses.{Colors.RESET}")
        return

    social_links_found = []
    # Daftar kata kunci yang menandakan ini link Share atau Link Sistem yang tidak bisa di-hijack
    IGNORE_KEYWORDS = [
        'sharer.php', 'share?url=', 'intent/tweet', 'sharer/sharer', 
        'js-messenger-share', 'home.php', 'checkpoint', 'ref=logo', 
        '#!/pages/', 'login.php'
    ]

    for link in all_links:
        link_lower = link.lower()
        
        # 1. Lewati jika mengandung kata kunci yang harus diabaikan
        if any(keyword in link_lower for keyword in IGNORE_KEYWORDS):
            continue
            
        # 2. Lewati jika mengandung Numeric ID (misal: profile.php?id=12345 atau ?id=6789)
        # Karena ID angka tidak bisa didaftarkan ulang (hijackable)
        if re.search(r'id=\d+', link_lower):
            continue

        for platform_name, pattern in PLATFORMS.items():
            if re.search(pattern, link_lower):
                social_links_found.append((platform_name, link))

    social_links_found = list(set(social_links_found))

    if not social_links_found:
        print(f"{Colors.YELLOW}[!] Tidak ditemukan link media sosial populer pada halaman ini.{Colors.RESET}")
        return

    print("\n" + "=" * 100)
    print(f"{Colors.BOLD}{'PLATFORM':<15} | {'STATUS':<50} | {'LINK TARGET'}{Colors.RESET}")
    print("=" * 100)

    vulnerable_count = 0
    for platform, link in social_links_found:
        status_text, is_vulnerable = check_account_status(session, platform, link, target_url)
        print(f"{platform:<15} | {status_text:<50} | {link}")
        
        if is_vulnerable:
            vulnerable_count += 1

    print("=" * 100)
    print(f"{Colors.GREEN}[+] Scan Selesai! Menemukan {len(social_links_found)} link media sosial.{Colors.RESET}")
    if vulnerable_count > 0:
        print(f"{Colors.RED}{Colors.BOLD}[!] PERINGATAN: Menemukan {vulnerable_count} link yang berpotensi HIJACKABLE!{Colors.RESET}")
    else:
        print(f"{Colors.GREEN}[*] Tidak ditemukan celah hijacking yang jelas.{Colors.RESET}")
    print("=" * 100)

if __name__ == "__main__":
    banner = f"""{Colors.CYAN}{Colors.BOLD}
      ██╗██╗███████╗███████╗ █████╗ ███████╗    ███████╗ ██████╗ ███████╗ ██████╗ ██╗  ██╗ ██████╗ ███████╗████████╗
      ██║██║╚══███╔╝╚══███╔╝██╔══██╗╚══███╔╝    ██╔════╝██╔═══██╗██╔════╝██╔════╝ ██║  ██║██╔═══██╗██╔════╝╚══██╔══╝
      ██║██║  ███╔╝   ███╔╝ ███████║  ███╔╝     ███████╗██║   ██║███████╗██║  ███╗███████║██║   ██║███████╗   ██║   
 ██   ██║██║ ███╔╝   ███╔╝  ██╔══██║ ███╔╝      ╚════██║██║   ██║╚════██║██║   ██║██╔══██║██║   ██║╚════██║   ██║   
 ╚█████╔╝██║███████╗███████╗██║  ██║███████╗    ███████║╚██████╔╝███████║╚██████╔╝██║  ██║╚██████╔╝███████║   ██║   
  ╚════╝ ╚═╝╚══════╝╚══════╝╚═╝  ╚═╝╚══════╝    ╚══════╝ ╚═════╝ ╚══════╝ ╚═════╝ ╚═╝  ╚═╝ ╚═════╝ ╚══════╝   ╚═╝   
    
    {Colors.BLUE}>>  Advanced Broken Social Media Link Hijacker v2.6  <<
    {Colors.YELLOW}>>         Built with Stealth & Deep Inspection      <<{Colors.RESET}
    """
    print(banner)
    
    parser = argparse.ArgumentParser(description="JizJaz: Stealthy Broken Social Media Links Detector")
    parser.add_argument("-u", "--url", help="URL website target", required=True)
    
    args = parser.parse_args()
    
    target = args.url
    if not target.startswith(("http://", "https://")):
        target = "https://" + target
        
    run_scanner(target)
