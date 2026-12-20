# arayuz.py - Uygulamanın görünen kısmı (Tkinter)
# Pencerede 5 sekme var: Müşteriler, Ürünler, Siparişler, İadeler ve Özet
# Arayüz kendisi veri kaydetmez, sadece servislerin metotlarını çağırıyor
# Akış: buton -> servis metodu -> veritabanı -> sonuç tabloya yazılır
# Ortak kodlar Sekme sınıfında, diğer sekmeler ondan kalıtım alır
# Hatalar calistir() adlı fonksiyonun içinde try/except ile yakalanıp uyarı olarak gösterilir


import tkinter as tk  # pencere ve temel bileşenler
from tkinter import ttk, messagebox  # modern bileşenler ve uyarı pencereleri


class Sekme(ttk.Frame):  # tüm sekmelerin ortak yardımcıları
    def __init__(self, ust):
        super().__init__(ust, padding=10)  # kenarlardan 10 piksel boşluk

    def tablo_olustur(self, sutunlar, genislikler):  # liste tablosu (Treeview) kurar
        cerceve = ttk.Frame(self)
        cerceve.pack(fill="both", expand=True, pady=(10, 0))
        tablo = ttk.Treeview(cerceve, columns=sutunlar, show="headings", height=12)  # tabloların 12 satır görünürmesi için
        for sutun, genislik in zip(sutunlar, genislikler):  # her sütuna başlık ve genişlik ekleniyor
            tablo.heading(sutun, text=sutun)
            tablo.column(sutun, width=genislik, anchor="w")
        kaydirma = ttk.Scrollbar(cerceve, orient="vertical", command=tablo.yview)  # dikey kaydırma çubuğu
        tablo.configure(yscrollcommand=kaydirma.set)
        tablo.pack(side="left", fill="both", expand=True)
        kaydirma.pack(side="right", fill="y")
        return tablo

    def tabloyu_doldur(self, tablo, satirlar):  # tabloyu temizleyip yeniden doldurur
        tablo.delete(*tablo.get_children())  # eski satırları siler
        for satir in satirlar:
            tablo.insert("", "end", values=satir)

    def secili_id(self, tablo):  # seçili satırın ilk sütunu (id)
        secim = tablo.selection()
        if not secim:
            raise ValueError("Önce listeden bir kayıt seçin.")
        return int(tablo.item(secim[0])["values"][0])  # ilk sütun id

    def calistir(self, islem, basari_mesaji=None):  # işlemi dener, hatayı kullanıcıya gösterir
        try:
            islem()  # gönderilen işlemi çalıştırır
            if basari_mesaji:
                messagebox.showinfo("Başarılı", basari_mesaji)
            self.yenile()  # listeyi günceller
        except ValueError as hata:  # doğrulama / iş kuralı hataları
            messagebox.showwarning("Uyarı", str(hata))
        except Exception as hata:  # beklenmeyen hatalar (veritabanı vb.)
            messagebox.showerror("Hata", "Beklenmeyen hata: " + str(hata))

    def yenile(self):  # her sekme kendi içinde yeniden yazar
        pass


