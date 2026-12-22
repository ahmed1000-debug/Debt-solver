<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'

// The Dahab duck (from the mascot studio). While `working` it loops through poses:
// glancing around, thinking dots, a gold scan, listening. When `done` it hops away
// and a checkmark badge pops in with a small sparkle burst.
const props = withDefaults(defineProps<{ done?: boolean; size?: number }>(), { done: false, size: 32 })

const POSES = [
  { name: 'look', ms: 2200 },
  { name: 'think', ms: 2400 },
  { name: 'scan', ms: 2800 },
  { name: 'listen', ms: 2400 },
] as const

const pose = ref<(typeof POSES)[number]['name']>('look')
let index = 0
let timer: ReturnType<typeof setTimeout> | undefined

function next() {
  index = (index + 1) % POSES.length
  pose.value = POSES[index].name
  timer = setTimeout(next, POSES[index].ms)
}
function start() {
  stop()
  timer = setTimeout(next, POSES[index].ms)
}
function stop() {
  if (timer) clearTimeout(timer)
  timer = undefined
}

onMounted(() => { if (!props.done) start() })
watch(() => props.done, (done) => (done ? stop() : start()))
onBeforeUnmount(stop)
</script>

<template>
  <svg
    viewBox="0 0 240 240"
    :width="size"
    :height="size"
    :data-phase="done ? 'done' : pose"
    class="duck shrink-0 overflow-visible"
    xmlns="http://www.w3.org/2000/svg"
    aria-hidden="true"
  >
    <g class="scan-rings" transform="translate(120, 120)">
      <circle class="ring ring-a" r="98" fill="none" stroke="#d4a03a" stroke-width="3" stroke-dasharray="10 7" />
      <circle class="ring ring-b" r="98" fill="none" stroke="#d4a03a" stroke-width="2.5" stroke-dasharray="4 6" />
    </g>

    <g class="listen-arcs" transform="translate(120, 120)" fill="none" stroke="#d4a03a" stroke-width="6" stroke-linecap="round">
      <path class="arc arc-1" d="M 112 -22 Q 128 0 112 22" />
      <path class="arc arc-2" d="M 128 -40 Q 154 0 128 40" />
      <path class="arc arc-1 l" d="M -112 -22 Q -128 0 -112 22" />
      <path class="arc arc-2 l" d="M -128 -40 Q -154 0 -128 40" />
    </g>

    <g class="think-dots" transform="translate(120, 120)">
      <circle class="dot dot-1" cx="-48" cy="0" r="16" fill="#d4a03a" />
      <circle class="dot dot-2" cx="0" cy="0" r="20" fill="#f6d365" />
      <circle class="dot dot-3" cx="48" cy="0" r="16" fill="#d4a03a" />
    </g>

    <g transform="translate(120, 120)">
      <g class="bob">
        <g class="duck-body">
          <circle r="96.14" fill="url(#gold-grad)" />
          <circle r="92" fill="#0d1b2a" />
          <circle r="83.26" fill="#f4f7fa" />
          <circle r="79.58" fill="none" stroke="url(#gold-grad)" stroke-width="2" />

          <g clip-path="url(#duck-clip)">
