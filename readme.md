# chisel.py
A static site generator by [dz](https://github.com/dz/chisel), enhanced by [ckunte](https://github.com/ckunte/) and lastly hacked on by [krestenjacobsen](https://github.com/dz/chisel).

## Prerequisites

[uv](https://docs.astral.sh/uv/) (`sudo pacman -S uv`, or see the uv docs). uv installs the right Python version and the dependencies (Jinja2, Markdown) automatically on first run.

# Usage

## Writing

### Posts
Posts starts with four required lines. The first is the posts name, the second the date of publishing, the third a link (for linked posts) OR a blankline ( or more precisely a line containing a "\n" in python) and fourth a blank line.

The content of the post should be from the fifth line on.

### Links from Pinboard
`uv run pinboard.py TAG` turns your public Pinboard bookmarks with that tag into linked posts in `posts/pinboard/`. Each post takes its title, link and date (the day it was saved, Copenhagen time) from the bookmark, and its body from the bookmark's notes. Private bookmarks and bookmarks marked "to read" are left out.

The script uses the Pinboard API, which returns every bookmark with the tag. It needs your API token (from pinboard.in/settings/password, in the form `username:HEX`), either in the `PINBOARD_TOKEN` environment variable or in the file `.pinboard-token` in this folder. Git ignores that file. GitHub Actions reads the token from the repository secret `PINBOARD_TOKEN`. Pinboard allows fetching the full list only once every 5 minutes.

The script deletes and rewrites `posts/pinboard/` on every run. Edit bookmarks on pinboard.in, not in that folder.

### Pages
Pages are written in a mix of HTML and Jinja.

### Images
Is generally inserted with either standard markdown syntax (page width) or html (text width; use class="screen" in the img-tag).

## Generating

    uv run chisel.py

## Publishing

GitHub Actions (`.github/workflows/publish.yml`) fetches the Pinboard links, rebuilds the site and pushes `www/` to the `gh-pages` branch (served as k.jcbsn.dk). It runs on every push to master, every hour, and by hand from the Actions tab. It publishes only when the built site differs from the live one.

`./log.sh -p` commits posts, theme and static files and pushes them, which starts the workflow; if there was nothing new to push, it starts the workflow directly. `./log.sh -g` also commits and pushes, and builds the site locally in `www/` for a look. Run `./log.sh` with no arguments for the other options.

Pinboard lets the full list of bookmarks be fetched only once every 5 minutes. When a local build hits that limit, `pinboard.py` keeps the links from the last fetch; when the workflow hits it, it waits 5 minutes and tries once more.

`posts/pinboard/` is not in git: every build fetches it fresh from Pinboard.

The build always starts from an empty `www/` and copies `static/` and `theme/theme.css` into it.
