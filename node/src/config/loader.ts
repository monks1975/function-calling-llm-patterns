/**
 * @fileoverview Configuration Loader
 *
 * Loads configuration from multiple sources with precedence:
 * 1. Explicit config passed to functions (highest priority)
 * 2. Environment variables
 * 3. Config file (llm-patterns.config.ts or .json)
 * 4. Default values (lowest priority)
 */

import { existsSync, readFileSync } from 'node:fs';
import { resolve, join } from 'node:path';
import { config as loadDotenv } from 'dotenv';
import {
  AppConfigSchema,
  AiConfigSchema,
  ReActConfigSchema,
  ReWooConfigSchema,
  validateConfig,
  resolveAiConfig,
  type AppConfig,
  type AppConfigInput,
  type AiConfig,
  type AiConfigInput,
  type ReActConfig,
  type ReActConfigInput,
  type ReWooConfig,
  type ReWooConfigInput,
} from './schema.js';
import { type ProviderName, PROVIDERS } from './providers.js';

// Load environment variables
loadDotenv();

/**
 * Configuration file names to search for
 */
const CONFIG_FILES = [
  'llm-patterns.config.ts',
  'llm-patterns.config.js',
  'llm-patterns.config.json',
  '.llm-patternsrc',
  '.llm-patternsrc.json',
];

/**
 * Cached configuration
 */
let cachedConfig: AppConfig | null = null;

/**
 * Load configuration from file if it exists
 */
async function loadConfigFile(cwd: string = process.cwd()): Promise<AppConfigInput | null> {
  for (const filename of CONFIG_FILES) {
    const filepath = join(cwd, filename);
    if (existsSync(filepath)) {
      if (filename.endsWith('.json') || filename === '.llm-patternsrc') {
        const content = readFileSync(filepath, 'utf-8');
        return JSON.parse(content) as AppConfigInput;
      }

      if (filename.endsWith('.ts') || filename.endsWith('.js')) {
        // Dynamic import for TS/JS config files
        const module = await import(resolve(filepath));
        return module.default as AppConfigInput;
      }
    }
  }
  return null;
}

/**
 * Load AI configuration from environment variables
 */
function loadAiConfigFromEnv(): Partial<AiConfigInput> {
  const config: Partial<AiConfigInput> = {};

  // Provider from environment
  const provider = process.env['LLM_PROVIDER'] as ProviderName | undefined;
  if (provider && provider in PROVIDERS) {
    config.provider = provider;
  }

  // Model
  if (process.env['LLM_MODEL']) {
    config.model = process.env['LLM_MODEL'];
  } else if (process.env['MODEL']) {
    config.model = process.env['MODEL'];
  }

  // API Key based on provider
  const providerName = config.provider ?? 'openai';
  const providerDef = PROVIDERS[providerName];
  if (providerDef && process.env[providerDef.apiKeyEnvVar]) {
    config.apiKey = process.env[providerDef.apiKeyEnvVar];
  }

  // Base URL
  if (process.env['LLM_BASE_URL']) {
    config.baseUrl = process.env['LLM_BASE_URL'];
  }

  // Max tokens
  if (process.env['MAX_TOKENS']) {
    const maxTokens = parseInt(process.env['MAX_TOKENS'], 10);
    if (!isNaN(maxTokens)) {
      config.maxTokens = maxTokens;
    }
  }

  // Temperature
  if (process.env['TEMPERATURE']) {
    const temperature = parseFloat(process.env['TEMPERATURE']);
    if (!isNaN(temperature)) {
      config.temperature = temperature;
    }
  }

  // Timeout
  if (process.env['LLM_TIMEOUT_MS']) {
    const timeout = parseInt(process.env['LLM_TIMEOUT_MS'], 10);
    if (!isNaN(timeout)) {
      config.timeoutMs = timeout;
    }
  }

  // Max retries
  if (process.env['LLM_MAX_RETRIES']) {
    const retries = parseInt(process.env['LLM_MAX_RETRIES'], 10);
    if (!isNaN(retries)) {
      config.maxRetries = retries;
    }
  }

  return config;
}

/**
 * Load services configuration from environment
 */
function loadServicesConfigFromEnv(): AppConfigInput['services'] {
  return {
    tavily: {
      apiKey: process.env['TAVILY_API_KEY'],
    },
    dojo: {
      apiKey: process.env['DOJO_API_KEY'],
      baseUrl: process.env['DOJO_API_BASE_URL'],
      libraryUuid: process.env['DOJO_API_LIBRARY_UUID'],
    },
    postgres: {
      connectionString: process.env['DATABASE_URL'],
      host: process.env['POSTGRES_HOST'],
      port: process.env['POSTGRES_PORT']
        ? parseInt(process.env['POSTGRES_PORT'], 10)
        : undefined,
      database: process.env['POSTGRES_DB'],
      user: process.env['POSTGRES_USER'],
      password: process.env['POSTGRES_PASSWORD'],
    },
  };
}

/**
 * Deep merge two objects
 */
