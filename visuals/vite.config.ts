import {defineConfig} from 'vite';
import motionCanvasPlugin from '@motion-canvas/vite-plugin';

// Handle CJS/ESM interop: the default import may be {default: fn} or fn directly
const motionCanvas = typeof motionCanvasPlugin === 'function'
  ? motionCanvasPlugin
  : (motionCanvasPlugin as any).default;

export default defineConfig({
  plugins: [
    motionCanvas(),
  ],
});
