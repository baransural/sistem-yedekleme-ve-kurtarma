"""restore.py - Yedeklerden geri yükleme."""
import os
import sys
import tarfile
from datetime import datetime

import config
from backup import log_yaz, sha256_hesapla


def yedekleri_listele():
    """backups/ içindeki .tar.gz yedeklerini eskiden yeniye sıralı döndürür."""
    if not os.path.isdir(config.BACKUP_DIR):
        return []
    adlar = [a for a in os.listdir(config.BACKUP_DIR) if a.endswith(".tar.gz")]
    return sorted(adlar, key=lambda a: os.path.getmtime(os.path.join(config.BACKUP_DIR, a)))


def ozet_dogrula(arsiv):
    """
    Yedeğin SHA-256 özetini .sha256 dosyasıyla karşılaştırır.
    Dönüş: True (uyuşuyor), False (uyuşmuyor), None (özet dosyası yok)
    """
    ozet_dosyasi = arsiv + ".sha256"
    if not os.path.exists(ozet_dosyasi):
        return None
    with open(ozet_dosyasi, encoding="utf-8") as f:
        parcalar = f.read().split()
    if not parcalar:
        return False
    return sha256_hesapla(arsiv) == parcalar[0]


def evet_mi(soru):
    """Kullanıcıdan e/h cevabı alır. Sadece 'e' evet sayılır."""
    return input(soru).strip().lower() == "e"


def geri_yukle(arsiv_adi, hedef):
    """
    Seçilen yedeği hedef klasöre açar.
    Dönüş: (başarılı_mı, mesaj)
    """
    arsiv = os.path.join(config.BACKUP_DIR, os.path.basename(arsiv_adi))
    hedef = os.path.abspath(os.path.expanduser(hedef))

    # 1) Yedek dosyası var mı?
    if not os.path.isfile(arsiv):
        mesaj = f"Yedek bulunamadı: {arsiv}"
        log_yaz("ERROR", "Geri yükleme başarısız. " + mesaj)
        return False, mesaj

    # 2) Bütünlük kontrolü (SHA-256)
    sonuc = ozet_dogrula(arsiv)
    if sonuc is False:
        mesaj = f"SHA-256 özeti uyuşmuyor, yedek bozulmuş olabilir: {arsiv_adi}"
        log_yaz("ERROR", "Geri yükleme başarısız. " + mesaj)
        return False, mesaj
    if sonuc is None:
        print("UYARI: Bu yedeğin .sha256 dosyası yok, bütünlük doğrulanamadı.")
        if not evet_mi("Yine de devam edilsin mi? (e/h): "):
            mesaj = "Geri yükleme kullanıcı tarafından iptal edildi."
            log_yaz("CANCELLED", f"{mesaj} Yedek: {arsiv_adi}")
            return False, mesaj

    try:
        with tarfile.open(arsiv, "r:gz") as tar:
            uyeler = tar.getmembers()

            # 3) Güvenlik: arşiv içindeki yol hedef klasörün dışına çıkmasın
            for u in uyeler:
                tam = os.path.abspath(os.path.join(hedef, u.name))
                if tam != hedef and not tam.startswith(hedef + os.sep):
                    mesaj = f"Güvensiz yol bulundu, işlem durduruldu: {u.name}"
                    log_yaz("ERROR", "Geri yükleme başarısız. " + mesaj)
                    return False, mesaj

            # 4) Üzerine yazılacak dosyalar var mı?
            cakisanlar = [
                u.name for u in uyeler
                if not u.isdir() and os.path.lexists(os.path.join(hedef, u.name))
            ]
            if cakisanlar:
                print("UYARI: Hedefte şu dosyalar zaten var ve üzerine yazılacak:")
                for ad in cakisanlar:
                    print("  -", ad)
                if not evet_mi("Üzerine yazılsın mı? (e/h): "):
                    mesaj = "Geri yükleme kullanıcı tarafından iptal edildi."
                    log_yaz("CANCELLED", f"{mesaj} Yedek: {arsiv_adi}")
                    return False, mesaj

            # 5) Dosyaları aç
            os.makedirs(hedef, exist_ok=True)
            if hasattr(tarfile, "data_filter"):
                tar.extractall(hedef, filter="data")
            else:
                tar.extractall(hedef)

        mesaj = f"Geri yüklendi: {arsiv_adi} -> {hedef}"
        log_yaz("RESTORE", mesaj)
        return True, mesaj

    except (OSError, tarfile.TarError) as hata:
        mesaj = f"Geri yükleme başarısız: {arsiv_adi} ({hata})"
        log_yaz("ERROR", mesaj)
        return False, mesaj


def etkilesimli_geri_yukle():
    """Yedekleri listeler, kullanıcıya seçtirip geri yükler."""
    yedekler = yedekleri_listele()
    if not yedekler:
        print("Henüz hiç yedek yok.")
        return False

    print("\nMevcut yedekler:")
    for i, ad in enumerate(yedekler, start=1):
        yol = os.path.join(config.BACKUP_DIR, ad)
        tarih = datetime.fromtimestamp(os.path.getmtime(yol)).strftime("%d.%m.%Y %H:%M:%S")
        print(f"  {i}) {ad}  [{tarih}, {os.path.getsize(yol)} bayt]")

    secim = input("\nGeri yüklenecek yedeğin numarası (boş = iptal): ").strip()
    if not secim:
        print("İptal edildi.")
        return False
    if not secim.isdigit() or not (1 <= int(secim) <= len(yedekler)):
        print("HATA: Geçersiz numara.")
        return False

    varsayilan = os.path.expanduser("~/geri_yuklenen")
    hedef = input(f"Hedef klasör [{varsayilan}]: ").strip() or varsayilan

    basarili, mesaj = geri_yukle(yedekler[int(secim) - 1], hedef)
    print(("BAŞARILI: " if basarili else "HATA: ") + mesaj)
    return basarili


if __name__ == "__main__":
    if len(sys.argv) == 3:
        # Doğrudan kullanım: python3 restore.py <yedek_adı> <hedef_klasör>
        basarili, mesaj = geri_yukle(sys.argv[1], sys.argv[2])
        print(("BAŞARILI: " if basarili else "HATA: ") + mesaj)
        sys.exit(0 if basarili else 1)
    elif len(sys.argv) == 1:
        sys.exit(0 if etkilesimli_geri_yukle() else 1)
    else:
        print(f"Kullanım: python3 {sys.argv[0]}  (menülü)")
        print(f"          python3 {sys.argv[0]} <yedek_adı> <hedef_klasör>")
        sys.exit(1)
