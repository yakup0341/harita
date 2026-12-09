# Üsküdar İşletme Haritası

`liste_üsküdar.csv` içindeki işletmeleri OpenStreetMap haritasında nokta ve isim olarak gösterir.
Tamamen ücretsiz araçlar kullanılır: Leaflet, OpenStreetMap ve Nominatim.

## Haritayı açmak

```
python -m http.server 8765
```

Ardından tarayıcıda http://localhost:8765 adresini aç.

## Kalan adresleri bulmak

```
python geocode.py
```

Betik kaldığı yerden devam eder (önceki sonuçlar `cache.json` dosyasında) ve bitince `data.js` dosyasını günceller.

## Nokta renkleri

- **Mavi:** Tam adres bulundu.
- **Yeşil:** Sokak bulundu.
- **Sarı:** Yalnızca mahalle bulundu, konum yaklaşık.
- **Kırmızı:** Yalnızca ilçe bulundu.

Claude için ayrıntılı notlar `CLAUDE.md` dosyasında.
