FROM node:22-alpine
WORKDIR /app
COPY package.json server.js db.js ./
COPY public ./public
RUN mkdir /data && chown node:node /data
ENV DB_PATH=/data/frontdesk.db
USER node
EXPOSE 3000
CMD ["node", "server.js"]
