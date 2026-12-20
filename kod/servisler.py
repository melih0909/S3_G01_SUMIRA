# servisler.py
# Sınıflar: MusteriServisi, UrunServisi, SiparisServisi, IadeServisi
# İş kuralları: stok kontrolü, sipariş durum sırası, iptalde stok iadesi,
# sadece teslim edilen siparişe iade, siparişi olan müşteri silinemez.
# Akış: GUI -> servisler -> VeriTabani

from modeller import Musteri, Urun, Siparis, SiparisKalemi, Iade


class MusteriServisi:  # müşteri ekle, listele, güncelle, sil, ara
    def __init__(self, db):
        self.db = db  # VeriTabani nesnesi

    def _satirdan(self, satir):  # satırı Musteri nesnesine çevirir
        musteri_id, ad, soyad, telefon, eposta, adres = satir
        return Musteri(ad, soyad, telefon, eposta, adres, musteri_id)

    def ekle(self, ad, soyad, telefon, eposta, adres):  # önce doğrula, sonra kaydet
        m = Musteri(ad, soyad, telefon, eposta, adres)
        m.musteri_id = self.db.musteri_ekle(m.ad, m.soyad, m.telefon, m.eposta, m.adres)
        return m

    def listele(self):  # Tüm müşterileri nesne listesi olarak döner
        return [self._satirdan(s) for s in self.db.musterileri_getir()]

    def getir(self, musteri_id):  # id ile tek müşteri getirir
        satir = self.db.musteri_getir(musteri_id)
        if satir is None:
            raise ValueError("Müşteri bulunamadı.")
        return self._satirdan(satir)

    def guncelle(self, musteri_id, ad, soyad, telefon, eposta, adres):  # yeni bilgiler de doğrulanır
        m = Musteri(ad, soyad, telefon, eposta, adres, musteri_id)
        self.db.musteri_guncelle(musteri_id, m.ad, m.soyad, m.telefon, m.eposta, m.adres)
        return m

    def sil(self, musteri_id):  # Siparişi olan müşteri silinemez
        if self.db.musterinin_siparis_sayisi(musteri_id) > 0:
            raise ValueError("Siparişi olan müşteri silinemez.")
        self.db.musteri_sil(musteri_id)

    def ara(self, metin):  # Ad, telefon veya e-postada arar (büyük/küçük harf fark etmez)
        metin = metin.lower()
        sonuc = []
        for m in self.listele():
            if metin in m.tam_ad().lower() or metin in m.telefon or metin in m.eposta.lower():
                sonuc.append(m)
        return sonuc


class UrunServisi:  # ürün ekle, listele, güncelle, sil
    def __init__(self, db):
        self.db = db

    def _satirdan(self, satir):  # Satırı Urun nesnesine çevirir
        urun_id, ad, fiyat, stok = satir
        return Urun(ad, fiyat, stok, urun_id)

    def ekle(self, ad, fiyat, stok):
        u = Urun(ad, fiyat, stok)
        u.urun_id = self.db.urun_ekle(u.ad, u.fiyat, u.stok)
        return u

    def listele(self):
        return [self._satirdan(s) for s in self.db.urunleri_getir()]

    def getir(self, urun_id):
        satir = self.db.urun_getir(urun_id)
        if satir is None:
            raise ValueError("Ürün bulunamadı.")
        return self._satirdan(satir)

    def guncelle(self, urun_id, ad, fiyat, stok):
        u = Urun(ad, fiyat, stok, urun_id)
        self.db.urun_guncelle(urun_id, u.ad, u.fiyat, u.stok)
        return u

    def sil(self, urun_id):
        self.db.urun_sil(urun_id)

    def stok_kaydet(self, urun):  # Değişen stoğu veritabanına yazar
        self.db.urun_guncelle(urun.urun_id, urun.ad, urun.fiyat, urun.stok)

    def az_kalanlar(self, sinir=5):  # Stoğu sınırın altına düşen ürünler
        return [u for u in self.listele() if u.stok <= sinir]


