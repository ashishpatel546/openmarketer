# Security

OpenMarketer is a set of instructions and small Python scripts that run inside your own agent, on your own machine. It has no server and collects nothing.

## What to report

- A skill or script that could leak data: secrets written to the workspace, client data sent somewhere the user didn't ask for, or one client's files read while working on another.
- A way for fetched web content (a page, a review, a competitor's site) to make the agent follow instructions hidden in it.
- A script bug that fetches private network addresses, follows redirects it shouldn't, or runs code from the data it reads.

## How to report

Use GitHub's private vulnerability reporting: the **Security** tab of this repository, then **Report a vulnerability**. Please don't open a public issue for these. You'll get a reply within a week.

Out-of-date rules, prices or platform limits are not security issues: open a normal issue for those.
