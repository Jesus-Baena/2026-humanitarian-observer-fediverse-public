import { mkdirSync } from 'node:fs'
import { dirname } from 'node:path'
import { createClient } from '@libsql/client'
import { useRuntimeConfig } from '#imports'

let _client: ReturnType<typeof createClient> | null = null

export function getDb() {
  if (!_client) {
    const config = useRuntimeConfig()
    // Ensure the parent directory exists before libsql opens the file
    mkdirSync(dirname(config.sqlitePath), { recursive: true })
    _client = createClient({
      url: `file:${config.sqlitePath}`,
    })
  }
  return _client
}
