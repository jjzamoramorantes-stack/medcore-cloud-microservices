import os
import uuid
import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="MedCore - MS Agendamiento", version="1.0.0")
AUTH_URL = os.getenv("AUTH_SERVICE_URL", "http://ms-auth-pacientes:8000")
CITAS_DB = []

class SolicitudCita(BaseModel):
    documento_paciente: str
    especialidad: str
    fecha_hora: str
    sede: str

@app.get("/health")
def health():
    return {"status": "healthy", "service": "ms-agendamiento"}

@app.post("/citas")
async def agendar_cita(solicitud: SolicitudCita):
    async with httpx.AsyncClient(timeout=3.0) as client:
        resp = await client.get(f"{AUTH_URL}/pacientes/{solicitud.documento_paciente}")
        if resp.status_code != 200:
            raise HTTPException(status_code=401, detail="Paciente no autorizado para agendamiento")
        datos_paciente = resp.json()["paciente"]

    cita = {
        "cita_id": str(uuid.uuid4())[:8],
        "paciente": datos_paciente["nombre"],
        "documento": solicitud.documento_paciente,
        "especialidad": solicitud.especialidad,
        "fecha_hora": solicitud.fecha_hora,
        "sede": solicitud.sede,
        "estado": "CONFIRMADA"
    }
    CITAS_DB.append(cita)
    return {"mensaje": "Cita agendada exitosamente", "cita": cita}

@app.get("/citas")
def listar_citas():
    return {"total": len(CITAS_DB), "citas": CITAS_DB}
