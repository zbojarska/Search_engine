from bs4 import BeautifulSoup
from flask import Flask, request, render_template
from whoosh import index
from whoosh.qparser import QueryParser
from whoosh import highlight

app = Flask(__name__)

@app.route("/")
def start():
    return render_template('start.html')


@app.route("/search_results")
def search_results():
    # global results
    query = request.args['query']
    results = search(query)

    if len(results) == 0:
        resp = render_template('not_found.html', query=query)
    else:
        print(results[0])
        resp = render_template('search_results.html', query=query, results=results)
    return resp

@app.route("/task")
def task():
    return render_template('task.html')

lastrev = "none"

def search(text):
    ix = index.open_dir("indexdir")
    # Retrieving data
    with ix.searcher() as searcher:
        query = QueryParser("content", ix.schema).parse(text)
        results = searcher.search(query, terms=True, limit=None)
        results.fragmenter = highlight.ContextFragmenter(surround=80, charlimit=None)

        for hit in results:
            print("Запрос:", query)
            print("Совпадения:", hit.matched_terms())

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
