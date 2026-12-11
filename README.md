# MedCore Cloud Microservices - SaludVital IPS
Arquitectura distribuida basada en microservicios (FastAPI + Docker + Kubernetes) para la modernización de la plataforma asistencial MedCore (Maestría en Ingeniería de Software - Corporación Universitaria Iberoamericana).

## Microservicios
- `api-gateway` (Puerto 8000): Enrutamiento centralizado, health checks agregados y patrón Circuit Breaker.
- `ms-auth-pacientes` (Puerto 8001): Validación de pacientes y emisión de tokens de sesión.
- `ms-agendamiento` (Puerto 8002): Gestión de citas médicas con validación inter-servicio.
- `ms-laboratorio` (Puerto 8003): Procesamiento asíncrono de reportes diagnósticos en PDF.
