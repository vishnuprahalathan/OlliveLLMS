import json, urllib.request, sys
url='http://localhost:8000/api/v1/chat/completions/stream'
payload={"message":"Hello test email test@example.com","provider":"gemini","model":"gemini-1.5-flash","stream":False}
data=json.dumps(payload).encode('utf-8')
req=urllib.request.Request(url, data=data, headers={'Content-Type':'application/json'}, method='POST')
try:
    with urllib.request.urlopen(req) as resp:
        sys.stdout.buffer.write(resp.read())
except Exception as e:
    print('Error:', e)
