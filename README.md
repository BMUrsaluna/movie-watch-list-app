# movie-watch-list-app

Movie night picker: a movie watch list that picks something at random and keeps a catalog of what you've watched, with dates, notes and quarter-star ratings.

- `index.html`: the Claude artifact page, and the source for both versions. It saves to the artifact's database.
- `build_app.py`: builds the installable, offline version into `dist/`. That version saves on the device and has backup and restore.
- `assets/`: icons and fonts (font license in `assets/fonts/LICENSE.txt`).
- `tools/make_icons.js`: redraws the icons. Run `node tools/make_icons.js assets` (needs Playwright).

## Build

    python3 build_app.py

Every push to `main` builds and publishes the app to https://bmursaluna.github.io/movie-watch-list-app/ (`.github/workflows/publish.yml`). This needs Settings > Pages > Source set to GitHub Actions.

To try it locally, run `python3 -m http.server -d dist` and open http://localhost:8000.

The app can look movies up in [TMDB](https://www.themoviedb.org/) by title or Letterboxd link. Each person pastes their own TMDB key into the app. It's kept on their device, and no key belongs in this repository. Posters come from TMDB or are uploaded; uploaded ones are kept in IndexedDB and included in backups. It also ticks streaming services for the chosen country and rechecks them weekly, without changing places the person ticked or unticked. Lookup and posters are hidden in the artifact, which can't load from other sites.

It also imports a Letterboxd export (the zip, or its .csv files), draws only from the person's own streaming services, shows a page for each movie and a year in review, and reminds them to back up.

Make changes in `index.html`, not in `dist/`, which is rebuilt each time and not committed. Movie lists and backup files aren't committed either.
