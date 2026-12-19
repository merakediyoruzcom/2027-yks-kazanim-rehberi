# 2027 YKS (TYT – AYT – YDT) Kazanım Rehberi, Kapsam Kısıtları ve İnteraktif Sunum

> **Kaynak:** MEB Talim ve Terbiye Kurulu Başkanlığı — *ÖSYM Tarafından 2027 Yılında Gerçekleştirilecek TYT, AYT ve YDT Sınavlarına Esas Derslere Ait Kazanım ve Açıklamalar* (556 sayfa, 17 Aralık 2026).

Bu depo, 556 sayfalık resmi 2027 YKS kılavuzunun tüm 18 dersini yapısal veriye dönüştürür, **228 resmi kapsam dışı / sınır kuralını** ayıklar, 24 haftalık çalışma planı sunar ve tek dosyalık **Prezi tarzı Semantic Zoom** interaktif web sunumu içerir.

## İçindekiler

- **[01_tum_dersler_konu_ve_kazanim_ozeti.md](./01_tum_dersler_konu_ve_kazanim_ozeti.md)** — 18 ders, sayfa aralıkları, ünite dökümü ve 1.423 ayrıştırılmış kazanım özeti
- **[02_sinav_kapsami_kisitlari.md](./02_sinav_kapsami_kisitlari.md)** — *"yer verilmez, girilmez, dâhil değildir, sınırlıdır, en fazla, sadece"* ifadeleriyle tespit edilen 228 kapsam kısıtı (Fizik: 97, Matematik: 38, Kimya: 37, Biyoloji: 34 vb.)
- **[03_konu_takip_listesi_ve_calisma_plani.md](./03_konu_takip_listesi_ve_calisma_plani.md)** — TYT, AYT (SAY / EA / SÖZ) ve YDT için işaretlenebilir konu takip listesi ve 24 haftalık yol haritası
- **[2027_yks_prezi_sunum.html](./2027_yks_prezi_sunum.html)** *(ve `index.html`)* — 3 katmanlı Semantic Zoom interaktif sunum (`←`, `→`, `Space`, `ESC` destekli)
- **`data/`** — Excel uyumlu CSV (`UTF-8 BOM`) ve JSON veri setleri:
  - `data/yks_2027_kazanimlar.csv` / `.json` (1.423 kayıt)
  - `data/yks_2027_kisitlar.csv` / `.json` (228 kayıt)
  - `data/yks_2027_ozet.json` (18 ders üst verisi)
- **`scripts/`** — Tekrar çalıştırılabilir Python ayrıştırma ve rapor üretim betikleri (`parse_yks_pdf.py`, `generate_reports.py`)

## Not
- Orijinal PDF'teki **Arapça (s. 355–475)** bölümü eski tip gömülü font kodlaması kullandığından otomatik metin çıkarımı sınırlıdır; Arapça detayları için orijinal MEB PDF'i incelenmelidir.
