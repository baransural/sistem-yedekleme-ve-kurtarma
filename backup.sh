#!/bin/bash
# ============================================================
# backup.sh - Klasör yedekleme betiği
# Kullanım: ./backup.sh <klasör1> [klasör2] ...
# ============================================================

# Betiğin bulunduğu klasörü bul (cron'dan çalışsa bile doğru yolu verir)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKUP_DIR="$SCRIPT_DIR/backups"
LOG_DIR="$SCRIPT_DIR/logs"
LOG_FILE="$LOG_DIR/backup.log"

# Log yazma fonksiyonu: log SEVİYE "mesaj"
log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') [$1] $2" >> "$LOG_FILE"
}

# Argüman verilmediyse kullanımı göster
if [ $# -eq 0 ]; then
    echo "Kullanım: $0 <klasör1> [klasör2] ..."
    echo "Örnek   : $0 ~/Documents ~/Pictures"
    exit 1
fi

# Yedek ve log klasörleri yoksa oluştur
mkdir -p "$BACKUP_DIR" "$LOG_DIR"

TIMESTAMP=$(date '+%Y-%m-%d_%H-%M-%S')
HATA=0

for SOURCE in "$@"; do
    # 1) Yol var mı?
    if [ ! -e "$SOURCE" ]; then
        echo "HATA: '$SOURCE' bulunamadı."
        log "ERROR" "Kaynak bulunamadı: $SOURCE"
        HATA=1
        continue
    fi

    # 2) Okuma izni var mı?
    if [ ! -r "$SOURCE" ]; then
        echo "HATA: '$SOURCE' için okuma izni yok."
        log "ERROR" "Okuma izni yok: $SOURCE"
        HATA=1
        continue
    fi

    # Mutlak yolu ve adı al
    FULL_PATH="$(realpath "$SOURCE")"
    NAME="$(basename "$FULL_PATH")"
    PARENT="$(dirname "$FULL_PATH")"
    ARCHIVE_NAME="${NAME}_${TIMESTAMP}.tar.gz"
    ARCHIVE="$BACKUP_DIR/$ARCHIVE_NAME"

    echo "Yedekleniyor: $FULL_PATH"

    # 3) Arşivi oluştur
    if tar -czf "$ARCHIVE" -C "$PARENT" "$NAME"; then
        # 4) Arşiv okunabiliyor mu? (bütünlük testi)
        if tar -tzf "$ARCHIVE" > /dev/null 2>&1; then
            # 5) SHA-256 özetini kaydet
            (cd "$BACKUP_DIR" && sha256sum "$ARCHIVE_NAME" > "$ARCHIVE_NAME.sha256")
            SIZE=$(du -h "$ARCHIVE" | cut -f1)
            echo "BAŞARILI: $ARCHIVE_NAME ($SIZE)"
            log "SUCCESS" "Yedek alındı: $FULL_PATH -> $ARCHIVE_NAME ($SIZE)"
        else
            echo "HATA: '$ARCHIVE_NAME' bozuk oluştu."
            log "ERROR" "Arşiv doğrulanamadı: $ARCHIVE_NAME"
            rm -f "$ARCHIVE"
            HATA=1
        fi
    else
        echo "HATA: '$SOURCE' yedeklenemedi."
        log "ERROR" "tar başarısız: $FULL_PATH"
        rm -f "$ARCHIVE"
        HATA=1
    fi
done

# Genel sonuç
if [ $HATA -eq 0 ]; then
    echo "Tüm yedekleme işlemleri tamamlandı."
    exit 0
else
    echo "Bazı yedekleme işlemleri başarısız oldu. Detay: $LOG_FILE"
    exit 1
fi
