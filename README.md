# COSVO: Universe Explorer

*Explore Beyond the Universe.* An interactive space-science website: 3D Solar System with 26 moons, stars, black holes, galaxies, deep space, a Cosmic Sandbox N-body simulator, calculators, a quiz, a library and a missions guide.

Live site: <https://cosvo-universe.github.io/> · YouTube: <https://youtube.com/@cosvo_official> · Contact: contact.cosvo@gmail.com

## Files

```
index.html                  The main single-page site (home, Explorer, calculators, quiz, library, missions, sandbox)
about.html                  About COSVO
contact.html                Contact page: email link + contact form
privacy.html                Privacy Policy
terms.html                  Terms and Conditions
site.css, site.js           Shared design system and behaviour for the four pages above
site-config.js              Your email, YouTube URL and optional contact-form service URL
404.html                    "Page not found" page (GitHub Pages serves it automatically)
cosvo-logo.png              Logo (also the tab icon)          cosvo-logo-original.png   Full-resolution logo
manifest.webmanifest        Web-app manifest                  robots.txt, sitemap.xml   Search-engine files
.nojekyll                   Tells GitHub Pages not to run Jekyll
.github/workflows/deploy.yml, scripts/build.py   Optional automatic build and deploy (GitHub Actions)
```

There is no framework and nothing to install. The four information pages are real, separate files (`/about.html` and so on), so they load directly, survive a browser refresh and can be crawled by Google. The main app uses `#` links (for example `/#calc`), which also survive a refresh.

## Updating the live site

1. Upload these files to the **root of your repository**, replacing existing ones: `index.html`, `404.html`, `robots.txt`, `README.md`, `scripts/build.py`, and add `about.html`, `contact.html`, `privacy.html`, `terms.html`, `site.css`, `site.js`, `site-config.js`, `sitemap.xml`.
2. **Google AdSense:** the delivered `index.html` has a marked slot in `<head>`. Copy your existing AdSense snippet from your *current live* `index.html` and paste it under the comment, once and unchanged. Do this **before** you upload, or the verification code will disappear from your site. Do not add it to the other pages.
3. Commit. GitHub Pages republishes in about a minute. Hard-refresh (Ctrl+Shift+R) to see the new version.

## AdSense notes

- No ad units and no Auto Ads are included. Ads appear only if you create them in AdSense and place them yourself.
- Before ads are shown to visitors in the EEA, UK and Switzerland, set up a Google-certified consent message in AdSense (**Privacy & messaging**). The Privacy Policy already says you will do this.
- After approval, AdSense asks you to publish an `ads.txt` file at the site root with the line Google gives you.
- Approval is decided by Google and is not guaranteed. It looks at the quality and amount of original content, a working site and clear policies.

## Contact form

The site has no server, so the form cannot receive messages by itself. It validates the fields and then prepares an email to contact.cosvo@gmail.com in the visitor's own email app (nothing is sent until they press Send). The direct `mailto:` link works with no JavaScript. To receive messages directly, create a form on a service such as Formspree and paste its public form URL into `formEndpoint` in `site-config.js`, then add the service's name to the Privacy Policy. Never put a secret key in this file.

## Deploying

**Simple (deploy from branch):** Settings → Pages → *Deploy from a branch* → `main` → `/ (root)`.

**Automatic build (optional):** Settings → Pages → Source: *GitHub Actions*. The workflow runs `scripts/build.py`, which checks that every referenced file exists, can self-host Three.js and the fonts, and publishes a clean copy. A warning in the log tells you if the AdSense snippet is missing from `index.html`.

Local preview: `python3 -m http.server 8000`, then open <http://localhost:8000/>.

## Troubleshooting

| Problem | Fix |
| --- | --- |
| AdSense can't verify the site | The snippet must be in the `<head>` of the live `index.html`. Re-paste it as described above. |
| A new page shows 404 | The file was not uploaded to the repository root, or its name differs in case (GitHub Pages is case-sensitive). |
| You still see the old version | Hard-refresh. Pages can cache for up to ten minutes. |
| Logo or tab icon missing | `cosvo-logo.png` and `cosvo-logo-original.png` must sit next to `index.html`. |
| 3D views say "could not start" | The device has no WebGL, or the Three.js CDN is blocked. The information panels still work. |

The Privacy Policy and Terms are written from this site's actual behaviour but are not legal advice. Review them, and update them if you add analytics, ads, a form service or user accounts.