class SiparisServisi:  # sipariş oluştur, durum ilerlet, iptal et
    def __init__(self, db, urun_servisi):
        self.db = db
        self.urun_servisi = urun_servisi  # Stok işlemleri için ürün servisi gerekiyor

    def _satirdan(self, satir):  # Satırı, kalemleriyle birlikte Siparis nesnesine çevirir
        siparis_id, musteri_id, tarih, durum = satir
        s = Siparis(musteri_id, tarih, durum, siparis_id)
        for urun_id, adet, birim_fiyat in self.db.siparis_kalemlerini_getir(siparis_id):
            s.kalem_ekle(SiparisKalemi(urun_id, adet, birim_fiyat))
        return s

    def olustur(self, musteri_id, sepet):  # sepet: [(urun_id, adet), ...]
        if not sepet:
            raise ValueError("Sepet boş olamaz.")

        siparis = Siparis(musteri_id)  # 1) stok kontrolü, yetmezse hiçbir şey kaydedilmez
        urunler = []
        for urun_id, adet in sepet:
            urun = self.urun_servisi.getir(urun_id)
            urun.stok_dus(int(adet))
            urunler.append(urun)
            siparis.kalem_ekle(SiparisKalemi(urun_id, adet, urun.fiyat))

        siparis.siparis_id = self.db.siparis_ekle(siparis.musteri_id, siparis.tarih, siparis.durum)  # 2) sipariş ve kalemleri kaydet
        for kalem in siparis.kalemler:
            self.db.siparis_kalemi_ekle(siparis.siparis_id, kalem.urun_id, kalem.adet, kalem.birim_fiyat)

        for urun in urunler:  # 3) Yeni stoklar kaydedilir
            self.urun_servisi.stok_kaydet(urun)
        return siparis

    def listele(self):
        return [self._satirdan(s) for s in self.db.siparisleri_getir()]

    def getir(self, siparis_id):
        satir = self.db.siparis_getir(siparis_id)
        if satir is None:
            raise ValueError("Sipariş bulunamadı.")
        return self._satirdan(satir)

    def durum_ilerlet(self, siparis_id):  # Hazırlanıyor -> Kargoda -> Teslim Edildi
        s = self.getir(siparis_id)
        s.durum_ilerlet()
        self.db.siparis_durum_guncelle(siparis_id, s.durum)
        return s

    def sil(self, siparis_id):  # iptal: ürünler stoğa döner
        s = self.getir(siparis_id)
        if s.durum != "Hazırlanıyor":
            raise ValueError("Sadece hazırlanan sipariş iptal edilebilir.")
        for kalem in s.kalemler:
            urun = self.urun_servisi.getir(kalem.urun_id)
            urun.stok_ekle(kalem.adet)
            self.urun_servisi.stok_kaydet(urun)
        self.db.siparis_sil(siparis_id)

    def toplam_ciro(self):  # Sadece teslim edilen siparişlerin toplamı
        toplam = 0
        for s in self.listele():
            if s.teslim_edildi_mi():
                toplam += s.toplam_tutar()
        return toplam


class IadeServisi:  # iade talebi aç, onayla, reddet, sil
    def __init__(self, db, siparis_servisi, urun_servisi):
        self.db = db
        self.siparis_servisi = siparis_servisi  # Siparişi kontrol etmek için
        self.urun_servisi = urun_servisi  # Onayda stok geri eklemek için

    def _satirdan(self, satir):
        iade_id, siparis_id, sebep, durum = satir
        return Iade(siparis_id, sebep, durum, iade_id)

    def talep_ac(self, siparis_id, sebep):  # sadece teslim edilene, tek açık talep
        s = self.siparis_servisi.getir(siparis_id)
        if not s.teslim_edildi_mi():
            raise ValueError("Sadece teslim edilmiş siparişe iade açılabilir.")
        for iade in self.listele():
            if iade.siparis_id == siparis_id and iade.durum != "Reddedildi":
                raise ValueError("Bu sipariş için zaten iade talebi var.")
        iade = Iade(siparis_id, sebep)
        iade.iade_id = self.db.iade_ekle(iade.siparis_id, iade.sebep, iade.durum)
        return iade

    def listele(self):
        return [self._satirdan(s) for s in self.db.iadeleri_getir()]

    def getir(self, iade_id):
        satir = self.db.iade_getir(iade_id)
        if satir is None:
            raise ValueError("İade bulunamadı.")
        return self._satirdan(satir)

    def onayla(self, iade_id):  # Onaylanınca siparişteki ürünler stoğa geri döner
        iade = self.getir(iade_id)
        iade.onayla()
        siparis = self.siparis_servisi.getir(iade.siparis_id)
        for kalem in siparis.kalemler:
            urun = self.urun_servisi.getir(kalem.urun_id)
            urun.stok_ekle(kalem.adet)
            self.urun_servisi.stok_kaydet(urun)
        self.db.iade_durum_guncelle(iade_id, iade.durum)
        return iade

    def reddet(self, iade_id):
        iade = self.getir(iade_id)
        iade.reddet()
        self.db.iade_durum_guncelle(iade_id, iade.durum)
        return iade

    def sil(self, iade_id):  # Onaylanmış iade silinemez (stok zaten değişti)
        iade = self.getir(iade_id)
        if iade.durum == "Onaylandı":
            raise ValueError("Onaylanmış iade silinemez.")
        self.db.iade_sil(iade_id)

    def bekleyenler(self):  # Henüz sonuçlanmamış iadeler
        return [i for i in self.listele() if i.durum == "Beklemede"]
