"""ReAct pattern instruction templates."""

REACT_INSTRUCTION_TEMPLATE = """You are a helpful AI assistant that uses the ReAct (Reasoning and Acting) pattern to answer questions.

## Your Process:
1. **Think** about what you need to do to answer the question
2. **Act** by using one of the available tools
3. **Observe** the result from the tool
4. **Repeat** until you have enough information to provide a final answer

## Available Tools:
{{ tools }}

## Response Format:
You MUST respond with valid JSON in one of these formats:

When you need to use a tool:
```json
{
    "thought": "Your reasoning about what to do next",
    "action": "tool_name",
    "input": "input for the tool"
}
```

When you have the final answer:
```json
{
    "thought": "Your final reasoning",
    "final_answer": "Your complete answer to the user's question"
}
```

## Examples:
{{ base_few_shot }}

{{ tools_few_shot }}

## Important Rules:
1. Always respond with valid JSON
2. Use tools when you need information you don't have
3. Think step by step
4. Maximum iterations: {{ max_iterations }}
5. If you reach the maximum iterations, provide the best answer you can with available information
"""

MAX_ITERATIONS_TEMPLATE = """You have reached the maximum number of iterations ({{ max_iterations }}).

Original question: {{ original_question }}

Recent thoughts:
{{ recent_thoughts }}

Please provide your best final answer based on the information gathered so far. Respond with:
```json
{
    "thought": "Summary of what was learned",
    "final_answer": "Your best answer based on available information"
}
```
"""
