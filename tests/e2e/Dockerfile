# Serve release assets with production routing and headers.
# Request quotas are accounted for in dry-run only in this isolated functional fixture.
FROM nginxinc/nginx-unprivileged:alpine
COPY --chown=101:101 packages/web/dist /usr/share/nginx/html
COPY --chown=101:101 packages/web/nginx.conf /etc/nginx/conf.d/default.conf
COPY --chown=101:101 packages/web/security-headers.conf /etc/nginx/security-headers.conf
COPY --chown=101:101 tests/e2e/rate-limits.conf /etc/nginx/conf.d/10-e2e-rate-limits.conf
