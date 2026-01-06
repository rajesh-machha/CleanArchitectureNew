import hashlib, os

CACHE_DIR = "data/cache/"
os.makedirs(CACHE_DIR, exist_ok=True)

def get_cache_key(prompt: str):
    return hashlib.md5(prompt.encode()).hexdigest()

def check_cache(prompt: str):
    key = get_cache_key(prompt)
    path = os.path.join(CACHE_DIR, key + ".txt")
    if os.path.exists(path):
        with open(path, "r") as f:
            return f.read()
    return None

def save_cache(prompt: str, response: str):
    key = get_cache_key(prompt)
    path = os.path.join(CACHE_DIR, key + ".txt")
    with open(path, "w") as f:
        f.write(response)
