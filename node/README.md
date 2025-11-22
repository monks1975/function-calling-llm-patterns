# LLM Function Calling Patterns - Node.js

Production-ready TypeScript implementation of LLM function calling patterns (ReAct, ReWOO).

## Requirements

- Node.js 22.0.0+
- npm 10+

## Quick Start

```bash
# Install dependencies
npm install

# Run ReAct CLI
npm run react-cli

# Run ReWOO CLI
npm run rewoo-cli

# Build
npm run build

# Run tests
npm test
```

## Configuration

The library uses environment variables for configuration. Copy `.env.example` from the root directory:

```bash
cp ../.env.example .env
```

See the root README for the full list of environment variables.

## Usage

### ReAct Pattern

```typescript
import { ReActAgent, loadReActConfig } from 'llm-function-calling-patterns';

const config = loadReActConfig();
const agent = new ReActAgent(config.ai, config.tools, config.maxIterations);

const answer = await agent.answer("What is 15% of 250?");
console.log(answer);
```

### ReWOO Pattern

```typescript
import { ReWOO, loadReWooConfig } from 'llm-function-calling-patterns';
import { CalculatorTool, LLMTool } from 'llm-function-calling-patterns/rewoo';

const config = loadReWooConfig();
const rewoo = new ReWOO(config.plannerAi, [new CalculatorTool(), new LLMTool()]);

const state = await rewoo.process("Calculate compound interest on $1000 at 5% for 3 years");
console.log(state.result);
```

## NPM Scripts

| Script | Description |
|--------|-------------|
| `npm run dev` | Start development server |
| `npm run build` | Build for production |
| `npm run react-cli` | Run ReAct CLI |
| `npm run rewoo-cli` | Run ReWOO CLI |
| `npm test` | Run tests |
| `npm run test:watch` | Run tests in watch mode |
| `npm run test:coverage` | Run tests with coverage |
| `npm run typecheck` | TypeScript type checking |
| `npm run lint` | Run ESLint |

## Project Structure

```
node/
├── package.json
├── tsconfig.json
├── vite.config.ts
├── vitest.config.ts
└── src/
    ├── index.ts          # Main exports
    ├── config/           # Configuration system
    ├── core/             # Core AI functionality
    ├── react/            # ReAct pattern
    └── rewoo/            # ReWOO pattern
```

## License

MIT
