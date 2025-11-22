/**
 * @fileoverview Model Provider Definitions
 *
 * Defines all supported LLM providers with their base URLs, available models,
 * and default configurations. Add new providers here to extend support.
 */

import { z } from 'zod';

/**
 * Supported LLM providers
 */
export const ProviderName = z.enum([
  'openai',
  'anthropic',
  'groq',
  'together',
  'deepseek',
  'cerebras',
  'ollama',
  'custom',
]);

export type ProviderName = z.infer<typeof ProviderName>;

/**
 * Provider configuration with base URLs and model information
 */
export interface ProviderDefinition {
  /** Display name for the provider */
  name: string;
  /** Base URL for the API */
  baseUrl: string;
  /** Environment variable name for the API key */
  apiKeyEnvVar: string;
  /** Whether an API key is required */
  requiresApiKey: boolean;
  /** Available models for this provider */
  models: ModelDefinition[];
  /** Default model to use if none specified */
  defaultModel: string;
  /** Default max tokens for completions */
  defaultMaxTokens: number;
  /** Default temperature */
  defaultTemperature: number;
}

/**
 * Model definition with capabilities and limits
 */
export interface ModelDefinition {
  /** Model identifier used in API calls */
  id: string;
  /** Human-readable name */
  name: string;
  /** Context window size in tokens */
  contextWindow: number;
  /** Maximum output tokens */
  maxOutputTokens: number;
  /** Whether the model supports function calling */
  supportsFunctionCalling: boolean;
  /** Whether the model supports vision/images */
  supportsVision: boolean;
  /** Cost per 1K input tokens (USD) - for estimation */
  inputCostPer1K?: number;
  /** Cost per 1K output tokens (USD) - for estimation */
  outputCostPer1K?: number;
}

/**
 * Provider definitions registry
 */
