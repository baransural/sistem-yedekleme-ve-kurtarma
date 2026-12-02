"""sistem.py - Sistem ayarlarını (profil) yedekleme."""
import os
import platform
import shutil
import socket
import subprocess
import tempfile
from datetime import datetime

import config
from backup import yedek_al, log_yaz

# Ev dizininden yedeklenecek ayar dosyaları.
# ~/.ssh gibi özel anahtar içeren dosyalar bilerek listede yok.
AYAR_DOSYALARI = [".bashrc", ".profile", ".bash_aliases", ".gitconfig", ".vimrc", ".zshrc"]


def crontab_metni():
    """Kullanıcının crontab içeriğini metin olarak döndürür."""
    try:
        sonuc = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
    except OSError:
        return "# crontab komutu bulunamadı\n"
    if sonuc.returncode != 0:
        return "# Bu kullanıcının crontab kaydı yok\n"
    return sonuc.stdout


def sistem_bilgisi():
    """Yedeğin alındığı sistemi anlatan kısa bir metin döndürür."""
    satirlar = [
        f"Tarih      : {datetime.now().strftime(config.LOG_ZAMAN_FORMATI)}",
        f"Kullanıcı  : {os.environ.get('USER', 'bilinmiyor')}",
        f"Bilgisayar : {socket.gethostname()}",
        f"Sistem     : {platform.platform()}",
        f"Python     : {platform.python_version()}",
    ]
    return "\n".join(satirlar) + "\n"


def sistem_yedekle():
    """
    Ayar dosyalarını, crontab'ı ve sistem bilgisini tek yedekte toplar.
    Dönüş: (başarılı_mı, mesaj)
    """
    ev = os.path.expanduser("~")
    gecici = tempfile.mkdtemp()
    try:
        # Arşiv adı klasör adından türediği için klasöre sistem_profili diyoruz
        klasor = os.path.join(gecici, "sistem_profili")
        os.makedirs(klasor)

        alinanlar, atlananlar = [], []
        for ad in AYAR_DOSYALARI:
            kaynak = os.path.join(ev, ad)
            if os.path.isfile(kaynak):
                try:
                    shutil.copy2(kaynak, os.path.join(klasor, ad))
                    alinanlar.append(ad)
                except OSError:
                    atlananlar.append(ad)
            else:
                atlananlar.append(ad)

        with open(os.path.join(klasor, "crontab.txt"), "w", encoding="utf-8") as f:
            f.write(crontab_metni())
        with open(os.path.join(klasor, "bilgi.txt"), "w", encoding="utf-8") as f:
            f.write(sistem_bilgisi())

        print("Yedeğe eklenenler :", ", ".join(alinanlar + ["crontab.txt", "bilgi.txt"]))
        if atlananlar:
            print("Bulunamayan/atlanan:", ", ".join(atlananlar))
        log_yaz("INFO", f"Sistem profili hazırlandı. Dosyalar: {', '.join(alinanlar)}")

        return yedek_al(klasor)
    finally:
        # Geçici klasör her durumda silinir
        shutil.rmtree(gecici, ignore_errors=True)


if __name__ == "__main__":
    basarili, mesaj = sistem_yedekle()
    print(("BAŞARILI: " if basarili else "HATA: ") + mesaj)
