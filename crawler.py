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
# root = "http://info.cern.ch/hypertext/WWW/TheProject.html"
root = "https://www.uni-osnabrueck.de/universitaet"

agenda = [root] # what to crawl next

link_list = [] # list where the links are gonna be stored

while agenda:
    url = agenda.pop()

    # Get the page
    r = requests.get(
        url,
        headers={"User-Agent": "AIWebPageCheck/1.0"},
        timeout=15,
    )

    # Check the status code and skip if not 200 OK
    print("Get", r.status_code, r.url)
    if r.status_code != 200:
        continue        

    # Parse the page and find all links
    soup = BeautifulSoup(r.content, "html.parser")
    for link in soup.select("a[href]"):

        # print("link found: ", link["href"])
        # Get the absolute URL of the link, and remove any fragment (the part after #)
        target, _ = urldefrag(urljoin(r.url, link["href"]))
        if (target == root or target.startswith(root + "/")):
            if target not in link_list:
                link_list.append(target)
                # debug info:
                # print("link list entry: ", target)
    # debug info:
    print("LINK LIST LENGTH: ", len(link_list))

# Here, the structure of index entires is defined. You can add more fields with metadata, computed values etc.,
# and use them for searching and ranking. 

schema = Schema(title=TEXT(stored=True), content=TEXT)

# Create an index in the directory indexdr (the directory must already exist!)
ix = create_in("indexdir", schema)
writer = ix.writer()

# now we need a loop that will go through link_list and add the content of each page to the index
# go through the link list, take an entry, create a dictionary entry for every word (ord as the key),
# keep adding the keys to the dictionary, until the end of link list.

# index = {}
#
# for link in link_list:
#     # get the first link and parse it for words
#     for word in soup.get_text(separator=" ").split():
#         word = word.lower().strip(string.punctuation) # we make the words lowercase to acoid duplicates with highercase; we also strip punctuation from the words to avoid duplicates with punctuation
#         if word not in index: # add the word to the index with the link as the value if the word's not already in the index
#             index[word] = [link]
#         elif link not in index[word]: # check if the link is already in the list of links for that word, if not, add it
#             index[word].append(link)

#print(index)

# print(index["studierende"]) # debug:print the list of links for the word "studierende"

# print(index["senatskommission"]) # debug:print the list of links for the word "studierende"



for link in tqdm(link_list):
    #print(link)
    r = requests.get(link, headers={"User-Agent": "AIWebPageCheck/1.0"})
    #print(r.status_code)
    soup = BeautifulSoup(r.text, "html.parser")
    #print(soup.title.text)
    #print(soup.body.text)
    writer.add_document(title=soup.title.text, content=soup.body.text)

# write the index to the disk
writer.commit()

# # now let's add some texts (=documents)
# writer.add_document(title=u"First document", content=u"This is the first document we've added!")
# writer.add_document(title=u"Second document", content=u"The second one is even more interesting!")
# writer.add_document(title=u"Songtext", content=u"Music was my first love and it will be the last")



# Retrieving data
from whoosh.qparser import QueryParser
with ix.searcher() as searcher:
    # find entries with the words 'first' AND 'last'
    query = QueryParser("content", ix.schema).parse("senatskommission")
    results = searcher.search(query)

    # print all results
    for r in results:
        print(r)



# NOTES FOR LATER:
# we can add how many times a word appears in the page and do some relevance tricks with it'''