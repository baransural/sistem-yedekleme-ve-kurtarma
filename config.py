"""config.py - Projenin ortak ayarları."""
import os

# Bu dosyanın bulunduğu klasör (proje kök dizini)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

BACKUP_DIR = os.path.join(BASE_DIR, "backups")
LOG_DIR = os.path.join(BASE_DIR, "logs")
LOG_FILE = os.path.join(LOG_DIR, "backup.log")

# Dosya adlarında ve log satırlarında kullanılan tarih biçimleri
DOSYA_ZAMAN_FORMATI = "%Y-%m-%d_%H-%M-%S"
LOG_ZAMAN_FORMATI = "%Y-%m-%d %H:%M:%S"
