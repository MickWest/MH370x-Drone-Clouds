#!/usr/bin/env bash
# Every step: check the inputs, get the weights, the crop check, the crop against the photo, the search of the photo
# (frames 280-416, every 8th), then compare the results with our values.
#   bash tools/run.sh                    # every step, with the included photo photo/TCom_Aerials0022_XL.jpg (about
#                                        # 4-6 minutes; the first search of the photo needs about 10 GB of free memory)
#   bash tools/run.sh --crop-only        # the crop check only: inputs, weights, crop check, comparison (about 3-6
#                                        # minutes; the GitHub workflow runs this)
#   bash tools/run.sh --photo PATH       # every step, with another copy of the photo (size L or XL) at PATH
# Settings by environment: PYTHON (default python3); VIDEO (another copy of the video, for example your rebuild);
# MODEL_DIR (a folder that holds the three files of the weights; default models/lightglue_superpoint); THREADS (CPU
# threads of the crop check and the search; default 4).
# Each step writes its screen output to out/<step>.txt. The exit status is 1 when a step fails.
set -euo pipefail
SELF="$(cd "$(dirname "$0")" && pwd)/$(basename "$0")"
cd "$(dirname "$SELF")/.."
PY=${PYTHON:-python3}
PHOTO=""
CROP_ONLY=""
while [ $# -gt 0 ]; do
    case "$1" in
        --photo) PHOTO="${2:?--photo needs a path}"; shift 2 ;;
        --photo=*) PHOTO="${1#--photo=}"; shift ;;
        --crop-only) CROP_ONLY=1; shift ;;
        -h|--help) sed -n '2,12p' "$SELF"; exit 0 ;;
        *) echo "unknown argument: $1"; sed -n '2,12p' "$SELF"; exit 2 ;;
    esac
done
if [ -n "$CROP_ONLY" ] && [ -n "$PHOTO" ]; then
    echo "--crop-only and --photo do not go together: the crop check needs no photo"
    exit 2
fi
mkdir -p out
export PYTHONDONTWRITEBYTECODE=1
export MPLCONFIGDIR="${MPLCONFIGDIR:-$PWD/out/scratch/mpl}"

# Optional arguments, as arrays (the ${a[@]+...} form also works in the bash 3.2 of macOS with set -u).
VARGS=()
MARGS=()
DARGS=()
PARGS=()
TARGS=()
if [ -n "${VIDEO:-}" ]; then VARGS=(--video "$VIDEO"); fi
if [ -n "${MODEL_DIR:-}" ]; then MARGS=(--model-dir "$MODEL_DIR"); DARGS=(--dest "$MODEL_DIR"); fi
if [ -n "$PHOTO" ]; then PARGS=(--photo "$PHOTO"); fi
if [ -n "${THREADS:-}" ]; then TARGS=(--threads "$THREADS"); fi

FAILED=""
step() {
    local name=$1
    shift
    echo ""
    echo "== $name: $*"
    if ! "$@" 2>&1 | tee "out/$name.txt"; then
        FAILED="$FAILED $name"
    fi
}

step step1_check_inputs "$PY" tools/check_inputs.py ${VARGS[@]+"${VARGS[@]}"} ${MARGS[@]+"${MARGS[@]}"} \
    ${PARGS[@]+"${PARGS[@]}"}
step step2_fetch_model "$PY" tools/fetch_model.py ${DARGS[@]+"${DARGS[@]}"}
step step3_check_crop "$PY" tools/check_crop.py ${VARGS[@]+"${VARGS[@]}"} ${MARGS[@]+"${MARGS[@]}"} \
    ${TARGS[@]+"${TARGS[@]}"}
if [ -z "$CROP_ONLY" ]; then
    step step4_make_crop "$PY" tools/make_crop.py ${PARGS[@]+"${PARGS[@]}"}
    step step5_find_match "$PY" tools/find_match.py ${PARGS[@]+"${PARGS[@]}"} ${VARGS[@]+"${VARGS[@]}"} \
        ${MARGS[@]+"${MARGS[@]}"} ${TARGS[@]+"${TARGS[@]}"}
else
    echo ""
    echo "== step4_make_crop and step5_find_match: NOT RUN (--crop-only)"
fi
step compare "$PY" tools/compare_expected.py out

echo ""
if [ -n "$FAILED" ]; then
    echo "FAIL:$FAILED"
    exit 1
fi
echo "PASS: every step"
