"""menu.py - Terminal menüsü (ana program)."""
import os
from datetime import datetime

import config
from backup import coklu_yedek_al
from restore import yedekleri_listele, ozet_dogrula, etkilesimli_geri_yukle
from sistem import sistem_yedekle

MENU = """
==============================
   YEDEKLEME VE KURTARMA
==============================
1) Yeni yedek oluştur
2) Yedekleri listele
3) Yedekten geri yükle
4) Yedekleme geçmişini görüntüle
5) Sistem ayarlarını yedekle
6) Çıkış
"""


def yeni_yedek():
    """Kullanıcıdan yol(lar) alıp yedekler."""
    print("Yedeklenecek dosya/klasör yollarını girin.")
    print("(Her satıra bir yol. Bitirmek için boş Enter.)")
    yollar = []
    while True:
        yol = input(f"  Yol {len(yollar) + 1}: ").strip()
        if not yol:
            break
        yollar.append(yol)

    if not yollar:
        print("Hiç yol girilmedi, iptal edildi.")
        return

    hata = coklu_yedek_al(yollar)
    if hata == 0:
        print("Tüm yedekleme işlemleri tamamlandı.")
    else:
        print(f"{hata} işlem başarısız oldu. Detay: {config.LOG_FILE}")


def yedekleri_goster():
    """Yedekleri tarih, boyut ve bütünlük durumuyla listeler."""
    yedekler = yedekleri_listele()
    if not yedekler:
        print("Henüz hiç yedek yok.")
        return

    durumlar = {True: "OK", False: "BOZUK", None: "özet yok"}
    print(f"\n{'No':<4}{'Yedek adı':<46}{'Tarih':<21}{'Boyut':>9}  Bütünlük")
    for i, ad in enumerate(yedekler, start=1):
        yol = os.path.join(config.BACKUP_DIR, ad)
        tarih = datetime.fromtimestamp(os.path.getmtime(yol)).strftime("%d.%m.%Y %H:%M:%S")
        boyut = f"{os.path.getsize(yol)} B"
        print(f"{i:<4}{ad:<46}{tarih:<21}{boyut:>9}  {durumlar[ozet_dogrula(yol)]}")


def gecmisi_goster(son=20):
    """backup.log dosyasının son satırlarını gösterir."""
    if not os.path.isfile(config.LOG_FILE):
        print("Henüz kayıt yok.")
        return
    with open(config.LOG_FILE, encoding="utf-8") as f:
        satirlar = f.readlines()
    print(f"\nSon {min(son, len(satirlar))} kayıt ({config.LOG_FILE}):")
    for satir in satirlar[-son:]:
        print("  " + satir.rstrip())


def main():
    while True:
        print(MENU)
        try:
            secim = input("Seçiminiz (1-6): ").strip()
            if secim == "1":
                yeni_yedek()
            elif secim == "2":
                yedekleri_goster()
            elif secim == "3":
                etkilesimli_geri_yukle()
            elif secim == "4":
                gecmisi_goster()
            elif secim == "5":
                basarili, mesaj = sistem_yedekle()
                print(("BAŞARILI: " if basarili else "HATA: ") + mesaj)
            elif secim == "6":
                print("Çıkılıyor. Hoşça kal!")
                break
            else:
                print("HATA: Lütfen 1 ile 6 arasında bir sayı girin.")
        except KeyboardInterrupt:
            print("\nİşlem iptal edildi.")
        except EOFError:
            print("\nGirdi kapandı, çıkılıyor.")
            break


if __name__ == "__main__":
    main()
