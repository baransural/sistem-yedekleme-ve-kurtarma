
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pathlib import Path
import backup
import restore
import sistem
import config
from fastapi.responses import FileResponse
from datetime import datetime
from pydantic import BaseModel

app = FastAPI(
    title="Sistem Yedekleme API",
    description="Sistem kurtarma ve yedekleme yönetim API'si",
    version="1.0.0"
)
class RestoreRequest(BaseModel):
    arsiv_adi: str

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_SOURCE = Path.home() / "test_data" / "belgeler"


@app.get("/api/status")
def durum():
    return {
        "durum": "Çalışıyor",
        "proje": "Sistem Kurtarma ve Yedekleme",
        "yedek_klasoru": str(config.BACKUP_DIR)
    }


@app.get("/api/backups")
def yedekleri_getir():
    yedekler = restore.yedekleri_listele()
    return {"yedekler": yedekler}


@app.post("/api/backup")
def yedek_olustur():
    if not DEFAULT_SOURCE.exists():
        return {"basarili": False, "mesaj": f"Kaynak klasör bulunamadı: {DEFAULT_SOURCE}"}
    basarili, mesaj = backup.yedek_al(str(DEFAULT_SOURCE))
    return {"basarili": basarili, "mesaj": mesaj}


@app.post("/api/system-backup")
def sistem_yedegi_olustur():
    try:
        basarili, mesaj = sistem.sistem_yedekle()
        return {"basarili": basarili, "mesaj": mesaj}
    except Exception as hata:
        return {"basarili": False, "mesaj": str(hata)}


@app.post("/api/system-backup")
def sistem_yedegi_olustur():
    try:
        sonuc = sistem.sistem_yedekle()
        return {
            "basarili": bool(sonuc),
            "mesaj": "Sistem profili yedeklendi." if sonuc else "Sistem yedeklemesi başarısız."
        }
    except Exception as hata:
        return {"basarili": False, "mesaj": str(hata)}


@app.get("/api/logs")
def loglari_getir():
    log_dosyasi = Path(config.LOG_FILE)

    if not log_dosyasi.exists():
        return {"loglar": []}

    satirlar = log_dosyasi.read_text(
        encoding="utf-8",
        errors="replace"
    ).splitlines()

    return {"loglar": satirlar[-30:]}


@app.get("/")
def ana_sayfa():
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.post("/api/restore")
def yedek_geri_yukle(istek: RestoreRequest):
    arsiv_adi = istek.arsiv_adi

    # Yalnızca sistemde kayıtlı yedeklere izin ver
    yedekler = restore.yedekleri_listele()

    if arsiv_adi not in yedekler:
        return {
            "basarili": False,
            "mesaj": "Seçilen yedek bulunamadı."
        }

    # Yedeğin SHA-256 bütünlüğünü kontrol et
    arsiv_yolu = Path(config.BACKUP_DIR) / arsiv_adi
    dogrulama = restore.ozet_dogrula(str(arsiv_yolu))

    if dogrulama is not True:
        return {
            "basarili": False,
            "mesaj": (
                "Yedek doğrulanamadı. SHA-256 dosyası eksik "
                "veya yedek bozulmuş olabilir."
            )
        }

    # Her geri yükleme için yeni ve boş bir hedef klasör
    zaman = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    hedef = BASE_DIR / "restores" / f"restore_{zaman}"

    try:
        basarili, mesaj = restore.geri_yukle(
            arsiv_adi,
            str(hedef)
        )

        return {
            "basarili": basarili,
            "mesaj": mesaj,
            "hedef": str(hedef) if basarili else None
        }

    except Exception as hata:
        return {
            "basarili": False,
            "mesaj": str(hata)
        }

