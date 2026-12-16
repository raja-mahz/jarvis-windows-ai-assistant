from core.ollama_client import OllamaClient

c = OllamaClient()
print("Ollama running:", c.is_running(), "| models:", c.models())
while True:
    q = input("You: ")
    if q.lower() in ("exit", "quit"):
        break
    print("JARVIS: ", end="", flush=True)
    for piece in c.stream_chat(q):
        print(piece, end="", flush=True)
    print()