# dataforseo-cost-optimizer

An agent skill that gets the same SEO data from [DataForSEO](https://dataforseo.com) for less money.
It teaches Claude Code and other agents that read `SKILL.md` files to batch, cache, pick cheaper endpoints and check the price before calling.

What usually burns credits:

- Google Ads keyword endpoints charge per request, so a call with 5 keywords costs the same $0.09 as one with 1,000.
- Below about 650 keywords, Labs keyword overview costs less than Google Ads search volume live.
- Since December 2026, Google organic SERP tasks check for poisoned results by default, which doubles the price of a 10-result call.
- SERP depth, search operators and AI Overview loading raise the price further.
- Live results get bought again because nobody saved them.

## Install

Claude Code:

```bash
git clone https://github.com/shoaibsanto/dataforseo-cost-optimizer
mkdir -p ~/.claude/skills
cp -r dataforseo-cost-optimizer/skills/dataforseo-cost-optimizer ~/.claude/skills/
```

Other agents: copy the `skills/dataforseo-cost-optimizer` folder into their skills directory.
In the Claude app, zip that folder and upload it as a skill.

Then ask for DataForSEO work as usual, or ask "why did my DataForSEO credits run out?".

## Helper script

Python 3, no dependencies. See [SKILL.md](skills/dataforseo-cost-optimizer/SKILL.md) for commands.

```bash
python3 -m unittest discover -s tests
```

## Limits

Prices were checked in December 2026 and can change. The script estimates the common SERP, keyword, Labs and backlink endpoints and refuses the rest unless told otherwise.
A skill guides an agent but cannot force it, so also set a daily spending limit in your DataForSEO dashboard.
How much you save depends on how you were calling the API before.

Not affiliated with DataForSEO.

## License

MIT
