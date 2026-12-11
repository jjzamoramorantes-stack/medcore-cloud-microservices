import os
import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="MedCore - API Gateway SaludVital IPS", version="1.0.0")

AUTH_URL = os.getenv("AUTH_SERVICE_URL", "http://ms-auth-pacientes:8000")
CITAS_URL = os.getenv("CITAS_SERVICE_URL", "http://ms-agendamiento:8000")
LAB_URL = os.getenv("LAB_SERVICE_URL", "http://ms-laboratorio:8000")

class CitaPayload(BaseModel):
    documento_paciente: str
    especialidad: str
    fecha_hora: str
    sede: str

@app.get("/")
def root():
    return {"plataforma": "MedCore Cloud API Gateway", "institucion": "SaludVital IPS"}

@app.get("/health")
async def gateway_health():
    estados = {}
    async with httpx.AsyncClient(timeout=2.0) as client:
        for nombre, url in [("auth", AUTH_URL), ("agendamiento", CITAS_URL), ("laboratorio", LAB_URL)]:
            try:
                r = await client.get(f"{url}/health")
                estados[nombre] = r.json().get("status", "degraded")
            except Exception:
                estados[nombre] = "unavailable"
    return {"gateway": "healthy", "microservicios": estados}

@app.post("/api/v1/citas")
async def proxy_agendar_cita(payload: CitaPayload):
    async with httpx.AsyncClient(timeout=4.0) as client:
        try:
            r = await client.post(f"{CITAS_URL}/citas", json=payload.model_dump())
            if r.status_code >= 400:
                raise HTTPException(status_code=r.status_code, detail=r.json().get("detail"))
            return r.json()
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="Circuit Breaker: Servicio de agendamiento temporalmente no disponible")

@app.get("/api/v1/citas")
async def proxy_listar_citas():
    async with httpx.AsyncClient(timeout=3.0) as client:
        r = await client.get(f"{CITAS_URL}/citas")
        return r.json()

@app.post("/api/v1/laboratorio/pdf/{documento}")
async def proxy_solicitar_pdf(documento: str):
    async with httpx.AsyncClient(timeout=3.0) as client:
        try:
            r = await client.post(f"{LAB_URL}/resultados/solicitar-pdf/{documento}")
            return r.json()
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="Circuit Breaker: Servicio de laboratorio saturado, reintente en breve")
