EVALUASI CHATBOT (GPT-OSS-120B via Groq)

Isi paket:
- laporan-evaluasi-chatbot.docx / .pdf : laporan evaluasi
- soal-uji-30.csv                      : 30 soal uji, kunci jawaban, jawaban chatbot, nilai benar
- uji_otomatis.py                      : menanyakan 30 soal ke chatbot dan menyimpan jawabannya
- validasi.py                          : menghitung akurasi dan kemiripan jawaban dari CSV

Cara pakai:
1. Jalankan: python evaluasi/uji_otomatis.py
   Soal yang sudah ada jawabannya dilewati. Pakai --ulang untuk menanyakan
   ulang semua soal; CSV lama dicadangkan dulu dan kolom benar dikosongkan
   untuk jawaban baru.
2. Nilai jawaban chatbot satu per satu terhadap kunci jawaban, lalu isi kolom
   benar dengan 1 jika sesuai kunci jawaban, atau 0 jika salah.
3. Jalankan: python evaluasi/validasi.py
   Script menghitung akurasi dari kolom benar, rata-rata token recall, dan
   rata-rata cosine similarity TF-IDF antara kunci jawaban dan jawaban
   chatbot. Korpus TF-IDF memakai 60 dokumen: 30 kunci jawaban ditambah
   30 jawaban chatbot, dengan TF = jumlah kata / total kata di dokumen dan
   IDF = log10(jumlah dokumen / dokumen yang mengandung kata itu).
   Hasil per soal ditulis ke hasil-evaluasi-30.csv.
4. Masukkan angka hasil script ke laporan, termasuk tabel hasil uji 30 soal.

Catatan: perhitungan manual dan sistem memakai data 30 soal yang sama.
Nilai internal model seperti Q/K/V self-attention, logits softmax, loss, dan
perplexity tidak dipakai karena tidak disediakan API Groq.
