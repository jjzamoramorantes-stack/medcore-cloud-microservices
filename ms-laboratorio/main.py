import time
import uuid
from fastapi import FastAPI, BackgroundTasks

app = FastAPI(title="MedCore - MS Laboratorio Clínico", version="1.0.0")
REPORTES = {}

def generar_pdf_asincrono(reporte_id: str, documento: str):
    # Simula renderizado intensivo de reporte clínico aislado en background
    time.sleep(1.5)
    REPORTES[reporte_id] = {
        "reporte_id": reporte_id,
        "documento": documento,
        "estado": "LISTO_PARA_DESCARGA",
        "url_archivo": f"https://storage.saludvital.co/resultados/{reporte_id}.pdf"
    }

@app.get("/health")
def health():
    return {"status": "healthy", "service": "ms-laboratorio"}

@app.post("/resultados/solicitar-pdf/{documento}")
def solicitar_reporte_pdf(documento: str, background_tasks: BackgroundTasks):
    reporte_id = f"LAB-{str(uuid.uuid4())[:6].upper()}"
    REPORTES[reporte_id] = {"reporte_id": reporte_id, "documento": documento, "estado": "PROCESANDO"}
    background_tasks.add_task(generar_pdf_asincrono, reporte_id, documento)
    return {"mensaje": "Solicitud en cola asíncrona", "reporte_id": reporte_id, "estado": "PROCESANDO"}

@app.get("/resultados/{reporte_id}")
def consultar_estado_reporte(reporte_id: str):
    return REPORTES.get(reporte_id, {"error": "Reporte no encontrado"})
