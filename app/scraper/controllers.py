import logging
from fastapi import UploadFile, File, HTTPException
from app.scraper import services

logger = logging.getLogger(__name__)

def get_scraper_data():
    """Controller function to get scraper data"""
    try:
        return services.process_scraper_data()
    except Exception as e:
        logger.error(f"Error in get_scraper_data controller: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

async def check_pdf_type(file: UploadFile = File(...)):
    """Controller function to check PDF type"""
    try:
        return await services.check_pdf_type(file)
    except Exception as e:
        logger.error(f"Error in check_pdf_type controller: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

async def scrap_document(file: UploadFile = File(...)):
    """Controller function to scrape document"""
    try:
        return await services.check_pdf_type(file)
    except Exception as e:
        logger.error(f"Error in scrap_document controller: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

def scrap_web(url: str):
    """Controller function to scrape web content"""
    try:
        result = services.scrape_web_content(url)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        logger.error(f"Error in scrap_web controller: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


def scrap_web_v2(url : str):
    try:
        result = services.scrape_web_content_v2(url)
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except Exception as e:
        logger.error(f"Error in scrap_web controller: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
