"""Первый запрос к двум провайдерам. Настройки читаются из окружения."""
import argparse
import os
from time import perf_counter

from dotenv import load_dotenv
from gigachat import GigaChat
from huggingface_hub import InferenceClient
from huggingface_hub.errors import HfHubHTTPError


def ask_giga(prompt):
    with GigaChat(
        credentials=os.environ["GIGACHAT_CREDENTIALS"],
        model=os.getenv("GIGACHAT_MODEL", "GigaChat-2"),
        timeout=45,
    ) as client:
        return client.chat(prompt)


def ask_hf(prompt):
    with InferenceClient(token=os.environ["HF_API_KEY"], timeout=45) as client:
        return client.chat_completion(
            model=os.getenv("HF_MODEL", "meta-llama/Llama-3.3-70B-Instruct"),
            messages=[{"role": "user", "content": prompt}],
            max_tokens=150,
        )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--giga-only", action="store_true", help="Проверить только GigaChat")
    args = parser.parse_args()
    load_dotenv()
    prompt = "Что такое RAG в контексте языковых моделей? Ответь в 2-3 предложениях."
    providers = [("GigaChat", "GIGACHAT_CREDENTIALS", ask_giga)]
    if not args.giga_only:
        providers.append(("HuggingFace", "HF_API_KEY", ask_hf))
    failed = False
    for name, key, ask in providers:
        if not os.getenv(key):
            print(f"{name}: задайте {key} в .env")
            failed = True
            continue
        start = perf_counter()
        try:
            response = ask(prompt)
            elapsed = perf_counter() - start
            print(f"[{name}] {response.choices[0].message.content}")
            print(f"Токены: {response.usage.total_tokens}, время: {elapsed:.2f} с")
        except HfHubHTTPError as error:
            status = error.response.status_code if error.response is not None else None
            if status == 402:
                print("HuggingFace: HTTP 402. Проверьте баланс Inference Providers.")
            else:
                print(f"HuggingFace: HTTP {status}. Проверьте доступ к модели.")
            failed = True
        except Exception as error:
            print(f"{name}: {type(error).__name__}. Проверьте подключение и доступ к модели.")
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
