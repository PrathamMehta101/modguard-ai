# ModGuard AI — Project Development Plan

## 1. Project Overview

**Project Name:** ModGuard AI  
**Project Type:** Hybrid AI-powered YouTube Comment Moderation System

### Objective

Build an AI-powered system that fetches public YouTube comments from a configured channel, identifies spam and toxic comments, and presents moderation recommendations through a web dashboard.

The system will combine three approaches:

1. **Rule-based detection:** Detect obvious spam and promotional patterns.
2. **Machine Learning:** Use a trained TF-IDF + OneVsRest Logistic Regression model to classify comments into six toxicity categories.
3. **LLM fallback:** Use Groq through LangChain and LangGraph to analyze ambiguous comments.

The application will store comments and moderation results in Neon PostgreSQL and provide a React dashboard for reviewing results and viewing analytics.

### Core Product Requirements

- Fetch public comments from Sundas Khalid's YouTube channel (`@sundaskhalid`).
- Allow fetching only through a manual **Fetch Latest** button.
- Support pagination when fetching YouTube comments.
- Deduplicate comments using their YouTube comment IDs.
- Detect obvious spam through a rules engine.
- Classify toxicity using the trained ML model.
- Use an LLM only for ambiguous cases.
- Store comments, predictions, decisions, and sync history in Neon PostgreSQL.
- Display moderation results and analytics through a React dashboard.
- Never automatically delete, hide, or ban YouTube comments.
- All moderation decisions are recommendations for human review.

### Explicitly Out of Scope

Do not implement:

- APScheduler or automatic daily synchronization.
- Automatic comment deletion or hiding.
- Automatic channel bans or user bans.
- YouTube OAuth or account management.
- Multi-creator support.
- Comment replies or community post moderation.
- Redis or Celery.
- Microservices.
- Multi-agent architectures.
- Unnecessary AI features or overcomplicated workflows.

Keep the project focused on the agreed requirements.

---

# 2. Technology Stack

| Component              | Technology                                 |
| ---------------------- | ------------------------------------------ |
| Frontend               | React + Vite                               |
| Styling                | Tailwind CSS                               |
| Charts                 | Recharts                                   |
| Backend                | Python + FastAPI                           |
| Database               | Neon PostgreSQL                            |
| ORM                    | SQLAlchemy                                 |
| Database migrations    | Alembic                                    |
| Machine Learning       | Scikit-learn                               |
| Text Vectorization     | TF-IDF                                     |
| Classification         | OneVsRest Logistic Regression              |
| Model serialization    | Joblib                                     |
| LLM Provider           | Groq                                       |
| LLM Integration        | LangChain                                  |
| Workflow orchestration | LangGraph                                  |
| YouTube Integration    | YouTube Data API v3                        |
| Deployment             | Free-tier hosting services where available |

Use a single FastAPI backend and a single React frontend. Avoid unnecessary architectural complexity.

---

# 3. Machine Learning Model Details

The ML model has already been trained in Kaggle using the Jigsaw Toxic Comment Classification dataset.

### Model Architecture

- TF-IDF vectorization.
- Unigrams and bigrams.
- OneVsRestClassifier.
- Logistic Regression.
- `class_weight="balanced"`.
- Per-label tuned decision thresholds.

### Six Classification Labels

1. toxic
2. severe_toxic
3. obscene
4. threat
5. insult
6. identity_hate

A comment with all six labels predicted as negative is considered harmless by the classifier.

Spam is a separate category handled by the rules engine.

### Model Evaluation

The balanced model outperformed the unweighted model.

| Metric          | Balanced | Unweighted |
| --------------- | -------: | ---------: |
| Micro F1        |    0.697 |      0.638 |
| Macro F1        |    0.579 |      0.447 |
| Micro Precision |    0.594 |      0.906 |
| Micro Recall    |    0.842 |      0.493 |

The balanced model is our selected baseline because of its stronger recall and better F1 scores across all six toxicity labels.

### Tuned Thresholds

| Label         | Threshold |
| ------------- | --------: |
| toxic         |      0.66 |
| severe_toxic  |      0.82 |
| obscene       |      0.62 |
| threat        |      0.68 |
| insult        |      0.65 |
| identity_hate |      0.69 |

These thresholds are stored inside the model artifact.

### Model Artifact

The downloaded file is:

`modguard_model.joblib`

It contains:

- Trained balanced model.
- Six classification labels.
- Tuned thresholds.
- Model version and metadata.

