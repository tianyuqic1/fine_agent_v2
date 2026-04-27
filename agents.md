# AGENTS.md (for AI coding tools)

## Mission

Build and maintain this repo as an end-to-end graduation project:
- Vision backbone: DINOv3 frozen features + trainable heads
- Backend: Go + Gin + Eino
- Frontend: React + TypeScript
- Human-in-the-loop for low-confidence samples

Prefer practical implementation over abstract discussion.

## Source of truth

- Product requirements: `docs/项目需求文档.md`
- Technical architecture: `docs/技术方案文档.md`
- Engineering conventions: `docs/项目规范文档.md`
- Agent orchestration design: `docs/问智能体编排.md`

If conflicts appear, follow this priority:
1) safety and correctness
2) project conventions
3) speed of delivery

## Repository conventions

- Keep layered architecture:
  - backend: `controller -> logic -> dao -> model`
  - frontend: `pages/components/services/hooks/store/types`
- Do not bypass logic layer from controller.
- Do not spread raw shell exec calls in business code; use a centralized tool runner.
- Keep filenames/dirs lowercase except Chinese docs already used by project.

## Key paths

- `backend/` Go services and APIs
- `frontend/` React app
- `dinov3_cli/` Python model CLI tools
- `data/datasets/` datasets
- `data/knowledge_docs/` generated knowledge documents
- `data/manual_review/` samples requiring human review
- `models/heads/` trained classification heads
- `docs/` project documentation

## Coding rules for agents

- Make minimal, focused changes per task.
- Preserve existing user changes; never revert unrelated edits.
- Add concise comments only when logic is non-obvious.
- Keep interfaces explicit and typed.
- Keep error handling structured and actionable.

## Backend implementation rules

- Use clear package boundaries in Go.
- Standard API response shape:
  - `code`, `message`, `data`, `trace_id`
- Track async job states consistently:
  - `PENDING`, `RUNNING`, `SUCCEEDED`, `FAILED`, `CANCELLED`
- Ensure all CLI invocations have timeout, exit code checks, and JSON parse guards.

## Frontend implementation rules

- Use typed API clients (`Req`/`Resp` types required).
- Co-locate page-specific logic, keep shared logic in hooks/services.
- Prefer predictable state flow; avoid hidden side effects.
- Show job progress and failures clearly for long-running operations.

## Agent/tool orchestration constraints

- Route inference by confidence:
  - high confidence -> direct result
  - middle confidence -> LLM semantic expansion
  - very low/high-risk -> `data/manual_review/`
- Always persist run metadata (`trace_id`, `run_id`, model/head version).
- Never expose secrets from `.env` to logs or responses.

## Quality bar before finishing a task

- Code compiles or is structurally complete for the requested scope.
- Changed paths follow project layering rules.
- Obvious lint issues in edited files are addressed.
- Docs updated when behavior/architecture changes.

## Non-goals

- Do not redesign the whole repo unless explicitly asked.
- Do not introduce heavy infrastructure not needed for the current milestone.
- Do not commit or push unless explicitly requested by the user.
