#!/bin/bash

echo ""
echo "**************************"
echo ""
echo "Comitting raw post(s) to git (master-branch)"
echo ""
git add ./posts/
git commit -m "Version auto-comitted :robot:"
git push

echo ""
echo "**************************"
echo ""
echo "(Re-)generating site ..."
echo ""
uv run chisel.py

echo ""
echo "**************************"
echo ""
echo "Copying static files ..."
echo ""
cp -r ./static/ ./www/static/
mkdir -p ./www/css/ && cp ./theme/theme.css ./www/css/

echo ""
echo "**************************"
echo ""
echo "Updating gh-pages ..."
echo ""
uv run ghp-import -n -c "log.logiskhave.dk" -m "Site updated :rocket:" -p ./www/

