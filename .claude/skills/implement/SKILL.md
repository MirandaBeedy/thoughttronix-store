---
name: implement
description: Implement one approved phase from a PRD and plan using feedback loops.
argument-hint: "@prd/<feature>.md @plans/<feature>.md implement phase <N>"
disable-model-invocation: true
---

# Implement

## 1. Understand the Phase

Read the referenced PRD and plan. Explore the codebase to understand the relevant files,
patterns, and conventions. If the request does not identify a phase, ask which one.

Implement only that phase. Do not begin the next one.

## 2. Implement the Phase

Invoke the /tdd skill and follow its instructions, stopping for user approval at the required checkpoints.
Implement and test the remaining acceptance criteria using the project's normal development process.

## 3. Run Feedback Loops

Run the project's formatter, linter, full test suite, and any additional applicable feedback loops.
Correct any failures and repeat the checks until they pass.

## 4. Manual Verification

Answer the question: How do I verify this phase or feature manually in the browser?
Provide instructions based on the phase's acceptance criteria and wait for the user to confirm that manual verification passed.
If problems are identified, correct them, repeat the affected feedback loops, and request verification again.

## 5. Finish the Phase

After the user approves the phase, update PROMPTS.md using the format specified in that file and allow the user to review the entry.
Commit the completed phase and push the commit to GitHub.
