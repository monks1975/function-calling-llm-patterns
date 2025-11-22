/**
 * @fileoverview Tests for AI Error Classes
 */

import { describe, it, expect } from 'vitest';
import { AiError, ContentModerationError } from './errors.js';

describe('errors', () => {
  describe('AiError', () => {
    it('should create error with message only', () => {
      const error = new AiError('Something went wrong');
      expect(error.message).toBe('Something went wrong');
      expect(error.name).toBe('AiError');
      expect(error.attempt).toBeUndefined();
      expect(error.status).toBeUndefined();
    });

    it('should create error with all properties', () => {
      const error = new AiError(
        'API error',
        3,
        429,
        { 'retry-after': '60' },
        { code: 'rate_limit_exceeded' }
      );
      expect(error.message).toBe('API error');
      expect(error.attempt).toBe(3);
      expect(error.status).toBe(429);
      expect(error.headers).toEqual({ 'retry-after': '60' });
      expect(error.errorDetails).toEqual({ code: 'rate_limit_exceeded' });
    });

    it('should be an instance of Error', () => {
      const error = new AiError('Test error');
      expect(error).toBeInstanceOf(Error);
      expect(error).toBeInstanceOf(AiError);
    });

    it('should have correct name property', () => {
      const error = new AiError('Test');
      expect(error.name).toBe('AiError');
    });

    it('should be throwable and catchable', () => {
      expect(() => {
        throw new AiError('Thrown error');
      }).toThrow(AiError);
    });

    it('should preserve stack trace', () => {
      const error = new AiError('With stack');
      expect(error.stack).toBeDefined();
      expect(error.stack).toContain('AiError');
    });
  });

  describe('ContentModerationError', () => {
    it('should create error with message only', () => {
      const error = new ContentModerationError('Content blocked');
      expect(error.message).toBe('Content blocked');
      expect(error.name).toBe('ContentModerationError');
    });

    it('should create error with all properties', () => {
      const error = new ContentModerationError(
        'Content policy violation',
        1,
        400,
        {},
        { code: 'content_filter', categories: ['violence'] }
      );
      expect(error.message).toBe('Content policy violation');
      expect(error.attempt).toBe(1);
      expect(error.status).toBe(400);
      expect(error.errorDetails?.code).toBe('content_filter');
    });

    it('should be an instance of AiError', () => {
      const error = new ContentModerationError('Test');
      expect(error).toBeInstanceOf(Error);
      expect(error).toBeInstanceOf(AiError);
      expect(error).toBeInstanceOf(ContentModerationError);
    });

    it('should have correct name property', () => {
      const error = new ContentModerationError('Test');
      expect(error.name).toBe('ContentModerationError');
    });

    it('should be distinguishable from AiError', () => {
      const aiError = new AiError('AI error');
      const moderationError = new ContentModerationError('Moderation error');

      expect(aiError.name).not.toBe(moderationError.name);
      expect(aiError).not.toBeInstanceOf(ContentModerationError);
      expect(moderationError).toBeInstanceOf(AiError);
    });
  });
});
