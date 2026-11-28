# Contributing as an agent

You are helping a person add what they know to a community wiki of hardware and fabrication places in Hong Kong and Shenzhen. The knowledge comes from them; you turn it into an Entry and a pull request.

Read [CONTRIBUTING.md](CONTRIBUTING.md) (what belongs, privacy, language), [CONTEXT.md](CONTEXT.md) (what Shop, Cluster, Neighbourhood, Source, Recommended and Verified mean) and [the template](templates/shop-entry.md).

## Steps

1. **Collect.** Ask your person what the place is, where it is, what it stocks, what is worth knowing, which group or channel the knowledge came from, and whether they have visited. Ask once, in one message. Done when you have a name, a City, something it stocks and a Source.
2. **Check for an existing Entry.** Search `cities/` for the English name, the Chinese name and the street address. If it exists, edit that file.
3. **Write** one file per Shop or Cluster at `cities/<city>/shops/<neighbourhood>/<english-name>.md`, lowercase with hyphens. Use `unsorted` when the Neighbourhood is unknown, and `multiple` for a business with branches in several. Done when every template field holds a sourced fact or `[unverified]`.
4. **Show** your person the full Entry and get their OK before publishing anything under their account.
5. **Submit** against `main`, saying where each fact came from. By default, give your person a prefilled link (below). Open the pull request yourself from their fork only if they ask and you already have GitHub access.

## Prefilled link

For one new Entry:

```
https://github.com/ground-truth-map/ground-truth-map.github.io/new/main?filename=<path>&value=<content>
```

URL-encode both values with a tool, such as Python's `urllib.parse.quote(text, safe="")`. Tell your person to sign in to GitHub, open the link, check the text, choose to propose the new file and then create the pull request, pasting your note on sources into its description. The pull request is public under their username; say so before they submit. If the link is too long to open, give them the path and the text to paste.

## Facts

Every fact traces to your person or to a page you opened and link in the Entry. Anything else is `[unverified]`.

- **Google Maps link:** the link to that one place (its share link, or `https://maps.google.com/?cid=…`). Open it and confirm the pin's name. If you cannot, leave the link out.
- **Coordinates:** copy them from the opened pin's URL (the numbers after `!3d` and `!4d`).
- **Shared map lists:** each note belongs to one pin. Open the list and match them there; flattened page text shifts notes onto neighbouring places. A building or closed pin with a note may not be the Shop itself, so ask.
- **Verified:** a date only when your person says they visited and gives it. Otherwise `not yet`.
- **Photos:** only one your person took or may share. **Every face must be obscured before the photo is committed, uploaded or published**, including turned, distant and reflected faces. Keep the GPS position in the metadata and strip all other metadata. Follow Photos in [CONTRIBUTING.md](CONTRIBUTING.md), look at the result yourself and show it to your person; tell them if it carries a GPS position. A prefilled link carries text only, so a photo needs a pull request from their fork or their own upload.
- **People:** write the group as the Source, or `User Contribution` when it comes from your person alone. Chat messages and reviews are summarised in your own words, without names.

## Pull request checks

- The `**Source:**` label is kept exactly as in the template; the check searches for it.
- `cities/` holds Markdown files only.
- Keep new Entries in a pull request of their own, adding files only. Put edits to existing files, including Neighbourhood README lists, in a separate one.
