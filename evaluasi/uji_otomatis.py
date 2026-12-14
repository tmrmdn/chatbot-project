import csv, os, sys, time
sys.path.insert(0, os.getcwd())
from ai_service import get_ai_response, AIServiceError

soal_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'soal-uji-30.csv')
rows = list(csv.DictReader(open(soal_path, encoding='utf-8')))
ulang = '--ulang' in sys.argv

def simpan():
    with open(soal_path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader(); w.writerows(rows)

for r in rows:
    if r['jawaban_chatbot'].strip() and not ulang:
        print('Soal', r['no'], 'sudah ada jawabannya, dilewati.')
        continue
    print('Soal', r['no'], ':', r['pertanyaan'])
    for percobaan in range(5):
        try:
            r['jawaban_chatbot'] = get_ai_response(r['pertanyaan'], [])
            break
        except AIServiceError as e:
            if '429' not in str(e) or percobaan == 4:
                simpan()
                raise
            print('Kena rate limit, tunggu 15 detik lalu coba lagi...')
            time.sleep(15)
    if ulang:
        r['benar'] = ''  
    print('Jawaban:', r['jawaban_chatbot'][:120], '\n')
    simpan()          
    time.sleep(7)    

print('Selesai. Jawaban tersimpan di', soal_path)
