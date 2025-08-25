from fastapi import FastAPI
# from app.scraper.routes import router as scraper_router
from app.spacy_nlu_bot.routes import router as spacy_nlu_bot_router



app = FastAPI(title="buddy.py (Scraper Test)", version="1.0.0")

# app.include_router(scraper_router, prefix="/scraper", tags=["Scraper"])
app.include_router(spacy_nlu_bot_router, prefix="/spacy-nlu", tags=["Spacy NLU Bot"])


@app.get("/")
async def root():
    return {"message": "Testing Scraper Module Only 🔍"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=9945, reload=True)