<!-- Coat & Collar Layer (subtle parallax) -->
              <g class="p-coat">
                <!-- Navy Coat Shoulders -->
                <path d="M -56 96 C -48 68 -32 60 -16 58 L 24 58 C 42 60 54 70 60 96 Z" fill="#0d1b2a" />
                <!-- Coat Gold Trim Accent -->
                <path d="M -46 72 C -36 65 -26 62 -16 60" fill="none" stroke="#d4a03a" stroke-width="3" stroke-linecap="round" />
                <path d="M 38 72 C 30 65 22 62 14 60" fill="none" stroke="#d4a03a" stroke-width="2.5" stroke-linecap="round" />
                <!-- Crimson/Burgundy Ascot Scarf Collar -->
                <path d="M -24 56 C -18 76 -4 88 12 90 C 26 88 30 74 26 56 Z" fill="#8c2329" stroke="#0d1b2a" stroke-width="3.5" stroke-linejoin="round" />
                <path d="M -21 56 C -17 70 -8 80 4 86" fill="none" stroke="#d4a03a" stroke-width="2" stroke-linecap="round" />
                <path d="M 24 56 C 21 68 15 78 6 86" fill="none" stroke="#d4a03a" stroke-width="2" stroke-linecap="round" />
                <!-- White Neck -->
                <path d="M -18 42 C -14 58 -10 68 4 83 C 16 68 20 56 20 40 Z" fill="#f4f7fa" stroke="#0d1b2a" stroke-width="3.5" stroke-linejoin="round" />
              </g>

              <!-- Head & Cheek Feathers Layer (medium parallax) -->
              <g class="p-head">
                <!-- Left Fluffy Cheek Feather Tufts -->
                <path d="M -38 2 C -46 4 -54 2 -59 -3 C -56 5 -52 10 -46 13 C -56 16 -64 23 -66 32 C -58 29 -51 28 -44 29 C -50 35 -54 42 -52 50 C -45 45 -38 41 -30 40 C -26 46 -20 50 -12 52 L 22 44 C 34 38 46 28 52 16 C 56 18 62 17 66 13 C 62 11 58 9 56 5 C 62 4 66 0 68 -6 C 62 -4 56 -3 50 -2 L 42 -28 C 28 -44 -20 -44 -38 -20 Z" fill="#f4f7fa" stroke="#0d1b2a" stroke-width="4" stroke-linejoin="round" />
                <!-- Main Head Dome -->
                <path d="M -34 -12 C -34 -40 34 -40 38 -10 C 42 18 28 40 2 42 C -24 44 -34 22 -34 -12 Z" fill="#f4f7fa" />
              </g>

              <!-- Eyes Layer (high parallax + blink/squint) -->
              <g class="p-eyes">
                <!-- Left Eye (large oval) -->
                <g>
                  <ellipse cx="-10" cy="-6" rx="14" ry="24" fill="#eef6fc" stroke="#0d1b2a" stroke-width="4" />
                  <ellipse cx="-7" cy="-3" rx="6.2" ry="11.5" fill="#0d1b2a" />
                  <!-- Tiny pie-cut highlight -->
                  <path d="M -5 -7 L -1 -10 L -1 -4 Z" fill="#f4f7fa" />
                </g>
                <!-- Right Eye (slightly foreshortened 3/4 view) -->
                <g>
                  <ellipse cx="22" cy="-7" rx="10.5" ry="22" fill="#eef6fc" stroke="#0d1b2a" stroke-width="4" />
                  <ellipse cx="24" cy="-4" rx="4.8" ry="10.5" fill="#0d1b2a" />
                  <path d="M 25 -8 L 28 -10.5 L 28 -5.5 Z" fill="#f4f7fa" />
                </g>
              </g>

              <!-- Smiling Golden Duck Bill Layer (high parallax) -->
              <g class="p-bill">
                <!-- Lower Bill Lip -->
                <path d="M -26 28 C -22 46 2 52 24 48 C 40 46 48 40 48 33 C 36 38 14 40 -16 32 Z" fill="#e08200" stroke="#0d1b2a" stroke-width="3.8" stroke-linejoin="round" />
                <!-- Upper Bill Main Shape -->
                <path d="M -32 14 C -24 6 -8 8 10 14 C 28 18 46 18 54 24 C 58 28 56 34 46 37 C 30 42 4 44 -18 36 C -30 32 -36 22 -32 14 Z" fill="url(#bill-grad)" stroke="#0d1b2a" stroke-width="4" stroke-linejoin="round" />
                <!-- Upturned Smile Corner -->
                <path d="M -30 22 C -28 17 -22 14 -16 14" fill="none" stroke="#0d1b2a" stroke-width="3.2" stroke-linecap="round" />
                <path d="M -24 22 C -12 34 14 38 46 30" fill="none" stroke="#0d1b2a" stroke-width="3" stroke-linecap="round" />
                <!-- Upper Bill Highlight -->
                <path d="M 24 21 C 34 22 42 23 48 26" fill="none" stroke="#ffe599" stroke-width="2.5" stroke-linecap="round" />
              </g>

              <!-- Gold Pince-Nez Spectacles Layer (highest parallax + dynamic sheen) -->
              <g class="p-glasses">
                <!-- Bridge -->
                <path d="M 11 16 C 14 11 18 11 21 15" fill="none" stroke="#0d1b2a" stroke-width="4.5" stroke-linecap="round" />
                <path d="M 11 16 C 14 11 18 11 21 15" fill="none" stroke="url(#gold-grad)" stroke-width="2.2" stroke-linecap="round" />
                <!-- Left Lens Glass + Frame -->
                <ellipse cx="-2" cy="18" rx="13" ry="15" fill="rgba(224,242,254,0.34)" stroke="#0d1b2a" stroke-width="5" />
                <g clip-path="url(#lens-left-clip)">
                  <rect x="-26" y="-2" width="14" height="44" fill="url(#sheen-grad)" transform="skewX(-22)" opacity="0.85" />
                </g>
                <ellipse cx="-2" cy="18" rx="13" ry="15" fill="none" stroke="url(#gold-grad)" stroke-width="2.4" />
                <!-- Right Lens Glass + Frame -->
                <ellipse cx="30" cy="15" rx="10.5" ry="12.5" fill="rgba(224,242,254,0.34)" stroke="#0d1b2a" stroke-width="4.8" />
                <g clip-path="url(#lens-right-clip)">
                  <rect x="10" y="-2" width="12" height="40" fill="url(#sheen-grad)" transform="skewX(-22)" opacity="0.85" />
                </g>
                <ellipse cx="30" cy="15" rx="10.5" ry="12.5" fill="none" stroke="url(#gold-grad)" stroke-width="2.2" />
              </g>

              
            <g class="sweep">
              <rect x="-96" y="-22" width="192" height="22" fill="url(#scan-trail-grad)" />
              <line x1="-96" y1="0" x2="96" y2="0" stroke="#f6d365" stroke-width="3.2" filter="url(#gold-glow)" />
            </g>
          </g>

