# Stage 1: build frontend
FROM node:20-slim AS frontend-build
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ ./
# The image serves the API and the app from one origin, so ignore any
# environment file that points the app at another backend.
RUN rm -f .env.production .env.local && npm run build

# Stage 2: backend runtime
FROM python:3.12-slim
WORKDIR /app
COPY backend/requirements.txt ./backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt
COPY backend/ ./backend/
COPY --from=frontend-build /app/frontend/dist ./frontend/dist
ENV PORT=8000
EXPOSE 8000
CMD cd backend && python -m uvicorn app.main:app --host 0.0.0.0 --port ${PORT}