The backend must load this artifact using Joblib and reuse the loaded model for predictions. Do not retrain the model during application startup.

Important: The model's `predict_proba()` outputs are not necessarily calibrated probabilities. Do not represent them as guaranteed confidence percentages.

The trained classifier and its individual label thresholds must be kept separate from the configurable routing thresholds used by the hybrid moderation pipeline.

---

# 4. Project Architecture

```text
                 React Dashboard
                       |
                       |
                    FastAPI
                       |
          +------------+-------------+
          |                          |
     YouTube Sync               API Services
          |                          |
          |                          |
    YouTube Data API          Moderation Engine
                                     |
                              Rules Engine
                                     |
                              ML Classifier
                                     |
                         Conditional Routing
                                     |
                            LangGraph Workflow
                                     |
                              LangChain
                                     |
                                 Groq LLM
                                     |
                                     |
                              Neon PostgreSQL
```

### Hybrid Moderation Flow

1. A comment enters the moderation pipeline.
2. The rules engine checks for obvious spam.
3. If obvious spam is detected, the comment is flagged for human review.
4. Otherwise, the ML classifier predicts the six toxicity labels.
5. Clearly harmless comments can receive an `allow` recommendation.
6. Clearly toxic comments receive a `review` recommendation.
7. Ambiguous comments are sent to the LLM fallback.
8. The LLM returns a structured assessment using the same six toxicity labels.
9. The final moderation result is stored in Neon.

The LLM must not be called for obvious cases.

Routing thresholds should be configurable and evaluated carefully. High-confidence decisions must not be inferred merely from raw, uncalibrated model scores.

If the Groq API fails, the comment must be sent for human review rather than automatically approved.

---

# 5. Development Phases and Git Commit Roadmap

We will develop the application in 12 separate phases.

Each phase must be implemented, tested, and committed independently before moving to the next phase.

## Phase 1 — Project Initialization and Repository Structure

**Commit 01**

**Commit message:**

`chore: initialize ModGuard AI project structure`

### Objective

Set up the complete project structure and initialize the frontend and backend.

### Proposed Structure

```text
modguard-ai/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── ml/
│   │   │   └── artifacts/
│   │   └── main.py
│   │
│   ├── tests/
│   └── requirements.txt
│
├── frontend/
│
├── ml/
│   └── README.md
│
├── .gitignore
├── .env.example
└── README.md
```

### Implementation Requirements

- Initialize FastAPI.
- Initialize React using Vite.
- Configure Tailwind CSS.
- Set up environment variable loading.
- Configure CORS.
- Create a basic health-check endpoint.
- Configure `.gitignore`.
- Create `.env.example` with placeholder variable names.
- Add basic project documentation.

### Acceptance Criteria

- FastAPI starts successfully.
- React frontend starts successfully.
- Frontend can communicate with backend.
- Health-check endpoint returns a successful response.
- No secrets or environment files are committed.

---

## Phase 2 — Integrate the Trained ML Model

**Commit 02**

**Commit message:**

`feat: integrate trained toxicity classification model`

### Objective

Integrate the trained Kaggle model into FastAPI.

### Implementation Requirements

Place the downloaded artifact at:

`backend/app/ml/artifacts/modguard_model.joblib`

Create:

`backend/app/services/ml_classifier.py`

Implement:

- Load the Joblib artifact.
- Extract the trained balanced model.
- Extract the six toxicity labels.
- Extract the tuned thresholds.
- Create a reusable prediction function.
- Return predicted labels and per-label scores.
- Handle empty input.
- Handle model-loading and prediction errors.
- Load the model once instead of loading it for every comment.

### Expected Prediction Format

```json
{
  "labels": ["toxic", "insult"],
  "scores": {
    "toxic": 0.91,
    "severe_toxic": 0.08,
    "obscene": 0.12,
    "threat": 0.02,
    "insult": 0.87,
    "identity_hate": 0.03
  }
}
```

The actual scores must come from the trained model.

### Important Requirements

- Make sure the balanced model is being loaded.
- Do not accidentally use the unweighted experimental model.
- Preserve the six tuned thresholds.
- Check the artifact file size before deciding whether to commit it to GitHub.
- If the artifact is too large, use an appropriate external model-storage solution rather than committing a huge binary file.
- Never expose secrets in the repository.

### Acceptance Criteria

- Model loads successfully.
- Test comments produce predictions.
- All six labels and thresholds are available.
- Prediction output follows a consistent schema.
- At least one unit test verifies inference.

---

