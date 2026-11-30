#!/bin/sh
set -eu
if [ "${RENEWED_LINEAGE:-}" = /etc/letsencrypt/live/kdg.machon.io ]; then
    systemctl start agriplatform-kdg-tls.service
fi
