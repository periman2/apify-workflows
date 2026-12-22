# Apify workflows for screenshots, EU job feeds and domain research

Check a mobile layout after a release, build a short hiring feed or compare domains using open data. These examples come from Mr Script, the developer of the three paid Apify Actors. Preview requests and estimated charges locally for free.

**Start in your browser.** [Download the examples ZIP](https://github.com/periman2/apify-workflows/archive/refs/heads/main.zip), extract it and open `index.html`. Pick an example, change the settings, then copy the JSON into the matching Actor. Previewing requires no account, token or network access. The examples below also work with Python 3.9+ and its standard library.

| Task | Local input | Event charges for the example | Related example on Apify |
| --- | --- | --- | --- |
| Check a mobile page twice | [screenshots.json](examples/screenshots.json) | $0.003 first capture, $0.004 repeat with comparison | [Monitor a pricing page](https://apify.com/mr_script/website-screenshot-monitor/examples/monitor-competitor-pricing-page) |
| Search German and Dutch hiring feeds | [jobs.json](examples/jobs.json) | Up to $0.030 for ten jobs | [German data engineering roles](https://apify.com/mr_script/career-site-jobs-feed/examples/data-engineer-jobs-germany) |
| Compare three domains | [domains.json](examples/domains.json) | Up to $0.003 | [Compare authority and popularity](https://apify.com/mr_script/domain-authority-checker/examples/compare-competitors-domain-authority) |

## 1. See which part of a mobile page changed

Use [Website Screenshot & Change Monitor](https://apify.com/mr_script/website-screenshot-monitor). Replace example.com with a public page you manage. For a reproducible test, capture your staging page, change the text in the first screen and run the same input again.

- Keep the URL, viewport and monitor name fixed. The first run creates a baseline.
- On the next run inspect `comparison.changed` and `comparison.diffPixels`. Open `comparison.diffImageUrl` when available. Skip alerts for baselines and unchanged pages. Handle any row containing `error` separately.
- If a clock changes on every capture, add `"hideSelectors": [".clock"]` using the relevant selector on your site. Create a new monitor name when you change the test layout.

The configured minimum is 100 changed pixels. A valid comparison costs $0.001 even when nothing changed.

## 2. Find data engineering jobs published in the last two weeks

Use [Career Site Jobs Feed](https://apify.com/mr_script/career-site-jobs-feed) with the jobs input. It searches employer feeds such as Greenhouse and Personio for either title. Keep `id`, `title`, `company`, `countries` and `applyUrl`. Use the stable ID when merging rows into an existing sheet.

Add `"onlyWithSalary": true` to focus on disclosed pay. Compare `salary.minEurPerYear` and `salary.maxEurPerYear` when present. A salary range can cross a threshold without guaranteeing the upper amount. Try a longer date window if the list is empty. The index refreshes in batches, so verify a vacancy on its application page.

## 3. Find sites whose popularity differs from link authority

Use [Domain Authority & Popularity Checker](https://apify.com/mr_script/domain-authority-checker). The open-data score comes from Common Crawl. It is different from Moz DA and Ahrefs DR. Higher scores indicate more link authority. A smaller Tranco rank indicates greater popularity. Treat a missing rank as unknown.

For example, a domain scoring 72 with rank 84,500 has higher link authority but lower popularity than a domain scoring 55 with rank 3,400. These are illustrative values. Try sorting your results by each measure. Set `includeRegistration` to true if you also want domain age from registry data.

## Python quick start

From the repository folder, preview the exact JSON request offline.

```sh
python3 preview.py screenshots
python3 preview.py jobs
python3 preview.py domains
python3 -m unittest -v
```

For a live request, supply your own Apify token through the `APIFY_TOKEN` environment variable in your local shell. Never paste the token into the HTML page, example JSON or repository. Review current prices first. These commands start paid runs only when you include `--live`.

```sh
python3 preview.py jobs --live > jobs-output.json
python3 preview.py domains --live > domains-output.json
python3 preview.py screenshots --input examples/screenshots.json --live > capture-output.json
```

Each request sets `maxTotalChargeUsd=0.05`. Large inputs can stop early at that limit. The synchronous API can time out while work continues. Check your Apify run history before retrying. Avoid entering sensitive URLs or personal data. Output files can include links to stored captures.

The offline tests use simulated responses. See the [Apify API reference](https://docs.apify.com/api/v2) for authentication and [event billing](https://docs.apify.com/actors/monetize/pay-per-event) for spending controls.

## n8n template · mobile page change check

[Download the workflow JSON](https://raw.githubusercontent.com/periman2/apify-workflows/main/n8n/mobile-change.json) and use [Import from File](https://docs.n8n.io/workflows/export-import/) in n8n. The workflow is inactive and manual. It has no credentials, schedule or notification destination.

1. In **Capture mobile page**, choose a saved Header Auth credential with the name `Authorization` and value `Bearer YOUR_APIFY_TOKEN`. Store the real value only in the credential manager.
2. Replace the example URL in the request body with a public page you manage. Keep the viewport, URL and monitor name stable.
3. Execute once to establish a baseline. Each manual run uses Apify credits. Change a visible element on the page and execute again. Check the last node for `status`, `changedPixels` and `diffImage`.
4. To add notifications, connect your own If node and allow only `notify` equal to boolean true. Review errors separately. Avoid forwarding private screenshot URLs to public channels.

Run `node test-workflow.mjs` with Node.js 18+ to check wiring and sample decisions offline. This template has been checked against simulated data. Live n8n execution is unverified.