## Phase 3 — Neon Database and SQLAlchemy Models

**Commit 03**

**Commit message:**

`feat: add Neon PostgreSQL database and SQLAlchemy models`

### Objective

Set up persistent storage using Neon PostgreSQL.

Create three primary database tables.

### Table 1: comments

| Column             | Purpose                   |
| ------------------ | ------------------------- |
| id                 | Internal primary key      |
| youtube_comment_id | Unique YouTube comment ID |
| author             | Comment author            |
| text               | Original comment text     |
| video_id           | Associated YouTube video  |
| published_at       | Comment publication time  |
| fetched_at         | Time fetched              |

### Table 2: moderation_results

| Column            | Purpose                          |
| ----------------- | -------------------------------- |
| id                | Primary key                      |
| comment_id        | Foreign key referencing comments |
| labels            | Predicted toxicity labels        |
| scores            | Per-label model scores           |
| moderation_status | Allow / Review                   |
| detection_source  | Rules / ML / LLM                 |
| explanation       | Reason for decision              |
| created_at        | Processing timestamp             |

### Table 3: sync_history

| Column          | Purpose                |
| --------------- | ---------------------- |
| id              | Primary key            |
| started_at      | Sync start time        |
| completed_at    | Sync completion time   |
| fetched_count   | Total comments fetched |
| processed_count | New comments processed |
| status          | Success / Failed       |
| error_message   | Error details          |

### Implementation Requirements

- Configure SQLAlchemy.
- Connect to Neon through environment variables.
- Create ORM models.
- Configure database sessions.
- Configure Alembic.
- Generate and apply the initial migration.
- Use PostgreSQL-compatible JSON storage for labels and scores.
- Add appropriate indexes and constraints.
- Enforce uniqueness of YouTube comment IDs.

### Acceptance Criteria

- Neon connection works.
- All three tables exist.
- Comments can be inserted and retrieved.
- Duplicate YouTube comment IDs are rejected.
- Database migrations work.

---

## Phase 4 — Rules-Based Spam Detection Engine

**Commit 04**

**Commit message:**

`feat: implement rule-based spam detection engine`

### Objective

Build a rules engine that identifies obvious spam before invoking the ML classifier.

Create:

`backend/app/services/rules_engine.py`

### Detection Rules

Implement a small set of high-precision rules:

- Repeated promotional links.
- Obvious scam phrases.
- Excessive repeated characters.
- Repeated identical promotional messages.
- Known spam patterns.

Avoid overly aggressive rules.

For example, an ordinary comment containing a URL should not automatically be considered spam.

### Expected Output

```json
{
  "is_spam": true,
  "reason": "Repeated promotional link detected",
  "action": "review"
}
```

Spam is separate from the six toxicity categories.

### Acceptance Criteria

- Obvious spam is detected.
- Ordinary comments are not incorrectly flagged by basic rules.
- Individual rules have unit tests.
- Spam results can be stored in the database.

---

## Phase 5 — Hybrid Moderation Pipeline

**Commit 05**

**Commit message:**

`feat: implement hybrid moderation decision pipeline`

### Objective

Combine the rules engine and ML classifier into a unified moderation pipeline.

Create:

`backend/app/services/moderation_service.py`

### Workflow

1. Receive a comment.
2. Pass it through the rules engine.
3. If obvious spam is detected, flag it for human review.
4. Otherwise, run the ML classifier.
5. Evaluate the six predicted labels and their scores.
6. Route clearly harmless comments to `allow`.
7. Route clearly toxic comments to `review`.
8. Route ambiguous comments to the LLM fallback.
9. Return a unified moderation result.

### Important Routing Requirements

- Use configurable routing thresholds.
- Keep routing thresholds separate from trained per-label classification thresholds.
- A harmless decision must require sufficiently low scores across all six labels.
- A toxic decision should be based on the predicted labels and chosen risk criteria.
- Ambiguous cases should be sent to the LLM.
- API failures must never automatically result in approval.
- Avoid unnecessary LLM calls.

### Acceptance Criteria

- Rules, ML, and LLM routing paths have consistent output schemas.
- Clear cases do not trigger unnecessary LLM calls.
- Ambiguous cases are correctly routed.
- Tests cover all routing paths.
- Errors are handled safely.

---

## Phase 6 — LangChain, LangGraph and Groq Integration

**Commit 06**

**Commit message:**

`feat: add LangChain and LangGraph Groq moderation fallback`

### Objective

Implement the LLM fallback for ambiguous comments.

