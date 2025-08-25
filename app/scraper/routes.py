from fastapi import APIRouter, UploadFile, File, Query
from app.scraper import controllers

router = APIRouter()

# Route to get scraper data (dummy test route)
@router.get("/")
def get_data():
    return controllers.get_scraper_data()

# Route to check if PDF is digital or scanned
@router.post("/check-pdf-type")
async def check_pdf_type(file: UploadFile = File(...)):
    # Changed to async
    return await controllers.check_pdf_type(file)

# Route to perform scraping on uploaded PDF document
@router.post("/scrap-document")
async def scrap_document(file: UploadFile = File(...)):
    # Changed to async
    return await controllers.scrap_document(file)

# Route to perform scraping from a web URL
@router.post("/scrap-web")
def scrap_web(url: str = Query(..., description="Enter the URL to scrape")):
    return controllers.scrap_web(url)





@router.post("/scrap-web/v2")
def scrap_web_v2(url: str = Query(..., description="Enter the URL to scrape")):
    return controllers.scrap_web_v2(url)