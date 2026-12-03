import { defineConfig, globalIgnores } from 'eslint/config'
import nextVitals from 'eslint-config-next/core-web-vitals'
import nextTs from 'eslint-config-next/typescript'

export default defineConfig([
  ...nextVitals,
  ...nextTs,
  {
    rules: {
      'no-nested-ternary': 'error',
      'no-unneeded-ternary': 'error',
      'no-restricted-syntax': [
        'error',
        {
          selector:
            'JSXExpressionContainer CallExpression[callee.property.name=/^(map|flatMap)$/] > ArrowFunctionExpression > BlockStatement',
          message:
            'Derive view models above the return; keep JSX map callbacks expression-bodied.',
        },
        {
          selector:
            "JSXAttribute[name.name='style'] > JSXExpressionContainer > ConditionalExpression",
          message: 'Hoist conditional style objects to named locals.',
        },
        {
          selector:
            'JSXAttribute[name.name=/^on[A-Z]/] > JSXExpressionContainer > ArrowFunctionExpression > BlockStatement[body.length>1]',
          message: 'Hoist multi-statement event handlers to named handlers.',
        },
      ],
    },
  },
  globalIgnores([
    '.next/**',
    'out/**',
    'coverage/**',
    'next-env.d.ts',
    'lib/api/generated/**',
    'lib/api/model/**',
  ]),
])
