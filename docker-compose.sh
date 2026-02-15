#!/bin/bash

# Convenience wrapper for docker-compose commands
# Usage: ./docker-compose.sh [docker-compose args]

cd "$(dirname "$0")/infrastructure/docker"
docker-compose "$@"