class FormSekmesi(Sekme):  # etiket ve giriş kutusu olan formlar için
    def form_olustur(self, alanlar):  # alan listesinden form kurar
        form = ttk.Frame(self)
        form.pack(fill="x")
        self.girisler = {}  # alan adı -> giriş kutusu
        for i, alan in enumerate(alanlar):
            ttk.Label(form, text=alan + ":").grid(row=i // 3, column=(i % 3) * 2, sticky="w", padx=5, pady=4)
            giris = ttk.Entry(form, width=25)
            giris.grid(row=i // 3, column=(i % 3) * 2 + 1, padx=5, pady=4)
            self.girisler[alan] = giris

    def deger(self, alan):  # giriş kutusundaki yazı
        return self.girisler[alan].get()

    def formu_doldur(self, degerler):  # seçili kaydı forma yazar
        for alan, deger in zip(self.girisler, degerler):
            self.girisler[alan].delete(0, "end")
            self.girisler[alan].insert(0, str(deger))

    def formu_temizle(self):  # tüm kutuları boşaltır
        for giris in self.girisler.values():
            giris.delete(0, "end")


class MusteriSekmesi(FormSekmesi):  # müşteri ekranı
    def __init__(self, ust, musteri_s):
        super().__init__(ust)
        self.musteri_s = musteri_s  # müşteri servisi

        self.form_olustur(["Ad", "Soyad", "Telefon", "E-posta", "Adres"])

        butonlar = ttk.Frame(self)  # butonların satırı
        butonlar.pack(fill="x", pady=(8, 0))
        ttk.Button(butonlar, text="Ekle", command=self.ekle).pack(side="left", padx=3)
        ttk.Button(butonlar, text="Güncelle", command=self.guncelle).pack(side="left", padx=3)
        ttk.Button(butonlar, text="Sil", command=self.sil).pack(side="left", padx=3)
        ttk.Button(butonlar, text="Temizle", command=self.formu_temizle).pack(side="left", padx=3)

        ttk.Label(butonlar, text="Ara:").pack(side="left", padx=(30, 3))
        self.arama = ttk.Entry(butonlar, width=25)
        self.arama.pack(side="left")
        self.arama.bind("<KeyRelease>", lambda e: self.yenile())  # yazdıkça arar

        self.tablo = self.tablo_olustur(
            ("ID", "Ad", "Soyad", "Telefon", "E-posta", "Adres"), (40, 110, 110, 110, 180, 220))
        self.tablo.bind("<<TreeviewSelect>>", self.secildi)  # seçince forma yaz

    def bilgiler(self):  # formdaki 5 alan
        return (self.deger("Ad"), self.deger("Soyad"), self.deger("Telefon"),
                self.deger("E-posta"), self.deger("Adres"))

    def ekle(self):  # formdaki bilgilerle yeni müşteri
        self.calistir(lambda: self.musteri_s.ekle(*self.bilgiler()), "Müşteri eklendi.")

    def guncelle(self):  # seçili müşteriyi formdaki bilgilerle günceller
        self.calistir(lambda: self.musteri_s.guncelle(self.secili_id(self.tablo), *self.bilgiler()),
                      "Müşteri güncellendi.")

    def sil(self):  # onay alıp siler
        if messagebox.askyesno("Onay", "Seçili müşteri silinsin mi?"):
            self.calistir(lambda: self.musteri_s.sil(self.secili_id(self.tablo)), "Müşteri silindi.")

    def secildi(self, olay):  # bilgiler servisten alınır (tablo 0 ile başlayan telefonu sayıya çeviriyor)
        secim = self.tablo.selection()
        if secim:
            m = self.musteri_s.getir(self.secili_id(self.tablo))
            self.formu_doldur((m.ad, m.soyad, m.telefon, m.eposta, m.adres))

    def yenile(self):
        musteriler = self.musteri_s.ara(self.arama.get())  # arama boşsa hepsi gelir
        self.tabloyu_doldur(self.tablo, [(m.musteri_id, m.ad, m.soyad, m.telefon, m.eposta, m.adres)
                                         for m in musteriler])


class UrunSekmesi(FormSekmesi):  # ürün ekranı
    def __init__(self, ust, urun_s):
        super().__init__(ust)
        self.urun_s = urun_s

        self.form_olustur(["Ürün Adı", "Fiyat", "Stok"])

        butonlar = ttk.Frame(self)
        butonlar.pack(fill="x", pady=(8, 0))
        ttk.Button(butonlar, text="Ekle", command=self.ekle).pack(side="left", padx=3)
        ttk.Button(butonlar, text="Güncelle", command=self.guncelle).pack(side="left", padx=3)
        ttk.Button(butonlar, text="Sil", command=self.sil).pack(side="left", padx=3)
        ttk.Button(butonlar, text="Temizle", command=self.formu_temizle).pack(side="left", padx=3)

        self.tablo = self.tablo_olustur(("ID", "Ürün Adı", "Fiyat", "Stok"), (40, 250, 100, 80))
        self.tablo.bind("<<TreeviewSelect>>", self.secildi)

    def bilgiler(self):  # fiyat ve stoğu sayıya çevirir
        try:
            return self.deger("Ürün Adı"), float(self.deger("Fiyat")), int(self.deger("Stok"))
        except ValueError:  # sayı girilmediyse anlaşılır mesaj
            raise ValueError("Fiyat ve stok sayı olmalı.")

    def ekle(self):  # yeni ürün
        self.calistir(lambda: self.urun_s.ekle(*self.bilgiler()), "Ürün eklendi.")

    def guncelle(self):  # seçili ürünü günceller
        self.calistir(lambda: self.urun_s.guncelle(self.secili_id(self.tablo), *self.bilgiler()),
                      "Ürün güncellendi.")

    def sil(self):  # onay alıp siler
        if messagebox.askyesno("Onay", "Seçili ürün silinsin mi?"):
            self.calistir(lambda: self.urun_s.sil(self.secili_id(self.tablo)), "Ürün silindi.")

    def secildi(self, olay):  # seçili ürünü forma yazar
        secim = self.tablo.selection()
        if secim:
            self.formu_doldur(self.tablo.item(secim[0])["values"][1:])  # id hariç sütunlar

    def yenile(self):
        self.tabloyu_doldur(self.tablo, [(u.urun_id, u.ad, f"{u.fiyat:.2f}", u.stok)  # fiyat 2 basamak
                                         for u in self.urun_s.listele()])


class SiparisSekmesi(Sekme):  # sipariş ekranı
    def __init__(self, ust, musteri_s, urun_s, siparis_s):
        super().__init__(ust)
        self.musteri_s = musteri_s
        self.urun_s = urun_s
        self.siparis_s = siparis_s
        self.sepet = []  # [(urun_id, adet), ...]

        ust_kisim = ttk.Frame(self)
        ust_kisim.pack(fill="x")

        ttk.Label(ust_kisim, text="Müşteri:").grid(row=0, column=0, sticky="w", padx=5, pady=4)
        self.musteri_kutu = ttk.Combobox(ust_kisim, width=30, state="readonly")  # sadece listeden seçilir
        self.musteri_kutu.grid(row=0, column=1, padx=5)

        ttk.Label(ust_kisim, text="Ürün:").grid(row=1, column=0, sticky="w", padx=5, pady=4)
        self.urun_kutu = ttk.Combobox(ust_kisim, width=30, state="readonly")
        self.urun_kutu.grid(row=1, column=1, padx=5)

        ttk.Label(ust_kisim, text="Adet:").grid(row=1, column=2, sticky="w", padx=5)
        self.adet = ttk.Spinbox(ust_kisim, from_=1, to=999, width=6)  # oklarla adet seçimi
        self.adet.set(1)
        self.adet.grid(row=1, column=3, padx=5)

        ttk.Button(ust_kisim, text="Sepete Ekle", command=self.sepete_ekle).grid(row=1, column=4, padx=5)
        ttk.Button(ust_kisim, text="Sepeti Boşalt", command=self.sepeti_bosalt).grid(row=1, column=5, padx=5)

        self.sepet_liste = tk.Listbox(ust_kisim, height=4, width=60)  # sepetteki ürünler görünür
        self.sepet_liste.grid(row=2, column=0, columnspan=6, sticky="we", padx=5, pady=4)

        butonlar = ttk.Frame(self)
        butonlar.pack(fill="x", pady=(4, 0))
        ttk.Button(butonlar, text="Siparişi Oluştur", command=self.olustur).pack(side="left", padx=3)
        ttk.Button(butonlar, text="Durumu İlerlet", command=self.ilerlet).pack(side="left", padx=3)
        ttk.Button(butonlar, text="Siparişi İptal Et", command=self.iptal).pack(side="left", padx=3)

        self.tablo = self.tablo_olustur(("ID", "Müşteri", "Tarih", "Durum", "Tutar"),
                                        (40, 200, 100, 120, 100))

    def id_al(self, kutu, mesaj):  # "3 - Ege Kaya" -> 3
        if not kutu.get():
            raise ValueError(mesaj)
        return int(kutu.get().split(" - ")[0])

    def sepete_ekle(self):  # seçili ürünü adetiyle sepete ekler
        try:
            urun_id = self.id_al(self.urun_kutu, "Ürün seçin.")
            adet = int(self.adet.get())
            if adet <= 0:
                raise ValueError("Adet en az 1 olmalı.")
            self.sepet.append((urun_id, adet))
            self.sepet_liste.insert("end", self.urun_kutu.get() + "  x" + str(adet))
        except ValueError as hata:
            messagebox.showwarning("Uyarı", str(hata))

    def sepeti_bosalt(self):  # sepeti ve listesini temizler
        self.sepet = []
        self.sepet_liste.delete(0, "end")

    def olustur(self):  # sepetten sipariş oluşturur
        def islem():
            musteri_id = self.id_al(self.musteri_kutu, "Müşteri seçin.")
            self.siparis_s.olustur(musteri_id, self.sepet)
            self.sepeti_bosalt()  # başarılıysa sepet temizlenir
        self.calistir(islem, "Sipariş oluşturuldu.")

    def ilerlet(self):  # seçili siparişin durumunu bir ileri alır
        self.calistir(lambda: self.siparis_s.durum_ilerlet(self.secili_id(self.tablo)), "Durum güncellendi.")

    def iptal(self):  # onay alıp siparişi iptal eder
        if messagebox.askyesno("Onay", "Seçili sipariş iptal edilsin mi?"):
            self.calistir(lambda: self.siparis_s.sil(self.secili_id(self.tablo)), "Sipariş iptal edildi.")

    def yenile(self):
        musteriler = {m.musteri_id: m.tam_ad() for m in self.musteri_s.listele()}  # id -> ad sözlüğü
        self.musteri_kutu["values"] = [f"{i} - {ad}" for i, ad in musteriler.items()]
        self.urun_kutu["values"] = [f"{u.urun_id} - {u.ad} (stok: {u.stok})" for u in self.urun_s.listele()]
        self.tabloyu_doldur(self.tablo, [(s.siparis_id, musteriler.get(s.musteri_id, "?"), s.tarih,
                                          s.durum, f"{s.toplam_tutar():.2f}")
                                         for s in self.siparis_s.listele()])


class IadeSekmesi(Sekme):  # iade ekranı
    def __init__(self, ust, siparis_s, iade_s):
        super().__init__(ust)
        self.siparis_s = siparis_s
        self.iade_s = iade_s

        form = ttk.Frame(self)
        form.pack(fill="x")
        ttk.Label(form, text="Sipariş (teslim edilen):").grid(row=0, column=0, sticky="w", padx=5, pady=4)
        self.siparis_kutu = ttk.Combobox(form, width=25, state="readonly")
        self.siparis_kutu.grid(row=0, column=1, padx=5)
        ttk.Label(form, text="Sebep:").grid(row=0, column=2, sticky="w", padx=5)
        self.sebep = ttk.Entry(form, width=40)
        self.sebep.grid(row=0, column=3, padx=5)

        butonlar = ttk.Frame(self)
        butonlar.pack(fill="x", pady=(8, 0))
        ttk.Button(butonlar, text="İade Talebi Aç", command=self.talep_ac).pack(side="left", padx=3)
        ttk.Button(butonlar, text="Onayla", command=self.onayla).pack(side="left", padx=3)
        ttk.Button(butonlar, text="Reddet", command=self.reddet).pack(side="left", padx=3)
        ttk.Button(butonlar, text="Sil", command=self.sil).pack(side="left", padx=3)

        self.tablo = self.tablo_olustur(("ID", "Sipariş ID", "Sebep", "Durum"), (40, 90, 350, 110))

    def talep_ac(self):  # seçili siparişe iade talebi açar
        def islem():
            if not self.siparis_kutu.get():
                raise ValueError("Sipariş seçin.")
            siparis_id = int(self.siparis_kutu.get().split(" - ")[0])
            self.iade_s.talep_ac(siparis_id, self.sebep.get())
            self.sebep.delete(0, "end")
        self.calistir(islem, "İade talebi açıldı.")

    def onayla(self):  # seçili iadeyi onaylar
        self.calistir(lambda: self.iade_s.onayla(self.secili_id(self.tablo)), "İade onaylandı, stok güncellendi.")

    def reddet(self):  # seçili iadeyi reddeder
        self.calistir(lambda: self.iade_s.reddet(self.secili_id(self.tablo)), "İade reddedildi.")

    def sil(self):  # onay alıp iade kaydını siler
        if messagebox.askyesno("Onay", "Seçili iade kaydı silinsin mi?"):
            self.calistir(lambda: self.iade_s.sil(self.secili_id(self.tablo)), "İade silindi.")

    def yenile(self):
        self.siparis_kutu["values"] = [f"{s.siparis_id} - {s.tarih}" for s in self.siparis_s.listele()  # sadece teslim edilenler
                                       if s.teslim_edildi_mi()]
        self.tabloyu_doldur(self.tablo, [(i.iade_id, i.siparis_id, i.sebep, i.durum)
                                         for i in self.iade_s.listele()])


class OzetSekmesi(Sekme):  # rapor ekranı
    def __init__(self, ust, urun_s, siparis_s, iade_s):
        super().__init__(ust)
        self.urun_s = urun_s
        self.siparis_s = siparis_s
        self.iade_s = iade_s

        self.ciro = ttk.Label(self, font=("Segoe UI", 12, "bold"))  # metni yenile() yazar
        self.ciro.pack(anchor="w", pady=4)
        self.bekleyen = ttk.Label(self, font=("Segoe UI", 11))
        self.bekleyen.pack(anchor="w", pady=4)
        ttk.Label(self, text="Stoğu azalan ürünler (5 ve altı):", font=("Segoe UI", 11)).pack(anchor="w", pady=(12, 0))
        self.tablo = self.tablo_olustur(("ID", "Ürün", "Stok"), (40, 250, 80))

    def yenile(self):
        self.ciro.config(text=f"Toplam ciro (teslim edilen): {self.siparis_s.toplam_ciro():.2f} TL")
        self.bekleyen.config(text=f"Bekleyen iade talebi: {len(self.iade_s.bekleyenler())}")
        self.tabloyu_doldur(self.tablo, [(u.urun_id, u.ad, u.stok) for u in self.urun_s.az_kalanlar()])


class AnaPencere(tk.Tk):  # uygulamanın ana penceresi (tk.Tk'den kalıtım)
    def __init__(self, musteri_s, urun_s, siparis_s, iade_s):
        super().__init__()
        self.title("E-Ticaret Operasyon ve Müşteri Yönetim Sistemi")
        self.geometry("900x600")  # pencere boyutu

        self.defter = ttk.Notebook(self)  # sekmeli yapı
        self.defter.pack(fill="both", expand=True, padx=8, pady=8)

        self.sekmeler = [
            (MusteriSekmesi(self.defter, musteri_s), "Müşteriler"),
            (UrunSekmesi(self.defter, urun_s), "Ürünler"),
            (SiparisSekmesi(self.defter, musteri_s, urun_s, siparis_s), "Siparişler"),
            (IadeSekmesi(self.defter, siparis_s, iade_s), "İadeler"),
            (OzetSekmesi(self.defter, urun_s, siparis_s, iade_s), "Özet"),
        ]
        for sekme, baslik in self.sekmeler:
            self.defter.add(sekme, text=baslik)

        self.defter.bind("<<NotebookTabChanged>>", self.sekme_degisti)  # sekme açılınca güncelle

    def sekme_degisti(self, olay):  # açılan sekmenin listesini yeniler
        sira = self.defter.index(self.defter.select())
        self.sekmeler[sira][0].yenile()