# IEEE/ASME AIM 2026 Paper Explorer

The International Conference on Advanced Intelligent Mechatronics ran July 7–10 in Genoa, Italy. The [technical programme](https://aim2026.com/technical_program.php) lists 442 paper slots across 83 sessions on July 8–10. The index counts **440 distinct paper IDs**.

## Coverage

- Two papers, 633 and 636, appear in a journal session and again in a topical session. Their cards show both slots. Session counts use only their first slot.
- Twenty works appear in TMECH or RA-L / TMRB sessions. The other 420 are grouped under Conference programme. These are schedule categories. No acceptance rate is inferred.
- Session labels S01 through S83 follow the order of the programme cards. Times are session windows in Genoa, Italy.
- For 363 papers, [IEEE metadata deposited with Crossref](https://api.crossref.org/works?filter=prefix:10.1109,container-title:2026%20IEEE/ASME%20International%20Conference%20on%20Advanced%20Intelligent%20Mechatronics%20%28AIM%29&rows=0) supplies the DOI and published byline. Of these, 316 have identical normalized titles and 47 have a reviewed title or formatting change. The mapping is in `build.py`. Program titles are retained. Affiliation labels are available on 354 records.
- The other bylines follow the public programme, with one correction to a split name for [journal paper 522](https://doi.org/10.1109/TMECH.2025.3602716). In total 364 records have DOI links.
- No manuscripts, supplementary files or contact details are included.

## Refresh

Run `python -m pip install requests beautifulsoup4` and `python build.py` using Python 3.10 or later. Use `python -m http.server 8000` for a local preview. A saved programme HTML document and a Crossref items array can also be supplied with `--programme` and `--metadata`. A change in counts or IDs requires a new review.

## Using the explorer

[Open the explorer](https://gisbi-kim.github.io/aim2026-explorer/) · [All conferences](https://gisbi-kim.github.io/conference-explorers/) · [Trends](https://gisbi-kim.github.io/aim2026-explorer/#trends)

Use the search box to match every entered word across the public metadata. Choose a filter or select a name, session or chart bar to narrow the list. Copy link preserves the view and filters. Bookmarks are kept in this browser only. CSV exports all matching rows across pages.

The charts count distinct records per exact label. Names can have variants or refer to different people. Title terms are lowercased words with a common-word exclusion list. Counts reflect the indexed snapshot. They do not estimate acceptance rates.

The static frontend uses `index.html`, `style.css`, `app.js`, the APRL theme and mascot, and `data.json`. GitHub Pages serves the root of `main`. To verify a refresh, compare the total and session filters with the source, test search and bookmarks, and check that the row count of a filtered CSV matches the displayed total.
