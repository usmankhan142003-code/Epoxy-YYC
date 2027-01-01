# Pitch studio

In Claude Code: `/pitch-site Business Name, Calgary, theirwebsite.ca`

By hand:

1. Copy a folder in `clients/`, edit `site.json`, put photos in `images/`.
2. `node studio/build.js <client> --look all` makes the site in all three designs.
3. `node studio/shots.js <client>` checks them and takes screenshots.

Results are in `studio/dist/<client>/`: `preview-<look>.html` is one file to open or send, `site/` is the folder to upload. To share a link, drag `site/` onto app.netlify.com/drop.

Until `"live": true` is set, the page carries a concept notice, stays out of Google and its form sends nothing.
