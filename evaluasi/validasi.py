"""Validasi evaluasi chatbot dari data asli 30 soal.

Bahan: soal-uji-30.csv (pertanyaan, kunci_jawaban, jawaban_chatbot, benar).
Kolom benar diisi manual oleh manusia: 1 jika jawaban sesuai kunci, 0 jika salah.

Script ini adalah versi sistem dari perhitungan manual yang sama:
1. Akurasi = jumlah benar / total soal x 100%
2. Token recall per soal = token kunci yang muncul di jawaban / total token kunci
3. Cosine similarity TF-IDF per soal antara kunci jawaban dan jawaban chatbot,
   dengan korpus 60 dokumen (30 kunci jawaban + 30 jawaban chatbot):
   TF = jumlah kata di dokumen / total kata di dokumen,
   IDF = log10(jumlah dokumen / dokumen yang mengandung kata itu),
   TF-IDF = TF x IDF

Tidak ada angka contoh self-attention/softmax/loss/perplexity di sini, karena
nilai internal model itu tidak disediakan API Groq. Semua angka dihitung dari
pertanyaan, kunci, dan jawaban chatbot pada CSV.

Jalankan dari folder mana pun: python evaluasi/validasi.py
Hasil per soal ditulis ke evaluasi/hasil-evaluasi-30.csv
"""

import csv
import math
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

SUBSKRIP = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")


def tokenisasi(teks):
    teks = unicodedata.normalize("NFKD", teks or "").translate(SUBSKRIP).lower()
    teks = re.sub(r"([a-z])(\d)", r"\1 \2", teks)
    teks = re.sub(r"(\d)([a-z])", r"\1 \2", teks)
    return re.findall(r"[a-z0-9]+", teks)


def token_recall(kunci, jawaban):
    token_kunci = tokenisasi(kunci)
    token_jawaban = tokenisasi(jawaban)
    hitung_kunci = Counter(token_kunci)
    hitung_jawaban = Counter(token_jawaban)
    token_cocok = sum((hitung_kunci & hitung_jawaban).values())
    recall = token_cocok / len(token_kunci) if token_kunci else 0.0
    return len(token_kunci), len(token_jawaban), token_cocok, recall


def hitung_idf(daftar_dokumen):
    """IDF tiap kata dari seluruh korpus: log10(N / df)."""
    jumlah_dokumen = len(daftar_dokumen)
    df = Counter()
    for dokumen in daftar_dokumen:
        for kata in set(dokumen):
            df[kata] += 1
    return {kata: math.log10(jumlah_dokumen / jumlah) for kata, jumlah in df.items()}


def vektor_tfidf(token, idf):
    """TF = jumlah kata / total kata di dokumen, lalu TF-IDF = TF x IDF."""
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
    berkas_masuk = Path(sys.argv[1]) if len(sys.argv) > 1 else folder / "soal-uji-30.csv"
    berkas_keluar = folder / "hasil-evaluasi-30.csv"

    with berkas_masuk.open(newline="", encoding="utf-8-sig") as f:
        pembaca = csv.DictReader(f)
        kolom_wajib = {"no", "pertanyaan", "kunci_jawaban", "jawaban_chatbot", "benar"}
        if not pembaca.fieldnames or not kolom_wajib.issubset(pembaca.fieldnames):
            raise SystemExit(f"Kolom CSV harus berisi: {', '.join(sorted(kolom_wajib))}")
        baris = list(pembaca)

    if not baris:
        raise SystemExit("CSV kosong.")

    # Korpus TF-IDF: semua kunci jawaban dan jawaban chatbot sebagai dokumen.
    korpus = []
    for r in baris:
        korpus.append(tokenisasi(r["kunci_jawaban"]))
        korpus.append(tokenisasi(r["jawaban_chatbot"]))
    idf = hitung_idf(korpus)

    hasil = []
    for r in baris:
        token_kunci, token_jawaban, token_cocok, recall = token_recall(
            r["kunci_jawaban"], r["jawaban_chatbot"]
        )
        cosine = cosine_tfidf(r["kunci_jawaban"], r["jawaban_chatbot"], idf)
        hasil.append(
            {
                "no": r["no"],
                "pertanyaan": r["pertanyaan"],
                "kunci_jawaban": r["kunci_jawaban"],
                "benar": (r["benar"] or "").strip(),
                "token_kunci": token_kunci,
                "token_jawaban": token_jawaban,
                "token_cocok": token_cocok,
                "token_recall": f"{recall:.4f}",
                "cosine_tfidf": f"{cosine:.4f}",
            }
        )

    with berkas_keluar.open("w", newline="", encoding="utf-8") as f:
        penulis = csv.DictWriter(f, fieldnames=list(hasil[0].keys()))
        penulis.writeheader()
        penulis.writerows(hasil)

    total = len(hasil)
    dinilai = [r for r in hasil if r["benar"] in ("0", "1")]
    jumlah_benar = sum(int(r["benar"]) for r in dinilai)
    rata_recall = sum(float(r["token_recall"]) for r in hasil) / total
    rata_cosine = sum(float(r["cosine_tfidf"]) for r in hasil) / total

    print("=" * 60)
    print("EVALUASI DARI DATA ASLI", total, "SOAL")
    print("=" * 60)
    if len(dinilai) < total:
        belum = [r["no"] for r in hasil if r["benar"] not in ("0", "1")]
        print(f"PERINGATAN: baru {len(dinilai)} dari {total} soal dinilai manual.")
        print("Soal yang kolom benar-nya belum diisi:", ", ".join(belum))
        print("Akurasi di bawah ini BELUM final.")
    if dinilai:
        akurasi = jumlah_benar / len(dinilai) * 100
        print(f"Akurasi sistem = ({jumlah_benar} / {len(dinilai)}) x 100% = {fmt(akurasi, 2)}%")
    print(f"Rata-rata token recall      : {fmt(rata_recall)} ({fmt(rata_recall * 100, 2)}%)")
    print(f"Rata-rata cosine TF-IDF     : {fmt(rata_cosine)} (korpus {len(korpus)} dokumen)")
    print()
    print("Cek manual soal nomor 1 harus cocok dengan baris pertama hasil:")
    pertama = hasil[0]
    print(
        f"  token kunci {pertama['token_kunci']}, token jawaban {pertama['token_jawaban']}, "
        f"token cocok {pertama['token_cocok']}, token recall {pertama['token_recall'].replace('.', ',')}, "
        f"cosine TF-IDF {pertama['cosine_tfidf'].replace('.', ',')}"
    )
    print(f"Hasil per soal ditulis ke {berkas_keluar.name}")


if __name__ == "__main__":
    main()
