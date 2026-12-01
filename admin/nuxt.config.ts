export default defineNuxtConfig({
  compatibilityDate: '2024-11-01',
  devtools: { enabled: false },
  ssr: true,

  modules: ['@nuxtjs/tailwindcss', 'nuxt-auth-utils'],

  // No route rules are used; disabling the app manifest avoids the
  // transient "#app-manifest" pre-transform error on dev cold starts.
  experimental: {
    appManifest: false,
  },

  runtimeConfig: {
    // Roles are read from Mastodon at login only, so keep sessions short:
    // a demoted account loses portal access within this window.
    session: {
      maxAge: 60 * 60 * 12,
    },
    mastodonClientId: process.env.MASTODON_CLIENT_ID,
    mastodonClientSecret: process.env.MASTODON_CLIENT_SECRET,
    mastodonAuthScope: process.env.MASTODON_AUTH_SCOPE || 'read:accounts',
    mastodonAdminToken: process.env.MASTODON_ADMIN_TOKEN,
    mastodonBaseUrl: process.env.MASTODON_BASE_URL || 'https://humanitarian.observer',
    sqlitePath: process.env.SQLITE_PATH || './data/governance.db',
    botDbHost: process.env.BOT_DB_HOST || 'storage_postgres',
    botDbPort: process.env.BOT_DB_PORT || '5432',
    botDbName: process.env.BOT_DB_NAME || 'humanitarian_observer',
    botDbUser: process.env.BOT_DB_USER || 'observer_app',
    botDbPassword: process.env.BOT_DB_PASSWORD,
    resendApiKey: process.env.RESEND_API_KEY,
    adminNotifyEmail: process.env.ADMIN_NOTIFY_EMAIL,
    emailFrom: process.env.EMAIL_FROM || 'moderation@humanitarian.observer',
    public: {
      siteUrl: process.env.NUXT_PUBLIC_SITE_URL || 'http://localhost:3000',
      mastodonBaseUrl: process.env.MASTODON_BASE_URL || 'https://humanitarian.observer',
    },
  },

  nitro: {
    externals: {
      inline: ['@libsql/client'],
    },
  },
})
