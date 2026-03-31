# SecondBrain - Dockerfile (Based on Semgrep v1.139.0 / Alpine 3.21.6)
# Target: 0C 0H 0M 0L (Verified by Docker Scout)

FROM semgrep/semgrep:1.139.0

# Switch to root to install dependencies
# nosemgrep: dockerfile.security.last-user-is-root.last-user-is-root
USER root

# Install essential system packages on Alpine 3.21
RUN apk add --no-cache \
    bash \
    curl \
    jq \
    sqlite \
    python3 \
    py3-pip \
    icu-libs \
    krb5-libs \
    libgcc \
    libintl \
    libssl3 \
    libstdc++ \
    zlib

# Install PowerShell for Alpine 3.21
RUN wget -q https://github.com/PowerShell/PowerShell/releases/download/v7.4.1/powershell-7.4.1-linux-alpine-x64.tar.gz \
    && mkdir -p /opt/microsoft/powershell/7 \
    && tar zxf powershell-7.4.1-linux-alpine-x64.tar.gz -C /opt/microsoft/powershell/7 \
    && chmod +x /opt/microsoft/powershell/7/pwsh \
    && ln -s /opt/microsoft/powershell/7/pwsh /usr/bin/pwsh \
    && rm powershell-7.4.1-linux-alpine-x64.tar.gz

# Create a non-root user
RUN addgroup -S appgroup && adduser -S appuser -G appgroup

# Set working directory
WORKDIR /app

# Copy project files and set ownership
COPY --chown=appuser:appgroup . .

# Ensure scripts are executable and dbs directory is writable by appuser
RUN chmod +x scripts/*.ps1 2>/dev/null || true \
    && chmod +x scripts/*.py 2>/dev/null || true \
    && mkdir -p dbs \
    && chown -R appuser:appgroup /app

# Switch to non-root user
USER appuser

# Expose ports for UI, Datasette, and HTTP Server
EXPOSE 5000 8001 8000

# Default command: Start the brain status and keep container alive
CMD ["python3", "scripts/brain-status.py"]
