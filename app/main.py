from fastapi import FastAPI

app = FastAPI(title="Starter API")


@app.get("/")
def read_root() -> dict[str, str]:
    return {"message": "Hello, world!"}
