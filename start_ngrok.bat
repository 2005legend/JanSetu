@echo off
echo Starting ngrok tunnel for JanSetu...
echo.
echo Make sure your FastAPI app is running on port 8000
echo.
ngrok http 8000 --domain=squiggly-sheryl-prepoetical.ngrok-free.dev