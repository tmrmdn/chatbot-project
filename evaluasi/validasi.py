# hitung akurasi dan kemiripan jawaban dari soal-uji-50.csv
# kunci jawaban dibaca dari kunci-jawaban-50.csv
# kolom benar diisi manual dulu, 1 kalau sesuai kunci, 0 kalau salah
# jalankan: python evaluasi/validasi.py

import csv
import math
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

subskrip = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")


def tokenisasi(teks):
    teks = unicodedata.normalize("NFKD", teks or "").translate(subskrip).lower()
    teks = re.sub(r"([a-z])(\d)", r"\1 \2", teks)
    teks = re.sub(r"(\d)([a-z])", r"\1 \2", teks)
    return re.findall(r"[a-z0-9]+", teks)


def token_recall(kunci, jawaban):
    token_kunci = tokenisasi(kunci)
    token_jawaban = tokenisasi(jawaban)
    cocok = sum((Counter(token_kunci) & Counter(token_jawaban)).values())
    recall = cocok / len(token_kunci) if token_kunci else 0.0
    return len(token_kunci), len(token_jawaban), cocok, recall


def hitung_idf(daftar_dokumen):
    # idf = log10(jumlah dokumen / dokumen yang mengandung kata itu)
    df = Counter()
    for dokumen in daftar_dokumen:
        for kata in set(dokumen):
            df[kata] += 1
    total = len(daftar_dokumen)
    return {kata: math.log10(total / jumlah) for kata, jumlah in df.items()}


def vektor_tfidf(token, idf):
    # tf = jumlah kata / total kata di dokumen, lalu dikali idf
    if not token:
        return {}
    hitung = Counter(token)
    return {kata: (jumlah / len(token)) * idf.get(kata, 0.0) for kata, jumlah in hitung.items()}


def cosine_tfidf(kunci, jawaban, idf):
    vektor_kunci = vektor_tfidf(tokenisasi(kunci), idf)
    vektor_jawaban = vektor_tfidf(tokenisasi(jawaban), idf)
    dot = sum(nilai * vektor_jawaban.get(kata, 0.0) for kata, nilai in vektor_kunci.items())
    norma_kunci = math.sqrt(sum(nilai * nilai for nilai in vektor_kunci.values()))
    norma_jawaban = math.sqrt(sum(nilai * nilai for nilai in vektor_jawaban.values()))
    if not norma_kunci or not norma_jawaban:
        return 0.0
    return dot / (norma_kunci * norma_jawaban)


def fmt(x, desimal=4):
    return f"{x:.{desimal}f}".replace(".", ",")


def main():
    folder = Path(__file__).resolve().parent
    berkas_masuk = Path(sys.argv[1]) if len(sys.argv) > 1 else folder / "soal-uji-50.csv"
    berkas_keluar = folder / "hasil-evaluasi-50.csv"

    with berkas_masuk.open(newline="", encoding="utf-8-sig") as f:
        pembaca = csv.DictReader(f)
        kolom_wajib = {"no", "pertanyaan", "jawaban_chatbot", "benar"}
        if not pembaca.fieldnames or not kolom_wajib.issubset(pembaca.fieldnames):
            raise SystemExit("kolom csv harus berisi: " + ", ".join(sorted(kolom_wajib)))
        baris = list(pembaca)

    if not baris:
        raise SystemExit("csv kosong")

    # kunci jawaban ada di file terpisah, digabung berdasarkan nomor soal
    berkas_kunci = folder / "kunci-jawaban-50.csv"
    with berkas_kunci.open(newline="", encoding="utf-8-sig") as f:
        kunci = {r["no"]: r["kunci_jawaban"] for r in csv.DictReader(f)}
    for r in baris:
        if r["no"] not in kunci:
            raise SystemExit(f"kunci jawaban soal nomor {r['no']} tidak ada di {berkas_kunci.name}")
        r["kunci_jawaban"] = kunci[r["no"]]

    # korpus tf-idf dari semua kunci jawaban dan jawaban chatbot
    korpus = []
    for r in baris:
        korpus.append(tokenisasi(r["kunci_jawaban"]))
        korpus.append(tokenisasi(r["jawaban_chatbot"]))
    idf = hitung_idf(korpus)

    hasil = []
    for r in baris:
        token_kunci, token_jawaban, cocok, recall = token_recall(r["kunci_jawaban"], r["jawaban_chatbot"])
        cosine = cosine_tfidf(r["kunci_jawaban"], r["jawaban_chatbot"], idf)
        hasil.append({
            "no": r["no"],
            "pertanyaan": r["pertanyaan"],
            "kunci_jawaban": r["kunci_jawaban"],
            "benar": (r["benar"] or "").strip(),
            "token_kunci": token_kunci,
            "token_jawaban": token_jawaban,
            "token_cocok": cocok,
            "token_recall": f"{recall:.4f}",
            "cosine_tfidf": f"{cosine:.4f}",
        })

    with berkas_keluar.open("w", newline="", encoding="utf-8") as f:
        penulis = csv.DictWriter(f, fieldnames=list(hasil[0].keys()))
        penulis.writeheader()
        penulis.writerows(hasil)

    total = len(hasil)
    belum_dijawab = [r["no"] for r in baris if not (r["jawaban_chatbot"] or "").strip()]
    dinilai = [r for r in hasil if r["benar"] in ("0", "1")]
    jumlah_benar = sum(int(r["benar"]) for r in dinilai)
    rata_recall = sum(float(r["token_recall"]) for r in hasil) / total
    rata_cosine = sum(float(r["cosine_tfidf"]) for r in hasil) / total

    print("=" * 60)
    print("evaluasi dari data asli", total, "soal")
    print("=" * 60)
    if belum_dijawab:
        print("peringatan: soal nomor", ", ".join(belum_dijawab), "belum ada jawaban chatbotnya")
        print("jalankan uji_otomatis.py dulu, hasil di bawah ini belum final")
    if len(dinilai) < total:
        belum = [r["no"] for r in hasil if r["benar"] not in ("0", "1")]
        print(f"peringatan: baru {len(dinilai)} dari {total} soal yang dinilai manual")
        print("soal yang kolom benarnya belum diisi:", ", ".join(belum))
    if dinilai:
        akurasi = jumlah_benar / len(dinilai) * 100
        print(f"akurasi sistem = ({jumlah_benar} / {len(dinilai)}) x 100% = {fmt(akurasi, 2)}%")
    print(f"rata-rata token recall  : {fmt(rata_recall)} ({fmt(rata_recall * 100, 2)}%)")
    print(f"rata-rata cosine tf-idf : {fmt(rata_cosine)} (korpus {len(korpus)} dokumen)")
    print()
    pertama = hasil[0]
    print("cek manual soal nomor 1 harus cocok dengan baris pertama hasil:")
    print(f"  token kunci {pertama['token_kunci']}, token jawaban {pertama['token_jawaban']}, "
          f"token cocok {pertama['token_cocok']}, token recall {pertama['token_recall'].replace('.', ',')}, "
          f"cosine tf-idf {pertama['cosine_tfidf'].replace('.', ',')}")
    print("hasil per soal ditulis ke", berkas_keluar.name)


if __name__ == "__main__":
    main()
