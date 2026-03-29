FROM restic/restic:0.18.1 AS restic-bin

FROM alpine:3.23

COPY --from=restic-bin /usr/bin/restic /usr/bin/restic

RUN apk add --no-cache inotify-tools

RUN addgroup -S resticgroup && adduser -S resticuser -G resticgroup

COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

USER resticuser

ENTRYPOINT ["/entrypoint.sh"]
