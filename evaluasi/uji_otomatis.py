# Jalankan di folder repo chatbot-project, setelah GROQ_API_KEY diatur.
# Script ini menanyakan 30 soal ke chatbot dan menyimpan jawabannya ke CSV.
import csv, os, sys
sys.path.insert(0, os.getcwd())
from ai_service import get_ai_response

soal_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'soal-uji-30.csv')
rows = list(csv.DictReader(open(soal_path, encoding='utf-8')))
for r in rows:
    print('Soal', r['no'], ':', r['pertanyaan'])
    r['jawaban_chatbot'] = get_ai_response(r['pertanyaan'], [])
    print('Jawaban:', r['jawaban_chatbot'][:120], '\n')
with open(soal_path, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader(); w.writerows(rows)
print('Selesai. Jawaban tersimpan di', soal_path)
print('Tinggal isi kolom benar (1/0), lalu jalankan validasi.py')