function deepMerge<T extends Record<string, unknown>>(
  target: T,
  source: Partial<T>
): T {
  const result = { ...target };

  for (const key of Object.keys(source) as Array<keyof T>) {
    const sourceValue = source[key];
    const targetValue = result[key];

    if (
      sourceValue !== undefined &&
      typeof sourceValue === 'object' &&
      sourceValue !== null &&
      !Array.isArray(sourceValue) &&
      typeof targetValue === 'object' &&
      targetValue !== null &&
      !Array.isArray(targetValue)
    ) {
      result[key] = deepMerge(
        targetValue as Record<string, unknown>,
        sourceValue as Record<string, unknown>
      ) as T[keyof T];
    } else if (sourceValue !== undefined) {
      result[key] = sourceValue as T[keyof T];
    }
  }

  return result;
}

/**
 * Load the full application configuration
 *
 * @param overrides - Optional configuration overrides
 * @param options - Loading options
 * @returns Validated application configuration
 */
export async function loadConfig(
  overrides?: Partial<AppConfigInput>,
  options?: { cwd?: string; reload?: boolean }
): Promise<AppConfig> {
  // Return cached config unless reload requested
  if (cachedConfig && !options?.reload) {
    return overrides ? deepMerge(cachedConfig, overrides as Record<string, unknown>) : cachedConfig;
  }

  // Load from file
  const fileConfig = await loadConfigFile(options?.cwd);

  // Load from environment
  const envConfig: AppConfigInput = {
    env:
      (process.env['NODE_ENV'] as 'development' | 'production' | 'test') ??
      'development',
    debug: process.env['DEBUG'] === 'true',
    defaultAi: loadAiConfigFromEnv(),
    services: loadServicesConfigFromEnv(),
  };

  // Merge configs with precedence: overrides > env > file > defaults
  let merged: AppConfigInput = {};

  if (fileConfig) {
    merged = deepMerge(merged, fileConfig);
  }
  merged = deepMerge(merged, envConfig);
  if (overrides) {
    merged = deepMerge(merged, overrides);
  }

  // Validate and cache
  cachedConfig = validateConfig(AppConfigSchema, merged);
  return cachedConfig;
}

/**
 * Load AI configuration only
 *
 * @param overrides - Optional configuration overrides
 * @returns Resolved AI configuration
 */
export async function loadAiConfig(
  overrides?: Partial<AiConfigInput>
): Promise<ReturnType<typeof resolveAiConfig>> {
  const envConfig = loadAiConfigFromEnv();
  const merged = deepMerge(envConfig, overrides ?? {});
  const validated = validateConfig(AiConfigSchema, merged);
  return resolveAiConfig(validated);
}

/**
 * Load ReAct pattern configuration
 *
 * @param overrides - Optional configuration overrides
 * @returns Validated ReAct configuration
 */
export async function loadReActConfig(
  overrides?: Partial<ReActConfigInput>
): Promise<ReActConfig> {
  const appConfig = await loadConfig();
  const envConfig = loadAiConfigFromEnv();

  let merged: ReActConfigInput = {
    ai: envConfig,
  };

  if (appConfig.react) {
    merged = deepMerge(merged, appConfig.react);
  }
  if (appConfig.defaultAi) {
    merged.ai = deepMerge(merged.ai ?? {}, appConfig.defaultAi);
  }
  if (overrides) {
    merged = deepMerge(merged, overrides);
  }

  return validateConfig(ReActConfigSchema, merged);
}

/**
 * Load ReWOO pattern configuration
 *
 * @param overrides - Optional configuration overrides
 * @returns Validated ReWOO configuration
 */
export async function loadReWooConfig(
  overrides?: Partial<ReWooConfigInput>
): Promise<ReWooConfig> {
  const appConfig = await loadConfig();
  const envConfig = loadAiConfigFromEnv();

  let merged: ReWooConfigInput = {
    plannerAi: envConfig,
  };

  if (appConfig.rewoo) {
    merged = deepMerge(merged, appConfig.rewoo);
  }
  if (appConfig.defaultAi) {
    merged.plannerAi = deepMerge(merged.plannerAi ?? {}, appConfig.defaultAi);
  }
  if (overrides) {
    merged = deepMerge(merged, overrides);
  }

  return validateConfig(ReWooConfigSchema, merged);
}

/**
 * Clear cached configuration
 */
export function clearConfigCache(): void {
  cachedConfig = null;
}

/**
 * Create a configuration builder for fluent API
 */
export function createConfigBuilder() {
  let config: Partial<AppConfigInput> = {};

  return {
    provider(name: ProviderName) {
      config.defaultAi = { ...config.defaultAi, provider: name };
      return this;
    },
    model(id: string) {
      config.defaultAi = { ...config.defaultAi, model: id };
      return this;
    },
    apiKey(key: string) {
      config.defaultAi = { ...config.defaultAi, apiKey: key };
      return this;
    },
    baseUrl(url: string) {
      config.defaultAi = { ...config.defaultAi, baseUrl: url };
      return this;
    },
    maxTokens(tokens: number) {
      config.defaultAi = { ...config.defaultAi, maxTokens: tokens };
      return this;
    },
    temperature(temp: number) {
      config.defaultAi = { ...config.defaultAi, temperature: temp };
      return this;
    },
    debug(enabled: boolean = true) {
      config.debug = enabled;
      return this;
    },
    async build(): Promise<AppConfig> {
      return loadConfig(config);
    },
  };
}
