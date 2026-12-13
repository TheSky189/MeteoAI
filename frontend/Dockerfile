FROM node:22-bookworm-slim
WORKDIR /app
COPY package.json ./
RUN npm install
COPY . .
ENV BACKEND_URL=http://backend:8000
RUN npm run build
USER node
EXPOSE 3000
CMD ["npm","start"]
