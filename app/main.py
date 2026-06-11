from fastapi import FastAPI, UploadFile, File


from typing import List
import torch.nn.functional as F


app = FastAPI()

@app.post("/staged_verify")
async def staged_verify(
    references: List[UploadFile] = File(...),
    test: UploadFile = File(...),
):
    """Two-stage verification (always attempts bundled SigNet-F):

    1) Run the default SigNet-based verification. If it returns `NO_MATCH`, return that result.
    2) If SigNet indicates a match (or potential forgery), try to load the bundled SigNet-F
       checkpoint at `models/signet_f_lambda_0.95.pth` and re-run verification using that model.

    Returns both stage results and the final decision (stage 2 if run, otherwise stage 1).
    """
    # read files and dispatch to forgery pipeline
    from app.forgery import staged_verify_pipeline

    ref_files = [await ref.read() for ref in references]
    test_bytes = await test.read()

    return staged_verify_pipeline(ref_files, test_bytes)
