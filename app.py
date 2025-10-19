from flask import Flask, render_template, jsonify
import pandas as pd
import numpy as np
import json
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.utils

app = Flask(__name__)

# Load and preprocess data
df = pd.read_csv('mobile_game_inapp_purchases.csv', delimiter=';')

# Data preprocessing
df_clean = df.copy()
# 1) Coerce numeric columns to proper numeric types and handle currency-like strings
numeric_cols = [
    'InAppPurchaseAmount',
    'Age',
    'SessionCount',
    'AverageSessionLength',
    'FirstPurchaseDaysAfterInstall'
]
for col in numeric_cols:
    if col in df_clean.columns:
        # remove any non-numeric characters like $, commas, spaces
        df_clean[col] = pd.to_numeric(
            df_clean[col].astype(str).str.replace(r'[^0-9\.-]', '', regex=True),
            errors='coerce'
        )

# 2) Fill numeric nulls with reasonable defaults
if 'Age' in df_clean.columns:
    df_clean['Age'] = df_clean['Age'].fillna(df_clean['Age'].median())
if 'InAppPurchaseAmount' in df_clean.columns:
    df_clean['InAppPurchaseAmount'] = df_clean['InAppPurchaseAmount'].fillna(0)
if 'FirstPurchaseDaysAfterInstall' in df_clean.columns:
    df_clean['FirstPurchaseDaysAfterInstall'] = df_clean['FirstPurchaseDaysAfterInstall'].fillna(0)

# 3) Clean categorical text columns
df_clean['Gender'] = df_clean['Gender'].fillna('Unknown')
df_clean['Country'] = df_clean['Country'].fillna('Unknown')
df_clean['Device'] = df_clean['Device'].fillna('Unknown')
df_clean['GameGenre'] = df_clean['GameGenre'].fillna('Unknown')
df_clean['PaymentMethod'] = df_clean['PaymentMethod'].fillna('No Purchase')
df_clean['LastPurchaseDate'] = df_clean['LastPurchaseDate'].fillna('No Purchase')
for col in ['Gender', 'Country', 'Device', 'GameGenre', 'PaymentMethod']:
    if col in df_clean.columns:
        df_clean[col] = df_clean[col].astype(str).str.strip()

# 4) Normalize gender to two canonical values (Male/Female) and mark others as Unknown
def _normalize_gender(val: str) -> str:
    v = str(val).strip().lower()
    if v in {"m", "male", "laki-laki", "pria"}:
        return "Male"
    if v in {"f", "female", "wanita", "perempuan"}:
        return "Female"
    return "Unknown"

if 'Gender' in df_clean.columns:
    df_clean['GenderNormalized'] = df_clean['Gender'].apply(_normalize_gender)
else:
    df_clean['GenderNormalized'] = 'Unknown'

# 5) Compute spending segment from InAppPurchaseAmount for consistency across all rows
def _compute_segment(amount: float) -> str:
    try:
        a = float(amount) if pd.notna(amount) else 0.0
    except Exception:
        a = 0.0
    if a <= 0:
        return 'No Purchase'
    if a <= 20:
        return 'Minnow'
    if a <= 100:
        return 'Dolphin'
    return 'Whale'

df_clean['SpendingSegmentComputed'] = df_clean['InAppPurchaseAmount'].apply(_compute_segment)

# Utility: build a placeholder figure when there's no data
def _no_data_fig(title: str, x_title: str = '', y_title: str = '', height: int = 400):
    fig = go.Figure()
    fig.update_layout(
        title={'text': title, 'x': 0.5, 'font': {'size': 18, 'color': '#2c3e50'}},
        xaxis_title=x_title,
        yaxis_title=y_title,
        template='plotly_white',
        height=height,
        margin=dict(l=60, r=40, t=80, b=60),
    )
    fig.add_annotation(
        text='No data available',
        xref='paper', yref='paper', x=0.5, y=0.5, showarrow=False,
        font=dict(size=16, color='#6c757d')
    )
    return fig

