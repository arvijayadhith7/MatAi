import {makeScene2D, Rect, Txt, Line, Circle} from '@motion-canvas/2d';
import {all, createRef, waitFor, sequence, Vector2} from '@motion-canvas/core';
import sceneData from '../../scene-data.json';

export default makeScene2D(function* (view) {
  // Dark background
  view.fill('#0f0f23');

  // Title bar
  const title = createRef<Txt>();
  view.add(
    <Txt
      ref={title}
      text={sceneData.title || 'Math Infographic'}
      y={-320}
      fill="#ffd700"
      fontSize={52}
      fontWeight={700}
      fontFamily="sans-serif"
      opacity={0}
    />
  );
  yield* title().opacity(1, 0.6);
  yield* waitFor(0.3);

  // Render each data step as a card
  const steps = sceneData.data || [];
  const cardRefs: ReturnType<typeof createRef<Rect>>[] = [];
  const cardSpacing = 110;
  const startY = -160 + (steps.length > 4 ? 0 : 40);

  for (let i = 0; i < Math.min(steps.length, 6); i++) {
    const step = steps[i];
    const cardRef = createRef<Rect>();
    const actionText = step.action || step.label || `Step ${i + 1}`;
    const resultText = step.result || step.value || '';

    view.add(
      <Rect
        ref={cardRef}
        y={startY + i * cardSpacing}
        width={700}
        height={90}
        radius={12}
        fill="#1a1a3e"
        stroke="#3a3a6e"
        lineWidth={2}
        opacity={0}
        x={-40}
      >
        {/* Step number badge */}
        <Circle
          x={-300}
          width={40}
          height={40}
          fill="#00d4ff"
        >
          <Txt
            text={`${i + 1}`}
            fill="#0f0f23"
            fontSize={20}
            fontWeight={800}
            fontFamily="sans-serif"
          />
        </Circle>

        {/* Action / label */}
        <Txt
          x={-40}
          text={actionText}
          fill="#ffffff"
          fontSize={24}
          fontFamily="sans-serif"
          textAlign="left"
        />

        {/* Result badge */}
        {resultText ? (
          <Rect
            x={280}
            width={120}
            height={36}
            radius={8}
            fill="#22c55e20"
            stroke="#22c55e"
            lineWidth={1}
          >
            <Txt
              text={String(resultText)}
              fill="#22c55e"
              fontSize={18}
              fontWeight={700}
              fontFamily="monospace"
            />
          </Rect>
        ) : null}
      </Rect>
    );
    cardRefs.push(cardRef);
  }

  // Animate cards in staggered sequence
  yield* sequence(
    0.15,
    ...cardRefs.map((ref) => ref().opacity(1, 0.4)),
  );

  yield* waitFor(2);
});
