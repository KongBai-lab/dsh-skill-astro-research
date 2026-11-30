"""多线程下载（MIST 网格/等时线等大文件，8 线程 Range + 断点续传）。
用法（Linux bash）：
  setsid python3 <本脚本> "<url>" > dl.log 2>&1 < /dev/null &
输出：与脚本同目录的 <basename>（分块 .cNNNNN 自动合并且删除）。
"""
import os
import ssl
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

URL = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, os.path.basename(URL))
CHUNK = 2 * 1024 * 1024
THREADS = 8
UA = "Wget/1.21.4"
CTX = ssl._create_unverified_context()


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def total_size():
    req = urllib.request.Request(URL, headers={"User-Agent": UA, "Range": "bytes=0-0"})
    with urllib.request.urlopen(req, context=CTX, timeout=60) as r:
        return int(r.headers["Content-Range"].split("/")[-1])


def fetch(i):
    b = i * CHUNK
    e = min(b + CHUNK, TOTAL) - 1
    path = os.path.join(HERE, ".c%05d" % i)
    if os.path.exists(path) and os.path.getsize(path) == e - b + 1:
        return 0
    req = urllib.request.Request(URL, headers={"User-Agent": UA, "Range": "bytes=%d-%d" % (b, e)})
    with urllib.request.urlopen(req, context=CTX, timeout=300) as r:
        data = r.read()
    with open(path, "wb") as f:
        f.write(data)
    return len(data)


TOTAL = total_size()
n = (TOTAL + CHUNK - 1) // CHUNK
log("目标 %s（%.1f MB，%d 块，%d 线程）" % (os.path.basename(URL), TOTAL / 1e6, n, THREADS))

t0 = time.time()
done = 0
with ThreadPoolExecutor(THREADS) as ex:
    for got in ex.map(fetch, range(n), chunksize=1):
        done += 1
        if done % 10 == 0 or done == n:
            el = time.time() - t0
            log("块 %d/%d（%.0f%%），约 %.0f KB/s" % (done, n, 100.0 * done / n, done * CHUNK / max(el, 1) / 1024))

log("合并 ...")
with open(OUT, "wb") as out:
    for i in range(n):
        p = os.path.join(HERE, ".c%05d" % i)
        with open(p, "rb") as f:
            while True:
                buf = f.read(8 * 1024 * 1024)
                if not buf:
                    break
                out.write(buf)
        os.remove(p)
log("完成：%s（%.1f MB，用时 %.1f 分钟）" % (OUT, os.path.getsize(OUT) / 1e6, (time.time() - t0) / 60))
