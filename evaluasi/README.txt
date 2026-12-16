evaluasi chatbot (gpt-oss-120b via groq)

isi folder:
- soal-uji-50.csv : 50 soal uji pilihan ganda a b c d, kunci jawaban, jawaban chatbot, nilai benar
- uji_otomatis.py : menanyakan 50 soal ke chatbot dan menyimpan jawabannya
- validasi.py : menghitung akurasi dan kemiripan jawaban dari csv
- hasil-evaluasi-50.csv : hasil hitungan per soal, dibuat setelah validasi.py dijalankan

cara menjalankan uji:

1. masuk folder proyek, lalu pull versi terbaru:

   git restore evaluasi\soal-uji-50.csv
   git pull origin main

2. atur api key di jendela powershell yang sama:

   $env:GROQ_API_KEY = "isi_api_key_groq_kamu"

3. jalankan ujinya:

   python evaluasi\uji_otomatis.py

   script akan menanyakan 50 soal pilihan ganda satu per satu ke chatbot,
   jawabannya tersimpan ke soal-uji-50.csv tiap soal selesai. ada jeda
   7 detik antar soal supaya tidak kena rate limit.

   kalau di tengah jalan berhenti atau error, jalankan lagi perintah yang
   sama. soal yang sudah ada jawabannya akan dilewati, lanjut dari yang
   masih kosong.

   kalau mau mengulang semua soal dari nol padahal sudah terjawab:

   python evaluasi\uji_otomatis.py --ulang

   --ulang menanyakan ulang semua 50 soal dan mengosongkan kolom benar,
   jadi harus dinilai ulang. csv lamanya dicadangkan otomatis dulu.

4. setelah uji selesai, nilai kolom benar. isi 1 kalau huruf jawaban
   chatbot sama dengan kunci jawaban, isi 0 kalau beda.

5. hitung hasilnya:

- `soal-uji-50.csv`: 50 soal pilihan ganda, jawaban chatbot, dan nilai `benar`.
- `kunci-jawaban-50.csv`: kunci jawaban 50 soal, dipisah dari CSV soal.
Evaluasi chatbot memakai 50 soal pilihan ganda A, B, C, dan D. Jawaban chatbot dibandingkan dengan kunci jawaban di `kunci-jawaban-50.csv`.