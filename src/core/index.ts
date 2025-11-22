/**
 * @fileoverview Core Module Exports
 *
 * Main exports for the core functionality including AI generation,
 * database integration, and services.
 *
 * @example
 * ```typescript
 * import { AiGenerate, AiError } from 'llm-function-calling-patterns/core';
 * ```
 */

export { AiGenerate } from './ai/index.js';
export { AiError, ContentModerationError } from './ai/errors.js';
export type * from './types/index.js';
export * from './db/index.js';
export * from './services/index.js';
