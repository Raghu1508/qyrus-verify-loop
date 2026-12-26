#!/bin/sh
# Build the fork for GitHub Pages and force-push it to the gh-pages branch of Raghu1508/swag-shop-qyrus.
# Run from ~/qyrus-challenge/shop. The push uses only a GitHub credential stored for this repo's own URL.
set -e
SHA=$(git rev-parse --short HEAD)
VITE_BASE=/swag-shop-qyrus/ npx --no-install vite build >/dev/null
cp build/index.html build/404.html
touch build/.nojekyll
cd build
rm -rf .git
git init -q -b gh-pages
git add -A
git -c user.name=Raghu1508 -c user.email=Raghu1508@users.noreply.github.com commit -qm "deploy $SHA"
git -c credential.https://github.com.useHttpPath=true -c credential.username=Raghu1508 \
  push -qf https://github.com/Raghu1508/swag-shop-qyrus.git gh-pages
