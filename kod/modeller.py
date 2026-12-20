# modeller.py
# Sınıflar: Kisi -> Musteri (kalıtım), Urun, Siparis, SiparisKalemi, Iade
# Doğrulamalar @property setter'larında yapılır.

from datetime import date


class Kisi:  # ortak kişi bilgileri (ebeveyn sınıf)
    def __init__(self, ad, soyad, telefon, eposta):
        self.ad = ad  # setter'dan geçer, doğrulanır
        self.soyad = soyad
        self.telefon = telefon
        self.eposta = eposta

    @property
    def ad(self):  # Ad: en az 2 karakter
        return self._ad

    @ad.setter
    def ad(self, deger):
        deger = deger.strip()
        if len(deger) < 2:
            raise ValueError("Ad en az 2 karakter olmalı.")
        self._ad = deger

    @property
    def soyad(self):  # Soyad: en az 2 karakter
        return self._soyad

    @soyad.setter
    def soyad(self, deger):
        deger = deger.strip()
        if len(deger) < 2:
            raise ValueError("Soyad en az 2 karakter olmalı.")
        self._soyad = deger

    @property
    def telefon(self):  # Telefon: boşluklar silinir, 0 ile başlayan 11 hane olmalı
        return self._telefon

    @telefon.setter
    def telefon(self, deger):
        rakamlar = deger.replace(" ", "")
        if not rakamlar.isdigit() or len(rakamlar) != 11 or not rakamlar.startswith("0"):
            raise ValueError("Telefon 0 ile başlayan 11 haneli olmalı.")
        self._telefon = rakamlar

    @property
    def eposta(self):  # E-posta: @ olmalı ve @'den sonra nokta olmalı
        return self._eposta

    @eposta.setter
    def eposta(self, deger):
        deger = deger.strip()
        if "@" not in deger or "." not in deger.split("@")[-1]:
            raise ValueError("Geçerli bir e-posta girin.")
        self._eposta = deger

    def tam_ad(self):  # "Ad Soyad" şeklinde döner
        return self.ad + " " + self.soyad


class Musteri(Kisi):  # Kisi'den kalıtım alır, üstüne adres ekler
    def __init__(self, ad, soyad, telefon, eposta, adres, musteri_id=None):
        super().__init__(ad, soyad, telefon, eposta)  # Ortak alanları Kisi sınıfı doldurur
        self.musteri_id = musteri_id  # id, veritabanına eklenince dolar
        self.adres = adres

    @property
    def adres(self):  # Adres: en az 5 karakter
        return self._adres

    @adres.setter
    def adres(self, deger):
        deger = deger.strip()
        if len(deger) < 5:
            raise ValueError("Adres en az 5 karakter olmalı.")
        self._adres = deger

    def __str__(self):  # Listede / print'te görünecek yazı
        return self.tam_ad()


class Urun:  # ad, fiyat ve stok bilgisi
    def __init__(self, ad, fiyat, stok, urun_id=None):
        self.urun_id = urun_id
        self.ad = ad
        self.fiyat = fiyat
        self.stok = stok

    @property
    def ad(self):  # Ad: boş olamaz
        return self._ad

    @ad.setter
    def ad(self, deger):
        deger = deger.strip()
        if deger == "":
            raise ValueError("Ürün adı boş olamaz.")
        self._ad = deger

    @property
    def fiyat(self):  # Fiyat: sayı olmalı ve 0'dan büyük olmalı
        return self._fiyat

    @fiyat.setter
    def fiyat(self, deger):
        deger = float(deger)
        if deger <= 0:
            raise ValueError("Fiyat 0'dan büyük olmalı.")
        self._fiyat = deger

    @property
    def stok(self):  # Stok: tam sayı olmalı, negatif olamaz
        return self._stok

    @stok.setter
    def stok(self, deger):
        deger = int(deger)
        if deger < 0:
            raise ValueError("Stok negatif olamaz.")
        self._stok = deger

    def stok_dus(self, adet):  # Satışta stoktan düşer, yetmezse hata verir
        if adet > self.stok:
            raise ValueError(self.ad + " için yeterli stok yok (kalan: " + str(self.stok) + ").")
        self.stok = self.stok - adet

    def stok_ekle(self, adet):  # İptal veya iadede stoğa geri ekler
        self.stok = self.stok + adet

    def __str__(self):
        return self.ad


