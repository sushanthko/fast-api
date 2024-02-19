FROM node:lts-alpine

WORKDIR /app

ENV PATH /app/node_modules/.bin:$PATH

RUN npm create vue@latest

COPY package.json .
COPY package-lock.json .
RUN npm install

CMD ["npm", "run", "dev", "--", "--host", "--port", "8080"]