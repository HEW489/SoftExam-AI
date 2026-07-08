import json
import urllib.request
import urllib.error


class LLM:
    def __init__(self, config):
        self.provider = config.model.provider
        self.model = config.model.name
        self.temperature = config.model.temperature
        self.max_tokens = config.model.max_tokens
        self.base_url = config.endpoint.url.rsplit('/', 2)[0] if config.endpoint.url else ""
        self.api_key = config.endpoint.api_key

    def generate(self, prompt: str) -> str:
        messages = [{"role": "user", "content": prompt}]
        if self.provider == "ollama":
            url = f"{self.base_url}/api/chat"
            data = {
                "model": self.model,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": self.temperature,
                    "num_ctx": self.max_tokens
                }
            }
        else:
            url = self.base_url + "/chat/completions" if self.base_url else "https://api.openai.com/v1/chat/completions"
            data = {
                "model": self.model,
                "messages": messages,
                "temperature": self.temperature,
                "max_tokens": self.max_tokens
            }

        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        req = urllib.request.Request(url, json.dumps(data).encode(), headers)
        try:
            with urllib.request.urlopen(req) as resp:
                result = json.loads(resp.read())
                if self.provider == "ollama":
                    return result["message"]["content"]
                return result["choices"][0]["message"]["content"]
        except (urllib.error.HTTPError, urllib.error.URLError) as e:
            return f"Error: {str(e)}"

    def stream(self, prompt: str):
        messages = [{"role": "user", "content": prompt}]
        if self.provider == "ollama":
            url = f"{self.base_url}/api/chat"
            data = {
                "model": self.model,
                "messages": messages,
                "stream": True,
                "options": {
                    "temperature": self.temperature,
                    "num_ctx": self.max_tokens
                }
            }
        else:
            url = self.base_url + "/chat/completions" if self.base_url else "https://api.openai.com/v1/chat/completions"
            data = {
                "model": self.model,
                "messages": messages,
                "temperature": self.temperature,
                "max_tokens": self.max_tokens,
                "stream": True
            }

        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        req = urllib.request.Request(url, json.dumps(data).encode(), headers)
        try:
            with urllib.request.urlopen(req) as resp:
                for line in resp:
                    line = line.decode().strip()
                    if line.startswith("data: "):
                        line = line[6:]
                        if line == "[DONE]":
                            break
                        try:
                            chunk = json.loads(line)
                            if self.provider == "ollama":
                                content = chunk.get("message", {}).get("content", "")
                            else:
                                content = chunk["choices"][0]["delta"].get("content", "")
                            if content:
                                yield content
                        except json.JSONDecodeError:
                            continue
        except (urllib.error.HTTPError, urllib.error.URLError) as e:
            yield f"Error: {str(e)}"
