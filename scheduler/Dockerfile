FROM alpine:latest

RUN apk add --no-cache bash postgresql-client

COPY backup/crontab /etc/crontabs/root
COPY backup/backup.sh /usr/local/bin/backup.sh
RUN chmod +x /usr/local/bin/backup.sh

CMD ["crond", "-f", "-d", "8"]
