import { defineConfig } from 'vite';
import { resolve } from 'path';

export default defineConfig({
  build: {
    target: 'node24',
    lib: {
      entry: {
        index: resolve(__dirname, 'src/index.ts'),
        'react/index': resolve(__dirname, 'src/react/index.ts'),
        'rewoo/index': resolve(__dirname, 'src/rewoo/index.ts'),
        'config/index': resolve(__dirname, 'src/config/index.ts'),
      },
      formats: ['es'],
      fileName: (format, entryName) => `${entryName}.js`,
    },
    rollupOptions: {
      external: [
        'openai',
        'pg',
        'express',
        'cors',
        'dotenv',
        'mathjs',
        'handlebars',
        'js-yaml',
        'uuid',
        'zod',
        'zod-to-json-schema',
        'gpt-tokenizer',
        'rxjs',
        'ansis',
        'pino',
        /^node:.*/,
      ],
      output: {
        preserveModules: true,
        preserveModulesRoot: 'src',
      },
    },
    sourcemap: true,
    minify: false,
    outDir: 'dist',
    emptyOutDir: true,
  },
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src'),
      '@/core': resolve(__dirname, 'src/core'),
      '@/react': resolve(__dirname, 'src/react'),
      '@/rewoo': resolve(__dirname, 'src/rewoo'),
      '@/config': resolve(__dirname, 'src/config'),
    },
  },
});
