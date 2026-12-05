from app.assistant.agent.factory import build_agent
from app.assistant.behavior.reader import load_behavior
from app.common.settings import load_settings

# LangGraph Studio (`uv run langgraph dev`) importa este módulo y busca la variable `graph`.
# Mismos archivos de behavior-agent/ que usa el servidor.
_agent = build_agent(load_settings(), load_behavior())
if _agent is None:
    raise RuntimeError(
        "El agente no está configurado: define en backend/.env OPENAI_API_KEY, ROUTER_MODEL y ANSWER_MODEL "
        "(o FAKE_LLM=true)."
    )
graph = _agent
