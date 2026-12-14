import csv
import math
import os

def hitung_attention():
    q = [1, 0]
    K = [[1, 0], [0, 1]]
    V = [[2, 0], [0, 4]]
    d_k = 2
    skor = [sum(q[i] * k[i] for i in range(2)) for k in K]
    skor_skala = [s / math.sqrt(d_k) for s in skor]
    eksponen = [math.exp(s) for s in skor_skala]
    bobot = [e / sum(eksponen) for e in eksponen]
    output = [bobot[0] * V[0][i] + bobot[1] * V[1][i] for i in range(2)]
    return skor, skor_skala, bobot, output

def hitung_softmax():
    z = [2.0, 1.0, 0.1]
    ez = [math.exp(x) for x in z]
    p = [x / sum(ez) for x in ez]
    loss = -math.log(p[0])
    perplexity = math.exp(loss)
    return p, loss, perplexity

def fmt(x, desimal=3):
    return f"{x:.{desimal}f}".replace(".", ",")

def main():
    print("=" * 60)
    print("PERHITUNGAN SISTEM")
    print("=" * 60)
    skor, skor_skala, bobot, output = hitung_attention()
    p, loss, perplexity = hitung_softmax()

    baris = [
        ("Skor q.k1", f"{skor[0]}"),
        ("Skor q.k2", f"{skor[1]}"),
        ("Skor setelah dibagi akar(d_k): s1", fmt(skor_skala[0])),
        ("Skor setelah dibagi akar(d_k): s2", fmt(skor_skala[1])),
        ("Bobot perhatian w1", fmt(bobot[0])),
        ("Bobot perhatian w2", fmt(bobot[1])),
        ("Output attention", f"[{fmt(output[0], 2)} ; {fmt(output[1], 2)}]"),
        ("Probabilitas softmax p1", fmt(p[0])),
        ("Probabilitas softmax p2", fmt(p[1])),
        ("Probabilitas softmax p3", fmt(p[2])),
        ("Cross-entropy loss", fmt(loss)),
        ("Perplexity", fmt(perplexity, 2)),
    ]
    print(f"{'Besaran':<45}{'Sistem':<16}")
    print("-" * 60)
    for nama, sistem in baris:
        print(f"{nama:<45}{sistem:<16}")

    print()
    print("=" * 60)
    print("AKURASI JAWABAN CHATBOT")
    print("=" * 60)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "soal-uji-30.csv")
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    terisi = [r for r in rows if r["benar"].strip() in ("0", "1")]
    if not terisi:
        print("Data belum diisi: kolom 'benar' pada soal-uji-30.csv masih kosong.")
        print("Jalankan 30 soal ke chatbot, isi kolom jawaban_chatbot dan")
        print("benar (1 = benar, 0 = salah), lalu jalankan script ini lagi.")
        return

    benar = sum(int(r["benar"]) for r in terisi)
    total = len(terisi)
    akurasi = benar / total * 100
    if total < len(rows):
        print(f"Catatan: baru {total} dari {len(rows)} soal yang dinilai.")
    print("Akurasi = (Jumlah jawaban benar / Total soal) x 100%")
    print(f"Akurasi = ({benar} / {total}) x 100%")
    print(f"Akurasi = {fmt(akurasi, 2)}%")

if __name__ == "__main__":
    main()