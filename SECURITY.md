# Security policy

This policy covers **bugs in ArchHunter itself**. It does not cover findings on
third-party targets you analyse with ArchHunter — report those to the program that
owns the target.

## Supported versions

The `main` branch is the supported version. There are no tagged releases yet.

## Report a vulnerability

Do **not** open a public issue for a security problem.

Use GitHub private reporting:
<https://github.com/3bkader-gpt/ArchHunter/security/advisories/new>

Include:

* The commit you tested.
* Your OS, Go version and Python version.
* Steps to reproduce.
* The impact you expect.
* A patch idea if you have one.

If private reporting is not available to you, open an issue that says only
"security report — please contact me", with no details. I will reply with a private
channel.

## What to expect

* A reply within 7 days.
* A fix window agreed with you.
* Credit in the advisory, unless you ask me not to have it.
* This is a volunteer research project. Please allow reasonable time before
  disclosure.

## In scope

* A path that makes the engine read or write outside its `-input` and `-output`
  paths.
* A crash or unbounded resource use from a crafted signal file.
* A gRPC worker endpoint that accepts a request it should reject, or that lets a
  remote peer run code.
* Secret material written into DFD or hypothesis output.
* A prompt-injection path that makes a worker act outside its task.

## Out of scope

* Findings on third-party bug bounty targets.
* High hypothesis volume or low-precision ranking — those are quality issues, not
  security issues.
* Running the engine against a target without permission.
* Reports from an automated scanner with no manual validation.

## Operator guidance

* Run the engine on data you own. Signal files can contain cookies and
  authorization headers; keep `outputs/` out of version control.
* Bind gRPC workers to localhost unless you have a specific reason not to.
* Keep `testdata/` synthetic. Do not commit real recon output.
