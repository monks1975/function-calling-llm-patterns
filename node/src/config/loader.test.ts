/**
 * @fileoverview Tests for Configuration Loader
 */

import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import {
  loadConfig,
  loadAiConfig,
  loadReActConfig,
  loadReWooConfig,
  clearConfigCache,
  createConfigBuilder,
} from './loader.js';

describe('loader', () => {
  beforeEach(() => {
    // Clear cache before each test
    clearConfigCache();

    // Reset environment variables
    vi.stubEnv('LLM_PROVIDER', '');
    vi.stubEnv('LLM_MODEL', '');
    vi.stubEnv('MODEL', '');
    vi.stubEnv('MAX_TOKENS', '');
    vi.stubEnv('TEMPERATURE', '');
    vi.stubEnv('NODE_ENV', 'test');
  });

  afterEach(() => {
    vi.unstubAllEnvs();
  });

  describe('loadConfig', () => {
    it('should load default config', async () => {
      const config = await loadConfig();
      expect(config.env).toBe('test');
      expect(config.debug).toBe(false);
    });

    it('should apply overrides', async () => {
      const config = await loadConfig({
        debug: true,
        defaultAi: { provider: 'anthropic' },
      });
      expect(config.debug).toBe(true);
      expect(config.defaultAi?.provider).toBe('anthropic');
    });

    it('should load from environment variables', async () => {
      vi.stubEnv('LLM_PROVIDER', 'groq');
      vi.stubEnv('DEBUG', 'true');
      clearConfigCache();

      const config = await loadConfig();
      expect(config.defaultAi?.provider).toBe('groq');
      expect(config.debug).toBe(true);
    });

    it('should cache config', async () => {
      const config1 = await loadConfig({ debug: true });
      const config2 = await loadConfig();
      expect(config2.debug).toBe(true); // Should use cached value
    });

    it('should reload when requested', async () => {
      await loadConfig({ debug: true });
      clearConfigCache();
      const config = await loadConfig({ debug: false }, { reload: true });
      expect(config.debug).toBe(false);
    });
  });

  describe('loadAiConfig', () => {
    it('should load default AI config', async () => {
      const config = await loadAiConfig();
      expect(config.provider).toBe('openai');
      expect(config.model).toBe('gpt-4o');
      expect(config.baseUrl).toBe('https://api.openai.com/v1');
    });

    it('should apply overrides', async () => {
      const config = await loadAiConfig({
        provider: 'anthropic',
        model: 'claude-3-5-sonnet-20241022',
      });
      expect(config.provider).toBe('anthropic');
      expect(config.model).toBe('claude-3-5-sonnet-20241022');
      expect(config.baseUrl).toBe('https://api.anthropic.com/v1');
    });

    it('should load model from environment', async () => {
      vi.stubEnv('LLM_MODEL', 'gpt-4-turbo');
      clearConfigCache();

      const config = await loadAiConfig();
      expect(config.model).toBe('gpt-4-turbo');
    });

    it('should load temperature from environment', async () => {
      vi.stubEnv('TEMPERATURE', '0.3');
      clearConfigCache();

      const config = await loadAiConfig();
      expect(config.temperature).toBe(0.3);
    });

    it('should load max tokens from environment', async () => {
      vi.stubEnv('MAX_TOKENS', '2048');
      clearConfigCache();

      const config = await loadAiConfig();
      expect(config.maxTokens).toBe(2048);
    });

    it('should have API key from test setup', async () => {
      const config = await loadAiConfig();
      expect(config.apiKey).toBe('test-openai-key');
    });
  });

  describe('loadReActConfig', () => {
    it('should load default ReAct config', async () => {
      const config = await loadReActConfig();
      expect(config.ai.provider).toBe('openai');
      expect(config.maxIterations).toBe(10);
      expect(config.streaming).toBe(true);
    });

    it('should apply overrides', async () => {
      const config = await loadReActConfig({
        maxIterations: 20,
        streaming: false,
        ai: { provider: 'groq' },
      });
      expect(config.maxIterations).toBe(20);
      expect(config.streaming).toBe(false);
      expect(config.ai.provider).toBe('groq');
    });

    it('should have correct log directory', async () => {
      const config = await loadReActConfig();
      expect(config.logDir).toBe('./logs/react');
    });
  });

  describe('loadReWooConfig', () => {
    it('should load default ReWOO config', async () => {
      const config = await loadReWooConfig();
      expect(config.plannerAi.provider).toBe('openai');
      expect(config.maxSteps).toBe(10);
      expect(config.logging).toBe(true);
    });

    it('should apply overrides', async () => {
      const config = await loadReWooConfig({
        maxSteps: 15,
        plannerAi: { provider: 'anthropic' },
        solverAi: { provider: 'groq' },
      });
      expect(config.maxSteps).toBe(15);
      expect(config.plannerAi.provider).toBe('anthropic');
      expect(config.solverAi?.provider).toBe('groq');
    });

    it('should have correct log directory', async () => {
      const config = await loadReWooConfig();
      expect(config.logDir).toBe('./logs/rewoo');
    });
  });

  describe('clearConfigCache', () => {
    it('should clear cached config', async () => {
      await loadConfig({ debug: true });
      clearConfigCache();
      const config = await loadConfig({ debug: false });
      expect(config.debug).toBe(false);
    });
  });

  describe('createConfigBuilder', () => {
    it('should build config with fluent API', async () => {
      const config = await createConfigBuilder()
        .provider('anthropic')
        .model('claude-3-5-sonnet-20241022')
        .temperature(0.5)
        .maxTokens(2048)
        .debug(true)
        .build();

      expect(config.debug).toBe(true);
      expect(config.defaultAi?.provider).toBe('anthropic');
      expect(config.defaultAi?.model).toBe('claude-3-5-sonnet-20241022');
      expect(config.defaultAi?.temperature).toBe(0.5);
      expect(config.defaultAi?.maxTokens).toBe(2048);
    });

    it('should allow chaining methods', async () => {
      const builder = createConfigBuilder();
      const result = builder.provider('openai').model('gpt-4o');
      expect(result).toBe(builder); // Same builder returned
    });

    it('should set custom base URL', async () => {
      const config = await createConfigBuilder()
        .baseUrl('http://localhost:8080/v1')
        .build();

      expect(config.defaultAi?.baseUrl).toBe('http://localhost:8080/v1');
    });

    it('should set API key', async () => {
      const config = await createConfigBuilder()
        .apiKey('custom-api-key')
        .build();

      expect(config.defaultAi?.apiKey).toBe('custom-api-key');
    });
  });
});
