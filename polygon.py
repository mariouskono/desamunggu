import time
import re
import pandas as pd
from bs4 import BeautifulSoup
from shapely.geometry import Point, Polygon
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager

# ==========================================
# 1. VALIDASI SPASIAL (EXTREME EXPANDED GEOFENCING)
# ==========================================
def get_munggu_polygon_extreme():
    # Poligon diperluas secara ekstrem ke arah laut dan perbatasan
    # untuk menggaransi area "Pantai Munggu" dan "Seseh" yang beririsan masuk.
    coords = [
        (-8.6100, 115.1200), # Utara Ekstrem
        (-8.6360, 115.1480), # Timur Ekstrem (Batas Canggu)
        (-8.6750, 115.1300), # Tenggara (Menjorok jauh ke laut)
        (-8.6750, 115.1050), # Barat Daya (Menjorok jauh ke laut)
        (-8.6300, 115.1050)  # Barat Ekstrem
    ]
    return Polygon(coords)

munggu_boundary = get_munggu_polygon_extreme()

def is_inside_munggu(lat, lng):
    return munggu_boundary.contains(Point(lat, lng))

# ==========================================
# 2. KATEGORI & KEYWORDS
# ==========================================
tourism_categories = {
    "Alam & Pantai": ["Pantai Munggu", "Munggu Beach Bali", "Sunset Munggu", "Seseh Munggu Beach"],
    "Budaya & Religi": ["Pura Munggu", "Sanggar Seni Munggu", "Desa Wisata Munggu"],
    "Aktivitas & Sport": ["Surfing Munggu", "Trekking Sawah Munggu", "Cycling Munggu"],
    "Wellness": ["Spa Munggu", "Yoga Munggu", "Massage Munggu"]
}

# ==========================================
# 3. ENGINE SCRAPER (ROBUST DOM PARSING)
# ==========================================
def setup_driver():
    options = Options()
    # options.add_argument("--headless") # Tetap matikan headless agar bisa observasi
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--log-level=3")
    return webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

# Kelas buatan untuk menangani kasus Google Maps langsung masuk ke profil tempat (tanpa daftar)
class DirectPlaceMock:
    def __init__(self, url, name, soup):
        self.url = url
        self.name = name
        self.soup = soup
    def get(self, attr):
        if attr == 'href': return self.url
        if attr == 'aria-label': return self.name
        return None
    def find_parent(self, tag):
        return self.soup # Jadikan seluruh body sebagai parent untuk ekstraksi gambar/rating

def scrape_munggu_robust():
    driver = setup_driver()
    final_results = []
    seen_names = set()

    print("[*] Memulai Komputasi Scraper Ekstraksi Spasial...")

    for category, keywords in tourism_categories.items():
        for kw in keywords:
            print(f"[*] Mencari Keyword: '{kw}'")
            # Memaksa pencarian dikunci di area Munggu Bali
            search_url = f"https://www.google.com/maps/search/{kw.replace(' ', '+')}+Munggu+Bali"
            driver.get(search_url)
            time.sleep(6) # Waktu tunggu kritis untuk rendering gambar resolusi tinggi

            # Logika Scrolling untuk daftar
            try:
                scrollable_div = driver.find_element(By.CSS_SELECTOR, "div[role='feed']")
                for _ in range(4):
                    driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", scrollable_div)
                    time.sleep(2)
            except:
                pass # Jika tidak ada feed, berarti hasil sedikit atau direct-redirect

            soup = BeautifulSoup(driver.page_source, 'html.parser')
            
            # MENCARI TAUTAN (Mendukung URL asli Google Maps)
            place_links = soup.find_all('a', href=re.compile(r'/maps/place/'))

            # PENANGANAN DIRECT-REDIRECT (Jika Google langsung membuka halaman Pantai Munggu)
            current_url = driver.current_url
            if not place_links and "/maps/place/" in current_url:
                title = soup.title.string if soup.title else "Destinasi Munggu"
                name = title.split(" - ")[0].strip()
                place_links = [DirectPlaceMock(current_url, name, soup)]

            for link in place_links:
                try:
                    url = link.get('href')
                    name = link.get('aria-label')
                    
                    if not name or name in seen_names: 
                        continue

                    # EKSTRAKSI KOORDINAT (Mendukung Format List '!3d' maupun Format Direct '@')
                    coord_match = re.search(r'!3d(-?\d+\.\d+)!4d(-?\d+\.\d+)', url)
                    if not coord_match:
                        coord_match = re.search(r'@(-?\d+\.\d+),(-?\d+\.\d+)', url)
                    
                    if coord_match:
                        lat, lng = float(coord_match.group(1)), float(coord_match.group(2))
                        
                        # FILTER SPASIAL MUNGGU
                        if is_inside_munggu(lat, lng):
                            rating = 0.0
                            reviews = 0
                            img_url = "Tidak ada gambar"
                            
                            parent = link.find_parent('div') or link.find_parent('body')
                            
                            if parent:
                                # Ekstraksi Rating via Regex
                                text = parent.get_text(separator=" ")
                                rating_match = re.search(r'(\d[\.,]\d)\s*\(([\d\.,]+)\)', text)
                                if rating_match:
                                    rating = float(rating_match.group(1).replace(',', '.'))
                                    reviews = int(rating_match.group(2).replace('.', '').replace(',', ''))
                                
                                # Ekstraksi URL Gambar Thumbnail (Abaikan placeholder GIF Google)
                                imgs = parent.find_all('img')
                                for img in imgs:
                                    src = img.get('src', '')
                                    if src.startswith('https://') and ('googleusercontent' in src or 'ggpht.com' in src):
                                        img_url = src
                                        break

                            final_results.append({
                                "Nama Destinasi": name,
                                "Kategori": category,
                                "Rating": rating,
                                "Ulasan": reviews,
                                "Latitude": lat,
                                "Longitude": lng,
                                "URL Gambar": img_url,
                                "Link Maps": url if url.startswith('http') else f"https://www.google.com{url}"
                            })
                            seen_names.add(name)
                            print(f"   [+] Tervalidasi & Diekstrak: {name}")
                except Exception as e:
                    continue

    driver.quit()
    return final_results

# ==========================================
# 4. EKSEKUSI & EXPORT
# ==========================================
if __name__ == "__main__":
    start_time = time.time()
    data = scrape_munggu_robust()
    df = pd.DataFrame(data)
    
    if not df.empty:
        df = df.drop_duplicates(subset=['Nama Destinasi'])
        df = df.sort_values(by=['Kategori', 'Rating'], ascending=[True, False])
        output_name = "Katalog_Wisata_Munggu_Terpadu_Final.csv"
        df.to_csv(output_name, index=False, encoding='utf-8')
        print(f"\n[SUKSES] {len(df)} entitas wisata Munggu (termasuk area pesisir) berhasil diekstrak.")
        print(f"Data tersimpan di {output_name}")
    else:
        print("\n[!] Data masih kosong. Pastikan internet Anda stabil untuk memuat halaman Google Maps.")
        
    print(f"Waktu Komputasi: {round(time.time() - start_time, 2)} detik")