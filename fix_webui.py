import os

d = "/home/mkanavi/docker/iacgenie/resume-platform/webui"

# 1) next.config.js - remove standalone output
p = os.path.join(d, "next.config.js")
s = open(p).read()
needle = 'output: "standalone",'
assert needle in s, "next.config missing standalone line"
s = s.replace(needle + "\n", "")
open(p, "w").write(s)
print("next.config.js patched")

# 2) Dockerfile - runner stage becomes non-standalone
p = os.path.join(d, "Dockerfile")
s = open(p).read()

old_runner = (
    "# Production stage - use standalone output for minimal image size\n"
    "FROM node:20-alpine AS runner\n"
    "\n"
    "WORKDIR /app\n"
    "ENV NODE_ENV=production\n"
    "ENV PORT=3070\n"
    "\n"
    "# Copy standalone output from builder\n"
    "COPY --from=builder /app/.next/standalone ./\n"
    "COPY --from=builder /app/.next/static ./.next/static\n"
    "COPY --from=builder /app/public ./public\n"
    "\n"
    "# Update package.json for standalone mode\n"
    'RUN node -e "const pkg=require(\'./package.json\'); delete pkg.devDependencies; pkg.scripts={}; require(\'fs\').writeFileSync(\'package.json\', JSON.stringify(pkg,null,2))"\n'
    "\n"
    "EXPOSE 3070\n"
    "\n"
    'CMD ["node", "server.js"]'
)

new_runner = (
    "# Production stage - normal Next.js build (serves .next/static/chunks correctly)\n"
    "FROM node:20-alpine AS runner\n"
    "\n"
    "WORKDIR /app\n"
    "ENV NODE_ENV=production\n"
    "ENV PORT=3070\n"
    "\n"
    "# Copy full build output (includes .next/static/chunks) + public assets\n"
    "COPY --from=builder /app/.next ./\n"
    "COPY --from=builder /app/public ./public\n"
    "\n"
    "# Keep only runtime deps; preserve the start script for next start\n"
    'RUN node -e "const pkg=require(\'./package.json\'); delete pkg.devDependencies; require(\'fs\').writeFileSync(\'package.json\', JSON.stringify(pkg,null,2))"\n'
    "\n"
    "EXPOSE 3070\n"
    "\n"
    'CMD ["npx", "next", "start", "-p", "3070"]'
)

assert old_runner in s, "Dockerfile runner stage not found verbatim"
s = s.replace(old_runner, new_runner)
open(p, "w").write(s)
print("Dockerfile patched")
