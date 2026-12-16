"""Tanyakan 30 soal uji ke chatbot dan simpan jawabannya ke CSV.

Jalankan dari folder mana pun:
    python evaluasi/uji_otomatis.py           # lewati soal yang sudah ada jawabannya
    python evaluasi/uji_otomatis.py --ulang   # tanyakan ulang semua soal

Mode --ulang membuat salinan cadangan CSV dulu sebelum menimpa jawaban,
dan kolom benar dikosongkan hanya untuk soal yang berhasil dijawab ulang,
karena jawaban baru harus dinilai manual lagi.
"""

import csv
import os
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

FOLDER_EVALUASI = Path(__file__).resolve().parent
FOLDER_PROYEK = FOLDER_EVALUASI.parent
sys.path.insert(0, str(FOLDER_PROYEK))

from ai_service import AIServiceError, get_ai_response  # noqa: E402

SOAL_PATH = FOLDER_EVALUASI / "soal-uji-30.csv"
JEDA_DETIK = 7  # jeda antarsoal agar tidak kena rate limit Groq


def simpan(rows, fieldnames):
    """Tulis CSV secara atomik: tulis ke file sementara, lalu ganti file asli."""
    sementara = SOAL_PATH.with_suffix(".csv.tmp")
    with sementara.open("w", newline="", encoding="utf-8") as f:
        penulis = csv.DictWriter(f, fieldnames=fieldnames)
        penulis.writeheader()
        penulis.writerows(rows)
    os.replace(sementara, SOAL_PATH)


def main():
    if "--help" in sys.argv or "-h" in sys.argv:
        print(__doc__)
        return

    ulang = "--ulang" in sys.argv

    with SOAL_PATH.open(newline="", encoding="utf-8-sig") as f:
        pembaca = csv.DictReader(f)
        fieldnames = pembaca.fieldnames
        rows = list(pembaca)

    kolom_wajib = {"no", "pertanyaan", "kunci_jawaban", "jawaban_chatbot", "benar"}
    if not fieldnames or not kolom_wajib.issubset(fieldnames):
        raise SystemExit(f"Kolom CSV harus berisi: {', '.join(sorted(kolom_wajib))}")
    if not rows:
        raise SystemExit("CSV kosong.")

    if ulang:
        stempel = datetime.now().strftime("%Y%m%d-%H%M%S")
        cadangan = SOAL_PATH.with_name(f"soal-uji-30.cadangan-{stempel}.csv")
        shutil.copy2(SOAL_PATH, cadangan)
        print("Cadangan CSV lama disimpan ke", cadangan.name)

    perlu_ditanyakan = [
        r for r in rows if ulang or not (r["jawaban_chatbot"] or "").strip()
    ]
    for indeks, r in enumerate(perlu_ditanyakan):
        print("Soal", r["no"], ":", r["pertanyaan"])
        for percobaan in range(5):
            try:
                r["jawaban_chatbot"] = get_ai_response(r["pertanyaan"], [])
                break
            except AIServiceError as e:
                if "429" not in str(e) or percobaan == 4:
                    simpan(rows, fieldnames)
                    raise
                tunggu = 15 * (percobaan + 1)
                print(f"Kena rate limit, tunggu {tunggu} detik lalu coba lagi...")
                time.sleep(tunggu)
        if ulang:
            r["benar"] = ""
        print("Jawaban:", r["jawaban_chatbot"][:120], "\n")
        simpan(rows, fieldnames)
        if indeks < len(perlu_ditanyakan) - 1:
            time.sleep(JEDA_DETIK)

    dilewati = len(rows) - len(perlu_ditanyakan)
    if dilewati:
        print(dilewati, "soal dilewati karena sudah ada jawabannya.")
    print("Selesai. Jawaban tersimpan di", SOAL_PATH)


if __name__ == "__main__":
    main()
