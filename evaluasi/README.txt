evaluasi chatbot (gpt-oss-120b via groq)

isi folder:
- laporan-evaluasi-chatbot.docx / .pdf : laporan evaluasi
- soal-uji-50.csv : 50 soal uji pilihan ganda a b c d, jawaban chatbot, nilai benar
- kunci-jawaban-50.csv : kunci jawaban 50 soal, dipisah dari csv soal
- uji_otomatis.py : menanyakan 50 soal ke chatbot dan menyimpan jawabannya
- validasi.py : menghitung akurasi dan kemiripan jawaban dari csv
- hasil-evaluasi-50.csv : hasil hitungan per soal, dibuat setelah validasi.py dijalankan

cara pakai:
1. jalankan: python evaluasi/uji_otomatis.py
   soal yang sudah ada jawabannya dilewati. pakai --ulang untuk menanyakan
   ulang semua soal, csv lama dicadangkan dulu dan kolom benar dikosongkan
   untuk jawaban baru.
2. nilai jawaban chatbot satu per satu pakai kunci-jawaban-50.csv,
   isi kolom benar dengan 1 kalau huruf pilihannya sama dengan kunci,
   atau 0 kalau beda.
3. jalankan: python evaluasi/validasi.py
   yang dihitung akurasi dari kolom benar, rata-rata token recall, dan
   rata-rata cosine similarity tf-idf antara kunci jawaban dan jawaban
   chatbot. korpus tf-idf memakai 100 dokumen, yaitu 50 kunci jawaban
   ditambah 50 jawaban chatbot. tf = jumlah kata / total kata di dokumen,
   idf = log10(jumlah dokumen / dokumen yang mengandung kata itu).
   hasil per soal ditulis ke hasil-evaluasi-50.csv.
4. masukkan angka hasil script ke laporan, termasuk tabel hasil uji 50 soal.

catatan: perhitungan manual dan sistem memakai data 50 soal yang sama.
nilai internal model seperti q/k/v self-attention, logits softmax, loss, dan
perplexity tidak dipakai karena tidak disediakan api groq.