Create:

```text
backend/app/services/
    llm_service.py
    moderation_graph.py
```

### LangChain Requirements

- Integrate Groq through `langchain-groq`.
- Load the Groq API key through environment variables.
- Create a structured moderation prompt.
- Define a structured output schema.
- Validate toxicity labels.
- Require an explanation for the moderation recommendation.

### LangGraph Requirements

Create a simple graph with the following flow:

1. Receive ambiguous comment.
2. Call Groq through LangChain.
3. Validate the structured response.
4. Return the final assessment.

Do not create a complicated multi-agent system.

### Expected Response

```json
{
  "labels": ["toxic", "insult"],
  "decision": "review",
  "reason": "The comment contains a personal insult.",
  "source": "llm"
}
```

### Important Requirements

- Use the same six toxicity labels as the ML model.
- LLM responses must be validated.
- Handle malformed responses.
- Handle API errors and rate limits.
- If the LLM fails, return a human-review recommendation.
- Never allow the LLM to automatically delete comments.

### Acceptance Criteria

- Groq integration works.
- LangGraph workflow executes successfully.
- Structured responses are validated.
- Error and fallback handling work.
- Tests cover the LLM workflow.

---

## Phase 7 — YouTube Data API Integration

**Commit 07**

**Commit message:**

`feat: integrate YouTube Data API comment fetching`

### Objective

Fetch public YouTube comments from the configured channel.

Target channel:

`https://youtube.com/@sundaskhalid`

Create:

`backend/app/services/youtube_service.py`

### Implementation Requirements

- Configure YouTube Data API v3.
- Store the API key in environment variables.
- Resolve or configure the channel ID.
- Retrieve the channel's uploaded videos.
- Fetch public comments for those videos.
- Support pagination using `nextPageToken`.
- Normalize the response.
- Extract:
  - YouTube comment ID.
  - Author name.
  - Comment text.
  - Video ID.
  - Publication timestamp.
- Handle disabled comments.
- Handle API quota limits.
- Handle API errors.

Only top-level comments are required for this version. Do not implement replies.

### Acceptance Criteria

- Comments can be fetched successfully.
- Multiple pages can be retrieved.
- Required comment fields are extracted.
- API errors are handled gracefully.
- API credentials remain private.

---

## Phase 8 — Backend Sync Orchestration and API Endpoints

**Commit 08**

**Commit message:**

`feat: implement manual YouTube comment synchronization`

### Objective

Connect YouTube fetching, deduplication, moderation, and database persistence.

### Required API Endpoints

| Method | Endpoint            | Purpose                                    |
| ------ | ------------------- | ------------------------------------------ |
| POST   | `/api/sync`         | Manually fetch and process latest comments |
| GET    | `/api/comments`     | Retrieve stored comments                   |
| GET    | `/api/stats`        | Retrieve dashboard statistics              |
| GET    | `/api/sync/history` | Retrieve previous sync records             |
| GET    | `/api/health`       | Health check                               |

### Sync Workflow

1. User clicks Fetch Latest.
2. Frontend calls `POST /api/sync`.
3. Backend fetches public YouTube comments.
4. Each YouTube comment ID is checked against Neon.
5. Existing comments are skipped.
6. New comments pass through the hybrid moderation pipeline.
7. Comments and moderation results are saved.
8. Sync history is recorded.
9. Backend returns a synchronization summary.

### Important Requirements

- No APScheduler.
- No automatic background scheduling.
- Only manual synchronization.
- Support pagination.
- Deduplicate using YouTube comment IDs.
- Record fetched, processed, and skipped counts.
- Handle partial failures without corrupting the entire sync.
- Ensure concurrent syncs do not create duplicate records.
- Provide clear error messages.

### Acceptance Criteria

- Manual sync works.
- Duplicate comments are skipped.
- New comments are moderated and saved.
- Sync history is recorded.
- API returns useful synchronization statistics.
- Repeated syncs do not create duplicate comments.

---

## Phase 9 — Frontend Foundation and Main Dashboard

**Commit 09**

**Commit message:**

`feat: build React dashboard and analytics overview`

### Objective

Build a polished, professional React dashboard.

Use:

- React.
- Vite.
- Tailwind CSS.
- Recharts.

### Main Pages

1. Dashboard.
2. Moderation.
3. Analytics.

Implement the main dashboard in this phase.

### Dashboard Components

- Total comments fetched.
- Total comments processed.
- Toxic comments detected.
- Comments requiring review.
- Latest sync status.
- Toxicity distribution chart.
- Recent comments table.
- Fetch Latest button.

