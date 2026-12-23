from app.agents import growth
from app.services.llm_service import client
from app.services.model_config import AGENT_MODEL

messages = growth.build_analysis_messages(
    "I want to start a small AI automation service for local businesses."
)

response = client.chat.completions.create(
    model=AGENT_MODEL,
    messages=messages,
    max_tokens=650,
    response_format={"type": "json_object"},
    extra_body={
        "thinking": {"type": "disabled"}
    }
)

print(response.choices[0].message.content)