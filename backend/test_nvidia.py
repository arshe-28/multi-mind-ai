from app.services.llm_service import client
from app.services.model_config import SUPER_MODEL

response = client.chat.completions.create(
    model=SUPER_MODEL,
    messages=[
        {
            "role": "user",
            "content": "Explain artificial intelligence in two simple sentences."
        }
    ],
    max_tokens=1024,
    temperature=0.4,
    extra_body={
        "chat_template_kwargs": {
            "enable_thinking": False
        }
    },
    stream=False
)

message = response.choices[0].message

print("\nNemotron Super Response:")
print(message.content)

print("\nFinish Reason:")
print(response.choices[0].finish_reason)