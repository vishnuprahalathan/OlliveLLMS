import requests, json, sys, time

BASE = 'http://localhost:8000'

def check_health():
    try:
        r = requests.get(f'{BASE}/health')
        print('Health check:', r.status_code, r.json())
    except Exception as e:
        print('Health error:', e)

def test_chat_stream():
    payload = {
        'message': 'Hello test email test@example.com',
        'provider': 'gemini',
        'model': 'gemini-1.5-flash'
    }
    url = f'{BASE}/api/v1/chat/completions/stream'
    try:
        with requests.post(url, json=payload, stream=True, timeout=30) as resp:
            print('Chat stream status:', resp.status_code)
            if resp.status_code != 200:
                print('Error body:', resp.text)
                return
            for line in resp.iter_lines(chunk_size=1024, decode_unicode=True):
                if line:
                    # Server‑Sent Events may start with "data:"
                    if line.startswith('data:'):
                        line = line[5:].strip()
                    print('Chunk:', line)
                    # stop after we see the redacted placeholder
                    if '[REDACTED_EMAIL]' in line:
                        break
    except Exception as e:
        print('Chat stream error:', e)

def check_frontend():
    try:
        r = requests.get('http://localhost:8501')
        print('Frontend status:', r.status_code)
        if r.status_code == 200:
            print('Frontend HTML snippet:', r.text[:200])
    except Exception as e:
        print('Frontend error:', e)

if __name__ == '__main__':
    check_health()
    test_chat_stream()
    check_frontend()