# Utility: ensure plain JSON lists (avoid numpy typed arrays in response)
def _sanitize(obj):
    # Recursively convert numpy/pandas objects to plain Python types
    if isinstance(obj, (np.ndarray,)):
        return obj.tolist()
    if isinstance(obj, (pd.Series, pd.Index)):
        return obj.tolist()
    if isinstance(obj, dict):
        return {k: _sanitize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_sanitize(v) for v in obj]
    return obj

def _fig_json(fig: go.Figure) -> str:
    obj = fig.to_plotly_json()
    obj = _sanitize(obj)
    return json.dumps(obj)

@app.route('/')
def index():
    # Calculate key metrics
    total_users = len(df_clean)
    paying_users = len(df_clean[df_clean['InAppPurchaseAmount'] > 0])
    total_revenue = df_clean['InAppPurchaseAmount'].sum()
    conversion_rate = (paying_users / total_users) * 100
    arpu = total_revenue / total_users
    arppu = total_revenue / paying_users if paying_users > 0 else 0
    
    metrics = {
        'total_users': f"{total_users:,}",
        'paying_users': f"{paying_users:,}",
        'total_revenue': f"${total_revenue:,.2f}",
        'conversion_rate': f"{conversion_rate:.2f}%",
        'arpu': f"${arpu:.2f}",
        'arppu': f"${arppu:.2f}"
    }
    
    return render_template('dashboard.html', metrics=metrics)

@app.route('/api/summary')
def get_summary():
    # Calculate summary metrics
    total_users = len(df_clean)
    paying_users = len(df_clean[df_clean['InAppPurchaseAmount'] > 0])
    total_revenue = df_clean['InAppPurchaseAmount'].sum()
    conversion_rate = (paying_users / total_users) * 100
    arpu = total_revenue / total_users
    arppu = total_revenue / paying_users if paying_users > 0 else 0
    
    summary_data = {
        'total_users': total_users,
        'paying_users': paying_users,
        'total_revenue': total_revenue,
        'conversion_rate': conversion_rate,
        'arpu': arpu,
        'arppu': arppu,
        'avg_age': df_clean['Age'].mean(),
        'avg_sessions': df_clean['SessionCount'].mean(),
        'total_countries': df_clean['Country'].nunique(),
        'whale_percentage': (
            len(df_clean[df_clean['SpendingSegmentComputed'] == 'Whale']) / len(df_clean)
        ) * 100 if len(df_clean) > 0 else 0
    }
    
    return jsonify(summary_data)

