from app.assistant.agent.graph import build_graph
from app.assistant.agent.model import build_chat_model
from app.assistant.behavior.prompt import build_system_prompt
from app.assistant.behavior.reader import load_behavior
from app.common.settings import load_settings

# LangGraph Studio (`uv run langgraph dev`) importa este módulo y busca la variable `graph`.
_behavior = load_behavior()
_model = build_chat_model(load_settings())
if _model is None:
    raise RuntimeError(
        "El agente no está configurado: define OPENAI_API_KEY y ANSWER_MODEL en backend/.env (o FAKE_LLM=true)."
    )
# Mismos archivos de behavior-agent/ que usa el servidor.
graph = build_graph(_model, build_system_prompt(_behavior), _behavior.policy.version)
