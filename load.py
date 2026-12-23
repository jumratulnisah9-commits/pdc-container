"""Kirim banyak tugas ke layanan, tunggu semuanya selesai, lalu laporkan waktu."""
import json
import sys
import time
import urllib.request
from collections import Counter
 
BASE = "http://localhost:5000"
 
 
def get(path):
    with urllib.request.urlopen(BASE + path, timeout=30) as r:
        return json.load(r)
 
 
def main():
    jumlah = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 400000
    mulai = time.perf_counter()
    ids = [get(f"/job/{n}")["task_id"] for _ in range(jumlah)]
    print(f"{jumlah} tugas dikirim dalam {time.perf_counter() - mulai:.2f} detik")
    sisa, beban = set(ids), Counter()
    while sisa:
        for tid in list(sisa):
            h = get(f"/hasil/{tid}")
            if h["status"] == "SUCCESS":
                beban[h["hasil"]["worker"]] += 1
                sisa.discard(tid)
            elif h["status"] == "FAILURE":
                print("GAGAL:", tid, h["hasil"])
                sisa.discard(tid)
        time.sleep(0.5)
    total = time.perf_counter() - mulai
    print(f"Selesai dalam {total:.2f} detik")
    for w, c in sorted(beban.items()):
        print(f"  worker {w}: {c} tugas")
 
 
if __name__ == "__main__":
    main()