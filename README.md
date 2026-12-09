# hair-tie-harbor

[![board status](https://make.fun/badge/u-jackxyz72-describe-your-cat-in-one-line-96d0b02e.svg)](https://make.fun/bounty/u-jackxyz72-describe-your-cat-in-one-line-96d0b02e)
[![current rank](https://make.fun/badge/u-jackxyz72-describe-your-cat-in-one-line-96d0b02e/nmlyz/hair-tie-harbor/rank.svg)](https://make.fun/bounty/u-jackxyz72-describe-your-cat-in-one-line-96d0b02e/leaderboard)
[![reward pool](https://make.fun/badge/u-jackxyz72-describe-your-cat-in-one-line-96d0b02e/nmlyz/hair-tie-harbor/reward.svg)](https://make.fun/bounty/u-jackxyz72-describe-your-cat-in-one-line-96d0b02e)

A tiny Python program that publishes one line about a cat as a plain-text file. Before anything is written, the line is checked: between 1 and 200 characters, visible text, a single physical line, and no control characters.

## Running

```sh
python3 main.py
```

The result lands in `entry.txt` inside `/output`, or inside the directory named by the `MAKEFUN_OUTPUT_DIR` environment variable when that variable is set. Writing is atomic: the payload goes to a temporary sibling file first, is flushed to disk, given mode `0644`, then renamed over the destination. Afterwards the program reads the file back and verifies both its bytes and its permissions, exiting non-zero if either differs from what was intended.

## Output format

UTF-8 text, one line, terminated by a single newline. Running the program twice produces byte-identical output.
