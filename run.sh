#!/bin/bash

# Create '.env' file
touch .env

# Add environment variables
echo FILES_VOLUME='./backend' > .env
echo DEBUG=0 >> .env
