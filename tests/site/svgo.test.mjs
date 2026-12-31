import assert from 'node:assert/strict';
import test from 'node:test';
import { svgoOptimizer } from 'astro/config';

// Exercise SVGO's XML adapter through Astro while overriding SVGO's css-select range.
test('inlineStyles styles only the first rectangle in the group', () => {
  const optimizer = svgoOptimizer({ plugins: ['inlineStyles'] });
  const svg = '<svg><style>g > rect:first-child{fill:red}</style><g><rect/><rect/></g></svg>';

  assert.equal(
    optimizer.optimize(svg, 'shapes.svg'),
    '<svg><g><rect style="fill:red"/><rect/></g></svg>',
  );
});

test('removeHiddenElems matches CSS rules and keeps explicitly visible descendants', () => {
  const optimizer = svgoOptimizer({ plugins: ['removeHiddenElems'] });
  const style = '<style>g .hide{display:none}</style>';
  const visibleChild = '<g visibility="hidden"><rect visibility="visible"/></g>';
  const svg = `<svg>${style}<g><rect class="hide"/><circle/></g>${visibleChild}` +
    '<g visibility="hidden"><rect/></g></svg>';

  assert.equal(
    optimizer.optimize(svg, 'visibility.svg'),
    `<svg>${style}<g><circle/></g>${visibleChild}</svg>`,
  );
});
