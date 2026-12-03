# Challenges, replications and improvements

This repository is meant to change as people test it. If you think a claim here is wrong, weak or overstated, that is
the most useful thing you can tell us, and we want the strongest version of your case, especially if you think the
video is genuine. If you repeated a step and got the same result, that matters too: a replication by someone else is
worth more than anything we can add ourselves.

Everything here is handled in the open, on GitHub: an **issue** to raise a point, a **pull request** to propose a change.
Every challenge gets a written answer, and every change that follows from one is recorded in [`CHANGES.md`](CHANGES.md) with credit.

## Which kind of contribution?

| You want to ... | Open | Template |
|---|---|---|
| Say that a claim is wrong, overstated or untested | an issue | **Challenge** |
| Report that you repeated a step, with the same or a different result | an issue | **Replication report** |
| Propose a clearer text, a better figure, a fix or a new test | an issue first for anything large, then a pull request | **Improvement** |
| Point to new evidence (an earlier dated copy of the photo, another source of the clouds, an archived page) | an issue | **Challenge** or **Improvement** |
| Ask what something means | an issue | **Improvement** (say it is a question) |

The GitHub check, `check` (`.github/workflows/check.yml`), runs the crop check at every push. This first release has
no issue templates yet: put the kind of contribution (Challenge, Replication report or Improvement) at the start of the
title.

## A good challenge

A challenge does not need code. It needs to be specific enough that it can be tested.

