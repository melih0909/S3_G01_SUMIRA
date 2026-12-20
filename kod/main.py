# main.py
# Programın başlangıç noktası: veritabanını ve servisleri kurar, arayüzü açar.

from veritabani import VeriTabani  # Melih'in dosyası
from servisler import MusteriServisi, UrunServisi, SiparisServisi, IadeServisi
from arayuz import AnaPencere  # GUI dosyası


def main():
    db = VeriTabani()  # veritabanı bağlantısı
    urun_s = UrunServisi(db)
    siparis_s = SiparisServisi(db, urun_s)  # stok için ürün servisini kullanır
    iade_s = IadeServisi(db, siparis_s, urun_s)
    musteri_s = MusteriServisi(db)

    pencere = AnaPencere(musteri_s, urun_s, siparis_s, iade_s)  # servisler arayüze verilir
    pencere.mainloop()  # pencereyi açık tutar


if __name__ == "__main__":  # dosya doğrudan çalıştırılınca main() başlar
    main()
