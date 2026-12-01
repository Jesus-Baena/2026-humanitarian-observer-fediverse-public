declare module '#auth-utils' {
  interface User {
    id: string
    username: string
    displayName: string
    role: 'moderator' | 'admin'
  }
}

export {}
