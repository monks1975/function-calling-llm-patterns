/**
 * @fileoverview LLM Function Calling Patterns
 *
 * Production-ready implementations of LLM function calling patterns
 * including ReAct (Reasoning and Acting) and ReWOO (Reasoning Without Observation).
 *
 * @packageDocumentation
 *
 * @example Quick Start with ReAct
 * ```typescript
 * import { ReActAgent } from 'llm-function-calling-patterns';
 * import { loadAiConfig } from 'llm-function-calling-patterns/config';
 *
 * const aiConfig = await loadAiConfig({ provider: 'openai', model: 'gpt-4o' });
 * const agent = new ReActAgent(aiConfig, { tools: [...] });
 * const response = await agent.answer('What is the capital of France?');
 * ```
 *
 * @example Quick Start with ReWOO
 * ```typescript
 * import { ReWOO } from 'llm-function-calling-patterns';
 * import { loadAiConfig } from 'llm-function-calling-patterns/config';
 *
 * const aiConfig = await loadAiConfig({ provider: 'anthropic' });
 * const rewoo = new ReWOO(aiConfig, tools);
 * const result = await rewoo.execute('Research and analyze...');
 * ```
 */

// Core AI functionality
export { AiGenerate, AiError, ContentModerationError } from './core/index.js';

// ReAct pattern
export {
  ReActAgent,
  ReActStream,
  ReActSingleton,
  get_agent,
  ReActToolExecutor,
  ReActMessageHandler,
  ReActResponseSchema,
  ReActToolError,
} from './react/index.js';

// ReWOO pattern
export {
  ReWOO,
  PlannerAgent,
  SolverAgent,
  Worker,
  ReWooEventBus,
} from './rewoo/index.js';

// Configuration (re-exported for convenience)
export {
  loadConfig,
  loadAiConfig,
  loadReActConfig,
  loadReWooConfig,
  createConfigBuilder,
  PROVIDERS,
  getProvider,
  getModel,
  listProviders,
  listModels,
} from './config/index.js';

// Type exports
export type {
  AiConfig,
  AiConfigInput,
  ReActConfig,
  ReActConfigInput,
  ReWooConfig,
  ReWooConfigInput,
  AppConfig,
  AppConfigInput,
  ProviderName,
  ProviderDefinition,
  ModelDefinition,
} from './config/index.js';
