# simple test web page: http://info.cern.ch/hypertext/WWW/TheProject.html
# web page to crawl: https://www.kietzmannlab.uni-osnabrueck.de/

import requests
from bs4 import BeautifulSoup
from urllib.parse import urldefrag, urljoin
from whoosh.index import create_in

from whoosh.fields import *
import string
from tqdm.auto import tqdm

# where to start crawling
root = "https://www.uni-osnabrueck.de/universitaet"
#root = "https://en.wikipedia.org/wiki"
agenda = [root] # what to crawl next

link_set = set()
link_list = []

while agenda:
    url = agenda.pop()

    r = requests.get(
        url,
        headers={"User-Agent": "AIWebPageCheck/1.0"}
    )

    # Check the status code and skip if not 200 OK
    print("Get", r.status_code, r.url)
    if r.status_code != 200:
        continue

    # Parse the page and find all links
    soup = BeautifulSoup(r.content, "html.parser")
    for link in soup.select("a[href]"):

        # Get the absolute URL of the link, and remove any fragment (the part after #)
        target, _ = urldefrag(urljoin(r.url, link["href"]))
        if (target == root or target.startswith(root + "/")):

          # made a set for speeding up the process
            if target not in link_set:
                link_set.add(target)

    link_list = list(link_set)
    # debug info:
    print("LINK LIST LENGTH: ", len(link_list))

# Here, the structure of index entries is defined. You can add more fields with metadata, computed values etc.,
# and use them for searching and ranking.
schema = Schema(title=TEXT(stored=True), url=ID(stored=True), content=TEXT(stored=True))

# Create an index in the directory indexdr (the directory must already exist!)
ix = create_in("indexdir", schema)
writer = ix.writer()

for link in tqdm(link_list):
    r = requests.get(link, headers={"User-Agent": "AIWebPageCheck/1.0"})
    if r.status_code != 200:
        continue
    soup = BeautifulSoup(r.text, "html.parser")
    main = soup.find("main") or soup.body
    content = main.get_text(" ", strip=True)
    writer.add_document(title=soup.title.text, url=link, content=content)

# write the index to the disk
writer.commit()