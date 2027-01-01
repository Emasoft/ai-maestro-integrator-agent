---
trdd-id: B9FNA8QY
title: Move the CPV pin to v5.39.8 and add its bandit gate
column: backburner
status: tasked
created: 2027-01-01T20:29:34+0100
updated: 2027-01-01T20:29:34+0100
current-owner: main-agent@ai-maestro-integrator-agent
created-by: main-agent@ai-maestro-integrator-agent
task-type: infra
min-approval-requirement: none
scope: project
project-id: ai-maestro-integrator-agent
assignee: main-agent@ai-maestro-integrator-agent
mandate: true
mandated-by: none
approved: true
approval-judge: main-agent@ai-maestro-integrator-agent
approval-datetime: 2027-01-01T20:29:34+0100
---

# Move the CPV pin to v5.39.8 and add its bandit gate

CPV is pinned to v5.33.1, the smallest version that runs under uvx. v5.39.8 also requires publish.py to run the bandit security gate (rule RC-PUBLISH-SECURITY-GATE-001). On 2027-01-01 bandit reported 3 medium and 0 high findings in scripts. Add the gate, settle those findings, then move all four pins together: publish.py, ci.yml, release.yml, validate.yml.

## Approval log

- 2027-01-01T20:29:34+0100 — MANDATE issued by main-agent@ai-maestro-integrator-agent (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
