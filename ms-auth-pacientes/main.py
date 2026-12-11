from fastapi import FastAPI, HTTPException

app = FastAPI(title="MedCore - MS Auth y Pacientes", version="1.0.0")

PACIENTES = {
    "10102020": {"id": "10102020", "nombre": "Carlos Mendoza", "sede": "Bogotá Norte", "activo": True},
    "30304040": {"id": "30304040", "nombre": "Laura Gómez", "sede": "Bogotá Centro", "activo": True},
    "50506060": {"id": "50506060", "nombre": "Andrés Rojas", "sede": "Chía", "activo": True},
}

@app.get("/health")
def health():
    return {"status": "healthy", "service": "ms-auth-pacientes"}

@app.get("/pacientes/{documento}")
def verificar_paciente(documento: str):
    paciente = PACIENTES.get(documento)
    if not paciente:
        raise HTTPException(status_code=404, detail="Paciente no registrado en SaludVital IPS")
    return {"autorizado": True, "token_simulado": f"jwt-medcore-{documento}", "paciente": paciente}
