#!/bin/bash

# Cleanup function to kill all child processes and free ports
cleanup() {
    echo -e "\nStopping servers..."
    
    # Kill all background jobs started by this script
    kill $(jobs -p) 2>/dev/null
    
    # Force kill any remaining processes holding our ports
    lsof -ti:8000 | xargs kill -9 2>/dev/null
    lsof -ti:3000 | xargs kill -9 2>/dev/null
    lsof -ti:3001 | xargs kill -9 2>/dev/null
    
    echo "Servers stopped and ports freed."
    exit
}

# Trap Ctrl+C (INT), termination (TERM), and normal exit (EXIT)
trap cleanup INT TERM EXIT

echo "Starting Clinical RAG System Locally..."

# Force kill any stale processes before starting
lsof -ti:8000 | xargs kill -9 2>/dev/null
lsof -ti:3000 | xargs kill -9 2>/dev/null
lsof -ti:3001 | xargs kill -9 2>/dev/null

# Start Backend
echo "Starting Backend on http://localhost:8000"
cd backend
if [ ! -d "venv" ]; then
    echo "Creating python venv..."
    python3 -m venv venv
fi
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload &

# Start Frontend
echo "Starting Frontend on http://localhost:3000"
cd ../frontend
npm install
npm run dev &

echo "Both servers are running! Press Ctrl+C to stop."

# Wait for background jobs to finish (which keeps the script running)
wait
