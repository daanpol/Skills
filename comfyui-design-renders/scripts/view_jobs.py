"""Jobs for two_pass.py: more camera views (rear, side, top, front) of one finished design.

  view_jobs.py <card.json> <views> <seeds> <out.json> [rear.png | --front-only]
views: comma list from rear,side,top,front. seeds: comma list of ints.
Chain them: first `rear` (Picture 1 = the finished front image only, the tail described in words), pick the best
rear, then `side,top` (and `front`) with that rear as the last argument (Pictures 1 + 2 = front + chosen rear).
Views other than rear are refused without the chosen rear, unless --front-only (the older one-picture route).
A stock rear photo as a picture pastes the stock tail, plate and wheels back in (23 Nov 2026), so never use one.

card.json, one design (stem must not equal another job's stem plus "_..." in the same server folder):
  stem        file-name prefix, e.g. "xj13p3_pitlane"
  front       path of the finished front three-quarter image (the delivered pick)
  tail        the tail in words (the rear and side prompts use it)
  place       where it stands, as in the front image ("parked in the empty pit lane of ...")
  krea_car    the design in Krea's words (no Picture tags)
  krea_views  {view: Krea's text for that angle}, for every view requested
  top_place, top_ground, top_layout   only for a top view: the place seen from above ("seen from high above the
              old pit-lane asphalt"), what fills the frame ("wet dark asphalt with puddle reflections"), and what the
              plan view shows of this design between nose (left) and tail (right)
  finish      optional, default "paint" (e.g. "bare riveted aluminium panels")
  lens        optional, default "Shot on a 35mm lens, crisp automotive photography. 16:9."
  camera      optional {view: text} replacing a camera text in VIEWS (e.g. an open car has no roofline)
The prompts rebuilt the accepted XJ13 x P3 views of 24 Nov 2026 exactly (checked against that project's job
files, which are not shipped; tests/test_engine.py pins the prompt text).
"""

import json
import sys

# Camera views described by what is visible, never by camera words alone.
VIEWS = {
    "rear": "The camera stands low behind the car's left-rear corner: the whole tail faces the viewer at an angle in "
            "the foreground on the right of the frame, the left flank runs away toward the nose in the background on "
            "the left, and the headlights cannot be seen.",
    # "exactly beside its left side" gave rear three-quarters on most cars; this gave true profiles on 25 of 26.
    "side": "The photo is a pure side profile, like a side elevation drawing: the camera is level with the middle of "
            "the car and looks straight at its left flank, square to it. The car fills the frame from left to right, "
            "its nose at the left edge and its tail at the right edge. Both left wheels are perfect circles of the same "
            "size, the roofline is one long arc across the top, the doors and side windows face the camera flat, and "
            "the front face and the tail face are not visible because they point left and right, out of the frame.",
    "top": "The photo is a top-down plan view taken from directly above, like a drone photo looking straight down: "
           "{top_ground} fills the whole frame, the car lies across the frame with its nose to the left and its tail "
           "to the right, {top_layout}, both flanks seen as symmetrical outlines, and the tyres just showing at the "
           "four corners.",
    "front": "The camera stands low, straight in front of the car on its centre line: the nose faces the viewer "
             "head-on and symmetrically, both headlights and the full width of the front are visible, the windscreen "
             "is seen straight on above the bonnet, the flanks are hidden, and the front wheels show only as narrow "
             "dark slivers at the bottom corners.",
}
REQUIRED = ("stem", "front", "tail", "place", "krea_car", "krea_views")
TOP_FIELDS = ("top_place", "top_ground", "top_layout")
DEFAULTS = {"finish": "paint", "lens": "Shot on a 35mm lens, crisp automotive photography. 16:9.", "camera": {}}
SHOWS_TAIL = ("rear", "side")


def parse_card(raw):
    missing = [k for k in REQUIRED if k not in raw]
    if missing:
        raise ValueError(f"card is missing {', '.join(missing)}")
    return {**DEFAULTS, **raw}


def job(card, view, pictures, seed):
    pics = " and ".join(f"<Picture {i + 1}>" for i in range(len(pictures)))
    tail = f" Its tail is {card['tail']}." if view in SHOWS_TAIL else ""
    place = card["top_place"] if view == "top" else card["place"]
    camera = card["camera"].get(view) or VIEWS[view].format(top_ground=card.get("top_ground"),
                                                            top_layout=card.get("top_layout"))
    prompt = (f"A realistic photograph of exactly the same car as in {pics}: the same body shape, proportions, "
              f"{card['finish']}, lights, wheels and every detail, unchanged.{tail} It stands in the same place, "
              f"{place}, and is now photographed from a different angle. {camera} {card['lens']}")
    krea = f"A realistic automotive photograph of {card['krea_car']}, {card['krea_views'][view]}. The car is {place}."
    return {"stem": f"{card['stem']}_{view}_{seed}", "pictures": pictures, "prompt": prompt, "krea_prompt": krea,
            "seed": seed}


def missing_texts(card, views):
    unknown = [v for v in views if v not in VIEWS]
    no_krea = [v for v in views if v not in card["krea_views"]]
    no_top = [k for k in TOP_FIELDS if k not in card] if "top" in views else []
    return unknown, no_krea, no_top


def check(card, views, rear, front_only):
    unknown, no_krea, no_top = missing_texts(card, views)
    if unknown or no_krea:
        raise ValueError(f"unknown views {unknown}, views without krea_views text {no_krea}")
    if no_top:
        raise ValueError(f"a top view needs {', '.join(no_top)} in the card")
    if not (rear or front_only) and views != ["rear"] * len(views):
        raise ValueError("views after the rear need the chosen rear image (or --front-only)")


def jobs(card, views, seeds, rear=None, front_only=False):
    check(card, views, rear, front_only)
    out = []
    for view in views:
        pictures = [card["front"]] if view == "rear" or not rear else [card["front"], rear]
        out += [job(card, view, pictures, seed) for seed in seeds]
    return out


def main(card_path, views, seeds, target, rear=None):
    with open(card_path, encoding="utf-8-sig") as f:
        card = parse_card(json.load(f))
    front_only = rear == "--front-only"
    result = jobs(card, views.split(","), [int(s) for s in seeds.split(",")], None if front_only else rear,
                  front_only)
    with open(target, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1, ensure_ascii=False)
    print(f"{len(result)} jobs -> {target}")


if __name__ == "__main__":
    main(*sys.argv[1:])
