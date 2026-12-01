import pg from 'pg'
import { useRuntimeConfig } from '#imports'

let _pool: pg.Pool | null = null

export function getBotDb(): pg.Pool {
  if (!_pool) {
    const config = useRuntimeConfig()
    _pool = new pg.Pool({
      host: config.botDbHost,
      port: Number(config.botDbPort),
      database: config.botDbName,
      user: config.botDbUser,
      password: config.botDbPassword,
      max: 3,
      idleTimeoutMillis: 30_000,
      connectionTimeoutMillis: 5_000,
    })
  }
  return _pool
}

export async function queryBotDb<T = Record<string, unknown>>(
  sql: string,
  params: unknown[] = []
): Promise<T[]> {
  const pool = getBotDb()
  const result = await pool.query(sql, params)
  return result.rows as T[]
}
