/**
 * @fileoverview ReAct Pattern Module Exports
 *
 * The ReAct (Reasoning and Acting) pattern implementation.
 * ReAct interleaves reasoning traces with tool use, allowing the LLM
 * to dynamically reason about what to do and observe the results.
 *
 * @example
 * ```typescript
 * import { ReActAgent, ReActStream } from 'llm-function-calling-patterns/react';
 *
 * const agent = new ReActAgent(aiConfig, toolsConfig);
 * const response = await agent.answer('What is 2 + 2?');
 * ```
 *
 * @see https://arxiv.org/abs/2210.03629 - Original ReAct paper
 */

// Main classes
export { ReActAgent } from './react.agent.js';
export { ReActStream } from './react.stream.js';
export { ReActSingleton, get_agent } from './react.singleton.js';

// Tool executor
export { ReActToolExecutor } from './tool.executor.js';

// Message handling
export { ReActMessageHandler } from './message.handler.js';

// Schemas and validation
export {
  ReActResponseSchema,
  type ReActResponse,
  type ReActAction,
} from './react.schema.js';

// Types
export type * from './types.js';

// Errors
export { ReActToolError } from './errors.js';
