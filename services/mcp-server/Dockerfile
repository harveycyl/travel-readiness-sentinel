FROM node:18-alpine

WORKDIR /app

# Copy package files
COPY package*.json ./
COPY tsconfig.json ./

# Install dependencies
RUN npm install

# Copy source code
COPY src/ ./src/

# Build TypeScript
RUN npm run build

# Expose MCP server port (stdio mode uses stdin/stdout, but we expose for health checks)
EXPOSE 3000

CMD ["node", "dist/index.js"]
