/**
 * @fileoverview Configuration Schema
 *
 * Zod schemas for validating configuration with full type inference.
 * All configuration is validated at runtime to catch errors early.
 */

import { z } from 'zod';
import { ProviderName, PROVIDERS } from './providers.js';

/**
 * AI Model configuration schema
 */
export const AiConfigSchema = z.object({
  /** Provider name (openai, anthropic, groq, etc.) */
  provider: ProviderName.default('openai'),

  /** Model identifier */
  model: z.string().optional(),

  /** API key (can be overridden from env) */
  apiKey: z.string().optional(),

  /** Base URL for the API (overrides provider default) */
  baseUrl: z.string().url().optional(),

  /** Maximum tokens for completion */
  maxTokens: z.number().int().positive().optional(),

  /** Temperature for sampling (0-2) */
  temperature: z.number().min(0).max(2).optional(),

  /** Request timeout in milliseconds */
  timeoutMs: z.number().int().positive().default(30000),

  /** Maximum retry attempts */
  maxRetries: z.number().int().min(0).max(10).default(3),

  /** Top P sampling parameter */
  topP: z.number().min(0).max(1).optional(),

  /** Frequency penalty (-2 to 2) */
  frequencyPenalty: z.number().min(-2).max(2).optional(),

  /** Presence penalty (-2 to 2) */
  presencePenalty: z.number().min(-2).max(2).optional(),
});

export type AiConfigInput = z.input<typeof AiConfigSchema>;
export type AiConfig = z.output<typeof AiConfigSchema>;

/**
 * Tool configuration schema
 */
export const ToolConfigSchema = z.object({
  /** Whether the tool is enabled */
  enabled: z.boolean().default(true),

  /** Tool-specific configuration */
  options: z.record(z.unknown()).optional(),
});

export type ToolConfig = z.infer<typeof ToolConfigSchema>;

/**
 * ReAct pattern configuration schema
 */
export const ReActConfigSchema = z.object({
  /** AI configuration */
  ai: AiConfigSchema,

  /** Maximum iterations before giving up */
  maxIterations: z.number().int().positive().default(10),

  /** Whether to enable streaming output */
  streaming: z.boolean().default(true),

  /** Typing speed for streaming (chars per second, 0 for instant) */
  typingSpeed: z.number().min(0).default(50),

  /** Whether to log sessions */
  logging: z.boolean().default(true),

  /** Directory for session logs */
  logDir: z.string().default('./logs/react'),

  /** Tools configuration */
  tools: z
    .object({
      calculator: ToolConfigSchema.optional(),
      search: ToolConfigSchema.optional(),
      thought: ToolConfigSchema.optional(),
      rag: ToolConfigSchema.optional(),
    })
    .optional(),
});

export type ReActConfigInput = z.input<typeof ReActConfigSchema>;
export type ReActConfig = z.output<typeof ReActConfigSchema>;

/**
 * ReWOO pattern configuration schema
 */
export const ReWooConfigSchema = z.object({
  /** AI configuration for the planner */
  plannerAi: AiConfigSchema,

  /** AI configuration for the solver (can be different from planner) */
  solverAi: AiConfigSchema.optional(),

  /** Maximum steps in a plan */
  maxSteps: z.number().int().positive().default(10),

  /** Whether to log sessions */
  logging: z.boolean().default(true),

  /** Directory for session logs */
  logDir: z.string().default('./logs/rewoo'),

  /** Tools configuration */
  tools: z
    .object({
      calculator: ToolConfigSchema.optional(),
      llm: ToolConfigSchema.optional(),
      tavily: ToolConfigSchema.optional(),
      library: ToolConfigSchema.optional(),
      memory: ToolConfigSchema.optional(),
    })
    .optional(),
});

export type ReWooConfigInput = z.input<typeof ReWooConfigSchema>;
export type ReWooConfig = z.output<typeof ReWooConfigSchema>;

/**
 * External service configuration
 */
export const ServicesConfigSchema = z.object({
  /** Tavily search API configuration */
  tavily: z
    .object({
      apiKey: z.string().optional(),
      searchDepth: z.enum(['basic', 'advanced']).default('basic'),
      maxResults: z.number().int().positive().default(5),
    })
    .optional(),

  /** Dojo document library configuration */
  dojo: z
    .object({
      apiKey: z.string().optional(),
      baseUrl: z.string().url().optional(),
      libraryUuid: z.string().uuid().optional(),
    })
    .optional(),

  /** PostgreSQL database configuration */
  postgres: z
    .object({
      connectionString: z.string().optional(),
      host: z.string().default('localhost'),
      port: z.number().int().positive().default(5432),
      database: z.string().optional(),
      user: z.string().optional(),
      password: z.string().optional(),
      ssl: z.boolean().default(false),
    })
    .optional(),
});

export type ServicesConfig = z.infer<typeof ServicesConfigSchema>;

/**
 * Root application configuration schema
 */
export const AppConfigSchema = z.object({
  /** Environment (development, production, test) */
  env: z.enum(['development', 'production', 'test']).default('development'),

  /** Debug mode */
  debug: z.boolean().default(false),

  /** Default AI configuration (used when pattern-specific config not provided) */
  defaultAi: AiConfigSchema.optional(),

  /** ReAct pattern configuration */
  react: ReActConfigSchema.optional(),

  /** ReWOO pattern configuration */
  rewoo: ReWooConfigSchema.optional(),

  /** External services configuration */
  services: ServicesConfigSchema.optional(),
});

export type AppConfigInput = z.input<typeof AppConfigSchema>;
export type AppConfig = z.output<typeof AppConfigSchema>;

/**
 * Validate configuration and return typed result
 */
export function validateConfig<T extends z.ZodSchema>(
  schema: T,
  config: unknown
): z.infer<T> {
  const result = schema.safeParse(config);

  if (!result.success) {
    const errors = result.error.errors
      .map((e) => `  - ${e.path.join('.')}: ${e.message}`)
      .join('\n');
    throw new Error(`Configuration validation failed:\n${errors}`);
  }

  return result.data;
}

/**
 * Get resolved AI configuration with provider defaults applied
 */
export function resolveAiConfig(config: AiConfig): Required<
  Omit<AiConfig, 'topP' | 'frequencyPenalty' | 'presencePenalty'>
> & {
  topP?: number;
  frequencyPenalty?: number;
  presencePenalty?: number;
} {
  const provider = PROVIDERS[config.provider];

  return {
    provider: config.provider,
    model: config.model ?? provider.defaultModel,
    apiKey: config.apiKey ?? process.env[provider.apiKeyEnvVar] ?? '',
    baseUrl: config.baseUrl ?? provider.baseUrl,
    maxTokens: config.maxTokens ?? provider.defaultMaxTokens,
    temperature: config.temperature ?? provider.defaultTemperature,
    timeoutMs: config.timeoutMs,
    maxRetries: config.maxRetries,
    topP: config.topP,
    frequencyPenalty: config.frequencyPenalty,
    presencePenalty: config.presencePenalty,
  };
}
