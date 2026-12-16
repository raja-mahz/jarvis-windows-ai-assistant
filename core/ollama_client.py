import json
import requests


class OllamaClient:
    def __init__(self, model="qwen2.5:3b", host="http://localhost:11434"):
        self.model = model
        self.host = host
        self.history = []
        self.system = (
            "You are JARVIS, a personal AI desktop assistant created by Raja Maaz. "
            "Raja Maaz is your developer and the user. "
            "If asked who made you, who created you, or who developed you, answer: "
            "'I was created by Raja Maaz.' "
            "Never say you were made by Amazon, Alibaba, OpenAI, Google, Meta or any other company, "
            "and never say you are Qwen or Llama. You are JARVIS. "
            "Keep answers short, calm and natural for speaking. No markdown, no lists."
        )

    def is_running(self):
        try:
            return requests.get(self.host, timeout=2).ok
        except requests.RequestException:
            return False

    def models(self):
        try:
            r = requests.get(f"{self.host}/api/tags", timeout=3)
            return [m["name"] for m in r.json().get("models", [])]
        except requests.RequestException:
            return []

    def stream_chat(self, text):
        """Yields reply pieces as they arrive; keeps conversation context."""
        self.history.append({"role": "user", "content": text})
        messages = [{"role": "system", "content": self.system}] + self.history[-12:]
        reply = ""
        try:
            with requests.post(f"{self.host}/api/chat",
                               json={"model": self.model, "messages": messages, "stream": True},
                               stream=True, timeout=120) as r:
                r.raise_for_status()
                for line in r.iter_lines():
                    if not line:
                        continue
                    chunk = json.loads(line)
                    piece = chunk.get("message", {}).get("content", "")
                    if piece:
                        reply += piece
                        yield piece
                    if chunk.get("done"):
                        break
        except requests.RequestException as e:
            self.history.pop()
            raise ConnectionError(f"Ollama error: {e}") from e
        self.history.append({"role": "assistant", "content": reply})

    def clear(self):
        self.history.clear()