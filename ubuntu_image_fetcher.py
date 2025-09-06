import requests
import os
import hashlib
from urllib.parse import urlparse

# Directory to store images
SAVE_DIR = "Fetched_Images"

def get_file_hash(content):
    """Generate SHA256 hash for duplicate detection."""
    return hashlib.sha256(content).hexdigest()

def fetch_image(url, seen_hashes):
    try:
        response = requests.get(url, timeout=10, stream=True)
        response.raise_for_status()

        # ---- Security precautions ----
        # 1. Check Content-Type (must start with "image/")
        content_type = response.headers.get("Content-Type", "")
        if not content_type.startswith("image/"):
            print(f"✗ Skipped {url} (not an image, type={content_type})")
            return

        # 2. Check Content-Length (limit to e.g. 5 MB)
        content_length = response.headers.get("Content-Length")
        if content_length and int(content_length) > 5 * 1024 * 1024:
            print(f"✗ Skipped {url} (file too large: {int(content_length) / (1024*1024):.2f} MB)")
            return

        # Read content
        content = response.content

        # 3. Prevent duplicates by hash
        file_hash = get_file_hash(content)
        if file_hash in seen_hashes:
            print(f"✗ Skipped {url} (duplicate image)")
            return
        seen_hashes.add(file_hash)

        # Extract filename
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)
        if not filename:
            filename = f"downloaded_{file_hash[:8]}.jpg"  # fallback unique name

        filepath = os.path.join(SAVE_DIR, filename)

        # Save file
        with open(filepath, 'wb') as f:
            f.write(content)

        print(f"✓ Saved: {filename} from {url}")

    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error for {url}: {e}")
    except Exception as e:
        print(f"✗ Unexpected error for {url}: {e}")

def main():
    print("Welcome to the Ubuntu Image Fetcher (Multi-URL Edition)")
    print("Mindfully collecting images from the web\n")

    # Get multiple URLs
    urls = input("Enter image URLs (separated by spaces or commas): ").replace(",", " ").split()

    # Create save directory
    os.makedirs(SAVE_DIR, exist_ok=True)

    seen_hashes = set()

    for url in urls:
        fetch_image(url, seen_hashes)

    print("\n✓ Done. Connection strengthened. Community enriched.")

if __name__ == "__main__":
    main()
