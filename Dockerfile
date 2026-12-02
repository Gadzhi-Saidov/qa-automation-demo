# Official Playwright image: Python + Chromium/Firefox/WebKit with all system deps.
# The tag must match the playwright version in requirements.txt.
FROM mcr.microsoft.com/playwright/python:v1.65.3-noble

WORKDIR /tests

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Run everything in parallel by default; pass other pytest args to override, e.g.:
#   docker run --rm qa-demo -m api
ENTRYPOINT ["pytest", "-n", "auto"]
