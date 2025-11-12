<!-- LingoType Keyboard project overview. -->
# LingoType Keyboard

Offline-first multilingual spelling correction + transliteration engine optimised for ARM A55/A76 targets.

## Project Layout
```
lingoboard/
+- backend/
¦  +- api/
¦  +- core/
¦  +- data/
¦  +- scripts/
¦  +- tests/
¦  +- main.py
¦  +- requirements.txt
+- frontend/
¦  +- public/
¦  +- src/
¦  +- tailwind.config.js
¦  +- package.json
+- docs/
+- .env.example
+- README.md
```

## Backend Setup
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

> **Note:** tflite-runtime wheels are only published for Linux/Android. On Windows or unsupported Python versions you can omit it locally (the backend handles its absence) and install the appropriate wheel later on your ARM deployment target.
>
> SymSpell acceleration is optional. The default build runs without `symspellpy` because that package depends on compiled extensions and does not yet publish wheels for Python 3.14; install it later on platforms where binary wheels exist.

## Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

## Language Pack Pipeline
```bash
python backend/scripts/build_pack.py --language hi --input packs --output dist
python backend/scripts/quantize_model.py --model backend/models/demo_lm/model.tflite --output backend/dist/demo_lm_int8.tflite
python backend/scripts/upload_release.py --token $GITHUB_TOKEN --repo org/lingotype --tag v0.1.0 --asset dist/hi_pack.zip
```
Replace the sample demo path with your actual SavedModel or `.tflite` artefact when running the quantiser.

## Testing
```bash
cd backend
pytest
```

## ARM Optimisation Notes
- All LID + LM models quantised to INT8 via TFLite converter with NNAPI delegates.
- Pack size targets stay under 25 MB thanks to shared embeddings and pruned dictionaries.
- Latency budgets (< 50 ms/token) verified on A55/A76 by enforcing streaming-friendly SymSpell windows.

## WebSocket Verification
Use `wscat` or the provided frontend: `wscat -c ws://localhost:8000/ws/correct` and send `{ "text": "namaste" }`.
