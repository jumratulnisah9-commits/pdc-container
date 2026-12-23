# Pengujian Docker Cache Praktikum 14
import os
import socket
from multiprocessing import Pool, cpu_count
 
from flask import Flask, jsonify
 
from tasks import hitung_prima, prima_task, celery_app
 
app = Flask(__name__)
 
 
def hitung_rentang(r):
    awal, akhir = r
    return sum(1 for a in range(max(awal, 2), akhir)
               if all(a % i for i in range(2, int(a ** 0.5) + 1)))
 
 
@app.route("/")
def index():
    return jsonify(host=socket.gethostname(), cpu=cpu_count(), pid=os.getpid())
 
 
@app.route("/prima/<int:n>")
def prima(n):
    bagian = 4
    batas = [(i * n) // bagian for i in range(bagian + 1)]
    rentang = [(batas[i], batas[i + 1]) for i in range(bagian)]
    with Pool() as pool:
        hasil = pool.map(hitung_rentang, rentang)
    return jsonify(n=n, jumlah_prima=sum(hasil), host=socket.gethostname())
 
 
@app.route("/job/<int:n>")
def job(n):
    t = prima_task.delay(n)
    return jsonify(task_id=t.id, status="dikirim")
 
 
@app.route("/hasil/<task_id>")
def hasil(task_id):
    r = celery_app.AsyncResult(task_id)
    if r.status == "FAILURE":
        return jsonify(status=r.status, hasil=str(r.result))
    return jsonify(status=r.status, hasil=r.result if r.ready() else None)
 
 
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)