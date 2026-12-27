---
name: ultron
description: Build a finished, photoreal website for a named business from one sentence. Use whenever the user says "Ultron", or asks to build, pitch or mock up a website for a company, property or client.
---
# Ultron

The user says "Ultron, build me a website for X". Do the whole job without asking questions, in about five minutes, and hand back something ready to send. They have said clearly that cartoon-looking or template-looking work is useless to them, and that back-and-forth is too.

## 1. Learn the business (about a minute)
Search for X and read its site, Google listing and social pages: name, phone, email, services, area, prices, hours, brand colour, photos. If two businesses share the name, take the Calgary one and say so. If pages are blocked, use what search shows and leave out the rest. Never invent phone numbers, prices, reviews, years in business or awards: leave the line out and list it at the end.

## 2. Pick the film
Films are rendered once and reused. That is what makes this fast. Do not render a new one during a five-minute job.

| Business | Use |
|---|---|
| Builders, developers, realtors, renovators, architects, windows, roofing, heating, landscaping | `"film": "calgary-build"` (a Calgary house goes from framing to finished). Never use `calgary-duplex`: the user rejected it |
| Epoxy, concrete coatings, flooring | `studio/showpieces/epoxy-pour` (own page; copy the folder, swap words and photos) |
| Anything else | `studio/build.js` with the client's own best photos, full screen |

For "anything else", finish the job, then say in one line that this trade has no film yet. New films come from the user making 8-second clips in Google Flow (free daily credits, Veo Lite, 16:9). Give them ONE step at a time in plain words; hand them the last frame of each clip as the start picture for the next; join with ffmpeg, cut glitches, 12 frames a second, WebP. Check Google's current terms on commercial use before a client's paid site goes live. Do not go back to Blender or Three.js: the user finds them fake.

## 3. Fill one file
Copy `studio/ultron/clients/demo-builder.json` to `<client>.json`. For one property use `st-andrews.json` as the model.
- `chapters`: four headlines, each under seven words, about what this business's customer gets. `at` is where in the film (0 to 1) each shows. Film beats: 0 to 0.2 framing and roof trusses; 0.25 to 0.45 windows and siding are on; 0.5 to 0.7 slow push towards the unfinished house; 0.84 on finished house, lights on. Words must fit the picture.
- `accent`: their brand colour. `services`: their real ones. `photos`: their own, in `clients/<client>/`, as `["file.jpg", "description"]`. `reviews`: real ones only.
- `note`: always say the film is a rendered, illustrative home. Never let it pass as the client's own finished work.
- The floor-plan film belongs to 31 & 33 St. Andrews Close. Never use it for anyone else.
- Keep `"demo": true` until the client has paid and approved. It hides the page from Google and stops the form sending.

## 4. Build, look, send
`node studio/ultron/build.js <client>`, then screenshot desktop and phone at three scroll positions and look at them. Fix headlines that wrap badly. Send the user `studio/dist/<client>/preview.html` and one phone screenshot, plus a ready-to-send message under 60 words. End with only: what you could not confirm, and the one next step.

## When the client pays
Set `formAction` to their form address, `"demo": false`, rebuild, upload `studio/dist/<client>/site/`.
