import requests
import sys
import os

def test_scan(image_paths, api_url="http://localhost:8000/scan"):
    if isinstance(image_paths, str):
        image_paths = [image_paths]
    
    files = []
    for path in image_paths:
        if not os.path.exists(path):
            print(f"Error: File {path} not found.")
            continue
        files.append(('files', open(path, 'rb')))

    if not files:
        print("No valid files to send.")
        return

    print(f"--- Sending {len(files)} file(s) to API ---")
    try:
        response = requests.post(api_url, files=files)
        if response.status_code == 200:
            print("Success!")
            import json
            print(json.dumps(response.json(), indent=2))
        else:
            print(f"Error {response.status_code}: {response.text}")
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the API. Is it running?")
    finally:
        for _, f in files:
            f.close()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 test_api.py <path_to_image1> [path_to_image2 ...]")
    else:
        test_scan(sys.argv[1:])