export const PROVIDERS: Record<ProviderName, ProviderDefinition> = {
  openai: {
    name: 'OpenAI',
    baseUrl: 'https://api.openai.com/v1',
    apiKeyEnvVar: 'OPENAI_API_KEY',
    requiresApiKey: true,
    defaultModel: 'gpt-4o',
    defaultMaxTokens: 4096,
    defaultTemperature: 0.7,
    models: [
      {
        id: 'gpt-4o',
        name: 'GPT-4o',
        contextWindow: 128000,
        maxOutputTokens: 16384,
        supportsFunctionCalling: true,
        supportsVision: true,
        inputCostPer1K: 0.0025,
        outputCostPer1K: 0.01,
      },
      {
        id: 'gpt-4o-mini',
        name: 'GPT-4o Mini',
        contextWindow: 128000,
        maxOutputTokens: 16384,
        supportsFunctionCalling: true,
        supportsVision: true,
        inputCostPer1K: 0.00015,
        outputCostPer1K: 0.0006,
      },
      {
        id: 'gpt-4-turbo',
        name: 'GPT-4 Turbo',
        contextWindow: 128000,
        maxOutputTokens: 4096,
        supportsFunctionCalling: true,
        supportsVision: true,
        inputCostPer1K: 0.01,
        outputCostPer1K: 0.03,
      },
      {
        id: 'gpt-3.5-turbo',
        name: 'GPT-3.5 Turbo',
        contextWindow: 16385,
        maxOutputTokens: 4096,
        supportsFunctionCalling: true,
        supportsVision: false,
        inputCostPer1K: 0.0005,
        outputCostPer1K: 0.0015,
      },
    ],
  },

  anthropic: {
    name: 'Anthropic',
    baseUrl: 'https://api.anthropic.com/v1',
    apiKeyEnvVar: 'ANTHROPIC_API_KEY',
    requiresApiKey: true,
    defaultModel: 'claude-sonnet-4-20250514',
    defaultMaxTokens: 4096,
    defaultTemperature: 0.7,
    models: [
      {
        id: 'claude-sonnet-4-20250514',
        name: 'Claude Sonnet 4',
        contextWindow: 200000,
        maxOutputTokens: 8192,
        supportsFunctionCalling: true,
        supportsVision: true,
        inputCostPer1K: 0.003,
        outputCostPer1K: 0.015,
      },
      {
        id: 'claude-3-5-sonnet-20241022',
        name: 'Claude 3.5 Sonnet',
        contextWindow: 200000,
        maxOutputTokens: 8192,
        supportsFunctionCalling: true,
        supportsVision: true,
        inputCostPer1K: 0.003,
        outputCostPer1K: 0.015,
      },
      {
        id: 'claude-3-opus-20240229',
        name: 'Claude 3 Opus',
        contextWindow: 200000,
        maxOutputTokens: 4096,
        supportsFunctionCalling: true,
        supportsVision: true,
        inputCostPer1K: 0.015,
        outputCostPer1K: 0.075,
      },
      {
        id: 'claude-3-haiku-20240307',
        name: 'Claude 3 Haiku',
        contextWindow: 200000,
        maxOutputTokens: 4096,
        supportsFunctionCalling: true,
        supportsVision: true,
        inputCostPer1K: 0.00025,
        outputCostPer1K: 0.00125,
      },
    ],
  },

  groq: {
    name: 'Groq',
    baseUrl: 'https://api.groq.com/openai/v1',
    apiKeyEnvVar: 'GROQ_API_KEY',
    requiresApiKey: true,
    defaultModel: 'llama-3.3-70b-versatile',
    defaultMaxTokens: 4096,
    defaultTemperature: 0.7,
    models: [
      {
        id: 'llama-3.3-70b-versatile',
        name: 'Llama 3.3 70B Versatile',
        contextWindow: 128000,
        maxOutputTokens: 32768,
        supportsFunctionCalling: true,
        supportsVision: false,
      },
      {
        id: 'llama-3.1-8b-instant',
        name: 'Llama 3.1 8B Instant',
        contextWindow: 128000,
        maxOutputTokens: 8192,
        supportsFunctionCalling: true,
        supportsVision: false,
      },
      {
        id: 'mixtral-8x7b-32768',
        name: 'Mixtral 8x7B',
        contextWindow: 32768,
        maxOutputTokens: 32768,
        supportsFunctionCalling: true,
        supportsVision: false,
      },
    ],
  },

  together: {
    name: 'Together AI',
    baseUrl: 'https://api.together.xyz/v1',
    apiKeyEnvVar: 'TOGETHER_API_KEY',
    requiresApiKey: true,
    defaultModel: 'meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo',
    defaultMaxTokens: 4096,
    defaultTemperature: 0.7,
    models: [
      {
        id: 'meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo',
        name: 'Llama 3.1 70B Instruct Turbo',
        contextWindow: 128000,
        maxOutputTokens: 4096,
        supportsFunctionCalling: true,
        supportsVision: false,
      },
      {
        id: 'meta-llama/Meta-Llama-3.1-8B-Instruct-Turbo',
        name: 'Llama 3.1 8B Instruct Turbo',
        contextWindow: 128000,
        maxOutputTokens: 4096,
        supportsFunctionCalling: true,
        supportsVision: false,
      },
      {
        id: 'Qwen/Qwen2.5-72B-Instruct-Turbo',
        name: 'Qwen 2.5 72B Instruct Turbo',
        contextWindow: 32768,
        maxOutputTokens: 4096,
        supportsFunctionCalling: true,
        supportsVision: false,
      },
    ],
  },

  deepseek: {
    name: 'DeepSeek',
    baseUrl: 'https://api.deepseek.com/v1',
    apiKeyEnvVar: 'DEEPSEEK_API_KEY',
    requiresApiKey: true,
    defaultModel: 'deepseek-chat',
    defaultMaxTokens: 4096,
    defaultTemperature: 0.7,
    models: [
      {
        id: 'deepseek-chat',
        name: 'DeepSeek Chat',
        contextWindow: 64000,
        maxOutputTokens: 4096,
        supportsFunctionCalling: true,
        supportsVision: false,
        inputCostPer1K: 0.00014,
        outputCostPer1K: 0.00028,
      },
      {
        id: 'deepseek-coder',
        name: 'DeepSeek Coder',
        contextWindow: 64000,
        maxOutputTokens: 4096,
        supportsFunctionCalling: true,
        supportsVision: false,
        inputCostPer1K: 0.00014,
        outputCostPer1K: 0.00028,
      },
    ],
  },

  cerebras: {
    name: 'Cerebras',
    baseUrl: 'https://api.cerebras.ai/v1',
    apiKeyEnvVar: 'CEREBRAS_API_KEY',
    requiresApiKey: true,
    defaultModel: 'llama3.1-70b',
    defaultMaxTokens: 4096,
    defaultTemperature: 0.7,
    models: [
      {
        id: 'llama3.1-70b',
        name: 'Llama 3.1 70B',
        contextWindow: 8192,
        maxOutputTokens: 4096,
        supportsFunctionCalling: true,
        supportsVision: false,
      },
      {
        id: 'llama3.1-8b',
        name: 'Llama 3.1 8B',
        contextWindow: 8192,
        maxOutputTokens: 4096,
        supportsFunctionCalling: true,
        supportsVision: false,
      },
    ],
  },

  ollama: {
    name: 'Ollama',
    baseUrl: 'http://localhost:11434/v1',
    apiKeyEnvVar: 'OLLAMA_API_KEY',
    requiresApiKey: false,
    defaultModel: 'llama3.2',
    defaultMaxTokens: 4096,
    defaultTemperature: 0.7,
    models: [
      {
        id: 'llama3.2',
        name: 'Llama 3.2',
        contextWindow: 128000,
        maxOutputTokens: 4096,
        supportsFunctionCalling: true,
        supportsVision: false,
      },
      {
        id: 'qwen2.5:14b',
        name: 'Qwen 2.5 14B',
        contextWindow: 32768,
        maxOutputTokens: 4096,
        supportsFunctionCalling: true,
        supportsVision: false,
      },
      {
        id: 'mistral',
        name: 'Mistral 7B',
        contextWindow: 32768,
        maxOutputTokens: 4096,
        supportsFunctionCalling: true,
        supportsVision: false,
      },
    ],
  },

  custom: {
    name: 'Custom Provider',
    baseUrl: '',
    apiKeyEnvVar: 'CUSTOM_API_KEY',
    requiresApiKey: false,
    defaultModel: '',
    defaultMaxTokens: 4096,
    defaultTemperature: 0.7,
    models: [],
  },
};

/**
 * Get provider definition by name
 */
export function getProvider(name: ProviderName): ProviderDefinition {
  return PROVIDERS[name];
}

/**
 * Get model definition by provider and model ID
 */
export function getModel(
  providerName: ProviderName,
  modelId: string
): ModelDefinition | undefined {
  const provider = PROVIDERS[providerName];
  return provider.models.find((m) => m.id === modelId);
}

/**
 * List all available providers
 */
export function listProviders(): ProviderName[] {
  return Object.keys(PROVIDERS) as ProviderName[];
}

/**
 * List all models for a provider
 */
export function listModels(providerName: ProviderName): ModelDefinition[] {
  return PROVIDERS[providerName].models;
}
