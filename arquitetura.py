from typing import Any, Dict, Optional
from langchain.chat_models import ChatOpenAI
from langchain.schema import SystemMessage, HumanMessage
from config import OPENAI_API_KEY, MODEL_NAME, TEMPERATURE
import json

DEFAULT_SYSTEM_PROMPT = (
    "Você é um arquiteto de software experiente. "
    "Dado o escopo de um projeto de desenvolvimento de software, você deve propor:\n"
    "1. Qual padrão de arquitetura adotar (ex.: Clean Architecture, MVC, microserviços), justificando a escolha.\n"
    "2. Estrutura de pastas e arquivos sugerida, com hierarquias claras.\n"
    "3. Quais bibliotecas, frameworks e dependências recomendadas (de frontend, backend, banco de dados, etc.).\n"
    "4. Considerações sobre escalabilidade, segurança e boas práticas.\n"
    "Formato de saída solicitado: Primeiro um objeto JSON válido delimitado por linhas com ```json ... ``` contendo as chaves:\n"
    "  - pattern: string\n"
    "  - folders: array de strings (cada item uma linha como 'src/backend/controllers/')\n"
    "  - dependencies: object com chaves 'frontend','backend','database','infra' cada uma contendo arrays\n"
    "  - considerations: array de strings\n"
    "  - example_files: object com até 5 arquivos exemplo (caminho -> conteúdo resumido)\n"
    "Depois do bloco JSON, produza também uma explicação em Markdown legível (que será retornada no campo 'markdown').\n"
    "Se não conseguir produzir JSON, produza apenas o Markdown mas tente ao máximo retornar o JSON primeiro.\n"
)

class AgenteArquitetura:
    def __init__(self, llm: Optional[Any] = None):
        """
        llm: objeto compatível com LangChain Chat model wrapper. Se None, instancia ChatOpenAI.
        O objeto llm deve ser chamável como llm(messages) e retornar um objeto com atributo .content (string).
        """
        if llm is None:
            self.llm = ChatOpenAI(
                openai_api_key=OPENAI_API_KEY,
                model=MODEL_NAME,
                temperature=TEMPERATURE
            )
        else:
            self.llm = llm

    def _build_messages(self, escopo: str, stack: Optional[str] = None) -> list:
        human = f"Escopo do projeto: {escopo}"
        if stack:
            human += f"\nPreferência de stack/tecnologias: {stack}"
        return [
            SystemMessage(content=DEFAULT_SYSTEM_PROMPT),
            HumanMessage(content=human)
        ]

    def gerar_arquitetura_raw(self, escopo: str, stack: Optional[str] = None) -> str:
        messages = self._build_messages(escopo, stack)
        response = self.llm(messages)
        return response.content

    def gerar_arquitetura(self, escopo: str, stack: Optional[str] = None) -> Dict[str, Any]:
        """
        Retorna um dict com as chaves:
        - pattern
        - folders
        - dependencies
        - considerations
        - example_files
        - markdown
        """
        raw = self.gerar_arquitetura_raw(escopo, stack)
        # tentaremos extrair um JSON do texto retornado.
        json_obj = None
        markdown = raw
        # procurar bloco ```json ... ```
        start = raw.find("```json")
        if start != -1:
            end = raw.find("```", start+7)
            if end != -1:
                json_text = raw[start+7:end].strip()
                try:
                    json_obj = json.loads(json_text)
                    # remove the json block from markdown
                    markdown = (raw[:start] + raw[end+3:]).strip()
                except Exception:
                    json_obj = None

        # se não encontrou, tentar extrair o primeiro {...} do texto
        if json_obj is None:
            import re
            m = re.search(r"(\{(?:.|\n)*\})", raw)
            if m:
                candidate = m.group(1)
                try:
                    json_obj = json.loads(candidate)
                    # attempt to remove candidate from markdown
                    markdown = raw.replace(candidate, "").strip()
                except Exception:
                    json_obj = None

        # Se mesmo assim não obteve JSON, vamos criar um JSON aproximado usando heurísticas simples
        if json_obj is None:
            json_obj = {
                "pattern": "Não detectado",
                "folders": [],
                "dependencies": {},
                "considerations": [],
                "example_files": {}
            }
        # always include markdown
        json_obj["markdown"] = markdown
        return json_obj