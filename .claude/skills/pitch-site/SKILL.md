---
name: pitch-site
description: Build a finished website concept for a prospective client from their business name, website or Google listing, plus the outreach message to send with it. Use when the user wants to pitch, mock up or make a website for a local business.
---
# Pitch site

Input: a business name and city, and ideally their website, Instagram or Google listing. If only a name is given, search for it. Ask only if you cannot tell which business is meant. Work fast: the user wants something to send within minutes.

1. **Collect facts.** Read their site and listing: services, phone, email, address, hours, areas, prices, brand colour. If pages are unreachable, ask the user to paste the text. Note the two or three clearest problems with their current site (no phone number on mobile, slow, no quote form); check each one, never assume.
2. **Photos.** Save 4 to 10 of their own photos to `studio/clients/<slug>/images/`, longest side at most 1800px, and look at them. Best one is `hero`. No good photos: leave `hero` out; every look has a version without one. Never pass off stock or AI photos as their work.
3. **Write `studio/clients/<slug>/site.json`.** Copy the nearest existing client. Leave out any section you have no facts for.
   - Headline: under 8 words, about what their customer gets. Not "Welcome to", "#1", "Your trusted".
   - Every claim, number and price comes from them. `reviews` only with real text and its source. Never invent.
   - `estimator` only when they publish prices or the user supplies them. It is the strongest selling feature, so look for it.
   - `beforeAfter` needs two photos of the same place from the same angle.
   - `colour`: their brand colour. Readable text is worked out automatically.
   - `look`: `showroom` (visual trades), `neighbour` (friendly local services), `ledger` (professional services).
4. **Build and check.** `node studio/build.js <slug> --look all && node studio/shots.js <slug>`. Look at the desktop and phone screenshots. Fix bad crops (`hero.position`), long headlines and anything flagged. Set `look` to the best one and rebuild without `--look`, then run shots again.
5. **Hand over.** Send the user the preview HTML and the phone and desktop screenshots, and the outreach message in your reply. List anything you could not confirm. Do not publish it or contact the business yourself.

## Showpiece: the opening that wins the pitch
The template looks alone are not enough; the user wants to stand apart from other AI-built sites. For a pitch worth winning, build a showpiece opening, using `studio/showpieces/epoxy-pour/` as the quality bar and technical starting point (one WebGL shader driven by scroll, no libraries).
- Take the idea from the trade's own material or moment, and let the visitor do it: pour the epoxy, wipe the glass clean, peel the car wrap, light the room. If the same effect would suit another trade, find a better idea.
- Their real photos arrive through that same material, not through a fade.
- Few words, very large. Phone number and quote button always reachable.
- Keep the fallbacks: resolution drops on slow devices, plain photos for reduced motion or no WebGL.
- Take screenshots at several scroll positions, desktop and phone, and look at them. Rework until the material is convincing. `node studio/showpieces/bundle.js <name>` makes one file to send.
- Same trade again: reuse the showpiece with the new client's photos, colours and words, but never sell the same one to two competitors in a city.

**Builders and renovators:** use `studio/showpieces/house-build/` (real 3D, one JSON file per client, see its README). Fill the client file from their public site yourself and ask the user nothing you can find; the goal is no back-and-forth with the client beyond the README's single message.

## Outreach message
Under 90 words, plain, in the user's voice. One specific true thing about their business, one checked problem with the current site, the screenshot, a link, one easy question. Mention that it is a concept. No flattery, no fake urgency. For email, end with the user's real name, mailing address, contact details and "Reply 'no thanks' and I won't write again". Canada's anti-spam law (CASL) covers a first commercial email or text: in general only write to a business address they publish themselves without a "no solicitation" note, about something relevant to that business.

## When they say yes
Get their permission for photos and text, confirm every fact, set `formAction` (a Formspree or similar form they own), `siteUrl` and `"live": true`, rebuild, and upload `studio/dist/<slug>/site/`. That removes the concept notice, turns the form on and lets search engines in.

## New looks
A look is one CSS file in `studio/looks/` plus a font line in `FONTS` in `build.js`. When the user has pitched several businesses in one trade, suggest a look for that trade.
