
from app.services.llm_service import client
from app.services.model_config import AGENT_MODEL

try:
    response = client.chat.completions.create(
        model=AGENT_MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are a helpful AI assistant."
            },
            {
                "role": "user",
                "content": "Explain AI automation in two sentences."
            }
        ],
        max_tokens=150,
        extra_body={
            "thinking": {"type": "disabled"}
        }
    )

    print("\nDeepSeek API connection successful!")
    print("Model:", AGENT_MODEL)
    print("Response:")
    print(response.choices[0].message.content)

except Exception as error:
    print("\nDeepSeek API test failed.")
    print(type(error).__name__, str(error))