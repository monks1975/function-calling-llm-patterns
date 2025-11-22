# LLM Function Calling Patterns

Production-ready implementations of advanced LLM function calling patterns in TypeScript. This library provides battle-tested implementations of **ReAct** (Reasoning and Acting) and **ReWOO** (Reasoning Without Observation) patterns for building sophisticated AI agents.

## Features

- **Multiple LLM Providers**: OpenAI, Anthropic, Groq, Together AI, DeepSeek, Cerebras, Ollama
- **Type-Safe Configuration**: Zod-validated configuration with full TypeScript support
- **Modern Stack**: Node.js 22+, TypeScript 5, Vite, ESM modules
- **Comprehensive Testing**: Vitest with coverage reporting
- **Production Ready**: Error handling, retries, content moderation, logging

## Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/llm-function-calling-patterns.git
cd llm-function-calling-patterns

# Install dependencies
npm install

# Copy and configure environment
cp .env.example .env
# Edit .env with your API keys
```

### Basic Usage

```typescript
import { ReActAgent, loadAiConfig } from 'llm-function-calling-patterns';

// Load configuration (automatically reads from environment)
const aiConfig = await loadAiConfig({
  provider: 'openai',
  model: 'gpt-4o',
});

// Create agent with tools
const agent = new ReActAgent(aiConfig, {
  tools: [calculatorTool, searchTool],
});

// Get an answer
const response = await agent.answer('What is 15% of 847?');
console.log(response);
```

## Architecture

### ReAct Pattern

The ReAct (Reasoning and Acting) pattern interleaves reasoning traces with actions:

```
User Question → Thought → Action → Observation → Thought → ... → Final Answer
```

**Key Components:**
- `ReActAgent`: Main orchestrator managing the reasoning loop
- `ReActStream`: Real-time streaming interface
- `ReActToolExecutor`: Tool discovery and execution
- `ReActMessageHandler`: Response parsing and validation

**Example:**
```typescript
import { ReActAgent, ReActStream } from 'llm-function-calling-patterns';

const agent = new ReActAgent(config, tools);
const stream = new ReActStream(agent);

// Stream responses with typing effect
for await (const chunk of stream.stream('Analyze this data...')) {
  process.stdout.write(chunk);
}
```

### ReWOO Pattern

The ReWOO (Reasoning Without Observation) pattern separates planning from execution:

```
Task → Plan (all steps) → Execute Steps → Synthesize Solution
```

**Key Components:**
- `ReWOO`: Main orchestrator
- `PlannerAgent`: Creates execution plans with evidence variables
- `Worker`: Executes plan steps using tools
- `SolverAgent`: Synthesizes final solution from evidence

**Example:**
```typescript
import { ReWOO } from 'llm-function-calling-patterns';

const rewoo = new ReWOO(config, tools);

// Subscribe to events
rewoo.on('plan', (state) => {
  console.log('Plan:', state.plan_string);
});

rewoo.on('step_complete', (step, result) => {
  console.log(`Step ${step.id}: ${result}`);
});

// Execute
const result = await rewoo.execute('Research and compare...');
```

## Configuration

### Environment Variables

```bash
# Provider selection
LLM_PROVIDER=openai          # openai, anthropic, groq, together, deepseek, cerebras, ollama
LLM_MODEL=gpt-4o             # Model identifier
LLM_BASE_URL=                # Custom API endpoint (optional)

# API Keys
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GROQ_API_KEY=gsk_...

# Model parameters
MAX_TOKENS=4096
TEMPERATURE=0.7
LLM_TIMEOUT_MS=30000
LLM_MAX_RETRIES=3
```

### Programmatic Configuration

```typescript
import { loadConfig, createConfigBuilder } from 'llm-function-calling-patterns/config';

// Load with overrides
const config = await loadConfig({
  defaultAi: {
    provider: 'anthropic',
    model: 'claude-3-5-sonnet-20241022',
    temperature: 0.5,
  },
});

// Or use the fluent builder
const config = await createConfigBuilder()
  .provider('openai')
  .model('gpt-4o')
  .temperature(0.7)
  .maxTokens(4096)
  .build();
```

### Configuration File

Create `llm-patterns.config.ts` in your project root:

```typescript
import type { AppConfigInput } from 'llm-function-calling-patterns/config';

