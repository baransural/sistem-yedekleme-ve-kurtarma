# Sistem Kurtarma ve Yedekleme Betiği

Linux üzerinde dosya/klasör yedekleyen, yedekten geri yükleyen ve
Cron ile otomatik yedekleme yapabilen İşletim Sistemleri projesi.

## Dosyalar

| Dosya | Görevi |
|-------|--------|
| `backup.sh` | Bash ile yedekleme (tar.gz + SHA-256) |
| `backup.py` | Python ile yedekleme (os, shutil, hashlib) |
| `restore.py` | Yedekleri listeler, SHA-256 doğrular, onayla geri yükler |
| `menu.py` | Terminal menüsü (ana program) |
| `config.py` | Ortak yollar ve zaman biçimleri |
| `test/test_backup.py` | 9 otomatik test (unittest) |
| `logs/backup.log` | Tüm işlemlerin kaydı |
| `backups/` | Alınan yedekler ve `.sha256` dosyaları |

## Kullanım

Menü: `python3 menu.py`

Bash ile yedek: `./backup.sh ~/klasor1 ~/klasor2`

Python ile yedek: `python3 backup.py ~/klasor1 ~/klasor2`

Geri yükleme (menülü): `python3 restore.py`

Geri yükleme (doğrudan): `python3 restore.py <yedek_adı> <hedef_klasör>`

Testler: `python3 test/test_backup.py`

## Otomatik yedekleme (Cron)

`crontab -l` ile görülen zamanlamalar:

    0 2 * * *  -> her gün 02:00
    0 3 * * 0  -> her Pazar 03:00

Cron çıktıları `logs/cron.log`, işlem kayıtları `logs/backup.log` içine yazılır.
Bilgisayar o saatte kapalıysa görev çalışmaz.

## Log seviyeleri

`SUCCESS`, `ERROR`, `RESTORE`, `CANCELLED`

## Güvenlik

- Orijinal dosyalar yalnızca okunur, silinmez.
- Geri yüklemede üzerine yazılacak dosyalar için onay istenir.
- Yedek bozuksa (SHA-256 uyuşmazsa) geri yükleme reddedilir.
- Arşiv içindeki yolların hedef klasör dışına çıkması engellenir.
