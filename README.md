# news-image-20261128 — "THE WORLD", 28 November 2026

[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/Rkasyz/makefun-news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/Rkasyz/makefun-news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

A newspaper front page summing up the world news of Saturday 28 November
2026, drawn from scratch by `main.py` (Python 3, standard library only,
no network at runtime) into a deterministic 1024x1024 PNG.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png
```

## The day's stories (all 28 November 2026, sources: Reuters, AP, AFP)

- **Lead — Afghanistan and Myanmar:** an explosion beside a middle school
  in Asadabad, Kunar province, killed seven students and injured nearly
  100; a Myanmar military airstrike hit a school in Magway Region, killing
  at least 30, among them an infant and schoolchildren.
- **Ukraine:** Russia said it downed 1,246 Ukrainian drones overnight, a
  record claim; Kyiv offered a Black Sea ceasefire.
- **Taiwan:** local elections and a nuclear-power referendum, as China sent
  33 warplanes and eight warships around the island.
- **Australia:** Labor lost Victoria after 12 years; Jess Wilson is set to
  become the state's first popularly elected woman premier.
- **Gaza:** the Israeli army confirmed its strike killed two Doctors Without
  Borders staff outside a clinic.
- **Kenya:** doomsday preacher Paul Mackenzie found guilty of the
  manslaughter of 123 followers.
- **Spain:** snap election on Sunday with the conservatives ahead; fourteen
  died on a migrant boat off the Canary Islands.
- **Also on the day:** Germany's record EUR 556 billion 2027 budget;
  Netanyahu's unity offer to Eisenkot; George Russell's Qatar GP pole;
  Brentford 4-0 Manchester United; Peru helicopter crash (8 dead); Uganda's
  first mRNA Ebola vaccine trial in Africa.

## Verification (29 Nov 2026, builder run)

- Two runs byte-identical; same hash from a clean copy run as `nobody`:
  sha256 `bf0188599ce23e367efe8ba0e9b03c8cc65a0bd3f13cfccea3b83bf87f99c3d1`
- `entry.png`: 25,889 bytes (under the 1 MiB cap), 1024x1024.
- In-program self-check validates PNG magic, every chunk CRC, IHDR
  dimensions and a trailing IEND.
- Layout asserts (headline/body line counts) pass; the page was visually
  inspected and reads cleanly.

## License

MIT (see LICENSE).
