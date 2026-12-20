IF DB_ID('ETicaretDB') IS NULL
    CREATE DATABASE ETicaretDB;
GO

USE ETicaretDB;
GO

DROP TABLE IF EXISTS iadeler;
DROP TABLE IF EXISTS siparis_kalemleri;
DROP TABLE IF EXISTS siparisler;
DROP TABLE IF EXISTS urunler;
DROP TABLE IF EXISTS musteriler;
GO

CREATE TABLE musteriler (
    musteri_id  INT IDENTITY(1,1) PRIMARY KEY,
    ad          NVARCHAR(50)  NOT NULL,
    soyad       NVARCHAR(50)  NOT NULL,
    telefon     VARCHAR(11)   NOT NULL,
    eposta      NVARCHAR(100) NOT NULL,
    adres       NVARCHAR(250) NOT NULL,
    CONSTRAINT UQ_musteriler_telefon UNIQUE (telefon),
    CONSTRAINT UQ_musteriler_eposta  UNIQUE (eposta)
);

CREATE TABLE urunler (
    urun_id  INT IDENTITY(1,1) PRIMARY KEY,
    ad       NVARCHAR(100) NOT NULL,
    fiyat    DECIMAL(10,2) NOT NULL,
    stok     INT           NOT NULL,
    CONSTRAINT CK_urunler_fiyat CHECK (fiyat > 0),
    CONSTRAINT CK_urunler_stok  CHECK (stok >= 0)
);

CREATE TABLE siparisler (
    siparis_id  INT IDENTITY(1,1) PRIMARY KEY,
    musteri_id  INT          NOT NULL,
    tarih       DATE         NOT NULL DEFAULT CAST(GETDATE() AS DATE),
    durum       NVARCHAR(20) NOT NULL,
    CONSTRAINT FK_siparisler_musteriler FOREIGN KEY (musteri_id)
        REFERENCES musteriler(musteri_id),
    CONSTRAINT CK_siparisler_durum
        CHECK (durum IN (N'Hazırlanıyor', N'Kargoda', N'Teslim Edildi'))
);

CREATE TABLE siparis_kalemleri (
    kalem_id     INT IDENTITY(1,1) PRIMARY KEY,
    siparis_id   INT           NOT NULL,
    urun_id      INT           NOT NULL,
    adet         INT           NOT NULL,
    birim_fiyat  DECIMAL(10,2) NOT NULL,
    CONSTRAINT FK_kalemler_siparisler FOREIGN KEY (siparis_id)
        REFERENCES siparisler(siparis_id) ON DELETE CASCADE,
    CONSTRAINT FK_kalemler_urunler FOREIGN KEY (urun_id)
        REFERENCES urunler(urun_id),
    CONSTRAINT CK_kalemler_adet  CHECK (adet > 0),
    CONSTRAINT CK_kalemler_fiyat CHECK (birim_fiyat > 0)
);

CREATE TABLE iadeler (
    iade_id     INT IDENTITY(1,1) PRIMARY KEY,
    siparis_id  INT           NOT NULL,
    sebep       NVARCHAR(250) NOT NULL,
    durum       NVARCHAR(20)  NOT NULL,
    CONSTRAINT FK_iadeler_siparisler FOREIGN KEY (siparis_id)
        REFERENCES siparisler(siparis_id),
    CONSTRAINT CK_iadeler_durum
        CHECK (durum IN (N'Beklemede', N'Onaylandı', N'Reddedildi'))
);
GO

INSERT INTO musteriler (ad, soyad, telefon, eposta, adres) VALUES
(N'Ege',    N'Kaya',    '05321234567', N'ege.kaya@mail.com',      N'Urla, İzmir'),
(N'Zeynep', N'Arslan',  '05439876543', N'zeynep.arslan@mail.com', N'Bornova, İzmir'),
(N'Can',    N'Öztürk',  '05055551122', N'can.ozturk@mail.com',    N'Karşıyaka, İzmir'),
(N'Elif',   N'Demir',   '05367778899', N'elif.demir@mail.com',    N'Çeşme, İzmir'),
(N'Mert',   N'Yıldız',  '05412223344', N'mert.yildiz@mail.com',   N'Balçova, İzmir');

