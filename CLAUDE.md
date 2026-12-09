# Üsküdar İşletme Haritası — Claude için devam notları

Kullanıcıyla Türkçe konuş. Bu proje iş bilgisayarında başladı, evde devam ediyor.

## Amaç
`liste_üsküdar.csv` içindeki işletmeleri (Firma, Adres, Telefon, İl, İlçe, Semt, Konum)
bir web sayfasında haritada **nokta + isim** olarak göstermek.
CSV: UTF-8 (BOM'lu), ayraç `;`, 850 satır. `Konum` sütunu boş, koordinatları biz buluyoruz.

## Dosyalar
- `index.html` — Leaflet + OpenStreetMap harita. Sol panelde liste, arama, mahalle filtresi,
  hassasiyet (renk) filtresi. Zoom ≥ 17'de isimler kalıcı etiket olur. Aynı koordinattaki
  noktalar küçük bir sarmalla açılır. Veriyi `data.js`'ten (`window.ISLETMELER`) okur.
- `data.js` — üretilen veri: `{ad, adres, tel, semt, lat, lng, hassasiyet}`.
  `hassasiyet`: `adres` (mavi) | `sokak` (yeşil) | `mahalle` (sarı, mahalle merkezine yakın) | `ilçe` (kırmızı).
- `geocode.py` — sadece standart kütüphane. Nominatim'e saniyede 1 sorgu atar
  (OSM kullanım şartı, hızlandırma). Her satır için sırayla dener: tam adres → sokak adı →
  mahalle. Sonuçları `cache.json`'a yazar (25 satırda bir + sonda), bu yüzden
  **kaldığı yerden devam eder**. Ağ hatası önbelleğe yazılmaz.
- `cache.json` — sorgu → `[lat, lng]` veya `null` (bulunamadı). Silme, saatlerce sorgu demek.
- `.claude/launch.json` — `python -m http.server 8765` önizleme sunucusu.

## Durum (9 Aralık 2026)
- 850 işletmenin 303'ü konumlandı (adres 49, sokak 46, mahalle 208). İşlem kullanıcı
  isteğiyle yarıda durduruldu. Kalan ~547 satır için tahmini süre ~45 dk.
- "Aziz Mahmut Hüdayi" mahallesi önceden yanlışlıkla "Aziz" diye kısalıyordu; düzeltildi,
  o mahallenin 8 işletmesi yeniden sorgulanacak.
- Harita tarayıcıda test edildi, çalışıyor.

## Sıradaki adım
1. Kullanıcı "devam" derse, proje klasöründe arka planda çalıştır:
   `python geocode.py > geocode.log` (Windows'ta `$env:PYTHONIOENCODING='utf-8'` ayarla).
   Bittiğinde `data.js` kendiliğinden güncellenir; sonda `BITTI` satırı dağılımı yazar.
2. Yarıda kesip o ana kadarki sonuçla haritayı görmek için: `OFFLINE=1` ile çalıştır
   (PowerShell: `$env:OFFLINE='1'; python geocode.py`). Ağa çıkmaz, yalnızca önbellekte
   tamamı bulunan satırları yazar.
3. Haritayı görmek: `python -m http.server 8765` → http://localhost:8765
   (dosyayı `file://` ile açınca bazı ortamlarda `data.js` yüklenmeyebilir).

## Kararlar / bilinmesi gerekenler
- Kullanıcı adreslerin Nominatim'e gönderilmesine onay verdi; her şeyin ücretsiz olmasını istiyor.
- Nominatim Türkiye'de kapı numarasını çoğu zaman bilmiyor, o yüzden çok sayıda "mahalle"
  sonucu normal. Daha isabet gerekirse seçenek Google Geocoding (ücretli) — kullanıcıya sormadan
  ücretli servise geçme.
- Kurum ağında ara sıra `407 Proxy Authentication Required` hatası geliyordu; betik yeniden dener.
