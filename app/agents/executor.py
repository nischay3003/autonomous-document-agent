from app.core.llm import llm
from app.schemas.agent import ExecutionPlan


class TaskExecutor:

    def __init__(self):
        self.max_retries = 1

    async def execute_plan(
        self,
        user_request: str,
        plan: ExecutionPlan,
    ) -> str:

        tasks = "\n\n".join(
            [
                (
                    f"TASK {task.step_id}: "
                    f"{task.title}\n"
                    f"{task.description}"
                )
                for task in plan.tasks
            ]
        )

        assumptions = "\n".join(
            [
                f"- {assumption}"
                for assumption in plan.assumptions
            ]
        )

        prompt = f"""
You are the execution component of an autonomous
document agent.

ORIGINAL USER REQUEST:
{user_request}

DOCUMENT TYPE:
{plan.document_type}

OBJECTIVE:
{plan.objective}

ASSUMPTIONS:
{assumptions if assumptions else "No explicit assumptions."}

AGENT-GENERATED EXECUTION PLAN:
{tasks}

Execute the entire plan in one coordinated pass.

For every task:
- produce concrete findings, decisions,
  recommendations, or structured content;
- use reasonable assumptions when information
  is unavailable;
- do not claim to perform external actions;
- organize the output under each task heading.

OUTPUT CONSTRAINTS:

- Keep the complete output between 1800 and 3000 words.
- Be concise and information-dense.
- Do not create ASCII art or ASCII Gantt charts.
- Prefer compact Markdown tables where useful.
- Do not repeat information across tasks.
- Do not invent unnecessary vendors or technologies.
- Complete every planned task.
"""

        last_error = None

        for attempt in range(
            self.max_retries + 1
        ):
            try:
                print(
                    f"Executor attempt "
                    f"{attempt + 1}/"
                    f"{self.max_retries + 1}"
                )

                response = await llm.ainvoke(
                    prompt
                )

                output = response.content

                self._validate_output(output)

                return output

            except Exception as error:
                last_error = error

                print(
                    f"Executor attempt failed: "
                    f"{type(error).__name__}: "
                    f"{error}"
                )

        raise RuntimeError(
            "Execution failed after retry. "
            f"Last error: {last_error}"
        )

    def _validate_output(
        self,
        output: str,
    ) -> None:

        if not output:
            raise ValueError(
                "Executor returned empty output."
            )

        if len(output.strip()) < 500:
            raise ValueError(
                "Executor output is too short."
            )