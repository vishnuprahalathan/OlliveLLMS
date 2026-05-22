import requests, json, sys

BASE = 'http://localhost:8000'

def check_health():
    try:
        r = requests.get(f'{BASE}/health')
        print('Health status:', r.status_code, r.json())
    except Exception as e:
        print('Health check error:', e)

def test_chat():
    payload = {
        'message': 'Hello test email test@example.com',
        'provider': 'gemini',
        'model': 'gemini-1.5-flash'
    }
    try:
        # streaming endpoint
        r = requests.post(f'{BASE}/api/v1/chat/completions/stream', json=payload, stream=True, timeout=15)
        print('Chat response status:', r.status_code)
        if r.status_code == 200:
            for line in r.iter_lines():
                if line:
                    decoded = line.decode('utf-8')
                    print('Chunk:', decoded)
                    # stop after first chunk containing REDACTED placeholder
                    if '[REDACTED_EMAIL]' in decoded:
                        break
        else:
            print('Error response:', r.text)
    except Exception as e:
        print('Chat test error:', e)

if __name__ == '__main__':
    check_health()
    test_chat()
