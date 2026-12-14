import requests
import json
import os
from dotenv import load_dotenv
from pathlib import Path

ENV_PATH = Path.home() / "elastic/elastic-start-local/.env"
load_dotenv(ENV_PATH)

def post_one(login:str = "elastic", password: str = os.getenv("ES_LOCAL_PASSWORD"), *, path:str, content: dict) -> str:
    r = requests.post(
        f"http://localhost:9200/{path}/_doc",
        json = content,
        auth = (login, password),
        params = {"refresh": "wait_for"},
        timeout = 30
        )
    r.raise_for_status()
    return r.json()["result"]

def post_group(login:str = "elastic", password: str = os.getenv("ES_LOCAL_PASSWORD"), *, path:str, content: list[dict]) -> tuple:
    lines = []
    for doc in content:
        lines.append(json.dumps({"index": {}}))
        lines.append(json.dumps(doc, ensure_ascii=False))
    content = '\n'.join(lines) + '\n'
    r =requests.post(
        f"http://localhost:9200/{path}/_bulk",
        data = content.encode("utf-8"),
        auth = (login, password),
        headers = {"Content-Type": "application/x-ndjson"},
        params = {"refresh": "wait_for"},
        timeout = 30,
    )
    r.raise_for_status()
    return r.json()["took"], r.json()["errors"], r.json()["items"]

def get(login:str = "elastic", password: str = os.getenv("ES_LOCAL_PASSWORD"), *, path:str, query: dict) -> list[dict]:
    r =requests.post(
        f"http://localhost:9200/{path}/_search",
        json = {"query": query},
        auth = (login, password),
        timeout=30,
    )
    r.raise_for_status()
    result = [hit for hit in r.json()["hits"]["hits"]]
    return result

def delete(login:str = "elastic", password: str = os.getenv("ES_LOCAL_PASSWORD"), *, path:str, id: str) -> str:
    r =requests.delete(
        f"http://localhost:9200/{path}/_doc/{id}",
        auth = (login, password),
        params = {"refresh": "wait_for"},
        timeout = 30,
    )
    r.raise_for_status()
    return r.json()["result"]

if __name__ == "__main__":
    print(post_one(path= "books", content = {'title': "soso", "content": "soso"}))
    print(get(path= "books", query={"match": {"title": "soso"}}))
    ids = [i["_id"] for i in get(path="books", query={"match_all":{}})]
    for i in ids:
        print(delete(path="books", id=i))

