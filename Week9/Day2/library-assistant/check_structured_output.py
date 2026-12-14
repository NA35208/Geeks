import os
from dotenv import load_dotenv
from openai import OpenAI
from schemas import ConnectionResult


def main() -> None:
    load_dotenv()

    api_key = os.getenv("NVIDIA_API_KEY")
    if not api_key or api_key == "PASTE_YOUR_NVIDIA_KEY_HERE":
        raise RuntimeError("Set NVIDIA_API_KEY in your local .env file first.")

    client = OpenAI(
        base_url=os.environ["BASE_URL"],
        api_key=api_key,
        timeout=60.0,
        max_retries=0,
    )

    try:
        response = client.beta.chat.completions.parse(
            model=os.environ["MODEL"],
            messages=[
                {
                    "role": "system",
                    "content": "Return a JSON object matching the schema with ok set to true.",
                },
                {"role": "user", "content": 'Return {"ok": true}.'},
            ],
            response_format=ConnectionResult,
            max_tokens=512,
        )
    except Exception as exc:
        print(f"Structured-output compatibility check failed: {type(exc).__name__}: {exc}")
        raise SystemExit(1)

    message = response.choices[0].message
    if message.refusal:
        print(f"Model refused structured output: {message.refusal}")
        raise SystemExit(1)

    parsed = message.parsed
    if not isinstance(parsed, ConnectionResult):
        print("response_format was accepted, but parsed output was missing or invalid.")
        raise SystemExit(1)

    print(f"Structured-output check passed: {parsed.model_dump_json()}")


if __name__ == "__main__":
    main()
