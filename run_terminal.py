import requests

url = "http://127.0.0.1:5000/run"

code = 'print("Salom, Flask IDE!")'

res = requests.post(url, json={"code": code})
print(res.json())
