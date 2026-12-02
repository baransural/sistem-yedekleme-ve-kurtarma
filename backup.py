"""backup.py - Python ile dosya/klasör yedekleme."""
import os
import sys
import shutil
import hashlib
from datetime import datetime

import config


def log_yaz(seviye, mesaj):
    """backup.log dosyasına tarih-saat ile bir satır ekler."""
    os.makedirs(config.LOG_DIR, exist_ok=True)
    zaman = datetime.now().strftime(config.LOG_ZAMAN_FORMATI)
    with open(config.LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"{zaman} [{seviye}] {mesaj}\n")


def sha256_hesapla(dosya_yolu):
    """Bir dosyanın SHA-256 özetini parça parça okuyarak hesaplar."""
    h = hashlib.sha256()
    with open(dosya_yolu, "rb") as f:
        for blok in iter(lambda: f.read(65536), b""):
            h.update(blok)
    return h.hexdigest()


def yedek_al(kaynak):
    """
    Tek bir dosya veya klasörü yedekler.
    Dönüş: (başarılı_mı, mesaj)
    """
    kaynak = os.path.abspath(os.path.expanduser(kaynak))

    # 1) Yol var mı?
    if not os.path.exists(kaynak):
        mesaj = f"Kaynak bulunamadı: {kaynak}"
        log_yaz("ERROR", mesaj)
        return False, mesaj

    # 2) Okuma izni var mı?
    if not os.access(kaynak, os.R_OK):
        mesaj = f"Okuma izni yok: {kaynak}"
        log_yaz("ERROR", mesaj)
        return False, mesaj

    os.makedirs(config.BACKUP_DIR, exist_ok=True)

    ad = os.path.basename(kaynak)
    ust_klasor = os.path.dirname(kaynak)
    zaman = datetime.now().strftime(config.DOSYA_ZAMAN_FORMATI)
    taban = os.path.join(config.BACKUP_DIR, f"{ad}_{zaman}")

    try:
        # 3) Arşivi oluştur (uzantıyı .tar.gz olarak kendisi ekler)
        arsiv = shutil.make_archive(taban, "gztar", root_dir=ust_klasor, base_dir=ad)
        arsiv_adi = os.path.basename(arsiv)

        # 4) SHA-256 özetini kaydet (sha256sum -c ile uyumlu biçimde)
        ozet = sha256_hesapla(arsiv)
        with open(arsiv + ".sha256", "w", encoding="utf-8") as f:
            f.write(f"{ozet}  {arsiv_adi}\n")

        boyut = os.path.getsize(arsiv)
        mesaj = f"Yedek alındı: {kaynak} -> {arsiv_adi} ({boyut} bayt)"
        log_yaz("SUCCESS", mesaj)
        return True, mesaj

    except (OSError, shutil.Error) as hata:
        # Yarım kalan arşivi temizle
        yarim = taban + ".tar.gz"
        if os.path.exists(yarim):
            os.remove(yarim)
        mesaj = f"Yedekleme başarısız: {kaynak} ({hata})"
        log_yaz("ERROR", mesaj)
        return False, mesaj


def coklu_yedek_al(kaynaklar):
    """Birden fazla yolu sırayla yedekler. Başarısız sayısını döndürür."""
    hata_sayisi = 0
    for kaynak in kaynaklar:
        basarili, mesaj = yedek_al(kaynak)
        print(("BAŞARILI: " if basarili else "HATA: ") + mesaj)
        if not basarili:
            hata_sayisi += 1
    return hata_sayisi


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Kullanım: python3 {sys.argv[0]} <klasör1> [klasör2] ...")
        sys.exit(1)

    hatalar = coklu_yedek_al(sys.argv[1:])
    if hatalar == 0:
        print("Tüm yedekleme işlemleri tamamlandı.")
        sys.exit(0)
    print(f"{hatalar} işlem başarısız oldu. Detay: {config.LOG_FILE}")
    sys.exit(1)
