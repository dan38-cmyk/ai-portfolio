# Final demo and Improve preparation · December 6, 2026

## Verified rollout follow-up

On December 6, AI verified that all four article routes on `https://dan38.duckdns.org` return the expected page content, and that the new RAG interface and evidence-only request work at `http://159.223.105.162`. [Six public rollout checks](evidence/review4-deployment.json) and [six hosted browser checks](evidence/review4-hosted-browser.json) passed. The browser checks include all four portfolio routes at 390px and the RAG source/evidence view. No paid model call was made, and these checks do not establish a new peer review or class presentation. The later shared release integrated the evidence desk and added vector retrieval; see the [current shared vector record](https://github.com/mtm5913/lecture-to-learning/blob/main/docs/VECTOR-RAG.md).

## Earlier Megan review · RAG research

Daniel obtained earlier feedback from Megan (GitHub user `mtm5913`), prepared with AI assistance, on the RAG research site. In [issue 1](https://github.com/dan38-cmyk/RAG-Research/issues/1), she identified duplicate navigation and suggested removing one list and checking desktop and mobile. AI removed the right-side list and rechecked the retained links at desktop and narrow widths. In [issue 2](https://github.com/dan38-cmyk/RAG-Research/issues/2), she requested documented source verification and correction of an outdated status. Daniel confirmed the PostgreSQL WHERE/HAVING explanation against the tutorial; AI updated the record and rebuilt the site. The [peer-review record](https://github.com/dan38-cmyk/RAG-Research/blob/main/PEER-REVIEW.md) describes the changes and AI-run recheck. Daniel subsequently reported that he decided to adjust things, obtained another review, and was told it was all good. The linked record does not independently document that follow-up or its specific test. This earlier research-site review does not establish a review of the current portfolio, RAG app, or group component.

## Daniel's reported assistant testing

Daniel reports extensive testing reviewed together with a classmate. When he asked the portfolio assistant what courses he currently takes, he reports that it listed all six courses. When he asked the fictional-company assistant who had the least sales, he reports that it answered Bob. The classmate's identity for these tests, the exact output text, and any problem, change or repeated question were not supplied. These reports are not an independently recorded transcript or evidence of a group lecture-system retrieval benchmark. The portfolio data lists six Fall 2026 courses. An AI sum of the current local company data gives Bob Miller 194 units, Maya Chen 240, and Jordan Lee 203 across the recorded sales rows, consistent with Bob having the fewest total units in that dataset.

## Reported group peer feedback

Daniel reports that Kushal Patel, a classmate from IT490, reviewed the group content system with Megan. According to Daniel, Kushal liked seeing the lecture-based citation project that the professor had mentioned in class come to life. Daniel also reported a positive impression of the RAG; that impression is not a technical guarantee. The current shared repository documents vector retrieval and model-generated drafts; the older release used exact extracts. The review date and specific test were not supplied.

Daniel supplied this detailed feedback from Kushal:

1. Lead the README with the product and its audience, a screenshot or GIF, one-command quickstart, architecture sketch and tests; move historical release, Plan and personal-check material into linked documentation.
2. Move course submission paperwork into `docs/submissions/` and add a license.
3. Update the repository About description from “Plan stage” and add relevant topics.
4. Make Daniel's contribution visible through appropriate authorship, repository, PR or issue links.
5. Add a labeled evaluation with expected passages, recall at a stated cutoff, observed failures and changes, and cases that should return insufficient evidence.
6. Replace the date-and-slug runtime name with a readable version or Git SHA.
7. Check for an environment example, exposed keys in history, rate or spend limits, and a privacy note for lecture text sent to a third-party provider.

These are reviewer requests, not evidence that the items were implemented or retested. The feedback references `search-placeholder-2026-12-07`; verify the reviewed revision before applying it to the earlier checked release. Do not invent failures, rewrite authorship history, select a license without the owners' decision, or claim a security audit was completed.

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
- Record any remaining peer tasks, specific issues, changes and retries in the appropriate individual/shared records; the group feedback reported above has limited detail.
- Update the existing hosted portfolio/RAG service from the reviewed code, then verify the new routes/interface. Do not change the proxy, calculator, domain or unrelated services.
- Rehearse explaining target reader, source trace, chosen baseline versus vector/graph alternatives, check results, AI help and limits.
- Demo during class December 8 or 10, complete by December 10 at 2:20 p.m. Eastern. Submit the two Final URL entries by that time; Individual Improve is due December 10, 11:59 p.m.; group Build/Checked release/Improve evidence is due December 11, 11:59 p.m.

## Canvas link map · use only after deployment verification

- Individual Final URL: `https://dan38.duckdns.org/projects`.
- Group Final URL: `https://dan38.duckdns.org/projects/lecture-to-learning`.
- Individual Improve text: headings **1. Portfolio + career research** and **2. RAG app + technical research**, linking to each current article/record and the actual issue/fix/retry evidence.
- Group reviews: direct shared-record [Build](https://github.com/mtm5913/lecture-to-learning/blob/main/docs/BUILD.md), [Checked release](https://github.com/mtm5913/lecture-to-learning/blob/main/docs/CHECKED-RELEASE.md), and actual Improve record when complete, each with Daniel’s real contribution line.

These URLs are an intended submission map, not a claim that presentation or Canvas submission has happened.
