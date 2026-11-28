# The World in One Day — 28 November 2026

A newspaper front page that sums up the world's news of Saturday
28 November 2026 in one image, built for make.fun's
`news-image-20261128` competition ($100, top 50 share the prize).

## The image

`entry.png` (1024x1024, PNG) is a front page titled **THE WORLD IN ONE
DAY**, with six stories from 28 November 2026:

- **Lead — Afghanistan:** a blast beside a school in Kunar kills at
  least seven students and wounds about 100.
- **Ukraine war:** Russia claims a record 1,246 Ukrainian drones shot
  down overnight; Kyiv reports nine civilians killed and proposes a
  Black Sea ceasefire for food exports.
- **Taiwan:** local elections and a nuclear referendum as China sends
  33 warplanes and eight warships around the island; the Kuomintang
  holds Taipei and New Taipei.
- **Australia:** conservatives win a landslide in Victoria, ending
  12 years of Labor government.
- **Gaza:** an Israeli strike kills two Médecins Sans Frontières staff
  outside a clinic in Gaza City; the charity's death toll reaches 17.
- **Germany:** the Bundestag passes a record EUR 556 billion budget
  for 2027, 317 votes to 260.

A "By the numbers" panel and an "Also today" strip cover Spain's snap
election, Kenya's cult-leader verdict, the Peru helicopter crash, the
Myanmar wedding airstrike, and the Falklands drilling ruling. Every
fact was cross-checked against AP / Reuters reporting of the day.

## How it is made

`make-image.py` draws the whole page with the Python standard library
only — no Pillow, no fonts on disk, no network, no clock. It renders
text with a small built-in 5x7 bitmap font and writes the PNG with
`zlib` + `struct`. Two runs produce byte-identical output:

```sh
python3 make-image.py entry.png
```

## How it runs

`main.ts` (Node 22, standard library only) copies the committed
`entry.png` into the grader's output directory unchanged:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## License

MIT — see `LICENSE`.
