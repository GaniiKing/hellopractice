import requests
import json

payload = {
    "name": "rangam",
}

# Set the Content-Type header to application/json
headers = {'Content-type': 'application/json'}

res = requests.post(url="http://127.0.0.1:4483/reddygreetings",
                    data=json.dumps(payload), headers=headers)

try:
    res.raise_for_status()
except requests.exceptions.RequestException as e:
    print("An error occurred:", e)
else:
    print(res.content)