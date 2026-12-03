"""학교 사이트(nas.seoultech.ac.kr)에 있는 사진을 저장소 assets/img/ 로 옮기고 data/*.yml 의 주소를 바꾼다.

GitHub Actions 의 'Fetch images from school site' 작업에서 한 번 실행한다 (수동 실행).
"""
import hashlib
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATTERN = re.compile(r"https://nas\.seoultech\.ac\.kr/[^\s\"'\]]+")


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read(), r.headers.get("Content-Type", "")


def ext_for(url, ctype):
    m = re.search(r"\.(jpe?g|png|gif|webp)$", url.split("?")[0], re.I)
    if m:
        return "." + m.group(1).lower()
    return {"image/png": ".png", "image/gif": ".gif", "image/webp": ".webp"}.get(ctype.split(";")[0], ".jpg")


def main():
    done = {}
    for yml in sorted((ROOT / "data").glob("*.yml")):
        text = yml.read_text(encoding="utf-8")
        for url in sorted(set(PATTERN.findall(text))):
            if url not in done:
                data, ctype = fetch(url)
                name = hashlib.sha1(url.encode()).hexdigest()[:12] + ext_for(url, ctype)
                sub = {"gallery": "gallery", "people": "people"}.get(yml.stem, "site")
                out = ROOT / "assets" / "img" / sub / name
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(data)
                done[url] = f"assets/img/{sub}/{name}"
                print(f"{url} -> {done[url]} ({len(data)} bytes)")
            text = text.replace(url, done[url])
        yml.write_text(text, encoding="utf-8")
    print(f"{len(done)} images saved")


if __name__ == "__main__":
    main()
