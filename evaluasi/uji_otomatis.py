# tanyakan 50 soal uji ke chatbot, jawabannya disimpan ke csv
# jalankan: python evaluasi/uji_otomatis.py
# soal yang sudah ada jawabannya dilewati
# pakai --ulang kalau mau tanya ulang semua soal

import csv
import os
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

folder_evaluasi = Path(__file__).resolve().parent
folder_proyek = folder_evaluasi.parent
sys.path.insert(0, str(folder_proyek))

from ai_service import AIServiceError, get_ai_response

soal_path = folder_evaluasi / "soal-uji-50.csv"
jeda_detik = 7  # jeda antar soal biar tidak kena rate limit groq


def simpan(rows, fieldnames):
    # tulis ke file sementara dulu baru ganti file aslinya
    sementara = soal_path.with_suffix(".csv.tmp")
    with sementara.open("w", newline="", encoding="utf-8") as f:
        penulis = csv.DictWriter(f, fieldnames=fieldnames, quoting=csv.QUOTE_MINIMAL, escapechar="\\")
        penulis.writeheader()
        penulis.writerows(rows)
    os.replace(sementara, soal_path)


def main():
    if "--help" in sys.argv or "-h" in sys.argv:
        print("jalankan: python evaluasi/uji_otomatis.py [--ulang]")
        return

    ulang = "--ulang" in sys.argv

    with soal_path.open(newline="", encoding="utf-8-sig") as f:
        pembaca = csv.DictReader(f)
        fieldnames = pembaca.fieldnames
        rows = list(pembaca)

    kolom_wajib = {"no", "pertanyaan", "kunci_jawaban", "jawaban_chatbot", "benar"}
    if not fieldnames or not kolom_wajib.issubset(fieldnames):
        raise SystemExit("kolom csv harus berisi: " + ", ".join(sorted(kolom_wajib)))
    if not rows:
        raise SystemExit("csv kosong")

    if ulang:
        # csv lama dicadangkan dulu sebelum jawabannya ditimpa
        stempel = datetime.now().strftime("%Y%m%d-%H%M%S")
        cadangan = soal_path.with_name(f"soal-uji-50.cadangan-{stempel}.csv")
        shutil.copy2(soal_path, cadangan)
        print("cadangan csv lama disimpan ke", cadangan.name)

    perlu_ditanyakan = [r for r in rows if ulang or not (r["jawaban_chatbot"] or "").strip()]
    for indeks, r in enumerate(perlu_ditanyakan):
        print("soal", r["no"], ":", r["pertanyaan"])
        for percobaan in range(5):
            try:
                jawaban = get_ai_response(r["pertanyaan"], [])
                # buang karakter kontrol dari jawaban biar csv tidak error
                r["jawaban_chatbot"] = "".join(c for c in jawaban if c in "\n\t" or ord(c) >= 32)
                break
            except AIServiceError as e:
                if "429" not in str(e) or percobaan == 4:
                    simpan(rows, fieldnames)
                    raise
                tunggu = 15 * (percobaan + 1)
                print(f"kena rate limit, tunggu {tunggu} detik lalu coba lagi")
                time.sleep(tunggu)
        if ulang:
            # jawaban baru harus dinilai manual lagi
            r["benar"] = ""
        print("jawaban:", r["jawaban_chatbot"][:120], "\n")
        simpan(rows, fieldnames)
        if indeks < len(perlu_ditanyakan) - 1:
            time.sleep(jeda_detik)

    dilewati = len(rows) - len(perlu_ditanyakan)
    if dilewati:
        print(dilewati, "soal dilewati karena sudah ada jawabannya")
    print("selesai, jawaban tersimpan di", soal_path)


if __name__ == "__main__":
    main()
