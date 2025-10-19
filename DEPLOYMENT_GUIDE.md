# 🚀 Deployment Guide ke PythonAnywhere

## 📋 Checklist Pre-Deployment
- ✅ Flask app sudah berjalan lokal (`python app.py`)
- ✅ Semua dependencies tercantum di `requirements.txt`
- ✅ Data files tersedia (`processed_mobile_game_data.csv`, `dashboard_data.json`)
- ✅ Template HTML sudah ditest

## 🌐 Step-by-Step Deployment ke PythonAnywhere

### Step 1: Setup Account
1. Daftar/Login ke [PythonAnywhere.com](https://www.pythonanywhere.com)
2. Pilih plan sesuai kebutuhan (Beginner account gratis sudah cukup)

### Step 2: Upload Project Files
1. Buka **Files** tab di dashboard
2. Navigate ke `/home/yourusername/`
3. Buat folder baru: `mkdir mobile-game-dashboard`
4. Upload semua files berikut:
   ```
   mobile-game-dashboard/
   ├── app.py
   ├── wsgi.py
   ├── requirements.txt
   ├── processed_mobile_game_data.csv
   ├── dashboard_data.json
   └── templates/
       └── dashboard.html
   ```

### Step 3: Install Dependencies
1. Buka **Consoles** tab
2. Start new **Bash console**
3. Navigate ke project directory:
   ```bash
   cd mobile-game-dashboard
   ```
4. Install requirements:
   ```bash
   pip3.10 install --user flask pandas plotly
   ```
   Atau:
   ```bash
   pip3.10 install --user -r requirements.txt
   ```

### Step 4: Configure Web App
1. Buka **Web** tab
2. Klik **"Add a new web app"**
3. Pilih domain name (e.g., `yourusername.pythonanywhere.com`)
4. Pilih **"Manual configuration"**
5. Pilih **Python 3.10**

### Step 5: Setup WSGI File
1. Di Web tab, klik pada **WSGI configuration file** link
2. Replace semua content dengan:
   ```python
   import sys
   import os

   # Path ke project directory
   project_home = '/home/yourusername/mobile-game-dashboard'
   if project_home not in sys.path:
       sys.path = [project_home] + sys.path

   # Change working directory
   os.chdir(project_home)

   from app import app as application

   if __name__ == "__main__":
       application.run()
   ```
3. **PENTING**: Ganti `yourusername` dengan username PythonAnywhere Anda
4. Save file

### Step 6: Configure Static Files (Optional)
1. Di Web tab, scroll ke **Static files** section
2. Add mapping:
   - URL: `/static/`
   - Directory: `/home/yourusername/mobile-game-dashboard/static/`
   (Jika ada static files seperti CSS/JS custom)

### Step 7: Test & Reload
1. Klik **"Reload yourusername.pythonanywhere.com"** button
2. Wait for reload to complete
3. Visit your app: `https://yourusername.pythonanywhere.com`

## 🔧 Troubleshooting Common Issues

### Error: "ImportError: No module named 'flask'"
**Solusi**:
```bash
pip3.10 install --user flask
```

### Error: "No such file or directory"
**Solusi**: 
- Pastikan semua files ter-upload dengan benar
- Check path di WSGI file
- Pastikan working directory benar

### Error: "FileNotFoundError: processed_mobile_game_data.csv"
**Solusi**:
- Upload file CSV ke directory yang sama dengan app.py
- Atau update path di app.py:
  ```python
  df = pd.read_csv('/home/yourusername/mobile-game-dashboard/processed_mobile_game_data.csv')
  ```

### Dashboard tidak load/blank page
**Solusi**:
1. Check error logs di **Web** tab → **Error log**
2. Pastikan `dashboard_data.json` ter-upload
3. Test endpoint individual: `/api/metrics`, `/api/age-distribution`

### Charts tidak tampil
**Solusi**:
1. Pastikan internet connection untuk CDN Plotly
2. Check browser console untuk JavaScript errors
3. Verify JSON data structure di endpoints

## 📱 Test Deployment

### Test Checklist
- [ ] Homepage loads (`/`)
- [ ] API endpoints respond (`/api/metrics`)
- [ ] Charts render properly
- [ ] Navigation works
- [ ] Mobile responsive
- [ ] Data accuracy

### URL Endpoints untuk Test
```
https://yourusername.pythonanywhere.com/
https://yourusername.pythonanywhere.com/api/metrics
https://yourusername.pythonanywhere.com/api/age-distribution
https://yourusername.pythonanywhere.com/api/spending-segments
```

## 🎯 Post-Deployment Optimizations

### Performance Tips
1. **Enable Gzip**: Add to Flask app:
   ```python
   from flask_compress import Compress
   Compress(app)
   ```

2. **Cache Control**: Add headers untuk static content
   ```python
   @app.after_request
   def add_header(response):
       response.cache_control.max_age = 300
       return response
   ```

3. **Lazy Loading**: Implement untuk charts yang berat

### Monitoring
1. Check **Web** tab untuk traffic stats
2. Monitor **Error log** untuk issues
3. Setup uptime monitoring (external service)

## 🔄 Update Process
Untuk update aplikasi:
1. Upload file baru via **Files** tab
2. Klik **Reload** di **Web** tab
3. Clear browser cache jika diperlukan

## 🆘 Support Resources
- [PythonAnywhere Help](https://help.pythonanywhere.com/)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Plotly.js Documentation](https://plotly.com/javascript/)

---
**Deployment Guide Version**: 1.0  
**Compatible with**: PythonAnywhere Free/Paid plans  
**Python Version**: 3.10+