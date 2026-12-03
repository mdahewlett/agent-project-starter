import { spawnSync } from 'node:child_process'
import { createRequire } from 'node:module'
import {
  mkdtemp,
  mkdir,
  readFile,
  readdir,
  rm,
  copyFile,
} from 'node:fs/promises'
import { tmpdir } from 'node:os'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const webDirectory = fileURLToPath(new URL('..', import.meta.url))
const require = createRequire(import.meta.url)
const packagePath = require.resolve('orval/package.json')
const packageData = JSON.parse(await readFile(packagePath, 'utf8'))
const executable = path.resolve(
  path.dirname(packagePath),
  packageData.bin.orval
)
const temporaryRoot = await mkdtemp(path.join(tmpdir(), 'starter-api-'))

try {
  await mkdir(path.join(temporaryRoot, 'lib/api'), { recursive: true })
  await copyFile(
    path.join(webDirectory, 'lib/api/client.ts'),
    path.join(temporaryRoot, 'lib/api/client.ts')
  )
  const result = spawnSync(
    process.execPath,
    [executable, '--config', 'orval.config.ts'],
    {
      cwd: webDirectory,
      env: { ...process.env, API_OUTPUT_ROOT: temporaryRoot },
      stdio: 'inherit',
    }
  )
  if (result.error) throw result.error
  if (result.status !== 0) throw new Error('API generation failed')

  const differences = []
  for (const directory of ['lib/api/generated', 'lib/api/model']) {
    const expectedRoot = path.join(temporaryRoot, directory)
    const actualRoot = path.join(webDirectory, directory)
    const expectedFiles = await filesWithin(expectedRoot)
    const actualFiles = await filesWithin(actualRoot)
    for (const file of new Set([...expectedFiles, ...actualFiles])) {
      if (!expectedFiles.includes(file) || !actualFiles.includes(file)) {
        differences.push(path.join(directory, file))
        continue
      }
      const expected = await readFile(path.join(expectedRoot, file))
      const actual = await readFile(path.join(actualRoot, file))
      if (!expected.equals(actual)) differences.push(path.join(directory, file))
    }
  }
  if (differences.length) {
    console.error(
      `Generated API is stale. Run make sdk.\n${differences.join('\n')}`
    )
    process.exitCode = 1
  } else {
    console.log('Generated API matches backend/openapi.json.')
  }
} finally {
  await rm(temporaryRoot, { recursive: true, force: true })
}

async function filesWithin(directory) {
  try {
    const entries = await readdir(directory, {
      withFileTypes: true,
      recursive: true,
    })
    return entries
      .filter((entry) => entry.isFile())
      .map((entry) =>
        path.relative(directory, path.join(entry.parentPath, entry.name))
      )
      .sort()
  } catch (error) {
    if (error.code === 'ENOENT') return []
    throw error
  }
}
