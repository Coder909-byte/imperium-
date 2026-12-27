import { z } from "zod";

// Single source of truth for content shapes. TS types are inferred with
// z.infer — never hand-write a parallel interface (CLAUDE.md).

export const Narration = z.object({
  asset: z.string().min(1),
  durationMs: z.number().int().positive().max(300_000),
  transcriptSha256: z.string().regex(/^[a-f0-9]{64}$/),
});

// Points and sizes below are pixels on the 1600x686 painting.
const artX = z.number().min(0).max(1600);
const artY = z.number().min(0).max(686);

export const PlaneMotion = z.object({
  kind: z.enum(["water", "fire", "sway", "sky", "crowd", "glow", "cloth", "mist", "shade", "rock"]),
  x: artX, y: artY,
  rx: z.number().positive().max(1600), ry: z.number().positive().max(686),
  strength: z.number().min(0).max(3).default(1),
  speed: z.number().min(0).max(4).default(1),
});

export const PlaneEmitter = z.object({
  kind: z.enum(["fire", "embers", "smoke", "steam", "glint", "motes", "leaves", "birds", "splash"]),
  x: artX, y: artY,
  width: z.number().nonnegative().max(1600).default(30),
  size: z.number().positive().max(4).default(1),
});

export const SceneProp = z.object({
  id: z.string().min(1),
  asset: z.string().endsWith(".webp"),
  x: z.number(), y: z.number(),
  width: z.number().positive().max(1600),
  depth: z.number().min(0).max(1).default(0.5),
  pivot: z.tuple([z.number(), z.number()]).default([0.5, 0.5]),
  flip: z.boolean().default(false),
  enter: z.object({
    dx: z.number().default(0), dy: z.number().default(0), rotation: z.number().default(0),
    scale: z.number().positive().default(1), alpha: z.number().min(0).max(1).default(1),
    delayMs: z.number().nonnegative().default(0), durationMs: z.number().positive(), ease: z.string().default("power2.out"),
  }).optional(),
  idle: z.object({
    kind: z.enum(["rock", "bob", "sway", "spin", "pulse"]), amount: z.number(), periodMs: z.number().positive(),
    phaseMs: z.number().default(0),
    // A wheel or a leg stops when the thing it carries has arrived.
    whileMoving: z.boolean().default(false),
  }).optional(),
});

/** Something to touch in the picture. Its words are also in the text edition. */
export const Hotspot = z.object({
  id: z.string().regex(/^[a-z0-9-]+$/),
  x: artX, y: artY,
  title: z.string().min(3).max(44),
  text: z.string().min(60).max(320),
  prop: z.string().optional(),
});

/** What would you have done? Never scored; exactly one option is what happened. */
export const Choice = z.object({
  prompt: z.string().min(20).max(180),
  options: z.array(z.object({ label: z.string().min(2).max(60), reply: z.string().min(40).max(320), happened: z.boolean().default(false) })).min(2).max(3),
}).refine(({ options }) => options.filter(({ happened }) => happened).length === 1, "exactly one option must be what happened");

