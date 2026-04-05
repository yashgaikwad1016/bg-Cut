import requests
import os
import sys

# Try to find a file in static/shared to test with
# Assuming script is run from project root
shared_dir = os.path.join("backend", "static", "shared")
try:
    files = os.listdir(shared_dir)
except FileNotFoundError:
    print(f"Directory not found: {shared_dir}")
    sys.exit(1)

if not files:
    print("No files in static/shared")
    sys.exit(1)

filename = files[0]
print(f"Testing with file: {filename}")

# Assuming server is running on localhost:8000 for this test
url = f"http://localhost:8000/m/{filename}"

try:
    response = requests.get(url)
    print(f"Status Code: {response.status_code}")
    print("Response Body:")
    print(response.text)
except requests.exceptions.ConnectionError:
    print("Failed to connect: Connection refused. Is the server running?")
except Exception as e:
    print(f"Error: {e}")
