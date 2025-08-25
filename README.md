Project setup

#!/bin/bash

echo "🚀 Setting up FastAPI project..."

# Step 1: Create Virtual Environment

python3 -m venv venv
source venv/bin/activate

# Step 2: Install Dependencies

pip install fastapi uvicorn celery redis apscheduler python-dotenv

# Step 3: Generate `requirements.txt`

cat <<EOL > requirements.txt
fastapi
uvicorn
celery
redis
apscheduler
python-dotenv
EOL

# Step 4: Install Dependencies from `requirements.txt`

pip install -r requirements.txt

# Step 5: Create Project Folder Structure

mkdir -p app/{user,scraper,bot,payment}
mkdir -p libs/{tasks}
mkdir -p core utils tests

# Step 6: Create **init**.py and Module Files

# Create init files for Python package recognition

touch app/{user,scraper,bot,payment}/**init**.py
touch libs/**init**.py
touch libs/tasks/{**init**.py,worker.py,cron_jobs.py,tasks.py}
touch core/{**init**.py,config.py,security.py}
touch utils/{**init**.py,helpers.py,logger.py}
touch main.py dependencies.py .env .gitignore README.md

# Step 7: Populate Routes, Controllers, Services, and Utils

for module in user scraper bot payment
do
touch app/$module/routes.py
    touch app/$module/controllers.py
touch app/$module/services.py
    touch app/$module/utils.py

    # Populate routes.py
    cat <<EOL > app/$module/routes.py

from fastapi import APIRouter
from app.$module import controllers

router = APIRouter()

# Define your routes

@router.get("/")
async def get*data():
return controllers.get*${module}\_data()
EOL

    # Populate controllers.py
    cat <<EOL > app/$module/controllers.py

from app.$module import services

def get*${module}\_data():
return services.process*${module}\_data()
EOL

    # Populate services.py
    cat <<EOL > app/$module/services.py

from app.$module import utils

def process\_${module}\_data():
return {"message": utils.helper_function()}
EOL

    # Populate utils.py
    cat <<EOL > app/$module/utils.py

def helper_function():
return "This is a helper function for the ${module} module."
EOL
done

# Step 8: Connect Everything in main.py

cat <<EOL > main.py
from fastapi import FastAPI
from app.user.routes import router as user_router
from app.scraper.routes import router as scraper_router
from app.bot.routes import router as bot_router
from app.payment.routes import router as payment_router

app = FastAPI(title="My FastAPI Project")

# Include Routers

app.include_router(user_router, prefix="/user", tags=["User"])
app.include_router(scraper_router, prefix="/scraper", tags=["Scraper"])
app.include_router(bot_router, prefix="/bot", tags=["Bot"])
app.include_router(payment_router, prefix="/payment", tags=["Payment"])

@app.get("/")
async def root():
return {"message": "Welcome to My FastAPI Project!"}

if **name** == "**main**":
import uvicorn
uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
EOL

echo "✅ FastAPI project structure created successfully!"

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip freeze > requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

pip install torch==2.2.0+cpu torchvision==0.17.0+cpu torchaudio==2.2.0+cpu -f https://download.pytorch.org/whl/torch_stable.html