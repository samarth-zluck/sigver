# Product Overview

## What is it?

**Sigver** is an offline handwritten signature verification system. In plain terms: you give it a few *reference* signatures from a person (the ones you know are real), and then a *new* signature you want to check. It tells you whether the new signature genuinely belongs to that person — or whether it looks like a forgery.

"Offline" simply means it works from a **picture of a signature** (a scan or photo of ink on paper), not from a live, on-screen signing process where you can capture pen speed, pressure, and stroke order. This is the harder, more realistic problem: it's the kind of signature you find on a contract, a check, a delivery slip, or a legal document.

The project has two parts:

1. **The engine** — a set of trained AI models that "understand" what a signature looks like and can compare two signatures intelligently, rather than pixel-by-pixel. This part comes from published academic research on signature verification.
2. **The application** — a ready-to-use web service (an API) that wraps that engine into a simple "send signatures in, get a verdict out" tool that other software can call.

---

## How does it work, in everyday terms?

Think of how a trained bank teller or forensic examiner looks at a signature. They don't measure every pixel — they recognize the overall *style*, *flow*, and *characteristic quirks* of a person's hand. Sigver does something similar:

- It first **cleans up** each signature image — removing the paper background, centering the writing, and standardizing the size — so a phone photo and a flatbed scan can be compared fairly.
- It then converts each signature into a kind of **digital fingerprint** (a numeric "signature of the signature") that captures its style.
- Finally, it **compares fingerprints**. If the new signature's fingerprint is close enough to the reference ones, it's accepted. If it's clearly different, it's rejected. If it's borderline, it's flagged for a human to review.

The application returns not just a yes/no, but a **match percentage**, a **confidence level**, and a clear decision label:

- **MATCH** — accept (high confidence it's genuine)
- **POTENTIAL_FORGERY** — borderline, send to a person for manual review
- **NO_MATCH** — reject (it doesn't belong to this person)

### A second opinion for suspected forgeries

The application uses a **two-stage check**. The first stage uses a general-purpose model good at telling different people's signatures apart. If that stage thinks it's a match (or is unsure), a **second, forgery-aware model** takes another look. That second model was specifically trained on examples of skilled forgeries — people deliberately trying to copy someone else's signature — so it's better at catching a careful fake that "looks about right" at a glance. Only if the new signature clearly belongs to a different person does the system skip straight to rejection.

---

## What makes it different from similar products?

- **It works from images, not live capture.** Many "signature verification" products on the market are really *signature-pad* systems — they need you to sign on a tablet so they can record speed and pressure. Sigver works on the signatures organizations actually have to deal with in the real world: ink on paper, scanned or photographed after the fact.

- **It's built to catch skilled forgeries, not just obvious mismatches.** The dedicated forgery-aware second stage is trained on deliberate imitations. Many simpler systems only detect "random" forgeries (a completely different person's signature) and are easily fooled by a careful copy.

- **It learns the *concept* of a signature, then adapts to each new person quickly.** The core models were trained on hundreds of writers, so they understand handwriting style in general. Adding a new person doesn't require collecting hundreds of their samples or retraining from scratch — a handful of reference signatures is enough. (The project also includes advanced "meta-learning" techniques specifically designed to make this adaptation to brand-new users as fast and data-efficient as possible.)

- **It's grounded in peer-reviewed research.** The methods come from published academic papers in respected venues, with reported accuracy benchmarks — not a black-box marketing claim.

- **It is honest about uncertainty.** Instead of forcing every case into accept/reject, it has a built-in "send this to a human" middle category, which is exactly how high-stakes verification should work in practice.

- **It studies its own weaknesses.** The project includes research on *adversarial examples* — ways an attacker might try to trick the system — and defenses against them. Most commercial products won't tell you how they can be fooled; this one investigates it openly.

---

## Key features

- **Verify a signature against reference samples** through a simple web request — upload a few genuine signatures and one to check, get a decision back.
- **Clear, actionable verdicts** — accept, reject, or flag-for-review — plus a match percentage and confidence score.
- **Two-stage verification** with a dedicated forgery-detection model for suspicious cases.
- **Automatic image clean-up** so real-world scans and photos can be compared reliably.
- **Works with just a few reference signatures** per person.
- **Pre-trained models included**, so it can run without months of data collection and training.
- **Open and extensible** — organizations can retrain or fine-tune the models on their own signature data if they wish.
- **Research toolkit included** for those who want to go deeper: training new models, evaluating accuracy, and studying robustness against attacks.

---

## Who is it for?

**Primary users — organizations that need to confirm signatures at scale:**

- **Banks and financial institutions** — verifying signatures on checks, account-opening forms, and authorizations.
- **Government and legal offices** — validating signatures on official documents, contracts, and forms.
- **Insurance, logistics, and back-office operations** — confirming signed claims, proof-of-delivery, and paperwork without a human checking each one by hand.
- **Document-processing and fraud-prevention software vendors** — who want to embed signature checking into their own products via the API.

**Secondary users — the technical and research community:**

- **Developers and ML engineers** building verification features into applications.
- **Academic researchers** in machine learning, biometrics, and document forensics who want a solid, reproducible baseline to build on.

In all these cases, the goal is the same: **reduce the manual effort of checking signatures, catch fraud that a quick human glance would miss, and route only the genuinely uncertain cases to a person.**

---

## Practical notes & honest limitations

- **It's a decision-support tool, not a courtroom verdict.** It's designed to automate the easy cases and *flag* the hard ones for human review — not to replace a forensic document examiner in legal disputes.
- **Accuracy depends on image quality.** Very poor scans, heavy background clutter, or signatures cut off at the edges will reduce reliability.
- **The bundled pre-trained models were built using research datasets restricted to non-commercial use.** For commercial deployment, an organization would typically train the models on appropriately licensed or in-house signature data.
- **It currently ships as a backend service/API**, intended to be integrated into a larger workflow or product, rather than as a polished end-user app with its own interface.

---

## In one sentence

**Sigver looks at a photo or scan of a handwritten signature, compares it against known-genuine examples of that person's signature, and tells you whether it's authentic — flagging the close calls for a human and paying special attention to deliberate forgeries.**