<!-- Top Hat Layer (unclipped so crown proudly extends above badge!) -->
            <g class="p-hat">
              <!-- Hat Crown -->
              <path d="M -42 -42 L -56 -88 C -30 -106 24 -106 44 -90 L 36 -42 Z" fill="url(#hat-navy-grad)" stroke="#0d1b2a" stroke-width="4.5" stroke-linejoin="round" />
              <!-- Crown Vertical Gloss Highlight -->
              <path d="M -30 -52 L -40 -86 C -32 -91 -22 -94 -14 -94 L -8 -52 Z" fill="#2d465e" opacity="0.58" />
              <!-- Gold Rim Accent on Crown -->
              <path d="M -48 -84 L -40 -54" fill="none" stroke="#d4a03a" stroke-width="3" stroke-linecap="round" />
              <path d="M 38 -88 L 32 -48" fill="none" stroke="#f3ca65" stroke-width="3" stroke-linecap="round" />
              <!-- Metallic Gold Hat Band -->
              <path d="M -43 -45 C -16 -56 16 -56 38 -45 L 36 -33 C 14 -42 -16 -42 -41 -33 Z" fill="url(#hat-band-grad)" stroke="#0d1b2a" stroke-width="4" stroke-linejoin="round" />
              <!-- Curved Top Hat Brim -->
              <path d="M -60 -26 C -52 -42 -20 -48 22 -44 C 44 -42 54 -48 62 -44 C 66 -38 56 -24 38 -20 C 12 -14 -32 -14 -52 -16 C -60 -18 -62 -22 -60 -26 Z" fill="#0d1b2a" stroke="#0d1b2a" stroke-width="4" stroke-linejoin="round" />
              <!-- Brim Specular Rim Highlight -->
              <path d="M -52 -24 C -34 -36 -4 -40 24 -38" fill="none" stroke="#45617c" stroke-width="2.6" stroke-linecap="round" opacity="0.7" />
              <path d="M -50 -20 C -36 -30 -8 -36 18 -34" fill="none" stroke="#f6d365" stroke-width="1.2" stroke-linecap="round" opacity="0.55" />
            </g>
        </g>
      </g>
    </g>

    <g class="success" transform="translate(120, 120)">
      <g class="success-pop">
        <circle r="76" fill="#0d1b2a" stroke="url(#gold-grad)" stroke-width="7" />
        <path class="check" d="M -30 2 L -8 24 L 34 -22" fill="none" stroke="#f6d365" stroke-width="15" stroke-linecap="round" stroke-linejoin="round" pathLength="100" />
      </g>
      <g class="sparks">
        <path class="spark" style="--a: 0deg" d="M 0 -6 L 1.8 -1.8 L 6 0 L 1.8 1.8 L 0 6 L -1.8 1.8 L -6 0 L -1.8 -1.8 Z" fill="#f6d365" />
        <path class="spark" style="--a: 45deg" d="M 0 -6 L 1.8 -1.8 L 6 0 L 1.8 1.8 L 0 6 L -1.8 1.8 L -6 0 L -1.8 -1.8 Z" fill="#f6d365" />
        <path class="spark" style="--a: 90deg" d="M 0 -6 L 1.8 -1.8 L 6 0 L 1.8 1.8 L 0 6 L -1.8 1.8 L -6 0 L -1.8 -1.8 Z" fill="#f6d365" />
        <path class="spark" style="--a: 135deg" d="M 0 -6 L 1.8 -1.8 L 6 0 L 1.8 1.8 L 0 6 L -1.8 1.8 L -6 0 L -1.8 -1.8 Z" fill="#f6d365" />
        <path class="spark" style="--a: 180deg" d="M 0 -6 L 1.8 -1.8 L 6 0 L 1.8 1.8 L 0 6 L -1.8 1.8 L -6 0 L -1.8 -1.8 Z" fill="#f6d365" />
        <path class="spark" style="--a: 225deg" d="M 0 -6 L 1.8 -1.8 L 6 0 L 1.8 1.8 L 0 6 L -1.8 1.8 L -6 0 L -1.8 -1.8 Z" fill="#f6d365" />
        <path class="spark" style="--a: 270deg" d="M 0 -6 L 1.8 -1.8 L 6 0 L 1.8 1.8 L 0 6 L -1.8 1.8 L -6 0 L -1.8 -1.8 Z" fill="#f6d365" />
        <path class="spark" style="--a: 315deg" d="M 0 -6 L 1.8 -1.8 L 6 0 L 1.8 1.8 L 0 6 L -1.8 1.8 L -6 0 L -1.8 -1.8 Z" fill="#f6d365" />
      </g>
    </g>
  </svg>
