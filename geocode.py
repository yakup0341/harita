"""CSV'deki adresleri Nominatim (OpenStreetMap) ile koordinata çevirir, data.js yazar.

Kullanım (proje klasöründe):
    python geocode.py                 # kaldığı yerden devam eder (cache.json)
    OFFLINE=1 python geocode.py       # ağa çıkmadan, sadece önbellekten data.js üretir
İsteğe bağlı argümanlar: geocode.py <csv> <data.js> <cache.json>
"""
import csv, glob, json, os, re, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
_args = sys.argv[1:]
CSV_PATH = _args[0] if len(_args) > 0 else sorted(glob.glob(os.path.join(HERE, "*.csv")))[0]
OUT_JS = _args[1] if len(_args) > 1 else os.path.join(HERE, "data.js")
CACHE = _args[2] if len(_args) > 2 else os.path.join(HERE, "cache.json")
UA = "harita-geocoder/1.0"
VIEWBOX = "28.99,41.10,29.13,40.98"  # Üsküdar civarı
cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
last = [0.0]


def tr_title(s):
    s = s.strip().replace("I", "ı").replace("İ", "i").lower()
    return " ".join(w[:1].replace("i", "İ").upper() + w[1:] if w else w for w in s.split(" "))


OFFLINE = os.environ.get("OFFLINE") == "1"


class Missing(Exception):
    pass


def query(q):
    if q in cache:
        return cache[q]
    if OFFLINE:
        raise Missing(q)
    wait = 1.1 - (time.time() - last[0])
    if wait > 0:
        time.sleep(wait)
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
        {"q": q, "format": "json", "limit": 1, "countrycodes": "tr",
         "viewbox": VIEWBOX, "bounded": 1})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30) as r:
                data = json.load(r)
            last[0] = time.time()
            res = [float(data[0]["lat"]), float(data[0]["lon"])] if data else None
            cache[q] = res
            return res
        except Exception as e:
            print("  hata:", e, flush=True)
            time.sleep(3 * (attempt + 1))
    last[0] = time.time()
    return None  # ağ hatası: önbelleğe yazma


def clean_semt(s):
    s = re.split(r"\s+(?:MAH|CAD|SOK)(?:\.|\b)", s.strip(), flags=re.I)[0]
    return tr_title(s)


def street_only(adres):
    a = re.split(r"\b(no|NO|No|nO)\s*[:.]?\s*\d", adres)[0]
    a = re.sub(r"\b\d{5}\b", "", a)
    a = re.sub(r"(Üsküdar|ÜSKÜDAR|İstanbul|ISTANBUL|İSTANBUL)\s*/?", "", a)
    return a.strip(" ,-/")


def locate(r):
    semt = clean_semt(r["Semt"])
    adres = r["Adres"].strip()
    pos = query(f"{adres}, {semt}, Üsküdar, İstanbul")
    prec = "adres" if pos else None
    if not pos:
        st = street_only(adres)
        if st and st != adres:
            pos = query(f"{st}, Üsküdar, İstanbul")
            prec = "sokak" if pos else None
    if not pos:
        pos = query(f"{semt}, Üsküdar, İstanbul")
        prec = "mahalle" if pos else None
    if not pos:
        pos, prec = [41.0255, 29.0155], "ilçe"
    return {"ad": r["Firma"].strip(), "adres": adres, "tel": r["Telefon"].strip(),
            "semt": semt, "lat": pos[0], "lng": pos[1], "hassasiyet": prec}


rows = list(csv.DictReader(open(CSV_PATH, encoding="utf-8-sig"), delimiter=";"))
out = []
for i, r in enumerate(rows, 1):
    try:
        res = locate(r)
    except Missing:
        continue
    out.append(res)
    print(f"{i}/{len(rows)} {res['hassasiyet']:8} {r['Firma'][:40]}", flush=True)
    if i % 25 == 0:
        json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)

json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)
with open(OUT_JS, "w", encoding="utf-8") as f:
    f.write("window.ISLETMELER = " + json.dumps(out, ensure_ascii=False, indent=0) + ";\n")
from collections import Counter
print("BITTI", len(out), "/", len(rows), Counter(o["hassasiyet"] for o in out))