export const Beat = z.object({
  id: z.string(),
  year: z.string(), // display: "52 BC"
  sortYear: z.number(), // ordering: -52
  headline: z.string().max(80),
  body: z.string().min(180).max(700),
  visibleLayers: z.array(z.string()),
  camera: z.object({
    from: z.object({ x: z.number(), y: z.number(), scale: z.number().positive() }).optional(),
    x: z.number().default(0),
    y: z.number().default(0),
    scale: z.number().positive().default(1),
    durationMs: z.number().nonnegative().default(2600),
    durationMode: z.enum(["authored", "dwell"]).default("authored"),
    ease: z.string().default("power2.inOut"),
  }),
  fx: z
    .array(
      z.enum(["dust", "smoke", "embers", "rain", "arrow_volley", "fire", "shake", "flash"]),
    )
    .default([]),
  // Gates the post chain's Godray filter (PRD §4: "only when a light source
  // is in frame") — an explicit per-beat author call rather than inferred
  // from fx or lut, because neither reliably implies it: a beat can have
  // 'fire' fx off-frame, or sit under an outdoor-mood lut while framed on
  // an interior with no visible sun.
  lightSource: z.boolean().default(false),
  actors: z
    .array(
      z.object({
        rig: z.string(), // 'legionary' | 'gaul_warrior' | ...
        clip: z.string(), // 'march' | 'brace' | ...
        x: z.number(),
        y: z.number(),
        scale: z.number().positive().default(1),
        count: z.number().int().positive().default(1), // >1 → instanced crowd
        flip: z.boolean().default(false),
        phase: z.number().default(0), // animation time offset
        formation: z.object({
          columns: z.number().int().min(1).max(64),
          spacing: z.tuple([z.number().positive(), z.number().positive()]),
          jitter: z.number().min(0).max(0.5).default(0.15),
        }).optional(),
        // Where this actor sits in the plane depth stack (PRD §3's
        // "character stage" slot sits between mid and near terrain).
        // Defaulted rather than required so no existing beat needs
        // migrating — M6 adds this ahead of any real plane needing it,
        // deliberately (see CLAUDE.md M6 note): cheaper to add now than
        // to retrofit once M8's planes exist to interleave against.
        depth: z.number().min(0).max(1).default(0.6),
        // Starts this far from its place, walks in, then plays `then`.
        travel: z.object({
          dx: z.number(), dy: z.number().default(0),
          delayMs: z.number().nonnegative().default(0), durationMs: z.number().positive(),
          then: z.string().optional(),
        }).optional(),
      }),
    )
    .default([]),
  props: z.array(SceneProp).max(10).default([]),
  hotspots: z.array(Hotspot).max(4).default([]),
  choice: Choice.optional(),
  audio: z
    .object({
      cue: z.string().optional(),
      cueVolume: z.number().min(0).max(1).optional(),
      bed: z.string().optional(),
      bedIntensity: z.number().min(0).max(1).default(0.5),
      narration: Narration.optional(),
    })
    // `.default({})` would short-circuit the object's own field defaults —
    // zod fills in a default value as-is, it doesn't re-parse it through
    // the schema. Spelling out bedIntensity here is what actually makes
    // an omitted `audio` key resolve to bedIntensity: 0.5.
    .default({ bedIntensity: 0.5 }),
  sources: z
    .array(
      z.object({
        label: z.string(),
        url: z.string().url().optional(),
      }),
    )
    .default([]),
});

