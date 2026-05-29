import random
import asyncio

async def call_external_flaky_ai(doc_content: str) -> str:
    # Simulate a network call that fails often
    await asyncio.sleep(0.5)  # Simulate latency
    if random.random() < 0.8:
        raise Exception("AI API Timeout/Connection Error!")
    return f"Summary of '{doc_content}': AI was successful!"