INSERT INTO urunler (ad, fiyat, stok) VALUES
(N'Kablosuz Kulaklık',     899.90, 25),
(N'Akıllı Saat',          2499.00, 10),
(N'Telefon Kılıfı',        149.50, 60),
(N'Powerbank 10000 mAh',   649.00,  4),
(N'USB-C Şarj Kablosu',     99.90, 80),
(N'Bluetooth Hoparlör',   1299.00,  3),
(N'Laptop Çantası',        549.00, 15),
(N'Kablosuz Mouse',        379.00, 30);

INSERT INTO siparisler (musteri_id, tarih, durum) VALUES
(1, '2026-12-01', N'Teslim Edildi'),
(2, '2026-12-05', N'Teslim Edildi'),
(3, '2026-12-10', N'Kargoda'),
(1, '2026-12-14', N'Teslim Edildi'),
(4, '2026-12-18', N'Hazırlanıyor'),
(5, '2026-12-19', N'Hazırlanıyor');

INSERT INTO siparis_kalemleri (siparis_id, urun_id, adet, birim_fiyat) VALUES
(1, 1, 1,  899.90),
(1, 3, 2,  149.50),
(2, 2, 1, 2499.00),
(3, 4, 1,  649.00),
(3, 5, 3,   99.90),
(4, 7, 1,  549.00),
(4, 8, 1,  379.00),
(5, 6, 1, 1299.00),
(6, 3, 1,  149.50),
(6, 5, 2,   99.90);

INSERT INTO iadeler (siparis_id, sebep, durum) VALUES
(2, N'Saatin ekranında çizik vardı',         N'Beklemede'),
(1, N'Kulaklığın sol tarafı ses vermiyor',   N'Reddedildi');
GO

SELECT musteri_id, ad, soyad, telefon, eposta, adres FROM musteriler ORDER BY musteri_id;

SELECT urun_id, ad, fiyat, stok FROM urunler ORDER BY urun_id;
SELECT urun_id, ad, stok FROM urunler WHERE stok <= 5;

SELECT s.siparis_id,
       m.ad + N' ' + m.soyad AS musteri,
       s.tarih,
       s.durum,
       SUM(k.adet * k.birim_fiyat) AS toplam_tutar
FROM siparisler s
JOIN musteriler m        ON m.musteri_id = s.musteri_id
JOIN siparis_kalemleri k ON k.siparis_id = s.siparis_id
GROUP BY s.siparis_id, m.ad, m.soyad, s.tarih, s.durum
ORDER BY s.siparis_id;

SELECT k.urun_id, u.ad, k.adet, k.birim_fiyat, k.adet * k.birim_fiyat AS ara_toplam
FROM siparis_kalemleri k
JOIN urunler u ON u.urun_id = k.urun_id
WHERE k.siparis_id = 1;

SELECT SUM(k.adet * k.birim_fiyat) AS toplam_ciro
FROM siparisler s
JOIN siparis_kalemleri k ON k.siparis_id = s.siparis_id
WHERE s.durum = N'Teslim Edildi';

SELECT COUNT(*) AS siparis_sayisi FROM siparisler WHERE musteri_id = 1;

SELECT i.iade_id, i.siparis_id, m.ad + N' ' + m.soyad AS musteri, i.sebep, i.durum
FROM iadeler i
JOIN siparisler s ON s.siparis_id = i.siparis_id
JOIN musteriler m ON m.musteri_id = s.musteri_id
ORDER BY i.iade_id;
SELECT iade_id, siparis_id, sebep FROM iadeler WHERE durum = N'Beklemede';
