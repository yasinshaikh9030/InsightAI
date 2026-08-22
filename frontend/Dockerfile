# ==============================================================================
# InsightAI Frontend Dockerfile (Multi-Stage Build with Layer Caching & Nginx)
# ==============================================================================

# ------------------------------------------------------------------------------
# Stage 1: Build & Bundle React Application
# ------------------------------------------------------------------------------
FROM node:20-alpine AS builder

WORKDIR /app

# Build-time argument for backend API URL (e.g. Render backend URL)
ARG VITE_API_URL
ENV VITE_API_URL=${VITE_API_URL}

# Layer Caching: Copy package descriptors first to cache npm dependencies
COPY package.json package-lock.json* ./

# Clean install dependencies using npm ci (or npm install if lockfile is absent)
RUN if [ -f package-lock.json ]; then npm ci --prefer-offline; else npm install; fi

# Copy source code and configuration files
COPY . .

# Compile and bundle static assets to /app/dist
RUN npm run build

# ------------------------------------------------------------------------------
# Stage 2: Production Nginx Static Web Server
# ------------------------------------------------------------------------------
FROM nginx:alpine-slim AS production

# Remove default nginx website
RUN rm -rf /usr/share/nginx/html/*

# Copy custom Nginx configuration with SPA routing support
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Copy bundled production assets from builder stage
COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD wget --no-verbose --tries=1 --spider http://localhost/healthz || exit 1

CMD ["nginx", "-g", "daemon off;"]
