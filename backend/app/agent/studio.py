from app.agent.graph import build_graph
from app.agent.model import build_chat_model
from app.core.settings import load_settings

# LangGraph Studio (`uv run langgraph dev`) importa este módulo y busca la variable `graph`.
_model = build_chat_model(load_settings())
if _model is None:
    raise RuntimeError(
        "El agente no está configurado: define OPENAI_API_KEY y ANSWER_MODEL en backend/.env (o FAKE_LLM=true)."
    )
graph = build_graph(_model)
