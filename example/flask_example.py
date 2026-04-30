"""Exemplo Flask: injeta tags geradas no <head>."""
from __future__ import annotations

from flask import Flask

from coffeecode_optimizer import Optimizer

app = Flask(__name__)

PAGE = """<!doctype html>
<html lang="pt-br">
<head>
  <meta charset="utf-8">
  {head}
</head>
<body>
  <h1>{title}</h1>
  <p>{description}</p>
</body>
</html>
"""


@app.route("/")
def home():
    op = (
        Optimizer()
        .optimize(
            "Optimizer Happy and @CoffeeCode",
            "Is a compact and easy-to-use tag creator to optimize your site",
            "https://www.upinside.com.br/coffeecode/optimizer/example/",
            "https://www.upinside.com.br/uploads/images/2017/11/example.jpg",
        )
        .publisher("upinside", "robsonvleite")
        .twitter_card("@robsonvleite", "@robsonvleite", "upinside.com.br")
        .open_graph("upinside")
    )
    return PAGE.format(head=op.render(), title=op.title, description=op.description)


if __name__ == "__main__":
    app.run(debug=True)
