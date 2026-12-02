# 🛡️ Sistem Kurtarma ve Yedekleme Uygulaması

Linux sistemlerinde dosya ve klasörlerin güvenli şekilde yedeklenmesini, yedeklerin bütünlüğünün kontrol edilmesini ve gerektiğinde geri yüklenmesini sağlayan Python ve Bash tabanlı bir uygulama.

Proje; terminal menüsü, web arayüzü ve otomatik yedekleme desteği sunar.

## ✨ Özellikler

- **Dosya ve klasör yedekleme:** Dosya ve klasörleri `.tar.gz` formatında arşivleme.
- **SHA-256 doğrulama:** Yedek dosyalarının bütünlüğünü kontrol etme.
- **Geri yükleme:** Alınan yedekleri istenilen hedef klasöre çıkarma.
- **Web arayüzü:** Yedekleri görüntüleme, yeni yedek oluşturma ve geri yükleme.
- **REST API:** FastAPI ile uygulama işlevlerine erişim.
- **Otomatik yedekleme:** Cron ile zamanlanmış yedekleme.
- **Log sistemi:** İşlem geçmişini ve hata kayıtlarını tutma.
- **Sistem profili yedekleme:** Seçili kullanıcı ayarlarını, crontab ve sistem bilgilerini yedekleme.
- **Otomatik testler:** Python unittest ile temel işlevleri test etme.

## 🧰 Kullanılan Teknolojiler

| Teknoloji | Kullanım |
|---|---|
| Python | Yedekleme ve geri yükleme işlemleri |
| Bash | Komut satırı yedekleme betiği |
| FastAPI | REST API |
| Uvicorn | API sunucusu |
| HTML / CSS / JavaScript | Web arayüzü |
| SHA-256 | Dosya bütünlüğü kontrolü |
| Cron | Otomatik görev zamanlama |
| unittest | Otomatik testler |
| Linux | Çalışma ortamı |

## 📁 Proje Yapısı

```text
backup-project/
│
├── api.py                 # FastAPI uygulaması
├── backup.py              # Python yedekleme modülü
├── backup.sh              # Bash yedekleme betiği
├── restore.py             # Geri yükleme modülü
├── sistem.py              # Sistem profili yedekleme
├── config.py              # Ortak yapılandırmalar
├── menu.py                # Terminal menüsü
│
├── static/
│   └── index.html         # Web arayüzü
│
├── test/
│   └── test_backup.py    # Otomatik testler
│
├── backups/               # Oluşturulan yedekler
├── logs/                  # İşlem kayıtları
└── restores/              # Geri yüklenen dosyalar
```

## ⚙️ Kurulum

### 1. Depoyu klonlayın

```bash
git clone https://github.com/baransural/sistem-yedekleme-ve-kurtarma.git
cd sistem-yedekleme-ve-kurtarma
```

### 2. Python sanal ortamını oluşturun

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Gerekli paketleri yükleyin

```bash
pip install fastapi uvicorn
```

### 4. Test klasörünü oluşturun

Web arayüzündeki örnek yedekleme işlemi için:

```bash
mkdir -p ~/test_data/belgeler
```

İçine örnek dosyalar ekleyebilirsiniz.

## 🚀 Kullanım

### Web arayüzünü başlatma

Proje klasöründe sanal ortam aktifken:

```bash
uvicorn api:app --reload
```

Tarayıcıdan aşağıdaki adresi açın:

```text
http://127.0.0.1:8000
```

API dokümantasyonu:

```text
http://127.0.0.1:8000/docs
```

### Terminal menüsü

```bash
python3 menu.py
```

### Python ile yedekleme

```bash
python3 backup.py ~/Belgeler
```

Birden fazla klasör de yedeklenebilir:

```bash
python3 backup.py ~/Belgeler ~/Masaustu
```

### Bash ile yedekleme

```bash
./backup.sh ~/Belgeler
```

### Geri yükleme

Etkileşimli menü:

```bash
python3 restore.py
```

Doğrudan geri yükleme:

```bash
python3 restore.py YEDEK_ADI.tar.gz ~/geri_yuklenen
```

## 🔄 Otomatik Yedekleme (Cron)

Linux Cron servisi kullanılarak belirli zamanlarda otomatik yedekleme yapılabilir.

Örnek olarak her gün saat 02.00'de yedekleme:

```cron
0 2 * * * /PROJE/YOLU/backup.sh /YEDEK/KAYNAK/YOLU
```

Cron görevlerini düzenlemek için:

```bash
crontab -e
```

Mevcut görevleri görüntülemek için:

```bash
crontab -l
```

Yukarıdaki zamanlama örnektir. Kendi sisteminizde proje ve kaynak klasör yollarını düzenlemeniz gerekir.

## 🔐 Güvenlik

- Yedekleme sırasında orijinal dosyalar silinmez.
- Yedekler SHA-256 algoritmasıyla doğrulanır.
- Bütünlük kontrolünden geçemeyen yedekler geri yüklenmez.
- Arşiv içindeki güvensiz dosya yolları kontrol edilir.
- Geri yükleme sırasında mevcut dosyaların üzerine yazılması için onay istenir.

## 🧪 Testler

Otomatik testleri çalıştırmak için:

```bash
python3 -m unittest discover -s test -v
```

Proje geliştirme sürecinde 9 otomatik test başarıyla tamamlanmıştır.

## 👨‍💻 Geliştirici

**Baran Sural**

GitHub: [@baransural](https://github.com/baransural)

Proje: [Sistem Kurtarma ve Yedekleme](https://github.com/baransural/sistem-yedekleme-ve-kurtarma)

---

Bu proje, Linux işletim sistemlerinde yedekleme, dosya bütünlüğü ve sistem kurtarma konularını uygulamalı olarak geliştirmek amacıyla hazırlanmıştır.
