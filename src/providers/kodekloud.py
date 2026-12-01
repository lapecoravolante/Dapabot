import requests
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from src.providers.base import Provider


class KodekloudProvider(Provider):
    def __init__(
        self,
        nome="Kodekloud",
        prefisso_token="sk-",
        base_url="https://api.ai.kodekloud.com/v1",
    ):
        super().__init__(nome=nome, prefisso_token=prefisso_token, base_url=base_url)

    def lista_modelli(self, api_key=""):
        if self._modelli:
            return self._modelli

        api_key = api_key or self._api_key
        try:
            response = requests.get(
                f"{self._base_url}/models",
                headers={"Authorization": f"Bearer {api_key}"},
                timeout=10,
            )
            response.raise_for_status()
            self._modelli.update(
                model["id"] for model in response.json().get("data", [])
            )
            self.set_disponibile(True)
        except (requests.RequestException, ValueError, KeyError):
            self._modelli.clear()
            self.set_disponibile(False)

        return self._modelli

    def lista_modelli_rag(self):
        return self._modelli_rag

    def _crea_client(self, base_url, modello, api_key):
        return ChatOpenAI(model=modello, api_key=api_key, base_url=base_url)

    def rag(self):
        if self._rag.get_modello():
            modello = self._rag.get_modello()
            self._rag.get_motore_di_embedding(
                cache_key=(OpenAIEmbeddings, modello, self._base_url, self._api_key),
                factory=lambda: OpenAIEmbeddings(
                    model=modello, base_url=self._base_url, api_key=self._api_key
                ),
            )
            self._rag.set_tokenizer(tokenizer="gpt2", max_tokens=1000, overlap=150)

        return self._esegui_rag_con_feedback()
