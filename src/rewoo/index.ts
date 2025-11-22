/**
 * @fileoverview ReWOO Pattern Module Exports
 *
 * The ReWOO (Reasoning Without Observation) pattern implementation.
 * ReWOO decouples reasoning from observations by having a planner
 * create a full plan upfront, then executing tools and synthesizing results.
 *
 * This approach is more token-efficient than ReAct for complex multi-step tasks.
 *
 * @example
 * ```typescript
 * import { ReWOO } from 'llm-function-calling-patterns/rewoo';
 *
 * const rewoo = new ReWOO(aiConfig, tools);
 * const result = await rewoo.execute('Research and summarize...');
 *
 * rewoo.on('plan', (state) => console.log(state.plan_string));
 * ```
 *
 * @see https://arxiv.org/abs/2305.18323 - Original ReWOO paper
 */

// Main orchestrator
export { ReWOO } from './rewoo.js';

// Components
export { PlannerAgent } from './planner.js';
export { SolverAgent } from './solver.js';
export { Worker } from './worker.js';

// Event system
export { ReWooEventBus } from './events.js';

// Types
export type * from './types.js';
