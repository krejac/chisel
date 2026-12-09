# chisel.py
A static site generator by [dz](https://github.com/dz/chisel), enhanced by [ckunte](https://github.com/ckunte/) and lastly hacked on by [krestenjacobsen](https://github.com/dz/chisel).

## Prerequisites

[uv](https://docs.astral.sh/uv/) (`sudo pacman -S uv`, or see the uv docs). uv installs the right Python version and the dependencies (Jinja2, Markdown) automatically on first run.

# Usage

## Writing

### Posts
Posts starts with four required lines. The first is the posts name, the second the date of publishing, the third a link (for linked posts) OR a blankline ( or more precisely a line containing a "\n" in python) and fourth a blank line.

The content of the post should be from the fifth line on.

### Pages
Pages are written in a mix of HTML and Jinja.

### Images
Is generally inserted with either standard markdown syntax (page width) or html (text width; use class="screen" in the img-tag).

## Generating

    uv run chisel.py

## Publishing

`./log.sh -p` commits posts, rebuilds the site and pushes `www/` to the `gh-pages` branch (served as k.jcbsn.dk). Run `./log.sh` with no arguments for the other options.

The build always starts from an empty `www/` and copies `static/` and `theme/theme.css` into it.
