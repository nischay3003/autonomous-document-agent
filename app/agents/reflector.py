import re

from app.schemas.agent import (
    ExecutionPlan,
    ReflectionResult,
)


class ReflectorAgent:

    def review(
        self,
        user_request: str,
        plan: ExecutionPlan,
        execution_output: str,
    ) -> ReflectionResult:

        issues = []

        if len(execution_output.strip()) < 500:
            issues.append(
                "Execution output is too short for a professional document."
            )

        for task in plan.tasks:
            task_pattern = rf"Task\s*{task.step_id}"

            if not re.search(
                task_pattern,
                execution_output,
                re.IGNORECASE,
            ):
                issues.append(
                    f"Output for planned task {task.step_id} is missing."
                )

        malformed_patterns = [
            r"9999\s*9\s*%",
            r"<\s*9999",
        ]

        for pattern in malformed_patterns:
            if re.search(pattern, execution_output):
                issues.append(
                    "Possible malformed numeric value detected."
                )
                break

        if not plan.objective.strip():
            issues.append(
                "The plan objective is missing."
            )

        score = max(
            0,
            10 - (len(issues) * 2),
        )

        return ReflectionResult(
            passed=len(issues) == 0,
            score=score,
            issues=issues,
        )