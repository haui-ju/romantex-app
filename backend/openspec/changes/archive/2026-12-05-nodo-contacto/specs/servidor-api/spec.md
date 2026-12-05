## ADDED Requirements

### Requirement: Número de WhatsApp en la configuración
`WHATSAPP_NUMBER` SHALL leerse del entorno o de `backend/.env` y SHALL documentarse en `.env.example`. Vacío significa que la derivación no está configurada.

#### Scenario: Variable documentada
- **WHEN** se revisa `.env.example`
- **THEN** contiene `WHATSAPP_NUMBER`
