AI Code Remediation Microservice
Introduction

This project implements a local secure code remediation microservice that detects insecure code patterns and generates a secure alternative using an open-source large language model. The system is designed to operate completely offline after initial model download and does not rely on paid external APIs.

The service receives a programming language, a CWE identifier, and a vulnerable code snippet through an HTTP request, and returns:

A secure version of the code

An explanation of the applied fix

A diff between the original and secure version

Token usage and model latency information

This implementation aligns with the Entersoft Security AI Remediation-as-a-Service internship assignment.

Features

Local inference using an open-source LLM

FastAPI microservice exposing a POST endpoint /local_fix

JSON output with secure code and explanation

Detailed metrics including latency and token counts

Testing automation using a provided script

Fully functional on CPU machines

Project Structure
ai-codefix-assignment-shambuprasad
 ├─ app
 │   ├─ main.py               FastAPI service
 │   ├─ model_inference.py    LLM prompt construction and inference
 │   ├─ diff_utils.py         Diff generation between original and secure code
 │   ├─ logging_utils.py      Logging of model metrics
 │   └─ schemas.py            Pydantic data models
 ├─ tests
 │   └─ test_local.py         Script that sends three vulnerability test cases
 ├─ logs.csv                  Runtime logs (latency and token usage)
 ├─ README.md                 Documentation
 └─ requirements.txt          Python dependencies

Installation
1. Create a virtual environment and install dependencies
python -m venv .venv
.venv\Scripts\Activate
pip install -r requirements.txt

2. Start the service
uvicorn app.main:app --reload


If the API starts successfully, the console will show:

Uvicorn running on http://127.0.0.1:8000
Application startup complete.

Usage
Endpoint
POST /local_fix

Request body format
{
  "language": "java",
  "cwe": "CWE-89",
  "code": "<vulnerable code snippet>"
}

Example response format
{
  "fixed_code": "...",
  "diff": "...",
  "explanation": "...",
  "model_used": "Salesforce/codegen-350M-multi",
  "token_usage": {
    "input_tokens": 0,
    "output_tokens": 0
  },
  "latency_ms": 0
}

Running the Test Script

Once the service is running, open a second terminal:

.venv\Scripts\Activate
python -m tests.test_local


The script sends three sample vulnerability payloads (SQL Injection, Hard-coded Secret, and DOM based XSS) and prints the responses and latency information.

Logging

Every call to the /local_fix endpoint logs the following metrics:

Timestamp

CWE

Language

Input token count

Output token count

Latency (milliseconds)

Logs are saved in:

logs.csv

Assumptions and Limitations

The project runs fully on CPU; initial latency increases during first-time model load

Open-source small model (Salesforce/codegen-350M-multi) used for compatibility with low-spec devices

Quality of secure code varies based on model capability

RAG knowledge base and Docker deployment are not implemented in this version

Possible Future Enhancements

Retrieval-augmented generation (RAG) using CWE-specific remediation guidelines

Dockerization for simplified deployment

Multiple model backends (vLLM, llama-cpp)

Authentication and rate limiting for production use

Batch remediation for full project repositories

Conclusion

This project demonstrates an end-to-end implementation of a secure code remediation system including:

Local model inference

REST microservice architecture

Deterministic structured response format

Observability through logging of inference metrics

The solution satisfies the internship assignment requirements for building a Remediation-as-a-Service prototype.

Contact

Email: jakka.shambu@gmail.com

GitHub: https://github.com/SHAMBUPRASAD26