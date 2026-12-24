import { AbsoluteFill, Img, staticFile } from "remotion";
import { palette, brutal } from "../theme/palette";
import { fonts } from "../theme/fonts";
import { Sticker, Chip, CodeBlock } from "../ui";
import { Xecxec } from "../mascot/Xecxec";
import { BRAND } from "../brand";
import { THUMB_CODE, THUMB_TEXT_BOX, THUMB_TEXT_LINE_HEIGHT, fitThumbText } from "../lib/thumbnail";

export type ThumbnailProps = {
  ep: number;
  /** Course label on the chip, e.g. "C++". */
  courseLabel: string;
  /** The big thumbnail text from the Bible (youtube.thumbnail.text). */
  text: string;
  /** Episode colours (hex). */
  bg: string;
  accent: string;
  /** 1 to 4 lines of the episode's main program (lib/thumbnail.ts thumbnailSnippet). May be empty. */
  snippet: string;
  /** Optional relative path under audio/ (e.g. "art/cpp/ep001.png") for FLUX artwork. */
  artPath?: string;
};

/**
 * YouTube thumbnail, 1280x720, rendered as a still by scripts/publish_kit.mts.
 * Left: EP sticker + course chip, the Bible's thumbnail text (huge, outlined), a code card.
 * Right: Xecxec with claws up on an accent block. Flat colours, thick ink borders, hard shadows.
 */
export const Thumbnail: React.FC<ThumbnailProps> = ({
  ep,
  courseLabel,
  text,
  bg,
  accent,
  snippet,
  artPath,
}) => {
  const textSize = fitThumbText(text);
  return (
    <AbsoluteFill style={{ background: bg, overflow: "hidden" }}>
      {/* Accent block behind Xecxec, tilted, bleeding off the right edge. */}
      <div
        style={{
          position: "absolute",
          right: -80,
          top: 150,
          width: 560,
          height: 520,
          background: accent,
          border: `${brutal.borderThick}px solid ${palette.ink}`,
          boxShadow: `${brutal.shadow}px ${brutal.shadow}px 0 0 ${palette.ink}`,
          rotate: "6deg",
          overflow: "hidden",
        }}
      >
        {artPath ? (
          <Img
            src={staticFile(artPath)}
            style={{ width: "100%", height: "100%", objectFit: "cover", opacity: 0.9 }}
          />
        ) : null}
      </div>
      <div style={{ position: "absolute", right: 30, bottom: 40 }}>
        {/* frame 30: the claws-up lift has finished, so the still shows the full pose. */}
        <Xecxec pose="clawsUp" size={430} frame={30} />
      </div>

      <div style={{ position: "absolute", top: 36, left: 48, display: "flex", gap: 18 }}>
        <Sticker
          text={`EP ${String(ep).padStart(2, "0")}`}
          background={palette.butter}
          fontSize={44}
        />
        <Chip text={courseLabel} background={palette.white} fontSize={34} />
      </div>

      <div
        style={{
          position: "absolute",
          top: 140,
          left: 48,
          width: THUMB_TEXT_BOX.width,
          height: THUMB_TEXT_BOX.height,
          display: "flex",
          alignItems: "center",
        }}
      >
        <div
          style={{
            fontFamily: fonts.title,
            fontSize: textSize,
            lineHeight: THUMB_TEXT_LINE_HEIGHT,
            color: palette.white,
            WebkitTextStroke: `${Math.round(textSize / 14)}px ${palette.ink}`,
            paintOrder: "stroke fill",
            textShadow: `8px 8px 0 ${palette.ink}`,
            textTransform: "uppercase",
            overflowWrap: "break-word",
            width: "100%",
          }}
        >
          {text}
        </div>
      </div>

      {snippet ? (
        <div style={{ position: "absolute", left: 48, bottom: 44 }}>
          <CodeBlock
            source={snippet}
            fontSize={THUMB_CODE.fontSize}
            width={THUMB_CODE.width}
            maxVisibleLines={THUMB_CODE.maxLines}
            highlightLine={1}
            lineNumbers={false}
          />
        </div>
      ) : null}

      <div
        style={{
          position: "absolute",
          right: 36,
          top: 40,
          fontFamily: fonts.title,
          fontSize: 26,
          letterSpacing: 2,
          color: palette.ink,
          textTransform: "uppercase",
        }}
      >
        {BRAND.channelName}
      </div>
    </AbsoluteFill>
  );
};
