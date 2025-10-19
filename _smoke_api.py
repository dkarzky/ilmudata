from app import app
import json

c = app.test_client()
endpoints = [
    '/api/summary',
    '/api/gender_distribution',
    '/api/spending_segments',
    '/api/age_spending',
    '/api/payment_methods',
    '/api/device_analysis',
    '/api/genre_analysis',
    '/api/top_countries',
    '/api/age_distribution',
    '/api/session_analysis',
]
for ep in endpoints:
    r = c.get(ep)
    print('---', ep, r.status_code)
    if r.status_code != 200:
        print(r.get_data(as_text=True)[:400])
        continue
    try:
        obj = json.loads(r.get_data())
        data = obj.get('data')
        if data:
            print('trace count:', len(data))
    except Exception:
        pass
