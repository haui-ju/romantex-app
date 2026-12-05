## ADDED Requirements

### Requirement: La conexión de la memoria vive con el servidor
El servidor SHALL abrir la conexión de la memoria al arrancar y cerrarla al apagarse. Si la base no responde al arrancar, el servidor SHALL arrancar igual con el agente sin memoria y SHALL registrarlo, sin la contraseña. `POST /chat` SHALL ejecutar siempre con el hilo `1`.

#### Scenario: Base apagada
- **WHEN** el servidor arranca con una `DATABASE_URL_APP` que no responde
- **THEN** arranca, `POST /chat` responde sin memoria y el log no contiene la contraseña
