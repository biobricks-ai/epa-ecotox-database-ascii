import requests
import zipfile
import os

url = "https://gaftp.epa.gov/ecotox/ecotox_ascii_12_11_2025.zip"
download_dir = "download"
zip_path = os.path.join(download_dir, "ecotox.zip")

os.makedirs(download_dir, exist_ok=True)

print(f"Downloading {url}...")
response = requests.get(url, stream=True)
response.raise_for_status()

with open(zip_path, "wb") as f:
    for chunk in response.iter_content(chunk_size=8192):
        f.write(chunk)

print("Extracting zip file...")
with zipfile.ZipFile(zip_path, 'r') as zip_ref:
    zip_ref.extractall(download_dir)

print("Download and extraction complete.")