export const Region = z.object({
  id: z.string(),
  name: z.string(),
  latinName: z.string(),
  // The story's own title, as distinct from the province it happens in.
  // Used by share cards, the text edition and page metadata.
  episode: z.string().min(1).max(60).optional(),
  civilisation: z.string(),
  mapCentroid: z.tuple([z.number(), z.number()]),
  heldFrom: z.number(),
  heldTo: z.number().nullable(),
  scene: z.object({
    previewNotice: z.string().min(1).max(240).optional(),
    lut: z.string(), // palette key
    ambientBed: z.string(),
    audioPlaceholder: z.boolean().default(false),
    narrationPending: z.boolean().default(false),
    audioAssets: z.record(z.string(), z.string()).default({}),
    planes: z.array(
      z.object({
        id: z.string(),
        asset: z.string().min(1),
        // Missing art must be an explicit authoring choice, never a
        // silent fallback that makes a broken asset look integrated.
        placeholder: z.boolean().default(false),
        draft: z.boolean().default(false),
        essential: z.boolean().default(false),
        role: z.enum(["structure", "atmosphere"]).default("structure"),
        lowTierGroup: z.string().min(1).optional(),
        offsetY: z.number().default(0),
        offsetX: z.number().default(0),
        flipX: z.boolean().default(false),
        depth: z.number().min(0).max(1),
        tint: z.string().regex(/^#[0-9a-fA-F]{6}$/),
        blur: z.number().nonnegative().default(0),
        motions: z.array(PlaneMotion).max(8).default([]),
        emitters: z.array(PlaneEmitter).max(8).default([]),
      }),
    ),
  }),
  beats: z.array(Beat).min(1).max(10),
}).superRefine((region, ctx) => {
  if (region.scene.planes.filter((plane) => plane.essential).length > 4) {
    ctx.addIssue({ code: "custom", path: ["scene", "planes"], message: "at most four planes may be essential on low tier" });
  }
  const planeIds = new Set<string>();
  const groups = new Map<string, typeof region.scene.planes>();
  region.scene.planes.forEach((plane, index) => {
    if (plane.lowTierGroup) {
      if (plane.role !== "atmosphere" || plane.placeholder || plane.tint !== "#ffffff" || plane.blur !== 0 || plane.offsetY !== 0 || plane.offsetX !== 0 || plane.flipX) {
        ctx.addIssue({ code: "custom", path: ["scene", "planes", index, "lowTierGroup"], message: "low-tier groups require real, untinted, unblurred atmospheric art" });
      }
      groups.set(plane.lowTierGroup, [...(groups.get(plane.lowTierGroup) ?? []), plane]);
    }
    if (planeIds.has(plane.id)) ctx.addIssue({ code: "custom", path: ["scene", "planes", index, "id"], message: `duplicate plane id "${plane.id}"` });
    planeIds.add(plane.id);
  });
  const beatIds = new Set<string>();
  const hotspotIds = new Set<string>();
  for (const group of groups.values()) for (const beat of region.beats) {
    const visibleCount = group.filter((plane) => beat.visibleLayers.includes(plane.id)).length;
    if (visibleCount > 0 && visibleCount !== group.length) {
      ctx.addIssue({ code: "custom", path: ["scene", "planes"], message: `${beat.id}: grouped atmosphere must share beat visibility` });
    }
  }
  region.beats.forEach((beat, index) => {
    if (beatIds.has(beat.id)) ctx.addIssue({ code: "custom", path: ["beats", index, "id"], message: `duplicate beat id "${beat.id}"` });
    beatIds.add(beat.id);
    beat.hotspots.forEach((hotspot, position) => {
      if (hotspotIds.has(hotspot.id)) ctx.addIssue({ code: "custom", path: ["beats", index, "hotspots", position], message: `duplicate hotspot id "${hotspot.id}"` });
      hotspotIds.add(hotspot.id);
      if (hotspot.prop && !beat.props.some(prop => prop.id === hotspot.prop)) ctx.addIssue({ code: "custom", path: ["beats", index, "hotspots", position], message: `unknown prop "${hotspot.prop}"` });
    });
    beat.visibleLayers.forEach((id, layerIndex) => {
      if (!planeIds.has(id)) ctx.addIssue({ code: "custom", path: ["beats", index, "visibleLayers", layerIndex], message: `unknown plane "${id}"` });
    });
  });
});

export type Beat = z.infer<typeof Beat>;
export type Region = z.infer<typeof Region>;

// --- Rig content (M6, cutout puppets) --------------------------------
// content/rigs/{name}.json. A rig is a flat list of parts (joints) plus
// a set of named clips. Playback design (see docs/adr — recorded after
// this milestone): sparse keyframes authored by hand, interpolated with
// a GSAP ease *function* at playback time — not raw per-frame samples
// (too tedious to hand-author) and not a live GSAP Timeline per
// instance (too costly to run 40+ of at 60fps; see engine/scene/puppet).
//
// `rot` on a keyframe is a DELTA in degrees from the part's own `rest`
// rotation, not an absolute angle — so a part with no track in a given
// clip simply stays at rest, and authoring "swing the forearm +40° and
// back" doesn't require knowing what the rest pose's raw angle was.

export const RigKeyframe = z.object({
  t: z.number().min(0).max(1), // normalized position within the clip's duration
  rot: z.number(), // degrees, delta from the part's rest rotation
  // Translation channel (ADR 007), pixels, delta from the part's rest
  // x/y — same local space as RigPart.rest.x/y, applied before that
  // rest offset is composed with the parent's transform. Defaults to 0
  // so every clip authored before this channel existed still validates
  // and plays back byte-identical.
  //
  // This is for ROOT-LEVEL MOTION ONLY: a walk cycle's vertical bob, a
  // collapse's actual downward/sideways displacement, a recoil. It is
  // NOT a substitute for rotating a joint correctly. A limb reaching
  // toward a target by translating rather than rotating its shoulder/
  // elbow will look right at exactly the keyframed pose and wrong at
  // every pose in between — the whole visual logic of a cutout rig is
  // that a limb's silhouette sweeps an arc around its joint, and dx/dy
  // on anything but the root (or a rare, deliberate secondary offset)
  // breaks that. See ADR 007 for the full argument.
  dx: z.number().default(0),
  dy: z.number().default(0),
  // Eases the transition *into* this keyframe from the previous one —
  // a GSAP core ease name (gsap.parseEase), resolved once at rig-load
  // time (engine/scene/puppet/rigLoader.ts), never re-parsed per frame.
  // Governs rot AND dx/dy identically — one shared curve per segment,
  // not an independent ease per channel (no authored clip has needed
  // to stagger them, and a shared curve is what "interpolated like rot"
  // means: the translation rides the same eased timing as the rotation).
  ease: z.string().default("power1.inOut"),
});

export const RigClip = z
  .object({
    id: z.string(), // 'idle' | 'march' | 'brace' | 'thrust' | 'fall' | 'raise' for the v1 legionary, not enforced as an enum — other rigs may need different clips
    durationMs: z.number().positive(),
    loop: z.boolean().default(false),
    // Keyed by part id. A part absent here holds its rest rotation for
    // this clip's whole duration.
    tracks: z.record(z.string(), z.array(RigKeyframe).min(1)),

    // --- rig lint declarations (engine/scene/puppet/rigValidation.ts) ---
    // All three are explicit authorial opt-ins/opt-outs, not inferred
    // from the clip's id or its tracks — the whole point (per the ADR
    // this session's rig-lint tooling was built to enforce) is that a
    // clip's intent is stated once, here, rather than guessed at.

    // Marks this a walking/running clip for the ground-contact check —
    // at least one grounded extremity must stay near the rig's own
    // rest-pose ground line throughout. A pose-hold clip (brace, raise)
    // or an attack (thrust) isn't locomotion and shouldn't be checked.
    locomotion: z.boolean().default(false),

    // Part ids allowed to cross the body midline in THIS clip without
    // failing the midline-crossing check. A thrust or a raised arm
    // legitimately reaches across; a march never should — crossing is
    // always a decision an author states here, never an accident the
    // linter silently allows.
    midlineExemptParts: z.array(z.string()).default([]),

    // Left/right part-id pairs expected to mirror each other in this
    // clip (e.g. ["thigh_L","thigh_R"]) — checked for a genuine mirror
    // relationship (rig-lint's symmetry check), not merely "both move".
    // Declared per clip because not every clip is symmetric (thrust
    // only moves the striking arm) even on a rig whose idle/march are.
    symmetricPairs: z.array(z.tuple([z.string(), z.string()])).default([]),
  })
  .superRefine((clip, ctx) => {
    for (const [partId, keyframes] of Object.entries(clip.tracks)) {
      if (keyframes[0]?.t !== 0) {
        ctx.addIssue({ code: "custom", message: `track "${partId}" must start at t: 0`, path: ["tracks", partId, "0", "t"] });
      }
      if (keyframes[keyframes.length - 1]?.t !== 1) {
        ctx.addIssue({ code: "custom", message: `track "${partId}" must end at t: 1`, path: ["tracks", partId, `${keyframes.length - 1}`, "t"] });
      }
      for (let i = 1; i < keyframes.length; i++) {
        if (keyframes[i].t <= keyframes[i - 1].t) {
          ctx.addIssue({ code: "custom", message: `track "${partId}" keyframes must have strictly increasing t`, path: ["tracks", partId, `${i}`, "t"] });
        }
      }
    }
  });

export const RigPart = z.object({
  id: z.string(),
  // null = the rig's root part (exactly one part must be null — enforced below).
  parent: z.string().nullable(),
  // A procedural placeholder shape key (M6) — becomes a real forged
  // alpha-plane asset path in M7/M8, same asset-reference field either way.
  texture: z.string(),
  // Where this part rotates around, in its OWN local (unrotated) pixel
  // space — Pixi's sprite-pivot convention, e.g. an upper arm's pivot
  // sits at its top-centre (the shoulder) so rotating it swings the
  // whole arm from the shoulder, not from its geometric centre.
  pivot: z.tuple([z.number(), z.number()]),
  // Placeholder shape size in px — real forged art (M7+) will size
  // itself from the source image instead.
  size: z.tuple([z.number(), z.number()]),
  // Static draw order across the WHOLE rig, independent of the parent
  // chain above — a back leg needs to draw behind the torso and a front
  // leg in front of it even though both are the torso's children for
  // TRANSFORM purposes (rotating the torso must still carry both legs).
  // See engine/scene/puppet/jointSolver.ts's header for why transform
  // hierarchy and draw order are deliberately solved separately.
  zOrder: z.number().int(),
  rest: z.object({
    // Position of `pivot` within the PARENT's local space (world space
    // for the root part), at the clip-neutral rest pose.
    x: z.number(),
    y: z.number(),
    rotation: z.number().default(0), // degrees; clip keyframes add a delta on top of this
    scale: z.number().default(1),
  }),
});

export const Rig = z
  .object({
    id: z.string(),
    draft: z.boolean().default(false),
    parts: z.array(RigPart).min(1),
    clips: z.array(RigClip).min(1),
  })
  .superRefine((rig, ctx) => {
    const ids = new Set<string>();
    for (const part of rig.parts) {
      if (ids.has(part.id)) {
        ctx.addIssue({ code: "custom", message: `duplicate part id "${part.id}"`, path: ["parts"] });
      }
      ids.add(part.id);
    }

    const roots = rig.parts.filter((part) => part.parent === null);
    if (roots.length !== 1) {
      ctx.addIssue({ code: "custom", message: `rig must have exactly one root part (parent: null), found ${roots.length}`, path: ["parts"] });
    }

    for (const part of rig.parts) {
      if (part.parent !== null && !ids.has(part.parent)) {
        ctx.addIssue({ code: "custom", message: `part "${part.id}"'s parent "${part.parent}" does not exist`, path: ["parts"] });
      }
    }

    // Cycle check: walk each part's ancestor chain; a well-formed tree
    // reaches a root (parent: null) in at most `parts.length` hops.
    const byId = new Map(rig.parts.map((part) => [part.id, part]));
    for (const part of rig.parts) {
      let current: typeof part | undefined = part;
      let hops = 0;
      while (current && current.parent !== null) {
        current = byId.get(current.parent);
        hops += 1;
        if (hops > rig.parts.length) {
          ctx.addIssue({ code: "custom", message: `part "${part.id}" has a cyclical ancestor chain`, path: ["parts"] });
          break;
        }
      }
    }

    const clipIds = new Set<string>();
    for (const clip of rig.clips) {
      if (clipIds.has(clip.id)) {
        ctx.addIssue({ code: "custom", message: `duplicate clip id "${clip.id}"`, path: ["clips"] });
      }
      clipIds.add(clip.id);
      for (const partId of Object.keys(clip.tracks)) {
        if (!ids.has(partId)) {
          ctx.addIssue({ code: "custom", message: `clip "${clip.id}" tracks unknown part "${partId}"`, path: ["clips", clip.id, "tracks", partId] });
        }
      }
      for (const partId of clip.midlineExemptParts) {
        if (!ids.has(partId)) {
          ctx.addIssue({ code: "custom", message: `clip "${clip.id}" midlineExemptParts references unknown part "${partId}"`, path: ["clips", clip.id, "midlineExemptParts"] });
        }
      }
      for (const [left, right] of clip.symmetricPairs) {
        if (!ids.has(left)) {
          ctx.addIssue({ code: "custom", message: `clip "${clip.id}" symmetricPairs references unknown part "${left}"`, path: ["clips", clip.id, "symmetricPairs"] });
        }
        if (!ids.has(right)) {
          ctx.addIssue({ code: "custom", message: `clip "${clip.id}" symmetricPairs references unknown part "${right}"`, path: ["clips", clip.id, "symmetricPairs"] });
        }
      }
    }
  });

export type RigKeyframe = z.infer<typeof RigKeyframe>;
export type RigClip = z.infer<typeof RigClip>;
export type RigPart = z.infer<typeof RigPart>;
export type Rig = z.infer<typeof Rig>;

export { Question, QuestionOption } from "./questionSchema";

// --- Atlas content ----------------------------------------------------
// Province boundaries, city markers and sea labels for engine/atlas.
// Geometry is stored as lon/lat GeoJSON (WGS84) — engine/atlas/projection.ts
// is the only place that turns it into SVG paths, and it does that for
// every layer alike, hand-authored provinces included (see ADR 002: the
// provinces round-trip through real lon/lat so the same projection code
// exercises them, rather than the hand art skipping the pipeline).

export const GeoPosition = z.tuple([z.number(), z.number()]); // [lon, lat]

// Minimal GeoJSON geometry shapes — only what the atlas needs, not the
// full spec (no GeometryCollection, no bbox, no CRS member).
const LinearRing = z.array(GeoPosition).min(4); // closed: first === last

export const PolygonGeometry = z.object({
  type: z.literal("Polygon"),
  coordinates: z.array(LinearRing).min(1),
});

export const MultiPolygonGeometry = z.object({
  type: z.literal("MultiPolygon"),
  coordinates: z.array(z.array(LinearRing).min(1)).min(1),
});

export const ProvinceGeometry = z.union([PolygonGeometry, MultiPolygonGeometry]);

export const Province = z
  .object({
    id: z.string(),
    name: z.string(),
    latinName: z.string(),
    heldFrom: z.number(),
    heldTo: z.number().nullable(),
    geometry: ProvinceGeometry,
    // Where the map draws the province's name label — not always the same
    // as the geometric centroid, which can fall outside an irregular or
    // crescent-shaped province.
    labelCentroid: GeoPosition,
  })
  .superRefine((province, ctx) => {
    if (province.heldTo !== null && province.heldTo < province.heldFrom) {
      ctx.addIssue({
        code: "custom",
        message: `heldTo (${province.heldTo}) is before heldFrom (${province.heldFrom})`,
        path: ["heldTo"],
      });
    }
  });

export type GeoPosition = z.infer<typeof GeoPosition>;
export type PolygonGeometry = z.infer<typeof PolygonGeometry>;
export type MultiPolygonGeometry = z.infer<typeof MultiPolygonGeometry>;
export type ProvinceGeometry = z.infer<typeof ProvinceGeometry>;
export type Province = z.infer<typeof Province>;

export const City = z.object({
  id: z.string(),
  name: z.string(),
  latinName: z.string(),
  position: GeoPosition,
});

export const SeaLabel = z.object({
  id: z.string(),
  text: z.string(), // e.g. "MARE INTERNVM" — set in Roman-inscriptional caps
  position: GeoPosition,
  rotation: z.number().default(0), // degrees, for lettering that follows a coastline
});

export type City = z.infer<typeof City>;
export type SeaLabel = z.infer<typeof SeaLabel>;

// --- Asset manifest (M7, tools/forge) ----------------------------------
// content/assets/manifest.json — one row per asset that entered the repo
// (CLAUDE.md hard rule #3). The file predates this schema and already
// held rows for non-art provenance (a converted GeoJSON source, a code
// dependency's licence) that have no `artist`/`institution`/`settings` —
// those stay valid here: only `file`/`source`/`licence`/`retrieved` are
// universally required. `artist`/`institution`/`settings` are what
// `tools/forge`'s CLI always supplies for an actual art asset, and are
// each non-empty *if present* so a hand-edit can't blank one back to ""
// without failing `npm run validate` — the CLI guards the write path,
// this schema guards the file afterward (a hand-edit or a merge
// conflict is a different failure mode than a bad CLI invocation, and
// needs a different guard).
export const ManifestEntry = z.object({
  file: z.string().min(1), // repo-relative path, e.g. "content/assets/planes/gallia-sky.webp"
  source: z.string().url(),
  licence: z.string().min(1),
  retrieved: z.string().min(1), // ISO date the asset was pulled, e.g. "2026-09-13"
  // Deliberately optional rather than defaulted — `tools/forge` requires
  // its own --artist/--institution flags be typed explicitly (accepting
  // a literal "unknown" for a genuinely unattributed historical work,
  // never silently filled in), but a pre-M7 non-art row never had them
  // and stays valid without them.
  artist: z.string().min(1).optional(),
  institution: z.string().min(1).optional(),
  settings: z
    .object({
      matte: z.boolean(),
      quality: z.number().int().min(1).max(100),
      resizeWidth: z.number().int().positive().optional(),
      crop: z.string().optional(), // "left,top,width,height" — stored as authored, not parsed back
      tint: z.string().optional(),
    })
    .optional(),
  notes: z.string().optional(),
  synthesis: z.object({
    kind: z.literal("stock-voice-tts"),
    tool: z.object({ name: z.string().min(1), version: z.string().min(1), url: z.string().url(), licence: z.string().min(1) }),
    model: z.object({ name: z.string().min(1), revision: z.string().min(1), url: z.string().url(), licence: z.string().min(1) }),
    voice: z.object({ id: z.string().min(1), url: z.string().url(), licence: z.string().min(1), sha256: z.string().regex(/^[a-f0-9]{64}$/) }),
    speed: z.number().positive(),
    transcript: z.string().min(1),
    transcriptSha256: z.string().regex(/^[a-f0-9]{64}$/),
    durationMs: z.number().int().positive(),
  }).optional(),
  // Sound computed from a seed by a script in this repo: no recording, no model.
  procedural: z.object({ script: z.string().min(1), name: z.string().min(1), seed: z.number().int() }).optional(),
  derivation: z.object({
    kind: z.enum(["ai-assisted-atmosphere", "ai-assisted-structure-draft", "ai-assisted-character-draft"]),
    sourceFile: z.string().min(1),
    modifications: z.string().min(1),
  }).optional(),
  // Set only after human review of the specific reproduction's rights.
  // Forge records provenance, never grants approval on the user's behalf.
  approval: z.object({
    scope: z.enum(["asset", "atmospheric-derivative", "structural-draft", "character-draft", "generated-narration", "procedural-sound"]).default("asset"),
    by: z.string().min(1),
    at: z.iso.date(),
    rightsUrl: z.string().url(),
    rightsStatement: z.string().min(1),
  }).optional(),
});

export type ManifestEntry = z.infer<typeof ManifestEntry>;