class SiparisKalemi:  # siparişteki tek bir ürün satırı
    def __init__(self, urun_id, adet, birim_fiyat):
        if int(adet) <= 0:
            raise ValueError("Adet en az 1 olmalı.")
        self.urun_id = urun_id
        self.adet = int(adet)
        self.birim_fiyat = float(birim_fiyat)  # sipariş anındaki fiyat

    def ara_toplam(self):  # Adet x birim fiyat
        return self.adet * self.birim_fiyat


class Siparis:  # müşterinin siparişi ve durumu
    DURUMLAR = ["Hazırlanıyor", "Kargoda", "Teslim Edildi"]  # Durumlar bu sırayla ilerler

    def __init__(self, musteri_id, tarih=None, durum="Hazırlanıyor", siparis_id=None):
        self.siparis_id = siparis_id
        self.musteri_id = musteri_id
        self.tarih = tarih if tarih else date.today().isoformat()  # verilmezse bugün
        self.durum = durum
        self.kalemler = []  # SiparisKalemi nesnelerini tutar

    @property
    def durum(self):  # Durum: sadece listedeki değerler kabul edilir
        return self._durum

    @durum.setter
    def durum(self, deger):
        if deger not in Siparis.DURUMLAR:
            raise ValueError("Geçersiz sipariş durumu.")
        self._durum = deger

    def kalem_ekle(self, kalem):  # Siparişe ürün satırı ekler
        self.kalemler.append(kalem)

    def toplam_tutar(self):  # Tüm kalemlerin toplam tutarı
        toplam = 0
        for kalem in self.kalemler:
            toplam += kalem.ara_toplam()
        return toplam

    def durum_ilerlet(self):  # Bir sonraki duruma geçer, geri dönüş yok
        sira = Siparis.DURUMLAR.index(self.durum)
        if sira == len(Siparis.DURUMLAR) - 1:
            raise ValueError("Sipariş zaten teslim edildi.")
        self.durum = Siparis.DURUMLAR[sira + 1]

    def teslim_edildi_mi(self):
        return self.durum == "Teslim Edildi"


class Iade:  # siparişe açılan iade talebi
    DURUMLAR = ["Beklemede", "Onaylandı", "Reddedildi"]

    def __init__(self, siparis_id, sebep, durum="Beklemede", iade_id=None):
        self.iade_id = iade_id
        self.siparis_id = siparis_id
        self.sebep = sebep
        self.durum = durum

    @property
    def sebep(self):  # Sebep: en az 5 karakter
        return self._sebep

    @sebep.setter
    def sebep(self, deger):
        deger = deger.strip()
        if len(deger) < 5:
            raise ValueError("İade sebebi en az 5 karakter olmalı.")
        self._sebep = deger

    @property
    def durum(self):  # Durum: sadece listedeki değerler kabul edilir
        return self._durum

    @durum.setter
    def durum(self, deger):
        if deger not in Iade.DURUMLAR:
            raise ValueError("Geçersiz iade durumu.")
        self._durum = deger

    def onayla(self):  # Sadece bekleyen iade onaylanabilir
        if self.durum != "Beklemede":
            raise ValueError("Bu iade zaten sonuçlandı.")
        self.durum = "Onaylandı"

    def reddet(self):  # Sadece bekleyen iade reddedilebilir
        if self.durum != "Beklemede":
            raise ValueError("Bu iade zaten sonuçlandı.")
        self.durum = "Reddedildi"
