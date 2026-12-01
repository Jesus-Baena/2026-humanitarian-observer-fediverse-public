<script setup lang="ts">
const { user, clear } = useUserSession()
const route = useRoute()

async function logout() {
  await clear()
  await navigateTo('/')
}

const isAdmin = computed(() => (user.value as { role?: string } | null)?.role === 'admin')

const allLinks = [
  { label: 'Dashboard', href: '/portal', icon: 'M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6' },
  { label: 'Meetings', href: '/meetings', icon: 'M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z' },
  { label: 'Applications', adminOnly: true, href: '/governance/applications', icon: 'M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z' },
  { label: 'Approvals', adminOnly: true, href: '/governance/approvals', icon: 'M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z' },
  { label: 'Resources', href: '/resources', icon: 'M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253' },
  { label: 'Rules', href: '/governance/rules', icon: 'M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2' },
]

const navLinks = computed(() => allLinks.filter(l => !('adminOnly' in l) || isAdmin.value))

function isActive(href: string) {
  return route.path === href || route.path.startsWith(href + '/')
}
</script>

<template>
  <aside class="w-56 bg-white border-r border-gray-200 flex flex-col py-6 px-4 shrink-0">
    <div class="mb-8">
      <span class="text-sm font-semibold text-gray-900 leading-tight">humanitarian.observer</span>
      <p class="text-xs text-gray-400 mt-0.5">Moderation Portal</p>
    </div>

    <nav class="flex-1 space-y-1">
      <NuxtLink
        v-for="link in navLinks"
        :key="link.href"
        :to="link.href"
        class="flex items-center gap-3 px-3 py-2 rounded-md text-sm font-medium transition-colors"
        :class="isActive(link.href)
          ? 'bg-blue-50 text-blue-700'
          : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'"
      >
        <svg class="h-4 w-4 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
          <path stroke-linecap="round" stroke-linejoin="round" :d="link.icon" />
        </svg>
        {{ link.label }}
      </NuxtLink>
    </nav>

    <div class="mt-auto border-t border-gray-100 pt-4">
      <div v-if="user" class="text-xs text-gray-500 mb-2 truncate">@{{ (user as { username?: string }).username }}</div>
      <button
        class="w-full text-left text-xs text-red-600 hover:text-red-800 font-medium"
        @click="logout"
      >
        Sign out
      </button>
    </div>
  </aside>
</template>
