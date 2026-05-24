# AI_REFLECTION.md

During this exercise, I used Claude Code as a coding assistant to help scaffold the project, suggest implementation steps, and review the test strategy. It was useful for accelerating repetitive work, but I reviewed its suggestions carefully against the problem statement, the historical football rules, and the expected output.

One point where I disagreed with Claude was team-name handling. Claude initially suggested standardizing all team names with an `FC` suffix. I decided not to do that because it could introduce incorrect data: not every club name in the dataset uses `FC`, and that naming is part of the source data. Instead, the parser preserves team names exactly as provided. The only cleanup decision I made was to validate blank names using `strip()`, so accidental leading or trailing whitespace would not allow empty values through.

I also made several decisions that shaped the final solution. I chose Python instead of Scala because it made it easier to build a small, testable command-line tool with no runtime dependencies. I expanded the test suite beyond the initial suggestions.

In addition, I added utility scripts to export Claude Code history into the `ai/` folder and verify the mandatory submission artifacts. This helped ensure that the project complied not only with the functional requirements, but also with the AI collaboration requirements.

Overall, using AI agents was helpful, but only as a tool. The important part was having enough context about the problem and the expected result to guide the AI, reject incorrect suggestions, and validate the final behavior through tests.