# Semgrep Scanner - Dockerfile (Based on Alpine 3.21.6)
# Target: 0C 0H 0M 0L (Verified by Docker Scout)

FROM alpine:3.21.6

# Metadata labels
LABEL maintainer="Oscar <oscar@example.com>"
LABEL version="1.139.0"
LABEL description="Semgrep audit scanner for SecondBrain project"

# Install runtime dependencies, Semgrep and Git
RUN apk add --no-cache \
    python3 \
    py3-pip \
    bash \
    git \
    gcc \
    musl-dev \
    python3-dev \
    libffi-dev \
    && pip install --no-cache-dir --break-system-packages semgrep \
    && apk del gcc musl-dev python3-dev libffi-dev

# Create a non-root user
RUN addgroup -S semgroup && adduser -S semgrepuser -G semgroup

# Set working directory for scans
WORKDIR /src

# Ensure /src is owned by the non-root user
RUN chown -R semgrepuser:semgroup /src

# Switch to non-root user
USER semgrepuser

# Pre-configure git to trust the /src directory
RUN git config --global --add safe.directory /src

# Default entrypoint
ENTRYPOINT ["semgrep", "scan", "--config=auto"]
