from fastapi import UploadFile, File, HTTPException
import aiofiles
import os
from PyPDF2 import PdfReader
import traceback
import logging
from pdf2image import convert_from_path
import pytesseract
from urllib.parse import urljoin
import json

# Set up logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

def process_scraper_data():
    """Call helper function from utils."""
    try:
        from app.scraper import utils  # Kept this import local since you're avoiding others
        return {"message": utils.helper_function()}
    except Exception as e:
        logger.error(f"Error in process_scraper_data: {e}")
        return {"error": str(e)}

async def check_pdf_type(file: UploadFile):
    """Uploads a PDF, checks if it's digital or scanned, and extracts text accordingly."""
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    os.makedirs("app/scraper/files", exist_ok=True)
    file_location = os.path.join("app/scraper/files", file.filename)
    saved_file = False

    try:
        logger.debug(f"Processing file: {file.filename}")

        async with aiofiles.open(file_location, "wb") as out_file:
            content = await file.read()
            await out_file.write(content)

        saved_file = True
        logger.debug(f"File saved to {file_location}")

        # Determine PDF type
        is_digital = is_digital_pdf(file_location)
        logger.debug(f"PDF is digital: {is_digital}")

        # Extract text
        text_data = await extract_pdf_text(file_location, is_digital)

        result = {
            "filename": file.filename,
            "pdf_type": "Digital PDF" if is_digital else "Scanned PDF",
            "text": text_data
        }

        return result

    except Exception as e:
        error_msg = f"Error processing PDF: {str(e)}"
        logger.error(error_msg)
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=error_msg)

    finally:
        try:
            if saved_file and os.path.exists(file_location):
                os.remove(file_location)
                logger.debug(f"Removed uploaded file: {file_location}")
        except Exception as cleanup_error:
            logger.error(f"Error during cleanup: {cleanup_error}")

def is_digital_pdf(file_path):
    """Checks if the PDF contains extractable text."""
    try:
        reader = PdfReader(file_path)
        pages_with_text = sum(1 for page in reader.pages if page.extract_text().strip())
        return pages_with_text >= max(1, len(reader.pages) // 10)
    except Exception as e:
        logger.error(f"Error checking PDF type: {e}")
        return False

async def extract_pdf_text(file_path, is_digital):
    """Extracts text from a digital or scanned PDF."""
    try:
        extracted_text = []

        if is_digital:
            reader = PdfReader(file_path)
            for i, page in enumerate(reader.pages):
                text = page.extract_text().strip()
                first_line = next((line.strip() for line in text.split("\n") if line.strip()), f"Page {i + 1}")
                extracted_text.append({
                    "page_name": first_line,
                    "page_no": i + 1,
                    "text": text
                })
        else:
            images = convert_from_path(file_path)
            custom_config = r'--oem 3 --psm 6 -c preserve_interword_spaces=1'

            for i, image in enumerate(images):
                text = pytesseract.image_to_string(image, config=custom_config).strip()
                first_line = next((line.strip() for line in text.split("\n") if line.strip()), f"Page {i + 1}")
                extracted_text.append({
                    "page_name": first_line,
                    "page_no": i + 1,
                    "text": text
                })

        return extracted_text

    except Exception as e:
        logger.error(f"Error extracting text: {e}")
        raise e
import requests
from bs4 import BeautifulSoup

def scrape_web_content(url: str):
    """Scrapes the title and paragraph text from a given URL."""
    try:
        logger.debug(f"Scraping URL: {url}")

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        }

        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()  # Raise an error for bad status codes

        soup = BeautifulSoup(response.text, "html.parser")

        title = soup.title.string.strip() if soup.title else "No Title Found"
        paragraphs = [p.get_text(strip=True) for p in soup.find_all('p') if p.get_text(strip=True)]

        logger.debug(f"Scraped {len(paragraphs)} paragraphs from {url}")

        return {
            "url": url,
            "title": title,
            "paragraphs": paragraphs
        }

    except requests.exceptions.RequestException as req_err:
        logger.error(f"Request error while scraping {url}: {req_err}")
        return {"error": f"Request failed: {str(req_err)}"}

    except Exception as e:
        logger.error(f"Unexpected error during scraping: {e}")
        logger.error(traceback.format_exc())
        return {"error": f"Unexpected error: {str(e)}"}



