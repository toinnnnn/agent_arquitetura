import pytest
from arquitetura import AgenteArquitetura
import json

class FakeResponse:
    def __init__(self, content):
        self.content = content

class FakeLLM:
    def __init__(self, content):
        self._content = content
    def __call__(self, messages):
        # ignore messages, return preset content
        return FakeResponse(self._content)

def test_parse_json_block():
    # LLM returns a markdown with a ```json block followed by explanation
    json_payload = {
        "pattern": "Clean Architecture",
        "folders": ["src/backend/controllers/", "src/frontend/components/"],
        "dependencies": {
            "frontend": ["react", "react-router"],
            "backend": ["express", "typeorm"],
            "database": ["postgresql"]
        },
        "considerations": ["usar JWT", "validação de inputs"],
        "example_files": {
            "src/backend/controllers/user.py": "exemplo de controller com endpoints de usuário"
        }
    }
    content = "```json\n" + json.dumps(json_payload, ensure_ascii=False) + "\n```\n\n# Explicação\nSegue a explicação em Markdown."
    llm = FakeLLM(content)
    agente = AgenteArquitetura(llm=llm)
    out = agente.gerar_arquitetura("escopo dummy")
    assert out["pattern"] == "Clean Architecture"
    assert "folders" in out and isinstance(out["folders"], list)
    assert "markdown" in out and "Explicação" in out["markdown"]

def test_fallback_when_no_json():
    # LLM returns only markdown; the agent should produce a fallback JSON structure
    content = "# Arquitetura\nEste é um texto apenas em Markdown sem JSON."
    llm = FakeLLM(content)
    agente = AgenteArquitetura(llm=llm)
    out = agente.gerar_arquitetura("escopo dummy 2")
    assert out["pattern"] == "Não detectado"
    assert "markdown" in out and "Arquitetura" in out["markdown"]