import React from 'react';
import {AbsoluteFill, Audio, Composition, Sequence, interpolate, registerRoot, staticFile, useCurrentFrame} from 'remotion';
import storyboard from '../storyboard.json';
import timing from '../timing.json';

const {width, height, fps} = storyboard.canvas;
const toFrame = (ms) => Math.round(ms * fps / 1000);

function Card({scene}) {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 7], [0, 1], {extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{opacity, justifyContent: 'center', padding: '10%', gap: 24}}>
      <div style={{fontSize: width * 0.045, fontWeight: 750}}>{scene.title}</div>
      <div style={{fontSize: width * 0.027, lineHeight: 1.4}}>{scene.body}</div>
    </AbsoluteFill>
  );
}

function Episode() {
  const timeMs = useCurrentFrame() * 1000 / fps;
  const caption = timing.cues?.find((cue) => cue.startMs <= timeMs && timeMs < cue.endMs);
  return (
    <AbsoluteFill style={{backgroundColor: '#fff4df', color: '#193e34', fontFamily: 'sans-serif'}}>
      {timing.durationMs > 0 && <Audio src={staticFile(timing.audio)} />}
      {storyboard.scenes.map((scene) => {
        const start = toFrame(scene.startMs);
        const length = toFrame(scene.endMs) - start;
        return length > 0 && (
          <Sequence key={scene.id} from={start} durationInFrames={length}>
            <Card scene={scene} />
          </Sequence>
        );
      })}
      {caption && <div style={{position: 'absolute', bottom: '7%', left: '8%', right: '8%', textAlign: 'center', fontSize: width * 0.023}}>{caption.text}</div>}
    </AbsoluteFill>
  );
}

registerRoot(() => (
  <Composition id="Episode" component={Episode} width={width} height={height} fps={fps}
    durationInFrames={Math.max(1, Math.ceil(timing.durationMs * fps / 1000))} />
));
