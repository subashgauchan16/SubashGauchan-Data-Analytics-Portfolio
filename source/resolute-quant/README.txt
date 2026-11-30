How the Resolute Quant case study visuals were made

demo_server.py     Serves the terminal's real front end with fictional instruments and generated
                   prices, a visible banner, and provider names replaced. It contacts no provider.
capture.mjs        Takes the screenshots from that server with headless Edge.
demo_workspace.py  Runs the newer research workspace for the screenshots added in November 2026. It
                   imports the terminal's own backend code from the private Resolute Quant checkout
                   and feeds it prices generated from a seeded random walk, for fictional companies.
                   An audit hook refuses to open saved market data, research results, keys or
                   settings, and panels that need saved results show invented placeholders or say
                   they are unavailable. Nothing is fetched from a provider and no model is called.
capture_workspace.mjs  Takes those four screenshots with headless Edge:
                   node capture_workspace.mjs <python.exe> <private checkout> <output folder>
demo_pestle.py     Added 30 Nov 2026. The PESTLE page for demo_workspace.py: a fictional company (Atlas
                   Holdings), invented sentences, counts and emission figures, and simulated values for every
                   country on the world map from a seeded random walk. The page's World Bank wording is replaced
                   so nothing reads as a real figure. It reads no file and contacts no provider.
demo_paper.py      Added 30 Nov 2026. A fictional paper book: the demo's generated daily bars go into a price store
                   in the demo's temporary folder, and a few weeks of paper orders go through the terminal's own
                   paper desk and risk engine, so the bot tiles, the Bots page and the Portfolio page are its real
                   code on invented data. The FA tile's statements are invented outright.
demo_bots.py       Simulated BYOK agent desks for the screenshots: each desk gets a model and a checked key, and every
                   paper order is preceded by a replayed desk cycle in the ledger. No model is called and no key exists.
capture_terminal.mjs  Takes the 30 Nov screenshots (panel frame, light theme, PESTLE, desks, portfolio, bot office) with headless Edge:
                   node capture_terminal.mjs <python.exe> <terminal checkout with the new UI> <output folder> [office]
simulate_folds.py  Produces the numbers for the 3D chart: the planned evaluation method run on
                   simulated returns only, with a fixed seed.

No market data is used, because the data providers' terms do not allow public display of their
data or anything derived from it. These visuals show the interface and the method. They are not
results, and they say nothing about any real market or model.
