# 🎯 CareerMatch AI — Skill Gap & Learning Assistant

An applicant-facing educational portfolio project built with **Python + Streamlit + Groq**.

CareerMatch AI compares *explicit mentions of technical skills* in a resume text and a job description, then asks an LLM to suggest honest CV improvements and a realistic learning plan.

**Not a hiring-decision tool.** It does not rank applicants, predict acceptance, or establish actual skill proficiency. If a skill is not mentioned, that only means it was *not evidenced in the supplied text*.

## Features — v0.1

- Paste your resume/experience and a job description (text only).
- Click to prefill **fictional sample text**.
- Rule-based, word-boundary-aware keyword extraction from a fixed technical skill vocabulary.
- Groq `openai/gpt-oss-20b` returns a **strict JSON schema** containing learning advice.
- Download a Markdown learning report without the original CV or job text.
- No persistent database; password-gated demo.
- Seven offline unit tests.

## File structure

```
career_engine.py          # skill matching and Groq call
streamlit_app.py          # Streamlit UI
requirements.txt          # pip dependencies
.streamlit/config.toml    # application theme
.gitignore                # exclude secrets
sample_data/              # fictional sample texts
tests/test_career_engine.py
```

## Run locally

```bash
python -m pip install -r requirements.txt
```

Create `.streamlit/secrets.toml` **locally only** (never commit it):

```toml
GROQ_API_KEY = "your_key_here"
APP_PASSWORD = "choose_a_password"
```

Then:

```bash
streamlit run streamlit_app.py
```

## Deploy with Streamlit Community Cloud

1. Create a public GitHub repository: `careermatch-ai`.
2. Upload files and folders, keeping `streamlit_app.py` and `career_engine.py` at the repository root.
3. In Streamlit Community Cloud, choose the repository, branch `main`, entrypoint `streamlit_app.py`.
4. In Advanced settings -> Secrets, enter your own `GROQ_API_KEY` and `APP_PASSWORD`.
5. Deploy; try the **fictional** examples first.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Privacy

- **The resume and job text are sent to Groq for inference only after explicit submission.**
- This demo uses no database or persistent storage, but data can remain in current browser/app session state and is processed by the API provider.
- Strip names, phone numbers, email addresses, addresses, ID numbers, medical information, and other sensitive information before submission.
- A shared demo password does **not** replace production-grade authentication; avoid using real CVs on a shared public demo.
- Do not put API credentials or real CVs in a public Git repository.

## Roadmap

- v0.2: more robust skill normalization and evidence snippets.
- v0.3: optional PDF/DOCX parsing with privacy safeguards.
- v0.4: semantic similarity and evaluation dataset.
- v0.5: CI/CD, structured model evaluation, English README and demo improvements.

## Technical notes

Word matching is deliberately simple in v0.1 and may miss synonyms or produce ambiguous hits. Strict structured outputs guarantee JSON schema compliance on supported Groq models, *not factual correctness*; verify AI recommendations yourself.