</template>

<style scoped>
.duck-body, .think-dots, .listen-arcs, .scan-rings, .success-pop { transform-box: view-box; transform-origin: 0 0; }

/* Base: duck visible, everything else hidden */
.duck-body { transition: transform 0.5s cubic-bezier(0.34, 1.4, 0.64, 1), opacity 0.35s ease; }
.think-dots, .listen-arcs, .scan-rings, .sweep, .success, .sparks { opacity: 0; transition: opacity 0.35s ease; }
.bob { animation: bob 2.2s ease-in-out infinite; }

/* look: glance around */
.p-eyes { animation: look 2.4s ease-in-out infinite; }
.p-glasses, .p-bill { animation: look-far 2.4s ease-in-out infinite; }
.p-head { animation: look-near 2.4s ease-in-out infinite; }
.p-hat { animation: hat 2.4s ease-in-out infinite; transform-origin: 0 -40px; }

/* think: the duck folds into three bouncing dots */
[data-phase='think'] .duck-body { transform: scale(0.18); opacity: 0; }
[data-phase='think'] .think-dots { opacity: 1; }
.dot { animation: dot 0.9s ease-in-out infinite; }
.dot-2 { animation-delay: 0.15s; }
.dot-3 { animation-delay: 0.3s; }

/* scan: gold laser and pulsing rings */
[data-phase='scan'] .sweep, [data-phase='scan'] .scan-rings { opacity: 1; }
.sweep { animation: sweep 1.4s ease-in-out infinite alternate; }
.ring { transform-box: fill-box; transform-origin: center; animation: ring 1.6s ease-out infinite; }
.ring-b { animation-delay: 0.8s; }

