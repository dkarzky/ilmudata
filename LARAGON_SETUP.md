# Setup Flask Dashboard di Laragon

## Langkah-langkah untuk menjalankan Mobile Game Analysis Dashboard di Laragon:

### 1. Persiapan Environment
```bash
# Pastikan Python sudah terinstall di Laragon
# Biasanya di: C:\laragon\bin\python\python-3.x.x\

# Buka Terminal di Laragon (klik Terminal button)
# Atau buka CMD/PowerShell dan navigate ke folder project
cd d:\laragon\www\ilmudata\UTS
```

### 2. Install Dependencies
```bash
# Install Flask dan dependencies lainnya
pip install flask pandas plotly numpy seaborn matplotlib scipy

# Atau jika ada requirements.txt:
pip install -r requirements.txt
```

### 3. Jalankan Flask App
```bash
# Method 1: Jalankan langsung
python app.py

# Method 2: Menggunakan flask command
set FLASK_APP=app.py
set FLASK_ENV=development
flask run --host=0.0.0.0 --port=5000

# Method 3: Dengan debug mode
python -c "from app import app; app.run(debug=True, host='0.0.0.0', port=5000)"
```

### 4. Akses Dashboard
Setelah Flask berjalan, buka browser dan akses:
- **Local**: `http://localhost:5000` atau `http://127.0.0.1:5000`
- **Network**: `http://[YOUR_IP]:5000` (untuk akses dari device lain di network yang sama)

### 5. Endpoint API yang Tersedia:
- `/` - Dashboard utama
- `/api/summary` - Data summary JSON
- `/api/age_distribution` - Grafik distribusi umur
- `/api/spending_segments` - Grafik spending segments
- `/api/top_countries` - Grafik top countries
- `/api/gender_distribution` - Grafik distribusi gender
- `/api/age_spending` - Grafik umur vs spending
- `/api/comprehensive_metrics` - Metrics komprehensif

### 6. File Structure yang Dibutuhkan:
```
d:\laragon\www\ilmudata\UTS\
├── app.py                          # Flask application
├── mobile_game_inapp_purchases.csv # Dataset asli
├── processed_mobile_game_data.csv  # Dataset yang sudah diproses (optional)
├── requirements.txt                # Dependencies
├── templates/
│   └── dashboard.html              # Template HTML
└── static/                         # CSS, JS files (optional)
```

### 7. Troubleshooting:

#### Error: Module not found
```bash
pip install flask pandas plotly
```

#### Error: Port already in use
```bash
# Ganti port di app.py atau gunakan port lain
python -c "from app import app; app.run(debug=True, host='0.0.0.0', port=8080)"
```

#### Error: Dataset not found
Pastikan file `mobile_game_inapp_purchases.csv` ada di folder yang sama dengan `app.py`

#### Error: Template not found
Pastikan folder `templates` dan file `dashboard.html` ada

### 8. Integrasi dengan Laragon Web Server

Jika ingin mengintegrasikan dengan Apache/Nginx di Laragon, buat file `.htaccess`:

```apache
RewriteEngine On
RewriteCond %{REQUEST_URI} !^/static
RewriteRule ^(.*)$ http://localhost:5000/$1 [P,L]
```

### 9. Auto-start dengan Laragon
Buat batch file `start_flask.bat`:
```batch
@echo off
cd /d "d:\laragon\www\ilmudata\UTS"
python app.py
pause
```

Kemudian tambahkan ke Laragon startup atau jalankan manual.

## Tips:
1. **Development**: Gunakan `debug=True` untuk development
2. **Production**: Set `debug=False` dan gunakan proper WSGI server
3. **Data Update**: Jika data berubah, restart Flask app
4. **Performance**: Untuk dataset besar, consider caching atau database
5. **Security**: Untuk production, tambahkan proper authentication

## Akses Quick:
- Dashboard: http://localhost:5000
- Laragon Panel: http://localhost/
- Terminal Laragon: Klik "Terminal" di Laragon Quick App

Selamat menggunakan! 🚀