import { fileURLToPath } from 'node:url'
import path from 'node:path'
import { defineConfig } from 'orval'

const webDirectory = path.dirname(fileURLToPath(import.meta.url))
const outputRoot = process.env.API_OUTPUT_ROOT ?? webDirectory

export default defineConfig({
  api: {
    input: path.resolve(webDirectory, '../backend/openapi.json'),
    output: {
      target: path.join(outputRoot, 'lib/api/generated'),
      schemas: path.join(outputRoot, 'lib/api/model'),
      client: 'swr',
      httpClient: 'fetch',
      mode: 'tags-split',
      clean: true,
      override: {
        mutator: {
          path: path.join(outputRoot, 'lib/api/client.ts'),
          name: 'customFetch',
        },
      },
    },
  },
})
