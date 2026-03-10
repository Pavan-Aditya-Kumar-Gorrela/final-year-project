# Intrusion Detection Server

This project implements a server for network intrusion detection using a machine learning model.

## Project Structure
- `db_init.py`: Database initialization and setup.
- `decision.py`: Logic for making decisions based on model output.
- `feature_mapper.py`: Feature mapping and preprocessing utilities.
- `intrusion_detection_model.h5`: Pre-trained ML model (HDF5 format).
- `model_inference.py`: Code for running inference using the model.
- `server.py`: Main server application (likely Flask-based).

## Setup
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the db_init.py:
    ```bash
    python db_init.py
    ```
3. Run the server:
   ```bash
   uvicorn server:app --reload --port 8000
   ```

## Usage
- The server receives network data, processes features, and predicts intrusions using the ML model.
- Decision logic and database operations are handled by respective modules.

## Requirements
See `requirements.txt` for Python package dependencies.

## License
This project is for academic use. Please contact the author for other uses.
