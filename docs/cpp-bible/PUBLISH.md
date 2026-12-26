# C++ course: publish kit

After an episode is rendered, `npm run cpp:publish -- <ep>` makes everything you need to upload it. `npm run cpp:all` already runs it after each render, so you only need it by hand to redo one episode.

Nothing here uploads anything. Upload files are read by you (by hand) or by an upload script later.

## What it makes

For each episode, in `out\cpp-epNNN\`:

| File | What it is |
| --- | --- |
| `cpp-epNNN-4k.mp4` or `cpp-epNNN-1080.mp4` | Long video (made by the render queue) |
| `cpp-epNNN-S1.mp4` to `-S5.mp4` | The 5 Shorts (made by the render queue) |
| `cpp-epNNN-thumb.png` | Thumbnail, 1280x720 (made here) |
| `upload.json` | Title, description, chapters, tags and file names for the long video and the 5 Shorts (made here) |

For the whole course, in `out\`:

| File | What it is |
| --- | --- |
| `cpp-upload-report.md` | One row per episode: `ready`, `incomplete` (and what is missing) or `problem` |
| `cpp-upload-index.json` | Every episode's `upload.json` in one list, in publish order |

An episode is `ready` when it has real narration, the long video, the 5 Shorts and the thumbnail, and its metadata breaks no YouTube rule.

## Commands

```powershell
npm run cpp:publish                     # all 90 episodes
npm run cpp:publish -- 5 12             # episodes 5 to 12
npm run cpp:publish -- 7                # episode 7
npm run cpp:publish -- --no-thumbs      # upload files only, no thumbnail renders
npm run cpp:publish -- 7 --force-thumbs # make the thumbnail again
```

## Chapter times

The Bible's chapter times are plans. The narration decides how long each scene really is, so the planned times can be a minute off by the end of a video. When an episode has real narration, `upload.json` puts each chapter at the second its scene starts in the render. Copy the description from `upload.json`, not from `docs/cpp-bible/metadata/`, which still has the planned times.

YouTube ignores all chapters of a video when one is shorter than 10 seconds. The title card and the outro are shorter than that, so the kit joins a short chapter to its neighbour: the first topic starts at 0:00 in place of "Intro", and the last chapter runs to the end in place of "Next episode". The episode's `notes` list says which ones were joined.

If you make the narration again, run the episode through the render queue and `cpp:publish` again. The kit checks that the video length matches the narration and reports a `problem` if it does not.

## Thumbnails

Each thumbnail has the EP sticker, a C++ chip, the Bible's thumbnail text in big outlined letters, a card with 3 or 4 lines of the episode's main program, and Xecxec with claws up. The colours are the episode's colours. The Bible also describes a picture for each thumbnail (for example "a road that splits into two paths"). Those pictures are not drawn; the code card takes their place.

## Changes from the Bible metadata

`upload.json` changes three things so YouTube accepts the upload:

1. **Angle brackets.** YouTube refuses `<` and `>` in a title, description or tag. They become `‹` and `›`. This affects EP 59 (`+ and << for Your Class`). The episode's `notes` list says so.
2. **Short titles.** 180 Shorts share two titles ("Inside the second program" and "Pun and challenge"), and 4 more share a title with one other Short. A title that is not unique gets the episode title added. Every Short title ends with `| C++ EP NN`.
3. **Short descriptions** get `#shorts` and a line naming the long video.

## upload.json format (for an upload script)

Paths are relative to the repo folder and use `/`. Times are in seconds.

```ts
type Upload = {
  schemaVersion: 1;
  course: "cpp";
  courseLabel: "C++";
  ep: number;                 // 1 to 90
  episodeId: string;          // "cpp-ep001"
  publishOrder: number;       // same as ep
  module: number;             // 0 to 10
  moduleName: string;         // "Meet C++"
  playlist: string;           // "C++ course, Module 0: Meet C++" (suggested name; make the playlists yourself)
  status: "ready" | "incomplete" | "problem";
  problems: string[];         // YouTube rules this episode would break. Do not upload while non-empty.
  missing: string[];          // files or narration not made yet
  notes: string[];            // changes made for YouTube (angle brackets, joined chapters), thumbnail render errors
  chaptersFinal: boolean;     // true when chapter times come from the real narration
  defaults: {                 // suggested upload settings; change them if you want
    categoryId: "27";         // Education
    defaultLanguage: "en";
    defaultAudioLanguage: "en";
    madeForKids: false;       // audience is Class 11-12 and college; your decision on YouTube
    privacyStatus: "private"; // upload private, then publish by hand or schedule
  };
  long: {
    file: string | null;      // "out/cpp-ep001/cpp-ep001-1080.mp4" (4K file if it exists)
    thumbnail: string | null; // "out/cpp-ep001/cpp-ep001-thumb.png"
    title: string;            // at most 100 characters
    description: string;      // intro, chapters, sign-off, hashtags; at most 5000 characters
    tags: string[];           // at most 500 characters in total
    chapters: { t: string; seconds: number; label: string }[];
    durationSec: number;
  };
  shorts: {
    id: "S1" | "S2" | "S3" | "S4" | "S5";
    file: string;             // "out/cpp-ep001/cpp-ep001-S1.mp4"
    exists: boolean;
    title: string;
    description: string;      // has the line "Full video: EP NN, <long title>"
    tags: string[];
    lengthSec: number;
    linksToLongVideo: true;   // after the long video is up, an upload script can add its link
  }[];
};
```

An upload script should skip any episode whose `status` is not `ready`, upload the long video first, then its Shorts, and keep its own record of video IDs (do not write them into the repo).

## Uploading by hand

1. Open `out\cpp-upload-report.md`. Upload only `ready` episodes, in order.
2. Open the episode's `upload.json`. In YouTube Studio, upload the long video file, then paste the title, description and tags, and pick the thumbnail.
3. Upload the 5 Shorts the same way, with their own title and description.
4. Add the end screen (next video + subscribe) in the last 20 seconds. The outro keeps the right side empty for it.
