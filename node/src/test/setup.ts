/**
 * @fileoverview Vitest Test Setup
 *
 * Global test configuration and utilities. This file runs before each test file.
 */

import { beforeAll, afterAll, afterEach, vi } from 'vitest';

// Set test environment
process.env['NODE_ENV'] = 'test';

// Mock environment variables for tests
beforeAll(() => {
  // Set up default test environment variables
  process.env['OPENAI_API_KEY'] = 'test-openai-key';
  process.env['ANTHROPIC_API_KEY'] = 'test-anthropic-key';
  process.env['GROQ_API_KEY'] = 'test-groq-key';
  process.env['TAVILY_API_KEY'] = 'test-tavily-key';
});

// Clean up after each test
afterEach(() => {
  vi.clearAllMocks();
  vi.restoreAllMocks();
});

// Global cleanup
afterAll(() => {
  vi.resetAllMocks();
});

/**
 * Helper to create a mock OpenAI completion response
 */
export function createMockCompletion(content: string) {
  return {
    id: 'test-completion-id',
    object: 'chat.completion',
    created: Date.now(),
    model: 'gpt-4o',
    choices: [
      {
        index: 0,
        message: {
          role: 'assistant',
          content,
        },
        finish_reason: 'stop',
      },
    ],
    usage: {
      prompt_tokens: 10,
      completion_tokens: 20,
      total_tokens: 30,
    },
  };
}

/**
 * Helper to create a mock streaming response
 */
export function createMockStream(chunks: string[]) {
  return {
    async *[Symbol.asyncIterator]() {
      for (const chunk of chunks) {
        yield {
          choices: [
            {
              delta: { content: chunk },
              index: 0,
            },
          ],
        };
      }
    },
  };
}

/**
 * Wait for a condition to be true
 */
export async function waitFor(
  condition: () => boolean,
  timeout: number = 5000,
  interval: number = 100
): Promise<void> {
  const start = Date.now();
  while (!condition()) {
    if (Date.now() - start > timeout) {
      throw new Error('waitFor timeout exceeded');
    }
    await new Promise((resolve) => setTimeout(resolve, interval));
  }
}

/**
 * Create a deferred promise for testing async behavior
 */
export function createDeferred<T>() {
  let resolve: (value: T) => void;
  let reject: (reason?: unknown) => void;

  const promise = new Promise<T>((res, rej) => {
    resolve = res;
    reject = rej;
  });

  return {
    promise,
    resolve: resolve!,
    reject: reject!,
  };
}