### Design Direction

Build a modern, professional SaaS-style dashboard.

Suggested design:

- Clean sidebar navigation.
- Professional dark or light theme.
- Consistent spacing and typography.
- Clear metric cards.
- Well-designed charts.
- Responsive layout.
- Appropriate status indicators.
- Good loading and empty states.

Do not overuse gradients, animations, or decorative components.

### Acceptance Criteria

- React routing works.
- Dashboard layout is responsive.
- Real API data is displayed.
- Fetch Latest button is present.
- Loading, empty, and error states work.
- Frontend communicates with FastAPI successfully.

---

## Phase 10 — Moderation Review Interface

**Commit 10**

**Commit message:**

`feat: add moderation review interface and filtering`

### Objective

Allow users to inspect individual moderation results.

Build the Moderation page.

### Moderation Table

| Field   | Display                      |
| ------- | ---------------------------- |
| Author  | YouTube username             |
| Comment | Original comment text        |
| Labels  | Detected toxicity categories |
| Status  | Allow / Review               |
| Source  | Rules / ML / LLM             |
| Reason  | Explanation                  |

### Features

- Search comments.
- Filter by moderation status.
- Filter by toxicity label.
- Sort by newest.
- Pagination.
- Comment detail view.
- Clearly distinguish spam from toxicity.
- Clearly distinguish ML predictions from LLM assessments.

Do not implement automatic deletion or hiding.

### Acceptance Criteria

- Moderation page displays real database records.
- Search and filters work.
- Comment details are visible.
- Loading and error states work.
- The UI is responsive.

---

## Phase 11 — Analytics, Testing and Polishing

**Commit 11**

**Commit message:**

`test: add integration tests and polish ModGuard AI`

### Objective

Complete the analytics page and make the application reliable and demo-ready.

### Analytics Components

- Toxicity distribution.
- Spam versus non-spam.
- ML versus LLM versus rules detection counts.
- Moderation decision distribution.
- Recent synchronization history.

All analytics must be calculated from real database records.

### Testing Requirements

Write tests for:

- ML prediction service.
- Rules engine.
- Moderation pipeline.
- LangGraph fallback.
- Database operations.
- API endpoints.
- YouTube integration using mocked API responses.
- Duplicate synchronization.
- Failure handling.

### Final Polishing

- Improve error messages.
- Check responsive design.
- Remove unused code.
- Verify that no secrets are committed.
- Test duplicate syncs.
- Test Groq API failures.
- Test empty database states.
- Verify dashboard statistics against database records.
- Fix critical UI and backend issues.

### Real-world Evaluation

The ML model was trained on Wikipedia comments, while our application processes YouTube comments.

Test the application on a small sample of real YouTube comments and manually inspect predictions. Document any known limitations.

Do not claim the model is production-grade or fully accurate on YouTube without evaluation.

### Acceptance Criteria

- Core tests pass.
- No critical frontend errors.
- Analytics match database records.
- Manual sync works end to end.
- Failure scenarios are handled.
- Project is demo-ready.

---

## Phase 12 — Deployment and Documentation

**Commit 12**

**Commit message:**

`chore: deploy ModGuard AI and finalize documentation`

### Objective

Deploy the complete application and prepare it for recruiters.

### Deployment Candidates

| Component | Candidate                                  |
| --------- | ------------------------------------------ |
| Frontend  | Vercel                                     |
| Backend   | Render or another available free-tier host |
| Database  | Neon PostgreSQL                            |
| Model     | Bundled artifact or external model storage |
| LLM       | Groq API                                   |

Verify current free-tier availability, deployment restrictions, resource limits, and usage limits before selecting providers.

Do not assume a service is permanently free.

### Deployment Requirements

- Configure production environment variables.
- Ensure the trained model artifact is accessible to the backend.
- Configure frontend and backend URLs.
- Configure CORS.
- Apply database migrations.
- Deploy the frontend.
- Deploy the backend.
- Test API connectivity.
- Test YouTube synchronization.
- Test model predictions.
- Test Groq fallback.
- Test the complete deployed application.

### README Requirements

The final README must include:

- Project overview.
- Main features.
- Architecture diagram.
- Technology stack.
- ML model explanation.
- ML evaluation metrics.
- Hybrid moderation workflow.
- Database schema overview.
- Setup instructions.
- Environment variables.
- API documentation.
- Screenshots.
- Deployment links.
- Known limitations.
- Future improvements.

