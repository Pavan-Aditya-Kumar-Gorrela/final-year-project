FROM node:18-alpine AS build

WORKDIR /app
COPY package.json package-lock.json* ./
# Install deps (use legacy peers due to React 18 / Recharts versions occasionally warning)
RUN npm install --legacy-peer-deps

COPY . .
RUN npm run build

# Use Nginx to serve the static frontend
FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
# Note: Custom nginx.conf will be injected via docker-compose volume
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
