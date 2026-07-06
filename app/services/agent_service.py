from app.agents.executor import TaskExecutor
from app.agents.planner import PlannerAgent
from app.agents.reflector import ReflectorAgent
from app.schemas.agent import AgentResponse
from app.tools.document_tool import DocumentTool


class AgentService:

    def __init__(self):
        self.planner = PlannerAgent()
        self.executor = TaskExecutor()
        self.reflector = ReflectorAgent()
        self.document_tool = DocumentTool()

    async def run(
        self,
        user_request: str,
    ) -> AgentResponse:

        print(f"Received request: {user_request}")

        # 1. Autonomous planning
        plan = await self.planner.create_plan(
            user_request
        )

        print(
            f"Plan created with "
            f"{len(plan.tasks)} tasks."
        )

        # 2. Execute the generated plan
        execution_output = (
            await self.executor.execute_plan(
                user_request=user_request,
                plan=plan,
            )
        )

        print("Execution completed.")

        # 3. Self-check
        reflection = self.reflector.review(
            user_request=user_request,
            plan=plan,
            execution_output=execution_output,
        )

        print(
            f"Reflection completed: "
            f"passed={reflection.passed}, "
            f"score={reflection.score}"
        )

        # 4. Generate the final Word document
        document_id, document_path = (
            self.document_tool.create_document(
                title=plan.document_type,
                content=execution_output,
            )
        )

        print(
            f"Document generated: {document_path}"
        )

        return AgentResponse(
            success=True,
            message=(
                "Autonomous workflow completed "
                "successfully."
            ),
            plan=plan,
            execution_output=execution_output,
            reflection=reflection,
            document_id=document_id,
            document_url=(
                f"/documents/{document_id}"
            ),
        )