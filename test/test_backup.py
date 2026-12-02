"""test_backup.py - Otomatik testler (unittest)."""
import os
import sys
import shutil
import tempfile
import tarfile
import unittest
from unittest import mock

# Proje kök dizinini import yoluna ekle
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config
import backup
import restore


class YedekTestleri(unittest.TestCase):

    def setUp(self):
        """Her testten önce geçici bir klasör kur, config yollarını oraya yönlendir."""
        self.tmp = tempfile.mkdtemp()
        self.eski_yollar = (config.BACKUP_DIR, config.LOG_DIR, config.LOG_FILE)
        config.BACKUP_DIR = os.path.join(self.tmp, "backups")
        config.LOG_DIR = os.path.join(self.tmp, "logs")
        config.LOG_FILE = os.path.join(config.LOG_DIR, "backup.log")

        self.kaynak = os.path.join(self.tmp, "veri")
        os.makedirs(self.kaynak)

    def tearDown(self):
        """Her testten sonra config'i eski haline getir, geçici klasörü sil."""
        config.BACKUP_DIR, config.LOG_DIR, config.LOG_FILE = self.eski_yollar
        shutil.rmtree(self.tmp)

    # --- Yardımcılar ---
    def dosya_yaz(self, ad, icerik):
        yol = os.path.join(self.kaynak, ad)
        with open(yol, "w", encoding="utf-8") as f:
            f.write(icerik)
        return yol

    def log_oku(self):
        with open(config.LOG_FILE, encoding="utf-8") as f:
            return f.read()

    def arsiv_icerigi(self, arsiv_adi):
        with tarfile.open(os.path.join(config.BACKUP_DIR, arsiv_adi), "r:gz") as t:
            return t.getnames()

    # --- Testler ---
    def test_01_normal_klasor_yedekleme(self):
        self.dosya_yaz("not1.txt", "merhaba")
        basarili, _ = backup.yedek_al(self.kaynak)
        self.assertTrue(basarili)
        yedekler = restore.yedekleri_listele()
        self.assertEqual(len(yedekler), 1)
        self.assertTrue(yedekler[0].startswith("veri_"))

    def test_02_birden_fazla_dosya(self):
        self.dosya_yaz("not1.txt", "bir")
        self.dosya_yaz("not2.txt", "iki")
        backup.yedek_al(self.kaynak)
        icerik = self.arsiv_icerigi(restore.yedekleri_listele()[0])
        self.assertIn("veri/not1.txt", icerik)
        self.assertIn("veri/not2.txt", icerik)

    def test_03_bos_klasor(self):
        basarili, _ = backup.yedek_al(self.kaynak)
        self.assertTrue(basarili)
        self.assertEqual(len(restore.yedekleri_listele()), 1)

    def test_04_olmayan_klasor(self):
        basarili, mesaj = backup.yedek_al(os.path.join(self.tmp, "yok"))
        self.assertFalse(basarili)
        self.assertIn("bulunamadı", mesaj)
        self.assertEqual(restore.yedekleri_listele(), [])

    def test_05_yedekleri_listeleme(self):
        ikinci = os.path.join(self.tmp, "veri2")
        os.makedirs(ikinci)
        backup.coklu_yedek_al([self.kaynak, ikinci])
        self.assertEqual(len(restore.yedekleri_listele()), 2)

    def test_06_silinen_dosyanin_geri_yuklenmesi(self):
        yol = self.dosya_yaz("not1.txt", "onemli veri")
        backup.yedek_al(self.kaynak)
        os.remove(yol)
        self.assertFalse(os.path.exists(yol))

        arsiv = restore.yedekleri_listele()[0]
        basarili, _ = restore.geri_yukle(arsiv, self.tmp)
        self.assertTrue(basarili)
        with open(yol, encoding="utf-8") as f:
            self.assertEqual(f.read(), "onemli veri")

    def test_07_uzerine_yazma_kontrolu(self):
        yol = self.dosya_yaz("not1.txt", "orijinal")
        backup.yedek_al(self.kaynak)
        arsiv = restore.yedekleri_listele()[0]

        # Dosyayı değiştir, kullanıcı "h" (hayır) derse değişmemeli
        with open(yol, "w", encoding="utf-8") as f:
            f.write("degisti")
        with mock.patch("builtins.input", return_value="h"):
            basarili, _ = restore.geri_yukle(arsiv, self.tmp)
        self.assertFalse(basarili)
        with open(yol, encoding="utf-8") as f:
            self.assertEqual(f.read(), "degisti")

        # Kullanıcı "e" (evet) derse yedekteki içerik geri gelmeli
        with mock.patch("builtins.input", return_value="e"):
            basarili, _ = restore.geri_yukle(arsiv, self.tmp)
        self.assertTrue(basarili)
        with open(yol, encoding="utf-8") as f:
            self.assertEqual(f.read(), "orijinal")

    def test_08_log_kaydi(self):
        self.dosya_yaz("not1.txt", "x")
        backup.yedek_al(self.kaynak)
        backup.yedek_al(os.path.join(self.tmp, "yok"))
        log = self.log_oku()
        self.assertIn("[SUCCESS]", log)
        self.assertIn("[ERROR]", log)

    def test_09_bozuk_yedek_reddedilir(self):
        self.dosya_yaz("not1.txt", "x")
        backup.yedek_al(self.kaynak)
        arsiv = restore.yedekleri_listele()[0]
        with open(os.path.join(config.BACKUP_DIR, arsiv), "ab") as f:
            f.write(b"bozuk")
        basarili, mesaj = restore.geri_yukle(arsiv, os.path.join(self.tmp, "hedef"))
        self.assertFalse(basarili)
        self.assertIn("SHA-256", mesaj)


if __name__ == "__main__":
    unittest.main(verbosity=2)
