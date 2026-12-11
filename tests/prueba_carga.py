import time
import urllib.request
import json
from concurrent.futures import ThreadPoolExecutor

URL_BASE = "http://localhost:8000"

def tarea_agendar(i):
    inicio = time.perf_counter()
    data = json.dumps({
        "documento_paciente": "10102020",
        "especialidad": "Medicina General",
        "fecha_hora": f"2026-12-16T07:{i%60:02d}:00",
        "sede": "Bogotá Norte"
    }).encode("utf-8")
    req = urllib.request.Request(f"{URL_BASE}/api/v1/citas", data=data, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=5) as resp:
        code = resp.status
    return ("CITA", code, (time.perf_counter() - inicio) * 1000)

def tarea_pdf(i):
    inicio = time.perf_counter()
    req = urllib.request.Request(f"{URL_BASE}/api/v1/laboratorio/pdf/10102020", method="POST")
    with urllib.request.urlopen(req, timeout=5) as resp:
        code = resp.status
    return ("PDF", code, (time.perf_counter() - inicio) * 1000)

if __name__ == "__main__":
    print("Iniciando simulación de pico asistencial (50 solicitudes concurrentes)...")
    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=15) as pool:
        futuros = [pool.submit(tarea_agendar, i) for i in range(35)] + [pool.submit(tarea_pdf, i) for i in range(15)]
        resultados = [f.result() for f in futuros]
    total_s = time.perf_counter() - t0
    latencias_citas = [r[2] for r in resultados if r[0] == "CITA"]
    latencias_pdf = [r[2] for r in resultados if r[0] == "PDF"]
    exitosos = sum(1 for r in resultados if r[1] == 200)
    print(f"Total solicitudes: {len(resultados)} | Exitosas (HTTP 200): {exitosos} | Tiempo total: {total_s:.2f} s")
    print(f"Latencia promedio Agendamiento: {sum(latencias_citas)/len(latencias_citas):.2f} ms (Máx: {max(latencias_citas):.2f} ms)")
    print(f"Latencia promedio Solicitud PDF: {sum(latencias_pdf)/len(latencias_pdf):.2f} ms (Máx: {max(latencias_pdf):.2f} ms)")
