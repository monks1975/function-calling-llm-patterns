"""Calculator tool for ReWOO."""

from sympy import sympify, SympifyError


class CalculatorTool:
    """Tool for evaluating mathematical expressions."""

    name = "calculator"
    description = (
        "Evaluates mathematical expressions. Input should be a valid mathematical "
        "expression. Supports arithmetic, algebra, trigonometry, and more."
    )

    async def execute(self, input_value: str, evidence: dict[str, str]) -> str:
        """
        Evaluate a mathematical expression.

        Args:
            input_value: A mathematical expression string
            evidence: Previous evidence (not used by this tool)

        Returns:
            The result of the evaluation as a string
        """
        try:
            expression = input_value.strip()
            result = sympify(expression)
            evaluated = result.evalf()

            if evaluated == int(evaluated):
                return str(int(evaluated))

            return str(evaluated)

        except SympifyError as e:
            return f"Error: Invalid mathematical expression - {e}"
        except Exception as e:
            return f"Error: Could not evaluate expression - {e}"
