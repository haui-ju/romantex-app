# prueba-de-carga Specification

## Purpose
Ensayar en local cómo se comporta la API bajo carga sin gastar saldo de OpenAI, como paso previo a la prueba contra el ALB de AWS.

## Requirements

### Requirement: Ensayo de carga con modelo falso
`infra/loadtest/locustfile.py` SHALL simular usuarios que envían mensajes a `POST /chat` y consultan `GET /health`, y SHALL dar por fallida una petición cuyo flujo no termine con `[DONE]` y `finish` de razón `stop`. El ensayo SHALL ejecutarse contra una API con `FAKE_LLM=true`, de modo que no llame a OpenAI ni use la base.

#### Scenario: Ensayo correcto
- **WHEN** se ejecuta el ensayo sin interfaz contra la API con `FAKE_LLM=true`
- **THEN** el informe muestra cero peticiones fallidas y las latencias por ruta

#### Scenario: Respuesta incompleta
- **WHEN** una respuesta de `POST /chat` termina sin el evento `finish`
- **THEN** Locust la cuenta como fallida

### Requirement: Cómo ejecutarlo
El README de `infra/loadtest/` SHALL explicar con comandos exactos cómo levantar la API con `FAKE_LLM=true`, lanzar el ensayo sin interfaz y con la interfaz web, y cómo leer el resultado (peticiones por segundo, p95, fallos). Locust SHALL ejecutarse sin agregarse a las dependencias del backend.

#### Scenario: Ejecución documentada
- **WHEN** se siguen los comandos del README
- **THEN** el ensayo corre sin instalar nada en `pyproject.toml`
