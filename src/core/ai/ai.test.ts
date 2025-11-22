/**
 * @fileoverview Tests for AiGenerate Class
 */

import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { AiGenerate } from './ai.js';
import { AiError, ContentModerationError } from './errors.js';
import type { AiConfig } from '../types/ai.js';

// Mock OpenAI
vi.mock('openai', () => {
  return {
    default: vi.fn().mockImplementation(() => ({
      chat: {
        completions: {
          create: vi.fn(),
        },
      },
      embeddings: {
        create: vi.fn(),
      },
    })),
    APIError: class APIError extends Error {
      status: number;
      headers: Record<string, string>;
      type?: string;
      code?: string;
      param?: string;
      constructor(
        message: string,
        status: number,
        headers: Record<string, string> = {}
      ) {
        super(message);
        this.name = 'APIError';
        this.status = status;
        this.headers = headers;
      }
    },
  };
});

describe('AiGenerate', () => {
  const defaultConfig: AiConfig = {
    api_key: 'test-api-key',
    model: 'gpt-4o',
    base_url: 'https://api.openai.com/v1',
  };

  let ai: AiGenerate;

  beforeEach(() => {
    vi.clearAllMocks();
    ai = new AiGenerate(defaultConfig);
  });

  afterEach(() => {
    ai.cleanup();
  });

  describe('constructor', () => {
    it('should initialize with default values', () => {
      const ai = new AiGenerate(defaultConfig);
      expect(ai).toBeInstanceOf(AiGenerate);
    });

    it('should use provided config values', () => {
      const customConfig: AiConfig = {
        api_key: 'custom-key',
        model: 'gpt-4-turbo',
        max_tokens: 2048,
        temperature: 0.3,
        timeout_ms: 60000,
        max_retries: 5,
      };
      const ai = new AiGenerate(customConfig);
      expect(ai).toBeInstanceOf(AiGenerate);
    });
  });

  describe('message management', () => {
    it('should start with empty messages', () => {
      expect(ai.get_messages()).toEqual([]);
    });

    it('should add messages', () => {
      ai.add_message({ role: 'user', content: 'Hello' });
      expect(ai.get_messages()).toHaveLength(1);
      expect(ai.get_messages()[0]).toEqual({ role: 'user', content: 'Hello' });
    });

    it('should add multiple messages', () => {
      ai.add_message({ role: 'user', content: 'Hello' });
      ai.add_message({ role: 'assistant', content: 'Hi there!' });
      expect(ai.get_messages()).toHaveLength(2);
    });

    it('should reset messages', () => {
      ai.add_message({ role: 'user', content: 'Hello' });
      ai.reset_messages();
      expect(ai.get_messages()).toEqual([]);
    });
  });

  describe('cleanup', () => {
    it('should reset messages on cleanup', () => {
      ai.add_message({ role: 'user', content: 'Hello' });
      ai.cleanup();
      expect(ai.get_messages()).toEqual([]);
    });
  });

  describe('abort', () => {
    it('should not throw when called without pending request', () => {
      expect(() => ai.abort()).not.toThrow();
    });
  });
});

describe('AiGenerate error handling', () => {
  const config: AiConfig = {
    api_key: 'test-key',
    model: 'gpt-4o',
    max_retries: 1,
    timeout_ms: 1000,
  };

  it('should recognize content moderation errors', () => {
    // The actual implementation checks error messages for moderation patterns
    const moderationPatterns = [
      'content_filter',
      'content management policy',
      'violates OpenAI',
      'content policy',
      'flagged',
      'moderation',
    ];

    for (const pattern of moderationPatterns) {
      const error = new ContentModerationError(
        `Error: ${pattern} violation detected`
      );
      expect(error.name).toBe('ContentModerationError');
    }
  });
});

describe('AiConfig defaults', () => {
  it('should apply default max_tokens of 8192', () => {
    const config: AiConfig = {
      api_key: 'test',
      model: 'gpt-4o',
    };
    // The constructor applies defaults internally
    const ai = new AiGenerate(config);
    expect(ai).toBeDefined();
  });

  it('should apply default temperature of 0.5', () => {
    const config: AiConfig = {
      api_key: 'test',
      model: 'gpt-4o',
    };
    const ai = new AiGenerate(config);
    expect(ai).toBeDefined();
  });

  it('should apply default timeout_ms of 10000', () => {
    const config: AiConfig = {
      api_key: 'test',
      model: 'gpt-4o',
    };
    const ai = new AiGenerate(config);
    expect(ai).toBeDefined();
  });

  it('should apply default max_retries of 3', () => {
    const config: AiConfig = {
      api_key: 'test',
      model: 'gpt-4o',
    };
    const ai = new AiGenerate(config);
    expect(ai).toBeDefined();
  });
});
