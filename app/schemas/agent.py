from typing import List

from pydantic import BaseModel, Field


class AgentRequest(BaseModel):
    request: str = Field(
        ...,
        min_length=10,
        description="Natural language request for the autonomous agent",
    )


class Task(BaseModel):
    step_id: int
    title: str
    description: str


class ExecutionPlan(BaseModel):
    document_type: str
    objective: str
    missing_information: List[str]
    assumptions: List[str]
    tasks: List[Task]

class ReflectionResult(BaseModel):
    passed: bool
    score: int
    issues: List[str]



class AgentResponse(BaseModel):
    success: bool
    message: str
    plan: ExecutionPlan
    execution_output: str
    reflection: ReflectionResult
    document_id: str
    document_url: str

