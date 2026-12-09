# Final demo and Improve preparation · December 6, 2026

## Verified rollout follow-up

On December 6, AI verified that all four article routes on `https://dan38.duckdns.org` return the expected page content, and that the new RAG interface and evidence-only request work at `http://159.223.105.162`. [Six public rollout checks](evidence/review4-deployment.json) and [six hosted browser checks](evidence/review4-hosted-browser.json) passed. The browser checks include all four portfolio routes at 390px and the RAG source/evidence view. No paid model call was made, and no human peer review or class presentation is inferred. These results supersede the not-yet-deployed status in the preparation notes below; the group component remains separately prepared and unintegrated.

## Original review-preparation scope

Prepared on `review4-ready` from the latest `origin/main`, preserving earlier release evidence. This update adds direct portfolio case-study pages and an individual submission hub. It corrects the group summary to describe the working shared release rather than the historical plan.

Expected portfolio routes **after deployment**:

- `/projects`: individual-final hub linking to both individual articles and the group article.
- `/projects/portfolio`: portfolio/career article.
- `/projects/sql-assistant`: RAG article with app, code, source and existing review-issue links.
- `/projects/lecture-to-learning`: Daniel’s group-project article with working shared demo, pinned-release evidence and personal contribution boundaries.

The new routes are implemented and tested locally. Existing hosted app URLs were inspected read-only, but these new routes are not claimed deployed until an actual deployment check verifies them. GitHub branch publication alone does not update the FastAPI server.

## Actual checks

- Black and Pylint passed.
- Normal `python studio.py check`: **97 foundation tests passed, 2 skipped, 1 failed** at Windows symbolic-link creation (`WinError 1314`); **18 cumulative contracts passed; all 3 real Chromium journeys passed**. The full command is therefore **not green**. The unrelated tooling assertion was retained unchanged.
- The new request-level test confirms the hub/article routes, evidence links, group implementation limits and 404 for an unknown article.
- Chromium follows the SQL article from the hub and checks all four routes at 390px for document overflow.
- Additional AI local browser inspection captured desktop and narrow article screenshots and verified the hub/article path. These checks exercise local presentation, not deployment or independent human usability.

## One reviewer task for the portfolio

Without explaining the page first, ask Megan to identify the target role, find one skill with supporting work, and open a project’s source/check evidence. Ask her to report a specific difficulty rather than only approve the appearance. Record the actual GitHub issue, fix and the same task’s retry result. New Improve feedback is pending; an AI test is not her observation.

## One reviewer task for the SQL assistant

Ask “How do I filter groups after calculating totals?” and then “What was Amazon's internal DEA target last week?” Inspect the answer, retrieved passages and citation. Note irrelevant retrieval or missing support. Evidence-only mode avoids a model call; it does not satisfy the model-generated-answer demonstration. Saved responses are historical executions. Apply an actual review-driven fix, then have Megan repeat the same question.

The prepared RAG branch improves evidence display, grouped clickable citations, missing-generation/error states and validation. Six request tests and six local browser assertions pass without paid calls. A saved real response was used as a **UI fixture only** to exercise citation rendering. The new RAG version is not claimed deployed or newly model-evaluated.

## Your separate group contribution

The actual shared project is [Lecture to Learning](https://github.com/mtm5913/lecture-to-learning). Megan and Daniel’s supplied message exchange agrees to prepare distinct pieces and combine them; no new completed task by either learner is invented.

Daniel’s separate [library evidence desk component](https://github.com/dan38-cmyk/Group-Content-System/tree/review4-component/component) is a reviewable addition, not a replacement group backend. It presents exact source/output pairs, flags citation provenance problems and filters source/version. The standalone site uses an explicit saved synthetic-output snapshot. Its local adapter can run with the shared backend without modifying Megan’s deployed release.

AI reproduced the original shared release: **13 unit tests and 36 local integration assertions passed** using exact committed file bytes. Windows CRLF checkout conversion initially broke the byte fingerprint; exact Git blobs matched the manifest, and neither the manifest nor assertions were weakened. The new component passed eight local browser assertions, including live local backend integration, missing/changed/duplicate citation fixtures and withdrawal after a source revision. No new changes were deployed to Megan’s server.

## What still needs actual people or deployment

- Daniel opens the projects and personally reports one integrated-system observation; AI checks must not be relabeled as his own.
- Megan reviews the proposed component and agrees on integration; any adoption gets a new shared release and shared checks.
- A real classmate tries the portfolio, RAG and group tasks; record issues, real changes and retries in the appropriate individual/shared records.
- Update the existing hosted portfolio/RAG service from the reviewed code, then verify the new routes/interface. Do not change the proxy, calculator, domain or unrelated services.
- Rehearse explaining target reader, source trace, chosen baseline versus vector/graph alternatives, check results, AI help and limits.
- Demo during class December 8 or 10, complete by December 10 at 2:20 p.m. Eastern. Submit the two Final URL entries by that time; Individual Improve is due December 10, 11:59 p.m.; group Build/Checked release/Improve evidence is due December 11, 11:59 p.m.

## Canvas link map · use only after deployment verification

- Individual Final URL: `https://dan38.duckdns.org/projects`.
- Group Final URL: `https://dan38.duckdns.org/projects/lecture-to-learning`.
- Individual Improve text: headings **1. Portfolio + career research** and **2. RAG app + technical research**, linking to each current article/record and the actual issue/fix/retry evidence.
- Group reviews: direct shared-record [Build](https://github.com/mtm5913/lecture-to-learning/blob/main/docs/BUILD.md), [Checked release](https://github.com/mtm5913/lecture-to-learning/blob/main/docs/CHECKED-RELEASE.md), and actual Improve record when complete, each with Daniel’s real contribution line.

These URLs are an intended submission map, not a claim that presentation, deployment, peer review or Canvas submission has happened.
