# Test report

Verified in the Linux development environment:

- TypeScript type check and Vite production build: passed.
- Python unittest: 11 tests passed, covering login, unauthorized access, private document scoping, deletion, DOCX import, PDF import with actual text, duplicate detection, metadata editing, invalid file handling, shared ownership, citations, absent-model fallback, no-match handling, read-only mode and built static assets.
- Retrieval check: six hand-written English/Norwegian queries returned the expected top-ranked sample passage after adding lexical deadline expansion. This small test is not a general accuracy benchmark.

A Playwright browser smoke test is supplied and wired into CI. Browser execution was not verified here; Windows startup and Docker deployment were also not tested. Optional Ollama generation was not tested against a running model. The GitHub Actions workflow is supplied but has not run on GitHub.
