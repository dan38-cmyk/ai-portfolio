# Daniel Nizami - AI Portfolio

A FastAPI portfolio for recruiters, adapted from my IS 117 final project for IS 373. It presents my education, operations experience, skills and project case studies. A public portfolio assistant retrieves selected portfolio passages using keyword matching, sends the evidence to Groq, and displays a generated answer with references. It does not currently use vector embeddings or graph retrieval.

The application also includes member signup/login and a server-enforced admin role from the IS 373 App Studio. The SQL learning assistant and fictional company assistant are separate projects and are not included in this repository. Project articles link to the relevant prior work.

## Run locally

Use Python 3.12 or newer. From this folder:

```powershell
python studio.py setup
python studio.py run
```

Open the printed loopback URL. To generate assistant answers, set `GROQ_API_KEY` in the server environment and restart. On Windows, `start-with-groq.ps1` prompts for the key without storing it in the repository and runs on port 8002. The default model is `openai/gpt-oss-20b`; `GROQ_MODEL` can select another available model. Model requests are limited to 30 per UTC day by this app, subject to Groq's account limits. Do not put a key in source control.

```powershell
python studio.py check
```

This runs formatting, lint, automated contracts and browser checks. See [SPEC.md](SPEC.md) for actual results and limitations, and [LEARNING.md](LEARNING.md) for contributions and AI assistance. On the most recent local check, Windows denied the privilege needed by one symbolic-link test; the check was not fully green. The original App Studio guide is retained at [docs/app-studio-guide.md](docs/app-studio-guide.md).

## Scope and status

The assistant only searches selected public portfolio content; keyword matching can miss relevant information, and generated answers must be checked against the displayed passages. Local changes in this repository have not by themselves been deployed to the hosted site. The IS 373 final calls for vector or graph retrieval, traceable source/evaluation evidence and real peer-review improvement; keyword retrieval alone does not establish those requirements. No Canvas submission or presentation is implied by this repository.

AI assisted with implementation, interface design and checks; Daniel supplied the career content, selected the direction and reviewed the work as recorded in the linked project documents.
