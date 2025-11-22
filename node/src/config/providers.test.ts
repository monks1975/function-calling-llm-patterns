/**
 * @fileoverview Tests for Provider Definitions
 */

import { describe, it, expect } from 'vitest';
import {
  PROVIDERS,
  ProviderName,
  getProvider,
  getModel,
  listProviders,
  listModels,
} from './providers.js';

describe('providers', () => {
  describe('PROVIDERS registry', () => {
    it('should have all expected providers defined', () => {
      const expectedProviders: ProviderName[] = [
        'openai',
        'anthropic',
        'groq',
        'together',
        'deepseek',
        'cerebras',
        'ollama',
        'custom',
      ];

      for (const provider of expectedProviders) {
        expect(PROVIDERS[provider]).toBeDefined();
        expect(PROVIDERS[provider].name).toBeTruthy();
      }
    });

    it('should have valid base URLs for providers requiring API', () => {
      const providersWithUrls: ProviderName[] = [
        'openai',
        'anthropic',
        'groq',
        'together',
        'deepseek',
        'cerebras',
      ];

      for (const provider of providersWithUrls) {
        const def = PROVIDERS[provider];
        expect(def.baseUrl).toMatch(/^https?:\/\//);
      }
    });

    it('should have apiKeyEnvVar for all providers', () => {
      for (const [name, def] of Object.entries(PROVIDERS)) {
        expect(def.apiKeyEnvVar, `${name} should have apiKeyEnvVar`).toBeTruthy();
      }
    });

    it('should have at least one model for each non-custom provider', () => {
      for (const [name, def] of Object.entries(PROVIDERS)) {
        if (name !== 'custom') {
          expect(def.models.length, `${name} should have models`).toBeGreaterThan(0);
          expect(def.defaultModel, `${name} should have defaultModel`).toBeTruthy();
        }
      }
    });
  });

  describe('OpenAI provider', () => {
    const openai = PROVIDERS.openai;

    it('should have correct base URL', () => {
      expect(openai.baseUrl).toBe('https://api.openai.com/v1');
    });

    it('should use OPENAI_API_KEY environment variable', () => {
      expect(openai.apiKeyEnvVar).toBe('OPENAI_API_KEY');
    });

    it('should have gpt-4o as default model', () => {
      expect(openai.defaultModel).toBe('gpt-4o');
    });

    it('should have models with function calling support', () => {
      for (const model of openai.models) {
        expect(model.supportsFunctionCalling).toBe(true);
      }
    });

    it('should have valid context windows', () => {
      for (const model of openai.models) {
        expect(model.contextWindow).toBeGreaterThan(0);
        expect(model.maxOutputTokens).toBeGreaterThan(0);
        expect(model.maxOutputTokens).toBeLessThanOrEqual(model.contextWindow);
      }
    });
  });

  describe('Anthropic provider', () => {
    const anthropic = PROVIDERS.anthropic;

    it('should have correct base URL', () => {
      expect(anthropic.baseUrl).toBe('https://api.anthropic.com/v1');
    });

    it('should have claude models', () => {
      expect(anthropic.models.some((m) => m.id.includes('claude'))).toBe(true);
    });

    it('should have 200K context window for Claude 3', () => {
      const claude3Models = anthropic.models.filter((m) =>
        m.id.includes('claude-3')
      );
      for (const model of claude3Models) {
        expect(model.contextWindow).toBe(200000);
      }
    });
  });

  describe('getProvider', () => {
    it('should return provider definition by name', () => {
      const provider = getProvider('openai');
      expect(provider.name).toBe('OpenAI');
      expect(provider.baseUrl).toBe('https://api.openai.com/v1');
    });

    it('should return correct provider for all valid names', () => {
      const names: ProviderName[] = ['openai', 'anthropic', 'groq'];
      for (const name of names) {
        const provider = getProvider(name);
        expect(provider).toBeDefined();
        expect(provider.name).toBeTruthy();
      }
    });
  });

  describe('getModel', () => {
    it('should return model definition by provider and model ID', () => {
      const model = getModel('openai', 'gpt-4o');
      expect(model).toBeDefined();
      expect(model?.name).toBe('GPT-4o');
      expect(model?.supportsFunctionCalling).toBe(true);
    });

    it('should return undefined for non-existent model', () => {
      const model = getModel('openai', 'non-existent-model');
      expect(model).toBeUndefined();
    });

    it('should find models across different providers', () => {
      expect(getModel('anthropic', 'claude-3-5-sonnet-20241022')).toBeDefined();
      expect(getModel('groq', 'llama-3.3-70b-versatile')).toBeDefined();
    });
  });

  describe('listProviders', () => {
    it('should return array of provider names', () => {
      const providers = listProviders();
      expect(Array.isArray(providers)).toBe(true);
      expect(providers.length).toBeGreaterThan(0);
      expect(providers).toContain('openai');
      expect(providers).toContain('anthropic');
    });

    it('should include all defined providers', () => {
      const providers = listProviders();
      expect(providers.length).toBe(Object.keys(PROVIDERS).length);
    });
  });

  describe('listModels', () => {
    it('should return array of models for a provider', () => {
      const models = listModels('openai');
      expect(Array.isArray(models)).toBe(true);
      expect(models.length).toBeGreaterThan(0);
    });

    it('should return models with required properties', () => {
      const models = listModels('openai');
      for (const model of models) {
        expect(model.id).toBeTruthy();
        expect(model.name).toBeTruthy();
        expect(typeof model.contextWindow).toBe('number');
        expect(typeof model.maxOutputTokens).toBe('number');
        expect(typeof model.supportsFunctionCalling).toBe('boolean');
        expect(typeof model.supportsVision).toBe('boolean');
      }
    });

    it('should return empty array for custom provider', () => {
      const models = listModels('custom');
      expect(models).toEqual([]);
    });
  });

  describe('ProviderName enum', () => {
    it('should validate correct provider names', () => {
      expect(ProviderName.safeParse('openai').success).toBe(true);
      expect(ProviderName.safeParse('anthropic').success).toBe(true);
      expect(ProviderName.safeParse('groq').success).toBe(true);
    });

    it('should reject invalid provider names', () => {
      expect(ProviderName.safeParse('invalid').success).toBe(false);
      expect(ProviderName.safeParse('').success).toBe(false);
      expect(ProviderName.safeParse(123).success).toBe(false);
    });
  });
});
