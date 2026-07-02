# Print recipes to a receipt printer

Call `bin/precipe` to select and print to lp -d bixolon.

Call `bin/to-typ.py kässpätzle.yml | typst compile -f - example.png` to generate the following example:

![](example.png)

## Web UI

Call `bin/serve` to start a small Flask web app for browsing recipes and
printing them from a browser, reachable on the local network at
`http://<this-machine>:5000`. Requires [uv](https://docs.astral.sh/uv/).
