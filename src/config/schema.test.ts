/**
 * @fileoverview Tests for Configuration Schema
 */

import { describe, it, expect } from 'vitest';
import {
  AiConfigSchema,
  ReActConfigSchema,
  ReWooConfigSchema,
  AppConfigSchema,
  validateConfig,
  resolveAiConfig,
  type AiConfig,
} from './schema.js';

describe('schema', () => {
  describe('AiConfigSchema', () => {
    it('should accept minimal valid config', () => {
      const config = {};
      const result = AiConfigSchema.safeParse(config);
      expect(result.success).toBe(true);
      if (result.success) {
        expect(result.data.provider).toBe('openai');
        expect(result.data.timeoutMs).toBe(30000);
        expect(result.data.maxRetries).toBe(3);
      }
    });

    it('should accept full config', () => {
      const config = {
        provider: 'anthropic',
        model: 'claude-3-5-sonnet-20241022',
        apiKey: 'test-key',
        baseUrl: 'https://api.anthropic.com/v1',
        maxTokens: 4096,
        temperature: 0.7,
        timeoutMs: 60000,
        maxRetries: 5,
        topP: 0.9,
        frequencyPenalty: 0.5,
        presencePenalty: 0.5,
      };
      const result = AiConfigSchema.safeParse(config);
      expect(result.success).toBe(true);
      if (result.success) {
        expect(result.data.provider).toBe('anthropic');
        expect(result.data.model).toBe('claude-3-5-sonnet-20241022');
      }
    });

    it('should reject invalid provider', () => {
      const config = { provider: 'invalid-provider' };
      const result = AiConfigSchema.safeParse(config);
      expect(result.success).toBe(false);
    });

    it('should reject invalid temperature', () => {
      const config = { temperature: 3.0 }; // Max is 2.0
      const result = AiConfigSchema.safeParse(config);
      expect(result.success).toBe(false);
    });

    it('should reject negative maxTokens', () => {
      const config = { maxTokens: -100 };
      const result = AiConfigSchema.safeParse(config);
      expect(result.success).toBe(false);
    });

    it('should reject invalid baseUrl', () => {
      const config = { baseUrl: 'not-a-url' };
      const result = AiConfigSchema.safeParse(config);
      expect(result.success).toBe(false);
    });

    it('should accept valid baseUrl', () => {
      const config = { baseUrl: 'http://localhost:8080/v1' };
      const result = AiConfigSchema.safeParse(config);
      expect(result.success).toBe(true);
    });
  });

  describe('ReActConfigSchema', () => {
    it('should accept minimal config with required ai field', () => {
      const config = {
        ai: { provider: 'openai' },
      };
      const result = ReActConfigSchema.safeParse(config);
      expect(result.success).toBe(true);
      if (result.success) {
        expect(result.data.maxIterations).toBe(10);
        expect(result.data.streaming).toBe(true);
        expect(result.data.logging).toBe(true);
      }
    });

    it('should apply defaults correctly', () => {
      const config = { ai: {} };
      const result = ReActConfigSchema.safeParse(config);
      expect(result.success).toBe(true);
      if (result.success) {
        expect(result.data.maxIterations).toBe(10);
        expect(result.data.typingSpeed).toBe(50);
        expect(result.data.logDir).toBe('./logs/react');
      }
    });

    it('should accept custom values', () => {
      const config = {
        ai: { provider: 'groq', model: 'llama-3.3-70b-versatile' },
        maxIterations: 20,
        streaming: false,
        typingSpeed: 100,
        logging: false,
        logDir: './custom/logs',
      };
      const result = ReActConfigSchema.safeParse(config);
      expect(result.success).toBe(true);
      if (result.success) {
        expect(result.data.maxIterations).toBe(20);
        expect(result.data.streaming).toBe(false);
      }
    });

    it('should accept tools configuration', () => {
      const config = {
        ai: {},
        tools: {
          calculator: { enabled: true },
          search: { enabled: false },
          thought: { enabled: true, options: { verbose: true } },
        },
      };
      const result = ReActConfigSchema.safeParse(config);
      expect(result.success).toBe(true);
    });
  });

  describe('ReWooConfigSchema', () => {
    it('should accept config with planner AI', () => {
      const config = {
        plannerAi: { provider: 'openai' },
      };
      const result = ReWooConfigSchema.safeParse(config);
      expect(result.success).toBe(true);
      if (result.success) {
        expect(result.data.maxSteps).toBe(10);
        expect(result.data.logging).toBe(true);
      }
    });

    it('should accept separate solver AI config', () => {
      const config = {
        plannerAi: { provider: 'openai', model: 'gpt-4o' },
        solverAi: { provider: 'anthropic', model: 'claude-3-5-sonnet-20241022' },
      };
      const result = ReWooConfigSchema.safeParse(config);
      expect(result.success).toBe(true);
      if (result.success) {
        expect(result.data.plannerAi.provider).toBe('openai');
        expect(result.data.solverAi?.provider).toBe('anthropic');
      }
    });
  });

  describe('AppConfigSchema', () => {
    it('should accept empty config with defaults', () => {
      const config = {};
      const result = AppConfigSchema.safeParse(config);
      expect(result.success).toBe(true);
      if (result.success) {
        expect(result.data.env).toBe('development');
        expect(result.data.debug).toBe(false);
      }
    });

    it('should accept full app config', () => {
      const config = {
        env: 'production',
        debug: true,
        defaultAi: { provider: 'anthropic' },
        react: {
          ai: { provider: 'openai' },
          maxIterations: 15,
        },
        rewoo: {
          plannerAi: { provider: 'groq' },
          maxSteps: 20,
        },
        services: {
          tavily: { apiKey: 'test-key' },
          postgres: { host: 'localhost', port: 5432 },
        },
      };
      const result = AppConfigSchema.safeParse(config);
      expect(result.success).toBe(true);
    });

    it('should reject invalid env', () => {
      const config = { env: 'invalid' };
      const result = AppConfigSchema.safeParse(config);
      expect(result.success).toBe(false);
    });
  });

  describe('validateConfig', () => {
    it('should return validated config for valid input', () => {
      const config = { provider: 'openai', temperature: 0.5 };
      const result = validateConfig(AiConfigSchema, config);
      expect(result.provider).toBe('openai');
      expect(result.temperature).toBe(0.5);
    });

    it('should throw error for invalid input', () => {
      const config = { provider: 'invalid' };
      expect(() => validateConfig(AiConfigSchema, config)).toThrow(
        'Configuration validation failed'
      );
    });

    it('should include field path in error message', () => {
      const config = { temperature: 5 };
      expect(() => validateConfig(AiConfigSchema, config)).toThrow(
        'temperature'
      );
    });
  });

  describe('resolveAiConfig', () => {
    it('should resolve OpenAI defaults', () => {
      const config: AiConfig = {
        provider: 'openai',
        timeoutMs: 30000,
        maxRetries: 3,
      };
      const resolved = resolveAiConfig(config);
      expect(resolved.model).toBe('gpt-4o');
      expect(resolved.baseUrl).toBe('https://api.openai.com/v1');
      expect(resolved.maxTokens).toBe(4096);
      expect(resolved.temperature).toBe(0.7);
    });

    it('should resolve Anthropic defaults', () => {
      const config: AiConfig = {
        provider: 'anthropic',
        timeoutMs: 30000,
        maxRetries: 3,
      };
      const resolved = resolveAiConfig(config);
      expect(resolved.model).toBe('claude-sonnet-4-20250514');
      expect(resolved.baseUrl).toBe('https://api.anthropic.com/v1');
    });

    it('should use provided values over defaults', () => {
      const config: AiConfig = {
        provider: 'openai',
        model: 'gpt-3.5-turbo',
        maxTokens: 2048,
        temperature: 0.3,
        baseUrl: 'http://localhost:8080/v1',
        timeoutMs: 60000,
        maxRetries: 5,
      };
      const resolved = resolveAiConfig(config);
      expect(resolved.model).toBe('gpt-3.5-turbo');
      expect(resolved.maxTokens).toBe(2048);
      expect(resolved.temperature).toBe(0.3);
      expect(resolved.baseUrl).toBe('http://localhost:8080/v1');
    });

    it('should preserve optional parameters', () => {
      const config: AiConfig = {
        provider: 'openai',
        topP: 0.9,
        frequencyPenalty: 0.5,
        presencePenalty: 0.3,
        timeoutMs: 30000,
        maxRetries: 3,
      };
      const resolved = resolveAiConfig(config);
      expect(resolved.topP).toBe(0.9);
      expect(resolved.frequencyPenalty).toBe(0.5);
      expect(resolved.presencePenalty).toBe(0.3);
    });
  });
});
