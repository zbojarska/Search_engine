from flask import Flask, request, render_template
from whoosh import index
from whoosh.qparser import QueryParser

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
        resp = render_template('/home/maria/code/study/Search_engine/templates/not_found.html', query=query, results=results)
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
        results = searcher.search(query)
        hits = [hit["url"] for hit in results]
    return hits


if __name__ == "__main__":
    app.run(debug=True)
