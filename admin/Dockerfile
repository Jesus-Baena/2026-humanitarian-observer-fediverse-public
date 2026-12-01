FROM node:20-alpine AS builder
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:20-alpine AS runner
WORKDIR /app
RUN mkdir -p /app/data
COPY --from=builder /app/.output ./.output
# Nitro only traces the glibc libsql binding into the server bundle, so on the
# Alpine/musl runtime the app crashes with "Cannot find module
# '@libsql/linux-x64-musl'". Copy the musl native binding in explicitly.
COPY --from=builder /app/node_modules/@libsql/linux-x64-musl ./.output/server/node_modules/@libsql/linux-x64-musl
EXPOSE 3000
ENV NODE_ENV=production
CMD ["node", ".output/server/index.mjs"]
