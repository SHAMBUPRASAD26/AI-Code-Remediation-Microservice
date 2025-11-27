from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .schemas import LocalFixRequest, LocalFixResponse, TokenUsage
from .model_inference import LocalCodeFixModel
from .diff_utils import generate_diff
from .logging_utils import log_metrics

app = FastAPI(
    title="AI Code Remediation Microservice",
    description="Local LLM-based secure code fix service",
    version="1.0.0",
)

# Optional CORS (for future UI integration)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load model once at startup
model = LocalCodeFixModel()


@app.post("/local_fix", response_model=LocalFixResponse)
async def local_fix(request: LocalFixRequest) -> LocalFixResponse:
    """
    Analyze a vulnerable code snippet and return a secure fix, diff, and explanation.
    """
    try:
        fixed_code, explanation, input_tokens, output_tokens, latency_ms = model.generate_fix(
            language=request.language,
            cwe=request.cwe,
            code=request.code,
        )

        # If model failed to produce fixed code, keep original
        if not fixed_code.strip():
            fixed_code = request.code
            explanation = (
                "Model fallback used — original code returned because the LLM did not provide a FIXED_CODE section in the expected format.; "
                "returning original code."
            )

        diff = generate_diff(request.code, fixed_code, request.language)

        # Log metrics
        log_metrics(
            language=request.language,
            cwe=request.cwe,
            model_used=model.model_name,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_ms=latency_ms,
        )

        response = LocalFixResponse(
            fixed_code=fixed_code,
            diff=diff,
            explanation=explanation,
            model_used=model.model_name,
            token_usage=TokenUsage(
                input_tokens=input_tokens,
                output_tokens=output_tokens,
            ),
            latency_ms=latency_ms,
        )
        return response

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
