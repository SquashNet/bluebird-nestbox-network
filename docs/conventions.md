# Rules for this repo

The three that matter most: never invent a result, say whether a thing ran on a real Pi, and never commit private data.

## Facts

- Never invent a result, a date or a number. A gap goes in the [open questions](open-questions.md).
- Say how a number was found: measured, computed, or read in a source with a link.
- Keep three things apart: **on a Pi** (a real Raspberry Pi did it), **tested** (automated tests, a virtual Pi or a simulator) and **planned** (not started).

## Writing

- Short sentences and plain words. Explain a technical word where it first appears. No long dashes.
- Dates are in New York time.
- Box numbers were reused, so name a box by its number and year where it matters, such as box 3 (2025).
- Everybody's work carries their name: the first name and the first letter of the last name, such as Koray K.

## A new test result

1. Name the file `YYYY-MM-DD-what-was-tested.md` and put it in [results](results/).
2. Use the same parts as the other pages: question, answer, setup, results, what it means, raw output.
3. Stay under about 300 words before the raw output. Copy error messages word for word.
4. Add a row to the [list of results](results/README.md).

## Scripts

A fix to a script gets its own commit and a [test](../tests/README.md).

## Never commit

- MAC addresses (hardware addresses), also of access points. Write AP-1, AP-2 or the name of the Pi.
- Passwords, keys, tokens, ntfy topics (the secret names for the remote commands), rclone sign-ins (for the cloud account), student IDs and private email addresses. The shared login password is written `<shared default password>`.
- Video, raw logs and result archives.

The [.gitignore](../.gitignore) blocks the common cases. Check by hand too. The [field notes](field-notes.md) stay in Koray's own words, and the files in [reference](../reference/) stay as we got them.