@app.route('/api/age_distribution')
def age_distribution():
    try:
        # Use histogram directly for robustness
        ages = df_clean['Age'].dropna()
        if ages.shape[0] == 0:
            fig = _no_data_fig('Distribusi Umur Pemain', 'Umur', 'Frekuensi')
            graphJSON = _fig_json(fig)
            return graphJSON
        # If ages are very sparse, use bar count per age (rounded)
        if ages.nunique() <= 5:
            counts = ages.round().value_counts().sort_index()
            fig = go.Figure(data=[
                go.Bar(x=counts.index.tolist(), y=counts.values.tolist(), marker_color='#667eea', name='Count')
            ])
        else:
            fig = go.Figure(data=[
                go.Histogram(
                    x=ages.tolist(),
                    nbinsx=30,
                    marker_color='#667eea',
                    name='Frekuensi'
                )
            ])
        
        fig.update_layout(
            title={
                'text': 'Distribusi Umur Pemain',
                'x': 0.5,
                'font': {'size': 18, 'color': '#2c3e50'}
            },
            xaxis_title='Umur',
            yaxis_title='Frekuensi',
            showlegend=False,
            template='plotly_white',
            autosize=True,
            height=400,
            margin=dict(l=60, r=40, t=80, b=60),
            font=dict(size=12),
            xaxis=dict(
                title_font=dict(size=14),
                tickfont=dict(size=11),
                showgrid=True,
                gridwidth=1,
                gridcolor='#e9ecef'
            ),
            yaxis=dict(
                title_font=dict(size=14),
                tickfont=dict(size=11),
                showgrid=True,
                gridwidth=1,
                gridcolor='#e9ecef'
            )
        )
        
        graphJSON = _fig_json(fig)
        return graphJSON
    except Exception as e:
        print(f"Error in age_distribution: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/spending_segments')
def spending_segments():
    try:
        # Use computed segment to include all rows consistently and show fixed order
        order = ['No Purchase', 'Minnow', 'Dolphin', 'Whale']
        spending_counts = (
            df_clean['SpendingSegmentComputed']
            .value_counts()
            .reindex(order, fill_value=0)
        )

        total_n = int(spending_counts.sum())
        if total_n == 0:
            fig = _no_data_fig('Proporsi SpendingSegment')
            graphJSON = _fig_json(fig)
            return graphJSON

        palette = {
            'No Purchase': '#a8a8a8',
            'Minnow': '#667eea',
            'Dolphin': '#22c55e',
            'Whale': '#ef4444',
        }
        colors = [palette[o] for o in order]

        fig = go.Figure(data=[
            go.Pie(
                labels=list(spending_counts.index), 
                values=spending_counts.values.tolist(),
                hole=0.35,
                marker_colors=colors,
                textinfo='label+percent+value',
                hovertemplate='%{label}<br>Count: %{value}<br>% of total: %{percent}<extra></extra>',
                textfont_size=12
            )
        ])
        
        fig.update_layout(
            title={
                'text': 'Proporsi SpendingSegment',
                'x': 0.5,
                'font': {'size': 18, 'color': '#2c3e50'}
            },
            showlegend=True,
            template='plotly_white',
            autosize=True,
            height=400,
            margin=dict(l=40, r=40, t=80, b=60),
            font=dict(size=12),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.25,
                xanchor="center",
                x=0.5
            )
        )
        # Add total N in the center
        fig.add_annotation(text=f'Total\nN={total_n:,}', showarrow=False, font=dict(size=14, color='#374151'))
        
        graphJSON = _fig_json(fig)
        return graphJSON
    except Exception as e:
        print(f"Error in spending_segments: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/top_countries')
def top_countries():
    country_spending = (
        df_clean.groupby('Country', observed=True)['InAppPurchaseAmount']
        .sum()
        .sort_values(ascending=False)
        .head(15)
    )
    if country_spending.shape[0] == 0:
        fig = _no_data_fig('Top Countries by Revenue', 'Total Spending ($)', 'Country')
        graphJSON = _fig_json(fig)
        return graphJSON
    fig = px.bar(
        x=country_spending.values.tolist(),
        y=country_spending.index.tolist(),
        orientation='h',
        # Hilangkan judul internal karena sudah ada judul pada card HTML
        title=None,
        labels={'x': 'Total Spending ($)', 'y': 'Country'}
    )
    fig.update_layout(
        template='plotly_white',
        height=420,
        # Kurangi top margin agar plot tidak terlalu ke bawah
        margin=dict(l=100, r=40, t=20, b=60),
        xaxis_title='Total Spending ($)',
        yaxis_title='Country',
        yaxis=dict(automargin=True)
    )
    graphJSON = _fig_json(fig)
    return graphJSON

@app.route('/api/gender_distribution')
def gender_distribution():
    try:
        # Use normalized gender and include the full dataset
        order = ['Male', 'Female']
        gender_counts = (
            df_clean['GenderNormalized']
            .value_counts()
            .reindex(order, fill_value=0)
        )

        total_n = int(gender_counts.sum())
        if total_n == 0:
            fig = _no_data_fig('Proporsi Gender')
            graphJSON = _fig_json(fig)
            return graphJSON

        palette = {'Male': '#3b82f6', 'Female': '#a855f7'}
        colors = [palette[o] for o in order]

        fig = go.Figure(data=[
            go.Pie(
                labels=list(gender_counts.index), 
                values=gender_counts.values.tolist(),
                hole=0.35,
                marker_colors=colors,
                textinfo='label+percent+value',
                hovertemplate='%{label}<br>Count: %{value}<br>% of total: %{percent}<extra></extra>',
                textfont_size=12
            )
        ])
        
        fig.update_layout(
            title={
                'text': 'Proporsi Gender',
                'x': 0.5,
                'font': {'size': 18, 'color': '#2c3e50'}
            },
            showlegend=True,
            template='plotly_white',
            autosize=True,
            height=400,
            margin=dict(l=40, r=40, t=80, b=60),
            font=dict(size=12),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.25,
                xanchor="center",
                x=0.5
            )
        )

        # Add total N in the center
        fig.add_annotation(text=f'Total\nN={total_n:,}', showarrow=False, font=dict(size=14, color='#374151'))
        graphJSON = _fig_json(fig)
        return graphJSON
    except Exception as e:
        print(f"Error in gender_distribution: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/age_spending')
def age_spending():
    try:
        # Create age groups for better visualization
        df_copy = df_clean.copy()
        df_copy['AgeGroup'] = pd.cut(df_copy['Age'], bins=[0, 18, 25, 35, 45, 100], 
                                    labels=['<18', '18-25', '26-35', '36-45', '>45'])
        age_group_spending = df_copy.groupby('AgeGroup', observed=True)['InAppPurchaseAmount'].mean().dropna()

        if age_group_spending.shape[0] == 0:
            fig = _no_data_fig('Rata-rata Spending per Kelompok Umur', 'Kelompok Umur', 'Rata-rata Spending ($)')
            graphJSON = _fig_json(fig)
            return graphJSON
        
        fig = go.Figure(data=[
            go.Bar(
                x=age_group_spending.index, 
                y=age_group_spending.values,
                marker_color='#667eea',
                text=[f'${val:.2f}' for val in age_group_spending.values],
                textposition='outside'
            )
        ])
        
        fig.update_layout(
            title={
                'text': 'Rata-rata Spending per Kelompok Umur',
                'x': 0.5,
                'font': {'size': 18, 'color': '#2c3e50'}
            },
            xaxis_title='Kelompok Umur',
            yaxis_title='Rata-rata Spending ($)',
            template='plotly_white',
            autosize=True,
            height=400,
            showlegend=False,
            margin=dict(l=60, r=40, t=80, b=60),
            font=dict(size=12),
            xaxis=dict(
                title_font=dict(size=14),
                tickfont=dict(size=11),
                showgrid=True,
                gridwidth=1,
                gridcolor='#e9ecef'
            ),
            yaxis=dict(
                title_font=dict(size=14),
                tickfont=dict(size=11),
                showgrid=True,
                gridwidth=1,
                gridcolor='#e9ecef'
            )
        )
        
        graphJSON = _fig_json(fig)
        return graphJSON
    except Exception as e:
        print(f"Error in age_spending: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/age_vs_spending_scatter')
def age_vs_spending_scatter():
    try:
        # Sample data untuk performance yang lebih baik
        base = df_clean[['Age','InAppPurchaseAmount','SpendingSegmentComputed']].dropna()
        # Fokus pada paying users agar terlihat korelasinya
        base = base[base['InAppPurchaseAmount'] > 0]
        if base.shape[0] == 0:
            fig = _no_data_fig('Relasi Umur vs Spending', 'Umur', 'InApp Purchase Amount ($)')
            graphJSON = _fig_json(fig)
            return graphJSON
        sample_df = base.sample(n=min(1000, base.shape[0]), random_state=42)

        fig = go.Figure()

        # Scatter by segment
        colors = {'Minnow': 'blue', 'Dolphin': 'green', 'Whale': 'red', 'No Purchase': 'gray'}
        for segment in sample_df['SpendingSegmentComputed'].unique():
            segment_data = sample_df[sample_df['SpendingSegmentComputed'] == segment]
            fig.add_trace(go.Scatter(
                x=segment_data['Age'].tolist(),
                y=segment_data['InAppPurchaseAmount'].tolist(),
                mode='markers',
                name=segment,
                marker=dict(color=colors.get(segment, 'gray'), size=6, opacity=0.5)
            ))

        # Fallback/overlay: average spending per integer age
        avg_by_age = base.copy()
        avg_by_age['AgeInt'] = avg_by_age['Age'].round().astype(int)
        mean_series = avg_by_age.groupby('AgeInt')['InAppPurchaseAmount'].mean().sort_index()
        if mean_series.shape[0] > 0:
            fig.add_trace(go.Scatter(
                x=mean_series.index.tolist(),
                y=mean_series.values.tolist(),
                mode='lines+markers',
                name='Rata-rata per Umur',
                line=dict(color='#111827', width=2),
                marker=dict(color='#111827', size=5)
            ))

        fig.update_layout(
            title='Relasi Umur vs Spending',
            xaxis_title='Umur',
            yaxis_title='InApp Purchase Amount ($)',
            template='plotly_white',
            height=400,
            showlegend=True
        )
        graphJSON = _fig_json(fig)
        return graphJSON
    except Exception as e:
        print(f"Error in age_vs_spending_scatter: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/device_analysis')
def device_analysis():
    # Use paying users only for average spending by device to reflect monetization
    paying = df_clean[df_clean['InAppPurchaseAmount'] > 0]
    device_spending = paying.groupby('Device', observed=True)['InAppPurchaseAmount'].mean().sort_values(ascending=False)
    if device_spending.shape[0] == 0:
        fig = _no_data_fig('Average Spending by Device', 'Device', 'Average Spending ($)')
        graphJSON = _fig_json(fig)
        return graphJSON
    fig = px.bar(
    x=device_spending.index.tolist(),
    y=device_spending.values.tolist(),
        title='Average Spending by Device',
        labels={'x': 'Device', 'y': 'Average Spending ($)'}
    )
    fig.update_layout(
        template='plotly_white',
        height=420,
        margin=dict(l=60, r=40, t=60, b=60)
    )
    graphJSON = _fig_json(fig)
    return graphJSON

@app.route('/api/genre_analysis')
def genre_analysis():
    # Use paying users only for average spending by genre
    paying = df_clean[df_clean['InAppPurchaseAmount'] > 0]
    genre_spending = (
        paying.groupby('GameGenre', observed=True)['InAppPurchaseAmount']
        .mean()
        .sort_values(ascending=False)
        .head(10)
    )
    if genre_spending.shape[0] == 0:
        fig = _no_data_fig('Top 10 Genres by Average Spending', 'Average Spending ($)', 'Game Genre')
        graphJSON = _fig_json(fig)
        return graphJSON
    fig = px.bar(
        x=genre_spending.values.tolist(),
        y=genre_spending.index.tolist(),
        orientation='h',
        title='Top 10 Genres by Average Spending',
        labels={'x': 'Average Spending ($)', 'y': 'Game Genre'}
    )
    fig.update_layout(
        template='plotly_white',
        height=420,
        margin=dict(l=80, r=40, t=60, b=60)
    )
    graphJSON = _fig_json(fig)
    return graphJSON

@app.route('/api/payment_methods')
def payment_methods():
    payment_data = df_clean[df_clean['PaymentMethod'] != 'No Purchase']['PaymentMethod'].value_counts()
    if payment_data.shape[0] == 0:
        fig = _no_data_fig('Distribusi Payment Method', 'Payment Method', 'Count')
        graphJSON = _fig_json(fig)
        return graphJSON
    fig = px.bar(
        x=payment_data.index.tolist(),
        y=payment_data.values.tolist(),
        title='Distribusi Payment Method',
        labels={'x': 'Payment Method', 'y': 'Count'}
    )
    fig.update_xaxes(tickangle=45)
    fig.update_layout(
        template='plotly_white',
        height=420,
        margin=dict(l=60, r=40, t=60, b=80)
    )
    graphJSON = _fig_json(fig)
    return graphJSON

@app.route('/api/session_analysis')
def session_analysis():
    base = df_clean[['SessionCount','InAppPurchaseAmount']].dropna()
    base = base[base['InAppPurchaseAmount'] > 0]
    if base.shape[0] == 0:
        fig = _no_data_fig('User Session Analysis', 'Session Count', 'InApp Purchase Amount ($)', height=420)
        graphJSON = _fig_json(fig)
        return graphJSON

    # Bucketize session counts for clearer aggregation
    bins = [0, 5, 10, 15, 100]
    labels = ['0-5', '6-10', '11-15', '16+']
    base = base.copy()
    base['SessionBucket'] = pd.cut(base['SessionCount'], bins=bins, labels=labels, include_lowest=True, right=True)
    avg_spend = base.groupby('SessionBucket', observed=True)['InAppPurchaseAmount'].mean().reindex(labels)

    fig = go.Figure(data=[
        go.Bar(x=avg_spend.index.tolist(), y=avg_spend.values.tolist(), marker_color='#667eea', text=[f'$ {v:.2f}' if pd.notna(v) else '-' for v in avg_spend.values], textposition='outside')
    ])
    fig.update_layout(
        title='Average Spending per Session Bucket',
        xaxis_title='Session Count Bucket',
        yaxis_title='Average In-App Purchase ($)',
        template='plotly_white',
        height=420,
        margin=dict(l=60, r=40, t=60, b=60),
        showlegend=False
    )
    graphJSON = _fig_json(fig)
    return graphJSON

@app.route('/api/comprehensive_metrics')
def comprehensive_metrics():
    try:
        # Simplified version untuk menghindari loading lama
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Top 10 Countries by Revenue', 'Revenue by Spending Segment', 
                           'Session Length Distribution', 'Average Spending by Device'),
            specs=[[{"type": "bar"}, {"type": "bar"}],
                   [{"type": "histogram"}, {"type": "bar"}]]
        )
        
        # Top countries by revenue
        country_revenue = df_clean.groupby('Country', observed=True)['InAppPurchaseAmount'].sum().sort_values(ascending=False).head(10)
        fig.add_trace(
            go.Bar(x=country_revenue.index, y=country_revenue.values, name='Revenue'),
            row=1, col=1
        )
        
        # Revenue by spending segment
        segment_revenue = df_clean.groupby('SpendingSegmentComputed', observed=True)['InAppPurchaseAmount'].sum().sort_values(ascending=False)
        fig.add_trace(
            go.Bar(x=segment_revenue.index, y=segment_revenue.values, name='Segment Revenue'),
            row=1, col=2
        )
        
        # Session length distribution (sample for performance)
        session_sample = df_clean['AverageSessionLength'].dropna().sample(
            n=min(1000, df_clean['AverageSessionLength'].dropna().shape[0]), random_state=42
        )
        fig.add_trace(
            go.Histogram(x=session_sample, name='Session Length', nbinsx=20),
            row=2, col=1
        )
        
        # Average spending by device
        paying_local = df_clean[df_clean['InAppPurchaseAmount'] > 0]
        device_spending = paying_local.groupby('Device', observed=True)['InAppPurchaseAmount'].mean().sort_values(ascending=False)
        fig.add_trace(
            go.Bar(x=device_spending.index, y=device_spending.values, name='Device Spending'),
            row=2, col=2
        )
        
        fig.update_layout(
            height=600, 
            showlegend=False,
            template='plotly_white',
            title_text="Comprehensive Business Metrics"
        )
        
        graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        return graphJSON
    except Exception as e:
        print(f"Error in comprehensive_metrics: {e}")
        return jsonify({'error': str(e)}), 500
    
    fig.add_trace(
        go.Bar(x=arppu_by_age.index, y=arppu_by_age.values, name='ARPPU'),
        row=1, col=2
    )
    
    # Session length distribution
    fig.add_trace(
        go.Histogram(x=df['AverageSessionLength'], name='Session Length'),
        row=2, col=1
    )
    
    # Revenue by spending segment
    segment_revenue = df.groupby('SpendingSegment')['InAppPurchaseAmount'].sum()
    fig.add_trace(
        go.Bar(x=segment_revenue.index, y=segment_revenue.values, name='Total Revenue'),
        row=2, col=2
    )
    
    fig.update_layout(height=800, showlegend=False, title_text="Comprehensive Business Metrics")
    graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
    return graphJSON

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)