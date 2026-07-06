from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from app.schemas.agent import (
    AgentRequest,
    AgentResponse,
)
from app.services.agent_service import AgentService


app = FastAPI(
    title="Autonomous Document Agent",
    description=(
        "An autonomous AI agent that creates "
        "its own task plan, executes the plan, "
        "self-checks its output, and generates "
        "professional Microsoft Word documents."
    ),
    version="1.0.0",
)


agent_service = AgentService()


@app.get("/")
async def root():
    return {
        "name": "Autonomous Document Agent",
        "status": "running",
    }


@app.post(
    "/agent",
    response_model=AgentResponse,
)
async def run_agent(
    request: AgentRequest,
):
    try:
        return await agent_service.run(
            user_request=request.request
        )

    except Exception as error:

        print(
            f"AGENT ERROR: "
            f"{type(error).__name__}: "
            f"{error}"
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Agent execution failed: "
                f"{str(error)}"
            ),
        )


@app.get("/documents/{document_id}")
async def download_document(
    document_id: str,
):
    file_path = Path(
        f"generated/{document_id}.docx"
    )

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    return FileResponse(
        path=file_path,
        media_type=(
            "application/"
            "vnd.openxmlformats-officedocument."
            "wordprocessingml.document"
        ),
        filename=f"{document_id}.docx",
    )