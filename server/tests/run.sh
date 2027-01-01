#!/bin/bash
# starts a small database, tests the server, removes the database
B=$(ls -d /usr/lib/postgresql/*/bin | tail -1); D=$(mktemp -d /tmp/lbpg.XXXX); H="$(cd "$(dirname "$0")" && pwd)"; U=""; [ "$(id -u)" = 0 ] && { chown postgres "$D"; U="runuser -u postgres --"; }
$U $B/initdb -D $D/d -A trust -U postgres >/dev/null && $U $B/pg_ctl -D $D/d -o "-p 54999 -k $D -c listen_addresses=127.0.0.1" -l $D/log -w start >/dev/null
LBDB=postgresql://postgres@127.0.0.1:54999/postgres node "$H/server_test.mjs"; R=$?; $U $B/pg_ctl -D $D/d -m immediate stop >/dev/null; rm -rf $D; exit $R
