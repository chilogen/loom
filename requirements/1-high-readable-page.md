# The human's page should be comfortable to read

Raised by: quantuzo, 2026-11-11
Design: none yet
About: page

Currently the basis of judgment cards and the board on the page are raw text in `<pre>`: Markdown isn't rendered, and headings, lists, tables and anchor comments show as-is. quantuzo looked at it and said it's too bare.

Suggested direction: the backend only serves JSON (`GET /judgments` already exists), the page splits into hand-written static files, Markdown renders in the browser; no frontend framework or build step, keeping "depends only on the Python standard library and runs once the engine is fetched".
