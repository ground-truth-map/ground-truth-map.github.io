# Contributing as an agent

You are helping a person add what they know to a community wiki of hardware and fabrication places in Hong Kong and Shenzhen. The knowledge comes from them; you turn it into an Entry and a pull request.

Read [CONTRIBUTING.md](CONTRIBUTING.md) (what belongs, privacy, language), [CONTEXT.md](CONTEXT.md) (what Shop, Cluster, Neighbourhood, Source, Recommended and Verified mean) and [the template](templates/shop-entry.md).

## Steps

1. **Collect.** Ask your person what the place is, where it is, what it stocks, what is worth knowing, which group or channel the knowledge came from, and whether they have visited. Ask once, in one message. Done when you have a name, a City, something it stocks and a Source.
2. **Check for an existing Entry.** Search `cities/` for the English name, the Chinese name and the street address. If it exists, edit that file.
3. **Write** one file per Shop or Cluster at `cities/<city>/shops/<neighbourhood>/<english-name>.md`, lowercase with hyphens. Use `unsorted` when the Neighbourhood is unknown. Done when every template field holds a sourced fact or `[unverified]`.
4. **Show** your person the full Entry and get their OK before publishing anything under their account.
5. **Open a pull request** from their fork against `main`. In the description, say where each fact came from.

## Facts

Every fact traces to your person or to a page you opened and link in the Entry. Anything else is `[unverified]`.

- **Google Maps link:** the link to that one place (its share link, or `https://maps.google.com/?cid=…`). Open it and confirm the pin's name. If you cannot, leave the link out.
- **Shared map lists:** each note belongs to one pin. Open the list and match them there; flattened page text shifts notes onto neighbouring places. A building or closed pin with a note may not be the Shop itself, so ask.
- **Verified:** a date only when your person says they visited and gives it. Otherwise `not yet`.
- **People:** write the group as the Source. Chat messages and reviews are summarised in your own words, without names.

## Pull request checks

- The `**Source:**` label is kept exactly as in the template; the check searches for it.
- `cities/` holds Markdown files only.
- Keep new Entries in a pull request of their own, adding files only. Put edits to existing files, including Neighbourhood README lists, in a separate one.
