# Startup Analyst - Pitch Deck Data Pipeline

This project contains a Python script to extract structured data from pitch deck PDFs using Google's Gemini models. It's designed to be the first step in a larger pipeline for an AI-powered startup analyst.

The project is managed using `uv`, a high-performance Python package manager.

## Project Setup

### Prerequisites
- Python 3.8+
- `uv` (the Python package manager). If you don't have it, install it with:
  ```bash
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```
- A Google API Key with access to the Gemini models.

### Installation Steps

1.  **Clone the repository** (if applicable) and navigate to the project directory.

2.  **Create a `.env` file** and add your Google API key:
    ```
    GOOGLE_API_KEY='your-google-api-key'
    ```

3.  **Create the virtual environment:**
    ```bash
    uv venv
    ```

4.  **Activate the virtual environment:**
    ```bash
    source .venv/bin/activate
    ```

5.  **Sync the dependencies:** This command will install the exact package versions specified in the lock file into your virtual environment.
    ```bash
    uv pip sync requirements.lock
    ```

## Running the Pipeline

Once the setup is complete and the environment is activated, you can run the data extraction script:

```bash
python data_extraction_pipeline.py
```

## Dependency Management

This project uses `pyproject.toml` to define direct dependencies and `uv` to manage them.

- **Dependencies** are defined in the `[project.dependencies]` section of `pyproject.toml`.
- **A full list of locked packages** is stored in `requirements.lock`. This file is generated and should not be edited manually.

### Adding/Updating a Package

1.  Add or modify the package in the `dependencies` list in `pyproject.toml`.
2.  Re-generate the lock file:
    ```bash
    uv pip compile pyproject.toml -o requirements.lock
    ```
3.  Install the updated packages:
    ```bash
    uv pip sync requirements.lock
    ```
