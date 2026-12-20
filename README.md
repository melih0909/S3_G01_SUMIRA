# E-Ticaret Operasyon ve Müşteri Yönetim Sistemi

**Ders:** MBP 207 Görsel Programlama — Dönem Sonu Projesi
**Kurum:** İzmir Ekonomi Üniversitesi
**Section / Grup:** Section 3 · Grup 01
**GitHub deposu:** https://github.com/melih0909/S3_G01_SUMIRA

## Grup üyeleri ve görev dağılımı

| Üye | Öğrenci No | Section | GitHub kullanıcı adı | Sorumlu olduğu dosyalar ve sınıflar |
| --- | --- | --- | --- | --- |
| Efe Derin GEZGİN | 20242452013 | 3 | [EfeGezgin](https://github.com/EfeGezgin) | `modeller.py`: Kisi, Musteri, Urun, Siparis, SiparisKalemi, Iade · `servisler.py`: MusteriServisi, UrunServisi, SiparisServisi, IadeServisi |
| Sefer Ege KAYA | 20242452020 | 3 | [egekaya45](https://github.com/egekaya45) | `arayuz.py`: Sekme, FormSekmesi, MusteriSekmesi, UrunSekmesi, SiparisSekmesi, IadeSekmesi, OzetSekmesi, AnaPencere · `main.py` |
| Melih BABUR | 20222425005 | 3 | [melih0909](https://github.com/melih0909) | `veritabani.py`: VeriTabani · `veritabani.sql` · SQL Server kurulumu, README |

## Projenin amacı

Küçük bir e-ticaret işletmesi müşterilerini, ürünlerini, siparişlerini ve iadelerini çoğu zaman ayrı tablolarda tutar. Bu durumda stok yanlış düşebilir, siparişin hangi aşamada olduğu takip edilemez ve iadeler karışır. Bu uygulama müşteri, ürün, sipariş ve iade işlemlerini tek bir masaüstü uygulamasında toplar. Stoğu sipariş, iptal ve iadeye göre kendiliğinden günceller.

## Özellikler

- **Müşteriler:** ekle, listele, güncelle, sil, ad, telefon veya e-postaya göre ara. Siparişi olan müşteri silinemez.
- **Ürünler:** ad, fiyat ve stok ile ekle, listele, güncelle, sil.
- **Siparişler:** müşteri ve ürün seçip sepete ekleyerek sipariş oluştur.
  - Stok yetmezse sipariş oluşmaz.
  - Durum sırayla ilerler: Hazırlanıyor → Kargoda → Teslim Edildi.
  - Yalnızca hazırlanan sipariş iptal edilir; iptalde ürünler stoğa döner.
- **İadeler:** yalnızca teslim edilmiş siparişe iade talebi açılır ve bir siparişte tek açık talep olabilir.
  - Onaylanan iadede ürünler stoğa döner.
  - Onaylanmış iade silinemez.
- **Özet:** teslim edilen siparişlerin toplam cirosu, bekleyen iade sayısı ve stoğu 5 ve altına düşen ürünler.
- **Doğrulama:** tüm girişlerde doğrulama yapılır ve anlaşılır Türkçe uyarılar gösterilir; silme ve iptal öncesinde onay sorulur.

## Kullanılan teknolojiler

| | |
| --- | --- |
| Dil | Python 3 |
| GUI modülü | **Tkinter** (`ttk` bileşenleri) |
| Veritabanı | **Microsoft SQL Server** (SQL Server Management Studio ile yönetilir) |
| Bağlantı kütüphanesi | `pyodbc` (bkz. `requirements.txt`) |

## Kurulum ve çalıştırma

Proje SQLite yerine SQL Server kullandığı için kurulum iki aşamalıdır.

### 1. Veritabanını kurma (SQL Server Management Studio)

1. Bilgisayarda **SQL Server** (Express sürümü yeterli) ve **SQL Server Management Studio (SSMS)** kurulu olmalıdır.
2. SSMS'i açın. Bağlan penceresinde:
   - **Sunucu Adı:** `localhost\SQLEXPRESS`
   - **Kimlik Doğrulaması:** Windows Kimlik Doğrulaması
   - **Sunucu Sertifikasına Güven** kutusunu işaretleyip **Bağlan**'a basın.
3. **Dosya → Aç → Dosya** ile `veritabani.sql` dosyasını açın ve **Yürüt**'e (F5) basın.
4. Bu dosya `ETicaretDB` veritabanını, 5 tabloyu ve örnek verileri oluşturur. **Nesne Gezgini → Veritabanları** üzerinde sağ tıklayıp **Yenile** dediğinizde `ETicaretDB` görünür.

### 2. Uygulamayı çalıştırma (PyCharm)

1. `kod` klasörünü PyCharm'da **File → Open** ile açın ve bir Python yorumlayıcısı (Virtualenv) seçin.
2. PyCharm'ın Terminal sekmesinde gerekli kütüphaneyi kurun:
   ```
   pip install -r requirements.txt
   ```
3. Sunucu adınız `localhost\SQLEXPRESS` değilse `veritabani.py` dosyasındaki `SUNUCU` değerini SSMS'teki sunucu adıyla değiştirin.
4. `main.py` dosyasına sağ tıklayıp **Run 'main'** deyin.

## Dosya yapısı

```
kod/
├── main.py             # veritabanını ve servisleri kurar, arayüzü açar
├── arayuz.py           # ARAYÜZ: Tkinter sekmeleri (Müşteriler, Ürünler, Siparişler, İadeler, Özet)
├── servisler.py        # İŞ MANTIĞI: MusteriServisi, UrunServisi, SiparisServisi, IadeServisi
├── modeller.py         # MODELLER: Kisi, Musteri, Urun, Siparis, SiparisKalemi, Iade
├── veritabani.py       # VERİTABANI: VeriTabani sınıfı (tüm SQL burada)
└── requirements.txt
```

Veri akışı tek yönlüdür: **arayüz → servisler → VeriTabani → SQL Server.** Arayüzde SQL ve iş kuralı bulunmaz.

## Nesne yönelimli tasarım özeti

| Gereksinim | Projede |
| --- | --- |
| En az 5 sınıf (GUI hariç) | 11 sınıf: Kisi, Musteri, Urun, Siparis, SiparisKalemi, Iade, MusteriServisi, UrunServisi, SiparisServisi, IadeServisi, VeriTabani |
| Kalıtım | `Musteri(Kisi)`. Arayüzde: `FormSekmesi(Sekme)`, `MusteriSekmesi(FormSekmesi)`, `UrunSekmesi(FormSekmesi)`, `SiparisSekmesi(Sekme)`, `IadeSekmesi(Sekme)`, `OzetSekmesi(Sekme)` |
| Kapsülleme | Her sınıfta `__init__`. Ad, soyad, telefon, e-posta, adres, fiyat, stok, sipariş durumu, iade sebebi ve iade durumu `@property` + setter ile doğrulanır |
| Veritabanı erişim sınıfı | `VeriTabani`: tüm SQL işlemleri tek sınıfta, tüm sorgular parametreli (`?`) |
| Tablolar | 5 tablo, 4 foreign key: `musteriler`, `urunler`, `siparisler`, `siparis_kalemleri`, `iadeler` |
| CRUD | Müşteri ve ürün için ekle / listele / güncelle / sil; sipariş ve iade için oluştur / listele / durum güncelle / sil |
| Ekran sayısı | 5 sekme |
| Hata yönetimi | Setter'larda ve servislerde `ValueError`, veritabanı hatalarının Türkçe mesaja çevrilmesi, arayüzde `try/except` + `messagebox` |

## Teslim dosyaları

| Dosya | İçerik |
| --- | --- |
| `kod/` | Tüm kaynak kod, `main.py`, `requirements.txt` |
| `README.md` | Bu dosya |
| `sinif_diyagrami.pdf` | UML sınıf diyagramı (tüm sınıflar, özellikler, metotlar ve ilişkiler) |
| `er_diyagrami.png` | Veritabanı ER diyagramı |
| `ekran_goruntuleri.pdf` | Her ekranın görüntüsü ve açıklaması |
| `veritabani.sql` | Veritabanı ve tabloların oluşturulması, örnek veriler, temel sorgular |
| `sunum.pptx` | Sunum dosyası |
| `commit_gecmisi.pdf` | GitHub commit geçmişi ve Contributors sayfası |

## Yapay Zekâ Kullanım Beyanı

| Araç | Kullanıldığı dosya / iş |
| --- | --- |
| Claude (Anthropic) | `veritabani.py` (VeriTabani sınıfı) ve `veritabani.sql` (tablo tasarımı, örnek veriler, sorgular) |
| Claude (Anthropic) | `arayuz.py` içindeki `MusteriSekmesi.secildi` metodunda düzeltme (0 ile başlayan telefonun forma doğru gelmesi) |
| Claude (Anthropic) | README, sınıf diyagramı, ER diyagramı, `sunum.pptx` ve ekran görüntülerini oluşturan yardımcı betik |

*(Diğer dosyalarda kullanılan yapay zekâ araçlarını ilgili üye bu tabloya ekler; kullanılmadıysa bunu belirtir.)*
