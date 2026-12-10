#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Chisel
# David Zhou
# 
# Requires:
# jinja2, markdown

import sys, time, os, shutil
import jinja2, markdown
import re, html
from datetime import datetime
from zoneinfo import ZoneInfo
from functools import cmp_to_key

#Settings
SOURCE = "./posts/" #end with slash
DESTINATION = "./www/" #end with slash
HOME_SHOW = 5 #numer of entries to show on homepage
FEED_SHOW = 20 #number of entries in the Atom feed
SITE_URL = "https://k.jcbsn.dk" #no trailing slash; used for absolute links in the feed
TIMEZONE = ZoneInfo("Europe/Copenhagen")
TEMPLATE_PATH = "./theme/"
STATIC_PATH = "./static/"
TEMPLATE_OPTIONS = {}
TEMPLATES = {
    'home': "home.html",
    'detail': "detail.html",
    'archive': "archive.html",
    'colophon': "colophon.html",
    'marathon': "marathon.html",
    '404': "404.html",
    'cv': "cv.html",
    'feed': "feed.xml",
}
# Danish month names, hard-coded so the build doesn't depend on installed system locales
MONTHS = ["januar", "februar", "marts", "april", "maj", "juni",
          "juli", "august", "september", "oktober", "november", "december"]
pretty_date = lambda d: "%s %.2d, %d" % (MONTHS[d.tm_mon - 1], d.tm_mday, d.tm_year)
ENTRY_TIME_FORMAT = "%d-%m-%Y"
#FORMAT should be a callable that takes in text
#and returns formatted text
FORMAT = lambda text: markdown.markdown(text, extensions=['footnotes'])
#########

STEPS = []

def step(func):
    def wrapper(*args, **kwargs):
        print("\t\tGenerating %s..." %func.__name__, end="");
        func(*args, **kwargs)
        print("done.")
    STEPS.append(wrapper)
    return wrapper

def get_tree(source):
    files = []
    for root, ds, fs in os.walk(source):
        for name in fs:
            if name[0] == ".": continue
            path = os.path.join(root, name)
            f = open(path, "r", encoding="utf-8")
            title = f.readline().strip('\n\t')
            date = time.strptime(f.readline().strip(), ENTRY_TIME_FORMAT)
            link = f.readline().strip() # optional external link; blank for ordinary posts
            year, month, day = date[:3]
            files.append({
                'title': title,
                'link': link,
                'epoch': time.mktime(date),
                'content': FORMAT(f.read()),
                'url': '/'.join([str(year), "%.2d" % month, "%.2d" % day, os.path.splitext(name)[0] + ".html"]),
                'pretty_date': pretty_date(date),
                'iso_date': datetime(*date[:3], tzinfo=TIMEZONE).isoformat(),
                'date': date,
                'year': year,
                'month': month,
                'day': day,
                'filename': name,
            })
            f.close()
    return files

def compare_entries(x, y):
    result = (y['epoch'] > x['epoch']) - (y['epoch'] < x['epoch'])
    if result == 0:
        return (y['filename'] > x['filename']) - (y['filename'] < x['filename'])
    return result

def write_file(url, data):
    path = DESTINATION + url
    dirs = os.path.dirname(path)
    if not os.path.isdir(dirs):
        os.makedirs(dirs)
    file = open(path, "w", encoding="utf-8")
    file.write(data)
    file.close()

@step
def generate_homepage(f, e):
    """Generate homepage"""
    template = e.get_template(TEMPLATES['home'])
    write_file("index.html", template.render(entries=f[:HOME_SHOW]))

@step
def master_archive(f, e):
    """Generate master archive list of all entries"""
    template = e.get_template(TEMPLATES['archive'])
    write_file("archive.html", template.render(entries=f))

@step
def detail_pages(f, e):
    """Generate detail pages of individual posts"""
    template = e.get_template(TEMPLATES['detail'])
    for file in f:
        write_file(file['url'], template.render(entry=file, entries=f))

@step
def generate_colophon(f, e):
    """Generate a colophon page"""
    template = e.get_template(TEMPLATES['colophon'])
    write_file("colophon" + ".html", template.render(entries=f))

@step
def generate_cv(f, e):
    """Generate CV page"""
    template = e.get_template(TEMPLATES['cv'])
    write_file("cv" + ".html", template.render(entries=f))

@step
def generate_marathon(f, e):
    """Generate a marathon page"""
    template = e.get_template(TEMPLATES['marathon'])
    write_file("marathon" + ".html", template.render(entries=f))

@step
def generate_404(f, e):
    """Generate a 404 page"""
    template = e.get_template(TEMPLATES['404'])
    write_file("404" + ".html", template.render(entries=f))

def absolute_urls(html):
    """Make root-relative links and images absolute, so they work in feed readers"""
    return re.sub(r'(href|src)="/(?!/)', r'\1="' + SITE_URL + '/', html)

@step
def generate_feed(f, e):
    """Generate Atom feed"""
    template = e.get_template(TEMPLATES['feed'])
    entries = f[:FEED_SHOW]
    write_file("feed.xml", template.render(entries=entries, site_url=SITE_URL,
                                           updated=entries[0]['iso_date'] if entries else ""))

def main():
    print("Chiseling...");
    # Start from an empty output folder, so deleted posts don't linger in the build
    if os.path.isdir(DESTINATION):
        shutil.rmtree(DESTINATION)
    print("\tReading files...", end="");
    files = sorted(get_tree(SOURCE), key=cmp_to_key(compare_entries))
    env = jinja2.Environment(loader=jinja2.FileSystemLoader(TEMPLATE_PATH), **TEMPLATE_OPTIONS)
    env.filters['absolute_urls'] = absolute_urls
    env.filters['unescape'] = html.unescape
    print("done.")
    print("\tRunning steps...");
    for step in STEPS:
        step(files, env)
    print("\tCopying static files...", end="")
    shutil.copytree(STATIC_PATH, DESTINATION + "static/")
    os.makedirs(DESTINATION + "css/", exist_ok=True)
    shutil.copy(TEMPLATE_PATH + "theme.css", DESTINATION + "css/")
    print("done.")
    print("\tdone.")
    print("done.")

if __name__ == "__main__":
    sys.exit(main())