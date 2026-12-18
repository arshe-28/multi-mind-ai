import json

from app.agents.contrarian import build_analysis_messages
from app.services.llm_service import client
from app.services.model_config import LIGHTNING_MODEL


sample_input = """
I want to start an online business selling affordable,
handmade gift boxes for college students and young professionals.

I have a limited budget, no existing audience, and can
prepare around 20 gift boxes per week.

I am unsure whether people would actually pay for these
products or how I should start selling them.

Analyse this idea and suggest a practical direction.
"""


def test_contrarian_agent():

    print("\nTesting MULTI-MIND Curious Contrarian...\n")

    messages = build_analysis_messages(
        original_input=sample_input,
        context={
            "budget": "Limited",
            "production_capacity": "20 gift boxes per week",
            "existing_audience": "None"
        }
    )

    try:
        response = client.chat.completions.create(
            model=LIGHTNING_MODEL,
            messages=messages,
            max_tokens=2000,
            extra_body={
                "chat_template_kwargs": {
                    "enable_thinking": False
                }
            }
        )

        content = response.choices[0].message.content

        print("Finish reason:", response.choices[0].finish_reason)

        if not content:
            print("The model returned an empty response.")
            return

        print("\nRAW MODEL RESPONSE:\n")
        print(content)

        try:
            result = json.loads(content)

            print("\nJSON VALIDATION: PASSED")
            print("\nAGENT:", result.get("agent"))
            print("SUMMARY:", result.get("summary"))
            print("CONFIDENCE:", result.get("confidence"))

        except json.JSONDecodeError as error:
            print("\nJSON VALIDATION: FAILED")
            print("Error:", error)

    except Exception as error:
        print("\nAPI ERROR:", error)


if __name__ == "__main__":
    test_contrarian_agent()