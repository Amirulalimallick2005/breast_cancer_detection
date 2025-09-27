# Breast Cancer Detection + Blockchain Logging

This repository demonstrates:
- A stacking ensemble classifier for breast cancer detection (using sklearn & XGBoost)
- Local explainability using LIME
- Secure logging of individual predictions to a blockchain:
  - The record (prediction + XAI + patient-hash) is encrypted and stored off-chain (IPFS or local fallback).
  - A SHA-256 hash of the encrypted blob plus a pointer (CID/path) and model version is stored on-chain for immutability.

## Folder structure
(As described in project root)

## Quickstart (development)
1. Create virtual environment and install:
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
