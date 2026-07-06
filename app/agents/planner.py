from app.core.llm import llm
from app.schemas.agent import (
    ExecutionPlan,
    Task,
)


class PlannerAgent:

    def __init__(self):
        self.structured_llm = llm.with_structured_output(
            ExecutionPlan
        )

        self.max_retries = 1

    async def create_plan(
        self,
        user_request: str,
    ) -> ExecutionPlan:

        prompt = self._build_prompt(user_request)

        last_error = None

        for attempt in range(
            self.max_retries + 1
        ):
            try:
                print(
                    f"Planner attempt "
                    f"{attempt + 1}/"
                    f"{self.max_retries + 1}"
                )

                plan = (
                    await self.structured_llm.ainvoke(
                        prompt
                    )
                )

                self._validate_plan(plan)

                return plan

            except Exception as error:
                last_error = error

                print(
                    f"Planner attempt failed: "
                    f"{type(error).__name__}: "
                    f"{error}"
                )

                prompt += f"""

PREVIOUS ATTEMPT FAILED.

ERROR:
{str(error)}

Correct the previous problem and return a valid execution plan
that strictly follows the required schema and task rules.
"""

        print(
            "Planner retries exhausted. "
            "Using fallback plan."
        )

        return self._create_fallback_plan(
            user_request=user_request,
            error=last_error,
        )

    def _validate_plan(
        self,
        plan: ExecutionPlan,
    ) -> None:

        if not plan.objective.strip():
            raise ValueError(
                "Plan objective cannot be empty."
            )

        if not plan.document_type.strip():
            raise ValueError(
                "Document type cannot be empty."
            )

        if not 3 <= len(plan.tasks) <= 5:
            raise ValueError(
                "Plan must contain between "
                "3 and 5 tasks."
            )

        expected_ids = list(
            range(
                1,
                len(plan.tasks) + 1,
            )
        )

        actual_ids = [
            task.step_id
            for task in plan.tasks
        ]

        if actual_ids != expected_ids:
            raise ValueError(
                "Task step IDs must be sequential "
                "and start from 1."
            )

    def _create_fallback_plan(
        self,
        user_request: str,
        error: Exception | None,
    ) -> ExecutionPlan:

        return ExecutionPlan(
            document_type=(
                "Professional Business Document"
            ),
            objective=(
                "Produce a structured professional "
                "document that addresses the user's "
                "request."
            ),
            missing_information=[
                (
                    "Detailed organizational context "
                    "was not provided."
                ),
                (
                    "Specific resource and budget "
                    "constraints were not provided."
                ),
            ],
            assumptions=[
                (
                    "Reasonable industry-standard "
                    "assumptions will be used."
                ),
                (
                    "Recommendations will be adapted "
                    "to the information available in "
                    "the request."
                ),
            ],
            tasks=[
                Task(
                    step_id=1,
                    title=(
                        "Define the core requirements "
                        "and desired outcomes"
                    ),
                    description=(
                        "Determine the major requirements, "
                        "constraints, and success criteria "
                        "needed to address the request."
                    ),
                ),
                Task(
                    step_id=2,
                    title=(
                        "Develop the primary solution "
                        "and implementation approach"
                    ),
                    description=(
                        "Create concrete recommendations, "
                        "activities, milestones, and "
                        "implementation considerations."
                    ),
                ),
                Task(
                    step_id=3,
                    title=(
                        "Analyze risks, resources, "
                        "and success measures"
                    ),
                    description=(
                        "Define key risks, mitigation "
                        "strategies, resource needs, "
                        "and measurable outcomes."
                    ),
                ),
            ],
        )

    def _build_prompt(
        self,
        user_request: str,
    ) -> str:

        return f"""
You are the planning component of an autonomous
document-generation agent.

USER REQUEST:
{user_request}

Your job is to create an execution plan for producing the
final professional Word document requested by the user.

AVAILABLE SYSTEM CAPABILITIES:

The system CAN:
- analyze the user's request,
- identify missing information,
- make reasonable assumptions,
- reason using the information available,
- define scope, requirements, timelines, risks,
  metrics, and recommendations,
- generate structured professional content,
- review generated content,
- create a Microsoft Word document.

The system CANNOT:
- schedule or conduct real meetings,
- contact stakeholders,
- send emails,
- collect information from real people,
- obtain real approvals,
- access external company systems,
- perform physical or real-world actions.

PLANNING RESPONSIBILITIES:

You must independently decide:

1. The most appropriate document type.
2. The user's main objective.
3. What important information is missing.
4. What reasonable assumptions are necessary.
5. What executable tasks are required.

TASK RULES:

- Create between 3 and 5 meaningful tasks.
- Create tasks specifically for the user's request.
- Do not use a generic fixed task list.
- Each task must represent a major area of reasoning,
  analysis, or content-development work.
- Every task must be executable using the available
  system capabilities.
- Each task must produce concrete information,
  decisions, recommendations, or structured content.
- Tasks must be ordered logically.

Do not create separate tasks for:
- analyzing the user request,
- identifying missing information,
- making assumptions,
- drafting the complete final document,
- reviewing the final document,
- generating the DOCX file.

These operations are handled automatically by other
stages of the system pipeline.

- Never create a task whose title or primary purpose is to:
  - identify assumptions,
  - establish assumptions,
  - make assumptions,
  - define assumptions.

- Missing information and reasonable assumptions are already identified
  during the planning stage and stored in the execution plan.

- Tasks may USE those assumptions to perform concrete work such as:
  - cost estimation,
  - resource planning,
  - timeline development,
  - solution design,
  - risk analysis.

Do not create tasks requiring:
- meetings,
- stakeholder interviews,
- workshops,
- approvals,
- client contact,
- external human participation.

If unavailable information would normally be required,
use the identified assumptions instead.

Do not include planning itself as a task.
Do not generate the final document.
"""