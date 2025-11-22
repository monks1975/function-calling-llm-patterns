"""Thought tool for internal reflection."""

from llm_patterns.react.agent import ReActTool


class ThoughtTool(ReActTool):
    """Tool for internal reflection and reasoning."""

    name = "thought"
    description = (
        "Use this tool to think through a problem step by step. Input your reasoning "
        "or thoughts. This is useful when you need to break down a complex problem "
        "or organize your thinking before taking action."
    )
    alternative_names = ["think", "reflect", "reason"]

    async def execute(self, input_value: str) -> str:
        """
        Process a thought/reflection.

        Args:
            input_value: The thought or reasoning to process

        Returns:
            Acknowledgment of the thought
        """
        # This tool essentially acts as a way for the agent to
        # "think out loud" and have it recorded in the conversation
        return f"Thought recorded: {input_value}"
