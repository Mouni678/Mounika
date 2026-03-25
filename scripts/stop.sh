#!/bin/bash
set -e

docker stop kanban-studio && docker rm kanban-studio
echo "Kanban Studio stopped."