def scrape_web_content_v2(url: str):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')

        # Title
        title = soup.title.string.strip() if soup.title else ""

        # Meta tags
        meta = {
            tag.get("name") or tag.get("property"): tag.get("content")
            for tag in soup.find_all("meta")
            if tag.get("name") or tag.get("property")
        }

        # Headings
        headings = {}
        for i in range(1, 7):
            headings[f'h{i}'] = [h.get_text(strip=True) for h in soup.find_all(f'h{i}')]

        # Paragraphs
        paragraphs = [p.get_text(strip=True) for p in soup.find_all('p')]

        # Lists
        lists = {
            'unordered': [[li.get_text(strip=True) for li in ul.find_all('li')] for ul in soup.find_all('ul')],
            'ordered': [[li.get_text(strip=True) for li in ol.find_all('li')] for ol in soup.find_all('ol')]
        }

        # Images
        images = [
            {
                'src': urljoin(url, img.get('src')),
                'alt': img.get('alt', '')
            }
            for img in soup.find_all('img') if img.get('src')
        ]

        # Videos
        videos = []
        for video in soup.find_all('video'):
            if video.get("src"):
                videos.append(urljoin(url, video.get("src")))
            for source in video.find_all("source"):
                if source.get("src"):
                    videos.append(urljoin(url, source.get("src")))

        # Audios
        audios = []
        for audio in soup.find_all('audio'):
            if audio.get("src"):
                audios.append(urljoin(url, audio.get("src")))
            for source in audio.find_all("source"):
                if source.get("src"):
                    audios.append(urljoin(url, source.get("src")))

        # Iframes
        iframes = [urljoin(url, iframe.get("src")) for iframe in soup.find_all("iframe") if iframe.get("src")]

        # All links
        all_links = [urljoin(url, a.get("href")) for a in soup.find_all('a', href=True)]

        # Navigation links
        nav_links = []
        for nav in soup.find_all('nav'):
            nav_links.extend([urljoin(url, a.get("href")) for a in nav.find_all('a', href=True)])

        # Social media links
        social_links = [link for link in all_links if any(domain in link for domain in [
            "facebook.com", "twitter.com", "linkedin.com", "instagram.com", "youtube.com"
        ])]

        # Forms
        forms = []
        for form in soup.find_all('form'):
            inputs = [inp.get("name") for inp in form.find_all("input") if inp.get("name")]
            forms.append({
                "action": urljoin(url, form.get("action") or ""),
                "method": form.get("method", "get").lower(),
                "inputs": inputs
            })

        # Tables
        tables = []
        for table in soup.find_all("table"):
            rows = []
            for row in table.find_all("tr"):
                cells = [cell.get_text(strip=True) for cell in row.find_all(["td", "th"])]
                if cells:
                    rows.append(cells)
            if rows:
                tables.append(rows)

        # Structured data (JSON-LD)
        structured_data = []
        for script in soup.find_all("script", type="application/ld+json"):
            try:
                json_data = json.loads(script.string)
                structured_data.append(json_data)
            except Exception:
                continue

        # Full raw text
        full_text = soup.get_text(separator="\n", strip=True)

        return {
            "title": title,
            "meta": meta,
            "headings": headings,
            "paragraphs": paragraphs,
            "lists": lists,
            "images": images,
            "videos": list(set(videos)),
            "audios": list(set(audios)),
            "iframes": iframes,
            "all_links": list(set(all_links)),
            "nav_links": list(set(nav_links)),
            "social_links": social_links,
            "forms": forms,
            "tables": tables,
            "structured_data": structured_data,
            "full_text": full_text
        }

    except requests.exceptions.RequestException as e:
        print(f"[ERROR] Failed to fetch {url}: {e}")
        return None