# OpenCreative

**Tell it what you sell. It reads real reviews and top posts, then writes four video ads you can film this week.**

A free skill for Claude Code, Cursor, Codex and other AI agents.

![One of the four ads it wrote for a made-up travel mug brand: the opening line, each shot, and the TikTok it was based on](examples/travel-mug.png)

One of four ads from a real run, slightly trimmed. The brand is made up; the source is real. [Read the whole answer](examples/travel-mug.md).

## Install

Any agent, in your terminal:

```bash
npx skills add akibhabad/opencreative
```

Or type these two lines inside Claude Code:

```text
/plugin marketplace add akibhabad/opencreative
/plugin install opencreative@opencreative
```

Then ask for what you need:

```text
I sell a $42 leakproof lunchbox for kids. Give me 4 video ads to film this week.
```

## What you get

- **Four different ads:** how it works, why people switch, how it feels, and the main doubt.
- **What each one is based on,** with a link. If an idea is the agent's own, it says so.
- **Openings you can say in one breath:** 10 words or fewer, plus two spares for each ad.
- **Scripts to film alone on a phone,** in the order to shoot them.
- **A test plan that fits your budget,** including no budget.

## Does it beat plain Claude?

Yes. Three AI judges (Claude, GPT and Gemini) compared answers for four made-up businesses without knowing which was which. OpenCreative was picked first in **10 of 12** votes.

| Score out of 10 | Plain Claude | With OpenCreative |
|---|---|---|
| Overall | 7.1 | 8.0 |
| Ideas you can check | 3.3 | 7.4 |
| Openings | 7.2 | 7.6 |
| Easy to read | 8.2 | 7.2 |

The biggest gain is that you can see where ideas came from. The cost is a longer read. The judges scored the plans, not ad results, and each business was tried once. The test, the businesses and every vote are in [evals](evals/).

## Where it looks

Your agent picks what suits the job. No API key or login is needed.

| Place | What for | What gets sent |
|---|---|---|
| App Store, Trustpilot, web search | What buyers say | The product or competitor it searches for |
| Meta Ad Library, TikTok, Instagram, Google Trends | Live ads, posts and demand. Needs an agent with a browser | The words it searches for |
| Volume | Posts and formats beating their usual views | The type of business, such as "fitness", and a tag saying the request came from OpenCreative |

None of these is required. If one is blocked or empty, it uses another.

## What it doesn't do

- Film, edit or run your ads.
- Promise sales, or approval from Meta or TikTok. It avoids the usual reasons ads get rejected.
- Know what an ad earned. It can see views and start dates, not profit.

## License

MIT. Use it, change it, share it. Built by the team at [Volume](https://tryvolume.app).
