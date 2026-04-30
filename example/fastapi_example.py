"""Exemplo FastAPI: injeta tags geradas no <head> de uma resposta HTML."""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from coffeecode_optimizer import Optimizer

app = FastAPI()

PAGE = """<!doctype html>
<html lang="pt-br">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  {head}
</head>
<body>
  <h1>{title}</h1>
  <p>{description}</p>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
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
        .twitter_card("@robsonvleite", "@robsonvleite", "upinside.com.br", "summary_large_image")
        .open_graph("upinside", "pt_BR", "article")
        .facebook(admins=["626590460695980", "626590460695981"])
    )
    return PAGE.format(head=op.render(), title=op.title, description=op.description)
