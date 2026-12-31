FROM node:24-alpine AS build
WORKDIR /src/client
COPY client/package*.json ./
RUN npm ci
COPY client/ ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home documind
COPY server ./server
COPY run.py ./
COPY --from=build /src/client/dist ./client/dist
USER documind
ENV DOCUMIND_MODE=readonly HOST=0.0.0.0 PORT=8080 DOCUMIND_DB=/tmp/documind-demo.db
EXPOSE 8080
CMD ["python","run.py"]
