from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from arquitetura import AgenteArquitetura
from typing import Optional
import tempfile, os, zipfile
from pathlib import Path

app = FastAPI(title="Agent Arquitetura API")

class RequestBody(BaseModel):
    escopo: str
    stack: Optional[str] = None


@app.post("/generate")
async def generate(req: RequestBody):
    """
    Retorna o JSON com a proposta de arquitetura e a explicação em Markdown.
    """
    if not req.escopo or req.escopo.strip() == "":
        raise HTTPException(status_code=400, detail="Campo 'escopo' é obrigatório.")
    agente = AgenteArquitetura()
    result = agente.gerar_arquitetura(req.escopo, req.stack)
    return result


@app.post("/generate-zip")
async def generate_zip(req: RequestBody):
    """
    Gera um arquivo .zip contendo a estrutura de pastas/arquivos
    descrita em example_files pelo agente.
    """
    if not req.escopo or req.escopo.strip() == "":
        raise HTTPException(status_code=400, detail="Campo 'escopo' é obrigatório.")
    agente = AgenteArquitetura()
    result = agente.gerar_arquitetura(req.escopo, req.stack)

    # Cria pasta temporária
    tmpdir = tempfile.mkdtemp()

    # Cria os arquivos descritos em example_files
    for path, content in result.get("example_files", {}).items():
        file_path = Path(tmpdir) / path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)

    # Gera o zip
    zip_path = os.path.join(tmpdir, "arquitetura.zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for foldername, subfolders, filenames in os.walk(tmpdir):
            for filename in filenames:
                if filename == "arquitetura.zip":
                    continue
                file_path = os.path.join(foldername, filename)
                arcname = os.path.relpath(file_path, tmpdir)
                z.write(file_path, arcname)

    return FileResponse(zip_path, filename="arquitetura.zip")
