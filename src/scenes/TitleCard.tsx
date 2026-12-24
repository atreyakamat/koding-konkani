import { AbsoluteFill, Img, staticFile, useCurrentFrame, interpolate } from "remotion";
import { palette, brutal } from "../theme/palette";
import { fonts } from "../theme/fonts";
import { Sticker, Chip } from "../ui";
import { enterProgress, springs } from "../lib/motion";
import { textTransformFor } from "../lib/textCase";
import { fitTitle } from "../lib/titleFit";
import { SceneFrame } from "./SceneFrame";
import type { BaseSceneProps } from "./types";

export type TitleCardProps = BaseSceneProps & {
  ep: number;
  title: string;
  moduleLabel?: string;
  /** Optional relative path under audio/ (e.g. "art/cpp/ep001.png") for FLUX artwork. */
  artPath?: string;
};

/** Title card: EP sticker, huge outlined title that slams in, underline wipe, optional artwork card, Xecxec scuttles in. */
export const TitleCard: React.FC<TitleCardProps> = ({ ep, title, moduleLabel, artPath, colours }) => {
  const frame = useCurrentFrame();
  const { size: titleSize } = fitTitle(title);
  const titleScale = interpolate(enterProgress(frame, 0, 12), [0, 1], [1.2, 1]);
  const titleOpacity = interpolate(frame, [0, 6], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const underlineWidth = interpolate(frame, [6, 16], [0, 1], {
    easing: springs.slam,
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <SceneFrame colours={colours} mascot={{ pose: "dance", size: 520, bottom: 40 }}>
      <AbsoluteFill
        style={{
          // Title block sits above Xecxec (bottom-right) and below the EP sticker.
          padding: "200px 96px 420px",
          display: "flex",
          flexDirection: "column",
          justifyContent: "center",
          alignItems: "center",
          gap: 32,
        }}
      >
        <div style={{ position: "absolute", top: 96, left: 96, display: "flex", gap: 20 }}>
          <Sticker text={`EP ${String(ep).padStart(2, "0")}`} background={palette.butter} />
          {moduleLabel ? <Chip text={moduleLabel} background={palette.white} /> : null}
        </div>

        <div
          style={{
            fontFamily: fonts.title,
            fontSize: titleSize,
            lineHeight: 1.05,
            color: palette.white,
            WebkitTextStroke: `10px ${palette.ink}`,
            paintOrder: "stroke fill",
            textShadow: `8px 8px 0 ${palette.ink}`,
            textTransform: textTransformFor(title),
            textAlign: "center",
            scale: `${titleScale} ${titleScale}`,
            opacity: titleOpacity,
            maxWidth: "90%",
          }}
        >
          {title}
        </div>
        <div
          style={{
            width: `${underlineWidth * 60}%`,
            height: 10,
            background: colours.accent,
          }}
        />
      </AbsoluteFill>
      {artPath ? (
        <div
          style={{
            position: "absolute",
            left: 96,
            bottom: 72,
            width: 460,
            height: 270,
            background: colours.accent,
            border: `${brutal.borderThick}px solid ${palette.ink}`,
            boxShadow: `${brutal.shadow}px ${brutal.shadow}px 0 0 ${palette.ink}`,
            rotate: "-2deg",
            overflow: "hidden",
            opacity: titleOpacity,
          }}
        >
          <Img
            src={staticFile(artPath)}
            style={{ width: "100%", height: "100%", objectFit: "cover" }}
          />
        </div>
      ) : null}
    </SceneFrame>
  );
};