/* listen: sound arcs pulse beside the duck */
[data-phase='listen'] .listen-arcs { opacity: 1; }
[data-phase='listen'] .duck-body { transform: rotate(-6deg); }
.arc { animation: arc 1s ease-in-out infinite; }
.arc-2 { animation-delay: 0.25s; }

/* done: duck spins away, check badge pops in, sparkles burst */
[data-phase='done'] .duck-body { transform: scale(0) rotate(180deg); opacity: 0; transition-duration: 0.35s; }
[data-phase='done'] .success { opacity: 1; }
[data-phase='done'] .success-pop { animation: pop 0.55s 0.15s cubic-bezier(0.34, 1.6, 0.64, 1) both; }
[data-phase='done'] .check { stroke-dasharray: 100; animation: draw 0.4s 0.4s ease-out both; }
[data-phase='done'] .sparks { opacity: 1; }
[data-phase='done'] .spark { animation: burst 0.7s 0.3s ease-out both; }
.check { stroke-dasharray: 100; stroke-dashoffset: 100; }
[data-phase='done'] .check { stroke-dashoffset: 0; }
.spark { opacity: 0; transform: rotate(var(--a)) translateY(-70px); }

@keyframes bob { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-6px); } }
@keyframes look { 0%, 100% { transform: translateX(-5px); } 50% { transform: translateX(5px); } }
@keyframes look-far { 0%, 100% { transform: translateX(-8px); } 50% { transform: translateX(8px); } }
@keyframes look-near { 0%, 100% { transform: translateX(-3px); } 50% { transform: translateX(3px); } }
@keyframes hat { 0%, 100% { transform: translateX(-6px) rotate(-3deg); } 50% { transform: translateX(6px) rotate(3deg); } }
@keyframes dot { 0%, 100% { transform: translateY(8px); } 50% { transform: translateY(-16px); } }
@keyframes sweep { from { transform: translateY(-70px); } to { transform: translateY(80px); } }
@keyframes ring { from { transform: scale(0.96); opacity: 0.8; } to { transform: scale(1.3); opacity: 0; } }
@keyframes arc { 0%, 100% { opacity: 0.25; } 50% { opacity: 1; } }
@keyframes pop { from { transform: scale(0); } to { transform: scale(1); } }
@keyframes draw { from { stroke-dashoffset: 100; } to { stroke-dashoffset: 0; } }
@keyframes burst {
  0% { opacity: 1; transform: rotate(var(--a)) translateY(-60px) scale(0.6); }
  100% { opacity: 0; transform: rotate(var(--a)) translateY(-112px) scale(1); }
}

@media (prefers-reduced-motion: reduce) {
  .bob, .p-eyes, .p-glasses, .p-bill, .p-head, .p-hat, .sweep, .ring, .dot, .arc { animation: none; }
}
</style>
