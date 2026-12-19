# Start from the same Python 3.12 dev container image as before
FROM mcr.microsoft.com/devcontainers/python:1-3.12-bookworm

# The image ships a Yarn apt repo whose signing key is broken, which makes every
# "apt-get update" fail. We don't use Yarn, so remove that repo.
RUN rm -f /etc/apt/sources.list.d/yarn*.list

# Install kind straight from its release download link.
# (The community "kind" feature calls the GitHub API, which hits rate limits in Codespaces.)
RUN curl -fsSLo /usr/local/bin/kind https://github.com/kubernetes-sigs/kind/releases/latest/download/kind-linux-amd64 \
 && chmod +x /usr/local/bin/kind