export default {
  env: 'development',
  debug: true,
  defaultAi: {
    provider: 'openai',
    model: 'gpt-4o',
    temperature: 0.7,
  },
  react: {
    maxIterations: 10,
    streaming: true,
  },
  rewoo: {
    maxSteps: 15,
  },
} satisfies AppConfigInput;
```

## Supported Providers

| Provider | Models | Function Calling | Vision |
|----------|--------|------------------|--------|
| OpenAI | GPT-4o, GPT-4 Turbo, GPT-3.5 | Yes | Yes |
| Anthropic | Claude 3.5 Sonnet, Claude 3 Opus/Haiku | Yes | Yes |
| Groq | Llama 3.3 70B, Mixtral 8x7B | Yes | No |
| Together AI | Llama 3.1, Qwen 2.5 | Yes | No |
| DeepSeek | DeepSeek Chat/Coder | Yes | No |
| Cerebras | Llama 3.1 70B/8B | Yes | No |
| Ollama | Any local model | Yes | Varies |

## CLI Tools

### ReAct CLI

```bash
npm run react-cli
```

Interactive CLI for the ReAct pattern with real-time streaming output.

### ReWOO CLI

```bash
npm run rewoo-cli
```

Interactive CLI for the ReWOO pattern showing planning and execution phases.

## Development

### Prerequisites

- Node.js 22.0.0 or higher
- npm 10+ or compatible package manager

### Commands

```bash
# Development
npm run dev           # Start Vite dev server
npm run typecheck     # Run TypeScript type checking

# Testing
npm test              # Run tests once
npm run test:watch    # Watch mode
npm run test:ui       # Visual test interface
npm run test:coverage # Generate coverage report

# Building
npm run build         # Build for production
npm run clean         # Clean build artifacts
```

### Project Structure

```
src/
├── config/           # Configuration system
│   ├── providers.ts  # Provider definitions
│   ├── schema.ts     # Zod validation schemas
│   └── loader.ts     # Config loading logic
├── core/             # Shared core functionality
│   ├── ai/           # AI client wrapper
│   ├── db/           # Database integration
│   ├── services/     # Business logic services
│   └── types/        # Type definitions
├── react/            # ReAct pattern implementation
│   ├── react.agent.ts
│   ├── react.stream.ts
│   ├── tool.executor.ts
│   └── tools/        # Built-in tools
├── rewoo/            # ReWOO pattern implementation
│   ├── rewoo.ts
│   ├── planner.ts
│   ├── solver.ts
│   ├── worker.ts
│   └── tools/        # Built-in tools
├── test/             # Test utilities
└── index.ts          # Main entry point
```

## API Reference

### Configuration

#### `loadConfig(overrides?)`
Load application configuration with optional overrides.

#### `loadAiConfig(overrides?)`
Load AI-specific configuration with provider defaults applied.

#### `loadReActConfig(overrides?)`
Load ReAct pattern configuration.

#### `loadReWooConfig(overrides?)`
Load ReWOO pattern configuration.

#### `createConfigBuilder()`
Create a fluent configuration builder.

### ReAct Pattern

#### `ReActAgent`
Main agent class for the ReAct pattern.

```typescript
const agent = new ReActAgent(aiConfig, toolsConfig);
const response = await agent.answer(userInput);
```

#### `ReActStream`
Streaming interface for real-time output.

```typescript
const stream = new ReActStream(agent);
for await (const chunk of stream.stream(input)) {
  process.stdout.write(chunk);
}
```

### ReWOO Pattern

#### `ReWOO`
Main orchestrator for the ReWOO pattern.

```typescript
const rewoo = new ReWOO(aiConfig, tools);
rewoo.on('plan', handler);
rewoo.on('solve', handler);
const result = await rewoo.execute(task);
```

## Testing

This project uses Vitest for testing with the following conventions:

- Test files: `*.test.ts` or `*.spec.ts`
- Location: Same directory as source files
- Coverage threshold: 60% for lines, functions, branches, statements

```bash
# Run all tests
npm test

# Run with coverage
npm run test:coverage

# Run specific test file
npx vitest run src/config/providers.test.ts
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests (`npm test`)
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## License

MIT License - see [LICENSE](LICENSE) for details.

## References

- [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629)
- [ReWOO: Decoupling Reasoning from Observations for Efficient Augmented Language Models](https://arxiv.org/abs/2305.18323)