### Acceptance Criteria

- Frontend is deployed.
- Backend is deployed.
- Neon database works.
- Model loads in production.
- Manual synchronization works in production.
- Groq integration works.
- README is complete.
- No secrets are exposed.

---

# 6. Git Commit Checklist

The following 12 commits are planned:

|   # | Phase                   | Commit Message                                               |
| --: | ----------------------- | ------------------------------------------------------------ |
|  01 | Project initialization  | `chore: initialize ModGuard AI project structure`            |
|  02 | ML model integration    | `feat: integrate trained toxicity classification model`      |
|  03 | Database and ORM        | `feat: add Neon PostgreSQL database and SQLAlchemy models`   |
|  04 | Rules engine            | `feat: implement rule-based spam detection engine`           |
|  05 | Hybrid moderation       | `feat: implement hybrid moderation decision pipeline`        |
|  06 | LangChain and LangGraph | `feat: add LangChain and LangGraph Groq moderation fallback` |
|  07 | YouTube integration     | `feat: integrate YouTube Data API comment fetching`          |
|  08 | Sync orchestration      | `feat: implement manual YouTube comment synchronization`     |
|  09 | React dashboard         | `feat: build React dashboard and analytics overview`         |
|  10 | Moderation interface    | `feat: add moderation review interface and filtering`        |
|  11 | Testing and polishing   | `test: add integration tests and polish ModGuard AI`         |
|  12 | Deployment              | `chore: deploy ModGuard AI and finalize documentation`       |

Each commit must represent a working, meaningful milestone.

---

# 7. Instructions for Antigravity

These instructions apply throughout the entire development process.

## Development Rules

1. Implement only the phase explicitly requested.
2. Never implement future phases prematurely.
3. Inspect the existing codebase before making changes.
4. Preserve existing working functionality.
5. Write clean, modular, maintainable code.
6. Avoid unnecessary abstractions and overengineering.
7. Use environment variables for secrets and configuration.
8. Never hardcode API keys or database credentials.
9. Write appropriate tests for every new component.
10. Run relevant tests before committing.
11. Do not commit broken or untested code.
12. Do not push to GitHub. The developer will push commits manually.
13. Do not change the agreed technology stack without approval.
14. Do not introduce unnecessary technologies or features.
15. Do not silently change existing application behavior.
16. Explain important architectural decisions.
17. Use type hints and appropriate error handling in Python.
18. Keep backend API responses consistent.
19. Ensure the frontend handles loading, error, and empty states.
20. Never claim a test passed unless it was actually executed successfully.

## Git Requirements

At the end of each phase:

1. Summarize implemented functionality.
2. List created and modified files.
3. Report tests executed and their actual results.
4. Identify remaining issues or limitations.
5. Verify that no secrets or unwanted files are staged.
6. Create exactly one Git commit using the commit message specified for that phase.
7. Do not push to GitHub.
8. Do not proceed to the next phase automatically.

If implementation or tests fail, fix the issue before committing. If a blocker cannot be resolved, explain it and do not create a misleading commit.

## Development Workflow

For each phase:

1. Read this plan.
2. Inspect the existing codebase.
3. Implement the requested phase only.
4. Run tests and verify functionality.
5. Review changes.
6. Create the planned Git commit.
7. Report completion and wait for the next phase instruction.

The developer will review the changes and push them to GitHub manually.

---

# 8. Final Project Goal

At the end of all 12 phases, ModGuard AI should be a deployed, functional, end-to-end hybrid moderation application.

A user should be able to:

1. Open the dashboard.
2. Click Fetch Latest.
3. Fetch public YouTube comments.
4. Have new comments checked for spam and toxicity.
5. Have ambiguous comments analyzed by the Groq LLM.
6. Store moderation results in Neon.
7. Inspect individual comments and recommendations.
8. View analytics and synchronization history.

The project should demonstrate practical knowledge of:

- Traditional Machine Learning.
- Multi-label text classification.
- Model integration and inference.
- Rule-based systems.
- LLM integration.
- LangChain.
- LangGraph.
- Structured outputs.
- Conditional workflows.
- FastAPI.
- PostgreSQL and SQLAlchemy.
- External API integration.
- React frontend development.
- Testing and deployment.

**Primary principle: Build a working, understandable project. Avoid unnecessary complexity and ensure that every component can be explained confidently in a technical interview.**

**Start with Phase 1 only. Do not implement the remaining phases until explicitly instructed.**
