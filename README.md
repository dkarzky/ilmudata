# Mobile Game Analytics Dashboard

## Project Overview
Aplikasi dashboard analitik untuk data mobile game in-app purchases yang memberikan insights mendalam tentang perilaku pengguna, demografi, dan pola monetisasi.

## Features
- **Real-time Analytics Dashboard**: Visualisasi interaktif menggunakan Plotly dan Flask
- **Comprehensive Data Analysis**: Analisis lengkap dari preprocessing hingga insights bisnis
- **Multiple Visualization Types**: Histogram, pie charts, scatter plots, bar charts sesuai rencana visualisasi
- **Responsive Design**: Dashboard yang mobile-friendly dengan Bootstrap
- **Key Performance Indicators**: Metrics penting seperti ARPU, ARPPU, conversion rate

## Project Structure
```
UTS/
├── mobile_game_inapp_purchases.csv    # Original dataset
├── mobile_game_analysis.ipynb         # Jupyter notebook dengan analisis lengkap
├── processed_mobile_game_data.csv     # Data yang sudah diproses
├── dashboard_data.json               # Data summary untuk dashboard
├── app.py                           # Flask application
├── wsgi.py                         # WSGI file untuk deployment
├── requirements.txt                # Python dependencies
├── templates/
│   └── dashboard.html             # HTML template untuk dashboard
└── README.md                     # This file
```

## Analysis Components

### 1. Data Preprocessing
- ✅ **Missing Value Handling**: Identifikasi dan treatment missing values
- ✅ **Outlier Detection**: Analisis outlier menggunakan IQR method
- ✅ **Data Quality Assessment**: Comprehensive data quality checks

### 2. Descriptive Statistics
- ✅ **Numerical Statistics**: Mean, median, mode, skewness, kurtosis
- ✅ **Categorical Analysis**: Frequency distributions dan proporsi
- ✅ **Business Metrics**: ARPU, ARPPU, conversion rate, revenue breakdown

### 3. Visualizations (Sesuai Rencana)
1. ✅ **Distribusi Age (Histogram)**: Melihat sebaran umur pemain
2. ✅ **Proporsi SpendingSegment (Pie Chart)**: Komposisi Non-spender, Low, Medium, High, Whale
3. ✅ **Top Negara berdasarkan SpendingSegment (Bar Chart)**: Identifikasi pasar utama
4. ✅ **Proporsi Gender (Pie Chart)**: Gambaran demografi dasar
5. ✅ **Spending per Kelompok Umur (Bar Chart)**: Segmentasi bernilai
6. ✅ **Relasi Umur vs Spending (Scatter Plot)**: Pola untuk segmentasi

### 4. Additional Analytics
- ✅ **Device & Platform Analysis**: iOS vs Android performance
- ✅ **Game Genre Insights**: Revenue per genre
- ✅ **Payment Method Analysis**: Preferred payment flows
- ✅ **Geographic Performance**: Country-wise metrics
- ✅ **User Engagement**: Session analysis dan retention proxy
- ✅ **Customer Lifetime Value**: Whale analysis dan high-value user characteristics

## Key Insights & Recommendations

### 📊 Key Findings
- **Demographics**: Player age distribution dan gender preferences
- **Monetization**: Whale users contribute disproportionate revenue share
- **Geographic**: Top markets by revenue dan user count
- **Engagement**: Session patterns yang korelasi dengan spending

### 🎯 Strategic Recommendations
1. **Product Strategy**: Focus pada genre dengan highest ARPPU
2. **Marketing Focus**: Target demographic dan geographic optimization
3. **Monetization**: Whale nurturing dan conversion improvement
4. **Retention**: Session optimization untuk high-value segments

## Installation & Setup

### Local Development
1. Clone atau download project files
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run Jupyter notebook untuk analysis:
   ```bash
   jupyter notebook mobile_game_analysis.ipynb
   ```
4. Run Flask app:
   ```bash
   python app.py
   ```
5. Open browser ke `http://localhost:5000`

## PythonAnywhere Deployment

### Step 1: Upload Files
1. Login ke PythonAnywhere account
2. Go to Files tab
3. Upload semua project files ke directory (e.g., `/home/yourusername/mysite/`)

### Step 2: Install Dependencies
1. Open Bash console di PythonAnywhere
2. Navigate ke project directory:
   ```bash
   cd /home/yourusername/mysite
   ```
3. Install requirements:
   ```bash
   pip3.10 install --user -r requirements.txt
   ```

### Step 3: Configure Web App
1. Go to Web tab di PythonAnywhere dashboard
2. Click "Add a new web app"
3. Choose "Manual configuration" dan Python 3.10
4. Set source code path: `/home/yourusername/mysite`
5. Edit WSGI file dengan konten dari `wsgi.py`
6. Update path di WSGI file sesuai dengan actual directory

### Step 4: Upload Data Files
Pastikan files berikut ada di directory:
- `processed_mobile_game_data.csv`
- `dashboard_data.json`

### Step 5: Reload & Test
1. Click "Reload" di Web tab
2. Visit your app URL: `https://yourusername.pythonanywhere.com`

## Dashboard Features

### Navigation Sections
1. **Overview**: KPI metrics dan comprehensive analytics
2. **Demographics**: Age dan gender analysis
3. **Monetization**: Spending segments, payment methods, device analysis
4. **Engagement**: Session analysis dan user behavior
5. **Geographic**: Country-wise performance metrics

### Interactive Elements
- **Real-time Charts**: Plotly interactive visualizations
- **Responsive Design**: Mobile-friendly interface
- **Auto-refresh**: KPI data refresh every 5 minutes
- **Loading States**: Smooth user experience with loading indicators

## Technical Stack
- **Backend**: Flask (Python web framework)
- **Frontend**: Bootstrap 5, HTML5, JavaScript
- **Visualization**: Plotly.js
- **Data Processing**: Pandas, NumPy
- **Deployment**: PythonAnywhere (WSGI)

## Data Processing Pipeline
1. **Raw Data**: mobile_game_inapp_purchases.csv (3,024 records, 13 features)
2. **Preprocessing**: Missing value treatment, outlier detection
3. **Feature Engineering**: Age groups, spending segments
4. **Analytics**: Statistical analysis dan business metrics
5. **Visualization**: Interactive charts dan dashboard
6. **Deployment**: Web-based dashboard untuk stakeholders

## Performance Metrics
- **Total Users**: 3,024
- **Data Quality**: ~98% completeness after preprocessing
- **Visualization Coverage**: 6+ chart types sesuai rencana
- **Response Time**: Optimized untuk fast loading
- **Scalability**: Ready untuk larger datasets

## Future Enhancements
- Real-time data streaming
- A/B testing framework
- Predictive analytics (churn prediction, LTV forecasting)
- Advanced segmentation algorithms
- Mobile app version

## Contact & Support
Untuk pertanyaan atau dukungan teknis, silakan hubungi team development.

---
**Generated by**: Mobile Game Analytics Team  
**Last Updated**: October 2025  
**Version**: 1.0