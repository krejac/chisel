#!/bin/bash

# Test for arguments
if [[ "$#" -eq 0 ]]; then
    echo "Error: No arguments supplied"
    echo "Options: [-agnpt]"
    exit
else
    INPUT="$1"+"$2"+"$3"+"$4"+"$5"
fi

# Script help
print_help () {
    echo ""
    echo "********************************************************************************************"
    echo "WARNING: This is MY helper script for chisel."
    echo "It makes some assumptions about the structure of the project and autocommits to git at will."
    echo "********************************************************************************************"
    echo ""
    echo "Syntax: log.sh [-agnpt] (choose one)"
    echo ""
    echo "Arguments: "
    echo "-a Same as -p"
    echo "-g Commit, push and generate the site locally in www/ (pushing also publishes)"
    echo "-n New post (opens in Code)"
    echo "-p Publish: commit and push; GitHub Actions builds and publishes the site"
    echo "-t Same as -g"
    exit
}

# Components

commit_posts () {
    echo "Comitting posts, pages and static files to git"
    git add ./posts/ ./theme/ ./static/
    git commit -m "Version auto-comitted :robot:"
    git push
}

generate_site () {
    echo "Fetching links from Pinboard"
    uv run pinboard.py logit
    echo "Generating site"
    uv run chisel.py
}

# Building and publishing happens in GitHub Actions (.github/workflows/publish.yml), which
# runs on every push to master. Publishing from here as well would fetch from Pinboard twice
# within five minutes, more often than Pinboard allows.
publish () {
    BEFORE=$(git rev-parse @{u} 2>/dev/null)
    commit_posts
    if [[ "$(git rev-parse @{u} 2>/dev/null)" == "$BEFORE" ]]; then
        echo "Nothing new to push: starting the publish workflow on GitHub"
        gh workflow run publish.yml
    fi
    echo "GitHub Actions publishes the site in a few minutes (follow it with: gh run watch)"
}

# Flow
if [[ "$INPUT" == "-"* ]]; then
    if [[ "$INPUT" == *"a"* ]]; then
        echo "Publishing [a]ll changes"
        publish
        EXITCODE="1"
    fi
    if [[ "$INPUT" == *"g"* ]]; then
        echo "[G]enerating site (new / changed entries)"
        commit_posts
        generate_site
        EXITCODE="1"
    fi
    if [[ "$INPUT" == *"n"* ]]; then
        echo "Creating [n]ew log entry (opens in Code)"
        uv run new_post.py
        EXITCODE="1"
    fi
    if [[ "$INPUT" == *"p"* ]]; then
        echo "[P]ublishing new / changed entries"
        publish
        EXITCODE="1"
    fi
    if [[ "$INPUT" == *"t"* ]]; then
        echo "Generating site with [t]heme changes"
        commit_posts
        generate_site
        EXITCODE="1"
    fi
    if [[ "$EXITCODE" != "1" ]]; then
        print_help
    fi
fi
