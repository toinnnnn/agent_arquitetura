# Agente_Arquitetura_Software

Agente de Arquitetura de Software 

## Funcionalidades adicionadas
- Endpoint FastAPI (`api.py`) com rota POST `/generate` que recebe JSON `{ "escopo": "...", "stack": "opcional" }`.
- `arquitetura.py` agora suporta saída em **Markdown** e em **JSON estruturado**.
- Injeção de dependência do LLM para facilitar **mock nos testes**.
- Testes com `pytest` que mockam o LLM.

## Instalação e execução (exemplo)
1. Crie e ative ambiente virtual:
   ```bash
   python -m venv venv
   source venv/bin/activate   # macOS / Linux
   venv\Scripts\activate    # Windows
   ```
2. Instale dependências:
   ```bash
   pip install -r requirements.txt
   ```
3. Defina `OPENAI_API_KEY`:
   ```bash
   export OPENAI_API_KEY="sua_chave"
   ```
4. Rode a API:
   ```bash
   uvicorn api:app --reload --port 8000
   ```
5. Exemplo de requisição:
   ```bash
   curl -X POST "http://localhost:8000/generate" -H "Content-Type: application/json" -d '{"escopo":"App de marketplace com login e checkout", "stack":"react+node"}'
   ```

6. Rode testes:
   ```bash
   pytest -q
   ```

## Observações
- `arquitetura.py` usa LangChain `ChatOpenAI` por padrão. Para rodar localmente sem chamar a API (por exemplo em testes), injete um objeto LLM falso que tenha método `__call__(messages)` que retorne um object com `.content` attribute.