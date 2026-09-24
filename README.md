# Print recipes to a receipt printer

Call `bin/precipe` to select a recipe and print it. Printing goes through
[bixie](https://dev.gz.llgoewer.de/bix/) (`~/dev/bixie`), which prepends the
shared typst preamble, supplies the fonts and drives the receipt printer —
`bin/bix-print` posts the document there, and `BIXIE_URL` overrides the endpoint.

`bin/to-typ.py` therefore emits a document *without* the preamble. To render one
locally, supply bixie's preamble and fonts:

```sh
bin/to-typ.py kässpätzle.yml | cat ~/dev/bixie/assets/typst/preamble.typ - \
  | typst compile --font-path ~/dev/bixie/assets/typst/fonts - example.png
```

which generates the following example:

![](example.png)

## Web UI

Call `bin/serve` to start a small Flask web app for browsing recipes and
printing them from a browser, reachable on the local network at
`http://<this-machine>:5000`. Requires [uv](https://docs.astral.sh/uv/).
