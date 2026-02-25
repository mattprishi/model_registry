import requests

API = "http://127.0.0.1:8000"

print("=" * 60)
print("ML Model Registry MVP - Test Suite")
print("=" * 60)

# 1. Проверка корневого эндпоинта
print("\n1. Testing root endpoint...")
r = requests.get(f"{API}/")
print(f"   Status: {r.status_code}")
print(f"   Response: {r.json()}")

# 2. Регистрация новой модели
print("\n2. Registering new model 'mlds_1/ranker'...")
r = requests.post(f"{API}/models", json={"name": "mlds_1/ranker"})
print(f"   Status: {r.status_code}")
if r.status_code == 200:
    print(f"   Model ID: {r.json()['id']}")
    print(f"   Created at: {r.json()['created_at']}")
else:
    print(f"   Error: {r.text}")

# 3. Загрузка версии v1 (файла и метрик)
print("\n3. Uploading model version v1...")
with open("requirements.txt", "rb") as f:
    r = requests.post(
        f"{API}/models/mlds_1/ranker/versions",
        data={"metrics": '{"accuracy": 0.85, "f1": 0.82}', "parameters": '{"lr": 0.01, "batch_size": 32}'},
        files={"file": ("requirements.txt", f)}
    )
print(f"   Status: {r.status_code}")
if r.status_code == 200:
    print(f"   Version: v{r.json()['version']}")
    print(f"   Storage path: {r.json()['path']}")
else:
    print(f"   Error: {r.text}")

# 4. Загрузка версии v2 (для тестирования версионирования)
print("\n4. Uploading model version v2...")
with open("requirements.txt", "rb") as f:
    r = requests.post(
        f"{API}/models/mlds_1/ranker/versions",
        data={"metrics": '{"accuracy": 0.91, "f1": 0.89}', "parameters": '{"lr": 0.005, "batch_size": 64}'},
        files={"file": ("requirements.txt", f)}
    )
print(f"   Status: {r.status_code}")
if r.status_code == 200:
    print(f"   Version: v{r.json()['version']}")
else:
    print(f"   Error: {r.text}")

# 5. Установка тега staging на v1
print("\n5. Setting 'staging' tag on version 1...")
r = requests.put(f"{API}/models/mlds_1/ranker/versions/1/tags/staging")
print(f"   Status: {r.status_code}")
if r.status_code == 200:
    print(f"   Tag '{r.json()['tag']}' assigned to version {r.json()['version']}")
else:
    print(f"   Error: {r.text}")

# 6. Промоушн в прод (ставим тег production на версию с ID 2)
print("\n6. Promoting version 2 to production...")
r = requests.put(f"{API}/models/mlds_1/ranker/versions/2/tags/production")
print(f"   Status: {r.status_code}")
if r.status_code == 200:
    print(f"   Tag '{r.json()['tag']}' assigned to version {r.json()['version']}")
else:
    print(f"   Error: {r.text}")

# 7. Скачивание staging версии
print("\n7. Downloading staging version...")
r = requests.get(f"{API}/models/mlds_1/ranker/staging/download")
print(f"   Status: {r.status_code}")
if r.status_code == 200:
    print(f"   Downloaded successfully! Size: {len(r.content)} bytes")
else:
    print(f"   Error: {r.text}")

# 8. Инференс: скачиваем прод версию
print("\n8. Downloading production version...")
r = requests.get(f"{API}/models/mlds_1/ranker/production/download")
print(f"   Status: {r.status_code}")
if r.status_code == 200:
    print(f"   Downloaded successfully! Size: {len(r.content)} bytes")
else:
    print(f"   Error: {r.text}")

print("\n" + "=" * 60)
print("Tests completed!")
print("=" * 60)
