#/bin/bash

set -x \
  && apt update && \
  apt install --no-install-recommends --no-install-suggests -y nginx \
  && rm -rf /var/lib/apt/lists/* 