1. **Name the claim.** Use the claim numbers C1-C9 of [`docs/METHOD.md`](docs/METHOD.md#the-claims), or quote the sentence and give the file.
2. **Say what is wrong with it.** For example: a value was fitted but is presented as predicted; a control photo does
   not get the same freedom as the photo; another process could give the same scores; a source is misquoted; the text
   says more than the test shows.
3. **Say what would decide it.** Name a test, and the result that would show you are right.
4. **Say, before any test is run, what would change your mind.** Give the result that would make you accept the claim
   as it stands. We do the same: each new test states its expected outcome before it runs. Results then get read from a
   table, not argued.
5. **Add your evidence**, if you have any: commands, output files, pictures, links (with an archived copy where
   possible). Never attach the photo, a part of it, or files made from it: the photo is already in this repository
   (`photo/`), so name the file and its SHA-256 instead.

What makes a challenge strong: it names a specific number or step, and the test it proposes could fail either way.
What makes it weak: "this is obviously fake" or "this is obviously real", an argument about the people involved, or a
test that only one side could pass.

## A replication report

Tell us what you ran, on what, and what you got.

- Your system (operating system, processor) and the versions of Python, NumPy, OpenCV, PyTorch, transformers and
  FFmpeg.
- Which path you ran: the quick path, from the included video, or the full path, from the original video
  ([`docs/REPRODUCE.md`](docs/REPRODUCE.md)). Give the SHA-256 of the video that the search read. After the full path
  on your own computer, it will probably differ from ours; that is expected
  ([`docs/REPRODUCE.md`](docs/REPRODUCE.md#is-it-the-same-file)).
- Which file of the photo the search read: the included XL file (the default), or the L file with `--photo`. Give the
  SHA-256 that `tools/check_inputs.py` printed for it, and for the weights if `tools/check_inputs.py` or
  `tools/fetch_model.py` reported a difference.
- Whether you used our tools, your own code, or both. If your own code: which parts, and did you read
  [`docs/EXPECTED.md`](docs/EXPECTED.md) before you ran it? (Code written without our numbers in view is a blind
  check: [`docs/REPRODUCE.md`](docs/REPRODUCE.md#work-blind) says how to work blind.)
- The commands, and the table that `python3 tools/compare_expected.py out` prints. `bash tools/run.sh` runs every step
  with the included photo, and `bash tools/run.sh --crop-only` runs the crop check only (the steps that GitHub runs);
  both save their output in the folder `out/` and end with that table. The comparison puts each result beside ours,
  with PASS, FAIL or NOT RUN for each check.
- Every difference from [`docs/EXPECTED.md`](docs/EXPECTED.md), however small, and what you think causes it.

A report that finds a different result is as welcome as one that confirms. A search with your own code that finds the
same place in the photo without being told where to look is the strongest check of all: say so in the title. Control
photos of your own make the chance level stronger. The source of the large near clouds of the opening, which this photo
does not explain (claim C7), is an open question; evidence on it is welcome.

## Pull requests

Before a large change, open an issue so that we can agree on it first. Then:

- **One change for each pull request.** A new test, a fix, a text change: separately.
- **Keep every result reproducible.** If your change moves any number, update [`docs/EXPECTED.md`](docs/EXPECTED.md) in
  the same pull request and say why the number moved. The GitHub check (`check`: GitHub's machines run the crop check
  at every push) must still pass; run `bash tools/run.sh --crop-only` before you push. The GitHub check does not run
  the search: by the author's decision it runs the crop check only. If your change touches the search, run
  `bash tools/run.sh` (it uses the included photo), and paste the table that it prints in the pull request.
- **A new test needs controls.** A control is a run whose right answer you know in advance: the control photos must
  lose the match, and a planted view must be found at its true place. Give every control photo exactly the same
  freedom as the photo: the same frames, forms of the photo, scales and limits. If the control photos score as well,
  the test shows nothing. Do not tune a setting on the frames that you then test. Say which values are fitted or chosen
  and where they come from (add them to the table in
  [`docs/METHOD.md`](docs/METHOD.md#what-was-fitted-and-where-each-value-came-from)). Write the expected result in the
  pull request before you report the actual one.
- **Report numbers the way the documents do:** NCC (the correlation score: 1 = identical, 0 = unrelated) with two or
  three decimals; counts as "n of m"; a rank as "first of 21", not as a probability; no probability unless it is
  computed and its assumptions are stated.
- **Figures** come from a script, not from hand-edited images. This first release does not include the script that
  made its figures. A new figure that shows pixels of the photo must be added to the list in exception 3 of the
  [`LICENSE`](LICENSE).
- **Sources** are linked, with an archived copy where possible, and quotes are exact.
- **Plain words.** Explain each new term where it first appears, or add it to [`docs/GLOSSARY.md`](docs/GLOSSARY.md).

What we cannot accept:

- Any other copy or size of the photo Aerials0022, or any other stock photo or a part of one, beyond the files that the
  repository holds with permission ([`LICENSE`](LICENSE), exception 3); or a link to a copy of one outside the seller's
  own site. The permission of Textures.com covers the one file `photo/TCom_Aerials0022_XL.jpg` and the files made from
  it that exception 3 lists.
- The test views made from the photo (planted views), or other new files made from it.
- Control photos. The 20 control photos of the first search are not in this repository; only their scores are
  ([`docs/EXPECTED.md`](docs/EXPECTED.md)). Use control photos of your own on your computer, and report their scores.
- Model weights. The tools download the weights of SuperPoint + LightGlue from Hugging Face
  ([`docs/REPRODUCE.md`](docs/REPRODUCE.md#get-the-weights)).
- Files of Adobe's or any other company's software.
- New video files, unless they come from an archived source with a SHA-256 and the reason to include them is stated
  (open an issue first).
- Personal data, accusations against named private people, or material that the author asked to keep private.
- Changes that remove a weak point, a control or an open question without answering it.

## How we handle a challenge

1. We label it (`challenge`, `replication`, `improvement`, `question`) and answer in the issue.
2. If it can be tested, we write down the test and its expected outcome before we run it, then report the result in the
   issue, with the files.
3. The outcome is one of:
   - **accepted**: the documents or tools change, [`CHANGES.md`](CHANGES.md) records it, and you are credited;
   - **answered**: the test was run and the claim stands; the answer and its numbers stay in the issue, and the point is
     added to the Questions of [`README.md`](README.md) if others are likely to ask it;
   - **open**: it cannot be decided yet; it is added to the open questions in [`README.md`](README.md) or [`docs/METHOD.md`](docs/METHOD.md), with what
     would decide it.
4. A claim that a challenge shows to be wrong is corrected or withdrawn, not quietly removed: [`CHANGES.md`](CHANGES.md) keeps the
   record.

## Safety

This project never asks anyone to download or run a file from an issue or a comment; its tools are only the files in
this repository. If a comment links an archive or a program and asks you to run it, do not. A known campaign posts such
fake "fixes" on GitHub issues, with text written to fit the issue, and they install password-stealing software. Report
the comment (its "..." menu, then Report).

This first release does not yet have the workflow of the two other repositories that hides such comments
automatically (`.github/workflows/hide-download-links.yml`); a maintainer hides them by hand. To share result files,
paste the tables as text, or link a fork or a gist.

## Ground rules

- Argue about the evidence, not about the people. No personal attacks, in either direction.
- 239 people were lost on MH370. This repository is about one video, not about the flight; please keep that in mind.
- AI tools may help you, but say that you used them, and check every number they give you yourself. You are responsible
  for what you submit.
- By contributing you agree that your contribution is published under the license of this repository.
