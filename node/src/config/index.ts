/**
 * @fileoverview Configuration Module
 *
 * Provides a comprehensive configuration system for LLM function calling patterns.
 * Supports multiple providers (OpenAI, Anthropic, Groq, etc.) with Zod validation.
 *
 * @example
 * ```typescript
 * import { loadConfig, loadAiConfig, createConfigBuilder } from 'llm-function-calling-patterns/config';
 *
 * // Load configuration from environment and config files
 * const config = await loadConfig();
 *
 * // Load with overrides
 * const config = await loadConfig({
 *   defaultAi: { provider: 'anthropic', model: 'claude-3-5-sonnet-20241022' }
 * });
 *
 * // Use the fluent builder
 * const config = await createConfigBuilder()
 *   .provider('openai')
 *   .model('gpt-4o')
 *   .temperature(0.7)
 *   .build();
 * ```
 */

// Provider definitions
export {
  ProviderName,
  type ProviderDefinition,
  type ModelDefinition,
  PROVIDERS,
  getProvider,
  getModel,
  listProviders,
  listModels,
} from './providers.js';

// Configuration schemas and types
export {
  // Schemas
  AiConfigSchema,
  ToolConfigSchema,
  ReActConfigSchema,
  ReWooConfigSchema,
  ServicesConfigSchema,
  AppConfigSchema,
  // Types
  type AiConfig,
  type AiConfigInput,
  type ToolConfig,
  type ReActConfig,
  type ReActConfigInput,
  type ReWooConfig,
  type ReWooConfigInput,
  type ServicesConfig,
  type AppConfig,
  type AppConfigInput,
  // Utilities
  validateConfig,
  resolveAiConfig,
} from './schema.js';

// Configuration loading
export {
  loadConfig,
  loadAiConfig,
  loadReActConfig,
  loadReWooConfig,
  clearConfigCache,
  createConfigBuilder,
} from './loader.js';
