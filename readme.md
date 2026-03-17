# How to run?
## Frontend:
1. Install Node.js from https://nodejs.org/
2. Install Angular CLI globally:
   ```
   npm install -g @angular/cli
   ```
3. Navigate to the frontend directory:
   ```
   cd frontend
   ```
4. Install dependencies:
   ```
   npm install
   ```
5. Run the development server:
   ```
   ng serve
   ```
6. Open your browser and navigate to `http://localhost:4200/`

## FastAPI:
1. Install Python from https://www.python.org/downloads/
2. Navigate to the fastapi directory:
   ```
   cd fastapi
   ```
3. Create a virtual environment (optional but recommended):
   ```
   python -m venv venv
   ```
4. Activate the virtual environment:
   - Windows:
     ```
     venv\Scripts\activate
     ```
   - macOS/Linux:
     ```
     source venv/bin/activate
     ```
5. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
6. Ensure your trained models are in the `models/` directory (FastAPI will load them using joblib)
7. Run the FastAPI server:
   ```
   uvicorn main:app --reload
   ```
8. Open your browser and navigate to `http://localhost:8000/docs` for the API documentation
