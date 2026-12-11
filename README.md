# Search_engine
Repository for project 2 for AI &amp; the Web course

## What this is
This is a search engine. It consists of new_crawler.py which is a separate file to crawl the pages the user will be able to search, and frontend.py which handles the search and provides UI.

## Elements
In new_crawler.py https://www.uni-osnabrueck.de/universitaet page is crawled. An index of all links related to the university domain is created. This index is then used in search in frontend.py, so when the user enters a query, it provides a list of clickable links that contain the query. 

There are three pages that the user can be redirected to. The first one is start.html which allows the user to enter the query. The second, search_results.html displays the list of clickable links containing the query. Lastly, not_found.html informs the user that the query hasn't been found in any of the links, and displays a magnificent green frog to soothe the user's heartache. Additionally, task.html is a file we added to have a faster access to the task requirements :\)

## How to run
You first need to run new_crawler.py, otherwise the index which the user can search is not created. Then, you can run frontend.py to use the engine.
