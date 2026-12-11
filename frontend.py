from bs4 import BeautifulSoup
from flask import Flask, request, render_template
from whoosh import index
from whoosh.qparser import QueryParser
from whoosh import highlight

app = Flask(__name__)

# create the start page
@app.route("/")
def start():
    return render_template('start.html')

# create the search results page
@app.route("/search_results")
def search_results():
    # global results
    query = request.args['query']
    results = search(query)

    if len(results) == 0:
        resp = render_template('not_found.html', query=query) # redirect to not_found.html if no results found
    else:
        print(results[0])
        resp = render_template('search_results.html', query=query, results=results) # redirect to search_results.html if results found
    return resp

# create the task page for a short-cut to the project requirements
@app.route("/task")
def task():
    return render_template('task.html') # redirect to task.html

def search(text):
    ix = index.open_dir("indexdir") # calling index directory
    # Retrieving data
    with ix.searcher() as searcher:
        query = QueryParser("content", ix.schema).parse(text)
        results = searcher.search(query, terms=True, limit=None)
        results.fragmenter = highlight.ContextFragmenter(surround=50, charlimit=None)

        # Extracting the relevant information from the search results
        hits = [
            {
                "url": hit["url"],
                "title": hit["title"],
                "matched": BeautifulSoup(
                    hit.highlights("content", top=1), "html.parser"
                ).get_text(),
            }
            for hit in results
        ]

        return hits


if __name__ == "__main__":
    app.run(debug=True)
