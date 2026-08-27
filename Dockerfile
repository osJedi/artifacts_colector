FROM python:3.12-slim

WORKDIR /app

# Install dependencies first so they're cached separately from the (more volatile) source.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY server/ ./server/
COPY content/ ./content/

# Least privilege: don't run the server as root.
RUN useradd --create-home --shell /bin/false mcp
USER mcp

# MCP talks over stdio; the host runs this image with `docker run -i`.
ENTRYPOINT ["python", "-m", "server.app"]
