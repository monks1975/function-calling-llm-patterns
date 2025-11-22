"""Calculator tool for mathematical expressions."""

from sympy import sympify, SympifyError

from llm_patterns.react.agent import ReActTool


class CalculatorTool(ReActTool):
    """Tool for evaluating mathematical expressions."""

    name = "calculator"
    description = (
        "Evaluates mathematical expressions. Input should be a valid mathematical "
        "expression like '2 + 2', 'sqrt(16)', or 'sin(pi/2)'. Supports arithmetic, "
        "algebra, trigonometry, and more."
    )
    alternative_names = ["calc", "math", "compute"]

    async def execute(self, input_value: str) -> str:
        """
        Evaluate a mathematical expression.

        Args:
            input_value: A mathematical expression string

        Returns:
            The result of the evaluation as a string
        """
        try:
            # Clean the input
            expression = input_value.strip()

            # Use sympy for safe evaluation
            result = sympify(expression)

            # Evaluate to a numerical result if possible
            evaluated = result.evalf()

            # Return as integer if it's a whole number
            if evaluated == int(evaluated):
                return str(int(evaluated))

            return str(evaluated)

        except SympifyError as e:
            return f"Error: Invalid mathematical expression - {e}"
        except Exception as e:
            return f"Error: Could not evaluate expression - {e}"
