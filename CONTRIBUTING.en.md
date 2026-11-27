# Contributing to the Gyeongju Digital Twin

[한국어](CONTRIBUTING.md) · [Open the issue chooser](https://github.com/hslcrb/gyeongju-digital-twin/issues/new/choose)

## What we accept

People who already have access to this private repository can submit **place requests, bug reports, and feedback** through GitHub Issues. Intake has no closing date; submitting an issue does not guarantee acceptance or a response by a particular date. Korean and English are both welcome. We do not currently accept external code contributions through pull requests. This guide does not grant repository or production access.

| What are you reporting? | Which form should you choose? | What is required? |
| --- | --- | --- |
| A missing or incomplete place, facility, road, or natural feature | [Place or facility request](https://github.com/hslcrb/gyeongju-digital-twin/issues/new?template=01-place-request.yml) | Place name, a public map location, and the scope you want covered |
| A visual defect, collision, slow interaction, or usability or documentation issue | [Bug report or feedback](https://github.com/hslcrb/gyeongju-digital-twin/issues/new?template=02-feedback.yml) | An area and a description of what happens and what you expect |

1. [Search existing issues](https://github.com/hslcrb/gyeongju-digital-twin/issues) by place or symptom. If the issue already exists, add new evidence or reproduction details there.
2. Put one place or problem in each issue. If a screenshot does not identify the place, add the non-sensitive `?place=…` value, the direction the camera faced, and the last button you selected.
3. For a bug, include the steps, expected and observed behavior, device, operating system, browser, viewport and day/night settings where known. For a slowdown, say which route triggers it, whether it occurs on the first or a repeat visit, and which settings you used. Only share recordings you are allowed to share.
4. Link to the operator's notice, an official map, or a public photograph where it helps. Add the date and say what the source actually shows. Mark unverified measurements, layouts, or water depths as unknown. For example: “Two white edge lines diverge when I look down this ramp at Donggyeongju Toll Plaza. They should follow the same road edge.”

Do not include tokenized URLs, credentials, login screens, identifying details, or non-public interiors or access instructions. Link to external photographs and maps unless you have permission to redistribute them. See the [source register](docs/SOURCES.ko.md) for dataset-specific terms. This guide does not establish a blanket license.

## After submission

Maintainers review duplicates, sources, and reproduction steps before deciding the scope. A report can remain open or on hold while evidence is missing. For implemented changes, maintainers record evidence, exceptions, and test results in the relevant issue or pull request. **A merge, a passing test, and a production deployment are separate events.** A change is reported as live only after its production revision is verified.

## For repository maintainers

Use the [internal PR template](.github/PULL_REQUEST_TEMPLATE.md). Keep each change focused and state what should stay intact around a road, building, or terrain patch.

- Record results from `npm ci`, `npm test`, and `npm run build` in the project's Node environment. If relevant, exercise the missing-input, stale-input, and out-of-order loading paths.
- Link to an editable Blender source, the GLB, and regeneration or validation steps where applicable. Distinguish observations, surveyed measurements, and visual approximations. Use the same camera for comparisons or give measurements another maintainer can reproduce.
- When measuring performance, record the device, browser, viewport and fixed route. Draw calls, transfer size, parsing time, and frame rate measure different things.
- If a change needs production verification, record its deployment status and how to revert. New permissions, a GitHub Actions workflow, and a visibility change are not part of this process.

[Development log](docs/DEVLOG.en.md) · [World architecture and review notes (Korean)](docs/WORLD-ARCHITECTURE-AND-REVIEW.ko.md)
