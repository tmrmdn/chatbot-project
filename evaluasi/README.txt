EVALUASI CHATBOT (GPT-OSS-120B via Groq)
=========================================

Isi paket:
- laporan-evaluasi-chatbot.docx / .pdf : laporan 3 poin (perhitungan manual,
  akurasi dan validasi, implementasi model)
- soal-uji-30.csv                      : 30 soal uji beserta kunci jawaban
- validasi.py                          : script validasi perhitungan (Python bawaan)

Cara pakai:
1. Jalankan chatbot kelompok, lalu tanyakan 30 soal pada soal-uji-30.csv
   satu per satu.
2. Isi kolom jawaban_chatbot dengan jawaban chatbot, dan kolom benar dengan
   1 jika jawaban sesuai kunci jawaban, atau 0 jika salah.
3. Jalankan: python validasi.py
   Script menghitung ulang self-attention, softmax, loss, dan perplexity
   (perbandingan manual vs sistem), lalu menghitung akurasi dari kolom benar.
4. Masukkan angka akurasi hasil script ke laporan pada bagian yang masih
   bertanda [isi setelah pengujian], termasuk tabel hasil uji 30 soal.
