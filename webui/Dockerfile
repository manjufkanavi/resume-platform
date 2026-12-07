# Build stage — install deps inside builder so native SWC binary is built for linux.
FROM node:20-alpine AS builder

WORKDIR /app
COPY package*.json ./

# Use a cache mount so `npm ci` can reuse previously-downloaded tarballs across builds.
# This avoids the slow/hung download inside buildkit's sandboxed network while still
# installing native modules (SWC) for linux. The cache persists between builds.
RUN --mount=type=cache,id=npm-cache,target=/root/.npm \
    npm ci --no-audit --no-fund

# Build the app (non-standalone so .next/static/chunks is emitted correctly).
ENV NODE_ENV=production
RUN npm run build

# Production stage — normal Next.js build (serves .next/static/chunks correctly).
FROM node:20-alpine AS runner

WORKDIR /app
ENV NODE_ENV=production
ENV PORT=3070

# Copy full build output (includes .next/static/chunks) + public assets
COPY --from=builder /app/.next ./
COPY --from=builder /app/public ./public

# Keep only runtime deps in package.json; preserve the start script for next start
RUN node -e "const pkg=require('./package.json'); delete pkg.devDependencies; require('fs').writeFileSync('package.json', JSON.stringify(pkg,null,2))"

EXPOSE 3070

CMD ["npx", "next", "start", "-p", "3070"]
