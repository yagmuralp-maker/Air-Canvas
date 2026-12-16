# Air Canvas 2.0

Air Canvas, Python ve OpenCV kullanılarak geliştirilen, kamera aracılığıyla mavi renkli bir nesneyi takip ederek ekranda gerçek zamanlı çizim yapılmasını sağlayan masaüstü uygulamasıdır.

Uygulama, HSV renk uzayında nesne algılama, maske oluşturma, morfolojik işlemler ve kontur merkezi takibi yöntemlerini kullanır.

## Özellikler

- **Gerçek zamanlı nesne takibi:** Kameradan alınan görüntüde mavi nesnenin algılanması ve takip edilmesi.
- **HSV renk kalibrasyonu:** Renk algılama eşiklerinin kaydırma çubuklarıyla ayarlanabilmesi.
- **Maske görüntüleme:** Algılanan renk alanlarının siyah-beyaz maske olarak gösterilmesi.
- **Morfolojik işlemler:** Maske üzerindeki küçük gürültülerin azaltılması için OPEN ve CLOSE işlemlerinin uygulanması.
- **Normal renk paleti:** Farklı renklerle çizim yapabilme.
- **Neon renk paleti:** Parlak ve ışıklı çizim efekti.
- **Silgi:** Çizim alanındaki çizgileri silebilme.
- **Arka plan seçenekleri:** Kamera, beyaz, siyah, pembe ve mavi arka plan seçenekleri.
- **Çizim kontrolü:** Çizimi duraklatma ve yeniden başlatma.
- **Çizim geçmişi:** Geri alma ve ileri alma işlemleri.
- **Kalem boyutu:** Çizgi kalınlığını ayarlayabilme.
- **Görsel kaydetme:** Oluşturulan çizimi PNG formatında kaydedebilme.

## Kullanılan Teknolojiler

- Python
- OpenCV
- NumPy
- Tkinter
- Pillow

## Proje Klasör Yapısı

```text
Air-Canvas/
│
├── screenshots/
│   └── Kaydedilen çizimler
│
├── src/
│   ├── color_detection.py
│   ├── tracking.py
│   ├── drawing.py
│   └── drawing_eski.py
│
├── app.py
├── README.md
├── requirements.txt
└── .gitignore
```

## Kurulum

Projeyi bilgisayarınıza indirin:

```bash
git clone https://github.com/yagmuralp-maker/Air-Canvas.git
```

Proje klasörüne geçin:

```bash
cd Air-Canvas
```

Sanal ortam oluşturun:

```bash
python -m venv .venv
```

Sanal ortamı etkinleştirin (Windows):

```bash
.venv\Scripts\activate
```

Gerekli paketleri yükleyin:

```bash
pip install -r requirements.txt
```

## Çalıştırma

Proje klasöründeyken terminale aşağıdaki komutu yazın:

```bash
python src/drawing.py
```

Uygulamanın çalışması için bilgisayarınızda kamera bulunmalı ve kamera erişimine izin verilmelidir.

## Klavye Kontrolleri

| Tuş | İşlev |
|---|---|
| SPACE | Çizimi duraklat / devam ettir |
| D | Kalem aracını seç |
| E | Silgi aracını seç |
| 1–9 | Normal renkleri seç |
| Q, W, R, T, Y, U, I | Neon renkleri seç |
| S | Çizimi kaydet |
| C | Çizim alanını temizle |
| Z | Geri al |
| X | İleri al |
| [ | Kalem boyutunu küçült |
| ] | Kalem boyutunu büyüt |

Uygulama içerisindeki butonlar aracılığıyla da bu işlemlerin bir kısmı gerçekleştirilebilir.

## Çizimlerin Kaydedilmesi

Kaydedilen çizimler otomatik olarak proje içerisindeki `screenshots/` klasörüne PNG formatında kaydedilir.

## 📸 Proje Ekran Görüntüleri

### HSV Ayarları ve Renk Algılama
![HSV Ayarları](screenshots/Ekran%20görüntüsü%202026-12-16%20153233.png)

### Proje Arayüzü
![Proje Arayüzü](screenshots/Ekran%20görüntüsü%202026-12-16%20153638.png)

### Renk Algılama ve Takip
![Renk Algılama](screenshots/Ekran%20görüntüsü%202026-12-16%20153949.png)

### Çizim Uygulaması
![Çizim Uygulaması](screenshots/Ekran%20görüntüsü%202026-12-16%20154315.png)

## Demo Videosu

Air Canvas 2.0 uygulamasının çalışma videosuna aşağıdaki bağlantıdan ulaşabilirsiniz.

[🎬 Demo Videosunu İzle](demo/AIR%20CANVAS%202.0%202026-12-17%2000-49-47.mp4)

## Geliştirici

Yağmur Alphan

GitHub: https://github.com/yagmuralp-maker
