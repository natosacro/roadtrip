# Prezzi Etzelpark Benzin (E0 95) delle stazioni sul percorso, dalla pagina pubblica dei prezzi
# (/preise, aggiornata più spesso della pagina /standorte).
# Scrive ../etzel.json, che l'app mostra nelle note "pieno conveniente". Uso: python3 strumenti/etzel_prezzi.py
import json, os, re, html, subprocess, datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = 'https://etzelparkbenzin.ch/preise'
STAZIONI = {'ostermundigen': 'Ostermundigen BE', 'bellinzona': 'Bellinzona TI', 'dintikon': 'Dintikon AG'}

pagina = ''
for _ in range(3):
    r = subprocess.run(['curl', '-sS', '-L', '-m', '40', '-A', 'Mozilla/5.0', URL], capture_output=True, text=True, errors='ignore')
    pagina = r.stdout
    if 'E0 95' in pagina:
        break
testo = re.sub(r'<(script|style).*?</\1>', '', pagina, flags=re.S)
righe = [x.strip() for x in html.unescape(re.sub(r'<[^>]+>', '\n', testo)).split('\n') if x.strip()]
dati = {}
for sid, nome in STAZIONI.items():
    if nome not in righe:
        continue
    i = righe.index(nome)
    blocco = righe[i:i + 30]
    # "Stand" seguito da data (e ora), poi i prezzi
    k = next((j for j, x in enumerate(blocco) if x == 'Stand'), None)
    if k is None:
        continue
    m = re.match(r'(\d\d)\.(\d\d)\.(\d{4})', blocco[k + 1])
    e95 = next((blocco[j + 1] for j in range(k, len(blocco) - 1) if blocco[j] == 'E0 95'), None)
    if m and e95 and re.fullmatch(r'\d+\.\d+', e95):
        dati[sid] = {'e95': float(e95), 'data': f'{m.group(3)}-{m.group(2)}-{m.group(1)}'}
if not dati:
    print(json.dumps({'letto': False}))
    raise SystemExit(0)   # niente errore: l'app continua con l'ultimo file salvato
out = {'fonte': 'etzelparkbenzin.ch', 'verificato': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), 'stazioni': dati}
json.dump(out, open(os.path.join(BASE, 'etzel.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(out))
