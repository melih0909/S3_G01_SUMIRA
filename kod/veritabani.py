import pyodbc

SUNUCU = "localhost\\SQLEXPRESS"
VERITABANI_ADI = "ETicaretDB"


class VeriTabani:
    def __init__(self, sunucu=SUNUCU, veritabani_adi=VERITABANI_ADI):
        surucu = self._surucu_bul()
        baglanti_metni = ("DRIVER={" + surucu + "};SERVER=" + sunucu + ";DATABASE=" + veritabani_adi
                          + ";Trusted_Connection=yes;")
        if surucu != "SQL Server":
            baglanti_metni += "TrustServerCertificate=yes;"
        try:
            self.baglanti = pyodbc.connect(baglanti_metni)
        except pyodbc.Error as hata:
            raise ValueError("Veritabanına bağlanılamadı. veritabani.py içindeki SUNUCU adını "
                             "ve SSMS'te ETicaretDB'nin oluşturulduğunu kontrol edin.\n" + str(hata))
        self.imlec = self.baglanti.cursor()

    def _surucu_bul(self):
        kurulu = pyodbc.drivers()
        for ad in ("ODBC Driver 18 for SQL Server", "ODBC Driver 17 for SQL Server", "SQL Server"):
            if ad in kurulu:
                return ad
        raise ValueError("SQL Server ODBC sürücüsü bulunamadı.")

    def _calistir(self, sql, *degerler):
        try:
            self.imlec.execute(sql, *degerler)
            self.baglanti.commit()
        except pyodbc.Error as hata:
            self.baglanti.rollback()
            raise ValueError(self._hata_mesaji(hata))

    def _ekle(self, sql, *degerler):
        try:
            self.imlec.execute(sql, *degerler)
            yeni_id = self.imlec.fetchone()[0]
            self.baglanti.commit()
            return int(yeni_id)
        except pyodbc.Error as hata:
            self.baglanti.rollback()
            raise ValueError(self._hata_mesaji(hata))

    def _hepsi(self, sql, *degerler):
        self.imlec.execute(sql, *degerler)
        return [tuple(satir) for satir in self.imlec.fetchall()]

    def _tek(self, sql, *degerler):
        self.imlec.execute(sql, *degerler)
        satir = self.imlec.fetchone()
        if satir is None:
            return None
        return tuple(satir)

    def _hata_mesaji(self, hata):
        metin = str(hata)
        if "UQ_musteriler_telefon" in metin:
            return "Bu telefon numarası başka bir müşteride kayıtlı."
        if "UQ_musteriler_eposta" in metin:
            return "Bu e-posta adresi başka bir müşteride kayıtlı."
        if "REFERENCE" in metin:
            return "Bu kayıt başka kayıtlarda kullanıldığı için silinemez (örn. siparişteki ürün)."
        if "FOREIGN KEY" in metin:
            return "Seçilen kayıt bulunamadı."
        if "CHECK" in metin:
            return "Girilen değer veritabanı kurallarına uymuyor."
        return "Veritabanı hatası: " + metin

    def musteri_ekle(self, ad, soyad, telefon, eposta, adres):
        sql = ("INSERT INTO musteriler (ad, soyad, telefon, eposta, adres) "
               "OUTPUT INSERTED.musteri_id VALUES (?, ?, ?, ?, ?)")
        return self._ekle(sql, ad, soyad, telefon, eposta, adres)

    def musterileri_getir(self):
        return self._hepsi("SELECT musteri_id, ad, soyad, telefon, eposta, adres "
                           "FROM musteriler ORDER BY musteri_id")

    def musteri_getir(self, musteri_id):
        return self._tek("SELECT musteri_id, ad, soyad, telefon, eposta, adres "
                         "FROM musteriler WHERE musteri_id = ?", musteri_id)

    def musteri_guncelle(self, musteri_id, ad, soyad, telefon, eposta, adres):
        sql = ("UPDATE musteriler SET ad = ?, soyad = ?, telefon = ?, eposta = ?, adres = ? "
               "WHERE musteri_id = ?")
        self._calistir(sql, ad, soyad, telefon, eposta, adres, musteri_id)

    def musteri_sil(self, musteri_id):
        self._calistir("DELETE FROM musteriler WHERE musteri_id = ?", musteri_id)

    def musterinin_siparis_sayisi(self, musteri_id):
        satir = self._tek("SELECT COUNT(*) FROM siparisler WHERE musteri_id = ?", musteri_id)
        return int(satir[0])

    def urun_ekle(self, ad, fiyat, stok):
        sql = "INSERT INTO urunler (ad, fiyat, stok) OUTPUT INSERTED.urun_id VALUES (?, ?, ?)"
        return self._ekle(sql, ad, fiyat, stok)

    def urunleri_getir(self):
        return self._hepsi("SELECT urun_id, ad, fiyat, stok FROM urunler ORDER BY urun_id")

    def urun_getir(self, urun_id):
        return self._tek("SELECT urun_id, ad, fiyat, stok FROM urunler WHERE urun_id = ?", urun_id)

    def urun_guncelle(self, urun_id, ad, fiyat, stok):
        self._calistir("UPDATE urunler SET ad = ?, fiyat = ?, stok = ? WHERE urun_id = ?",
                       ad, fiyat, stok, urun_id)

    def urun_sil(self, urun_id):
        self._calistir("DELETE FROM urunler WHERE urun_id = ?", urun_id)

    def siparis_ekle(self, musteri_id, tarih, durum):
        sql = ("INSERT INTO siparisler (musteri_id, tarih, durum) "
               "OUTPUT INSERTED.siparis_id VALUES (?, ?, ?)")
        return self._ekle(sql, musteri_id, tarih, durum)

    def siparis_kalemi_ekle(self, siparis_id, urun_id, adet, birim_fiyat):
        sql = ("INSERT INTO siparis_kalemleri (siparis_id, urun_id, adet, birim_fiyat) "
               "VALUES (?, ?, ?, ?)")
        self._calistir(sql, siparis_id, urun_id, adet, birim_fiyat)

    def siparisleri_getir(self):
        return self._hepsi("SELECT siparis_id, musteri_id, CONVERT(VARCHAR(10), tarih, 23), durum "
                           "FROM siparisler ORDER BY siparis_id")

    def siparis_getir(self, siparis_id):
        return self._tek("SELECT siparis_id, musteri_id, CONVERT(VARCHAR(10), tarih, 23), durum "
                         "FROM siparisler WHERE siparis_id = ?", siparis_id)

    def siparis_kalemlerini_getir(self, siparis_id):
        return self._hepsi("SELECT urun_id, adet, birim_fiyat FROM siparis_kalemleri "
                           "WHERE siparis_id = ? ORDER BY kalem_id", siparis_id)

    def siparis_durum_guncelle(self, siparis_id, durum):
        self._calistir("UPDATE siparisler SET durum = ? WHERE siparis_id = ?", durum, siparis_id)

    def siparis_sil(self, siparis_id):
        self._calistir("DELETE FROM siparisler WHERE siparis_id = ?", siparis_id)

    def iade_ekle(self, siparis_id, sebep, durum):
        sql = ("INSERT INTO iadeler (siparis_id, sebep, durum) "
               "OUTPUT INSERTED.iade_id VALUES (?, ?, ?)")
        return self._ekle(sql, siparis_id, sebep, durum)

    def iadeleri_getir(self):
        return self._hepsi("SELECT iade_id, siparis_id, sebep, durum FROM iadeler ORDER BY iade_id")

    def iade_getir(self, iade_id):
        return self._tek("SELECT iade_id, siparis_id, sebep, durum FROM iadeler WHERE iade_id = ?",
                         iade_id)

    def iade_durum_guncelle(self, iade_id, durum):
        self._calistir("UPDATE iadeler SET durum = ? WHERE iade_id = ?", durum, iade_id)

    def iade_sil(self, iade_id):
        self._calistir("DELETE FROM iadeler WHERE iade_id = ?", iade_id)

    def kapat(self):
        self.baglanti.close()
