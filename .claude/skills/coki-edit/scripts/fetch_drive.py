#!/usr/bin/env python3
"""Tải toàn bộ file trong một thư mục Google Drive (đã chia sẻ "Bất kỳ ai có link"),
hoặc một file Drive đơn lẻ, về thư mục OUT_DIR. Sau đó in thông tin từng video.

Dùng:  python fetch_drive.py "<link thư mục hoặc file Drive>" OUT_DIR

Ghi chú: tải trực tiếp qua drive.usercontent.google.com, vì nhiều môi trường chặn các máy chủ
doc-xx-docs.googleusercontent.com mà gdown hay chuyển hướng tới.
"""
import os, re, subprocess, sys, urllib.parse


def ensure_gdown():
    try:
        import gdown  # noqa
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "gdown"], check=True)


def list_folder(url):
    ensure_gdown()
    import gdown
    files = gdown.download_folder(url, skip_download=True, quiet=True)
    return [(f.id, f.path) for f in files]


def download(fid, dest):
    u = "https://drive.usercontent.google.com/download?" + urllib.parse.urlencode(
        {"id": fid, "export": "download", "confirm": "t"})
    subprocess.run(["curl", "-sS", "-L", "--fail", "-o", dest, u], check=True)


def main(link, out):
    os.makedirs(out, exist_ok=True)
    if "/folders/" in link:
        items = list_folder(link)
    else:
        m = re.search(r"/d/([\w-]+)|[?&]id=([\w-]+)", link)
        fid = next(g for g in m.groups() if g)
        items = [(fid, fid + ".mp4")]
    for fid, path in items:
        name = os.path.basename(path)
        dest = os.path.join(out, name)
        download(fid, dest)
        info = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                               "format=duration:stream=codec_type,width,height", "-of", "compact", dest],
                              capture_output=True, text=True).stdout.replace("\n", " ")
        print(f"{name}\t{os.path.getsize(dest)//1024} KB\t{info}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
