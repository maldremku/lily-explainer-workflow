const {copyFileSync, mkdirSync, readFileSync} = require('node:fs');
const {join, basename} = require('node:path');

const episode = join(__dirname, '..');
const timing = JSON.parse(readFileSync(join(episode, 'timing.json'), 'utf8'));
if (timing.durationMs > 0) {
  if (typeof timing.audio !== 'string' || basename(timing.audio) !== timing.audio) {
    throw new Error('timing.audio must name a file in the episode directory');
  }
  const publicDir = join(__dirname, 'public');
  mkdirSync(publicDir, {recursive: true});
  copyFileSync(join(episode, timing.audio), join(publicDir, timing.audio));
}
