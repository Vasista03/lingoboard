<!-- Architecture overview for LingoType Keyboard. -->
# Architecture

## Backend
- FastAPI application with REST + WebSocket surfaces.
- Core modules encapsulate correction, language ID, transliteration, and ranking layers.
- Scripts automate pack builds, quantisation, and release uploads.

## Frontend
- React + Vite dashboard featuring Tailwind + shadcn-inspired UI.
- Hooks manage WebSocket streaming and REST pack management.
- Pages: Home, Languages, Analytics, Settings.

## Language Packs
- Each pack bundles dictionary/model artefacts and is shipped via GitHub Releases.
- Quantisation script ensures INT8 deployment with NNAPI hints for ARM.
