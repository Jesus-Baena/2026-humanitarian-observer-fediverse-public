import { runMigrations } from '../db/migrations'

export default defineNitroPlugin(async () => {
  await runMigrations()
})
